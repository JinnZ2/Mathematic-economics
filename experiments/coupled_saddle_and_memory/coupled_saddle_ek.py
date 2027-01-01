"""Coupled-saddle escape test against exact Eyring-Kramers Hessian predictions.

Status: PROPOSED (single-family computational experiment; awaiting independent review).
License: CC0 1.0 Universal.
Agent: Perplexity (task thread)
Model: Gemini Helium (runtime system-reminder, self-report)

Potential on R^p (coercive for c6 > 0, regardless of c4 sign):

    U(x) = (lambda0 / 2) * ||x||^2 - (c4 / 4) * ||x||^4
           + (c6 / 6) * ||x||^6 - (eps / 4) * sum_{k=1}^p x_k^4

Hold A = c4 + eps fixed across eps (here A = 2.6, lambda0 = 1.0, c6 = 1.0).
Then for every (p, eps):
  - Origin x = 0 is a local minimum with U(0) = 0 and H(0) = lambda0 * I_p.
  - There are 2p symmetry-equivalent index-1 axis saddles x_s = +/- r_s * e_k,
    where r_s^2 = (A - sqrt(A^2 - 4 * lambda0 * c6)) / (2 * c6).
  - Barrier height Delta V = U(x_s) - U(0), outer minimum r_m, and unstable
    longitudinal eigenvalue lambda_minus = |H_11(x_s)| are IDENTICAL across
    every (p, eps).
  - All (p - 1) transverse eigenvalues at x_s equal lambda_perp = eps * r_s^2.

Overdamped Langevin SDE:
    dx = -grad U(x) dt + sqrt(2 * D) dW
integrated with tamed Euler-Maruyama (Hutzenthaler, Jentzen & Kloeden 2012)
and absorbing boundary at ||x|| = r_m.

Exact Eyring-Kramers rate summed over the 2p non-degenerate index-1 saddles:

    k_EK(p, eps) = (2p) * sqrt(lambda0 * lambda_minus) / (2 * pi)
                   * (lambda0 / lambda_perp)^((p - 1) / 2)
                   * exp(-Delta V / D)

This separates two mechanisms cleanly at fixed barrier height Delta V:
  - soft transverse modes    (lambda_perp < lambda0): super-linear speedup in p
  - matched transverse modes (lambda_perp = lambda0): linear 2p channel scaling
  - stiff transverse modes   (lambda_perp > lambda0): entropic slowdown; peaks
                                                      at low p then reverses

Dependencies: numpy, scipy; matplotlib optional (used only with --plot).
"""

from __future__ import annotations

import argparse
import json
import math
import platform
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from numpy.random import default_rng
from scipy.stats import chi2


@dataclass(frozen=True)
class PotentialSpec:
    name: str
    eps: float
    A: float = 2.6
    lambda0: float = 1.0
    c6: float = 1.0

    @property
    def c4(self) -> float:
        return self.A - self.eps


@dataclass(frozen=True)
class SaddleGeometry:
    p: int
    eps: float
    c4: float
    lambda0: float
    r_s: float
    r_m: float
    delta_v_axis: float
    delta_v_diag: Optional[float]
    lambda_minus: float
    lambda_perp: float
    hessian_ratio_lam0_over_perp: float
    n_negative_eigs_saddle: int
    max_analytic_hess_err: float


@dataclass(frozen=True)
class RegimeResult:
    regime: str
    p: int
    eps: float
    D: float
    delta_v_over_D: float
    lambda_perp: float
    lam0_over_perp: float
    n_trials: int
    n_escaped: int
    n_censored: int
    t_max: float
    total_exposure_time: float
    k_ek: float
    k_mle: float
    k_mle_ci_lo: float
    k_mle_ci_hi: float
    ratio_mle_over_ek: float
    ratio_ci_lo: float
    ratio_ci_hi: float
    mean_observed_time: float


