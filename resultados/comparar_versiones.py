# Compara las dos versiones del sistema con las mediciones de tiempos_final.csv: para cada operación que existe
# en las dos y cada tamaño, cuántas veces es más rápida la versión final que la de la Entrega 2 (un número menor
# que 1 quiere decir que la final es más lenta). Solo usa la biblioteca estándar de Python.
# Uso: python3 resultados/comparar_versiones.py [archivo.csv]
import csv
import os
import sys

CARPETA = os.path.dirname(os.path.abspath(__file__))
ENTREGA2 = "SistemaDeportes"
FINAL = "SistemaDeportesFinal"


def leer(ruta):
    with open(ruta, encoding="utf-8", newline="") as archivo:
        filas = list(csv.DictReader(linea for linea in archivo if not linea.startswith("#")))
    tiempos = {}
    teoricas = {}
    for f in filas:
        clave = (f["estructura"], f["operacion"])
        tiempos.setdefault(clave, {})[int(f["n"])] = float(f["mediana_ns_por_op"])
        teoricas[clave] = f["teorica"]
    return tiempos, teoricas


def legible(ns):
    for limite, unidad, divisor in ((1e3, "ns", 1), (1e6, "µs", 1e3), (1e9, "ms", 1e6), (float("inf"), "s", 1e9)):
        if ns < limite:
            return ("%.3g" % (ns / divisor)).replace(".", ",") + " " + unidad
    return str(ns)


def main():
    ruta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(CARPETA, "tiempos_final.csv")
    if not os.path.exists(ruta):
        sys.exit("No encuentro " + ruta + ". Primero hay que correr analisis.Analizador.")
    tiempos, teoricas = leer(ruta)
    operaciones = [op for (est, op) in tiempos if est == ENTREGA2 and (FINAL, op) in tiempos]
    salida = os.path.join(CARPETA, "tiempos_final_relacion.csv")
    with open(salida, "w", encoding="utf-8", newline="") as archivo:
        w = csv.writer(archivo)
        w.writerow(["operacion", "n", "teorica_entrega2", "teorica_final", "entrega2_ns", "final_ns", "veces_mas_rapida"])
        print("%-20s %9s %12s %12s %14s" % ("operación", "n", "Entrega 2", "final", "final / E2"))
        for op in operaciones:
            e2, fin = tiempos[(ENTREGA2, op)], tiempos[(FINAL, op)]
            for n in sorted(set(e2) & set(fin)):
                razon = e2[n] / fin[n]
                w.writerow([op, n, teoricas[(ENTREGA2, op)], teoricas[(FINAL, op)], "%.1f" % e2[n], "%.1f" % fin[n],
                            "%.2f" % razon])
                texto = ("%.1f veces más rápida" % razon) if razon >= 1 else ("%.1f veces más lenta" % (1 / razon))
                print("%-20s %9d %12s %12s   %s" % (op, n, legible(e2[n]), legible(fin[n]), texto.replace(".", ",")))
    print()
    print("guardada", salida)


if __name__ == "__main__":
    main()
