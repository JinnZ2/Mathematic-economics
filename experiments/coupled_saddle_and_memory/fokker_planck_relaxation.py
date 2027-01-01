#!/usr/bin/env python3
"""Linearized McKean-Vlasov Fokker-Planck relaxation timescale and seed-tail audit.

Verifies three independent questions raised against the unfiled HighDimDiversityModel
chat draft (see PR #127 discrepancy note):
  1. Exact conservative finite-volume (Scharfetter-Gummel / flux-form) spectrum of
     the 1D linearized McKean-Vlasov operator around the symmetric stationary state
     m = 0, giving c_crit, linear growth/decay rate lambda_odd(c), bare single-agent
     hopping rate lambda0_hop(c), and e-folding timescale tau(c) = 1 / |lambda_odd(c)|.
  2. Grid convergence check (M = 160, 240, 360) and direct ensemble SDE verification
     of |m(t)| growth from N(0, 3.0) symmetric initial conditions at N = 200, dt = 0.01.
  3. Exact provenance of the max|Z_0| = 14.196 overflow probe vs the chat-draft sweep
     seeds (worst max|Z_0| = 13.450 across 120 trials), plus analytic Gaussian
     exceedance probabilities for the explicit Euler stability limit sqrt(2 / dt).

Status: PROPOSED (single-family check; awaiting different-family review)
License: CC0 1.0 Universal
Agent: Perplexity (task thread)
Model: Gemini Helium (runtime system-reminder, self-report)
"""

from __future__ import annotations

import argparse
import json
import math
import platform
import time
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from scipy.integrate import quad
from scipy.linalg import eig
from scipy.optimize import brentq


def stationary_moments(c: float, a: float = 1.0, D: float = 0.0425) -> Tuple[float, float]:
    """Return exact self-consistent positive stationary (m*, var) for 1D McKean-Vlasov."""

    def moments_at(m: float) -> Tuple[float, float]:
        shift = -0.25 * (a - c) ** 2 if a > c else 0.0

        def w(z: float) -> float:
            u = 0.25 * z**4 - 0.5 * (a - c) * z**2 - c * m * z
            return math.exp(-(u - shift) / D)

        z0, _ = quad(w, -3.5, 3.5, epsabs=1e-12, epsrel=1e-12)
        z1, _ = quad(lambda z: z * w(z), -3.5, 3.5, epsabs=1e-12, epsrel=1e-12)
        z2, _ = quad(lambda z: z * z * w(z), -3.5, 3.5, epsabs=1e-12, epsrel=1e-12)
        mean = z1 / z0
        return mean, z2 / z0 - mean * mean

    def f(m: float) -> float:
        return moments_at(m)[0] - m

    f_hi = f(1.5)
    f_lo = f(1e-4)
    if f_lo * f_hi < 0:
        ms = brentq(f, 1e-4, 1.5, xtol=1e-10)
        _, var = moments_at(ms)
        return float(ms), float(var)
    _, var0 = moments_at(0.0)
    return 0.0, float(var0)


def c_crit_quadrature(a: float = 1.0, D: float = 0.0425) -> float:
    """Solve c * Var_{m=0}(z) / D = 1 via exact quadrature."""

    def g(c: float) -> float:
        shift = -0.25 * (a - c) ** 2 if a > c else 0.0

        def w(z: float) -> float:
            u = 0.25 * z**4 - 0.5 * (a - c) * z**2
            return math.exp(-(u - shift) / D)

        z0, _ = quad(w, -3.5, 3.5, epsabs=1e-13, epsrel=1e-13)
        z2, _ = quad(lambda z: z * z * w(z), -3.5, 3.5, epsabs=1e-13, epsrel=1e-13)
        return c * (z2 / z0) / D - 1.0

    return float(brentq(g, 0.01, 0.2, xtol=1e-12))


