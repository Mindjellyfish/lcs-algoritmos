"""Genera las gráficas a partir de los CSV."""
import csv
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
COL = {"A": "#c0392b", "B": "#2471a3", "C": "#1e8449"}
NOM = {"A": "A · Recursiva", "B": "B · Hirschberg", "C": "C · Prog. dinámica"}


def leer(fichero):
    datos = {"A": [], "B": [], "C": []}
    with open(os.path.join(DIR, fichero)) as f:
        for r in csv.DictReader(f):
            if r["tiempo_cpu_s"]:
                datos[r["version"]].append((int(r["n"]), float(r["tiempo_cpu_s"]), float(r["memoria_pico_KiB"])))
    return datos


def grafica(datos, col, ylabel, titulo, salida, logy=True, logx=False):
    plt.figure(figsize=(5.6, 3.3), dpi=200)
    for v, pts in datos.items():
        if pts:
            plt.plot([p[0] for p in pts], [p[col] for p in pts], marker="o", ms=4, lw=1.6,
                     color=COL[v], label=NOM[v])
    if logy:
        plt.yscale("log")
    if logx:
        plt.xscale("log")
    plt.xlabel("Longitud n de cada cadena")
    plt.ylabel(ylabel)
    plt.title(titulo, fontsize=10)
    plt.grid(True, which="both", alpha=0.3)
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(os.path.join(DIR, salida))
    plt.close()


if __name__ == "__main__":
    g = leer("exp1_grandes.csv")
    c = leer("exp2_cortas.csv")
    grafica(g, 1, "Tiempo de CPU (s, escala log)", "Tiempo de CPU según n (n hasta 2000)", "fig_tiempo_grandes.png", logx=True)
    grafica(g, 2, "Memoria pico (KiB, escala log)", "Memoria máxima según n (n hasta 2000)", "fig_memoria_grandes.png", logx=True)
    grafica(c, 1, "Tiempo de CPU (s, escala log)", "Cadenas cortas: crecimiento exponencial de A", "fig_tiempo_cortas.png")
    print("Gráficas generadas en results/")
