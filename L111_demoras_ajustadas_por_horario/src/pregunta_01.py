import os

import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    (docstring original)
    """
    df = pd.read_csv("data/flights_by_carrier_day_hour.csv.gz")

    # ---------------- 1. tasas horarias nacionales ----------------
    hourly = (
        df.groupby("scheduled_departure_hour")[
            ["operated_flights", "delayed_departure_15_flights"]
        ]
        .sum()
        .reset_index()
    )
    hourly["delay_rate"] = (
        hourly["delayed_departure_15_flights"] / hourly["operated_flights"]
    )
    hourly = hourly.sort_values("scheduled_departure_hour").reset_index(drop=True)

    # ---------------- 2. demoras esperadas por aerolínea ----------------
    por_hora = (
        df.groupby(["reporting_airline", "scheduled_departure_hour"])[
            "operated_flights"
        ]
        .sum()
        .reset_index()
        .merge(
            hourly[["scheduled_departure_hour", "delay_rate"]],
            on="scheduled_departure_hour",
        )
    )
    por_hora["expected"] = por_hora["operated_flights"] * por_hora["delay_rate"]
    esperadas = por_hora.groupby("reporting_airline")["expected"].sum()

    carriers = (
        df.groupby("reporting_airline")[
            ["operated_flights", "delayed_departure_15_flights"]
        ]
        .sum()
        .reset_index()
    )
    carriers["delay_rate"] = (
        carriers["delayed_departure_15_flights"] / carriers["operated_flights"]
    )
    carriers["expected_delayed_flights"] = carriers["reporting_airline"].map(esperadas)
    carriers["observed_to_expected_ratio"] = (
        carriers["delayed_departure_15_flights"] / carriers["expected_delayed_flights"]
    )

    # ---------------- 3. filtro y rankings ----------------
    carriers = carriers[carriers["operated_flights"] >= 100_000].copy()
    carriers["crude_rank"] = (
        carriers["delay_rate"].rank(ascending=False, method="min").astype(int)
    )
    carriers["adjusted_rank"] = (
        carriers["observed_to_expected_ratio"]
        .rank(ascending=False, method="min")
        .astype(int)
    )
    carriers = carriers.sort_values("adjusted_rank").reset_index(drop=True)
    carriers = carriers[
        [
            "reporting_airline",
            "operated_flights",
            "delayed_departure_15_flights",
            "delay_rate",
            "expected_delayed_flights",
            "observed_to_expected_ratio",
            "crude_rank",
            "adjusted_rank",
        ]
    ]

    # ---------------- salida ----------------
    os.makedirs("submission", exist_ok=True)
    hourly.to_csv("submission/hourly_delay_rates.csv", index=False)
    carriers.to_csv("submission/carrier_adjusted_delays.csv", index=False)

    return hourly, carriers