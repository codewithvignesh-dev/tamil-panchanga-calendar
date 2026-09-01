"""
Tamil solar month utilities.

This module provides lookup and validation helpers for the twelve
Tamil solar months.
"""

from __future__ import annotations

from .constants import (
    Rasi,
    TAMIL_MONTHS,
    TAMIL_MONTH_BY_NAME,
    TAMIL_MONTH_BY_RASI,
    TamilMonthInfo,
)


class TamilMonthError(ValueError):
    """Raised when an invalid Tamil month is requested."""


def get_month(month: int | str | Rasi | TamilMonthInfo) -> TamilMonthInfo:
    """
    Resolve a Tamil month from its number, name, Rasi, or month object.

    Parameters
    ----------
    month:
        One of:

        - Tamil month number: ``1`` - ``12``
        - Tamil name: ``"ஆவணி"``
        - English name: ``"Aavani"``
        - :class:`Rasi`
        - :class:`TamilMonthInfo`

    Returns
    -------
    TamilMonthInfo

    Examples
    --------
    >>> get_month(5).name_ta
    'ஆவணி'

    >>> get_month("ஆவணி").name_en
    'Aavani'

    >>> get_month("aavani").number
    5

    >>> get_month(Rasi.SIMHA).name_ta
    'ஆவணி'
    """

    if isinstance(month, TamilMonthInfo):
        return month

    if isinstance(month, Rasi):
        try:
            return TAMIL_MONTH_BY_RASI[month]
        except KeyError as exc:
            raise TamilMonthError(
                f"No Tamil month exists for Rasi: {month.name}"
            ) from exc

    if isinstance(month, int):
        if not 1 <= month <= 12:
            raise TamilMonthError(
                f"Tamil month number must be between 1 and 12, got {month}"
            )

        return TAMIL_MONTHS[month - 1]

    if isinstance(month, str):
        value = month.strip()

        if not value:
            raise TamilMonthError("Tamil month cannot be empty")

        # Direct Tamil / English lookup.
        result = TAMIL_MONTH_BY_NAME.get(value)

        if result is not None:
            return result

        result = TAMIL_MONTH_BY_NAME.get(value.lower())

        if result is not None:
            return result

        # Also allow enum-style names such as:
        #
        # SIMHA -> ஆவணி
        # MESHA -> சித்திரை
        normalized = value.upper().replace("-", "_").replace(" ", "_")

        try:
            rasi = Rasi[normalized]
        except KeyError:
            rasi = None

        if rasi is not None:
            return TAMIL_MONTH_BY_RASI[rasi]

    raise TamilMonthError(
        f"Unknown Tamil month: {month!r}. "
        "Use a number from 1-12, Tamil name, English name, "
        "Rasi name, or TamilMonthInfo."
    )


def get_month_by_number(number: int) -> TamilMonthInfo:
    """
    Get a Tamil month by its number.

    Parameters
    ----------
    number:
        Month number from 1 to 12.

    Returns
    -------
    TamilMonthInfo
    """

    return get_month(number)


def get_month_by_name(name: str) -> TamilMonthInfo:
    """
    Get a Tamil month by Tamil or English name.

    Examples
    --------
    >>> get_month_by_name("ஆவணி").number
    5

    >>> get_month_by_name("Aavani").number
    5
    """

    return get_month(name)


def get_month_by_rasi(rasi: Rasi | str) -> TamilMonthInfo:
    """
    Get the Tamil month associated with a Rasi.

    Parameters
    ----------
    rasi:
        :class:`Rasi` or its English/Sanskrit-style name.

    Examples
    --------
    >>> get_month_by_rasi(Rasi.MESHA).name_ta
    'சித்திரை'

    >>> get_month_by_rasi("SIMHA").name_ta
    'ஆவணி'
    """

    if isinstance(rasi, str):
        value = rasi.strip().upper().replace("-", "_").replace(" ", "_")

        try:
            rasi = Rasi[value]
        except KeyError as exc:
            raise TamilMonthError(
                f"Unknown Rasi: {rasi!r}"
            ) from exc

    if not isinstance(rasi, Rasi):
        raise TamilMonthError(
            f"Invalid Rasi: {rasi!r}"
        )

    return get_month(rasi)


def all_months() -> tuple[TamilMonthInfo, ...]:
    """
    Return all twelve Tamil months in calendar order.

    Returns
    -------
    tuple[TamilMonthInfo, ...]
    """

    return TAMIL_MONTHS


def month_names_tamil() -> tuple[str, ...]:
    """
    Return all Tamil month names.
    """

    return tuple(month.name_ta for month in TAMIL_MONTHS)


def month_names_english() -> tuple[str, ...]:
    """
    Return all English/transliterated month names.
    """

    return tuple(month.name_en for month in TAMIL_MONTHS)


def is_valid_month(month: object) -> bool:
    """
    Check whether a value can identify a valid Tamil month.

    This function never raises for normal invalid input.

    Examples
    --------
    >>> is_valid_month(5)
    True

    >>> is_valid_month(13)
    False

    >>> is_valid_month("ஆவணி")
    True

    >>> is_valid_month("Unknown")
    False
    """

    try:
        get_month(month)  # type: ignore[arg-type]
    except (TamilMonthError, TypeError):
        return False

    return True


__all__ = [
    "TamilMonthError",
    "get_month",
    "get_month_by_number",
    "get_month_by_name",
    "get_month_by_rasi",
    "all_months",
    "month_names_tamil",
    "month_names_english",
    "is_valid_month",
]