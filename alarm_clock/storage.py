import json
from pathlib import Path
from typing import List

from .models import Alarm
from .constants import DEFAULT_STORAGE_PATH


class Storage:
    def __init__(self, path: Path = DEFAULT_STORAGE_PATH) -> None:
        self.path = path

    def _ensure_file(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("[]", encoding="utf-8")

    def load(self) -> List[Alarm]:
        self._ensure_file()
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(raw, list):
                raise ValueError
            return [Alarm.from_dict(item) for item in raw]
        except (json.JSONDecodeError, ValueError, KeyError) as exc:
            print(f"[warn] Alarm file corrupted ({exc}). Starting with empty list.")
            return []

    def save(self, alarms: List[Alarm]) -> None:
        self._ensure_file()
        self.path.write_text(
            json.dumps([a.to_dict() for a in alarms], indent=2),
            encoding="utf-8",
        )

    # ------------------------------------------------------------------ #
    # CRUD convenience                                                     #
    # ------------------------------------------------------------------ #

    def add(self, alarm: Alarm) -> None:
        alarms = self.load()
        alarms.append(alarm)
        self.save(alarms)

    def get_all(self) -> List[Alarm]:
        return self.load()

    def get_by_id(self, alarm_id: str) -> Alarm | None:
        return next((a for a in self.load() if a.id == alarm_id), None)

    def update(self, updated: Alarm) -> bool:
        alarms = self.load()
        for i, a in enumerate(alarms):
            if a.id == updated.id:
                alarms[i] = updated
                self.save(alarms)
                return True
        return False

    def delete(self, alarm_id: str) -> bool:
        alarms = self.load()
        filtered = [a for a in alarms if a.id != alarm_id]
        if len(filtered) == len(alarms):
            return False
        self.save(filtered)
        return True
