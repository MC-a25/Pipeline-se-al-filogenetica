"""Secciones 3 y 4: PCA, KMeans/ARI y LDA con validacion cruzada."""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.metrics import adjusted_rand_score
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler

from .. import config


def run(data_full: pd.DataFrame) -> dict:
    out: dict = {}

    data_pca = data_full[config.PARAM_CORE + ["Especie"]].dropna().copy()
    X = data_pca[config.PARAM_CORE].values
    especies = data_pca["Especie"].values

    X_scaled = StandardScaler().fit_transform(X)
    pca = PCA(n_components=2)
    pca_result = pca.fit_transform(X_scaled)
    out["pca"] = pca
    out["pca_result"] = pca_result
    out["especies"] = especies
    out["var_explained"] = pca.explained_variance_ratio_

    loadings = pd.DataFrame(
        pca.components_.T, columns=["PC1", "PC2"], index=config.PARAM_CORE
    )
    loadings.round(3).to_csv(config.TABLES / "03_pca_loadings.csv")

    # Grafico PCA
    pca_df = pd.DataFrame(
        {"PC1": pca_result[:, 0], "PC2": pca_result[:, 1], "Especie": especies}
    )
    fig, ax = plt.subplots(figsize=(8, 6))
    for spp, grp in pca_df.groupby("Especie"):
        ax.scatter(
            grp["PC1"], grp["PC2"], label=f"$S.$ {spp.split()[1]}",
            color=config.PALETTE.get(spp, "gray"), alpha=0.6, s=40,
            edgecolors="k", linewidths=0.3,
        )
    ax.set_xlabel(f"PC1 ({pca.explained_variance_ratio_[0] * 100:.1f}% varianza)")
    ax.set_ylabel(f"PC2 ({pca.explained_variance_ratio_[1] * 100:.1f}% varianza)")
    ax.set_title("PCA - parametros acusticos por especie")
    ax.legend(title="Especie", framealpha=0.9)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(config.FIGURES / "fig_PCA.png", dpi=150)
    plt.close(fig)

    # ARI (KMeans vs especies)
    kmeans = KMeans(
        n_clusters=len(np.unique(especies)), random_state=config.RANDOM_SEED, n_init=10
    )
    cluster_labels = kmeans.fit_predict(pca_result)
    out["ari"] = float(adjusted_rand_score(especies, cluster_labels))

    # LDA 5-fold CV
    lda = LinearDiscriminantAnalysis()
    scores = cross_val_score(lda, pca_result, especies, cv=5, scoring="accuracy")
    out["lda_scores"] = scores

    print(
        f"[03] PCA PC1+PC2 = {sum(pca.explained_variance_ratio_) * 100:.1f}% | "
        f"ARI = {out['ari']:.3f}"
    )
    print(f"[04] LDA 5-fold CV = {scores.mean():.3f} +/- {scores.std():.3f}")
    return out
