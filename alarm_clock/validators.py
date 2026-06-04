import re
from datetime import datetime
from .constants import TIME_FORMAT


def parse_time(value: str) -> datetime:
    """Parse HH:MM string; raise ValueError with a clear message on failure."""
    if not re.fullmatch(r"\d{2}:\d{2}", value):
        raise ValueError(f"Invalid time format '{value}'. Expected HH:MM (e.g. 07:30).")
    return datetime.strptime(value, TIME_FORMAT)


def validate_label(label: str) -> str:
    stripped = label.strip()
    if not stripped:
        raise ValueError("Label cannot be empty or whitespace.")
    if len(stripped) > 100:
        raise ValueError("Label must be 100 characters or fewer.")
    return stripped


def validate_snooze_minutes(minutes: int) -> int:
    if minutes < 1 or minutes > 60:
        raise ValueError("Snooze duration must be between 1 and 60 minutes.")
    return minutes