def potential_energy(x: np.ndarray, spec: PotentialSpec) -> float:
    r2 = float(np.sum(x * x))
    return (
        0.5 * spec.lambda0 * r2
        - 0.25 * spec.c4 * (r2**2)
        + (spec.c6 / 6.0) * (r2**3)
        - 0.25 * spec.eps * float(np.sum(x**4))
    )


def potential_grad(x: np.ndarray, spec: PotentialSpec) -> np.ndarray:
    r2 = np.sum(x * x, axis=-1, keepdims=True)
    return (spec.lambda0 - spec.c4 * r2 + spec.c6 * (r2**2)) * x - spec.eps * (x**3)


def potential_hessian(x: np.ndarray, spec: PotentialSpec) -> np.ndarray:
    r2 = float(np.sum(x * x))
    scalar = spec.lambda0 - spec.c4 * r2 + spec.c6 * (r2**2)
    return (
        scalar * np.eye(len(x))
        + 2.0 * (-spec.c4 + 2.0 * spec.c6 * r2) * np.outer(x, x)
        - 3.0 * spec.eps * np.diag(x * x)
    )


def numerical_hessian(x: np.ndarray, spec: PotentialSpec, h: float = 1e-5) -> np.ndarray:
    p = len(x)
    H = np.zeros((p, p), dtype=float)
    for j in range(p):
        ej = np.zeros(p, dtype=float)
        ej[j] = h
        gp = potential_grad(x + ej, spec)
        gm = potential_grad(x - ej, spec)
        H[:, j] = (gp - gm) / (2.0 * h)
    return 0.5 * (H + H.T)


def analyze_saddle(spec: PotentialSpec, p: int) -> SaddleGeometry:
    disc = spec.A**2 - 4.0 * spec.lambda0 * spec.c6
    if disc <= 0:
        raise ValueError(f"No real saddle for A={spec.A}, lam0={spec.lambda0}, c6={spec.c6}")
    rs2 = (spec.A - math.sqrt(disc)) / (2.0 * spec.c6)
    rm2 = (spec.A + math.sqrt(disc)) / (2.0 * spec.c6)
    rs = math.sqrt(rs2)
    rm = math.sqrt(rm2)

    x_s = np.zeros(p, dtype=float)
    x_s[0] = rs
    dv_axis = potential_energy(x_s, spec)

    H_a = potential_hessian(x_s, spec)
    H_n = numerical_hessian(x_s, spec)
    max_err = float(np.max(np.abs(H_a - H_n)))
    eigs = np.linalg.eigvalsh(H_a)
    n_neg = int(np.sum(eigs < 0.0))
    lam_minus = float(abs(eigs[0]))
    lam_perp = float(spec.eps * rs2)
    if p > 1:
        assert np.allclose(eigs[1:], lam_perp, atol=1e-10), f"Transverse mismatch: {eigs}"

    # Check diagonal saddle along (1, ..., 1) / sqrt(p)
    a_diag = spec.c4 + spec.eps / p
    d_diag = a_diag**2 - 4.0 * spec.lambda0 * spec.c6
    dv_diag: Optional[float]
    if d_diag > 0 and a_diag > 0:
        rd2 = (a_diag - math.sqrt(d_diag)) / (2.0 * spec.c6)
        if rd2 > 0:
            x_d = np.full(p, math.sqrt(rd2 / p), dtype=float)
            dv_diag = potential_energy(x_d, spec)
        else:
            dv_diag = None
    else:
        dv_diag = None

    return SaddleGeometry(
        p=p,
        eps=spec.eps,
        c4=spec.c4,
        lambda0=spec.lambda0,
        r_s=rs,
        r_m=rm,
        delta_v_axis=dv_axis,
        delta_v_diag=dv_diag,
        lambda_minus=lam_minus,
        lambda_perp=lam_perp,
        hessian_ratio_lam0_over_perp=spec.lambda0 / lam_perp,
        n_negative_eigs_saddle=n_neg,
        max_analytic_hess_err=max_err,
    )


