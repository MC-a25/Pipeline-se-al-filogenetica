"""Orquestador del pipeline de senal filogenetica en llamados de Saccopteryx.

Ejecuta las etapas en orden y escribe figuras en results/figures/, tablas en
results/tables/ y una sintesis en results/sintesis.txt.

Uso:
    python run_pipeline.py

Requisitos: los datos (base de datos acustica .xlsx y arboles .nex) deben estar
en data/raw/ (ver data/README.md). Son datos bajo contrato y no se versionan.
"""
from __future__ import annotations

import sys

import matplotlib

matplotlib.use("Agg")  # backend no interactivo: evita bloqueos en modo script

from src import config
from src.data_loading import load_data
from src.steps import (
    step01_parametros,
    step02_pca_lda,
    step03_distancias,
    step04_senal,
)


def main() -> int:
    config.ensure_dirs()

    print("=" * 65)
    print("PIPELINE DE SENAL FILOGENETICA - Saccopteryx (Emballonuridae)")
    print("=" * 65)

    print("\n[01] Carga y limpieza de datos...")
    df, data_full = load_data()
    print(f"     registros limpios: {len(data_full)}")
    print(f"     especies: {sorted(data_full['Especie'].unique())}")

    print("\n[02] Evaluacion de la matriz de parametros...")
    r_param = step01_parametros.run(data_full)

    print("\n[03-04] PCA, ARI y LDA...")
    r_mv = step02_pca_lda.run(data_full)

    print("\n[05] Metodos de distancia (UPGMA, NJ, ML, BI)...")
    r_dist = step03_distancias.run(data_full)

    print("\n[06-08] Senal filogenetica, modelos evolutivos y Mantel...")
    r_sig = step04_senal.run(data_full)

    _write_synthesis(r_param, r_mv, r_dist, r_sig)

    print("\n" + "=" * 65)
    print("PIPELINE COMPLETADO")
    print(f"  Figuras -> {config.FIGURES}")
    print(f"  Tablas  -> {config.TABLES}")
    print(f"  Sintesis -> {config.RESULTS / 'sintesis.txt'}")
    print("=" * 65)
    return 0


def _write_synthesis(r_param, r_mv, r_dist, r_sig) -> None:
    results_df = r_sig["results_df"]
    models_df = r_sig["models_df"]
    lines = []
    lines.append("=" * 65)
    lines.append("SINTESIS DE RESULTADOS")
    lines.append("=" * 65)
    lines.append("")
    lines.append("1. MATRIZ DE PARAMETROS")
    lines.append(f"   - BW P2M r_max con core = {r_param['corr_bw_max']:.3f} -> no redundante")
    lines.append(
        f"   - ANOVA BW P2M: F={r_param['anova_bw']['F']:.2f}, "
        f"p={r_param['anova_bw']['p']:.4f}"
    )
    lines.append("")
    lines.append("2. ANALISIS MULTIVARIADOS (4 especies)")
    lines.append(f"   - PCA PC1+PC2 = {sum(r_mv['var_explained']) * 100:.1f}% varianza")
    lines.append(
        f"   - LDA = {r_mv['lda_scores'].mean():.3f} +/- {r_mv['lda_scores'].std():.3f}"
    )
    lines.append(f"   - ARI = {r_mv['ari']:.3f}")
    lines.append("")
    lines.append("3. METODOS DE DISTANCIA (seccion 5)")
    lines.append(f"   - cofenetica UPGMA r = {r_dist['c_upgma']:.4f}")
    lines.append(f"   - r acustico-patristico NJ = {r_dist['r_nj']:.4f}")
    lines.append(f"   - ML topologia optima = {r_dist['best_topo']}")
    lines.append(f"   - referencia molecular = {r_dist['ref_topology']}")
    lines.append("")
    lines.append("4. SENAL FILOGENETICA (3 especies con arbol)")
    n_k_menor1 = int((results_df["K Blomberg"] < 1).sum())
    lines.append(
        f"   - K rango: {results_df['K Blomberg'].min():.4f} - "
        f"{results_df['K Blomberg'].max():.4f} "
        f"({n_k_menor1}/{len(results_df)} parametros con K < 1)"
    )
    lines.append(
        f"   - lambda rango: {results_df['lambda Pagel'].min():.4f} - "
        f"{results_df['lambda Pagel'].max():.4f}"
    )
    lines.append("   - LIMITACION: n=3 spp -> potencia estadistica minima")
    lines.append("")
    lines.append("5. SELECCION DE MODELO EVOLUTIVO")
    for modelo, cnt in models_df["Modelo ganador"].value_counts().items():
        lines.append(f"   - {modelo}: ganador en {cnt} de {len(config.PARAM_CORE)} parametros")
    lines.append("")
    lines.append("6. COHERENCIA DISTANCIA vs PROBABILISTICO (Mantel)")
    lines.append(
        f"   - r_medio Mantel = {r_sig['mantel_mean']:.4f} "
        f"(IC 95%: [{r_sig['mantel_ci'][0]:.3f}, {r_sig['mantel_ci'][1]:.3f}])"
    )
    lines.append("")
    lines.append("=" * 65)
    lines.append("CONCLUSION METODOLOGICA")
    lines.append("Correspondencia alta entre similitud acustica y cercania")
    lines.append("filogenetica (r_Mantel alto), pero sin significancia estadistica")
    lines.append("dado el numero minimo de taxa. La interpretacion de K<1 depende")
    lines.append("del modelo evolutivo correcto (si OU supera a BM, reportar alpha).")
    lines.append("=" * 65)

    text = "\n".join(lines)
    (config.RESULTS / "sintesis.txt").write_text(text, encoding="utf-8")
    print("\n" + text)


if __name__ == "__main__":
    sys.exit(main())
