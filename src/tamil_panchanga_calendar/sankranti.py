"""
Sankranti calculations for the Tamil Panchanga Calendar.

Sankranti is the moment when the sidereal Sun enters a new Rasi.

Tamil solar months are based on these solar transitions:

    Mesha      -> Chithirai
    Vrishabha  -> Vaikasi
    Mithuna    -> Aani
    Karkata    -> Aadi
    Simha      -> Aavani
    Kanya      -> Purattasi
    Tula       -> Aippasi
    Vrischika  -> Karthigai
    Dhanus     -> Margazhi
    Makara     -> Thai
    Kumbha     -> Maasi
    Meena      -> Panguni

The calculations in this module use Swiss Ephemeris and sidereal
longitude.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from .astronomy import (
    DEFAULT_AYANAMSHA,
    AstronomyError,
    sun_longitude,
)
from .constants import (
    Rasi,
    TamilMonthInfo,
    TAMIL_MONTH_BY_RASI,
)


class SankrantiError(RuntimeError):
    """Raised when a Sankranti calculation fails."""


@dataclass(frozen=True, slots=True)
class Sankranti:
    """
    Represents a solar ingress into a Rasi.

    Attributes
    ----------
    rasi:
        Rasi entered by the Sun.

    longitude:
        Target sidereal longitude.

    datetime_utc:
        Exact transition time in UTC.

    previous_rasi:
        Rasi occupied before the transition.

    tamil_month:
        Tamil solar month beginning at this transition.
    """

    rasi: Rasi
    longitude: float
    datetime_utc: datetime
    previous_rasi: Rasi
    tamil_month: TamilMonthInfo

    @property
    def julian_day(self) -> float:
        """Return the Julian Day of the Sankranti."""

        from .astronomy import julian_day_from_datetime

        return julian_day_from_datetime(self.datetime_utc)

    @property
    def month_name_ta(self) -> str:
        """Return the Tamil month name."""

        return self.tamil_month.name_ta

    @property
    def month_name_en(self) -> str:
        """Return the English/transliterated Tamil month name."""

        return self.tamil_month.name_en

    def as_dict(self) -> dict[str, object]:
        """Return the Sankranti as a dictionary."""

        return {
            "rasi": self.rasi.name,
            "rasi_number": self.rasi.value,
            "longitude": self.longitude,
            "datetime_utc": self.datetime_utc.isoformat(),
            "previous_rasi": self.previous_rasi.name,
            "tamil_month": {
                "number": self.tamil_month.number,
                "tamil": self.tamil_month.name_ta,
                "english": self.tamil_month.name_en,
            },
        }

    def __str__(self) -> str:
        """Return a readable representation."""

        return (
            f"{self.tamil_month.name_ta} begins at "
            f"{self.datetime_utc.isoformat()}"
        )


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

RASI_SIZE = 30.0

# The Sun takes approximately one year to complete the sidereal zodiac.
# 40 days is comfortably longer than the maximum normal interval between
# two consecutive Sankrantis.
MAX_SEARCH_DAYS = 40

# Scan interval used to locate a bracket around the transition.
SCAN_INTERVAL = timedelta(hours=6)

# Bisection precision.
DEFAULT_PRECISION = timedelta(seconds=1)

# Maximum number of bisection iterations.
MAX_BISECTION_ITERATIONS = 60


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def rasi_target_longitude(rasi: Rasi) -> float:
    """
    Return the sidereal longitude at which the Sun enters a Rasi.

    Examples
    --------
    >>> rasi_target_longitude(Rasi.MESHA)
    0.0

    >>> rasi_target_longitude(Rasi.SIMHA)
    120.0
    """

    if not isinstance(rasi, Rasi):
        raise TypeError(
            f"rasi must be a Rasi instance, got {type(rasi).__name__}"
        )

    return (rasi.value - 1) * RASI_SIZE


def rasi_from_longitude(longitude: float) -> Rasi:
    """
    Convert a sidereal longitude to a Rasi.

    Parameters
    ----------
    longitude:
        Longitude in degrees.

    Returns
    -------
    Rasi
    """

    normalized = longitude % 360.0

    index = int(normalized // RASI_SIZE)

    return Rasi(index + 1)


def previous_rasi(rasi: Rasi) -> Rasi:
    """
    Return the Rasi immediately before the supplied Rasi.
    """

    if not isinstance(rasi, Rasi):
        raise TypeError(
            f"rasi must be a Rasi instance, got {type(rasi).__name__}"
        )

    if rasi.value == 1:
        return Rasi.MEENA

    return Rasi(rasi.value - 1)


def _utc_datetime(value: datetime) -> datetime:
    """
    Normalize a datetime to timezone-aware UTC.
    """

    if not isinstance(value, datetime):
        raise TypeError(
            f"value must be datetime, got {type(value).__name__}"
        )

    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def _signed_angular_difference(
    longitude: float,
    target: float,
) -> float:
    """
    Return the shortest signed angular difference.

    Result is in [-180, 180).

    This is useful because longitudes wrap around at 360 degrees.
    """

    return ((longitude - target + 180.0) % 360.0) - 180.0


def _is_target_crossing(
    first_difference: float,
    second_difference: float,
) -> bool:
    """
    Determine whether a scan interval contains a target crossing.

    The Sun normally moves forward through the zodiac, so we look for
    a transition from negative to positive signed angular difference.

    A small tolerance around zero handles cases where the scan point
    lands almost exactly on the Sankranti.
    """

    epsilon = 1e-10

    if abs(first_difference) <= epsilon:
        return True

    if abs(second_difference) <= epsilon:
        return True

    return first_difference < 0.0 <= second_difference


# ---------------------------------------------------------------------------
# Root refinement
# ---------------------------------------------------------------------------


def _refine_crossing(
    left: datetime,
    right: datetime,
    target_longitude: float,
    *,
    ayanamsha: int,
    precision: timedelta,
) -> datetime:
    """
    Refine a Sankranti crossing using binary search.

    ``left`` must be before the crossing and ``right`` must be after
    the crossing.
    """

    left_difference = _signed_angular_difference(
        sun_longitude(left, ayanamsha=ayanamsha),
        target_longitude,
    )

    right_difference = _signed_angular_difference(
        sun_longitude(right, ayanamsha=ayanamsha),
        target_longitude,
    )

    # If either endpoint is already essentially the answer.
    if abs(left_difference) < 1e-10:
        return left

    if abs(right_difference) < 1e-10:
        return right

    if not (
        left_difference < 0.0 <= right_difference
    ):
        raise SankrantiError(
            "Invalid Sankranti bracket: the interval does not "
            "contain a forward solar crossing."
        )

    for _ in range(MAX_BISECTION_ITERATIONS):
        if right - left <= precision:
            break

        middle = left + (right - left) / 2

        middle_difference = _signed_angular_difference(
            sun_longitude(
                middle,
                ayanamsha=ayanamsha,
            ),
            target_longitude,
        )

        if abs(middle_difference) < 1e-10:
            return middle

        if middle_difference < 0.0:
            left = middle
        else:
            right = middle

    return left + (right - left) / 2


# ---------------------------------------------------------------------------
# Main calculation
# ---------------------------------------------------------------------------


def find_sankranti(
    start: datetime,
    rasi: Rasi,
    *,
    ayanamsha: int = DEFAULT_AYANAMSHA,
    search_days: int = MAX_SEARCH_DAYS,
    precision: timedelta = DEFAULT_PRECISION,
) -> Sankranti:
    """
    Find the next Sankranti into a specific Rasi.

    Parameters
    ----------
    start:
        Start searching from this datetime.

    rasi:
        Rasi whose ingress should be found.

    ayanamsha:
        Swiss Ephemeris sidereal mode.

    search_days:
        Maximum number of days to search.

    precision:
        Desired time precision.

    Returns
    -------
    Sankranti

    Examples
    --------
    >>> from datetime import datetime, timezone
    >>> from .constants import Rasi
    >>> result = find_sankranti(
    ...     datetime(2026, 8, 1, tzinfo=timezone.utc),
    ...     Rasi.SIMHA,
    ... )
    """

    start = _utc_datetime(start)

    if not isinstance(rasi, Rasi):
        raise TypeError(
            f"rasi must be a Rasi instance, got {type(rasi).__name__}"
        )

    if not isinstance(search_days, int) or search_days <= 0:
        raise ValueError(
            "search_days must be a positive integer"
        )

    if precision <= timedelta(0):
        raise ValueError(
            "precision must be greater than zero"
        )

    target = rasi_target_longitude(rasi)

    end = start + timedelta(days=search_days)

    left = start
    left_longitude = sun_longitude(
        left,
        ayanamsha=ayanamsha,
    )

    left_difference = _signed_angular_difference(
        left_longitude,
        target,
    )

    # If we are already extremely close to the target, determine whether
    # this is the current crossing or whether we should continue forward.
    if abs(left_difference) < 1e-8:
        left += timedelta(seconds=1)

        if left >= end:
            raise SankrantiError(
                "Search interval ended while resolving the starting point."
            )

        left_longitude = sun_longitude(
            left,
            ayanamsha=ayanamsha,
        )

        left_difference = _signed_angular_difference(
            left_longitude,
            target,
        )

    current = left

    while current < end:
        next_point = min(
            current + SCAN_INTERVAL,
            end,
        )

        next_longitude = sun_longitude(
            next_point,
            ayanamsha=ayanamsha,
        )

        next_difference = _signed_angular_difference(
            next_longitude,
            target,
        )

        if _is_target_crossing(
            left_difference,
            next_difference,
        ):
            crossing = _refine_crossing(
                current,
                next_point,
                target,
                ayanamsha=ayanamsha,
                precision=precision,
            )

            return Sankranti(
                rasi=rasi,
                longitude=target,
                datetime_utc=crossing,
                previous_rasi=previous_rasi(rasi),
                tamil_month=TAMIL_MONTH_BY_RASI[rasi],
            )

        current = next_point
        left_difference = next_difference

    raise SankrantiError(
        f"Could not find Sankranti into {rasi.name} "
        f"within {search_days} days from {start.isoformat()}."
    )


def next_sankranti(
    start: datetime,
    *,
    ayanamsha: int = DEFAULT_AYANAMSHA,
    search_days: int = MAX_SEARCH_DAYS,
    precision: timedelta = DEFAULT_PRECISION,
) -> Sankranti:
    """
    Find the next Rasi Sankranti after a datetime.

    This determines the next 30-degree sidereal solar boundary.

    Examples
    --------
    >>> from datetime import datetime, timezone
    >>> result = next_sankranti(
    ...     datetime(2026, 9, 1, tzinfo=timezone.utc)
    ... )
    """

    start = _utc_datetime(start)

    longitude = sun_longitude(
        start,
        ayanamsha=ayanamsha,
    )

    current_rasi = rasi_from_longitude(longitude)

    next_rasi_number = (
        current_rasi.value % 12
    ) + 1

    target_rasi = Rasi(next_rasi_number)

    return find_sankranti(
        start,
        target_rasi,
        ayanamsha=ayanamsha,
        search_days=search_days,
        precision=precision,
    )


def sankranti_for_rasi(
    rasi: Rasi,
    year: int,
    *,
    ayanamsha: int = DEFAULT_AYANAMSHA,
    precision: timedelta = DEFAULT_PRECISION,
) -> Sankranti:
    """
    Find the Sankranti for a Rasi during a Gregorian year.

    Parameters
    ----------
    rasi:
        Target Rasi.

    year:
        Gregorian year.

    Returns
    -------
    Sankranti
    """

    if not isinstance(year, int):
        raise TypeError(
            "year must be an integer"
        )

    if year < 1:
        raise ValueError(
            "year must be positive"
        )

    start = datetime(
        year,
        1,
        1,
        tzinfo=timezone.utc,
    )

    return find_sankranti(
        start,
        rasi,
        ayanamsha=ayanamsha,
        search_days=370,
        precision=precision,
    )


def all_sankrantis(
    year: int,
    *,
    ayanamsha: int = DEFAULT_AYANAMSHA,
    precision: timedelta = DEFAULT_PRECISION,
) -> tuple[Sankranti, ...]:
    """
    Calculate all twelve Rasi Sankrantis occurring around a Gregorian year.

    The results are returned in chronological order.

    Parameters
    ----------
    year:
        Gregorian year.

    Returns
    -------
    tuple[Sankranti, ...]
    """

    if not isinstance(year, int):
        raise TypeError(
            "year must be an integer"
        )

    if year < 1:
        raise ValueError(
            "year must be positive"
        )

    results: list[Sankranti] = []

    for rasi in Rasi:
        try:
            result = sankranti_for_rasi(
                rasi,
                year,
                ayanamsha=ayanamsha,
                precision=precision,
            )
        except (SankrantiError, AstronomyError):
            continue

        if result.datetime_utc.year == year:
            results.append(result)

    results.sort(
        key=lambda item: item.datetime_utc
    )

    return tuple(results)


__all__ = [
    "Sankranti",
    "SankrantiError",
    "rasi_target_longitude",
    "rasi_from_longitude",
    "previous_rasi",
    "find_sankranti",
    "next_sankranti",
    "sankranti_for_rasi",
    "all_sankrantis",
]