"""Metodos filogeneticos de senal y modelos evolutivos.

Contiene las funciones de las secciones 6 y 7 del analisis original:
- VCV filogenetica a partir del arbol
- K de Blomberg + prueba de permutacion
- lambda de Pagel por maxima verosimilitud + LRT
- Verosimilitud bajo BM, OU y EB para seleccion de modelo por AIC
"""
from __future__ import annotations

import numpy as np


# ── Matriz de varianza-covarianza filogenetica ─────────────────────────────
def get_vcv(tree, species: list[str]) -> np.ndarray:
    """Matriz VCV: [i,j] = rama compartida entre spp i y j; [i,i] = raiz->punta i."""
    n = len(species)
    C = np.zeros((n, n))
    for i, sp_i in enumerate(species):
        for j, sp_j in enumerate(species):
            if i == j:
                C[i, j] = tree.distance(tree.root, tree.find_any(sp_i))
            else:
                d_ij = tree.distance(sp_i, sp_j)
                d_i = tree.distance(tree.root, tree.find_any(sp_i))
                d_j = tree.distance(tree.root, tree.find_any(sp_j))
                C[i, j] = (d_i + d_j - d_ij) / 2
    return C


# ── K de Blomberg ───────────────────────────────────────────────────────────
def blomberg_K(trait_values: np.ndarray, C: np.ndarray) -> float:
    """Estadistico K de Blomberg (2003)."""
    n = len(trait_values)
    y = trait_values - np.mean(trait_values)
    C_inv = np.linalg.inv(C)
    ones = np.ones(n)

    a_hat = (ones @ C_inv @ y) / (ones @ C_inv @ ones)
    y_centered = y - a_hat

    MSE_obs = (y_centered @ C_inv @ y_centered) / (n - 1)
    MSE_BM = (np.trace(C) - n / (ones @ C_inv @ ones)) / (n - 1)
    return MSE_BM / MSE_obs


def permutation_test_K(
    trait_values: np.ndarray,
    C: np.ndarray,
    K_obs: float,
    n_perm: int = 1000,
    seed: int = 42,
) -> tuple[float, np.ndarray]:
    """Prueba de permutacion para K: p = proporcion de K_perm >= K_obs."""
    rng = np.random.default_rng(seed)
    K_null = [blomberg_K(rng.permutation(trait_values), C) for _ in range(n_perm)]
    K_null = np.array(K_null)
    p_val = float(np.mean(K_null >= K_obs))
    return p_val, K_null


# ── lambda de Pagel ──────────────────────────────────────────────────────────
def pagel_lambda(
    trait_values: np.ndarray,
    C: np.ndarray,
    lambda_vals: np.ndarray | None = None,
) -> tuple[float, float, float]:
    """Estima lambda de Pagel por ML. Devuelve (lambda_hat, loglik_hat, loglik_null)."""
    if lambda_vals is None:
        lambda_vals = np.linspace(0, 1, 101)
    n = len(trait_values)
    y = trait_values.astype(float)

    def log_lik(lam):
        C_lam = lam * C + (1 - lam) * np.diag(np.diag(C))
        try:
            sign, logdet = np.linalg.slogdet(C_lam)
            if sign <= 0:
                return -np.inf
            C_inv = np.linalg.inv(C_lam)
            ones = np.ones(n)
            mu = (ones @ C_inv @ y) / (ones @ C_inv @ ones)
            res = y - mu
            sigma2 = (res @ C_inv @ res) / n
            if sigma2 <= 0:
                return -np.inf
            return -0.5 * (n * np.log(2 * np.pi * sigma2) + logdet + n)
        except np.linalg.LinAlgError:
            return -np.inf

    lls = [log_lik(lam) for lam in lambda_vals]
    best_idx = int(np.argmax(lls))
    return float(lambda_vals[best_idx]), float(lls[best_idx]), float(log_lik(0.0))


# ── Modelos evolutivos: verosimilitud ───────────────────────────────────────
def log_lik_bm(trait: np.ndarray, C: np.ndarray):
    """Log-verosimilitud bajo Movimiento Browniano. Devuelve (ll, sigma2, mu)."""
    n = len(trait)
    y = trait.astype(float)
    try:
        C_inv = np.linalg.inv(C)
        ones = np.ones(n)
        mu = (ones @ C_inv @ y) / (ones @ C_inv @ ones)
        res = y - mu
        sigma2 = (res @ C_inv @ res) / n
        if sigma2 <= 0:
            return -np.inf, sigma2, mu
        _, logdet = np.linalg.slogdet(sigma2 * C)
        ll = -0.5 * (n * np.log(2 * np.pi) + logdet + n)
        return ll, sigma2, mu
    except np.linalg.LinAlgError:
        return -np.inf, np.nan, np.nan


def build_ou_vcv(C: np.ndarray, alpha: float) -> np.ndarray:
    """VCV bajo Ornstein-Uhlenbeck (aproximacion de Hansen 1997)."""
    n = C.shape[0]
    T = np.diag(C)
    C_ou = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            t_shared = C[i, j]
            C_ou[i, j] = (
                np.exp(-alpha * (T[i] - t_shared))
                * np.exp(-alpha * (T[j] - t_shared))
                * (1 - np.exp(-2 * alpha * t_shared))
                / (2 * alpha)
            )
    return C_ou


def log_lik_ou(trait: np.ndarray, C: np.ndarray, alpha: float) -> float:
    """Log-verosimilitud bajo OU dado alpha."""
    n = len(trait)
    y = trait.astype(float)
    if alpha <= 0:
        return -np.inf
    try:
        C_ou = build_ou_vcv(C, alpha)
        C_inv = np.linalg.inv(C_ou)
        ones = np.ones(n)
        mu = (ones @ C_inv @ y) / (ones @ C_inv @ ones)
        res = y - mu
        sigma2 = (res @ C_inv @ res) / n
        if sigma2 <= 0:
            return -np.inf
        sign, logdet = np.linalg.slogdet(sigma2 * C_ou)
        if sign <= 0:
            return -np.inf
        return -0.5 * (n * np.log(2 * np.pi) + logdet + n)
    except np.linalg.LinAlgError:
        return -np.inf


def build_eb_vcv(C: np.ndarray, r: float) -> np.ndarray:
    """VCV bajo Early Burst: escala ramas por exp(r*t). r<0 = desaceleracion."""
    if abs(r) < 1e-8:
        return C.copy()
    n = C.shape[0]
    C_eb = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            t_shared = C[i, j]
            C_eb[i, j] = (np.exp(r * t_shared) - 1) / r
    return C_eb


def log_lik_eb(trait: np.ndarray, C: np.ndarray, r: float) -> float:
    """Log-verosimilitud bajo EB dado r."""
    n = len(trait)
    y = trait.astype(float)
    try:
        C_eb = build_eb_vcv(C, r)
        C_inv = np.linalg.inv(C_eb)
        ones = np.ones(n)
        mu = (ones @ C_inv @ y) / (ones @ C_inv @ ones)
        res = y - mu
        sigma2 = (res @ C_inv @ res) / n
        if sigma2 <= 0:
            return -np.inf
        sign, logdet = np.linalg.slogdet(sigma2 * C_eb)
        if sign <= 0:
            return -np.inf
        return -0.5 * (n * np.log(2 * np.pi) + logdet + n)
    except np.linalg.LinAlgError:
        return -np.inf
