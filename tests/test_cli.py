import pytest
from alarm_clock.storage import Storage
from alarm_clock.cli import main
from pathlib import Path


@pytest.fixture
def store(tmp_path):
    return Storage(path=tmp_path / "alarms.json")


def run(args: list[str], store: Storage):
    import sys
    sys.argv = ["alarm_clock"] + args
    main(storage=store)


class TestCLIAdd:
    def test_add_valid(self, store, capsys):
        run(["add", "--time", "07:30", "--label", "Wake up"], store)
        assert len(store.get_all()) == 1
        assert "ok" in capsys.readouterr().out

    def test_add_invalid_time(self, store):
        with pytest.raises(SystemExit):
            run(["add", "--time", "7:30", "--label", "Test"], store)

    def test_add_empty_label(self, store):
        with pytest.raises(SystemExit):
            run(["add", "--time", "07:30", "--label", "  "], store)

    def test_add_duplicate_warns(self, store, capsys):
        run(["add", "--time", "07:30", "--label", "Wake up"], store)
        run(["add", "--time", "07:30", "--label", "Wake up"], store)
        assert "warn" in capsys.readouterr().out


class TestCLIList:
    def test_list_empty(self, store, capsys):
        run(["list"], store)
        assert "No alarms" in capsys.readouterr().out

    def test_list_shows_alarm(self, store, capsys):
        run(["add", "--time", "07:30", "--label", "Morning"], store)
        run(["list"], store)
        assert "Morning" in capsys.readouterr().out


class TestCLIEnableDisable:
    def test_enable_disable(self, store, capsys):
        run(["add", "--time", "07:30", "--label", "X"], store)
        alarm_id = store.get_all()[0].id
        run(["disable", alarm_id], store)
        assert store.get_by_id(alarm_id).enabled is False
        run(["enable", alarm_id], store)
        assert store.get_by_id(alarm_id).enabled is True

    def test_enable_nonexistent(self, store):
        with pytest.raises(SystemExit):
            run(["enable", "badid"], store)


class TestCLIDelete:
    def test_delete_valid(self, store):
        run(["add", "--time", "07:30", "--label", "X"], store)
        alarm_id = store.get_all()[0].id
        run(["delete", alarm_id], store)
        assert store.get_all() == []

    def test_delete_nonexistent(self, store):
        with pytest.raises(SystemExit):
            run(["delete", "badid"], store)


class TestCLISnooze:
    def test_snooze_sets_snooze_until(self, store):
        run(["add", "--time", "07:30", "--label", "X"], store)
        alarm_id = store.get_all()[0].id
        run(["snooze", alarm_id, "--minutes", "10"], store)
        assert store.get_by_id(alarm_id).snooze_until is not None

    def test_snooze_invalid_minutes(self, store):
        run(["add", "--time", "07:30", "--label", "X"], store)
        alarm_id = store.get_all()[0].id
        with pytest.raises(SystemExit):
            run(["snooze", alarm_id, "--minutes", "0"], store)
