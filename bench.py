"""Experimentos: tiempo de CPU y memoria máxima de las tres versiones.

- Cada medida se ejecuta en un proceso hijo independiente.
- Tiempo: time.process_time() (CPU), mediana de REPS repeticiones.
- Memoria: pico de tracemalloc (bytes asignados por Python) en una ejecución aparte,
  porque tracemalloc ralentiza el código y falsearía el tiempo.
- La versión A tiene un límite de tiempo (TIMEOUT s) porque es exponencial.
"""
import csv
import multiprocessing as mp
import os
import random
import statistics
import sys
import time
import tracemalloc

from lcs import ALGORITMOS

SEED = 2026
ALFABETO = "ACGT"
LONGITUDES_GRANDES = [100, 250, 500, 1000, 2000]   # versiones B y C (y A con timeout)
LONGITUDES_A = list(range(6, 19))                   # estudio de la versión A
TIMEOUT = 10
REPS = 3
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def generar_par(n: int, seed: int):
    rnd = random.Random(seed * 100003 + n)
    x = "".join(rnd.choice(ALFABETO) for _ in range(n))
    y = "".join(rnd.choice(ALFABETO) for _ in range(n))
    return x, y


def _worker(nombre, x, y, modo, q):
    f = ALGORITMOS[nombre]
    sys.setrecursionlimit(100000)
    if modo == "tiempo":
        t0 = time.process_time()
        r = f(x, y)
        q.put((time.process_time() - t0, len(r)))
    else:
        tracemalloc.start()
        r = f(x, y)
        _, pico = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        q.put((pico, len(r)))


def medir(nombre, x, y, modo):
    q = mp.Queue()
    p = mp.Process(target=_worker, args=(nombre, x, y, modo, q))
    p.start()
    p.join(TIMEOUT)
    if p.is_alive():
        p.terminate()
        p.join()
        return None, None
    return q.get()


def experimento(nombre, longitudes):
    filas = []
    agotado = False
    for n in longitudes:
        if agotado:
            filas.append((nombre, n, "", "", ""))
            print(f"  {nombre} n={n:5d}  omitido (ya hubo timeout con n menor)", flush=True)
            continue
        x, y = generar_par(n, SEED)
        tiempos, lon = [], None
        for _ in range(REPS):
            t, lon = medir(nombre, x, y, "tiempo")
            if t is None:
                break
            tiempos.append(t)
        if not tiempos:
            agotado = True
            filas.append((nombre, n, "", "", ""))
            print(f"  {nombre} n={n:5d}  > {TIMEOUT}s (timeout)", flush=True)
            continue
        mem, _ = medir(nombre, x, y, "memoria")
        t_med = statistics.median(tiempos)
        filas.append((nombre, n, f"{t_med:.6f}", f"{mem / 1024:.1f}", lon))
        print(f"  {nombre} n={n:5d}  {t_med:9.4f} s  {mem/1024:10.1f} KiB  LCS={lon}", flush=True)
    return filas


def guardar_datasets():
    d = os.path.join(DIR, "datasets")
    os.makedirs(d, exist_ok=True)
    for n in LONGITUDES_GRANDES:
        x, y = generar_par(n, SEED)
        with open(os.path.join(d, f"par_{n}.txt"), "w") as f:
            f.write(x + "\n" + y + "\n")


def main():
    os.makedirs(DIR, exist_ok=True)
    guardar_datasets()
    print("== Experimento 1: longitudes grandes (A con timeout) ==")
    filas = []
    for nombre in "ABC":
        filas += experimento(nombre, LONGITUDES_GRANDES)
    with open(os.path.join(DIR, "exp1_grandes.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["version", "n", "tiempo_cpu_s", "memoria_pico_KiB", "longitud_lcs"])
        w.writerows(filas)

    print("== Experimento 2: cadenas cortas, las tres versiones ==")
    filas = []
    for nombre in "ABC":
        filas += experimento(nombre, LONGITUDES_A)
    with open(os.path.join(DIR, "exp2_cortas.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["version", "n", "tiempo_cpu_s", "memoria_pico_KiB", "longitud_lcs"])
        w.writerows(filas)


if __name__ == "__main__":
    main()
