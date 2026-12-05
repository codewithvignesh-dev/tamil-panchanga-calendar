# Tamil Panchanga Calendar

[![Tests](https://github.com/codewithvignesh-dev/tamil-panchanga-calendar/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/codewithvignesh-dev/tamil-panchanga-calendar/actions/workflows/tests.yml)
[![Publish](https://github.com/codewithvignesh-dev/tamil-panchanga-calendar/actions/workflows/publish.yml/badge.svg?branch=main)](https://github.com/codewithvignesh-dev/tamil-panchanga-calendar/actions/workflows/publish.yml)
[![PyPI](https://img.shields.io/pypi/v/tamil-panchanga-calendar.svg)](https://pypi.org/project/tamil-panchanga-calendar/)
[![Python](https://img.shields.io/pypi/pyversions/tamil-panchanga-calendar.svg)](https://pypi.org/project/tamil-panchanga-calendar/)
[![License](https://img.shields.io/pypi/l/tamil-panchanga-calendar.svg)](LICENSE)

Tamil solar dates and daily Panchangam calculations for Python, with Tamil
and English names and configurable location/timezone support.

## Install

```bash
python -m pip install tamil-panchanga-calendar
```

## Quick start

Copy and run this one-liner:

```bash
python -c "from tamil_panchanga_calendar import TamilCalendar; print(TamilCalendar.from_date('2026-12-05'))"
```

Example:

```text
19 கார்த்திகை பராபவ சனிக்கிழமை
```

Get the full Tamil date and Panchangam as a dictionary with one line:

```bash
python -c "from tamil_panchanga_calendar import TamilCalendar; print(TamilCalendar.from_date('2026-12-05').as_dict())"
```

## What's included

- Tamil day, month, 60-year-cycle year, and Thiruvalluvar year
- Tamil and English month, year, and weekday names
- Sunrise-based tithi, paksha, vaara, nakshatra, yoga, and karana
- Local sunrise, sunset, and ending times for tithi, nakshatra, yoga, and karana
- Sidereal Sun position, Rasi, and Sankranti calculations
- Tamil year-cycle utilities without the former 1900–2100 restriction

## Panchangam API

`TamilCalendar.from_date()` returns a `TamilDate`. Panchangam values are
available on `result.panchangam`:

```python
from tamil_panchanga_calendar import TamilCalendar

result = TamilCalendar.from_date("2026-12-05")
panchangam = result.panchangam

print(result.tamil_full_date)
print(panchangam.tithi_name_ta, panchangam.paksha_name_ta)
print(panchangam.vara_name_ta, panchangam.nakshatra_name_ta)
print(panchangam.yoga_name_ta, panchangam.karana_name_ta)
print("Sunrise:", panchangam.sunrise)
print("Sunset:", panchangam.sunset)
print("Tithi ends:", panchangam.tithi_ends_at)
print(panchangam.as_dict())
```

The Panchangam values are calculated for the local sunrise. `as_dict()` on a
`TamilDate` includes the Panchangam data as a nested `panchangam` object.

## Location and timezone

Sunrise, sunset, and the Tamil solar-date cutoff use Chennai by default:

- Timezone: `Asia/Kolkata`
- Latitude: `13.0827`
- Longitude: `80.2707`

Pass coordinates and an IANA timezone for another location:

```python
from tamil_panchanga_calendar import TamilCalendar

result = TamilCalendar.from_date(
    "2026-12-05",
    timezone_name="Europe/London",
    latitude=51.5072,
    longitude=-0.1276,
)
print(result, result.panchangam.sunrise, result.panchangam.sunset)
```

An aware `datetime` input is converted to the requested timezone before its
calendar date is selected. A naive `datetime` keeps its written date.

## Tamil month and year rules

The Tamil solar month changes at the Sun's sidereal Rasi ingress. If the
ingress is after local sunset, the new Tamil month begins on the following
date. The same cutoff is used for the Tamil year transition.

The 60-year cycle utilities accept Gregorian years 1–9999, the range
representable by Python's `datetime`. Astronomical date calculations are also
subject to the supported range of Swiss Ephemeris.

## More examples

### Tamil date fields

```python
from tamil_panchanga_calendar import TamilCalendar

date = TamilCalendar.from_date("2026-12-05")
print(date.day, date.month_name_ta, date.year_name_ta)
print(date.weekday_name_ta, date.weekday_name_en)
print(date.thiruvalluvar_year)
```

### Next Sankranti

```python
from datetime import datetime, timezone
from tamil_panchanga_calendar import next_sankranti

next_ingress = next_sankranti(datetime(2026, 9, 1, tzinfo=timezone.utc))
print(next_ingress.month_name_ta, next_ingress.datetime_utc)
```

### Tamil year cycle

```python
from tamil_panchanga_calendar import get_year_for_gregorian

year = get_year_for_gregorian(2200)
print(year.name_ta, year.name_en, year.number)
```

## Calculation notes

This package uses Swiss Ephemeris with Lahiri ayanamsha. Daily Panchangam
values are evaluated at local sunrise; solar-month and Tamil-year changes use
the local-sunset rule above. Regional almanacs may use different ayanamsha,
locations, or day-boundary conventions, so results can differ.

The calculations are provided for software use and are not an official
religious calendar. Verify against the intended Thirukanitha/reference
Panchangam before relying on ceremonial timings.

## Development and tests

Requires Python 3.10 or later.

```bash
git clone https://github.com/codewithvignesh-dev/tamil-panchanga-calendar.git
cd tamil-panchanga-calendar
python -m venv .venv
```

Activate the environment (`.venv\Scripts\Activate.ps1` in PowerShell), then:

```bash
python -m pip install -e ".[test]"
python -m pytest
python -m build
python -m twine check dist/*
```

GitHub Actions runs tests on Python 3.10–3.13. The suite includes a
365-consecutive-day Tamil date/Panchangam continuity check, date-boundary
regressions, leap dates, location/timezone cases, and Sankranti coverage.
The **Tests** badge above reports the latest CI workflow result.

## Automatic releases

A push to `main` whose commit message contains `release` triggers the publish
workflow. It runs tests, builds and validates the distributions, publishes to
PyPI using trusted publishing (OIDC), then creates a GitHub Release with the
wheel and source archive. No manual upload is needed.

Before the first release, configure the PyPI Trusted Publisher once for this
repository: owner `codewithvignesh-dev`, repository
`tamil-panchanga-calendar`, workflow `publish.yml`, environment `pypi`.
Update the project version and changelog before the release commit. The
**Publish** badge above reports the latest publish workflow result.

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution and release details.

## License

MIT. See [LICENSE](LICENSE).
