"""
Tamil Panchanga Calendar
========================

A Python library for Tamil solar calendar calculations.

Features
--------
- Tamil solar months
- Tamil 60-year cycle
- Thiruvalluvar year
- Sidereal solar longitude
- Rasi calculations
- Sankranti calculations
- Pluggable calculation methods

Example
-------
    import tamil_panchanga_calendar as tc

    print(tc.__version__)

    month = tc.get_month(5)
    print(month.name_ta)

    year = tc.get_year(38)
    print(year.name_ta)
"""

# ============================================================================
# Package version
# ============================================================================

__version__ = "1.0.0"


# ============================================================================
# Constants
# ============================================================================

from .constants import (
    Rasi,
    TamilMonthInfo,
    TAMIL_MONTHS,
    TAMIL_MONTH_BY_NAME,
    TAMIL_MONTH_BY_RASI,
    TAMIL_YEAR_NAMES,
)

# ============================================================================
# Tamil Date
# ============================================================================

from .date import (
    TamilDate,
    WEEKDAY_NAMES_TAMIL,
    WEEKDAY_NAMES_ENGLISH,
    weekday_name_tamil,
    weekday_name_english,
)


# ============================================================================
# Tamil Month Utilities
# ============================================================================

from .months import (
    TamilMonthError,
    all_months,
    get_month,
    get_month_by_name,
    get_month_by_number,
    get_month_by_rasi,
    is_valid_month,
    month_names_english,
    month_names_tamil,
)


# ============================================================================
# Tamil Year Utilities
# ============================================================================

from .years import (
    MIN_GREGORIAN_YEAR,
    MAX_GREGORIAN_YEAR,
    TamilYearInfo,
    all_years,
    cycle_position_from_gregorian_year,
    get_year,
    get_year_for_gregorian,
    get_year_by_cycle_position,
    get_year_by_name,
    is_supported_gregorian_year,
    is_valid_cycle_position,
    thiruvalluvar_year_from_gregorian,
    validate_gregorian_year,
)


# ============================================================================
# Tamil Calendar Utilities
# ============================================================================

from .calendar import (
    TamilCalendar,
    TamilCalendarError,
)


# ============================================================================
# Panchangam
# ============================================================================

from .panchangam import (
    Panchangam,
    PanchangamError,
    calculate_panchangam,
)


# ============================================================================
# Astronomy
# ============================================================================

from .astronomy import (
    AstronomyError,
    SolarPosition,
    datetime_from_julian_day,
    julian_day_from_date,
    julian_day_from_datetime,
    normalize_longitude,
    set_ayanamsha,
    sun_degree_in_rasi,
    sun_longitude,
    sun_position,
    sun_position_at,
    sun_position_on,
    sun_rasi,
)


# ============================================================================
# Sankranti
# ============================================================================

from .sankranti import (
    Sankranti,
    SankrantiError,
    all_sankrantis,
    find_sankranti,
    next_sankranti,
    previous_rasi,
    rasi_from_longitude,
    rasi_target_longitude,
    sankranti_for_rasi,
)


# ============================================================================
# Calculation Methods
# ============================================================================

from .methods import (
    CalculationMethod,
    CalculationMethodError,
    ThirukanithaMethod,
)


# ============================================================================
# Public API
# ============================================================================

__all__ = [
    # ------------------------------------------------------------------------
    # Package
    # ------------------------------------------------------------------------

    "__version__",


    # ------------------------------------------------------------------------
    # Constants
    # ------------------------------------------------------------------------

    "Rasi",
    "TamilMonthInfo",
    "TAMIL_MONTHS",
    "TAMIL_MONTH_BY_NAME",
    "TAMIL_MONTH_BY_RASI",
    "TAMIL_YEAR_NAMES",


    # ------------------------------------------------------------------------
    # Tamil Date
    # ------------------------------------------------------------------------

    "TamilDate",
    "WEEKDAY_NAMES_TAMIL",
    "WEEKDAY_NAMES_ENGLISH",
    "weekday_name_tamil",
    "weekday_name_english",


    # ------------------------------------------------------------------------
    # Tamil Months
    # ------------------------------------------------------------------------

    "TamilMonthError",
    "all_months",
    "get_month",
    "get_month_by_name",
    "get_month_by_number",
    "get_month_by_rasi",
    "is_valid_month",
    "month_names_english",
    "month_names_tamil",


    # ------------------------------------------------------------------------
    # Tamil Years
    # ------------------------------------------------------------------------

    "TamilYearInfo",
    "MIN_GREGORIAN_YEAR",
    "MAX_GREGORIAN_YEAR",
    "all_years",
    "cycle_position_from_gregorian_year",
    "get_year",
    "get_year_for_gregorian",
    "get_year_by_cycle_position",
    "get_year_by_name",
    "is_supported_gregorian_year",
    "is_valid_cycle_position",
    "validate_gregorian_year",
    "thiruvalluvar_year_from_gregorian",


    # ------------------------------------------------------------------------
    # Tamil Calendar
    # ------------------------------------------------------------------------

    "TamilCalendar",
    "TamilCalendarError",
    "Panchangam",
    "PanchangamError",
    "calculate_panchangam",


    # ------------------------------------------------------------------------
    # Astronomy
    # ------------------------------------------------------------------------

    "AstronomyError",
    "SolarPosition",
    "datetime_from_julian_day",
    "julian_day_from_date",
    "julian_day_from_datetime",
    "normalize_longitude",
    "set_ayanamsha",
    "sun_degree_in_rasi",
    "sun_longitude",
    "sun_position",
    "sun_position_at",
    "sun_position_on",
    "sun_rasi",


    # ------------------------------------------------------------------------
    # Sankranti
    # ------------------------------------------------------------------------

    "Sankranti",
    "SankrantiError",
    "all_sankrantis",
    "find_sankranti",
    "next_sankranti",
    "previous_rasi",
    "rasi_from_longitude",
    "rasi_target_longitude",
    "sankranti_for_rasi",


    # ------------------------------------------------------------------------
    # Calculation Methods
    # ------------------------------------------------------------------------

    "CalculationMethod",
    "CalculationMethodError",
    "ThirukanithaMethod",
]