from pathlib import Path

DEFAULT_STORAGE_PATH = Path.home() / ".alarm_clock" / "alarms.json"
DEFAULT_SNOOZE_MINUTES = 5
POLL_INTERVAL_SECONDS = 30
TIME_FORMAT = "%H:%M"
DATETIME_FORMAT = "%Y-%m-%dT%H:%M:%S"
