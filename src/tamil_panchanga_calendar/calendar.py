"""
High-level Tamil Calendar API.

Converts Gregorian dates into Tamil solar calendar dates using
sidereal solar positions and Sankranti calculations.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from math import isfinite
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
from .panchangam import (
    Panchangam,
    _sunset_for_date,
    calculate_panchangam,
)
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
    latitude, longitude:
        Geographic coordinates used for sunrise, sunset, and daily Panchangam.

    Example
    -------
    >>> result = TamilCalendar.from_date("2026-09-01")
    >>> print(result)
    """

    DEFAULT_TIMEZONE = "Asia/Kolkata"
    DEFAULT_LATITUDE = 13.0827
    DEFAULT_LONGITUDE = 80.2707

    def __init__(
        self,
        *,
        timezone_name: str = DEFAULT_TIMEZONE,
        latitude: float = DEFAULT_LATITUDE,
        longitude: float = DEFAULT_LONGITUDE,
    ) -> None:

        self.timezone_name = timezone_name

        try:
            self.timezone = ZoneInfo(timezone_name)
        except Exception as exc:
            raise TamilCalendarError(
                f"Invalid timezone: {timezone_name!r}"
            ) from exc

        if not isinstance(latitude, (int, float)) or not isfinite(latitude):
            raise TypeError("latitude must be a finite number")
        if not -90.0 <= latitude <= 90.0:
            raise ValueError("latitude must be between -90 and 90")
        if not isinstance(longitude, (int, float)) or not isfinite(longitude):
            raise TypeError("longitude must be a finite number")
        if not -180.0 <= longitude <= 180.0:
            raise ValueError("longitude must be between -180 and 180")

        self.latitude = float(latitude)
        self.longitude = float(longitude)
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
        latitude: float = DEFAULT_LATITUDE,
        longitude: float = DEFAULT_LONGITUDE,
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
            latitude=latitude,
            longitude=longitude,
        )

        gregorian_date = calendar._parse_date(value)

        return calendar._calculate(gregorian_date)

    # ==================================================================
    # DATE PARSING
    # ==================================================================

    def _parse_date(
        self,
        value: str | date | datetime,
    ) -> date:

        if isinstance(value, datetime):
            if value.tzinfo is not None:
                return value.astimezone(self.timezone).date()
            return value.date()

        if isinstance(value, date):
            return value

        if isinstance(value, str):

            value = value.strip()

            if not value:
                raise TamilCalendarError(
                    "Date cannot be empty."
                )

            if (
                len(value) != 10
                or value[4] != "-"
                or value[7] != "-"
            ):
                raise TamilCalendarError(
                    "Invalid date format. "
                    "Expected YYYY-MM-DD."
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
        # At ingress times after local sunset, the new Tamil solar date
        # starts the following day.
        # --------------------------------------------------------------

        local_sunset = _sunset_for_date(
            gregorian_date,
            self.timezone,
            self.latitude,
            self.longitude,
        )
        utc_reference = (
            local_sunset - timedelta(seconds=1)
        ).astimezone(timezone.utc)

        longitude = self.method.sun_longitude(
            utc_reference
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
            utc_reference,
            rasi_number,
        )

        # --------------------------------------------------------------
        # Tamil day.
        #
        # A Sankranti after local sunset starts the new solar date on the
        # following day.
        # --------------------------------------------------------------

        month_start_date = self._month_start_date(month_start_utc)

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

        tamil_new_year = self._tamil_new_year(
            gregorian_date.year
        )

        tamil_year_position = self._calculate_year_position(
            gregorian_date,
            tamil_new_year,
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

        if gregorian_date < tamil_new_year:

            thiruvalluvar_year -= 1

        # --------------------------------------------------------------
        # Weekday.
        # --------------------------------------------------------------

        weekday = gregorian_date.weekday()
        panchangam = calculate_panchangam(
            gregorian_date,
            self.timezone,
            latitude=self.latitude,
            longitude=self.longitude,
        )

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

            panchangam=panchangam,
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
        tamil_new_year: date,
    ) -> int:
        """
        Calculate the Tamil 60-year cycle position.
        """

        if gregorian_date < tamil_new_year:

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
    ) -> date:
        """
        Return the local calendar date on which Tamil New Year begins.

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

        return self._month_start_date(result)

    def _month_start_date(
        self,
        sankranti_utc: datetime,
    ) -> date:
        """Apply the local-sunset rule to a solar ingress."""
        sankranti_local = sankranti_utc.astimezone(self.timezone)
        ingress_date = sankranti_local.date()
        sunset = _sunset_for_date(
            ingress_date,
            self.timezone,
            self.latitude,
            self.longitude,
        )
        if sankranti_local >= sunset:
            return ingress_date + timedelta(days=1)
        return ingress_date

    # ==================================================================
    # REPRESENTATION
    # ==================================================================

    def __repr__(self) -> str:

        return (
            f"{self.__class__.__name__}("
            f"timezone_name={self.timezone_name!r}, "
            f"latitude={self.latitude!r}, "
            f"longitude={self.longitude!r}"
            f")"
        )


__all__ = [
    "TamilCalendar",
    "TamilCalendarError",
]