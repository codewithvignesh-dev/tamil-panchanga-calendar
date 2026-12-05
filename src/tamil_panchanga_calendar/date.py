"""
Tamil calendar date model.

This module contains the TamilDate data model returned by the
Tamil calendar engine.

It does not perform astronomical calculations itself.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from .panchangam import (
    Panchangam,
    WEEKDAY_NAMES_ENGLISH,
    WEEKDAY_NAMES_TAMIL,
)


@dataclass(frozen=True, slots=True)
class TamilDate:
    """
    Represents a Tamil solar calendar date.

    Parameters
    ----------
    day:
        Tamil day of the month.

    month:
        Tamil month number, 1-12.

    month_name_ta:
        Tamil month name.

    month_name_en:
        English/transliterated month name.

    year:
        Tamil 60-year-cycle position, 1-60.

    year_name_ta:
        Tamil year name.

    year_name_en:
        English/transliterated year name.

    thiruvalluvar_year:
        Thiruvalluvar year.

    gregorian_date:
        Corresponding Gregorian date.

    weekday:
        Python weekday number.
        Monday = 0, Sunday = 6.

    weekday_name_ta:
        Tamil weekday name.

    weekday_name_en:
        English weekday name.

    panchangam:
        Daily Panchangam calculated for the local sunrise and location.

    Examples
    --------
    >>> tamil_date.day
    16

    >>> tamil_date.month_name_ta
    'ஆவணி'

    >>> tamil_date.year_name_ta
    'குரோதி'
    """

    day: int

    month: int
    month_name_ta: str
    month_name_en: str

    year: int
    year_name_ta: str
    year_name_en: str

    thiruvalluvar_year: int

    gregorian_date: date

    weekday: int
    weekday_name_ta: str
    weekday_name_en: str
    panchangam: Panchangam | None = None

    # ------------------------------------------------------------------
    # Aliases
    # ------------------------------------------------------------------

    @property
    def date(self) -> int:
        """
        Alias for the Tamil day.
        """

        return self.day

    @property
    def month_name(self) -> str:
        """
        Return the Tamil month name.
        """

        return self.month_name_ta

    @property
    def year_name(self) -> str:
        """
        Return the Tamil year name.
        """

        return self.year_name_ta

    @property
    def tamil_month(self) -> str:
        """
        Return the Tamil month name.

        This is useful for API consumers.
        """

        return self.month_name_ta

    @property
    def tamil_year(self) -> str:
        """
        Return the Tamil year name.

        This is useful for API consumers.
        """

        return self.year_name_ta

    @property
    def gregorian(self) -> date:
        """
        Return the corresponding Gregorian date.
        """

        return self.gregorian_date

    # ------------------------------------------------------------------
    # Formatting
    # ------------------------------------------------------------------

    @property
    def tamil_date_string(self) -> str:
        """
        Return the date in Tamil.

        Example
        -------
        ``ஆவணி 16``
        """

        return f"{self.month_name_ta} {self.day}"

    @property
    def tamil_full_date(self) -> str:
        """
        Return the complete Tamil date.

        Example
        -------
        ``ஆவணி 16, குரோதி``
        """

        return (
            f"{self.month_name_ta} {self.day}, "
            f"{self.year_name_ta}"
        )

    @property
    def formatted(self) -> str:
        """
        Return a human-readable Tamil date.

        Example
        -------
        ``16 ஆவணி குரோதி செவ்வாய்க்கிழமை``
        """

        return (
            f"{self.day} "
            f"{self.month_name_ta} "
            f"{self.year_name_ta} "
            f"{self.weekday_name_ta}"
        )

    def __str__(self) -> str:
        """
        Return the human-readable Tamil date.
        """

        return self.formatted

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------

    def as_dict(self) -> dict[str, object]:
        """
        Convert the Tamil date to a JSON-friendly dictionary.

        Returns
        -------
        dict
        """

        return {
            "day": self.day,

            "month": self.month,
            "month_name_tamil": self.month_name_ta,
            "month_name_english": self.month_name_en,

            "year": self.year,
            "year_name_tamil": self.year_name_ta,
            "year_name_english": self.year_name_en,

            "thiruvalluvar_year": self.thiruvalluvar_year,

            "weekday": self.weekday,
            "weekday_name_tamil": self.weekday_name_ta,
            "weekday_name_english": self.weekday_name_en,

            "gregorian_date": self.gregorian_date.isoformat(),

            "formatted": self.formatted,

            "panchangam": (
                self.panchangam.as_dict()
                if self.panchangam is not None
                else None
            ),
        }

    def to_dict(self) -> dict[str, object]:
        """
        Alias for :meth:`as_dict`.
        """

        return self.as_dict()


# ============================================================================
# Weekday names
# ============================================================================

def weekday_name_tamil(weekday: int) -> str:
    """
    Get the Tamil weekday name.

    Parameters
    ----------
    weekday:
        Python weekday number, 0-6.

    Returns
    -------
    str
    """

    if not isinstance(weekday, int):
        raise TypeError(
            "weekday must be an integer"
        )

    if not 0 <= weekday <= 6:
        raise ValueError(
            "weekday must be between 0 and 6"
        )

    return WEEKDAY_NAMES_TAMIL[weekday]


def weekday_name_english(weekday: int) -> str:
    """
    Get the English weekday name.

    Parameters
    ----------
    weekday:
        Python weekday number, 0-6.

    Returns
    -------
    str
    """

    if not isinstance(weekday, int):
        raise TypeError(
            "weekday must be an integer"
        )

    if not 0 <= weekday <= 6:
        raise ValueError(
            "weekday must be between 0 and 6"
        )

    return WEEKDAY_NAMES_ENGLISH[weekday]


__all__ = [
    "TamilDate",
    "WEEKDAY_NAMES_TAMIL",
    "WEEKDAY_NAMES_ENGLISH",
    "weekday_name_tamil",
    "weekday_name_english",
]