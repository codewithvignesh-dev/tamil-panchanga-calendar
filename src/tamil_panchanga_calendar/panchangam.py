"""Daily Panchangam calculations at the local sunrise."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

import swisseph as swe

from .astronomy import (
    DEFAULT_AYANAMSHA,
    datetime_from_julian_day,
    julian_day_from_datetime,
)


class PanchangamError(RuntimeError):
    """Raised when a daily Panchangam value cannot be calculated."""


WEEKDAY_NAMES_TAMIL = (
    "திங்கட்கிழமை",
    "செவ்வாய்க்கிழமை",
    "புதன்கிழமை",
    "வியாழக்கிழமை",
    "வெள்ளிக்கிழமை",
    "சனிக்கிழமை",
    "ஞாயிற்றுக்கிழமை",
)

WEEKDAY_NAMES_ENGLISH = (
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
)


@dataclass(frozen=True, slots=True)
class Panchangam:
    """Panchangam values observed at sunrise, with their ending times."""

    tithi_name_ta: str
    tithi_name_en: str
    paksha_name_ta: str
    paksha_name_en: str
    vara_name_ta: str
    vara_name_en: str
    nakshatra_name_ta: str
    nakshatra_name_en: str
    yoga_name_ta: str
    yoga_name_en: str
    karana_name_ta: str
    karana_name_en: str
    sunrise: datetime
    sunset: datetime
    tithi_ends_at: datetime
    nakshatra_ends_at: datetime
    yoga_ends_at: datetime
    karana_ends_at: datetime

    def as_dict(self) -> dict[str, str]:
        """Return JSON-friendly Panchangam values."""
        return {
            "tithi_tamil": self.tithi_name_ta,
            "tithi_english": self.tithi_name_en,
            "paksha_tamil": self.paksha_name_ta,
            "paksha_english": self.paksha_name_en,
            "vara_tamil": self.vara_name_ta,
            "vara_english": self.vara_name_en,
            "nakshatra_tamil": self.nakshatra_name_ta,
            "nakshatra_english": self.nakshatra_name_en,
            "yoga_tamil": self.yoga_name_ta,
            "yoga_english": self.yoga_name_en,
            "karana_tamil": self.karana_name_ta,
            "karana_english": self.karana_name_en,
            "sunrise": self.sunrise.isoformat(),
            "sunset": self.sunset.isoformat(),
            "tithi_ends_at": self.tithi_ends_at.isoformat(),
            "nakshatra_ends_at": self.nakshatra_ends_at.isoformat(),
            "yoga_ends_at": self.yoga_ends_at.isoformat(),
            "karana_ends_at": self.karana_ends_at.isoformat(),
        }


_TITHIS = (
    ("பிரதமை", "Pratipada"),
    ("துவிதியை", "Dvitiya"),
    ("திருதியை", "Tritiya"),
    ("சதுர்த்தி", "Chaturthi"),
    ("பஞ்சமி", "Panchami"),
    ("சஷ்டி", "Shashthi"),
    ("சப்தமி", "Saptami"),
    ("அஷ்டமி", "Ashtami"),
    ("நவமி", "Navami"),
    ("தசமி", "Dashami"),
    ("ஏகாதசி", "Ekadashi"),
    ("துவாதசி", "Dvadashi"),
    ("திரயோதசி", "Trayodashi"),
    ("சதுர்த்தசி", "Chaturdashi"),
    ("பௌர்ணமி", "Purnima"),
    ("பிரதமை", "Pratipada"),
    ("துவிதியை", "Dvitiya"),
    ("திருதியை", "Tritiya"),
    ("சதுர்த்தி", "Chaturthi"),
    ("பஞ்சமி", "Panchami"),
    ("சஷ்டி", "Shashthi"),
    ("சப்தமி", "Saptami"),
    ("அஷ்டமி", "Ashtami"),
    ("நவமி", "Navami"),
    ("தசமி", "Dashami"),
    ("ஏகாதசி", "Ekadashi"),
    ("துவாதசி", "Dvadashi"),
    ("திரயோதசி", "Trayodashi"),
    ("சதுர்த்தசி", "Chaturdashi"),
    ("அமாவாசை", "Amavasya"),
)

_NAKSHATRAS = (
    ("அசுவினி", "Ashwini"),
    ("பரணி", "Bharani"),
    ("கார்த்திகை", "Krittika"),
    ("ரோகிணி", "Rohini"),
    ("மிருகசீரிடம்", "Mrigashirsha"),
    ("திருவாதிரை", "Ardra"),
    ("புனர்பூசம்", "Punarvasu"),
    ("பூசம்", "Pushya"),
    ("ஆயில்யம்", "Ashlesha"),
    ("மகம்", "Magha"),
    ("பூரம்", "Purva Phalguni"),
    ("உத்திரம்", "Uttara Phalguni"),
    ("அஸ்தம்", "Hasta"),
    ("சித்திரை", "Chitra"),
    ("சுவாதி", "Swati"),
    ("விசாகம்", "Vishakha"),
    ("அனுஷம்", "Anuradha"),
    ("கேட்டை", "Jyeshtha"),
    ("மூலம்", "Mula"),
    ("பூராடம்", "Purva Ashadha"),
    ("உத்திராடம்", "Uttara Ashadha"),
    ("திருவோணம்", "Shravana"),
    ("அவிட்டம்", "Dhanishta"),
    ("சதயம்", "Shatabhisha"),
    ("பூரட்டாதி", "Purva Bhadrapada"),
    ("உத்திரட்டாதி", "Uttara Bhadrapada"),
    ("ரேவதி", "Revati"),
)

_YOGAS = (
    ("விஷ்கம்பம்", "Vishkambha"),
    ("ப்ரீதி", "Priti"),
    ("ஆயுஷ்மான்", "Ayushman"),
    ("சௌபாக்யம்", "Saubhagya"),
    ("சோபனம்", "Shobhana"),
    ("அதிகண்டம்", "Atiganda"),
    ("சுகர்மம்", "Sukarma"),
    ("திருதி", "Dhriti"),
    ("சூலம்", "Shula"),
    ("கண்டம்", "Ganda"),
    ("விருத்தி", "Vriddhi"),
    ("திருவம்", "Dhruva"),
    ("வியாகாதம்", "Vyaghata"),
    ("ஹர்ஷணம்", "Harshana"),
    ("வஜ்ரம்", "Vajra"),
    ("சித்தி", "Siddhi"),
    ("வியதீபாதம்", "Vyatipata"),
    ("வரீயான்", "Variyan"),
    ("பரிகம்", "Parigha"),
    ("சிவம்", "Shiva"),
    ("சித்தம்", "Siddha"),
    ("சாத்தியம்", "Sadhya"),
    ("சுபம்", "Shubha"),
    ("சுக்கிரம்", "Shukla"),
    ("பிரம்மம்", "Brahma"),
    ("ஐந்திரம்", "Indra"),
    ("வைதிருதி", "Vaidhriti"),
)

_MOVABLE_KARANAS = (
    ("பவம்", "Bava"),
    ("பாலவம்", "Balava"),
    ("கௌலவம்", "Kaulava"),
    ("தைதுலம்", "Taitila"),
    ("கரசை", "Garaja"),
    ("வணிசை", "Vanija"),
    ("பத்திரை", "Vishti"),
)

_FIXED_KARANAS = (
    ("கிம்ஸ்துக்னம்", "Kimstughna"),
    ("சகுனி", "Shakuni"),
    ("சதுஷ்பாதம்", "Chatushpada"),
    ("நாகவம்", "Naga"),
)


def _position(julian_day: float, body: int) -> float:
    swe.set_sid_mode(DEFAULT_AYANAMSHA)
    try:
        coordinates, _flags = swe.calc_ut(
            julian_day,
            body,
            swe.FLG_SWIEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED,
        )
    except swe.Error as exc:
        body_name = "Sun" if body == swe.SUN else "Moon"
        raise PanchangamError(
            f"Unable to calculate the {body_name} position."
        ) from exc
    return coordinates[0] % 360.0


def _phase(julian_day: float, kind: str) -> float:
    sun = _position(julian_day, swe.SUN)
    if kind == "nakshatra":
        return _position(julian_day, swe.MOON)
    moon = _position(julian_day, swe.MOON)
    if kind == "yoga":
        return (sun + moon) % 360.0
    return (moon - sun) % 360.0


def _next_boundary(
    start: datetime,
    kind: str,
    segment_degrees: float,
) -> datetime:
    start_jd = julian_day_from_datetime(start)
    start_phase = _phase(start_jd, kind)
    target_phase = (
        (int(start_phase // segment_degrees) + 1)
        * segment_degrees
    )
    target_delta = target_phase - start_phase

    left = start
    left_phase = start_phase
    progress = 0.0
    for _ in range(48):
        right = left + timedelta(hours=1)
        right_phase = _phase(julian_day_from_datetime(right), kind)
        step = (right_phase - left_phase) % 360.0
        next_progress = progress + step
        if next_progress >= target_delta:
            low = left
            high = right
            left_progress = progress
            while high - low > timedelta(seconds=1):
                middle = low + (high - low) / 2
                middle_phase = _phase(
                    julian_day_from_datetime(middle),
                    kind,
                )
                middle_progress = left_progress + (
                    (middle_phase - left_phase) % 360.0
                )
                if middle_progress < target_delta:
                    low = middle
                else:
                    high = middle
            return high
        left = right
        left_phase = right_phase
        progress = next_progress

    raise PanchangamError(
        f"Unable to find the next {kind} boundary within 48 hours."
    )


def _solar_event(
    value: date,
    local_timezone: ZoneInfo,
    latitude: float,
    longitude: float,
    event_flag: int,
) -> datetime:
    local_midnight = datetime.combine(
        value,
        time.min,
        tzinfo=local_timezone,
    )
    start_jd = julian_day_from_datetime(
        local_midnight.astimezone(timezone.utc)
    )
    try:
        result, times = swe.rise_trans(
            start_jd,
            swe.SUN,
            event_flag,
            (longitude, latitude, 0.0),
            1013.25,
            15.0,
            swe.FLG_SWIEPH,
        )
    except swe.Error as exc:
        raise PanchangamError(
            "Unable to calculate sunrise or sunset for the given location."
        ) from exc
    if result != 0:
        raise PanchangamError(
            "Sunrise or sunset is unavailable for the given date and location."
        )
    return datetime_from_julian_day(times[0]).astimezone(local_timezone)


def _sunset_for_date(
    value: date,
    local_timezone: ZoneInfo,
    latitude: float,
    longitude: float,
) -> datetime:
    return _solar_event(
        value,
        local_timezone,
        latitude,
        longitude,
        swe.CALC_SET,
    )


def calculate_panchangam(
    value: date,
    local_timezone: ZoneInfo,
    *,
    latitude: float,
    longitude: float,
) -> Panchangam:
    """Calculate the Panchangam observed at sunrise on a local date."""
    sunrise = _solar_event(
        value, local_timezone, latitude, longitude, swe.CALC_RISE
    )
    sunset = _sunset_for_date(
        value,
        local_timezone,
        latitude,
        longitude,
    )
    jd = julian_day_from_datetime(sunrise)
    sun = _position(jd, swe.SUN)
    moon = _position(jd, swe.MOON)
    elongation = (moon - sun) % 360.0

    tithi_index = int(elongation // 12.0)
    nakshatra_index = int(moon // (360.0 / 27))
    yoga_index = int(((sun + moon) % 360.0) // (360.0 / 27))
    karana_index = int(elongation // 6.0)
    if karana_index == 0:
        karana = _FIXED_KARANAS[0]
    elif karana_index >= 57:
        karana = _FIXED_KARANAS[karana_index - 56]
    else:
        karana = _MOVABLE_KARANAS[(karana_index - 1) % 7]

    return Panchangam(
        tithi_name_ta=_TITHIS[tithi_index][0],
        tithi_name_en=_TITHIS[tithi_index][1],
        paksha_name_ta="சுக்ல பக்ஷம்" if tithi_index < 15 else "கிருஷ்ண பக்ஷம்",
        paksha_name_en="Shukla Paksha" if tithi_index < 15 else "Krishna Paksha",
        vara_name_ta=WEEKDAY_NAMES_TAMIL[value.weekday()],
        vara_name_en=WEEKDAY_NAMES_ENGLISH[value.weekday()],
        nakshatra_name_ta=_NAKSHATRAS[nakshatra_index][0],
        nakshatra_name_en=_NAKSHATRAS[nakshatra_index][1],
        yoga_name_ta=_YOGAS[yoga_index][0],
        yoga_name_en=_YOGAS[yoga_index][1],
        karana_name_ta=karana[0],
        karana_name_en=karana[1],
        sunrise=sunrise,
        sunset=sunset,
        tithi_ends_at=_next_boundary(sunrise, "tithi", 12.0),
        nakshatra_ends_at=_next_boundary(sunrise, "nakshatra", 360.0 / 27),
        yoga_ends_at=_next_boundary(sunrise, "yoga", 360.0 / 27),
        karana_ends_at=_next_boundary(sunrise, "karana", 6.0),
    )


__all__ = [
    "Panchangam",
    "PanchangamError",
    "WEEKDAY_NAMES_TAMIL",
    "WEEKDAY_NAMES_ENGLISH",
    "calculate_panchangam",
]
