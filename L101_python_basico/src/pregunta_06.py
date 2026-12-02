import gzip


def pregunta_06():
    """
    La quinta columna (`metrics`) contiene pares `clave:valor` separados por
    comas. Para cada clave, encuentre el valor mínimo y el valor máximo que
    aparecen en todo el archivo. Retorne una lista de tuplas
    `(clave, mínimo, máximo)` ordenada alfabéticamente por la clave.

    Observe que el orden es mínimo y luego máximo, al contrario de la
    pregunta 5.

    Ejemplo del formato de la respuesta:

        [("aaa", 1, 9), ("bbb", 1, 9), ...]
    """
    extremos = {}

    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        for linea in archivo:
            linea = linea.rstrip("\n")
            if not linea.strip():
                continue
            columnas = linea.split("\t")
            metrics = columnas[4]

            for par in metrics.split(","):
                clave, valor = par.split(":")
                valor = int(valor)

                if clave not in extremos:
                    extremos[clave] = [valor, valor]
                else:
                    if valor < extremos[clave][0]:
                        extremos[clave][0] = valor
                    if valor > extremos[clave][1]:
                        extremos[clave][1] = valor

    return [(clave, mn, mx) for clave, (mn, mx) in sorted(extremos.items())]
