# France electricity demand forecasting

Day-ahead forecasting of French national electricity consumption, built on public data from RTE's eCO2mix and historical weather from Open-Meteo.

> Work in progress. Results and charts will be added as each step is completed.

## Why this project

Grid operators, utilities and energy traders all need to know tomorrow's demand: it drives which plants run, how much power is imported, and day-ahead prices. Demand depends mostly on the calendar (hour, weekday, holidays) and on temperature, which makes it a good, measurable forecasting problem.

## Data

| Source | What | Resolution |
| --- | --- | --- |
| [RTE eCO2mix, consolidated national data](https://odre.opendatasoft.com/explore/dataset/eco2mix-national-cons-def/) | Actual national consumption (MW) | 30 min |
| [Open-Meteo historical weather API](https://open-meteo.com/en/docs/historical-weather-api) | 2 m temperature in five large French cities | 1 hour |

Only public open data is used.

### Data notes

- The repeated hours at the October daylight-saving change appears only once in eCO2mix, so two-half hours per year are missing (00:00 and 00:30 UTC).
- All timestamps are stored in UTC; calendar features are computed in Paris local time.

## Plan

1. Download and clean the data — done
2. Exploratory analysis: daily, weekly and yearly patterns, temperature sensitivity
3. Baselines: same hour last week, seasonal naive
4. Gradient boosting model (LightGBM) with calendar and temperature features
5. Honest evaluation: time-based split, error by season, comparison with RTE's own day-ahead forecast

## How to run

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
pytest
python scripts/download_data.py --start 2015-01-01 --end 2025-12-31
```

## Author

Jade Mouassi, Data & AI engineering student at ECE Paris.
