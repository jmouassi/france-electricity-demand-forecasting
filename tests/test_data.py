import pandas as pd
import pytest

from demand_forecast.data import normalize_eco2mix


def test_normalize_keeps_only_rows_with_actual_load():
    raw = pd.DataFrame(
        {
            "date_heure": [
                "2024-01-01T00:00:00+01:00",
                "2024-01-01T00:15:00+01:00",  # forecast-only row, no actual load
                "2024-01-01T00:30:00+01:00",
            ],
            "consommation": [70000, None, 69000],
        }
    )
    df = normalize_eco2mix(raw)
    assert list(df["load_mw"]) == [70000, 69000]
    assert str(df.index.tz) == "UTC"
    assert df.index[0] == pd.Timestamp("2023-12-31T23:00:00Z")


def test_normalize_accepts_website_column_names():
    raw = pd.DataFrame(
        {"Date et Heure": ["2024-06-01T12:00:00+02:00"], "Consommation (MW)": [45000]}
    )
    assert normalize_eco2mix(raw)["load_mw"].iloc[0] == 45000


def test_normalize_explains_missing_columns():
    with pytest.raises(KeyError, match="Columns available"):
        normalize_eco2mix(pd.DataFrame({"foo": [1]}))
