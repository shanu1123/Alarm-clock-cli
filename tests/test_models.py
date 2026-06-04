from datetime import datetime, timedelta
import pytest
from alarm_clock.models import Alarm


def alarm_at(time: str, repeat: str = "once", enabled: bool = True) -> Alarm:
    return Alarm(time=time, label="Test", repeat=repeat, enabled=enabled)


def now_at(h: int, m: int) -> datetime:
    base = datetime.now().replace(hour=h, minute=m, second=0, microsecond=0)
    return base


class TestIsDue:
    def test_due_once(self):
        a = alarm_at("08:00")
        assert a.is_due(now_at(8, 0)) is True

    def test_not_due_wrong_time(self):
        a = alarm_at("08:00")
        assert a.is_due(now_at(9, 0)) is False

    def test_disabled_never_due(self):
        a = alarm_at("08:00", enabled=False)
        assert a.is_due(now_at(8, 0)) is False

    def test_no_retrigger_same_minute(self):
        a = alarm_at("08:00")
        now = now_at(8, 0)
        a.mark_triggered(now)
        assert a.is_due(now) is False

    def test_daily_due_next_day(self):
        a = alarm_at("08:00", repeat="daily")
        now = now_at(8, 0)
        a.mark_triggered(now)
        # Simulate next day same time
        next_day = now + timedelta(days=1)
        a.last_triggered_at = (now - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%S")
        assert a.is_due(next_day) is True

    def test_once_alarm_disabled_after_trigger(self):
        a = alarm_at("08:00", repeat="once")
        now = now_at(8, 0)
        a.mark_triggered(now)
        assert a.enabled is False

    def test_daily_alarm_stays_enabled_after_trigger(self):
        a = alarm_at("08:00", repeat="daily")
        a.mark_triggered(now_at(8, 0))
        assert a.enabled is True


class TestSnooze:
    def test_snooze_prevents_trigger(self):
        a = alarm_at("08:00")
        now = now_at(8, 0)
        a.snooze(5, now)
        # Still at 08:00 but snoozed until 08:05
        assert a.is_due(now) is False

    def test_snooze_cleared_after_trigger(self):
        a = alarm_at("08:00")
        now = now_at(8, 0)
        a.snooze(5, now)
        a.mark_triggered(now + timedelta(minutes=5))
        assert a.snooze_until is None

    def test_snooze_expires_and_alarms(self):
        a = alarm_at("08:05")
        now = now_at(8, 0)
        a.snooze(5, now)
        after_snooze = now_at(8, 5)
        assert a.is_due(after_snooze) is True
