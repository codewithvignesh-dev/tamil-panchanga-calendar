"""
High-level Tamil Calendar API.

Converts Gregorian dates into Tamil solar calendar dates using
sidereal solar positions and Sankranti calculations.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from .astronomy import sun_longitude
from .constants import Rasi
from .date import (
    TamilDate,
    weekday_name_english,
    weekday_name_tamil,
)
from .methods.thirukanitha import ThirukanithaMethod
from .months import get_month_by_rasi
from .years import (
    cycle_position_from_gregorian_year,
    get_year,
    thiruvalluvar_year_from_gregorian,
)


class TamilCalendarError(ValueError):
    """Raised when a Tamil calendar calculation fails."""


class TamilCalendar:
    """
    High-level Tamil solar calendar calculator.

    Parameters
    ----------
    timezone_name:
        IANA timezone name.

    Example
    -------
    >>> result = TamilCalendar.from_date("2026-09-01")
    >>> print(result)
    """

    DEFAULT_TIMEZONE = "Asia/Kolkata"

    def __init__(
        self,
        *,
        timezone_name: str = DEFAULT_TIMEZONE,
    ) -> None:

        self.timezone_name = timezone_name

        try:
            self.timezone = ZoneInfo(timezone_name)
        except Exception as exc:
            raise TamilCalendarError(
                f"Invalid timezone: {timezone_name!r}"
            ) from exc

        self.method = ThirukanithaMethod()

    # ==================================================================
    # PUBLIC API
    # ==================================================================

    @classmethod
    def from_date(
        cls,
        value: str | date | datetime,
        *,
        timezone_name: str = DEFAULT_TIMEZONE,
    ) -> TamilDate:
        """
        Convert a Gregorian date to a Tamil solar date.

        Supported inputs
        ----------------
        - YYYY-MM-DD string
        - datetime.date
        - datetime.datetime
        """

        calendar = cls(
            timezone_name=timezone_name,
        )

        gregorian_date = calendar._parse_date(value)

        return calendar._calculate(gregorian_date)

    # ==================================================================
    # DATE PARSING
    # ==================================================================

    @staticmethod
    def _parse_date(
        value: str | date | datetime,
    ) -> date:

        if isinstance(value, datetime):
            return value.date()

        if isinstance(value, date):
            return value

        if isinstance(value, str):

            value = value.strip()

            if not value:
                raise TamilCalendarError(
                    "Date cannot be empty."
                )

            try:
                return date.fromisoformat(value)

            except ValueError as exc:
                raise TamilCalendarError(
                    "Invalid date format. "
                    "Expected YYYY-MM-DD."
                ) from exc

        raise TypeError(
            "value must be a YYYY-MM-DD string, "
            "datetime.date, or datetime.datetime"
        )

    # ==================================================================
    # MAIN CALCULATION
    # ==================================================================

    def _calculate(
        self,
        gregorian_date: date,
    ) -> TamilDate:

        # --------------------------------------------------------------
        # Calculate Sun position at local noon.
        # --------------------------------------------------------------

        local_noon = datetime(
            gregorian_date.year,
            gregorian_date.month,
            gregorian_date.day,
            12,
            0,
            0,
            tzinfo=self.timezone,
        )

        utc_noon = local_noon.astimezone(timezone.utc)

        longitude = self.method.sun_longitude(
            utc_noon
        )

        # --------------------------------------------------------------
        # Determine current Rasi.
        # --------------------------------------------------------------

        rasi_number = int(longitude // 30.0) + 1

        rasi = Rasi(rasi_number)

        # --------------------------------------------------------------
        # Tamil month.
        # --------------------------------------------------------------

        month_info = get_month_by_rasi(rasi)

        # --------------------------------------------------------------
        # Find the beginning of the current Tamil month.
        # --------------------------------------------------------------

        month_start_utc = self._previous_sankranti(
            utc_noon,
            rasi_number,
        )

        month_start_local = month_start_utc.astimezone(
            self.timezone
        )

        # --------------------------------------------------------------
        # Tamil day.
        #
        # Tamil solar date changes at the local civil date containing
        # Sankranti.
        # --------------------------------------------------------------

        month_start_date = month_start_local.date()

        tamil_day = (
            gregorian_date - month_start_date
        ).days + 1

        if tamil_day < 1:
            raise TamilCalendarError(
                "Calculated Tamil day is invalid."
            )

        # --------------------------------------------------------------
        # Tamil year.
        # --------------------------------------------------------------

        tamil_year_position = self._calculate_year_position(
            gregorian_date
        )

        year_info = get_year(
            tamil_year_position
        )

        # --------------------------------------------------------------
        # Thiruvalluvar year.
        #
        # Gregorian year conversion alone is insufficient because the
        # Tamil year starts at Mesha Sankranti.
        # --------------------------------------------------------------

        thiruvalluvar_year = (
            thiruvalluvar_year_from_gregorian(
                gregorian_date.year
            )
        )

        tamil_new_year = self._tamil_new_year(
            gregorian_date.year
        )

        if gregorian_date < tamil_new_year.date():

            thiruvalluvar_year -= 1

        # --------------------------------------------------------------
        # Weekday.
        # --------------------------------------------------------------

        weekday = gregorian_date.weekday()

        # --------------------------------------------------------------
        # Build result.
        # --------------------------------------------------------------

        return TamilDate(

            day=tamil_day,

            month=month_info.number,
            month_name_ta=month_info.name_ta,
            month_name_en=month_info.name_en,

            year=year_info.number,
            year_name_ta=year_info.name_ta,
            year_name_en=year_info.name_en,

            thiruvalluvar_year=thiruvalluvar_year,

            gregorian_date=gregorian_date,

            weekday=weekday,
            weekday_name_ta=weekday_name_tamil(
                weekday
            ),
            weekday_name_en=weekday_name_english(
                weekday
            ),
        )

    # ==================================================================
    # PREVIOUS SANKRANTI
    # ==================================================================

    def _previous_sankranti(
        self,
        value: datetime,
        rasi_number: int,
    ) -> datetime:
        """
        Find the most recent Sankranti for the given Rasi.

        We deliberately reuse the tested Thirukanitha Sankranti
        implementation instead of duplicating astronomical search
        logic here.
        """

        target_longitude = (
            (rasi_number - 1) * 30.0
        )

        # Search approximately 40 days backwards.
        search_start = (
            value - timedelta(days=40)
        )

        result = self.method.sankranti(
            search_start,
            target_longitude,
        )

        # Safety check.
        if result > value:
            # The first occurrence was somehow after our requested
            # date. Search one month further backwards.
            search_start -= timedelta(days=40)

            result = self.method.sankranti(
                search_start,
                target_longitude,
            )

        if result > value:
            raise TamilCalendarError(
                "Unable to find the previous Sankranti."
            )

        return result

    # ==================================================================
    # TAMIL YEAR
    # ==================================================================

    def _calculate_year_position(
        self,
        gregorian_date: date,
    ) -> int:
        """
        Calculate the Tamil 60-year cycle position.
        """

        tamil_new_year = self._tamil_new_year(
            gregorian_date.year
        )

        if gregorian_date < tamil_new_year.date():

            cycle_year = (
                gregorian_date.year - 1
            )

        else:

            cycle_year = gregorian_date.year

        return cycle_position_from_gregorian_year(
            cycle_year
        )

    # ==================================================================
    # TAMIL NEW YEAR
    # ==================================================================

    def _tamil_new_year(
        self,
        year: int,
    ) -> datetime:
        """
        Return Mesha Sankranti (Tamil New Year) for the given year.

        Mesha Sankranti normally occurs around April 14, so the search
        is intentionally started near April rather than January.
        """

        start = datetime(
            year,
            4,
            1,
            tzinfo=timezone.utc,
        )

        result = self.method.sankranti(
            start,
            0.0,
        )

        return result

    # ==================================================================
    # REPRESENTATION
    # ==================================================================

    def __repr__(self) -> str:

        return (
            f"{self.__class__.__name__}("
            f"timezone_name={self.timezone_name!r}"
            f")"
        )


__all__ = [
    "TamilCalendar",
    "TamilCalendarError",
]