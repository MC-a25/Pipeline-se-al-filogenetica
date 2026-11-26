# -*- coding: utf-8 -*-
"""Benchmark del pipeline: tiempo por etapa, memoria pico y entorno.

Mide sobre los datos reales en data/raw/. Ejecuta cada etapa varias veces
(warmup + repeticiones) y reporta tiempos y uso de memoria.

Uso:
    python docs/benchmark.py            # 3 repeticiones por defecto
    python docs/benchmark.py 5          # 5 repeticiones
"""
from __future__ import annotations

import json
import platform
import sys
import time
import tracemalloc
from pathlib import Path
from statistics import mean, stdev

import matplotlib

matplotlib.use("Agg")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import config
from src.data_loading import load_data
from src.steps import (
    step01_parametros,
    step02_pca_lda,
    step03_distancias,
    step04_senal,
)


def _time_once(fn):
    """Ejecuta fn() una vez; devuelve (segundos, mem_pico_MB, resultado)."""
    tracemalloc.start()
    t0 = time.perf_counter()
    result = fn()
    dt = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return dt, peak / 1e6, result


def _bench(name, fn, reps, warmup=1):
    """Warmup + reps mediciones. Devuelve dict con stats."""
    for _ in range(warmup):
        fn()
    times, mems = [], []
    for _ in range(reps):
        dt, mem, _ = _time_once(fn)
        times.append(dt)
        mems.append(mem)
    return {
        "etapa": name,
        "t_medio_s": round(mean(times), 4),
        "t_sd_s": round(stdev(times), 4) if len(times) > 1 else 0.0,
        "t_min_s": round(min(times), 4),
        "t_max_s": round(max(times), 4),
        "mem_pico_MB": round(max(mems), 1),
    }


def main(reps=3):
    config.ensure_dirs()

    env = {
        "so": platform.platform(),
        "sistema": platform.system(),
        "arquitectura": platform.machine(),
        "python": platform.python_version(),
        "procesador": platform.processor(),
    }
    try:
        import os
        env["cpus_logicos"] = os.cpu_count()
    except Exception:
        pass

    print("=" * 68)
    print("BENCHMARK DEL PIPELINE")
    print("=" * 68)
    for k, v in env.items():
        print(f"  {k:16}: {v}")
    print(f"  repeticiones    : {reps} (+1 warmup)")
    print("-" * 68)

    # Cargar datos una vez (entrada comun a todas las etapas)
    dt_load, mem_load, (df, data_full) = _time_once(load_data)
    n_reg = len(data_full)

    results = []
    results.append({
        "etapa": "carga+limpieza",
        "t_medio_s": round(dt_load, 4), "t_sd_s": 0.0,
        "t_min_s": round(dt_load, 4), "t_max_s": round(dt_load, 4),
        "mem_pico_MB": round(mem_load, 1),
    })
    results.append(_bench("02 parametros", lambda: step01_parametros.run(data_full), reps))
    results.append(_bench("03-04 PCA/LDA", lambda: step02_pca_lda.run(data_full), reps))
    results.append(_bench("05 distancias", lambda: step03_distancias.run(data_full), reps))
    results.append(_bench("06-08 senal", lambda: step04_senal.run(data_full), reps))

    total = sum(r["t_medio_s"] for r in results)
    mem_max = max(r["mem_pico_MB"] for r in results)

    print()
    hdr = f"{'Etapa':18}{'t medio (s)':>13}{'t sd':>9}{'mem pico (MB)':>16}"
    print(hdr)
    print("-" * len(hdr))
    for r in results:
        print(f"{r['etapa']:18}{r['t_medio_s']:>13}{r['t_sd_s']:>9}{r['mem_pico_MB']:>16}")
    print("-" * len(hdr))
    print(f"{'TOTAL':18}{round(total, 4):>13}{'':>9}{mem_max:>16}")
    print("=" * 68)
    print(f"Registros procesados: {n_reg}")

    report = {
        "entorno": env,
        "registros": n_reg,
        "repeticiones": reps,
        "etapas": results,
        "total_s": round(total, 4),
        "mem_pico_MB": mem_max,
    }
    out = Path(__file__).resolve().parent / "benchmark_resultado.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Reporte JSON: {out}")
    return report


if __name__ == "__main__":
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    main(reps)
