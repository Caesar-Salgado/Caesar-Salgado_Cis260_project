CRITICAL_KEYWORDS = ("ransomware", "malware", "privilege_escalation", "root_login", "exploit")
HIGH_KEYWORDS = ("brute_force", "sql_injection", "xss", "unauthorized", "intrusion", "port_scan")
MEDIUM_KEYWORDS = ("failed_login", "auth_failure", "blocked", "denied", "anomaly", "suspicious")


def classify_severity(raw: dict) -> str:
    """Assign a baseline severity tier based on event_type, action, and message content."""
    event_type = str(raw.get("event_type", "")).lower()
    message = str(raw.get("message", "")).lower()
    action = str(raw.get("action", "")).lower()
    combined = f"{event_type} {message}"

    if any(word in combined for word in CRITICAL_KEYWORDS):
        return "critical"
    if any(word in combined for word in HIGH_KEYWORDS):
        return "high"
    if any(word in combined for word in MEDIUM_KEYWORDS) or action in ("drop", "deny", "block"):
        return "medium"
    if raw.get("source_type") == "auth" and raw.get("success") is False:
        return "medium"

    return "low"
