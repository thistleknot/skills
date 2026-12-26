#!/usr/bin/env python3
"""Reference solver & 4-gate synthetic benchmark for `auto-encoder-schema-translation-wot`.

Implements:
- Exact barycentric Weak Inner-Product Gromov-Wasserstein (`wIGW_bar^2`) objective and gradient.
- Unpaired `solve_wigw_bar`: spectral SVD sign-flip init (zero paired anchors) + Frank-Wolfe
  with exact LP steps (`ot.emd`) and exact 1D line search inside `Pi(mu, nu)`.
- Alternating ridge-regularized A-B barycentric WOT refinement (`solve_barycentric_wot_ab`).
- Exact classical Inner-Product Gromov-Wasserstein (`igw_loss`) for spread-control comparison.

Verification gates (fail-fast):
- Gate 0: Finite-difference gradient check (`max |grad_analytic - grad_fd| < 1e-5`).
- Gate 1: Marginal conservation (`||pi 1 - mu||_1 < 1e-9` and `||pi^T 1 - nu||_1 < 1e-9`).
- Gate 2: Mean-preserving spread control (`wIGW_bar^2 < 1e-3` while classical `IGW^2 > 1.0`).
- Gate 3: Relational Gram correlation (`r > 0.99` vs random-coupling negative control `< 0.35`).
- Gate 4: Target coverage entropy & utilization vs greedy kNN baseline on skewed shared coordinates.
"""

from __future__ import annotations

import itertools
import json
import sys
import numpy as np
import ot
from scipy.optimize import minimize_scalar
from scipy.stats import pearsonr


def center_weighted(Z: np.ndarray, w: np.ndarray) -> np.ndarray:
    return Z - (w @ Z)[None, :]


def wigw_bar_loss_and_grad(
    pi: np.ndarray,
    X: np.ndarray,
    Y: np.ndarray,
    mu: np.ndarray,
    Gx: np.ndarray | None = None,
) -> tuple[float, np.ndarray]:
    """Compute F(pi) = sum_{i,i'} mu_i mu_{i'} (G_x[i,i'] - G_m[i,i'])^2 and exact dF/dpi."""
    if Gx is None:
        Gx = X @ X.T
    M = (pi @ Y) / mu[:, None]
    Gm = M @ M.T
    E = Gm - Gx
    w = np.outer(mu, mu)
    loss = float(np.sum(w * (E * E)))
    grad = 4.0 * ((E @ (mu[:, None] * M)) @ Y.T)
    return loss, grad


def wigw_bar_loss_only(pi: np.ndarray, Gx: np.ndarray, Y: np.ndarray, mu: np.ndarray) -> float:
    M = (pi @ Y) / mu[:, None]
    E = (M @ M.T) - Gx
    return float(np.sum(np.outer(mu, mu) * (E * E)))


def igw_loss(X: np.ndarray, Y: np.ndarray, pi: np.ndarray) -> float:
    """Exact classical Inner-Product GW squared distortion via O(nm(n+m)) factorization."""
    mu = pi.sum(axis=1)
    nu = pi.sum(axis=0)
    Gx = X @ X.T
    Gy = Y @ Y.T
    t1 = float(np.sum(np.outer(mu, mu) * (Gx * Gx)))
    t2 = float(np.sum(np.outer(nu, nu) * (Gy * Gy)))
    # cross term: -2 sum_{i,j,i',j'} pi_ij pi_i'j' Gx_ii' Gy_jj' = -2 Tr(Gx pi Gy pi^T)
    t3 = -2.0 * float(np.sum((Gx @ pi) * (pi @ Gy)))
    return max(0.0, t1 + t2 + t3)


def gram_corr(X: np.ndarray, M: np.ndarray) -> float:
    Gx = X @ X.T
    Gm = M @ M.T
    iu = np.triu_indices(X.shape[0], k=1)
    vx = Gx[iu]
    vm = Gm[iu]
    if np.std(vm) < 1e-12 or np.std(vx) < 1e-12:
        return 0.0
    return float(pearsonr(vx, vm).statistic)


