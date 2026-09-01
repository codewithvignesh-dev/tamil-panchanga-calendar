"""
Thirukanitha calculation method.

This module provides the Thirukanitha implementation used by the
Tamil Panchanga Calendar.

The astronomical calculations are delegated to the astronomy and
Sankranti layers so that the calculation method remains replaceable.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from ..astronomy import (
    DEFAULT_AYANAMSHA,
    sun_longitude as calculate_sun_longitude,
)
from ..sankranti import find_sankranti
from .base import CalculationMethod


class ThirukanithaMethod(CalculationMethod):
    """
    Thirukanitha solar calculation method.

    This implementation uses Swiss Ephemeris with sidereal
    calculations and Lahiri ayanamsha by default.

    Examples
    --------
    >>> method = ThirukanithaMethod()
    >>> longitude = method.sun_longitude(
    ...     datetime(2026, 9, 1, tzinfo=timezone.utc)
    ... )
    """

    name = "thirukanitha"

    display_name = "Thirukanitha"

    def __init__(
        self,
        *,
        ayanamsha: int = DEFAULT_AYANAMSHA,
        precision: timedelta = timedelta(seconds=1),
    ) -> None:
        """
        Initialize the Thirukanitha method.

        Parameters
        ----------
        ayanamsha:
            Swiss Ephemeris sidereal mode.

        precision:
            Precision used when calculating Sankranti.
        """

        self.ayanamsha = ayanamsha
        self.precision = precision

    def sun_longitude(
        self,
        value: datetime,
    ) -> float:
        """
        Return the Sun's sidereal longitude.

        Parameters
        ----------
        value:
            Calculation datetime.

        Returns
        -------
        float
            Sidereal longitude in degrees [0, 360).
        """

        if not isinstance(value, datetime):
            raise TypeError(
                f"value must be datetime, got {type(value).__name__}"
            )

        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)

        return calculate_sun_longitude(
            value,
            ayanamsha=self.ayanamsha,
        )

    def sankranti(
        self,
        value: datetime,
        target_longitude: float,
    ) -> datetime:
        """
        Find the next solar transition to a target longitude.

        Parameters
        ----------
        value:
            Search start datetime.

        target_longitude:
            Target sidereal longitude.

        Returns
        -------
        datetime
            Sankranti time in UTC.

        Notes
        -----
        Target longitude must correspond to a Rasi boundary:

            0, 30, 60, 90, ..., 330
        """

        if not isinstance(value, datetime):
            raise TypeError(
                f"value must be datetime, got {type(value).__name__}"
            )

        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)

        target = float(target_longitude) % 360.0

        # Convert the target longitude to a Rasi.
        #
        # A target of:
        #
        # 0    -> Mesha
        # 30   -> Vrishabha
        # 60   -> Mithuna
        # ...
        #
        # This is intentionally kept here rather than duplicating
        # Sankranti search logic.
        from ..constants import Rasi

        rasi_number = int(target // 30.0) + 1

        # Only exact 30-degree boundaries are valid for a Tamil
        # solar-month transition.
        expected_target = (rasi_number - 1) * 30.0

        if abs(target - expected_target) > 1e-10:
            raise ValueError(
                "target_longitude must be a Rasi boundary "
                "(0, 30, 60, ..., 330)"
            )

        rasi = Rasi(rasi_number)

        result = find_sankranti(
            value,
            rasi,
            ayanamsha=self.ayanamsha,
            precision=self.precision,
        )

        return result.datetime_utc

    def __repr__(self) -> str:
        """Return a developer-friendly representation."""

        return (
            f"{self.__class__.__name__}("
            f"ayanamsha={self.ayanamsha!r}, "
            f"precision={self.precision!r}"
            f")"
        )


__all__ = ["ThirukanithaMethod"]