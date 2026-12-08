import pytest

from durations import parse_duration


def test_parse_duration_returns_seconds_for_plain_number():
    assert parse_duration("90") == 90


def test_parse_duration_accepts_minutes_and_seconds():
    assert parse_duration("1:30") == 90


def test_parse_duration_treats_empty_string_as_zero():
    assert parse_duration("") == 0


def test_parse_duration_rejects_negative_values():
    with pytest.raises(ValueError):
        parse_duration("-5")


def test_parse_duration_handles_unicode_digits_as_invalid():
    with pytest.raises(ValueError):
        parse_duration("١٢")


def test_parse_duration_accepts_largest_supported_hour_value():
    assert parse_duration("99:59:59") == 359999
