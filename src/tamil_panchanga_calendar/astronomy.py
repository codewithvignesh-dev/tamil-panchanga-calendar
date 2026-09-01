"""
Astronomical calculations used by the Tamil Panchanga Calendar.

This module provides a small abstraction around Swiss Ephemeris.

The calendar itself should not directly depend on the low-level
Swiss Ephemeris API. All astronomical calculations should go through
this module.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timezone
from typing import Final

import swisseph as swe


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_AYANAMSHA: Final[int] = swe.SIDM_LAHIRI

SUN: Final[int] = swe.SUN

SIDEREAL_FLAGS: Final[int] = (
    swe.FLG_SWIEPH
    | swe.FLG_SIDEREAL
)


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------


class AstronomyError(RuntimeError):
    """Raised when an astronomical calculation fails."""


# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class SolarPosition:
    """
    Represents the Sun's astronomical position.

    Attributes
    ----------
    julian_day:
        Julian Day in Universal Time.

    longitude:
        Sidereal ecliptic longitude in degrees.

    latitude:
        Ecliptic latitude in degrees.

    distance:
        Distance from Earth in astronomical units.

    speed_longitude:
        Daily motion of the Sun in degrees/day.
    """

    julian_day: float
    longitude: float
    latitude: float
    distance: float
    speed_longitude: float

    @property
    def rasi_index(self) -> int:
        """
        Return the zero-based Rasi index.

        0 = Mesha
        1 = Vrishabha
        ...
        11 = Meena
        """

        return int(self.longitude // 30.0)

    @property
    def rasi_number(self) -> int:
        """
        Return the one-based Rasi number.

        1 = Mesha
        2 = Vrishabha
        ...
        12 = Meena
        """

        return self.rasi_index + 1

    @property
    def degrees_in_rasi(self) -> float:
        """
        Return the Sun's degree within the current Rasi.

        Example:

        123.5° longitude -> 3.5° in Simha.
        """

        return self.longitude % 30.0

    @property
    def normalized_longitude(self) -> float:
        """Return longitude normalized to 0-360 degrees."""

        return normalize_longitude(self.longitude)


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------


def normalize_longitude(longitude: float) -> float:
    """
    Normalize an ecliptic longitude to the range [0, 360).

    Examples
    --------
    >>> normalize_longitude(370)
    10.0

    >>> normalize_longitude(-10)
    350.0
    """

    return float(longitude % 360.0)


def julian_day_from_datetime(value: datetime) -> float:
    """
    Convert a Python datetime to Julian Day UT.

    Naive datetimes are interpreted as UTC.

    Timezone-aware datetimes are converted to UTC before conversion.

    Parameters
    ----------
    value:
        Python datetime.

    Returns
    -------
    float
        Julian Day.
    """

    if not isinstance(value, datetime):
        raise TypeError(
            f"value must be datetime, got {type(value).__name__}"
        )

    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    else:
        value = value.astimezone(timezone.utc)

    return swe.julday(
        value.year,
        value.month,
        value.day,
        value.hour
        + value.minute / 60.0
        + value.second / 3600.0
        + value.microsecond / 3_600_000_000.0,
    )


def julian_day_from_date(
    value: date,
    *,
    hour: float = 0.0,
) -> float:
    """
    Convert a Gregorian date to Julian Day UT.

    Parameters
    ----------
    value:
        Gregorian date.

    hour:
        Fractional hour in UT.

    Returns
    -------
    float
        Julian Day.
    """

    if not isinstance(value, date):
        raise TypeError(
            f"value must be date, got {type(value).__name__}"
        )

    if not 0.0 <= hour < 24.0:
        raise ValueError(
            "hour must be between 0.0 and less than 24.0"
        )

    return swe.julday(
        value.year,
        value.month,
        value.day,
        hour,
    )


def datetime_from_julian_day(
    julian_day: float,
) -> datetime:
    """
    Convert a Julian Day UT to a timezone-aware UTC datetime.

    Parameters
    ----------
    julian_day:
        Julian Day.

    Returns
    -------
    datetime
        UTC datetime.
    """

    if not isinstance(julian_day, (int, float)):
        raise TypeError(
            "julian_day must be a number"
        )

    year, month, day, hour = swe.revjul(
        float(julian_day),
        swe.GREG_CAL,
    )

    hour_int = int(hour)

    minute_float = (hour - hour_int) * 60.0
    minute_int = int(minute_float)

    second_float = (minute_float - minute_int) * 60.0
    second_int = int(second_float)

    microsecond = int(
        round((second_float - second_int) * 1_000_000)
    )

    # Handle floating-point rollover.
    if microsecond >= 1_000_000:
        microsecond -= 1_000_000
        second_int += 1

    if second_int >= 60:
        second_int -= 60
        minute_int += 1

    if minute_int >= 60:
        minute_int -= 60
        hour_int += 1

    if hour_int >= 24:
        hour_int = 23
        minute_int = 59
        second_int = 59
        microsecond = 999999

    return datetime(
        year,
        month,
        day,
        hour_int,
        minute_int,
        second_int,
        microsecond,
        tzinfo=timezone.utc,
    )


# ---------------------------------------------------------------------------
# Sidereal configuration
# ---------------------------------------------------------------------------


def set_ayanamsha(
    ayanamsha: int = DEFAULT_AYANAMSHA,
) -> None:
    """
    Configure the Swiss Ephemeris sidereal mode.

    Parameters
    ----------
    ayanamsha:
        Swiss Ephemeris sidereal mode.

    By default, Lahiri ayanamsha is used.
    """

    try:
        swe.set_sid_mode(ayanamsha)
    except Exception as exc:
        raise AstronomyError(
            f"Unable to configure sidereal mode: {ayanamsha!r}"
        ) from exc


# ---------------------------------------------------------------------------
# Sun calculations
# ---------------------------------------------------------------------------


def sun_position(
    julian_day: float,
    *,
    ayanamsha: int = DEFAULT_AYANAMSHA,
) -> SolarPosition:
    """
    Calculate the Sun's sidereal ecliptic position.

    Parameters
    ----------
    julian_day:
        Julian Day UT.

    ayanamsha:
        Swiss Ephemeris sidereal mode.

    Returns
    -------
    SolarPosition
        Calculated sidereal solar position.

    Notes
    -----
    The returned longitude is in the range [0, 360).

    Swiss Ephemeris performs the sidereal calculation directly using
    ``FLG_SIDEREAL`` rather than manually subtracting ayanamsha.
    """

    if not isinstance(julian_day, (int, float)):
        raise TypeError(
            "julian_day must be a number"
        )

    set_ayanamsha(ayanamsha)

    try:
        result, _flags = swe.calc_ut(
            float(julian_day),
            SUN,
            SIDEREAL_FLAGS,
        )
    except Exception as exc:
        raise AstronomyError(
            "Unable to calculate the Sun's position"
        ) from exc

    if len(result) < 6:
        raise AstronomyError(
            "Swiss Ephemeris returned an incomplete Sun position"
        )

    return SolarPosition(
        julian_day=float(julian_day),
        longitude=normalize_longitude(result[0]),
        latitude=float(result[1]),
        distance=float(result[2]),
        speed_longitude=float(result[3]),
    )


def sun_position_at(
    value: datetime,
    *,
    ayanamsha: int = DEFAULT_AYANAMSHA,
) -> SolarPosition:
    """
    Calculate the Sun's sidereal position at a datetime.

    Parameters
    ----------
    value:
        Python datetime.

    Returns
    -------
    SolarPosition
    """

    jd = julian_day_from_datetime(value)

    return sun_position(
        jd,
        ayanamsha=ayanamsha,
    )


def sun_position_on(
    value: date,
    *,
    hour: float = 0.0,
    ayanamsha: int = DEFAULT_AYANAMSHA,
) -> SolarPosition:
    """
    Calculate the Sun's sidereal position for a Gregorian date.

    Parameters
    ----------
    value:
        Gregorian date.

    hour:
        UT hour.

    Returns
    -------
    SolarPosition
    """

    jd = julian_day_from_date(
        value,
        hour=hour,
    )

    return sun_position(
        jd,
        ayanamsha=ayanamsha,
    )


def sun_longitude(
    value: datetime | date | float,
    *,
    ayanamsha: int = DEFAULT_AYANAMSHA,
) -> float:
    """
    Return the Sun's sidereal longitude.

    Parameters
    ----------
    value:
        One of:

        - ``datetime``
        - ``date``
        - Julian Day ``float``

    Returns
    -------
    float
        Sidereal longitude in degrees, [0, 360).
    """

    if isinstance(value, datetime):
        return sun_position_at(
            value,
            ayanamsha=ayanamsha,
        ).longitude

    if isinstance(value, datetime):
        return sun_position_at(
            value,
            ayanamsha=ayanamsha,
        ).longitude

    if isinstance(value, date):
        return sun_position_on(
            value,
            ayanamsha=ayanamsha,
        ).longitude

    if isinstance(value, (int, float)):
        return sun_position(
            float(value),
            ayanamsha=ayanamsha,
        ).longitude

    raise TypeError(
        "value must be datetime, date, or Julian Day"
    )


def sun_rasi(
    value: datetime | date | float,
    *,
    ayanamsha: int = DEFAULT_AYANAMSHA,
) -> int:
    """
    Return the Sun's current Rasi number.

    Returns
    -------
    int
        1 through 12.
    """

    longitude = sun_longitude(
        value,
        ayanamsha=ayanamsha,
    )

    return int(longitude // 30.0) + 1


def sun_degree_in_rasi(
    value: datetime | date | float,
    *,
    ayanamsha: int = DEFAULT_AYANAMSHA,
) -> float:
    """
    Return the Sun's degree within its current Rasi.

    Returns
    -------
    float
        Degree from 0.0 up to less than 30.0.
    """

    longitude = sun_longitude(
        value,
        ayanamsha=ayanamsha,
    )

    return longitude % 30.0


__all__ = [
    "AstronomyError",
    "SolarPosition",
    "normalize_longitude",
    "julian_day_from_datetime",
    "julian_day_from_date",
    "datetime_from_julian_day",
    "set_ayanamsha",
    "sun_position",
    "sun_position_at",
    "sun_position_on",
    "sun_longitude",
    "sun_rasi",
    "sun_degree_in_rasi",
]