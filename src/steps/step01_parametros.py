"""Seccion 2: evaluacion de la matriz de parametros acusticos."""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

from .. import config


def run(data_full: pd.DataFrame) -> dict:
    """Evalua redundancia de BW P2M, tipo de pulso por especie y correlaciones."""
    out: dict = {}

    # 2.1 Correlacion de BW P2M con los 7 parametros core
    data_corr = data_full.dropna(subset=["BW P2M [kHz]"])
    corr_bw = (
        data_corr[config.PARAM_CORE + ["BW P2M [kHz]"]]
        .corr()[["BW P2M [kHz]"]]
        .drop("BW P2M [kHz]")
    )
    out["corr_bw"] = corr_bw
    out["corr_bw_max"] = float(corr_bw["BW P2M [kHz]"].abs().max())
    corr_bw.round(3).to_csv(config.TABLES / "02_corr_bw_vs_core.csv")

    # 2.3 Proporcion tipo de pulso por especie
    tipo_prop = (
        data_full.dropna(subset=["Tipo de pulso"])
        .groupby("Especie")["Tipo de pulso"]
        .value_counts(normalize=True)
        .unstack(fill_value=0)
    )
    out["tipo_prop"] = tipo_prop
    tipo_prop.round(3).to_csv(config.TABLES / "02_tipo_pulso_por_especie.csv")

    # 2.4 BW P2M por especie + ANOVA
    bw_stats = (
        data_full.dropna(subset=["BW P2M [kHz]"])
        .groupby("Especie")["BW P2M [kHz]"]
        .agg(["mean", "std", "count"])
    )
    out["bw_stats"] = bw_stats
    groups = [
        g["BW P2M [kHz]"].dropna().values
        for _, g in data_full.groupby("Especie")
        if g["BW P2M [kHz]"].dropna().size > 0
    ]
    F, p = stats.f_oneway(*groups)
    out["anova_bw"] = {"F": float(F), "p": float(p)}
    bw_stats.round(3).to_csv(config.TABLES / "02_bw_stats_por_especie.csv")

    # 2.5 Heatmap de correlacion
    fig, ax = plt.subplots(figsize=(9, 7))
    corr_matrix = data_full[config.PARAM_CORE + ["BW P2M [kHz]"]].corr()
    labels_short = [
        "Length", "Start F", "End F", "Min F", "Max F", "Peak F", "Intensity", "BW P2M",
    ]
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
    sns.heatmap(
        corr_matrix, mask=mask, annot=True, fmt=".2f", cmap="RdBu_r",
        center=0, vmin=-1, vmax=1, ax=ax,
        xticklabels=labels_short, yticklabels=labels_short,
        linewidths=0.5, square=True,
    )
    ax.set_title("Correlacion de Pearson entre parametros acusticos (incluye BW P2M)", fontsize=11)
    fig.tight_layout()
    fig.savefig(config.FIGURES / "fig_correlacion_parametros.png", dpi=150, bbox_inches="tight")
    plt.close(fig)

    print(f"[02] BW P2M r_max con core = {out['corr_bw_max']:.3f} (<0.8 -> no redundante)")
    print(f"[02] ANOVA BW P2M entre especies: F={F:.2f}, p={p:.4f}")
    return out
