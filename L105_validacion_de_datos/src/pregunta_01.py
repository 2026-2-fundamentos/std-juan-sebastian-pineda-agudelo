import json
import os
import re

import pandas as pd


def main():
    """
    (docstring original)
    """
    requeridas = [
        "supplier_id", "supplier", "country", "city", "purchase_date",
        "amount", "discount", "weight", "units", "unit_price", "contact_email",
    ]

    # Todo se lee como texto y sin convertir "N/A" ni vacíos a NaN,
    # para no modificar ningún valor del archivo.
    df = pd.read_csv(
        "data/ventas.csv.gz",
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
    )

    # Normalización de encabezados
    df.columns = [
        re.sub(r"\s+", "_", c.replace("\ufeff", "").strip().lower())
        for c in df.columns
    ]

    columnas = list(df.columns)
    faltantes_mask = df.apply(lambda col: col.str.strip().isin(["", "N/A"]))

    # Duplicados de supplier_id (se ignoran los id faltantes)
    if "supplier_id" in df.columns:
        ids = df["supplier_id"]
        validos = ~faltantes_mask["supplier_id"]
        dup_ids = int(ids[validos].duplicated(keep=False).sum())
    else:
        dup_ids = 0

    # Correos inválidos (los faltantes también cuentan como inválidos)
    patron_email = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    if "contact_email" in df.columns:
        invalid_email = int(
            (~df["contact_email"].str.strip().apply(
                lambda v: bool(patron_email.match(v))
            )).sum()
        )
    else:
        invalid_email = 0

    # Unidades inválidas: numéricas que no son enteros positivos
    invalid_units = 0
    if "units" in df.columns:
        numeros = pd.to_numeric(df["units"].str.strip(), errors="coerce").dropna()
        invalid_units = int(((numeros <= 0) | (numeros != numeros.round())).sum())

    reporte = {
        "row_count": int(len(df)),
        "column_count": int(len(columnas)),
        "missing_required_columns": sorted(set(requeridas) - set(columnas)),
        "unexpected_columns": sorted(set(columnas) - set(requeridas)),
        "duplicate_row_count": int(df.duplicated().sum()),
        "duplicate_supplier_id_row_count": dup_ids,
        "missing_value_count_by_column": {
            c: int(faltantes_mask[c].sum()) for c in columnas
        },
        "invalid_email_count": invalid_email,
        "invalid_unit_count": invalid_units,
        "country_values": (
            sorted(df["country"].unique().tolist()) if "country" in df.columns else []
        ),
    }

    os.makedirs("submission", exist_ok=True)
    with open("submission/data_quality_report.json", "w", encoding="utf-8") as f:
        json.dump(reporte, f, ensure_ascii=False, indent=2)

    return reporte