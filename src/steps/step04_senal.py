"""Secciones 6, 7 y 8: senal filogenetica (K, lambda), seleccion de modelo
evolutivo (BM/OU/EB por AIC) y prueba de Mantel."""
from __future__ import annotations

import numpy as np
import pandas as pd
from Bio import Phylo
from scipy import stats as scipy_stats
from scipy.spatial.distance import pdist, squareform
from scipy.stats import pearsonr, spearmanr
from sklearn.preprocessing import StandardScaler

from .. import config
from .. import phylo_methods as pm


def run(data_full: pd.DataFrame) -> dict:
    out: dict = {}

    species_means = (
        data_full[config.PARAM_CORE + ["Especie"]]
        .dropna()
        .groupby("Especie")[config.PARAM_CORE]
        .mean()
    )
    spp = config.SPP_FILOGENETICAS
    means_3spp = species_means.loc[spp]
    spp_tree_names = [s.replace(" ", "_") for s in spp]

    trees = list(Phylo.parse(str(config.NEXUS_TREES), "nexus"))
    tree = trees[0]
    C = pm.get_vcv(tree, spp_tree_names)

    # ── Seccion 6: K de Blomberg y lambda de Pagel ──────────────────────────
    results = []
    for param in config.PARAM_CORE:
        trait = means_3spp[param].values.astype(float)
        K = pm.blomberg_K(trait, C)
        p_perm, _ = pm.permutation_test_K(
            trait, C, K, n_perm=1000, seed=config.RANDOM_SEED
        )
        lambda_hat, ll_hat, ll_null = pm.pagel_lambda(trait, C)
        lrt = 2 * (ll_hat - ll_null)
        p_lrt = scipy_stats.chi2.sf(max(lrt, 0), df=1)
        results.append(
            {
                "Parametro": param,
                "K Blomberg": K,
                "p (permutacion)": p_perm,
                "lambda Pagel": lambda_hat,
                "LRT stat": lrt,
                "p (LRT)": p_lrt,
            }
        )
    results_df = pd.DataFrame(results).set_index("Parametro")
    results_df.round(4).to_csv(config.TABLES / "06_senal_K_lambda.csv")
    out["results_df"] = results_df

    # ── Seccion 7: seleccion de modelo por AIC (BM vs OU vs EB) ──────────────
    model_results = []
    for param in config.PARAM_CORE:
        trait = means_3spp[param].values.astype(float)

        ll_bm, _, _ = pm.log_lik_bm(trait, C)
        aic_bm = -2 * ll_bm + 2 * 2

        alpha_grid = np.logspace(-3, 2, 50)
        ll_ou_grid = [pm.log_lik_ou(trait, C, a) for a in alpha_grid]
        best_ou = int(np.argmax(ll_ou_grid))
        aic_ou = -2 * ll_ou_grid[best_ou] + 2 * 3
        alpha_hat = alpha_grid[best_ou]

        r_grid = np.linspace(-0.5, -0.001, 50)
        ll_eb_grid = [pm.log_lik_eb(trait, C, r) for r in r_grid]
        aic_eb = -2 * ll_eb_grid[int(np.argmax(ll_eb_grid))] + 2 * 3

        aic_min = min(aic_bm, aic_ou, aic_eb)
        winner = ["BM", "OU", "EB"][[aic_bm, aic_ou, aic_eb].index(aic_min)]
        model_results.append(
            {
                "Parametro": param,
                "AIC BM": round(aic_bm, 2),
                "AIC OU": round(aic_ou, 2),
                "AIC EB": round(aic_eb, 2),
                "dAIC BM": round(aic_bm - aic_min, 2),
                "dAIC OU": round(aic_ou - aic_min, 2),
                "dAIC EB": round(aic_eb - aic_min, 2),
                "Modelo ganador": winner,
                "alpha OU": round(float(alpha_hat), 4),
            }
        )
    models_df = pd.DataFrame(model_results).set_index("Parametro")
    models_df.to_csv(config.TABLES / "07_modelos_AIC.csv")
    out["models_df"] = models_df

    # ── Seccion 8: prueba de Mantel ──────────────────────────────────────────
    means_3_scaled = pd.DataFrame(
        StandardScaler().fit_transform(means_3spp),
        index=means_3spp.index,
        columns=means_3spp.columns,
    )
    acoustic_dist = squareform(pdist(means_3_scaled.values, metric="euclidean"))
    n_spp = len(spp)
    idx_upper = np.triu_indices(n_spp, k=1)
    a_vec = acoustic_dist[idx_upper]

    phylo_dist = np.zeros((n_spp, n_spp))
    for i, sp_i in enumerate(spp_tree_names):
        for j, sp_j in enumerate(spp_tree_names):
            if i != j:
                phylo_dist[i, j] = tree.distance(sp_i, sp_j)
    p_vec = phylo_dist[idx_upper]

    r_pearson, _ = pearsonr(a_vec, p_vec)
    r_spearman, _ = spearmanr(a_vec, p_vec)
    out["mantel_1tree"] = {"pearson": float(r_pearson), "spearman": float(r_spearman)}

    r_all = []
    for t in trees:
        pd_t = np.zeros((n_spp, n_spp))
        for i, sp_i in enumerate(spp_tree_names):
            for j, sp_j in enumerate(spp_tree_names):
                if i != j:
                    pd_t[i, j] = t.distance(sp_i, sp_j)
        pv = pd_t[idx_upper]
        if np.std(pv) > 0 and np.std(a_vec) > 0:
            r_t, _ = pearsonr(a_vec, pv)
            r_all.append(r_t)
    r_all = np.array(r_all)
    out["mantel_mean"] = float(np.mean(r_all))
    out["mantel_sd"] = float(np.std(r_all))
    out["mantel_ci"] = np.percentile(r_all, [2.5, 97.5]).tolist()
    pd.DataFrame(
        {
            "metrica": ["Pearson 1 arbol", "Spearman 1 arbol", "Pearson promedio 100 arboles"],
            "valor": [r_pearson, r_spearman, out["mantel_mean"]],
        }
    ).to_csv(config.TABLES / "08_mantel.csv", index=False)

    print(
        f"[06] K rango={results_df['K Blomberg'].min():.3f}-"
        f"{results_df['K Blomberg'].max():.3f} | lambda rango="
        f"{results_df['lambda Pagel'].min():.3f}-{results_df['lambda Pagel'].max():.3f}"
    )
    print(f"[07] modelo ganador: {models_df['Modelo ganador'].value_counts().to_dict()}")
    print(
        f"[08] Mantel r_medio={out['mantel_mean']:.4f} "
        f"IC95%=[{out['mantel_ci'][0]:.3f},{out['mantel_ci'][1]:.3f}]"
    )
    return out
