from enum import Enum


class AccessState(Enum):
    """Single source of truth for workspace access."""

    BLOCKED = "BLOCKED"
    APPROVED = "APPROVED"
