import gzip


def pregunta_05():
    """
    Para cada letra de la primera columna (`letter`), encuentre el valor
    máximo y el valor mínimo de la segunda columna (`value`). Retorne una lista
    de tuplas `(letra, máximo, mínimo)` ordenada alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 9, 2), ("B", 9, 1), ...]
    """
    extremos = {}

    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        for linea in archivo:
            linea = linea.rstrip("\n")
            if not linea.strip():
                continue
            columnas = linea.split("\t")
            letra = columnas[0]
            valor = int(columnas[1])

            if letra not in extremos:
                extremos[letra] = [valor, valor]
            else:
                if valor > extremos[letra][0]:
                    extremos[letra][0] = valor
                if valor < extremos[letra][1]:
                    extremos[letra][1] = valor

    return [(letra, mx, mn) for letra, (mx, mn) in sorted(extremos.items())]