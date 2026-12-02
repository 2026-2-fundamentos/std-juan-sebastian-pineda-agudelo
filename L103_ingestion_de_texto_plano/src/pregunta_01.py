import re

import pandas as pd


def pregunta_01():
    """
    (docstring original)
    """
    patron_fila = re.compile(r"^\s*(\d+)\s+(\d+)\s+(\d+(?:,\d+)?)\s*%\s*(.*)$")

    registros = []
    actual = None

    with open("data/clusters_report.txt", "r", encoding="utf-8") as archivo:
        for linea in archivo:
            linea = linea.rstrip("\n")
            if not linea.strip():
                continue

            coincidencia = patron_fila.match(linea)
            if coincidencia:
                cluster, cantidad, porcentaje, texto = coincidencia.groups()
                actual = {
                    "cluster": int(cluster),
                    "cantidad_de_palabras_clave": int(cantidad),
                    "porcentaje_de_palabras_clave": float(porcentaje.replace(",", ".")),
                    "texto": texto.strip(),
                }
                registros.append(actual)
            elif actual is not None and not set(linea.strip()) <= {"-", " "}:
                # Línea de continuación de las palabras clave del clúster actual
                actual["texto"] += " " + linea.strip()

    for registro in registros:
        texto = re.sub(r"\s+", " ", registro["texto"]).strip()
        texto = texto.rstrip(".").strip()
        registro["principales_palabras_clave"] = texto
        del registro["texto"]

    return pd.DataFrame(
        registros,
        columns=[
            "cluster",
            "cantidad_de_palabras_clave",
            "porcentaje_de_palabras_clave",
            "principales_palabras_clave",
        ],
    )