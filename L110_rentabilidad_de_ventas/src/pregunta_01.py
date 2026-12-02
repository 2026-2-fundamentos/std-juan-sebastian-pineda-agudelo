import os

import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    (docstring original)
    """
    df = pd.read_csv("data/superstore_orders.csv.gz")

    df["loss"] = df["Profit"] < 0
    df["loss_amount"] = (-df["Profit"]).where(df["loss"], 0.0)

    # ---------------- 1. resumen general ----------------
    sales = df["Sales"].sum()
    profit = df["Profit"].sum()
    loss_lines = int(df["loss"].sum())
    summary = pd.DataFrame(
        [
            {
                "lines": len(df),
                "orders": df["Order ID"].nunique(),
                "sales": sales,
                "profit": profit,
                "profit_margin": profit / sales,
                "loss_lines": loss_lines,
                "loss_line_rate": loss_lines / len(df),
                "lost_profit": df["loss_amount"].sum(),
            }
        ]
    )

    # ---------------- 2. rangos de descuento ----------------
    bandas = ["0%", "1%-5%", "6%-10%", "más de 10%"]

    def rango(d):
        if d == 0:
            return "0%"
        if d <= 0.05:
            return "1%-5%"
        if d <= 0.10:
            return "6%-10%"
        return "más de 10%"

    df["discount_band"] = df["Discount"].apply(rango)

    g = df.groupby("discount_band")
    discount = pd.DataFrame(
        {
            "lines": g.size(),
            "sales": g["Sales"].sum(),
            "profit": g["Profit"].sum(),
            "loss_lines": g["loss"].sum(),
            "lost_profit": g["loss_amount"].sum(),
        }
    )
    discount["profit_margin"] = discount["profit"] / discount["sales"]
    discount["loss_line_rate"] = discount["loss_lines"] / discount["lines"]
    discount = (
        discount.reindex(bandas)
        .dropna(subset=["lines"])
        .reset_index()[
            [
                "discount_band", "lines", "sales", "profit",
                "profit_margin", "loss_line_rate", "lost_profit",
            ]
        ]
    )
    discount["lines"] = discount["lines"].astype(int)

    # ---------------- 3. segmentos prioritarios ----------------
    claves = ["Customer Segment", "Product Category"]
    g = df.groupby(claves)
    seg = pd.DataFrame(
        {
            "lines": g.size(),
            "sales": g["Sales"].sum(),
            "profit": g["Profit"].sum(),
            "lost_profit": g["loss_amount"].sum(),
        }
    ).reset_index()
    seg["profit_margin"] = seg["profit"] / seg["sales"]
    priority = (
        seg[seg["lines"] >= 100]
        .sort_values("lost_profit", ascending=False)
        .head(5)
        .reset_index(drop=True)[
            claves + ["lines", "sales", "profit", "profit_margin", "lost_profit"]
        ]
    )

    # ---------------- salida ----------------
    redondeo = 4
    summary = summary.round(redondeo)
    discount = discount.round(redondeo)
    priority = priority.round(redondeo)

    os.makedirs("submission", exist_ok=True)
    summary.to_csv("submission/profitability_summary.csv", index=False)
    discount.to_csv("submission/discount_summary.csv", index=False)
    priority.to_csv("submission/priority_segments.csv", index=False)

    return summary, discount, priority