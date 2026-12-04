import json
import logging
import threading
import time
from typing import Callable
from flask import Flask

from app.engine.state import CorrelationState
from app.extensions import get_redis
from app.models.alert import Alert
from app.models.correlation_rule import CorrelationRule

logger = logging.getLogger(__name__)

RULES_CACHE_TTL = 30  # seconds


def _evaluate_threshold(
    rule: CorrelationRule,
    data: dict,
    state: CorrelationState,
) -> list[str] | None:
    conditions = rule.conditions
    group_key = str(data.get(conditions.get("group_by", "source_ip")) or "")
    if not group_key:
        return None

    window = int(conditions.get("window_seconds", 300))
    threshold = int(conditions.get("threshold", 10))
    cooldown = conditions.get("cooldown_seconds")

    state.add_event(str(rule.id), group_key, data, window)

    if state.get_count(str(rule.id), group_key) >= threshold:
        if not state.in_cooldown(str(rule.id), group_key):
            state.set_cooldown(str(rule.id), group_key, cooldown)
            return state.get_event_ids(str(rule.id), group_key)

    return None


def _evaluate_sequence(
    rule: CorrelationRule,
    data: dict,
    state: CorrelationState,
) -> list[str] | None:
    conditions = rule.conditions
    steps = conditions.get("steps", [])
    group_key = str(data.get(conditions.get("group_by", "source_ip")) or "")
    if not group_key or not steps:
        return None

    window = int(conditions.get("window_seconds", 300))
    cooldown = conditions.get("cooldown_seconds")
    event_type = data.get("event_type", "")

    for i, step in enumerate(steps):
        if event_type == step.get("event_type"):
            state.add_sequence_event(str(rule.id), group_key, i, data, window)
            break

    if state.sequence_complete(str(rule.id), group_key, steps):
        if not state.in_cooldown(str(rule.id), group_key):
            state.set_cooldown(str(rule.id), group_key, cooldown)
            return state.get_sequence_event_ids(str(rule.id), group_key)

    return None


def _evaluate_aggregation(
    rule: CorrelationRule,
    data: dict,
    state: CorrelationState,
) -> list[str] | None:
    """Count distinct values of a target field per group_key (e.g., port scan or password spray)."""
    conditions = rule.conditions
    group_key = str(data.get(conditions.get("group_by", "source_ip")) or "")
    distinct_field = conditions.get("distinct_field", "dest_port")
    distinct_val = data.get(distinct_field)

    if not group_key or distinct_val is None:
        return None

    window = int(conditions.get("window_seconds", 300))
    threshold = int(conditions.get("threshold", 10))
    cooldown = conditions.get("cooldown_seconds")

    state.add_aggregation_event(str(rule.id), group_key, str(distinct_val), data, window)

    if state.get_distinct_count(str(rule.id), group_key) >= threshold:
        if not state.in_cooldown(str(rule.id), group_key):
            state.set_cooldown(str(rule.id), group_key, cooldown)
            return state.get_aggregation_event_ids(str(rule.id), group_key)

    return None


EVALUATORS: dict[str, Callable[[CorrelationRule, dict, CorrelationState], list[str] | None]] = {
    "threshold": _evaluate_threshold,
    "sequence": _evaluate_sequence,
    "aggregation": _evaluate_aggregation,
}


class CorrelationEngine:
    def __init__(self, app: Flask):
        self.app = app
        default_cooldown = app.config.get("CORRELATION_COOLDOWN_SECONDS", 300)
        self.state = CorrelationState(default_cooldown=default_cooldown)
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._rules_cache: list[CorrelationRule] = []
        self._rules_cache_time: float = 0.0

    def start(self) -> None:
        self._thread = threading.Thread(
            target=self._run,
            daemon=True,
            name="correlation-engine",
        )
        self._thread.start()
        logger.info("Correlation engine background thread started")

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=5)
            logger.info("Correlation engine background thread stopped")

    def _run(self) -> None:
        with self.app.app_context():
            r = get_redis()
            stream_key = self.app.config["STREAM_KEY"]
            group_name = self.app.config["CONSUMER_GROUP"]
            consumer_name = self.app.config["CONSUMER_NAME"]
            read_count = self.app.config["STREAM_READ_COUNT"]
            block_ms = self.app.config["STREAM_BLOCK_MS"]

            while not self._stop_event.is_set():
                try:
                    messages = r.xreadgroup(
                        groupname=group_name,
                        consumername=consumer_name,
                        streams={stream_key: ">"},
                        count=read_count,
                        block=block_ms,
                    )
                    if messages:
                        for _, entries in messages:
                            for entry_id, raw_fields in entries:
                                event_data = self._parse_stream_entry(raw_fields)
                                self._process_event(event_data, entry_id)
                                r.xack(stream_key, group_name, entry_id)
                except Exception:
                    logger.exception("Correlation engine error")
                    time.sleep(1)

    def _parse_stream_entry(self, raw_fields: dict) -> dict:
        """Unpack the JSON payload stored inside the Redis Stream entry."""
        if "data" in raw_fields:
            try:
                return json.loads(raw_fields["data"])
            except json.JSONDecodeError:
                pass
        return raw_fields

    def _get_rules(self) -> list[CorrelationRule]:
        """Load enabled rules with a 30-second TTL cache."""
        now = time.time()
        if now - self._rules_cache_time > RULES_CACHE_TTL:
            self._rules_cache = list(CorrelationRule.objects(enabled=True))
            self._rules_cache_time = now
        return self._rules_cache

    def _event_matches_rule(self, data: dict, rule: CorrelationRule) -> bool:
        """Check top-level source_type and event_type filters before evaluating."""
        if rule.source_type and data.get("source_type") != rule.source_type:
            return False

        if rule.rule_type == "sequence":
            step_types = {s.get("event_type") for s in rule.conditions.get("steps", [])}
            return data.get("event_type") in step_types

        if rule.event_type and data.get("event_type") != rule.event_type:
            return False

        return True

    def _process_event(self, data: dict, entry_id: str) -> None:
        rules = self._get_rules()
        for rule in rules:
            try:
                evaluator = EVALUATORS.get(rule.rule_type)
                if evaluator and self._event_matches_rule(data, rule):
                    fired = evaluator(rule, data, self.state)
                    if fired:
                        self._create_alert(rule, data, fired)
            except Exception:
                logger.exception("Error evaluating rule %s", rule.id)

    def _create_alert(self, rule: CorrelationRule, data: dict, matched_event_ids: list[str]) -> None:
        alert = Alert(
            rule_id=str(rule.id),
            rule_name=rule.name,
            severity=rule.severity,
            status="open",
            description=rule.description or f"Correlation rule '{rule.name}' triggered.",
            source_ip=data.get("source_ip"),
            username=data.get("username"),
            hostname=data.get("hostname"),
            matched_event_ids=matched_event_ids,
        )
        alert.save()
        logger.warning(
            "ALERT FIRED [%s] %s (source_ip=%s, events=%d)",
            rule.severity.upper(),
            rule.name,
            data.get("source_ip"),
            len(matched_event_ids),
        )
