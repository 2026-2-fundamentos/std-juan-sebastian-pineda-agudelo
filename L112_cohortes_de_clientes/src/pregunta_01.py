import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def build_cohort_analysis() -> pd.DataFrame:
    """
    (docstring original)
    """
    df = pd.read_csv("data/sales.csv.gz", usecols=["CustomerID", "OrderDate"])
    df["OrderDate"] = pd.to_datetime(df["OrderDate"])
    df = df.dropna(subset=["CustomerID", "OrderDate"])

    # Mes de la compra y mes de la primera compra de cada cliente
    df["order_period"] = df["OrderDate"].dt.to_period("M")
    df["cohort_period"] = df.groupby("CustomerID")["order_period"].transform("min")

    # Meses transcurridos desde la cohorte
    df["period_index"] = (
        (df["order_period"].dt.year - df["cohort_period"].dt.year) * 12
        + (df["order_period"].dt.month - df["cohort_period"].dt.month)
    )
    df["cohort_month"] = df["cohort_period"].astype(str)

    # Clientes distintos activos por cohorte y período
    retention = (
        df.groupby(["cohort_month", "period_index"])["CustomerID"]
        .nunique()
        .rename("active_customers")
        .reset_index()
    )

    # Tamaño de la cohorte = clientes activos en el período 0
    tamanos = (
        retention[retention["period_index"] == 0]
        .set_index("cohort_month")["active_customers"]
        .rename("cohort_size")
    )
    retention = retention.merge(tamanos, on="cohort_month")
    retention["retention_rate"] = (
        retention["active_customers"] / retention["cohort_size"]
    )
    retention = retention.sort_values(["cohort_month", "period_index"]).reset_index(
        drop=True
    )

    # ---------------- salida CSV ----------------
    os.makedirs("submission", exist_ok=True)
    retention.to_csv("submission/cohort_retention.csv", index=False)

    # ---------------- mapa de calor ----------------
    matriz = retention.pivot(
        index="cohort_month", columns="period_index", values="retention_rate"
    )  # los períodos no observables quedan como NaN (vacíos)

    fig, ax = plt.subplots(figsize=(max(8, 0.6 * matriz.shape[1] + 3),
                                    max(5, 0.4 * matriz.shape[0] + 2)))
    datos = np.ma.masked_invalid(matriz.values)
    imagen = ax.imshow(datos, cmap="Blues", vmin=0, vmax=1, aspect="auto")

    ax.set_xticks(range(matriz.shape[1]))
    ax.set_xticklabels(matriz.columns)
    ax.set_yticks(range(matriz.shape[0]))
    ax.set_yticklabels(matriz.index)
    ax.set_xlabel("Período (meses desde la primera compra)")
    ax.set_ylabel("Cohorte (mes de la primera compra)")
    ax.set_title("Retención de clientes por cohorte")

    # Valores como porcentajes (solo en celdas observadas)
    for i in range(matriz.shape[0]):
        for j in range(matriz.shape[1]):
            valor = matriz.values[i, j]
            if not np.isnan(valor):
                color = "white" if valor > 0.6 else "black"
                ax.text(j, i, f"{valor:.0%}", ha="center", va="center",
                        color=color, fontsize=7)

    barra = fig.colorbar(imagen, ax=ax)
    barra.set_label("Tasa de retención")
    barra.ax.yaxis.set_major_formatter(lambda x, _: f"{x:.0%}")

    fig.tight_layout()
    fig.savefig("submission/cohort_retention_heatmap.png", dpi=150)
    plt.close(fig)

    return retention