"""Download and clean public data: RTE eCO2mix national consumption and Open-Meteo weather.

Only public open data is used. Nothing here comes from RTE internal systems.
"""

from __future__ import annotations

import io
from pathlib import Path

import pandas as pd
import requests

ECO2MIX_EXPORT_URL = (
    "https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/"
    "eco2mix-national-cons-def/exports/csv"
)
OPEN_METEO_ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"
# Absolute path, so scripts and notebooks find the data wherever they run from.
PROJECT_ROOT = Path(__file__).resolve().parents[2]  # data.py -> demand_forecast -> src -> root
RAW_DIR = PROJECT_ROOT / "data" / "raw"

# Column names can differ between the API export and the website download,
# so we accept several spellings and map them to one clean name.
DATETIME_CANDIDATES = ["date_heure", "Date et Heure", "date_et_heure"]
CONSUMPTION_CANDIDATES = ["consommation", "Consommation (MW)", "consommation_mw"]
FORECAST_J1_CANDIDATES = ["prevision_j1", "Prévision J-1 (MW)"]

# Five large cities spread across France. Equal weights for now:
# weighting them by population is one of the improvements to make.
CITIES = {
    "paris": (48.8566, 2.3522),
    "lyon": (45.7640, 4.8357),
    "marseille": (43.2965, 5.3698),
    "lille": (50.6292, 3.0573),
    "toulouse": (43.6047, 1.4442),
}


def _find_column(df: pd.DataFrame, candidates: list[str]) -> str:
    for name in candidates:
        if name in df.columns:
            return name
    raise KeyError(
        f"None of {candidates} found. Columns available: {list(df.columns)}"
    )


def normalize_eco2mix(raw: pd.DataFrame) -> pd.DataFrame:
    """Return one row per timestamp (UTC) with `load_mw` and, if available, `forecast_j1_mw`.

    The raw file mixes half-hourly actuals with quarter-hourly forecasts,
    so rows without an actual consumption value are dropped.
    """
    dt_col = _find_column(raw, DATETIME_CANDIDATES)
    load_col = _find_column(raw, CONSUMPTION_CANDIDATES)

    df = pd.DataFrame(
        {
            "timestamp": pd.to_datetime(raw[dt_col], utc=True),
            "load_mw": pd.to_numeric(raw[load_col], errors="coerce"),
        }
    )

    # RTE's own day-ahead forecast, kept for the final comparison
    forecast_col = next((c for c in FORECAST_J1_CANDIDATES if c in raw.columns), None)
    if forecast_col is not None:
        df["forecast_j1_mw"] = pd.to_numeric(raw[forecast_col], errors="coerce")

    df = df.dropna(subset=["load_mw"])
    df = df.drop_duplicates(subset="timestamp").sort_values("timestamp")
    return df.set_index("timestamp")


def fetch_eco2mix(timeout: int = 120) -> pd.DataFrame:
    """Download the full consolidated eCO2mix national dataset (since 2012)."""
     # Only the 3 columns we use, instead of the 37 in the dataset.
    response = requests.get(
        ECO2MIX_EXPORT_URL,
        params={
            "delimiter" : ",",
            "select" : "date_heure,consommation,prevision_j1",
        },
        timeout=timeout,
    )

    response.raise_for_status()
    raw = pd.read_csv(io.StringIO(response.text), sep=";")
    print(f"eCO2mix: {len(raw):,} raw rows, columns: {list(raw.columns)}")
    return normalize_eco2mix(raw)


def fetch_city_temperature(lat: float, lon: float, start: str, end: str) -> pd.Series:
    """Hourly 2 m temperature (deg C, UTC) for one location from Open-Meteo."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start,
        "end_date": end,
        "hourly": "temperature_2m",
        "timezone": "UTC",
    }
    response = requests.get(OPEN_METEO_ARCHIVE_URL, params=params, timeout=60)
    response.raise_for_status()
    hourly = response.json()["hourly"]
    index = pd.to_datetime(hourly["time"]).tz_localize("UTC")
    return pd.Series(hourly["temperature_2m"], index=index, name="temperature_c")


def fetch_weather(start: str, end: str) -> pd.DataFrame:
    """One temperature column per city, plus their simple average."""
    columns = {
        city: fetch_city_temperature(lat, lon, start, end)
        for city, (lat, lon) in CITIES.items()
    }
    weather = pd.DataFrame(columns)
    weather["temp_mean_c"] = weather.mean(axis=1)
    weather.index.name = "timestamp"
    return weather
