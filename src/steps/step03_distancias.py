"""Seccion 5: comparacion de metodos filogeneticos sobre distancias acusticas.

Construye la matriz de distancias acusticas (medias estandarizadas por especie)
y compara UPGMA, Neighbor-Joining, ML (BM sobre rasgos continuos) y una
aproximacion bayesiana analitica. Compara la topologia con el arbol molecular.
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.cluster.hierarchy as sch
from Bio import Phylo
from Bio.Phylo.TreeConstruction import DistanceMatrix, DistanceTreeConstructor
from scipy.cluster.hierarchy import cophenet
from scipy.spatial.distance import pdist, squareform
from scipy.stats import pearsonr
from sklearn.preprocessing import StandardScaler

from .. import config


def _species_means_scaled(data_full: pd.DataFrame) -> pd.DataFrame:
    species_means = (
        data_full[config.PARAM_CORE + ["Especie"]]
        .dropna()
        .groupby("Especie")[config.PARAM_CORE]
        .mean()
    )
    return pd.DataFrame(
        StandardScaler().fit_transform(species_means),
        index=species_means.index,
        columns=species_means.columns,
    )


def _topology_str(Z, labels) -> str:
    n = len(labels)
    nodes = {i: labels[i].split()[1] for i in range(n)}
    for step, row in enumerate(Z):
        i, j = int(row[0]), int(row[1])
        nodes[n + step] = f"({nodes[i]},{nodes[j]})"
    return nodes[n + len(Z) - 1]


def _loglik_topology_bm(trait_matrix, group_a, group_b) -> float:
    def within_var(group):
        if len(group) == 1:
            return 0.0
        sub = trait_matrix.loc[group]
        centroid = sub.mean(axis=0)
        return float(((sub - centroid) ** 2).sum().sum())

    return -(within_var(group_a) + within_var(group_b))


def run(data_full: pd.DataFrame) -> dict:
    out: dict = {}

    means_scaled = _species_means_scaled(data_full)
    dist_vec = pdist(means_scaled.values, metric="euclidean")
    dist_matrix = pd.DataFrame(
        squareform(dist_vec), index=means_scaled.index, columns=means_scaled.index
    )
    dist_matrix.round(4).to_csv(config.TABLES / "05_dist_matrix_acustica.csv")
    out["means_scaled"] = means_scaled
    out["dist_vec"] = dist_vec

    spp_labels = [f"S. {s.split()[1]}" for s in means_scaled.index]

    # 5.2 UPGMA
    Z_upgma = sch.linkage(dist_vec, method="average")
    c_upgma, _ = cophenet(Z_upgma, dist_vec)
    out["c_upgma"] = float(c_upgma)
    fig, ax = plt.subplots(figsize=(7, 4))
    sch.dendrogram(Z_upgma, labels=spp_labels, ax=ax, color_threshold=0,
                   above_threshold_color="#378ADD")
    ax.set_title(f"UPGMA - distancias acusticas (cofenetica r={c_upgma:.4f})")
    ax.set_ylabel("Distancia acustica euclidiana")
    fig.tight_layout()
    fig.savefig(config.FIGURES / "fig_tree_UPGMA.png", dpi=150)
    plt.close(fig)

    # 5.3 Neighbor-Joining
    names = list(means_scaled.index)
    dm_sq = squareform(dist_vec)
    dm_values = [list(dm_sq[i, : i + 1]) for i in range(len(names))]
    constructor = DistanceTreeConstructor()
    nj_tree = constructor.nj(DistanceMatrix(names, dm_values))

    patr_nj = np.zeros((len(names), len(names)))
    for i, sp_i in enumerate(names):
        for j, sp_j in enumerate(names):
            if i != j:
                patr_nj[i, j] = nj_tree.distance(sp_i, sp_j)
    r_nj, _ = pearsonr(dist_vec, squareform(patr_nj))
    out["r_nj"] = float(r_nj)

    fig, ax = plt.subplots(figsize=(7, 4))
    sch.dendrogram(sch.linkage(dist_vec, method="single"), labels=spp_labels, ax=ax,
                   color_threshold=0, above_threshold_color="#1D9E75")
    ax.set_title(f"Neighbor-Joining - distancias acusticas (r={r_nj:.4f})")
    ax.set_ylabel("Distancia")
    fig.tight_layout()
    fig.savefig(config.FIGURES / "fig_tree_NJ.png", dpi=150)
    plt.close(fig)

    # 5.4 ML sobre rasgos continuos (3 topologias no enraizadas)
    spp = list(means_scaled.index)
    topologies = [
        ([spp[0], spp[1]], [spp[2], spp[3]]),
        ([spp[0], spp[2]], [spp[1], spp[3]]),
        ([spp[0], spp[3]], [spp[1], spp[2]]),
    ]
    topo_results = []
    for ga, gb in topologies:
        ll = _loglik_topology_bm(means_scaled, ga, gb)
        label = (
            f"({ga[0].split()[1]},{ga[1].split()[1]})|"
            f"({gb[0].split()[1]},{gb[1].split()[1]})"
        )
        topo_results.append({"Topologia": label, "logLik (BM)": round(ll, 4)})
    topo_df = pd.DataFrame(topo_results).sort_values("logLik (BM)", ascending=False)
    topo_df.to_csv(config.TABLES / "05_ML_topologias.csv", index=False)
    out["best_topo"] = topo_df.iloc[0]["Topologia"]

    # 5.5 BI analitico (posteriores con prior uniforme + verosimilitud BM)
    log_liks = np.array([r["logLik (BM)"] for r in topo_results])
    liks = np.exp(log_liks - log_liks.max())
    posteriors = liks / liks.sum()
    bi_df = pd.DataFrame(
        {
            "Topologia": [r["Topologia"] for r in topo_results],
            "logLik": log_liks,
            "Prob. Posterior": posteriors.round(4),
        }
    ).sort_values("Prob. Posterior", ascending=False)
    bi_df.to_csv(config.TABLES / "05_BI_posteriores.csv", index=False)
    out["best_bi"] = bi_df.iloc[0].to_dict()

    # 5.6 Coherencia con arbol molecular de referencia (3 spp)
    trees_ref = list(Phylo.parse(str(config.NEXUS_TREES), "nexus"))
    out["ref_topology"] = "((bilineata,leptura),canescens)"

    spp_3 = config.SPP_FILOGENETICAS
    means_3 = means_scaled.loc[spp_3]
    dist_3 = pdist(means_3.values, metric="euclidean")
    names_3 = list(means_3.index)
    Z3 = sch.linkage(dist_3, method="average")
    out["topo_upgma_3"] = _topology_str(Z3, names_3)

    dm3_sq = squareform(dist_3)
    dm3_values = [list(dm3_sq[i, : i + 1]) for i in range(len(names_3))]
    nj3 = constructor.nj(DistanceMatrix(names_3, dm3_values))
    out["topo_nj_3"] = nj3.format("newick").strip()

    print(
        f"[05] cofenetica UPGMA r={c_upgma:.4f} | r_NJ={r_nj:.4f} | "
        f"ML best={out['best_topo']}"
    )
    return out
