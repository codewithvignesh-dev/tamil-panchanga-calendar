"""
Tamil 60-year cycle utilities.

The traditional Tamil calendar uses a repeating cycle of 60 year names.

The traditional 60-year cycle repeats for every positive Gregorian year.
"""

from __future__ import annotations

from dataclasses import dataclass


# ============================================================================
# Python datetime's representable Gregorian years
# ============================================================================

MIN_GREGORIAN_YEAR = 1
MAX_GREGORIAN_YEAR = 9999


# ============================================================================
# Traditional Tamil 60-year cycle
# ============================================================================

TAMIL_YEAR_NAMES: tuple[str, ...] = (
    "பிரபவ",
    "விபவ",
    "சுக்ல",
    "பிரமோதூத",
    "பிரசோத்பத்தி",
    "ஆங்கீரச",
    "ஸ்ரீமுக",
    "பவ",
    "யுவ",
    "தாது",
    "ஈஸ்வர",
    "வெகுதான்ய",
    "பிரமாதி",
    "விக்ரம",
    "விஷு",
    "சித்திரபானு",
    "சுபானு",
    "தாரண",
    "பார்த்திப",
    "விய",
    "சர்வஜித்",
    "சர்வதாரி",
    "விரோதி",
    "விக்ருதி",
    "கர",
    "நந்தன",
    "விஜய",
    "ஜய",
    "மன்மத",
    "துர்முகி",
    "ஹேவிளம்பி",
    "விளம்பி",
    "விகாரி",
    "சார்வரி",
    "பிலவ",
    "சுபகிருது",
    "சோபகிருது",
    "குரோதி",
    "விசுவாவசு",
    "பராபவ",
    "பிலவங்க",
    "கீலக",
    "சௌமிய",
    "சாதாரண",
    "விரோதிகிருது",
    "பரிதாபி",
    "பிரமாதீச",
    "ஆனந்த",
    "ராட்சச",
    "நள",
    "பிங்கள",
    "காளயுக்தி",
    "சித்தார்த்தி",
    "ரௌத்திரி",
    "துன்மதி",
    "துந்துபி",
    "ருத்ரோத்காரி",
    "ரக்தாட்சி",
    "குரோதன",
    "அட்சய",
)


# English/transliterated names.

TAMIL_YEAR_NAMES_ENGLISH: tuple[str, ...] = (
    "Prabhava",
    "Vibhava",
    "Shukla",
    "Pramodhoota",
    "Prajothpatti",
    "Angirasa",
    "Srimukha",
    "Bhava",
    "Yuva",
    "Dhathu",
    "Eeswara",
    "Bahudhanya",
    "Pramathi",
    "Vikrama",
    "Vishu",
    "Chitrabhanu",
    "Subhanu",
    "Tharana",
    "Parthiva",
    "Vya",
    "Sarvajith",
    "Sarvadhari",
    "Virodhi",
    "Vikruthi",
    "Khara",
    "Nandhana",
    "Vijaya",
    "Jaya",
    "Manmatha",
    "Durmukhi",
    "Hevilambi",
    "Vilambi",
    "Vikari",
    "Sharvari",
    "Plava",
    "Subhakrith",
    "Shobhakrith",
    "Krodhi",
    "Vishvavasu",
    "Parabhava",
    "Plavanga",
    "Keelaka",
    "Saumya",
    "Sadharana",
    "Virodhikrith",
    "Parithapi",
    "Pramadeesa",
    "Ananda",
    "Rakshasa",
    "Nala",
    "Pingala",
    "Kalayukthi",
    "Siddharthi",
    "Raudri",
    "Durmathi",
    "Dundubhi",
    "Rudhirodgari",
    "Raktakshi",
    "Krodhana",
    "Akshaya",
)


# ============================================================================
# Data model
# ============================================================================

@dataclass(frozen=True, slots=True)
class TamilYearInfo:
    """
    Information about a Tamil 60-year-cycle year.
    """

    number: int
    name_ta: str
    name_en: str

    @property
    def cycle_position(self) -> int:
        """Alias for the 1-60 cycle position."""

        return self.number

    def __str__(self) -> str:
        return self.name_ta

    def as_dict(self) -> dict[str, object]:
        return {
            "number": self.number,
            "name_tamil": self.name_ta,
            "name_english": self.name_en,
        }


# ============================================================================
# Validation
# ============================================================================

def is_supported_gregorian_year(year: int) -> bool:
    """
    Return True if the year can be represented by ``datetime.date``.
    """

    return (
        isinstance(year, int)
        and not isinstance(year, bool)
        and MIN_GREGORIAN_YEAR
        <= year
        <= MAX_GREGORIAN_YEAR
    )


