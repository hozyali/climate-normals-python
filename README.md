# climate-normals (Python)

![WorldWeatherWeb](https://img.shields.io/badge/WorldWeatherWeb-climate%20data-0b3d66) ![License](https://img.shields.io/badge/license-see%20LICENSE-green) ![Destinations](https://img.shields.io/badge/destinations-158-blue)

> Free travel-weather tools and climate data from [WorldWeatherWeb](https://worldweatherweb.com) · [WordPress plugin](https://wordpress.org/plugins/worldweatherweb-climate-widget/) · [Widget picker](https://worldweatherweb.com/widget/)


Monthly climate normals for **158 travel destinations** — 100 cities,
38 countries and 20 US states, 12 months each (1,896 destination-months) —
bundled as a dependency-free Python package. No API key, no network calls:
the data ships inside the package.

Compiled by [WorldWeatherWeb](https://worldweatherweb.com) from NASA POWER climatology
(temperature, rainfall, humidity) and Meteostat station normals (sunshine
hours where available). Each row carries its provenance flags
(`climate_source`, `sun_source`) and a link to the full destination-month
guide.

## Install

```bash
pip install worldweatherweb-climate-normals   # once published on PyPI
# or, from a clone of this repo:
pip install .
```

Requires Python 3.9+. Zero runtime dependencies.

## Usage

```python
import climate_normals as cn

cn.get("Paris", 9)
# {'destination': 'Paris', 'month': 'September', 'avg_high_c': ..., 
#   'rain_mm': ..., 'comfort_score_1_10': ..., 'source_url': 'https://worldweatherweb.com/weather/paris/september/', ...}

cn.get("bali", "June")["avg_high_c"]        # name or slug; 1-12, name or "jun"
cn.best_months("Kyoto")                     # 3 most comfortable months, best first
cn.best_months("Kyoto", n=12)               # full year, ranked
cn.compare("Paris", "London", month=6)      # same month, side by side
cn.compare("Paris", "London", "Rome", 6)    # month may be positional
cn.destinations()                           # all 158 places
cn.search("italy")                          # substring search name/country
```

`get` returns typed values: `avg_high_c`, `avg_low_c`, `avg_temp_c`,
`avg_high_f`, `avg_low_f`, `rain_mm`, `rain_days`, `humidity_pct`,
`sun_hours_per_day`, `comfort_score_1_10` (1–10; method:
https://worldweatherweb.com/guides/how-our-comfort-score-works/), plus `country`,
`representative_locality`, coordinates, provenance flags and `source_url`.

Country and US-state rows represent one named locality
(`representative_locality`), not a national average. Normals describe
typical conditions, not a forecast.

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v   # or: pip install . first
```

## Licence

Code: MIT (see `LICENSE`). Bundled data: CC BY 4.0 — attribute
WorldWeatherWeb, NASA POWER and Meteostat (see `DATA-LICENSE.md`):

> WorldWeatherWeb Climate Normals, https://worldweatherweb.com — underlying data NASA POWER and Meteostat, CC BY 4.0.

## Links

- Destination climate guides: https://worldweatherweb.com
- WordPress plugin (climate widget for your own site): https://wordpress.org/plugins/worldweatherweb-climate-widget/
- Comfort-score method: https://worldweatherweb.com/guides/how-our-comfort-score-works/