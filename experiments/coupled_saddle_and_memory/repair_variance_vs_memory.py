"""Variance vs lineage-memory experiment under active diversity repair.

Status: PROPOSED (single-family computational experiment; awaiting independent review).
License: CC0 1.0 Universal.
Agent: Perplexity (task thread)
Model: Gemini Helium (runtime system-reminder, self-report)

Tests whether variance-triggered diversity repair preserves distinct agent
lineages (mutual information I(sign(Z(0)); sign(Z(T)))) or merely replaces
monoculture with memoryless jitter, linking directly to the distinction between
"stuck" and "lost" in explorative-math/docs/irreversible_2026-12-27.md.

Model (Desai-Zwanzig double-well, same active-dim SDE as PR #127):
    dZ_{i,k} = [-(Z_{i,k}^3 - a Z_{i,k}) - c_eff (Z_{i,k} - mean_k)] dt
               + sqrt(2 * D_tot * dt) dW_{i,k}

Compares policies on identical bimodal-symmetric initial conditions
(half at -sqrt(a - c), half at +sqrt(a - c)):
  - none         : no intervention at c = 0.25 (natural collapse)
  - shock_0.3    : global N(0, 0.3) shock whenever mean_var < repair_thresh
  - shock_0.8    : global N(0, 0.8) shock whenever mean_var < repair_thresh
  - shock_1.5    : global N(0, 1.5) shock whenever mean_var < repair_thresh
  - throttle_10  : drop c to 0.02 (< c_crit=0.04737) for 10.0s on trigger
  - c_drop_once  : permanently drop c to 0.02 after first trigger
  - ref_c0.02    : hold c = 0.02 from t = 0 (slow single-agent hopping floor)

Reports BOTH plug-in binary mutual information (bits) and Miller-Madow
bias-corrected MI: max(0, MI_raw - 1 / (2 * N * ln 2)) so finite-sample zero
MI (~0.0036 bits at N=200) is not mistaken for retained memory.

Dependencies: numpy; matplotlib optional (used only with --plot-path).
"""

from __future__ import annotations

import argparse
import json
import math
import platform
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from numpy.random import default_rng


@dataclass(frozen=True)
class PolicyResult:
    threshold: float
    policy: str
    c_init: float
    n_trials: int
    mean_var: float
    mean_var_ci_lo: float
    mean_var_ci_hi: float
    max_abs_mean: float
    sign_retention: float
    sign_ret_ci_lo: float
    sign_ret_ci_hi: float
    mi_raw_bits: float
    mi_mm_bits: float
    mi_mm_ci_lo: float
    mi_mm_ci_hi: float
    pearson_r: float
    mean_events: float
    mean_shock_energy: float


def miller_madow_bias_bits(n_samples: int, n_x: int = 2, n_y: int = 2) -> float:
    """First-order upward bias of plug-in MI in bits: (n_x-1)(n_y-1)/(2 N ln 2)."""
    return ((n_x - 1) * (n_y - 1)) / (2.0 * n_samples * math.log(2.0))


def binary_mi_bits(s0: np.ndarray, st: np.ndarray) -> float:
    p0 = (s0 > 0).astype(np.int8)
    p1 = (st > 0).astype(np.int8)
    mi = 0.0
    for a in (0, 1):
        pa = float(np.mean(p0 == a))
        if pa == 0.0:
            continue
        for b in (0, 1):
            pb = float(np.mean(p1 == b))
            pab = float(np.mean((p0 == a) & (p1 == b)))
            if pab > 0.0 and pb > 0.0:
                mi += pab * math.log2(pab / (pa * pb))
    return float(mi)


def bootstrap_mean_ci(values: np.ndarray, n_boot: int = 1000, seed: int = 0) -> Tuple[float, float, float]:
    arr = np.asarray(values, dtype=float)
    pt = float(np.mean(arr))
    if len(arr) <= 1:
        return pt, pt, pt
    rng = default_rng(seed)
    idx = rng.integers(0, len(arr), size=(n_boot, len(arr)))
    boots = np.mean(arr[idx], axis=1)
    return pt, float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))


