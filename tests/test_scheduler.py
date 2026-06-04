from datetime import datetime
import pytest
from alarm_clock.models import Alarm
from alarm_clock.storage import Storage
from alarm_clock.scheduler import Scheduler


@pytest.fixture
def tmp_storage(tmp_path):
    return Storage(path=tmp_path / "alarms.json")


def now_at(h: int, m: int) -> datetime:
    return datetime.now().replace(hour=h, minute=m, second=0, microsecond=0)


class TestSchedulerTick:
    def test_triggers_due_alarm(self, tmp_storage, capsys):
        a = Alarm(time="09:00", label="Morning", repeat="once")
        tmp_storage.add(a)
        scheduler = Scheduler(tmp_storage)
        scheduler._tick(now_at(9, 0))
        out = capsys.readouterr().out
        assert "ALARM" in out
        assert "Morning" in out

    def test_does_not_trigger_disabled(self, tmp_storage, capsys):
        a = Alarm(time="09:00", label="Off", enabled=False)
        tmp_storage.add(a)
        Scheduler(tmp_storage)._tick(now_at(9, 0))
        assert "ALARM" not in capsys.readouterr().out

    def test_no_alarms_prints_status(self, tmp_storage, capsys):
        Scheduler(tmp_storage)._tick(now_at(9, 0))
        assert "none due" in capsys.readouterr().out

    def test_once_alarm_disabled_post_tick(self, tmp_storage):
        a = Alarm(time="09:00", label="Once", repeat="once")
        tmp_storage.add(a)
        Scheduler(tmp_storage)._tick(now_at(9, 0))
        updated = tmp_storage.get_by_id(a.id)
        assert updated.enabled is False

    def test_daily_alarm_stays_enabled_post_tick(self, tmp_storage):
        a = Alarm(time="09:00", label="Daily", repeat="daily")
        tmp_storage.add(a)
        Scheduler(tmp_storage)._tick(now_at(9, 0))
        assert tmp_storage.get_by_id(a.id).enabled is True
