"""
Constants used by the Tamil Panchanga Calendar.

This module contains calendar data only.
No astronomical calculations are performed here.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum


class Rasi(IntEnum):
    """The twelve sidereal zodiac signs."""

    MESHA = 1
    VRISHABHA = 2
    MITHUNA = 3
    KARKATA = 4
    SIMHA = 5
    KANYA = 6
    TULA = 7
    VRISCHIKA = 8
    DHANUS = 9
    MAKARA = 10
    KUMBHA = 11
    MEENA = 12


@dataclass(frozen=True, slots=True)
class TamilMonthInfo:
    """Information about a Tamil solar month."""

    number: int
    name_ta: str
    name_en: str
    rasi: Rasi


TAMIL_MONTHS: tuple[TamilMonthInfo, ...] = (
    TamilMonthInfo(1, "சித்திரை", "Chithirai", Rasi.MESHA),
    TamilMonthInfo(2, "வைகாசி", "Vaikasi", Rasi.VRISHABHA),
    TamilMonthInfo(3, "ஆனி", "Aani", Rasi.MITHUNA),
    TamilMonthInfo(4, "ஆடி", "Aadi", Rasi.KARKATA),
    TamilMonthInfo(5, "ஆவணி", "Aavani", Rasi.SIMHA),
    TamilMonthInfo(6, "புரட்டாசி", "Purattasi", Rasi.KANYA),
    TamilMonthInfo(7, "ஐப்பசி", "Aippasi", Rasi.TULA),
    TamilMonthInfo(8, "கார்த்திகை", "Karthigai", Rasi.VRISCHIKA),
    TamilMonthInfo(9, "மார்கழி", "Margazhi", Rasi.DHANUS),
    TamilMonthInfo(10, "தை", "Thai", Rasi.MAKARA),
    TamilMonthInfo(11, "மாசி", "Maasi", Rasi.KUMBHA),
    TamilMonthInfo(12, "பங்குனி", "Panguni", Rasi.MEENA),
)


TAMIL_MONTH_BY_RASI: dict[Rasi, TamilMonthInfo] = {
    month.rasi: month
    for month in TAMIL_MONTHS
}


TAMIL_MONTH_BY_NAME: dict[str, TamilMonthInfo] = {}

for month in TAMIL_MONTHS:
    TAMIL_MONTH_BY_NAME[month.name_ta] = month
    TAMIL_MONTH_BY_NAME[month.name_en.lower()] = month


# ---------------------------------------------------------------------------
# Tamil 60-year cycle
# ---------------------------------------------------------------------------

TAMIL_YEAR_NAMES: tuple[tuple[str, str], ...] = (
    ("பிரபவ", "Prabhava"),
    ("விபவ", "Vibhava"),
    ("சுக்ல", "Shukla"),
    ("பிரமோதூத", "Pramodhoota"),
    ("பிரசோத்பத்தி", "Prajothpatti"),
    ("ஆங்கீரச", "Angirasa"),
    ("ஸ்ரீமுக", "Srimukha"),
    ("பவ", "Bhava"),
    ("யுவ", "Yuva"),
    ("தாது", "Dhathu"),
    ("ஈஸ்வர", "Eeswara"),
    ("வெகுதான்ய", "Bahudhanya"),
    ("பிரமாதி", "Pramathi"),
    ("விக்ரம", "Vikrama"),
    ("விஷு", "Vishu"),
    ("சித்திரபானு", "Chitrabhanu"),
    ("சுபானு", "Subhanu"),
    ("தாரண", "Tharana"),
    ("பார்த்திப", "Parthiva"),
    ("விய", "Vya"),
    ("சர்வஜித்", "Sarvajith"),
    ("சர்வதாரி", "Sarvadhari"),
    ("விரோதி", "Virodhi"),
    ("விக்ருதி", "Vikruthi"),
    ("கர", "Khara"),
    ("நந்தன", "Nandhana"),
    ("விஜய", "Vijaya"),
    ("ஜய", "Jaya"),
    ("மன்மத", "Manmatha"),
    ("துர்முகி", "Durmukhi"),
    ("ஹேவிளம்பி", "Hevilambi"),
    ("விளம்பி", "Vilambi"),
    ("விகாரி", "Vikari"),
    ("சார்வரி", "Sharvari"),
    ("பிலவ", "Plava"),
    ("சுபகிருது", "Subhakrith"),
    ("சோபகிருது", "Shobhakrith"),
    ("குரோதி", "Krodhi"),
    ("விசுவாவசு", "Vishvavasu"),
    ("பராபவ", "Parabhava"),
    ("பிலவங்க", "Plavanga"),
    ("கீலக", "Keelaka"),
    ("சௌமிய", "Saumya"),
    ("சாதாரண", "Sadharana"),
    ("விரோதிகிருது", "Virodhikrith"),
    ("பரிதாபி", "Parithapi"),
    ("பிரமாதீச", "Pramadeesa"),
    ("ஆனந்த", "Ananda"),
    ("ராட்சச", "Rakshasa"),
    ("நள", "Nala"),
    ("பிங்கள", "Pingala"),
    ("காளயுக்தி", "Kalayukthi"),
    ("சித்தார்த்தி", "Siddharthi"),
    ("ரௌத்திரி", "Raudri"),
    ("துன்மதி", "Durmathi"),
    ("துந்துபி", "Dundubhi"),
    ("ருத்ரோத்காரி", "Rudhirodgari"),
    ("ரக்தாட்சி", "Raktakshi"),
    ("குரோதன", "Krodhana"),
    ("அட்சய", "Akshaya"),
)


TAMIL_YEAR_CYCLE_LENGTH = len(TAMIL_YEAR_NAMES)


# ---------------------------------------------------------------------------
# Gregorian -> Tamil year reference
# ---------------------------------------------------------------------------

# The Tamil 60-year cycle starts with Prabhava.
#
# 1987 Tamil New Year (Chithirai 1) began the Prabhava year.
# This reference is used only for identifying the year-cycle position.
#
# Astronomical month boundaries are calculated separately.
TAMIL_YEAR_REFERENCE = 1987


__all__ = [
    "Rasi",
    "TamilMonthInfo",
    "TAMIL_MONTHS",
    "TAMIL_MONTH_BY_RASI",
    "TAMIL_MONTH_BY_NAME",
    "TAMIL_YEAR_NAMES",
    "TAMIL_YEAR_CYCLE_LENGTH",
    "TAMIL_YEAR_REFERENCE",
]