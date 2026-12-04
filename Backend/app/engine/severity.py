import re

HIGH_SEVERITY_EVENT_TYPES = frozenset({
    "privilege_escalation",
    "data_exfiltration",
    "c2_communication",
    "reverse_shell",
})

MEDIUM_SEVERITY_EVENT_TYPES = frozenset({
    "login_failure",
    "port_scan",
    "firewall_deny",
    "ids_alert",
})

CRITICAL_PATTERNS = [
    re.compile(r"privilege.?escalat", re.IGNORECASE),
    re.compile(r"ransomware", re.IGNORECASE),
    re.compile(r"c2.?beacon", re.IGNORECASE),
    re.compile(r"data.?exfil", re.IGNORECASE),
]

HIGH_PATTERNS = [
    re.compile(r"brute.?force", re.IGNORECASE),
    re.compile(r"lateral.?movement", re.IGNORECASE),
    re.compile(r"reverse.?shell", re.IGNORECASE),
    re.compile(r"credential.?dump", re.IGNORECASE),
]

MEDIUM_PATTERNS = [
    re.compile(r"failed.?password", re.IGNORECASE),
    re.compile(r"invalid.?user", re.IGNORECASE),
    re.compile(r"unauthorized", re.IGNORECASE),
    re.compile(r"denied", re.IGNORECASE),
]

LOW_PATTERNS = [
    re.compile(r"timeout", re.IGNORECASE),
    re.compile(r"warning", re.IGNORECASE),
]


def _build_searchable_text(data: dict) -> str:
    """Concatenate event_type, message, and key normalized fields for regex matching."""
    parts = [
        str(data.get("event_type", "")),
        str(data.get("message", "")),
        str(data.get("signature_name", "")),
        str(data.get("command_line", "")),
        str(data.get("failure_reason", "")),
    ]
    return " ".join(p for p in parts if p)


def classify_severity(data: dict) -> str:
    event_type = data.get("event_type", "")

    # Fast path: check event type directly
    if event_type in HIGH_SEVERITY_EVENT_TYPES:
        return "high"
    if event_type in MEDIUM_SEVERITY_EVENT_TYPES:
        return "medium"

    # Slow path: regex against content
    searchable = _build_searchable_text(data)

    for pattern in CRITICAL_PATTERNS:
        if pattern.search(searchable):
            return "critical"
    for pattern in HIGH_PATTERNS:
        if pattern.search(searchable):
            return "high"
    for pattern in MEDIUM_PATTERNS:
        if pattern.search(searchable):
            return "medium"
    for pattern in LOW_PATTERNS:
        if pattern.search(searchable):
            return "low"

    return "info"  # Default
