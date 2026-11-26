"""Configuracion central del pipeline.

Todas las rutas son relativas a la raiz del repositorio, de modo que el
pipeline es reproducible en cualquier maquina sin editar rutas absolutas.
Se pueden sobrescribir con variables de entorno (util en CI o servidores).
"""
from __future__ import annotations

import os
from pathlib import Path

# Raiz del repositorio (este archivo esta en <root>/src/config.py)
ROOT = Path(__file__).resolve().parents[1]


def _path_env(var: str, default: Path) -> Path:
    """Devuelve la ruta indicada por una variable de entorno, o el valor por defecto."""
    value = os.environ.get(var)
    return Path(value) if value else default


# ── Directorios ──────────────────────────────────────────────────────────
DATA_RAW = _path_env("PIPELINE_DATA_RAW", ROOT / "data" / "raw")
RESULTS = _path_env("PIPELINE_RESULTS", ROOT / "results")
FIGURES = RESULTS / "figures"
TABLES = RESULTS / "tables"

# ── Archivos de datos de entrada (NO versionados: datos bajo contrato) ─────
EXCEL_DB = DATA_RAW / "base_datos_emballonuridae.xlsx"
NEXUS_TREES = DATA_RAW / "arboles_upham2019.nex"

# ── Parametros acusticos ───────────────────────────────────────────────────
PARAM_CORE = [
    "Length [ms]",
    "Start Frequency [kHz]",
    "End Frequency [kHz]",
    "Min Frequency [kHz]",
    "Max Frequency [kHz]",
    "Peak Frequency [kHz]",
    "Intensity [dB]",
]
PARAM_EXTRA = ["BW P2M [kHz]", "Tipo de pulso"]

# Especies con secuencia molecular disponible (presentes en el arbol de Upham).
# S. antioquensis se excluye de los analisis de senal filogenetica porque no
# tiene secuencias publicas en GenBank/NCBI.
SPP_FILOGENETICAS = [
    "Saccopteryx bilineata",
    "Saccopteryx leptura",
    "Saccopteryx canescens",
]

# Paleta de colores por especie (consistente en todas las figuras)
PALETTE = {
    "Saccopteryx antioquensis": "#0072B2",
    "Saccopteryx bilineata": "#DA9123",
    "Saccopteryx canescens": "#A31A85",
    "Saccopteryx leptura": "#B64225",
}

# Semilla global para reproducibilidad (KMeans, permutaciones, etc.)
RANDOM_SEED = 42


def ensure_dirs() -> None:
    """Crea los directorios de salida si no existen."""
    for d in (FIGURES, TABLES):
        d.mkdir(parents=True, exist_ok=True)
