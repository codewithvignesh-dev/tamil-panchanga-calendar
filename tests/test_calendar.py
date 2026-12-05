from datetime import date, timedelta

import pytest

from tamil_panchanga_calendar import PanchangamError, TamilCalendar


@pytest.mark.parametrize(
    "gregorian_date",
    [
        date(1800, 1, 1),
        date(1900, 1, 1),
        date(2000, 2, 29),
        date(2024, 2, 29),
        date(2200, 12, 31),
    ],
)
def test_calendar_handles_leap_dates_and_years_outside_old_limits(
    gregorian_date,
):
    result = TamilCalendar.from_date(gregorian_date)

    assert result.gregorian_date == gregorian_date
    assert 1 <= result.month <= 12
    assert 1 <= result.day <= 32


def test_solar_month_changes_on_local_sankranti_date():
    before = TamilCalendar.from_date("2026-06-14")
    ingress_day = TamilCalendar.from_date("2026-06-15")

    assert before.month_name_en == "Vaikasi"
    assert ingress_day.month_name_en == "Aani"
    assert ingress_day.day == 1


def test_sankranti_after_sunset_starts_month_on_the_following_date():
    calendar = TamilCalendar()
    dates = [
        calendar.from_date(date(2026, 11, 16) + timedelta(days=offset))
        for offset in range(20)
    ]

    assert [(result.month_name_en, result.day) for result in dates] == [
        ("Aippasi", 30),
        *[("Karthigai", day) for day in range(1, 20)],
    ]
    assert all(result.year_name_en == "Parabhava" for result in dates)


def test_tamil_dates_and_panchangam_are_consistent_for_365_days():
    start = date(2026, 12, 5)
    results = [
        TamilCalendar.from_date(start + timedelta(days=offset))
        for offset in range(365)
    ]

    for offset, result in enumerate(results):
        expected_date = start + timedelta(days=offset)
        assert result.gregorian_date == expected_date
        assert result.weekday == expected_date.weekday()
        assert 1 <= result.month <= 12
        assert 1 <= result.day <= 32

        panchangam = result.panchangam
        assert panchangam is not None
        assert panchangam.sunrise.date() == expected_date
        assert panchangam.sunset.date() == expected_date
        assert panchangam.sunset > panchangam.sunrise
        assert panchangam.vara_name_en == result.weekday_name_en
        assert panchangam.tithi_name_en
        assert panchangam.paksha_name_en
        assert panchangam.nakshatra_name_en
        assert panchangam.yoga_name_en
        assert panchangam.karana_name_en
        assert panchangam.tithi_ends_at > panchangam.sunrise
        assert panchangam.nakshatra_ends_at > panchangam.sunrise
        assert panchangam.yoga_ends_at > panchangam.sunrise
        assert panchangam.karana_ends_at > panchangam.sunrise

        if offset == 0:
            continue

        previous = results[offset - 1]
        if (result.year, result.month) == (previous.year, previous.month):
            assert result.day == previous.day + 1
            continue

        assert result.month == previous.month % 12 + 1
        assert result.day == 1
        if result.month == 1:
            assert result.year == previous.year % 60 + 1
        else:
            assert result.year == previous.year


def test_daily_panchangam_is_calculated_at_local_sunrise():
    result = TamilCalendar.from_date("2026-09-01")
    panchangam = result.panchangam

    assert panchangam is not None
    assert panchangam.sunrise.date() == date(2026, 9, 1)
    assert panchangam.sunset.date() == date(2026, 9, 1)
    assert panchangam.vara_name_en == result.weekday_name_en
    assert panchangam.tithi_ends_at > panchangam.sunrise
    assert panchangam.nakshatra_ends_at > panchangam.sunrise
    assert panchangam.yoga_ends_at > panchangam.sunrise
    assert panchangam.karana_ends_at > panchangam.sunrise

    data = result.as_dict()["panchangam"]
    assert data["tithi_english"] == panchangam.tithi_name_en
    assert data["sunrise"] == panchangam.sunrise.isoformat()


def test_location_changes_sunrise_time():
    chennai = TamilCalendar.from_date("2026-09-01")
    london = TamilCalendar.from_date(
        "2026-09-01",
        timezone_name="Europe/London",
        latitude=51.5072,
        longitude=-0.1276,
    )

    assert chennai.panchangam.sunrise != london.panchangam.sunrise


@pytest.mark.parametrize(
    ("latitude", "longitude"),
    [(91, 0), (0, -181)],
)
def test_rejects_coordinates_outside_geographic_bounds(latitude, longitude):
    with pytest.raises(ValueError):
        TamilCalendar.from_date(
            "2026-09-01",
            latitude=latitude,
            longitude=longitude,
        )


def test_reports_when_sunrise_does_not_exist_for_location():
    with pytest.raises(PanchangamError, match="Sunrise or sunset is unavailable"):
        TamilCalendar.from_date(
            "2026-06-21",
            timezone_name="UTC",
            latitude=90,
            longitude=0,
        )
