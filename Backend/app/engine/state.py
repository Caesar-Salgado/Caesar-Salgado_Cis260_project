import time
from collections import defaultdict


class CorrelationState:
    """In-memory sliding window and cooldown tracker for the correlation engine."""

    def __init__(self, default_cooldown: int = 300):
        self.default_cooldown = default_cooldown
        # (rule_id, group_key) -> list[(timestamp, event_id)]
        self._events: dict[tuple[str, str], list[tuple[float, str]]] = defaultdict(list)
        # (rule_id, group_key) -> list[(timestamp, step_index, event_id)]
        self._sequences: dict[tuple[str, str], list[tuple[float, int, str]]] = defaultdict(list)
        # (rule_id, group_key) -> list[(timestamp, distinct_value, event_id)]
        self._aggregations: dict[tuple[str, str], list[tuple[float, str, str]]] = defaultdict(list)
        # (rule_id, group_key) -> cooldown_expiry_timestamp
        self._cooldowns: dict[tuple[str, str], float] = {}

    def _prune(self, items: list[tuple], window_seconds: int) -> list[tuple]:
        cutoff = time.time() - window_seconds
        return [item for item in items if item[0] >= cutoff]

    # --- Threshold Helpers ---

    def add_event(self, rule_id: str, group_key: str, data: dict, window_seconds: int) -> None:
        key = (str(rule_id), group_key)
        event_id = str(data.get("id") or data.get("event_id") or "")
        self._events[key] = self._prune(self._events[key], window_seconds)
        self._events[key].append((time.time(), event_id))

    def get_count(self, rule_id: str, group_key: str) -> int:
        return len(self._events[(str(rule_id), group_key)])

    def get_event_ids(self, rule_id: str, group_key: str) -> list[str]:
        return [eid for _, eid in self._events[(str(rule_id), group_key)] if eid]

    # --- Sequence Helpers ---

    def add_sequence_event(
        self,
        rule_id: str,
        group_key: str,
        step_index: int,
        data: dict,
        window_seconds: int,
    ) -> None:
        key = (str(rule_id), group_key)
        event_id = str(data.get("id") or data.get("event_id") or "")
        self._sequences[key] = self._prune(self._sequences[key], window_seconds)
        self._sequences[key].append((time.time(), step_index, event_id))

    def sequence_complete(self, rule_id: str, group_key: str, steps: list[dict]) -> bool:
        """Verify that every step in `steps` occurred in chronological order with required counts."""
        if not steps:
            return False

        entries = self._sequences[(str(rule_id), group_key)]
        current_step = 0
        current_step_hits = 0

        for _, step_idx, _ in entries:
            if step_idx == current_step:
                current_step_hits += 1
                required = steps[current_step].get("count", 1)
                if current_step_hits >= required:
                    current_step += 1
                    current_step_hits = 0
                    if current_step == len(steps):
                        return True
        return False

    def get_sequence_event_ids(self, rule_id: str, group_key: str) -> list[str]:
        return [eid for _, _, eid in self._sequences[(str(rule_id), group_key)] if eid]

    # --- Aggregation Helpers (Distinct Values in Window) ---

    def add_aggregation_event(
        self,
        rule_id: str,
        group_key: str,
        distinct_value: str,
        data: dict,
        window_seconds: int,
    ) -> None:
        key = (str(rule_id), group_key)
        event_id = str(data.get("id") or data.get("event_id") or "")
        self._aggregations[key] = self._prune(self._aggregations[key], window_seconds)
        self._aggregations[key].append((time.time(), str(distinct_value), event_id))

    def get_distinct_count(self, rule_id: str, group_key: str) -> int:
        entries = self._aggregations[(str(rule_id), group_key)]
        return len({val for _, val, _ in entries})

    def get_aggregation_event_ids(self, rule_id: str, group_key: str) -> list[str]:
        return [eid for _, _, eid in self._aggregations[(str(rule_id), group_key)] if eid]

    # --- Cooldown Management ---

    def in_cooldown(self, rule_id: str, group_key: str) -> bool:
        key = (str(rule_id), group_key)
        expiry = self._cooldowns.get(key)
        if expiry is None:
            return False
        if time.time() >= expiry:
            del self._cooldowns[key]
            return False
        return True

    def set_cooldown(self, rule_id: str, group_key: str, cooldown_seconds: int | None = None) -> None:
        ttl = cooldown_seconds if cooldown_seconds is not None else self.default_cooldown
        self._cooldowns[(str(rule_id), group_key)] = time.time() + ttl
