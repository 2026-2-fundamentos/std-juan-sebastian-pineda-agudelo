import gzip
import os

import pandas as pd


def _leer_ordenes(ruta: str) -> pd.DataFrame:
    with gzip.open(ruta, "rt", encoding="utf-8-sig") as f:
        lineas = f.readlines()

    inicio = next(
        i for i, linea in enumerate(lineas)
        if "Order ID" in linea and "Sales" in linea
    )
    encabezado = lineas[inicio]
    sep = max([",", ";", "\t"], key=encabezado.count)

    return pd.read_csv(ruta, sep=sep, skiprows=inicio, compression="gzip")


def _a_numero(serie: pd.Series) -> pd.Series:
    """Convierte texto como '$1,234.50', '1.234,50' o '29472,3789' en número."""
    if pd.api.types.is_numeric_dtype(serie):
        return serie.astype(float)

    texto = (
        serie.astype("string")
        .str.strip()
        .str.replace(r"[\$\s]", "", regex=True)
    )
    es_porcentaje = texto.str.endswith("%", na=False)
    texto = texto.str.replace("%", "", regex=False)

    # Decisión por columna: sin ningún punto, la coma es el decimal
    hay_punto = texto.str.contains(".", regex=False, na=False).any()
    hay_coma = texto.str.contains(",", regex=False, na=False).any()
    if hay_coma and not hay_punto:
        texto = texto.str.replace(",", ".", regex=False)
    else:
        texto = texto.str.replace(",", "", regex=False)

    resultado = pd.to_numeric(texto, errors="coerce")
    resultado = resultado.where(~es_porcentaje, resultado / 100)

    malos = resultado.isna() & serie.notna()
    if malos.any():
        print(f"AVISO {serie.name}: no se pudo convertir", serie[malos].unique()[:10])
    return resultado.astype(float)


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    (docstring original)
    """
    df = _leer_ordenes("data/superstore_orders.csv.gz")
    df.columns = [c.strip() for c in df.columns]

    for col in ["Sales", "Profit", "Discount"]:
        df[col] = _a_numero(df[col])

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