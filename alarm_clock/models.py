from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Literal

from .constants import DATETIME_FORMAT, TIME_FORMAT

RepeatType = Literal["once", "daily"]


@dataclass
class Alarm:
    time: str                          # "HH:MM"
    label: str
    repeat: RepeatType = "once"
    enabled: bool = True
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    created_at: str = field(default_factory=lambda: datetime.now().strftime(DATETIME_FORMAT))
    last_triggered_at: str | None = None   # ISO datetime string
    snooze_until: str | None = None        # ISO datetime string
    triggered_date: str | None = None      # "YYYY-MM-DD" for once alarms

    # ------------------------------------------------------------------ #
    # Domain logic                                                         #
    # ------------------------------------------------------------------ #

    def is_due(self, now: datetime) -> bool:
        if not self.enabled:
            return False

        # Respect snooze
        if self.snooze_until:
            snooze_dt = datetime.strptime(self.snooze_until, DATETIME_FORMAT)
            if now < snooze_dt:
                return False

        alarm_hm = datetime.strptime(self.time, TIME_FORMAT)
        if now.hour != alarm_hm.hour or now.minute != alarm_hm.minute:
            return False

        # Prevent re-triggering within the same minute
        if self.last_triggered_at:
            last = datetime.strptime(self.last_triggered_at, DATETIME_FORMAT)
            if last.date() == now.date() and last.hour == now.hour and last.minute == now.minute:
                return False

        # Once alarm: skip if already triggered today (or ever)
        if self.repeat == "once" and self.triggered_date == now.strftime("%Y-%m-%d"):
            return False

        return True

    def mark_triggered(self, now: datetime) -> None:
        self.last_triggered_at = now.strftime(DATETIME_FORMAT)
        self.snooze_until = None
        if self.repeat == "once":
            self.triggered_date = now.strftime("%Y-%m-%d")
            self.enabled = False

    def snooze(self, minutes: int, now: datetime) -> None:
        self.snooze_until = (now + timedelta(minutes=minutes)).strftime(DATETIME_FORMAT)

    def ring(self) -> None:
        print("\a", end="", flush=True)
        border = "=" * 40
        print(f"\n{border}")
        print(f"  🔔  ALARM: {self.label}  [{self.time}]  (id: {self.id})")
        print(f"{border}\n")

    # ------------------------------------------------------------------ #
    # Serialisation helpers                                                #
    # ------------------------------------------------------------------ #

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "time": self.time,
            "label": self.label,
            "repeat": self.repeat,
            "enabled": self.enabled,
            "created_at": self.created_at,
            "last_triggered_at": self.last_triggered_at,
            "snooze_until": self.snooze_until,
            "triggered_date": self.triggered_date,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Alarm":
        return cls(
            id=data["id"],
            time=data["time"],
            label=data["label"],
            repeat=data.get("repeat", "once"),
            enabled=data.get("enabled", True),
            created_at=data.get("created_at", ""),
            last_triggered_at=data.get("last_triggered_at"),
            snooze_until=data.get("snooze_until"),
            triggered_date=data.get("triggered_date"),
        )
