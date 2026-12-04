import os
from Backend.app import create_app
from Backend.app.core.auth import hash_password
from Backend.app.models.correlation_rule import CorrelationRule
from Backend.app.models.user import ADMIN, User

DEFAULT_RULES = [
    {
        "name": "SSH Brute Force Threshold",
        "description": "Triggers when 5 or more login failures occur from one IP within 5 minutes.",
        "enabled": True,
        "severity": "high",
        "rule_type": "threshold",
        "source_type": "auth",
        "event_type": "login_failure",
        "conditions": {
            "group_by": "source_ip",
            "threshold": 5,
            "window_seconds": 300,
            "cooldown_seconds": 300,
        },
    },
    {
        "name": "Brute Force Followed by Compromise",
        "description": "Detects 5 failed logins followed by a successful login from the same IP.",
        "enabled": True,
        "severity": "critical",
        "rule_type": "sequence",
        "source_type": "auth",
        "conditions": {
            "group_by": "source_ip",
            "window_seconds": 300,
            "cooldown_seconds": 300,
            "steps": [
                {"event_type": "login_failure", "count": 5},
                {"event_type": "login_success", "count": 1},
            ],
        },
    },
    {
        "name": "Horizontal Port Scan",
        "description": "Detects a single source IP probing 10 or more distinct destination ports.",
        "enabled": True,
        "severity": "medium",
        "rule_type": "aggregation",
        "source_type": "firewall",
        "conditions": {
            "group_by": "source_ip",
            "distinct_field": "dest_port",
            "threshold": 10,
            "window_seconds": 120,
            "cooldown_seconds": 300,
        },
    },
]


def seed() -> None:
    app = create_app()
    with app.app_context():
        admin_username = os.getenv("SEED_ADMIN_USER", "admin")
        admin_password = os.getenv("SEED_ADMIN_PASSWORD", "Admin123!ChangeMe")

        if not User.objects(username=admin_username).first():
            User(
                username=admin_username,
                password_hash=hash_password(admin_password),
                role=ADMIN,
                is_active=True,
            ).save()
            print(f"[+] Created admin user '{admin_username}'")
        else:
            print(f"[=] Admin user '{admin_username}' already exists")

        for rule_data in DEFAULT_RULES:
            if not CorrelationRule.objects(name=rule_data["name"]).first():
                CorrelationRule(**rule_data).save()
                print(f"[+] Seeded rule: {rule_data['name']}")
            else:
                print(f"[=] Rule already exists: {rule_data['name']}")


if __name__ == "__main__":
    seed()
