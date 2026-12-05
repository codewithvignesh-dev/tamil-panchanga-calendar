from tamil_panchanga_calendar.constants import TAMIL_YEAR_NAMES as CONSTANT_YEAR_NAMES
from tamil_panchanga_calendar.years import (
    TAMIL_YEAR_NAMES,
    TAMIL_YEAR_NAMES_ENGLISH,
    cycle_position_from_gregorian_year,
    get_year_for_gregorian,
    is_supported_gregorian_year,
    is_valid_cycle_position,
    thiruvalluvar_year_from_gregorian,
)


def test_year_cycle_repeats_outside_previous_hard_coded_range():
    assert (
        get_year_for_gregorian(1800).number
        == cycle_position_from_gregorian_year(1800)
    )
    assert (
        get_year_for_gregorian(2200).number
        == cycle_position_from_gregorian_year(2200)
    )
    assert thiruvalluvar_year_from_gregorian(2200) == 2231


def test_supported_years_match_python_date_range():
    assert is_supported_gregorian_year(1)
    assert is_supported_gregorian_year(9999)
    assert not is_supported_gregorian_year(0)
    assert not is_supported_gregorian_year(10000)
    assert not is_supported_gregorian_year(True)


def test_year_name_tables_are_consistent():
    assert CONSTANT_YEAR_NAMES == tuple(
        zip(TAMIL_YEAR_NAMES, TAMIL_YEAR_NAMES_ENGLISH)
    )


def test_boolean_is_not_a_valid_year_or_cycle_position():
    assert not is_valid_cycle_position(True)