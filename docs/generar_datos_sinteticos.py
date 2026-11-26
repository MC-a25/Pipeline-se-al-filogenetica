# -*- coding: utf-8 -*-
"""Genera un dataset acustico SINTETICO con el mismo esquema que el real.

Sirve para el benchmark en CI (GitHub Actions) y para pruebas, SIN exponer los
datos bajo contrato. Los valores son aleatorios y no corresponden a mediciones
reales: solo reproducen la estructura (columnas, tipos, especies) para que el
pipeline corra de punta a punta.

Uso:
    python docs/generar_datos_sinteticos.py [n_registros]
Escribe data/raw/base_datos_emballonuridae.xlsx si NO existe ya.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
# Respeta PIPELINE_DATA_RAW (igual que src/config.py) para funcionar en CI.
import os
_DATA_RAW = Path(os.environ.get("PIPELINE_DATA_RAW", ROOT / "data" / "raw"))
OUT = _DATA_RAW / "base_datos_emballonuridae.xlsx"

# 4 especies; medias/dispersiones ficticias pero plausibles por parametro.
ESPECIES = [
    "Saccopteryx bilineata",
    "Saccopteryx leptura",
    "Saccopteryx canescens",
    "Saccopteryx antioquensis",
]

# (media, sd) sinteticos por parametro y por especie (valores inventados).
PERFIL = {
    "Saccopteryx bilineata":    dict(length=8.0, sf=48, ef=42, minf=40, maxf=50, peak=45, inten=-30, bw=10),
    "Saccopteryx leptura":      dict(length=7.0, sf=52, ef=45, minf=43, maxf=54, peak=48, inten=-32, bw=11),
    "Saccopteryx canescens":    dict(length=6.0, sf=40, ef=35, minf=33, maxf=42, peak=38, inten=-28, bw=9),
    "Saccopteryx antioquensis": dict(length=7.5, sf=46, ef=40, minf=38, maxf=48, peak=43, inten=-31, bw=10),
}


def make(n_total: int = 1700, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    n_sp = n_total // len(ESPECIES)
    rows = []
    for sp in ESPECIES:
        pr = PERFIL[sp]
        for _ in range(n_sp):
            rows.append({
                "Municipio": "Sintetico",
                "Especie": sp,
                "Length [ms]": rng.normal(pr["length"], 1.0),
                "Start Frequency [kHz]": rng.normal(pr["sf"], 2.0),
                "End Frequency [kHz]": rng.normal(pr["ef"], 2.0),
                "Min Frequency [kHz]": rng.normal(pr["minf"], 2.0),
                "Max Frequency [kHz]": rng.normal(pr["maxf"], 2.0),
                "Peak Frequency [kHz]": rng.normal(pr["peak"], 2.0),
                "Intensity [dB]": rng.normal(pr["inten"], 1.5),
                "BW P2M [kHz]": rng.normal(pr["bw"], 1.0),
                "Tipo de pulso": rng.choice(["pulso alto", "pulso bajo"]),
            })
    df = pd.DataFrame(rows)
    return df.sample(frac=1, random_state=seed).reset_index(drop=True)


def main(n_total: int = 1700) -> None:
    if OUT.exists():
        print(f"Ya existe {OUT}; no se sobrescribe (podrian ser datos reales).")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df = make(n_total)
    df.to_excel(OUT, index=False)
    print(f"Dataset SINTETICO escrito en {OUT} ({len(df)} registros).")
    print("ADVERTENCIA: datos ficticios, no usar para interpretacion biologica.")


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1700
    main(n)
