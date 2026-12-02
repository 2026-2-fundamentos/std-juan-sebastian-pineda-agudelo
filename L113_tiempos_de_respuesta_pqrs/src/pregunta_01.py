import os

import numpy as np
import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    (docstring original)
    """
    partes = []
    for canal, archivo in [
        ("web", "data/historical_requests_web.csv.gz"),
        ("letter", "data/historical_requests_letter.csv.gz"),
    ]:
        d = pd.read_csv(archivo)
        d = d.drop_duplicates()  # filas idénticas dentro del canal
        d["channel"] = canal
        partes.append(d)
    df = pd.concat(partes, ignore_index=True)

    df["in_date"] = pd.to_datetime(df["in_date"])
    df["out_date"] = pd.to_datetime(df["out_date"])

    df["answered"] = df["out_date"].notna()
    df["year"] = df["in_date"].dt.year

    # Días calendario
    df["calendar_days"] = (df["out_date"] - df["in_date"]).dt.days

    # Días hábiles (lunes a viernes) posteriores a la entrada, hasta la
    # respuesta incluida: busday_count cuenta [inicio, fin), por eso +1 día.
    resp = df["out_date"].dropna()
    ent = df.loc[resp.index, "in_date"]
    habiles = np.busday_count(
        (ent + pd.Timedelta(days=1)).values.astype("datetime64[D]"),
        (resp + pd.Timedelta(days=1)).values.astype("datetime64[D]"),
    )
    df["business_days"] = np.nan
    df.loc[resp.index, "business_days"] = habiles

    # Cumple el plazo: respondida en 15 días hábiles o menos
    df["on_time"] = df["answered"] & (df["business_days"] <= 15)

    # ---------------- 1. resumen por canal ----------------
    g = df.groupby("channel")
    channel = pd.DataFrame(
        {
            "requests": g.size(),
            "answered": g["answered"].sum().astype(int),
            "median_business_days": g["business_days"].median(),
            "on_time_rate": g["on_time"].mean(),
        }
    ).reset_index()
    channel["pending"] = channel["requests"] - channel["answered"]
    channel = channel[
        [
            "channel", "requests", "answered", "pending",
            "median_business_days", "on_time_rate",
        ]
    ].sort_values("channel").reset_index(drop=True)

    # ---------------- 2. resumen por año y canal ----------------
    g = df.groupby(["year", "channel"])
    yearly = pd.DataFrame(
        {
            "requests": g.size(),
            "answered": g["answered"].sum().astype(int),
            "on_time_rate": g["on_time"].mean(),
        }
    ).reset_index()
    yearly["pending"] = yearly["requests"] - yearly["answered"]
    yearly = yearly[["year", "channel", "requests", "pending", "on_time_rate"]]
    yearly = yearly.sort_values(["year", "channel"]).reset_index(drop=True)

    # ---------------- 3. resumen por día de entrada ----------------
    g = df.groupby("day_name")
    entry_day = pd.DataFrame(
        {
            "requests": g.size(),
            "median_calendar_days": g["calendar_days"].median(),
            "median_business_days": g["business_days"].median(),
            "weekday": g["in_date"].agg(lambda s: s.dt.dayofweek.iloc[0]),
        }
    ).reset_index()
    entry_day = (
        entry_day.sort_values("weekday")
        .drop(columns="weekday")
        .reset_index(drop=True)[
            ["day_name", "requests", "median_calendar_days", "median_business_days"]
        ]
    )

    # ---------------- salida ----------------
    os.makedirs("submission", exist_ok=True)
    channel.to_csv("submission/channel_summary.csv", index=False)
    yearly.to_csv("submission/yearly_summary.csv", index=False)
    entry_day.to_csv("submission/entry_day_summary.csv", index=False)

    return channel, yearly, entry_day