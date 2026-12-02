import gzip


def pregunta_02():
    """
    Cuente cuántos registros hay para cada letra de la primera columna
    (`letter`). Retorne una lista de tuplas `(letra, cantidad)` ordenada
    alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 8), ("B", 7), ("C", 5), ...]
    """
    conteo = {}

    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        for linea in archivo:
            linea = linea.strip()
            if not linea:
                continue
            # Separador: tabulación si existe; si no, coma
            sep = "\t" if "\t" in linea else ","
            letra = linea.split(sep)[0]
            conteo[letra] = conteo.get(letra, 0) + 1

    return sorted(conteo.items())