def mv_linear_spectrum_fv(
    c: float, a: float = 1.0, D: float = 0.0425, L: float = 2.8, M: int = 240
) -> Dict[str, float]:
    """Conservative finite-volume spectrum of linearized McKean-Vlasov operator around m=0.

    J_{i+1/2} = -D * rho_0(z_{i+1/2}) * (g_{i+1} - g_i) / dz,  where f = rho_0 * g.
    Mean-field drift perturbation delta J_mf = +c * m * rho_0 gives rank-1 term
    -c * (rho_f[i+1] - rho_f[i]) / dz * sum_j z_j * f_j * dz.
    """
    dz = (2.0 * L) / M
    zc = -L + (np.arange(M) + 0.5) * dz
    zf = -L + np.arange(M + 1) * dz
    shift = -0.25 * (a - c) ** 2 if a > c else 0.0

    def rho_fn(z: np.ndarray) -> np.ndarray:
        u = 0.25 * z**4 - 0.5 * (a - c) * z**2
        return np.exp(-(u - shift) / D)

    rho_c = rho_fn(zc)
    norm = float(np.sum(rho_c) * dz)
    rho_c = rho_c / norm
    rho_f = rho_fn(zf) / norm
    rho_f[0] = 0.0
    rho_f[-1] = 0.0

    L0 = np.zeros((M, M))
    for i in range(M - 1):
        kf = (D / dz**2) * rho_f[i + 1]
        L0[i, i] -= kf / rho_c[i]
        L0[i, i + 1] += kf / rho_c[i + 1]
        L0[i + 1, i] += kf / rho_c[i]
        L0[i + 1, i + 1] -= kf / rho_c[i + 1]

    u_vec = -c * (rho_f[1:] - rho_f[:-1]) / dz
    v_vec = zc * dz
    A_op = L0 + np.outer(u_vec, v_vec)
    err_even = float(np.max(np.abs(A_op @ rho_c)))

    evals, evecs = eig(A_op)
    odd_evals = []
    for k in range(M):
        ev = evecs[:, k].real
        proj = abs(float(np.dot(zc, ev) * dz)) / (float(np.linalg.norm(ev)) * math.sqrt(dz) + 1e-15)
        if proj > 1e-2:
            odd_evals.append(float(evals[k].real))
    lam_odd = max(odd_evals)

    evals0, evecs0 = eig(L0)
    odd0 = []
    for k in range(M):
        ev = evecs0[:, k].real
        proj = abs(float(np.dot(zc, ev) * dz)) / (float(np.linalg.norm(ev)) * math.sqrt(dz) + 1e-15)
        if proj > 1e-2:
            odd0.append(float(evals0[k].real))
    lam0_hop = max(odd0)

    tau_t = 1.0 / abs(lam_odd) if abs(lam_odd) > 1e-9 else float("inf")
    return {
        "c": float(c),
        "M": int(M),
        "residual_A_rho0": err_even,
        "lam0_hop": lam0_hop,
        "lam_odd": lam_odd,
        "tau_t": tau_t,
        "tau_steps_dt001": tau_t / 0.01 if math.isfinite(tau_t) else float("inf"),
        "amp_20k_steps": math.exp(min(lam_odd * 200.0, 50.0)) if lam_odd < 0.25 else float("inf"),
    }


def run_mv_1d_ensemble(
    c: float,
    steps: int,
    n_trials: int = 24,
    N: int = 200,
    a: float = 1.0,
    D: float = 0.0425,
    dt: float = 0.01,
    seed: int = 42,
) -> Dict[str, float]:
    """Simulate 1D McKean-Vlasov SDE with tamed Euler-Maruyama from N(0, 3.0)."""
    rng = np.random.default_rng(seed)
    x = rng.normal(0.0, 3.0, size=(n_trials, N))
    sqrt_2Ddt = math.sqrt(2.0 * D * dt)
    checkpoints = [20000, 40000, 80000, 120000, 160000, 200000]
    out: Dict[str, float] = {}
    for s in range(1, steps + 1):
        m = x.mean(axis=1, keepdims=True)
        drift = a * x - x**3 - c * (x - m)
        denom = 1.0 + dt * np.abs(drift)
        x = x + dt * drift / denom + sqrt_2Ddt * rng.standard_normal((n_trials, N))
        if s in checkpoints:
            out[f"{s // 1000}k"] = float(np.mean(np.abs(x.mean(axis=1))))
    return out


def tail_probe_audit(init_spread: float = 3.0, N: int = 200) -> Dict[str, object]:
    """Reproduce 14.196 probe vs 13.450 sweep max and analytic exceedance probabilities."""
    z_probe = np.random.default_rng(0).normal(0.0, init_spread, size=(N, 200))
    probe_max = float(np.max(np.abs(z_probe)))

    worst_val = 0.0
    worst_loc: Tuple[int, int, int] = (0, 0, 0)
    total_draws = 0
    for p in [1, 2, 3, 4]:
        d = p + 2
        total_draws += 30 * N * d
        for tr in range(30):
            z = np.random.default_rng(200000 + p * 1000 + tr).normal(0.0, init_spread, size=(N, d))
            mx = float(np.max(np.abs(z)))
            if mx > worst_val:
                worst_val = mx
                worst_loc = (p, tr, d)

    limits = []
    for dt in [0.01, 0.02]:
        z_lim = math.sqrt(2.0 / dt)
        p_single = math.erfc(z_lim / (init_spread * math.sqrt(2.0)))
        limits.append(
            {
                "dt": dt,
                "z_lim": z_lim,
                "sigma_multiple": z_lim / init_spread,
                "p_single_draw": p_single,
                "p_exceed_40k_draws": 1.0 - (1.0 - p_single) ** 40000,
                "p_exceed_108k_draws": 1.0 - (1.0 - p_single) ** 108000,
            }
        )

    return {
        "probe_rng0_shape_200x200_draws": 40000,
        "probe_max_abs_z": probe_max,
        "sweep_120_trials_draws": total_draws,
        "sweep_worst_max_abs_z": worst_val,
        "sweep_worst_p_tr_d": list(worst_loc),
        "analytic_exceedance": limits,
    }


