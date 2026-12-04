from typing import Callable
from Backend.app.schemas.log_schemas import SourceType

NORMALIZERS: dict[str, Callable[[dict], dict]] = {}


def _register(source_type: SourceType):
    """Decorator to register a normalizer function for a source type."""
    def decorator(fn: Callable[[dict], dict]) -> Callable[[dict], dict]:
        NORMALIZERS[source_type.value] = fn
        return fn
    return decorator


@_register(SourceType.FIREWALL)
def _normalize_firewall(data: dict) -> dict:
    return {
        "action": data.get("action"),
        "protocol": data.get("protocol"),
        "bytes_sent": data.get("bytes_sent", 0),
        "bytes_received": data.get("bytes_received", 0),
    }


@_register(SourceType.AUTH)
def _normalize_auth(data: dict) -> dict:
    return {
        "auth_method": data.get("auth_method"),
        "result": data.get("result"),
        "failure_reason": data.get("failure_reason"),
    }


@_register(SourceType.DNS)
def _normalize_dns(data: dict) -> dict:
    return {
        "query": data.get("query"),
        "query_type": data.get("query_type"),
        "response_code": data.get("response_code"),
    }


@_register(SourceType.IDS)
def _normalize_ids(data: dict) -> dict:
    return {
        "signature_id": data.get("signature_id"),
        "signature_name": data.get("signature_name"),
        "action": data.get("action"),
    }


@_register(SourceType.ENDPOINT)
def _normalize_endpoint(data: dict) -> dict:
    return {
        "process_name": data.get("process_name"),
        "process_id": data.get("process_id"),
        "command_line": data.get("command_line"),
        "file_path": data.get("file_path"),
    }


@_register(SourceType.PROXY)
def _normalize_proxy(data: dict) -> dict:
    return {
        "url": data.get("url"),
        "http_method": data.get("http_method"),
        "status_code": data.get("status_code"),
        "user_agent": data.get("user_agent"),
    }


@_register(SourceType.GENERIC)
def _normalize_generic(data: dict) -> dict:
    return {
        "message": data.get("message"),
    }


def normalize(data: dict) -> dict:
    source_type = data.get("source_type", "generic")
    if isinstance(source_type, SourceType):
        source_type = source_type.value
    normalizer = NORMALIZERS.get(source_type, NORMALIZERS["generic"])
    return normalizer(data)
