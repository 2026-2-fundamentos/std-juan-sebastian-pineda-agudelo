import os

import pandas as pd


def pregunta_01():
    """
    (docstring original)
    """
    os.makedirs("submission", exist_ok=True)

    for division in ["train", "test"]:
        frases = []
        sentimientos = []

        ruta_division = os.path.join("data", division)
        for sentimiento in sorted(os.listdir(ruta_division)):
            ruta_sentimiento = os.path.join(ruta_division, sentimiento)
            if not os.path.isdir(ruta_sentimiento):
                continue

            for nombre in sorted(os.listdir(ruta_sentimiento)):
                if not nombre.endswith(".txt"):
                    continue
                ruta_archivo = os.path.join(ruta_sentimiento, nombre)
                with open(ruta_archivo, "r", encoding="utf-8") as archivo:
                    frases.append(archivo.read().strip())
                sentimientos.append(sentimiento)

        dataset = pd.DataFrame({"phrase": frases, "target": sentimientos})
        dataset.to_csv(f"submission/{division}_dataset.csv", index=False)