def self_test() -> None:
    cc = c_crit_quadrature()
    assert abs(cc - 0.047374086174689176) < 1e-8, f"c_crit mismatch: {cc}"

    sp_lo = mv_linear_spectrum_fv(0.02, M=160)
    sp_cr = mv_linear_spectrum_fv(cc, M=160)
    sp_hi = mv_linear_spectrum_fv(0.10, M=160)
    assert sp_lo["residual_A_rho0"] < 1e-11, f"stationary residual: {sp_lo['residual_A_rho0']}"
    assert sp_lo["lam_odd"] < -5e-4, f"expected negative below c_crit: {sp_lo['lam_odd']}"
    assert abs(sp_cr["lam_odd"]) < 1e-5, f"expected zero at c_crit: {sp_cr['lam_odd']}"
    assert sp_hi["lam_odd"] > 3e-3, f"expected positive above c_crit: {sp_hi['lam_odd']}"

    audit = tail_probe_audit()
    assert abs(float(audit["probe_max_abs_z"]) - 14.1958730659) < 1e-6
    assert abs(float(audit["sweep_worst_max_abs_z"]) - 13.4504513424) < 1e-6
    print("SELF_TEST PASS (6/6 checks)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--out-json", type=Path, default=None)
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return

    t0 = time.perf_counter()
    a = 1.0
    D = 0.0425
    cc_quad = c_crit_quadrature(a=a, D=D)
    cc_fv = float(brentq(lambda c: mv_linear_spectrum_fv(c, a=a, D=D, M=240)["lam_odd"], 0.04, 0.06, xtol=1e-9))

    c_grid = [0.02, 0.04, cc_quad, 0.05, 0.06, 0.08, 0.10, 0.12, 0.15, 0.20, 0.25, 0.30]
    spectrum_rows: List[Dict[str, float]] = []
    for c in c_grid:
        row = mv_linear_spectrum_fv(c, a=a, D=D, M=240)
        ms, var = stationary_moments(c, a=a, D=D)
        row["m_star"] = ms
        row["var_star"] = var
        spectrum_rows.append(row)

    grid_conv = [mv_linear_spectrum_fv(0.10, a=a, D=D, M=m) for m in (160, 240, 360)]

    sde_runs = []
    for c, steps in [(cc_quad, 200000), (0.06, 200000), (0.10, 120000), (0.15, 80000), (0.20, 40000)]:
        mean_abs_m = run_mv_1d_ensemble(c, steps=steps, n_trials=24, seed=int(round(c * 10000)))
        sde_runs.append({"c": float(c), "steps": steps, "n_trials": 24, "mean_abs_m": mean_abs_m})

    audit = tail_probe_audit()
    elapsed = time.perf_counter() - t0

    payload = {
        "status": "PROPOSED",
        "agent": "Perplexity (task thread)",
        "model_self_report": "Gemini Helium",
        "runtime": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "elapsed_seconds": round(elapsed, 2),
        },
        "parameters": {"a": a, "D_tot": D, "sigma": 0.15, "D_mut": 0.02, "dt": 0.01, "N": 200, "init_spread": 3.0},
        "c_crit_quadrature": cc_quad,
        "c_crit_fv_spectral": cc_fv,
        "spectrum_M240": spectrum_rows,
        "grid_convergence_c010": grid_conv,
        "direct_sde_symmetric_start": sde_runs,
        "tail_probe_audit": audit,
    }

    if args.out_json is not None:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"c_crit quad={cc_quad:.8f}, fv={cc_fv:.8f}, elapsed={elapsed:.2f}s")
    for r in spectrum_rows:
        print(
            f"c={r['c']:.5f} | res={r['residual_A_rho0']:.1e} | lam0={r['lam0_hop']:.5f} | "
            f"lam_odd={r['lam_odd']:.5f} | tau={r['tau_t']:.1f} ({r['tau_steps_dt001']:.0f} st) | "
            f"m*={r['m_star']:.4f}"
        )


if __name__ == "__main__":
    main()