def eyring_kramers_rate(geom: SaddleGeometry, D: float) -> float:
    """Exact asymptotic escape rate across 2p non-degenerate index-1 saddles."""
    return (
        (2.0 * geom.p)
        * math.sqrt(geom.lambda0 * geom.lambda_minus)
        / (2.0 * math.pi)
        * (geom.lambda0 / geom.lambda_perp) ** ((geom.p - 1) / 2.0)
        * math.exp(-geom.delta_v_axis / D)
    )


def poisson_rate_ci(n_events: int, exposure: float, alpha: float = 0.05) -> Tuple[float, float]:
    """Exact Garwood/chi-square 95% CI for right-censored exponential rate."""
    if exposure <= 0:
        return float("nan"), float("nan")
    lo = 0.0 if n_events == 0 else 0.5 * float(chi2.ppf(alpha / 2.0, 2 * n_events)) / exposure
    hi = 0.5 * float(chi2.ppf(1.0 - alpha / 2.0, 2 * (n_events + 1))) / exposure
    return lo, hi


def simulate_escape_rates(
    spec: PotentialSpec,
    p: int,
    D: float,
    dt: float = 0.004,
    t_max: float = 500.0,
    n_trials: int = 300,
    seed: int = 0,
) -> RegimeResult:
    geom = analyze_saddle(spec, p)
    k_ek = eyring_kramers_rate(geom, D)
    rm2 = geom.r_m**2
    sqrt_2d_dt = math.sqrt(2.0 * D * dt)

    rng = default_rng(seed)
    x = np.zeros((n_trials, p), dtype=float)
    active = np.ones(n_trials, dtype=bool)
    hit_t = np.full(n_trials, t_max, dtype=float)
    max_steps = int(round(t_max / dt))

    for step in range(1, max_steps + 1):
        idx = np.flatnonzero(active)
        if idx.size == 0:
            break
        xa = x[idx]
        drift = -potential_grad(xa, spec)
        drift = drift / (1.0 + dt * np.abs(drift))
        xa = xa + drift * dt + sqrt_2d_dt * rng.normal(size=xa.shape)
        if not np.all(np.isfinite(xa)):
            raise FloatingPointError(f"Non-finite state in {spec.name}, p={p}, step={step}")
        x[idx] = xa
        hit = np.sum(xa * xa, axis=1) >= rm2
        if np.any(hit):
            hit_idx = idx[hit]
            hit_t[hit_idx] = step * dt
            active[hit_idx] = False

    n_esc = int(np.sum(~active))
    exposure = float(np.sum(hit_t))
    k_mle = n_esc / exposure
    lo, hi = poisson_rate_ci(n_esc, exposure)

    return RegimeResult(
        regime=spec.name,
        p=p,
        eps=spec.eps,
        D=D,
        delta_v_over_D=geom.delta_v_axis / D,
        lambda_perp=geom.lambda_perp,
        lam0_over_perp=geom.hessian_ratio_lam0_over_perp,
        n_trials=n_trials,
        n_escaped=n_esc,
        n_censored=n_trials - n_esc,
        t_max=t_max,
        total_exposure_time=exposure,
        k_ek=k_ek,
        k_mle=k_mle,
        k_mle_ci_lo=lo,
        k_mle_ci_hi=hi,
        ratio_mle_over_ek=k_mle / k_ek,
        ratio_ci_lo=lo / k_ek,
        ratio_ci_hi=hi / k_ek,
        mean_observed_time=float(np.mean(hit_t)),
    )


