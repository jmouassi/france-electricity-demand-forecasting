"""Download eCO2mix consumption and weather data into data/raw/.

Usage:
    python scripts/download_data.py --start 2015-01-01 --end 2025-12-31
"""

import argparse

from demand_forecast.data import RAW_DIR, fetch_eco2mix, fetch_weather


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", default="2015-01-01")
    parser.add_argument("--end", default="2025-12-31")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    load = fetch_eco2mix()
    load = load.loc[args.start : args.end]
    load.to_csv(RAW_DIR / "eco2mix_load.csv")
    print(f"Load: {len(load):,} rows from {load.index.min()} to {load.index.max()}")

    # Ask for weather only over the dates where we actually have consumption.
    weather = fetch_weather(
        load.index.min().strftime("%Y-%m-%d"),
        load.index.max().strftime("%Y-%m-%d"),
    )
    weather.to_csv(RAW_DIR / "weather.csv")
    print(f"Weather: {len(weather):,} hourly rows")


if __name__ == "__main__":
    main()