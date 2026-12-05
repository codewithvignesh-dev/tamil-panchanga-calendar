from datetime import datetime, timedelta, timezone
from importlib.metadata import version

import pytest

from tamil_panchanga_calendar import (
    __version__,
    TamilCalendar,
    TamilCalendarError,
)
from tamil_panchanga_calendar.astronomy import (
    datetime_from_julian_day,
    julian_day_from_datetime,
)


def test_aware_datetime_uses_requested_timezone_for_calendar_date():
    instant = datetime(2026, 12, 5, 20, tzinfo=timezone.utc)

    result = TamilCalendar.from_date(
        instant,
        timezone_name="Asia/Kolkata",
    )

    assert result.gregorian_date.isoformat() == "2026-12-06"
    assert result.day == 20
    assert result.month_name_en == "Karthigai"


def test_date_string_requires_iso_calendar_format():
    with pytest.raises(TamilCalendarError, match="Expected YYYY-MM-DD"):
        TamilCalendar.from_date("20261205")


def test_julian_day_roundtrip_preserves_time_near_midnight():
    value = datetime(
        2026,
        12,
        31,
        23,
        59,
        59,
        999000,
        tzinfo=timezone.utc,
    )

    result = datetime_from_julian_day(julian_day_from_datetime(value))

    assert abs(result - value) < timedelta(milliseconds=1)


def test_julian_day_rejects_non_finite_values():
    with pytest.raises(ValueError, match="must be finite"):
        datetime_from_julian_day(float("nan"))


def test_source_and_distribution_versions_match():
    assert __version__ == version("tamil-panchanga-calendar")