import json
import os

import pandas as pd


def pregunta_01():
    """
    (docstring original)
    """
    df = pd.read_csv("data/insurance.csv.gz")
    K = 5

    # ---------------- Generalización ----------------
    df["age_group"] = pd.cut(
        df["age"],
        bins=[17, 29, 39, 49, 64],
        labels=["18-29", "30-39", "40-49", "50-64"],
    ).astype(str)

    df["bmi_group"] = pd.cut(
        df["bmi"],
        bins=[float("-inf"), 18.5, 25, 30, float("inf")],
        labels=["bajo peso", "normal", "sobrepeso", "obesidad"],
        right=False,
    ).astype(str)

    df["children_group"] = pd.cut(
        df["children"],
        bins=[-1, 0, 2, float("inf")],
        labels=["0", "1-2", "3+"],
    ).astype(str)

    # ---------------- Riesgo original ----------------
    original_qi = ["age", "sex", "bmi", "children", "region"]
    tamanos_originales = df.groupby(original_qi)["age"].transform("size")
    original_k = int(tamanos_originales.min())
    original_unique_records = int((tamanos_originales == 1).sum())

    # ---------------- Esquemas ----------------
    esquemas = {
        "with_children": ["age_group", "sex", "bmi_group", "children_group", "region"],
        "without_children": ["age_group", "sex", "bmi_group", "region"],
    }

    resultados = {}
    publicados = {}

    for nombre, qi in esquemas.items():
        grupos = df.groupby(qi)
        tamanos = grupos["age"].transform("size")
        mantener = tamanos >= K
        pub = df[mantener]

        # Diversidad del atributo sensible entre las clases publicadas
        diversidad = pub.groupby(qi)["smoker"].agg(["nunique", "size"])
        sin_diversidad = diversidad[diversidad["nunique"] == 1]

        resultados[nombre] = {
            "quasi_identifiers": qi,
            "equivalence_classes": int(grupos.ngroups),
            "k_before_suppression": int(tamanos.min()),
            "suppressed_records": int((~mantener).sum()),
            "published_records": int(mantener.sum()),
            "published_classes": int(len(diversidad)),
            "classes_without_smoker_diversity": int(len(sin_diversidad)),
            "records_without_smoker_diversity": int(sin_diversidad["size"].sum()),
        }
        publicados[nombre] = pub

    # ---------------- Esquema seleccionado ----------------
    seleccionado = min(
        resultados, key=lambda n: resultados[n]["suppressed_records"]
    )
    pub = publicados[seleccionado]

    reporte = {
        "original_k": original_k,
        "original_unique_records": original_unique_records,
        "schemes": resultados,
        "selected_scheme": seleccionado,
        "mean_charges_original": float(df["charges"].mean()),
        "mean_charges_published": float(pub["charges"].mean()),
        "smoker_rate_original": float((df["smoker"] == "yes").mean()),
        "smoker_rate_published": float((pub["smoker"] == "yes").mean()),
    }

    # ---------------- Salida ----------------
    os.makedirs("submission", exist_ok=True)
    with open("submission/privacy_report.json", "w", encoding="utf-8") as f:
        json.dump(reporte, f, ensure_ascii=False, indent=2)

    columnas_salida = esquemas[seleccionado] + ["smoker", "charges"]
    pub[columnas_salida].to_csv("submission/insurance_published.csv", index=False)

    return reporte