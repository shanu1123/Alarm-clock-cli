import pytest
from alarm_clock.validators import parse_time, validate_label, validate_snooze_minutes


class TestParseTime:
    def test_valid(self):
        dt = parse_time("07:30")
        assert dt.hour == 7 and dt.minute == 30

    def test_invalid_format(self):
        with pytest.raises(ValueError, match="HH:MM"):
            parse_time("7:30")

    def test_letters(self):
        with pytest.raises(ValueError):
            parse_time("ab:cd")

    def test_out_of_range_hour(self):
        with pytest.raises(ValueError):
            parse_time("25:00")

    def test_out_of_range_minute(self):
        with pytest.raises(ValueError):
            parse_time("12:61")


class TestValidateLabel:
    def test_valid(self):
        assert validate_label("  Wake up  ") == "Wake up"

    def test_empty(self):
        with pytest.raises(ValueError, match="empty"):
            validate_label("   ")

    def test_too_long(self):
        with pytest.raises(ValueError, match="100"):
            validate_label("x" * 101)


class TestValidateSnoozeMins:
    def test_valid(self):
        assert validate_snooze_minutes(10) == 10

    def test_zero(self):
        with pytest.raises(ValueError):
            validate_snooze_minutes(0)

    def test_over_limit(self):
        with pytest.raises(ValueError):
            validate_snooze_minutes(61)
