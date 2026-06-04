import json
import pytest
from pathlib import Path
from alarm_clock.storage import Storage
from alarm_clock.models import Alarm


@pytest.fixture
def tmp_storage(tmp_path):
    return Storage(path=tmp_path / "alarms.json")


def make_alarm(**kwargs) -> Alarm:
    return Alarm(time="08:00", label="Test", **kwargs)


class TestStorage:
    def test_load_empty(self, tmp_storage):
        assert tmp_storage.load() == []

    def test_add_and_load(self, tmp_storage):
        a = make_alarm()
        tmp_storage.add(a)
        loaded = tmp_storage.load()
        assert len(loaded) == 1
        assert loaded[0].id == a.id

    def test_delete_existing(self, tmp_storage):
        a = make_alarm()
        tmp_storage.add(a)
        assert tmp_storage.delete(a.id) is True
        assert tmp_storage.load() == []

    def test_delete_nonexistent(self, tmp_storage):
        assert tmp_storage.delete("doesnotexist") is False

    def test_update(self, tmp_storage):
        a = make_alarm()
        tmp_storage.add(a)
        a.enabled = False
        tmp_storage.update(a)
        assert tmp_storage.get_by_id(a.id).enabled is False

    def test_corrupted_json(self, tmp_path):
        p = tmp_path / "alarms.json"
        p.write_text("{bad json", encoding="utf-8")
        s = Storage(path=p)
        assert s.load() == []

    def test_corrupted_non_list(self, tmp_path):
        p = tmp_path / "alarms.json"
        p.write_text('{"key": "value"}', encoding="utf-8")
        s = Storage(path=p)
        assert s.load() == []
