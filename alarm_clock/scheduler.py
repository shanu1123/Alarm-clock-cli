import time
from datetime import datetime

from .storage import Storage
from .constants import POLL_INTERVAL_SECONDS


class Scheduler:
    def __init__(self, storage: Storage) -> None:
        self.storage = storage

    def run(self) -> None:
        print("Alarm scheduler running. Press Ctrl+C to stop.\n")
        try:
            while True:
                self._tick(datetime.now())
                time.sleep(POLL_INTERVAL_SECONDS)
        except KeyboardInterrupt:
            print("\nScheduler stopped.")

    def _tick(self, now: datetime) -> None:
        alarms = self.storage.get_all()
        triggered_any = False
        for alarm in alarms:
            if alarm.is_due(now):
                alarm.ring()
                alarm.mark_triggered(now)
                self.storage.update(alarm)
                triggered_any = True
        if not triggered_any:
            print(f"[{now.strftime('%H:%M:%S')}] Checking alarms... none due.", end="\r")