def run_policy(
    policy: str,
    threshold: float,
    c_init: float = 0.25,
    c_low: float = 0.02,
    throttle_duration: float = 10.0,
    n_trials: int = 60,
    N: int = 200,
    p: int = 2,
    a: float = 1.0,
    sigma: float = 0.15,
    D_mut: float = 0.02,
    dt: float = 0.01,
    t_max: float = 120.0,
    n_boot: int = 1000,
    seed: int = 200,
) -> PolicyResult:
    rng = default_rng(seed)
    D_tot = sigma**2 + D_mut
    sqrt_2d_dt = math.sqrt(2.0 * D_tot * dt)

    # Identical initial bimodal-symmetric state per policy for paired comparison
    x0 = math.sqrt(max(a - c_init, 0.1))
    half = N // 2
    base = np.concatenate([np.full(half, -x0), np.full(N - half, x0)])
    Z = np.empty((n_trials, N, p), dtype=float)
    for tr in range(n_trials):
        for k in range(p):
            col = base.copy()
            rng.shuffle(col)
            Z[tr, :, k] = col + rng.normal(0.0, 0.05, N)
    Z0 = Z.copy()
    s0 = np.sign(Z0)

    steps = int(round(t_max / dt))
    throttle_steps = int(round(throttle_duration / dt))
    throttle_left = np.zeros(n_trials, dtype=np.int32)
    events = np.zeros(n_trials, dtype=np.int32)
    shock_energy = np.zeros(n_trials, dtype=float)
    dropped_once = np.zeros(n_trials, dtype=bool)

    for _ in range(steps):
        c_eff = np.full((n_trials, 1, 1), c_init, dtype=float)
        if policy == "throttle_10":
            on = throttle_left > 0
            c_eff[on, 0, 0] = c_low
            throttle_left[on] -= 1
        elif policy == "c_drop_once":
            c_eff[dropped_once, 0, 0] = c_low

        m = np.mean(Z, axis=1, keepdims=True)
        drift = -(Z**3 - a * Z) - c_eff * (Z - m)
        drift = drift / (1.0 + dt * np.abs(drift))
        Z = Z + drift * dt + sqrt_2d_dt * rng.normal(size=Z.shape)
        if not np.all(np.isfinite(Z)):
            raise FloatingPointError(f"Non-finite state in policy={policy}")

        if policy not in ("none", "ref_c0.02"):
            mvar = np.mean(np.var(Z, axis=1, ddof=1), axis=1)
            trig = mvar < threshold
            if np.any(trig):
                if policy.startswith("shock_"):
                    strength = float(policy.split("_")[1])
                    n_trig = int(np.sum(trig))
                    sh = rng.normal(0.0, strength, size=(n_trig, N, p))
                    Z[trig] += sh
                    events[trig] += 1
                    shock_energy[trig] += np.sum(sh * sh, axis=(1, 2))
                elif policy == "throttle_10":
                    new_on = trig & (throttle_left == 0)
                    throttle_left[new_on] = throttle_steps
                    events[new_on] += 1
                elif policy == "c_drop_once":
                    new_on = trig & (~dropped_once)
                    dropped_once[new_on] = True
                    events[new_on] += 1
                else:
                    raise ValueError(f"Unknown policy: {policy}")

    mvars = np.mean(np.var(Z, axis=1, ddof=1), axis=1)
    max_abs_m = np.max(np.abs(np.mean(Z, axis=1)), axis=1)
    sign_ret = np.mean(np.sign(Z) == s0, axis=(1, 2))
    bias = miller_madow_bias_bits(N)

    mi_raw = np.empty(n_trials, dtype=float)
    mi_mm = np.empty(n_trials, dtype=float)
    pearsons = np.empty(n_trials, dtype=float)
    for tr in range(n_trials):
        raws = [binary_mi_bits(s0[tr, :, k], np.sign(Z[tr, :, k])) for k in range(p)]
        mi_raw[tr] = float(np.mean(raws))
        mi_mm[tr] = float(np.mean([max(0.0, r - bias) for r in raws]))
        rs = []
        for k in range(p):
            x = Z0[tr, :, k]
            y = Z[tr, :, k]
            if np.std(x) > 1e-12 and np.std(y) > 1e-12:
                rs.append(float(np.corrcoef(x, y)[0, 1]))
            else:
                rs.append(0.0)
        pearsons[tr] = float(np.mean(rs))

    vm, vlo, vhi = bootstrap_mean_ci(mvars, n_boot=n_boot, seed=seed + 1)
    rm, rlo, rhi = bootstrap_mean_ci(sign_ret, n_boot=n_boot, seed=seed + 2)
    mm, mlo, mhi = bootstrap_mean_ci(mi_mm, n_boot=n_boot, seed=seed + 3)

    return PolicyResult(
        threshold=threshold,
        policy=policy,
        c_init=c_init,
        n_trials=n_trials,
        mean_var=vm,
        mean_var_ci_lo=vlo,
        mean_var_ci_hi=vhi,
        max_abs_mean=float(np.mean(max_abs_m)),
        sign_retention=rm,
        sign_ret_ci_lo=rlo,
        sign_ret_ci_hi=rhi,
        mi_raw_bits=float(np.mean(mi_raw)),
        mi_mm_bits=mm,
        mi_mm_ci_lo=mlo,
        mi_mm_ci_hi=mhi,
        pearson_r=float(np.mean(pearsons)),
        mean_events=float(np.mean(events)),
        mean_shock_energy=float(np.mean(shock_energy)),
    )


