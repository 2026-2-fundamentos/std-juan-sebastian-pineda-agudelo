import gzip


def pregunta_09():
    """
    Cuente cuántas veces aparece cada clave en la quinta columna (`metrics`)
    de todo el archivo. Retorne un diccionario `{clave: cantidad}` con las
    claves en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"aaa": 13, "bbb": 16, "ccc": 23, ...}
    """
    conteo = {}

    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as archivo:
        for linea in archivo:
            linea = linea.rstrip("\n")
            if not linea.strip():
                continue
            columnas = linea.split("\t")
            metrics = columnas[4]

            for par in metrics.split(","):
                clave = par.split(":")[0]
                conteo[clave] = conteo.get(clave, 0) + 1

    return dict(sorted(conteo.items()))