def validate_gregorian_year(year: int) -> None:
    """
    Validate a Gregorian year.

    Raises
    ------
    ValueError
        If the year is outside the range representable by ``datetime.date``.
    """

    if isinstance(year, bool) or not isinstance(year, int):
        raise TypeError(
            "year must be an integer"
        )

    if not is_supported_gregorian_year(year):
        raise ValueError(
            f"Gregorian year must be between "
            f"{MIN_GREGORIAN_YEAR} and "
            f"{MAX_GREGORIAN_YEAR}."
        )


# ============================================================================
# Cycle calculations
# ============================================================================

# 1987 corresponds to cycle position 1 (பிரபவ).
#
# This is the reference year used to derive the repeating 60-year cycle.

CYCLE_REFERENCE_GREGORIAN_YEAR = 1987


def cycle_position_from_gregorian_year(
    year: int,
) -> int:
    """
    Convert a Gregorian year into its Tamil 60-year cycle position.

    Parameters
    ----------
    year:
        Gregorian year.

    Returns
    -------
    int
        Cycle position from 1 to 60.

    Examples
    --------
    >>> cycle_position_from_gregorian_year(1987)
    1

    >>> cycle_position_from_gregorian_year(2026)
    40
    """

    validate_gregorian_year(year)

    position = (
        (
            year
            - CYCLE_REFERENCE_GREGORIAN_YEAR
        )
        % 60
    ) + 1

    return position


def get_year(
    value: int | str,
) -> TamilYearInfo:
    """
    Get Tamil year information.

    Parameters
    ----------
    value:
        Cycle position (1-60) or Tamil year name.

    Examples
    --------
    >>> get_year(38).name_ta
    'குரோதி'

    >>> get_year("குரோதி").number
    38
    """

    if isinstance(value, int) and not isinstance(value, bool):

        if not 1 <= value <= 60:
            raise ValueError(
                "Tamil year cycle position must be "
                "between 1 and 60."
            )

        index = value - 1

        return TamilYearInfo(
            number=value,
            name_ta=TAMIL_YEAR_NAMES[index],
            name_en=TAMIL_YEAR_NAMES_ENGLISH[index],
        )

    if isinstance(value, str):

        value = value.strip()

        for index, name in enumerate(
            TAMIL_YEAR_NAMES
        ):
            if value == name:
                return get_year(index + 1)

        for index, name in enumerate(
            TAMIL_YEAR_NAMES_ENGLISH
        ):
            if value.lower() == name.lower():
                return get_year(index + 1)

        raise ValueError(
            f"Unknown Tamil year name: {value!r}"
        )

    raise TypeError(
        "value must be an integer cycle position "
        "or a Tamil year name."
    )


# ============================================================================
# Gregorian year → Tamil year
# ============================================================================

def get_year_for_gregorian(
    year: int,
) -> TamilYearInfo:
    """
    Get the traditional Tamil year name for a Gregorian year.

    Parameters
    ----------
    year:
        Gregorian year from 1 through 9999.

    Returns
    -------
    TamilYearInfo
    """

    position = cycle_position_from_gregorian_year(
        year
    )

    return get_year(position)


# ============================================================================
# Convenience aliases
# ============================================================================

def get_year_by_cycle_position(
    position: int,
) -> TamilYearInfo:
    """
    Get a Tamil year by its 1-60 cycle position.
    """

    return get_year(position)


def get_year_by_name(
    name: str,
) -> TamilYearInfo:
    """
    Get a Tamil year by Tamil or English name.
    """

    return get_year(name)


def is_valid_cycle_position(
    position: int,
) -> bool:
    """
    Return True if position is between 1 and 60.
    """

    return (
        isinstance(position, int)
        and not isinstance(position, bool)
        and 1 <= position <= 60
    )


# ============================================================================
# All traditional years
# ============================================================================

def all_years() -> list[TamilYearInfo]:
    """
    Return all 60 traditional Tamil year names.
    """

    return [
        get_year(position)
        for position in range(1, 61)
    ]


# ============================================================================
# Thiruvalluvar year
# ============================================================================

THIRUVALLUVAR_YEAR_OFFSET = 31


def thiruvalluvar_year_from_gregorian(
    year: int,
) -> int:
    """
    Convert Gregorian year to Thiruvalluvar year.

    Example
    -------
    >>> thiruvalluvar_year_from_gregorian(2026)
    2057
    """

    validate_gregorian_year(year)

    return year + THIRUVALLUVAR_YEAR_OFFSET


__all__ = [
    "MIN_GREGORIAN_YEAR",
    "MAX_GREGORIAN_YEAR",
    "CYCLE_REFERENCE_GREGORIAN_YEAR",

    "TAMIL_YEAR_NAMES",
    "TAMIL_YEAR_NAMES_ENGLISH",

    "TamilYearInfo",

    "is_supported_gregorian_year",
    "validate_gregorian_year",

    "cycle_position_from_gregorian_year",

    "get_year",
    "get_year_for_gregorian",
    "get_year_by_cycle_position",
    "get_year_by_name",

    "is_valid_cycle_position",
    "all_years",

    "thiruvalluvar_year_from_gregorian",
]