def make_plot(out_path: Path, early: List[PolicyResult], late: List[PolicyResult]) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.9))
    for ax, rows, title in [
        (axes[0], early, "Early trigger (mean_var < 0.55)"),
        (axes[1], late, "Late trigger (mean_var < 0.25)"),
    ]:
        labels = [r.policy for r in rows]
        x = np.arange(len(labels))
        width = 0.38
        vars_m = np.array([r.mean_var for r in rows])
        vars_lo = vars_m - np.array([r.mean_var_ci_lo for r in rows])
        vars_hi = np.array([r.mean_var_ci_hi for r in rows]) - vars_m
        mis = np.array([r.mi_mm_bits for r in rows])
        mis_lo = mis - np.array([r.mi_mm_ci_lo for r in rows])
        mis_hi = np.array([r.mi_mm_ci_hi for r in rows]) - mis

        ax.bar(x - width / 2, vars_m, width, yerr=[vars_lo, vars_hi], capsize=3,
               color="steelblue", label="mean_var (diversity)")
        ax.bar(x + width / 2, mis, width, yerr=[mis_lo, mis_hi], capsize=3,
               color="darkorange", label="MI_MM bits (memory)")
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=28, ha="right", fontsize=8)
        ax.set_ylim(0.0, 1.05)
        ax.set_ylabel("Value (95% bootstrap CI)")
        ax.set_title(title)
        ax.grid(True, axis="y", alpha=0.3)
        ax.legend(fontsize=8)

    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def run_self_tests() -> None:
    # 1. Exact binary MI bounds
    s = np.array([-1.0] * 100 + [1.0] * 100)
    assert abs(binary_mi_bits(s, s) - 1.0) < 1e-12
    assert abs(binary_mi_bits(s, -s) - 1.0) < 1e-12
    # Independent balanced half-split -> exact 0.0 bits
    s_ind = np.array([-1.0] * 50 + [1.0] * 50 + [-1.0] * 50 + [1.0] * 50)
    assert abs(binary_mi_bits(s, s_ind)) < 1e-12

    # 2. Miller-Madow bias at N=200
    b = miller_madow_bias_bits(200)
    assert abs(b - 1.0 / (400.0 * math.log(2.0))) < 1e-12

    # 3. Smoke check: ref_c0.02 preserves far more MI than shock_1.5
    r_ref = run_policy("ref_c0.02", threshold=0.55, c_init=0.02, n_trials=4, t_max=10.0, seed=1)
    r_sh = run_policy("shock_1.5", threshold=0.55, c_init=0.8, n_trials=4, t_max=10.0, seed=1)
    assert r_ref.mi_mm_bits > r_sh.mi_mm_bits + 0.5, (r_ref, r_sh)

    print("SELF_TEST PASS (3/3 checks)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Variance vs memory under active repair")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--n-trials", type=int, default=60)
    parser.add_argument("--t-max", type=float, default=120.0)
    parser.add_argument("--summary-json", default="")
    parser.add_argument("--plot-path", default="")
    args = parser.parse_args()

    if args.self_test:
        run_self_tests()
        return

    t0 = time.time()
    policies = ["none", "shock_0.3", "shock_0.8", "shock_1.5", "throttle_10", "c_drop_once"]

    def sweep(thresh: float) -> List[PolicyResult]:
        out = []
        print(f"\n=== Trigger mean_var < {thresh:.2f} (T={args.t_max}, n_trials={args.n_trials}) ===")
        for pol in policies:
            r = run_policy(pol, threshold=thresh, c_init=0.25, n_trials=args.n_trials, t_max=args.t_max, seed=200)
            out.append(r)
            print(
                f"{r.policy:12s} | var={r.mean_var:.3f} | |m|={r.max_abs_mean:.3f} | "
                f"ret={r.sign_retention:.3f} | MI_raw={r.mi_raw_bits:.3f} MI_MM={r.mi_mm_bits:.3f} | "
                f"r={r.pearson_r:.3f} | ev={r.mean_events:.1f} | E={r.mean_shock_energy:.0f}"
            )
        ref = run_policy("ref_c0.02", threshold=thresh, c_init=0.02, n_trials=args.n_trials, t_max=args.t_max, seed=200)
        out.append(ref)
        print(
            f"{ref.policy:12s} | var={ref.mean_var:.3f} | |m|={ref.max_abs_mean:.3f} | "
            f"ret={ref.sign_retention:.3f} | MI_raw={ref.mi_raw_bits:.3f} MI_MM={ref.mi_mm_bits:.3f} | "
            f"r={ref.pearson_r:.3f} | ev={ref.mean_events:.1f} | E={ref.mean_shock_energy:.0f}"
        )
        return out

    early = sweep(0.55)
    late = sweep(0.25)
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
            "N": 200,
            "p": 2,
            "a": 1.0,
            "c_init": 0.25,
            "c_low": 0.02,
            "c_crit_exact": 0.047374086174689176,
            "sigma": 0.15,
            "D_mut": 0.02,
            "dt": 0.01,
            "t_max": args.t_max,
            "n_trials": args.n_trials,
            "throttle_duration": 10.0,
            "miller_madow_bias_bits": miller_madow_bias_bits(200),
            "init_mode": "bimodal_sym",
        },
        "early_trigger_0_55": [asdict(r) for r in early],
        "late_trigger_0_25": [asdict(r) for r in late],
    }

    if args.summary_json:
        sp = Path(args.summary_json)
        sp.parent.mkdir(parents=True, exist_ok=True)
        sp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(f"\nSaved: {sp} ({elapsed:.2f}s)")

    if args.plot_path:
        pp = Path(args.plot_path)
        pp.parent.mkdir(parents=True, exist_ok=True)
        make_plot(pp, early, late)
        print(f"Plot: {pp}")


if __name__ == "__main__":
    main()
