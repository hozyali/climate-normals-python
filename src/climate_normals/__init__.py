"""Monthly climate normals for 158 travel destinations.

Data compiled by WorldWeatherWeb (https://worldweatherweb.com) from
NASA POWER climatology and Meteostat station normals, CC BY 4.0.
See DATA-LICENSE.md in the repository for attribution requirements.
"""
from __future__ import annotations

import csv
import re
from functools import lru_cache
from importlib import resources

__all__ = ["get", "best_months", "compare", "destinations", "search", "ATTRIBUTION"]
__version__ = "0.1.0"

ATTRIBUTION = (
    "WorldWeatherWeb Climate Normals, https://worldweatherweb.com \u2014 "
    "underlying data NASA POWER and Meteostat, CC BY 4.0."
)

_MONTHS = ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"]
_NUMERIC = {
    "latitude": float, "longitude": float, "month_number": int,
    "avg_high_c": float, "avg_low_c": float, "avg_temp_c": float,
    "avg_high_f": float, "avg_low_f": float, "rain_mm": float,
    "rain_days": float, "humidity_pct": int, "sun_hours_per_day": float,
    "comfort_score_1_10": int,
}


def _norm(text):
    return re.sub(r"[^a-z0-9]+", "-", str(text).strip().lower()).strip("-")


@lru_cache(maxsize=1)
def _load():
    path = resources.files("climate_normals").joinpath(
        "data/worldweatherweb-climate-normals.csv")
    with path.open(newline="", encoding="utf-8") as fh:
        rows = []
        for raw in csv.DictReader(fh):
            row = dict(raw)
            for key, cast in _NUMERIC.items():
                row[key] = cast(row[key])
            rows.append(row)
    by_place = {}
    for row in rows:
        by_place.setdefault(row["slug"], []).append(row)
    for months in by_place.values():
        months.sort(key=lambda r: r["month_number"])
    return rows, by_place


def _resolve(place):
    _, by_place = _load()
    key = _norm(place)
    if key in by_place:
        return key
    # fall back to matching the display name / representative locality
    for slug, months in by_place.items():
        first = months[0]
        if key in (_norm(first["destination"]), _norm(first["representative_locality"])):
            return slug
    raise KeyError(
        f"Unknown destination {place!r}. Use destinations() or search() "
        "to list the 158 available places.")


def _month_number(month):
    if isinstance(month, int) and not isinstance(month, bool):
        if 1 <= month <= 12:
            return month
        raise ValueError(f"month must be 1-12, got {month}")
    key = str(month).strip().lower()
    for i, name in enumerate(_MONTHS, 1):
        if key in (name.lower(), name[:3].lower()):
            return i
    raise ValueError(f"Unknown month {month!r}; use 1-12 or a month name.")


def destinations():
    """Return the 158 destinations as dicts (name, slug, type, country, guide_url)."""
    _, by_place = _load()
    out = []
    for slug in sorted(by_place):
        r = by_place[slug][0]
        out.append({
            "destination": r["destination"], "slug": slug,
            "destination_type": r["destination_type"], "country": r["country"],
            "representative_locality": r["representative_locality"],
            "latitude": r["latitude"], "longitude": r["longitude"],
            "guide_url": f"https://worldweatherweb.com/weather/{slug}/",
        })
    return out


def search(query):
    """Case-insensitive substring search over destination and country names."""
    q = str(query).strip().lower()
    return [d for d in destinations()
            if q in d["destination"].lower() or q in d["country"].lower()]


def get(place, month):
    """Climate normals for one destination in one month.

    >>> get("Paris", 9)["month"]
    'September'
    >>> get("bali", "June")["destination"]
    'Bali'

    `place` accepts a display name ("New York City") or slug ("new-york-city");
    `month` accepts 1-12, a full name, or a 3-letter abbreviation.
    Returns a dict with typed numeric values (temperatures in C and F,
    rain_mm, rain_days, humidity_pct, sun_hours_per_day, comfort_score_1_10,
    provenance flags and the source guide URL).
    """
    _, by_place = _load()
    return dict(by_place[_resolve(place)][_month_number(month) - 1])


def best_months(place, n=3):
    """The `n` most comfortable months for a destination, best first.

    Ranked by WorldWeatherWeb comfort score (1-10), ties broken by lower
    rainfall, then more sunshine. Returns a list of month dicts (see `get`).
    """
    if not isinstance(n, int) or not 1 <= n <= 12:
        raise ValueError("n must be an integer between 1 and 12")
    _, by_place = _load()
    months = sorted(
        by_place[_resolve(place)],
        key=lambda r: (-r["comfort_score_1_10"], r["rain_mm"],
                       -r["sun_hours_per_day"], r["month_number"]))
    return [dict(r) for r in months[:n]]


def compare(*places, month=None):
    """Compare two or more destinations in the same month.

    >>> [r["destination"] for r in compare("Paris", "London", month=6)]
    ['Paris', 'London']

    The month may also be passed positionally as the last argument:
    ``compare("Paris", "London", 6)``. Returns one dict per place, in the
    order given (each as returned by `get`).
    """
    places = list(places)
    if places and isinstance(places[-1], (int, str)) and month is None:
        # trailing month: int, or a month name that is not a destination
        last = places[-1]
        if isinstance(last, int) or str(last).strip().lower() in (
                [m.lower() for m in _MONTHS] + [m[:3].lower() for m in _MONTHS]):
            month = places.pop()
    if month is None:
        raise TypeError("compare() needs a month, e.g. compare('Paris', 'London', month=6)")
    if len(places) < 2:
        raise TypeError("compare() needs at least two destinations")
    return [get(place, month) for place in places]