def make_plot(
    out_path: Path,
    main_results: List[RegimeResult],
    conv_results: List[RegimeResult],
) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.9))

    ax = axes[0]
    regimes = [
        ("soft", "soft (lam_perp=0.469)", "tab:blue", "o"),
        ("matched", "matched (lam_perp=1.000)", "tab:orange", "s"),
        ("stiff", "stiff (lam_perp=2.347)", "tab:green", "^"),
    ]
    for key, label, color, marker in regimes:
        sub = sorted([r for r in main_results if r.regime == key], key=lambda z: z.p)
        ps = np.array([r.p for r in sub])
        ek = np.array([r.k_ek for r in sub])
        mle = np.array([r.k_mle for r in sub])
        lo = mle - np.array([r.k_mle_ci_lo for r in sub])
        hi = np.array([r.k_mle_ci_hi for r in sub]) - mle
        ax.plot(ps, ek, linestyle="--", color=color, alpha=0.85, label=f"{label} EK")
        ax.errorbar(ps, mle, yerr=[lo, hi], fmt=marker, color=color, capsize=3.5, label=f"{label} sim")
    ax.set_yscale("log")
    ax.set_xlabel("Dimension p (identical Delta V = 0.1087)")
    ax.set_ylabel("Escape rate k (log scale, 95% exact CI)")
    ax.set_title("Coupled-saddle rate: theory vs simulation")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=7, ncol=2)

    ax = axes[1]
    d_over = np.array([r.delta_v_over_D for r in conv_results])
    rat = np.array([r.ratio_mle_over_ek for r in conv_results])
    lo = rat - np.array([r.ratio_ci_lo for r in conv_results])
    hi = np.array([r.ratio_ci_hi for r in conv_results]) - rat
    ax.errorbar(d_over, rat, yerr=[lo, hi], fmt="o-", color="tab:red", capsize=4, label="soft, p=4")
    ax.axhline(1.0, color="black", linestyle="--", linewidth=1.0, label="asymptotic EK = 1.0")
    ax.set_ylim(0.45, 1.15)
    ax.set_xlabel("Barrier ratio Delta V / D")
    ax.set_ylabel("k_MLE / k_EK (95% exact CI)")
    ax.set_title("Finite-barrier convergence as D -> 0")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)

    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def run_self_tests() -> None:
    # 1. Analytic vs numerical Hessian across all 3 regimes and p=1..4
    rs2 = (2.6 - math.sqrt(2.6**2 - 4.0)) / 2.0
    eps_match = 1.0 / rs2
    for name, eps in [("soft", 1.0), ("matched", eps_match), ("stiff", 5.0)]:
        dvs = []
        for p in (1, 2, 3, 4):
            g = analyze_saddle(PotentialSpec(name=name, eps=eps), p)
            assert g.n_negative_eigs_saddle == 1, g
            assert g.max_analytic_hess_err < 1e-6, g
            dvs.append(g.delta_v_axis)
        assert max(dvs) - min(dvs) < 1e-12, f"Delta V drifted for {name}: {dvs}"

    # 2. Diagonal saddle check: eps=1.0, p=4 has no lower diagonal exit
    g_soft4 = analyze_saddle(PotentialSpec("soft", 1.0), 4)
    assert g_soft4.delta_v_diag is None or g_soft4.delta_v_diag > g_soft4.delta_v_axis

    # 3. Matched regime scales strictly linearly with p
    g1 = analyze_saddle(PotentialSpec("matched", eps_match), 1)
    g4 = analyze_saddle(PotentialSpec("matched", eps_match), 4)
    assert abs(eyring_kramers_rate(g4, 0.025) / eyring_kramers_rate(g1, 0.025) - 4.0) < 1e-10

    # 4. Stiff regime (eps=5.0) turns over: k_EK(p=6) < k_EK(p=1)
    gs1 = analyze_saddle(PotentialSpec("stiff", 5.0), 1)
    gs6 = analyze_saddle(PotentialSpec("stiff", 5.0), 6)
    assert eyring_kramers_rate(gs6, 0.025) < eyring_kramers_rate(gs1, 0.025)

    # 5. Exact Poisson rate CI contains MLE and handles 0 events
    lo0, hi0 = poisson_rate_ci(0, 100.0)
    assert lo0 == 0.0 and hi0 > 0.0
    lo10, hi10 = poisson_rate_ci(10, 100.0)
    assert lo10 < 0.1 < hi10

    # 6. Tamed Euler remains finite at |x| = 10
    spec = PotentialSpec("soft", 1.0)
    x = np.full((5, 3), 10.0)
    for _ in range(10):
        d = -potential_grad(x, spec)
        d = d / (1.0 + 0.004 * np.abs(d))
        x = x + 0.004 * d
    assert np.all(np.isfinite(x))

    print("SELF_TEST PASS (6/6 checks)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Coupled-saddle Eyring-Kramers experiment")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--n-trials", type=int, default=400)
    parser.add_argument("--dt", type=float, default=0.004)
    parser.add_argument("--summary-json", default="")
    parser.add_argument("--plot-path", default="")
    args = parser.parse_args()

    if args.self_test:
        run_self_tests()
        return

    t0 = time.time()
    rs2 = (2.6 - math.sqrt(2.6**2 - 4.0)) / 2.0
    eps_match = 1.0 / rs2
    specs = [
        (PotentialSpec("soft", 1.0), [1, 2, 3, 4], 400.0),
        (PotentialSpec("matched", eps_match), [1, 2, 3, 4], 400.0),
        (PotentialSpec("stiff", 5.0), [1, 2, 3, 4, 5, 6], 500.0),
    ]

    geometries = []
    main_results: List[RegimeResult] = []
    for idx_s, (spec, p_list, t_max) in enumerate(specs):
        for p in p_list:
            geometries.append(asdict(analyze_saddle(spec, p)))
            res = simulate_escape_rates(
                spec=spec, p=p, D=0.025, dt=args.dt, t_max=t_max,
                n_trials=args.n_trials, seed=1000 * idx_s + 37 * p,
            )
            main_results.append(res)
            print(
                f"{res.regime:7s} p={p} | hit={res.n_escaped}/{res.n_trials} | "
                f"k_EK={res.k_ek:.5f} | k_MLE={res.k_mle:.5f} "
                f"[{res.k_mle_ci_lo:.5f}, {res.k_mle_ci_hi:.5f}] | "
                f"ratio={res.ratio_mle_over_ek:.2f}"
            )

    conv_results: List[RegimeResult] = []
    soft_spec = PotentialSpec("soft", 1.0)
    for D_val, t_max in [(0.025, 400.0), (0.020, 500.0), (0.017, 900.0)]:
        res = simulate_escape_rates(
            spec=soft_spec, p=4, D=D_val, dt=args.dt, t_max=t_max,
            n_trials=args.n_trials, seed=5000 + int(D_val * 10000),
        )
        conv_results.append(res)
        print(
            f"conv    D={D_val:.3f} (dV/D={res.delta_v_over_D:.2f}) | "
            f"hit={res.n_escaped}/{res.n_trials} | "
            f"k_EK={res.k_ek:.5f} | k_MLE={res.k_mle:.5f} | ratio={res.ratio_mle_over_ek:.2f}"
        )

    elapsed = round(time.time() - t0, 2)
    payload: Dict[str, object] = {
        "status": "PROPOSED",
        "agent": "Perplexity (task thread)",
        "model_self_report": "Gemini Helium",
        "runtime": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "elapsed_seconds": elapsed,
        },
        "parameters": {
            "A": 2.6,
            "lambda0": 1.0,
            "c6": 1.0,
            "D_main": 0.025,
            "dt": args.dt,
            "n_trials": args.n_trials,
            "integrator": "tamed_euler_maruyama",
            "absorbing_boundary": "||x|| >= r_m",
        },
        "geometries": geometries,
        "main_results": [asdict(r) for r in main_results],
        "finite_barrier_convergence": [asdict(r) for r in conv_results],
    }

    if args.summary_json:
        sp = Path(args.summary_json)
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(f"Saved: {sp} ({elapsed:.2f}s)")

    if args.plot_path:
        pp = Path(args.plot_path)
        pp.parent.mkdir(parents=True, exist_ok=True)
        make_plot(pp, main_results, conv_results)
        print(f"Plot: {pp}")


if __name__ == "__main__":
    main()