def random_coupling(mu: np.ndarray, nu: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Independent product coupling pi = mu nu^T + slight random feasible perturbation."""
    C = rng.normal(size=(len(mu), len(nu)))
    return ot.emd(mu, nu, C)


def _line_search_fw(
    pi: np.ndarray,
    pi_lmo: np.ndarray,
    Gx: np.ndarray,
    Y: np.ndarray,
    mu: np.ndarray,
) -> tuple[float, float]:
    d = pi_lmo - pi
    res = minimize_scalar(
        lambda a: wigw_bar_loss_only(pi + a * d, Gx, Y, mu),
        bounds=(0.0, 1.0),
        method="bounded",
        options={"xatol": 1e-7},
    )
    a_best = float(res.x)
    f_best = float(res.fun)
    f0 = wigw_bar_loss_only(pi, Gx, Y, mu)
    f1 = wigw_bar_loss_only(pi_lmo, Gx, Y, mu)
    if f0 <= f_best and f0 <= f1:
        return 0.0, f0
    if f1 <= f_best:
        return 1.0, f1
    return a_best, f_best


def _fw_from_init(
    pi0: np.ndarray,
    X: np.ndarray,
    Y: np.ndarray,
    mu: np.ndarray,
    nu: np.ndarray,
    Gx: np.ndarray,
    max_iter: int = 80,
    tol: float = 1e-8,
) -> tuple[np.ndarray, float, list[float]]:
    pi = pi0.copy()
    history: list[float] = []
    cur_loss = float("inf")
    for _ in range(max_iter):
        cur_loss, grad = wigw_bar_loss_and_grad(pi, X, Y, mu, Gx)
        history.append(cur_loss)
        if cur_loss < tol:
            break
        pi_lmo = ot.emd(mu, nu, grad)
        gap = float(np.sum(grad * (pi - pi_lmo)))
        if gap < tol:
            break
        alpha, new_loss = _line_search_fw(pi, pi_lmo, Gx, Y, mu)
        if alpha <= 0.0 or (cur_loss - new_loss) < 1e-12:
            cur_loss = new_loss
            break
        pi = (1.0 - alpha) * pi + alpha * pi_lmo
        cur_loss = new_loss
    history.append(cur_loss)
    return pi, cur_loss, history


def solve_wigw_bar(
    X: np.ndarray,
    Y: np.ndarray,
    mu: np.ndarray,
    nu: np.ndarray,
    max_iter: int = 120,
    tol: float = 1e-8,
) -> tuple[np.ndarray, float, list[float]]:
    """Unpaired wIGW_bar solver: weighted SVD sign-flip initialization + Frank-Wolfe."""
    Gx = X @ X.T
    Xw = np.sqrt(mu)[:, None] * X
    Yw = np.sqrt(nu)[:, None] * Y
    _, _, Vt_x = np.linalg.svd(Xw, full_matrices=False)
    _, _, Vt_y = np.linalg.svd(Yw, full_matrices=False)
    r = min(3, X.shape[1], Y.shape[1], Vt_x.shape[0], Vt_y.shape[0])
    Px = X @ Vt_x[:r].T
    Py = Y @ Vt_y[:r].T

    best_pi = None
    best_loss = float("inf")
    best_hist: list[float] = []

    for signs in itertools.product((-1.0, 1.0), repeat=r):
        s = np.array(signs, dtype=np.float64)
        Px_s = Px * s[None, :]
        cost = np.sum((Px_s[:, None, :] - Py[None, :, :]) ** 2, axis=-1)
        pi0 = ot.emd(mu, nu, cost)
        # Quick short polish before selecting top seed
        pi_c, loss_c, hist_c = _fw_from_init(pi0, X, Y, mu, nu, Gx, max_iter=15, tol=tol)
        if loss_c < best_loss:
            best_loss = loss_c
            best_pi = pi_c
            best_hist = hist_c

    assert best_pi is not None
    if best_loss >= tol:
        pi_f, loss_f, hist_f = _fw_from_init(best_pi, X, Y, mu, nu, Gx, max_iter=max_iter, tol=tol)
        return pi_f, loss_f, best_hist[:-1] + hist_f
    return best_pi, best_loss, best_hist


def solve_barycentric_wot_ab(
    X: np.ndarray,
    Y: np.ndarray,
    mu: np.ndarray,
    nu: np.ndarray,
    pi_init: np.ndarray,
    ridge: float = 1e-4,
    outer_iters: int = 8,
    inner_iters: int = 20,
) -> tuple[np.ndarray, np.ndarray, list[float]]:
    """Alternating ridge-regularized A-B barycentric WOT refinement.

    Inner WOT objective (fixed linear map A: R^{d_x} -> R^{d_y}):
        J(pi, A) = sum_i mu_i ||A x_i - m_pi(x_i)||^2 + ridge * ||A||_F^2
    Outer closed-form ridge update (fixed pi):
        A = (M_pi^T D_mu X) (X^T D_mu X + ridge * I)^{-1}
    """
    pi = pi_init.copy()
    d_x = X.shape[1]
    XtDX = X.T @ (mu[:, None] * X)
    inv_term = np.linalg.inv(XtDX + ridge * np.eye(d_x))
    losses: list[float] = []

    for _ in range(outer_iters):
        M = (pi @ Y) / mu[:, None]
        A = (M.T @ (mu[:, None] * X)) @ inv_term  # [d_y, d_x]
        AX = X @ A.T  # [n, d_y]
        for _ in range(inner_iters):
            M = (pi @ Y) / mu[:, None]
            R = M - AX
            grad = 2.0 * (R @ Y.T)
            pi_lmo = ot.emd(mu, nu, grad)
            dM = ((pi_lmo - pi) @ Y) / mu[:, None]
            denom = float(np.sum(mu[:, None] * (dM * dM)))
            if denom < 1e-18:
                break
            numer = -float(np.sum(mu[:, None] * (R * dM)))
            alpha = float(np.clip(numer / denom, 0.0, 1.0))
            if alpha <= 0.0:
                break
            pi = (1.0 - alpha) * pi + alpha * pi_lmo
        M = (pi @ Y) / mu[:, None]
        R = M - AX
        j_val = float(np.sum(mu[:, None] * (R * R)) + ridge * np.sum(A * A))
        losses.append(j_val)
    return pi, A, losses


def check_gradient_fd() -> float:
    rng = np.random.default_rng(7)
    n, m, dx, dy = 6, 10, 3, 4
    mu = rng.dirichlet(np.ones(n))
    nu = rng.dirichlet(np.ones(m))
    X = center_weighted(rng.normal(size=(n, dx)), mu)
    Y = center_weighted(rng.normal(size=(m, dy)), nu)
    pi = ot.emd(mu, nu, rng.uniform(size=(n, m)))
    _, grad = wigw_bar_loss_and_grad(pi, X, Y, mu)
    eps = 1e-6
    max_err = 0.0
    for i in range(n):
        for j in range(m):
            p_plus = pi.copy()
            p_minus = pi.copy()
            p_plus[i, j] += eps
            p_minus[i, j] -= eps
            fp, _ = wigw_bar_loss_and_grad(p_plus, X, Y, mu)
            fm, _ = wigw_bar_loss_and_grad(p_minus, X, Y, mu)
            fd = (fp - fm) / (2.0 * eps)
            max_err = max(max_err, abs(float(grad[i, j]) - fd))
    assert max_err < 1e-5, f"Gate 0 FAIL: max finite-diff error = {max_err:.3e}"
    return max_err


def make_mean_preserving_spread(
    n: int,
    k: int,
    dx: int,
    dy: int,
    seed: int,
    spread: float = 1.2,
    nonuniform: bool = False,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    mu = rng.dirichlet(np.full(n, 2.0)) if nonuniform else np.full(n, 1.0 / n)
    X_raw = rng.normal(scale=1.5, size=(n, dx))
    X = center_weighted(X_raw, mu)

    # Random orthonormal isometric embedding R: R^{d_x} -> R^{d_y}
    Q, _ = np.linalg.qr(rng.normal(size=(dy, dx)))
    R = Q[:, :dx]

    y_blocks = []
    nu_blocks = []
    for i in range(n):
        base = R @ X[i]
        deltas = rng.normal(scale=spread, size=(k, dy))
        deltas -= deltas.mean(axis=0, keepdims=True)
        # Ensure non-trivial spread inside every cluster
        y_blocks.append(base[None, :] + deltas)
        nu_blocks.append(np.full(k, mu[i] / k))

    Y = np.vstack(y_blocks)
    nu = np.concatenate(nu_blocks)
    # Shuffle target order so NO pairing anchor exists
    perm = rng.permutation(Y.shape[0])
    Y = Y[perm]
    nu = nu[perm]
    Y = center_weighted(Y, nu)
    return X, Y, mu, nu


def hubness_coverage_gate(seed: int = 123) -> dict[str, float]:
    """Compare barycentric OT vs greedy kNN (k=3) on a shared-space hub-skewed distribution."""
    rng = np.random.default_rng(seed)
    n, m, d = 60, 60, 4
    mu = np.full(n, 1.0 / n)
    nu = np.full(m, 1.0 / m)
    # Target has dense hub region near origin + peripheral cluster; sources cluster near origin
    X = rng.normal(scale=0.6, size=(n, d))
    Y_hub = rng.normal(scale=0.25, size=(m // 2, d))
    Y_outer = rng.normal(scale=1.4, size=(m - m // 2, d))
    Y = np.vstack([Y_hub, Y_outer])

    C = np.sum((X[:, None, :] - Y[None, :, :]) ** 2, axis=-1)
    # Greedy kNN (k=3 uniform mass per query)
    k = 3
    pi_knn = np.zeros_like(C)
    for i in range(n):
        nn = np.argsort(C[i])[:k]
        pi_knn[i, nn] = mu[i] / k

    # Global OT coupling
    pi_ot = ot.emd(mu, nu, C)

    def coverage_stats(pi: np.ndarray) -> tuple[float, float]:
        mass = pi.sum(axis=0)
        p = mass / (mass.sum() + 1e-12)
        p_pos = p[p > 1e-12]
        entropy = float(-np.sum(p_pos * np.log(p_pos)))
        norm_entropy = entropy / float(np.log(m))
        util = float(np.mean(mass > 1e-9))
        return norm_entropy, util

    knn_ent, knn_util = coverage_stats(pi_knn)
    ot_ent, ot_util = coverage_stats(pi_ot)
    assert ot_ent > knn_ent and ot_util > knn_util, (
        f"Gate 4 FAIL: ot=({ot_ent:.4f}, {ot_util:.3f}) knn=({knn_ent:.4f}, {knn_util:.3f})"
    )
    return {
        "knn_norm_entropy": round(knn_ent, 5),
        "knn_target_util": round(knn_util, 4),
        "ot_norm_entropy": round(ot_ent, 5),
        "ot_target_util": round(ot_util, 4),
    }


def main() -> int:
    grad_err = check_gradient_fd()
    print(f"[Gate 0 PASS] finite-diff grad max_err={grad_err:.3e}")

    batteries = [
        ("iso_3d_to_5d", dict(n=24, k=3, dx=3, dy=5, seed=11, spread=1.2, nonuniform=False)),
        ("hier_4d_to_8d", dict(n=20, k=4, dx=4, dy=8, seed=23, spread=1.4, nonuniform=False)),
        ("nonuniform_3d_to_6d", dict(n=18, k=3, dx=3, dy=6, seed=37, spread=1.1, nonuniform=True)),
    ]

    results = []
    for name, cfg in batteries:
        X, Y, mu, nu = make_mean_preserving_spread(**cfg)
        pi, wigw_sq, hist = solve_wigw_bar(X, Y, mu, nu, max_iter=3500, tol=1e-8)
        igw_sq = igw_loss(X, Y, pi)
        row_err = float(np.sum(np.abs(pi.sum(axis=1) - mu)))
        col_err = float(np.sum(np.abs(pi.sum(axis=0) - nu)))
        M = (pi @ Y) / mu[:, None]
        r_wigw = gram_corr(X, M)

        rng = np.random.default_rng(cfg["seed"] + 1000)
        pi_rand = random_coupling(mu, nu, rng)
        M_rand = (pi_rand @ Y) / mu[:, None]
        r_rand = gram_corr(X, M_rand)

        # Also exercise alternating ridge A-B barycentric WOT refinement
        pi_ab, A_ab, ab_hist = solve_barycentric_wot_ab(X, Y, mu, nu, pi_init=pi, ridge=1e-4)
        wigw_ab, _ = wigw_bar_loss_and_grad(pi_ab, X, Y, mu)
        ab_row_err = float(np.sum(np.abs(pi_ab.sum(axis=1) - mu)))
        ab_col_err = float(np.sum(np.abs(pi_ab.sum(axis=0) - nu)))

        assert row_err < 1e-9 and col_err < 1e-9, f"{name} Gate 1 FAIL: row={row_err} col={col_err}"
        assert wigw_sq < 1e-3 and igw_sq > 1.0, (
            f"{name} Gate 2 FAIL: wigw_sq={wigw_sq:.4e} igw_sq={igw_sq:.4f}"
        )
        assert r_wigw > 0.99 and r_rand < 0.35, (
            f"{name} Gate 3 FAIL: r_wigw={r_wigw:.4f} r_rand={r_rand:.4f}"
        )
        assert ab_row_err < 1e-9 and ab_col_err < 1e-9, f"{name} A-B marginal FAIL"

        entry = {
            "battery": name,
            "n": cfg["n"],
            "m": cfg["n"] * cfg["k"],
            "dx": cfg["dx"],
            "dy": cfg["dy"],
            "nonuniform": cfg["nonuniform"],
            "fw_iters": len(hist) - 1,
            "row_marginal_l1": round(row_err, 12),
            "col_marginal_l1": round(col_err, 12),
            "wigw_bar_sq": float(f"{wigw_sq:.3e}"),
            "classical_igw_sq": round(igw_sq, 4),
            "gram_corr_wigw": round(r_wigw, 6),
            "gram_corr_random": round(r_rand, 4),
            "ab_wot_final_j": float(f"{ab_hist[-1]:.3e}"),
            "ab_wigw_bar_sq": float(f"{wigw_ab:.3e}"),
        }
        results.append(entry)
        print(f"[PASS] {name}: {json.dumps(entry)}")

    cov = hubness_coverage_gate()
    print(f"[Gate 4 PASS] hubness/coverage: {json.dumps(cov)}")
    print("ALL_GATES_PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
