import re
from enum import Enum


class RiskLevel(Enum):
    READ   = "READ"
    WRITE  = "WRITE"
    DANGER = "DANGER"


# Patterns that indicate destructive / dangerous operations
DANGER_PATTERN = re.compile(
    r'\b(DELETE|DROP|TRUNCATE|ALTER)\b',
    re.IGNORECASE
)

# Patterns that modify data but aren't outright destructive
WRITE_PATTERN = re.compile(
    r'\b(INSERT|UPDATE|CREATE)\b',
    re.IGNORECASE
)


def classify_sql_risk(sql: str) -> RiskLevel:
    """
    Classify a SQL query into READ, WRITE, or DANGER.

    READ   → SELECT only, no data modification
    WRITE  → INSERT, UPDATE, CREATE
    DANGER → DELETE, DROP, TRUNCATE, ALTER
    """
    cleaned = sql.strip()

    if DANGER_PATTERN.search(cleaned):
        return RiskLevel.DANGER

    if WRITE_PATTERN.search(cleaned):
        return RiskLevel.WRITE

    return RiskLevel.READ


def requires_approval(sql: str) -> bool:
    """Returns True if this SQL needs human approval before execution."""
    return classify_sql_risk(sql) != RiskLevel.READ


def risk_label(risk: RiskLevel) -> str:
    labels = {
        RiskLevel.READ:   "🟢 READ",
        RiskLevel.WRITE:  "🟡 WRITE",
        RiskLevel.DANGER: "🔴 DANGER",
    }
    return labels[risk]
