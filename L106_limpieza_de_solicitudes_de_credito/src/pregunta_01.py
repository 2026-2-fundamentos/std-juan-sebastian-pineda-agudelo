import os
import re

import pandas as pd


def pregunta_01():
    """
    (docstring original)
    """
    columnas = [
        "sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "estrato",
        "comuna_ciudadano",
        "fecha_de_beneficio",
        "monto_del_credito",
        "línea_credito",
    ]

    df = pd.read_csv("data/solicitudes_de_credito.csv.gz", sep=";", dtype=str)
    if df.shape[1] == 1:  # por si el separador real fuera la coma
        df = pd.read_csv("data/solicitudes_de_credito.csv.gz", sep=",", dtype=str)

    # Solo las nueve columnas, en orden (se descarta el índice "Unnamed: 0")
    df = df[columnas].copy()

    # Celdas vacías o solo con espacios -> faltante
    df = df.apply(lambda c: c.str.strip()).replace("", pd.NA)

    # Campos de texto: minúsculas y palabras separadas por un solo espacio
    texto = ["sexo", "tipo_de_emprendimiento", "idea_negocio", "barrio", "línea_credito"]
    for col in texto:
        df[col] = (
            df[col]
            .str.lower()
            .str.replace(r"[_\-]+", " ", regex=True)
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )

    # comuna_ciudadano: se conserva, solo se normaliza el formato
    df["comuna_ciudadano"] = (
        df["comuna_ciudadano"]
        .str.lower()
        .str.replace(r"\.0$", "", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

    # estrato -> entero
    estrato = df["estrato"].str.extract(r"(\d+)", expand=False)
    df["estrato"] = pd.to_numeric(estrato, errors="coerce")

    # monto_del_credito -> entero, sin símbolos ni separadores de miles
    def limpiar_monto(valor):
        if pd.isna(valor):
            return pd.NA
        v = re.sub(r"[^\d.,]", "", str(valor))
        v = re.sub(r"[.,]00$", "", v)  # decimales .00 / ,00
        v = re.sub(r"[.,]", "", v)  # separadores de miles
        return int(v) if v else pd.NA

    df["monto_del_credito"] = pd.to_numeric(
        df["monto_del_credito"].apply(limpiar_monto), errors="coerce"
    )

    # fecha_de_beneficio -> AAAA-MM-DD
    def limpiar_fecha(valor):
        if pd.isna(valor):
            return pd.NaT
        v = str(valor).strip()
        if re.match(r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}$", v):
            return pd.to_datetime(v.replace("/", "-"), format="%Y-%m-%d", errors="coerce")
        if re.match(r"^\d{1,2}[-/]\d{1,2}[-/]\d{4}$", v):
            return pd.to_datetime(v.replace("/", "-"), format="%d-%m-%Y", errors="coerce")
        return pd.to_datetime(v, dayfirst=True, errors="coerce")

    fechas = df["fecha_de_beneficio"].apply(limpiar_fecha)
    df["fecha_de_beneficio"] = pd.to_datetime(fechas).dt.strftime("%Y-%m-%d")

    # Sin registros incompletos (excepto comuna_ciudadano) y sin duplicados
    obligatorias = [c for c in columnas if c != "comuna_ciudadano"]
    df = df.dropna(subset=obligatorias)
    df["estrato"] = df["estrato"].astype(int)
    df["monto_del_credito"] = df["monto_del_credito"].astype(int)
    df = df.drop_duplicates().reset_index(drop=True)

    os.makedirs("submission", exist_ok=True)
    df.to_csv("submission/solicitudes_de_credito.csv", sep=";", index=False)
