"""
Base interfaces for Tamil calendar calculation methods.

Calculation methods such as Thirukanitha and Vakyam implement this
interface. The calendar engine depends on this abstraction rather than
on a specific calculation system.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Final


class CalculationMethodError(RuntimeError):
    """Raised when a calendar calculation method fails."""


class CalculationMethod(ABC):
    """
    Abstract base class for Tamil calendar calculation methods.

    A calculation method is responsible for determining the astronomical
    solar position and solar transition times required by the Tamil
    calendar.

    The calendar engine itself should not need to know how those values
    are calculated.
    """

    name: Final[str] = "base"

    display_name: Final[str] = "Base Calculation Method"

    def __repr__(self) -> str:
        """Return a developer-friendly representation."""

        return f"{self.__class__.__name__}()"

    def __str__(self) -> str:
        """Return the method's display name."""

        return self.display_name

    @abstractmethod
    def sun_longitude(
        self,
        value: datetime,
    ) -> float:
        """
        Return the Sun's sidereal longitude.

        Parameters
        ----------
        value:
            Time of calculation.

        Returns
        -------
        float
            Sidereal longitude in degrees [0, 360).
        """

        raise NotImplementedError

    @abstractmethod
    def sankranti(
        self,
        value: datetime,
        target_longitude: float,
    ) -> datetime:
        """
        Find the next solar transition to a target sidereal longitude.

        Parameters
        ----------
        value:
            Search start time.

        target_longitude:
            Target sidereal longitude in degrees.

        Returns
        -------
        datetime
            Transition time in UTC.
        """

        raise NotImplementedError

    def rasi(
        self,
        value: datetime,
    ) -> int:
        """
        Return the Sun's current Rasi number.

        Parameters
        ----------
        value:
            Time of calculation.

        Returns
        -------
        int
            Rasi number from 1 to 12.
        """

        longitude = self.sun_longitude(value)

        return int(longitude // 30.0) + 1

    def degree_in_rasi(
        self,
        value: datetime,
    ) -> float:
        """
        Return the Sun's degree within its current Rasi.

        Parameters
        ----------
        value:
            Time of calculation.

        Returns
        -------
        float
            Degree from 0 up to less than 30.
        """

        return self.sun_longitude(value) % 30.0


__all__ = [
    "CalculationMethod",
    "CalculationMethodError",
]