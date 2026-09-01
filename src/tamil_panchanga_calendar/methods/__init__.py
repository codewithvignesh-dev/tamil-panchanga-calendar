"""
Calculation methods for the Tamil Panchanga Calendar.

This package contains the calculation engines used by the calendar.

Currently available
--------------------
- ThirukanithaMethod

The base classes are exposed so that additional calculation methods
can be implemented later without changing the main calendar API.
"""

from .base import (
    CalculationMethod,
    CalculationMethodError,
)

from .thirukanitha import (
    ThirukanithaMethod,
)


__all__ = [
    # Base interfaces
    "CalculationMethod",
    "CalculationMethodError",

    # Calculation methods
    "ThirukanithaMethod",
]