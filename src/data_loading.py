"""Carga y limpieza de datos (seccion 1 del analisis original).

Lee la base de datos acustica de Emballonuridae y normaliza los nombres de
especie (corrige espacios, mayusculas y el error tipografico 'canecens').
"""
from __future__ import annotations

import pandas as pd

from . import config


def load_raw() -> pd.DataFrame:
    """Carga el Excel crudo. Falla con un mensaje claro si el archivo no existe."""
    if not config.EXCEL_DB.exists():
        raise FileNotFoundError(
            f"No se encontro la base de datos acustica en:\n  {config.EXCEL_DB}\n"
            "Los datos estan bajo contrato y no se versionan en git.\n"
            "Coloca el archivo en data/raw/ (ver data/README.md) o define "
            "la variable de entorno PIPELINE_DATA_RAW."
        )
    return pd.read_excel(config.EXCEL_DB)


def normalize_species(df: pd.DataFrame) -> pd.DataFrame:
    """Normaliza la columna 'Especie' y corrige inconsistencias conocidas."""
    df = df.copy()
    df["Especie"] = df["Especie"].str.strip().str.lower().str.capitalize()
    df["Especie"] = df["Especie"].replace(
        {
            "Saccopteryx canecens": "Saccopteryx canescens",  # typo en la BD
            "Saccopteryx antioquensis": "Saccopteryx antioquensis",
        }
    )
    return df


def build_clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Construye el dataset limpio con parametros core + extra, sin NaN en los core."""
    cols = config.PARAM_CORE + config.PARAM_EXTRA + ["Especie"]
    data = df[cols].dropna(subset=config.PARAM_CORE + ["Especie"]).copy()
    # 'Tipo de pulso' puede tener NaN; normalizar solo los valores no nulos.
    data["Tipo de pulso"] = (
        data["Tipo de pulso"].astype("string").str.strip().str.lower()
    )
    return data


def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Punto de entrada: devuelve (df_normalizado, data_full limpio)."""
    df = normalize_species(load_raw())
    data_full = build_clean_dataset(df)
    return df, data_full
