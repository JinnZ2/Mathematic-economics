"""Saddle-index and dimensionality experiment for mean-field double-well diversity.

Status: PROPOSED (unreviewed single-family computational draft).
License: CC0 1.0 Universal.
Agent: Perplexity (task thread)
Model: Gemini Helium (runtime system-reminder, self-report)

Model (Desai-Zwanzig / McKean-Vlasov double-well ensemble):
    N agents in d-dimensional trait space. The first p dimensions are active
    (quartic double-well + mean-field conformity); the remaining d - p are
    purely harmonic (mean-field restoring only):

        dZ_{i,k} = [-(Z_{i,k}^3 - a Z_{i,k}) - c (Z_{i,k} - mean_k)] dt
                   + sqrt(2 * sigma^2 * dt) dW_{i,k}
                   + sqrt(2 * D_mut * dt) dW_mut_{i,k}        (k < p)

        dZ_{i,k} = -c (Z_{i,k} - mean_k) dt
                   + sqrt(2 * sigma^2 * dt) dW_{i,k}          (k >= p)

Because the drift across the p active dimensions is uncoupled (only the optional
repair trigger couples them via a global diversity check), this experiment does
NOT automatically represent a coupled high-dimensional saddle with Kramers
prefactor exp(-(p/2) log lambda_+). It explicitly compares:
  - collapse_mode="any"  (first active dimension drops below var_eps)
  - collapse_mode="all"  (every active dimension drops below var_eps)
  - locked=True control  (all p active dimensions share one collective
                          coordinate Z[:, 0] at init, step, noise, and repair)
  - legacy sum threshold (sum_k Var(Z_k) < collapse_eps) for diagnostic checks

Key numerical and statistical fixes relative to the unfiled chat drafts:
  1. Tamed Euler-Maruyama integrator (Hutzenthaler, Jentzen & Kloeden 2012)
     prevents cubic-drift overflow from broad Gaussian tail draws.
  2. Non-inverted boolean flags: collapsed == True iff threshold crossed before
     T_max; censored == (not collapsed).
  3. True locked-dimension control: enforces Z[:, k] == Z[:, 0] for k in 1..p-1
     on init, drift, noise, and repair shocks.
  4. Exact 1D McKean-Vlasov self-consistency solver reports c_crit and
     single-agent double-well barrier Delta V_1 = (a - c)^2 / 4 (for c < a).
  5. Right-censored survival summary via Kaplan-Meier curve, KM median (None if
     >50% censored), and restricted mean survival time (RMST) with bootstrap CI.
  6. Integer step counter for early-warning signals (no int(t / dt) truncation).
  7. Decomposed repair metrics: event count, total squared shock, per-dimension
     cost, and per-agent-dimension cost.

Dependencies: numpy, scipy; matplotlib optional (used only with --plot).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import platform
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Dict, List, Literal, Optional, Tuple

import numpy as np
from numpy.random import default_rng
from scipy.optimize import minimize_scalar

CollapseMode = Literal["any", "all", "sum"]
CalibrationMode = Literal["fixed", "per_dim_diversity", "total_diversity"]
RepairThreshMode = Literal["per_dim", "sum"]


@dataclass(frozen=True)
class ModelConfig:
    """Configuration for a single HighDimDiversityModel trajectory."""

    N: int = 200
    p: int = 3
    d: Optional[int] = None  # defaults to p + 2
    a: float = 1.0
    c: float = 0.25
    sigma: float = 0.15
    D_mut: float = 0.02
    dt: float = 0.01
    init_spread: float = 3.0
    init_mode: Literal["gaussian", "bimodal_sym"] = "gaussian"
    repair_threshold: Optional[float] = None
    repair_thresh_mode: RepairThreshMode = "per_dim"
    repair_strength: float = 0.3
    locked: bool = False
    tamed: bool = True
    ews_interval_steps: int = 50
    ews_window: int = 10
    seed: Optional[int] = None

    @property
    def total_dim(self) -> int:
        return self.p + 2 if self.d is None else self.d

    @property
    def D_tot(self) -> float:
        return self.sigma**2 + self.D_mut


@dataclass(frozen=True)
class McKeanVlasovRef:
    """Mean-field (N -> inf) reference quantities for one active dimension."""

    a: float
    c: float
    D_tot: float
    c_crit: float
    single_agent_barrier: float
    var_bimodal_m0: float
    linear_gain_m0: float
    polarized_abs_m: float
    var_polarized: float
    diverse_state_stable: bool


@dataclass(frozen=True)
class TrialResult:
    p: int
    c: float
    trial: int
    locked: bool
    collapse_mode: CollapseMode
    threshold: float
    time: float
    collapsed: bool
    censored: bool
    final_sum_var: float
    final_mean_var: float
    final_max_abs_mean: float


@dataclass(frozen=True)
class RepairResult:
    p: int
    c: float
    trial: int
    locked: bool
    repair_threshold: float
    repair_thresh_mode: RepairThreshMode
    t_end: float
    collapsed: bool
    censored: bool
    repair_events: int
    total_repair_cost: float
    repair_cost_per_dim: float
    repair_cost_per_agent_dim: float


@dataclass(frozen=True)
class SurvivalSummary:
    p: int
    c: float
    locked: bool
    collapse_mode: CollapseMode
    n: int
    n_collapsed: int
    n_censored: int
    frac_collapsed: float
    frac_censored: float
    km_median: Optional[float]
    rmst: float
    rmst_ci_lo: float
    rmst_ci_hi: float
    t_max: float


@dataclass(frozen=True)
class RepairSummary:
    p: int
    c: float
    locked: bool
    n: int
    mean_events: float
    events_ci_lo: float
    events_ci_hi: float
    mean_total_cost: float
    total_cost_ci_lo: float
    total_cost_ci_hi: float
    mean_cost_per_dim: float
    cost_per_dim_ci_lo: float
    cost_per_dim_ci_hi: float
    mean_cost_per_agent_dim: float


# ===================== McKean-Vlasov Reference =====================

def single_agent_barrier(a: float, c: float) -> float:
    """Barrier Delta V_1 of V_eff(z) = z^4/4 - (a - c) z^2/2 at mean_z = 0.

    Returns 0.0 when c >= a (single-agent double well disappears).
    """
    return 0.25 * (a - c) ** 2 if c < a else 0.0


def mckean_vlasov_moments(
    c: float,
    m: float,
    a: float,
    D_tot: float,
    z_max: float = 3.5,
    n_grid: int = 4001,
) -> Tuple[float, float]:
    """Return (E[z], Var[z]) under rho_m(z) ~ exp(-U(z) / D_tot)."""
    z = np.linspace(-z_max, z_max, n_grid)
    u = 0.25 * z**4 - 0.5 * (a - c) * z**2 - c * m * z
    u -= np.min(u)
    w = np.exp(-u / D_tot)
    norm = float(np.trapezoid(w, z))
    ez = float(np.trapezoid(z * w, z)) / norm
    ez2 = float(np.trapezoid((z**2) * w, z)) / norm
    return ez, max(0.0, ez2 - ez**2)


def solve_c_crit(a: float, D_tot: float, c_hi: float = 2.0) -> float:
    """Solve c * Var_{m=0}(z; a, c, D_tot) / D_tot = 1 via bisection.

    Below c_crit, the symmetric bimodal state m = 0 is linearly stable in the
    McKean-Vlasov limit (N -> inf). Above c_crit, m = 0 is unstable (pitchfork).
    """
    def gain(c: float) -> float:
        _, v0 = mckean_vlasov_moments(c, 0.0, a, D_tot)
        return c * v0 / D_tot

    lo = 0.0
    hi = min(c_hi, max(a * 0.5, D_tot * 2.0))
    while gain(hi) < 1.0 and hi < 10.0 * max(a, 1.0):
        hi *= 1.5
    if gain(hi) < 1.0:
        raise RuntimeError(f"Could not bracket c_crit for a={a}, D_tot={D_tot}")

    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if gain(mid) < 1.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def mckean_vlasov_reference(a: float, c: float, D_tot: float) -> McKeanVlasovRef:
    """Compute exact 1D mean-field reference diagnostics at (a, c, D_tot)."""
    c_crit = solve_c_crit(a, D_tot)
    _, v0 = mckean_vlasov_moments(c, 0.0, a, D_tot)
    gain = c * v0 / D_tot

    # Fixed-point iteration from polarized branch m = 1.0
    m = max(1.0, math.sqrt(max(a, 0.1)))
    v_pol = v0
    for _ in range(400):
        m_new, v_pol = mckean_vlasov_moments(c, m, a, D_tot)
        if abs(m_new - m) < 1e-10:
            m = m_new
            break
        m = 0.5 * m + 0.5 * m_new

    return McKeanVlasovRef(
        a=a,
        c=c,
        D_tot=D_tot,
        c_crit=c_crit,
        single_agent_barrier=single_agent_barrier(a, c),
        var_bimodal_m0=v0,
        linear_gain_m0=gain,
        polarized_abs_m=abs(m),
        var_polarized=v_pol,
        diverse_state_stable=(gain < 1.0),
    )


# ===================== Model Class =====================

class HighDimDiversityModel:
    """N-agent mean-field double-well model with optional locked control."""

    def __init__(self, config: ModelConfig):
        if config.p < 1:
            raise ValueError("p must be >= 1")
        if config.N < 2:
            raise ValueError("N must be >= 2 to compute sample variance")
        if config.total_dim < config.p:
            raise ValueError("total dimension d must be >= p")
        if config.dt <= 0:
            raise ValueError("dt must be > 0")

        self.cfg = config
        self.d = config.total_dim
        self.rng = default_rng(config.seed)
        self.Z = self._init_state()
        self.t = 0.0
        self.step_idx = 0
        self.repair_events = 0
        self.total_repair_cost = 0.0
        self.history: Dict[str, List[float]] = {
            "time": [],
            "sum_var": [],
            "mean_var": [],
            "max_abs_mean": [],
            "var_div": [],
            "lag1_acf": [],
            "skew": [],
        }

    def _init_state(self) -> np.ndarray:
        cfg = self.cfg
        if cfg.init_mode == "gaussian":
            Z = self.rng.normal(0.0, cfg.init_spread, (cfg.N, self.d))
        elif cfg.init_mode == "bimodal_sym":
            x0 = math.sqrt(max(cfg.a - cfg.c, 0.1))
            half = cfg.N // 2
            Z = self.rng.normal(0.0, cfg.init_spread, (cfg.N, self.d))
            base = np.concatenate([np.full(half, -x0), np.full(cfg.N - half, x0)])
            for k in range(cfg.p):
                col = base.copy()
                self.rng.shuffle(col)
                Z[:, k] = col + self.rng.normal(0.0, 0.05, cfg.N)
        else:
            raise ValueError(f"Unknown init_mode: {cfg.init_mode}")

        if cfg.locked and cfg.p > 1:
            # Enforce one collective active coordinate from t = 0
            Z[:, 1 : cfg.p] = Z[:, [0]]
        return Z

    def active_variances(self) -> np.ndarray:
        return np.var(self.Z[:, : self.cfg.p], axis=0, ddof=1)

    def diversity(self) -> float:
        """Sum of sample variances across active dimensions (legacy metric)."""
        return float(np.sum(self.active_variances()))

    def mean_variance(self) -> float:
        """Per-dimension mean sample variance across active dimensions."""
        return float(np.mean(self.active_variances()))

    def max_abs_mean(self) -> float:
        return float(np.max(np.abs(np.mean(self.Z[:, : self.cfg.p], axis=0))))

    def is_collapsed(self, threshold: float, mode: CollapseMode = "any") -> bool:
        vars_active = self.active_variances()
        if mode == "any":
            return bool(np.min(vars_active) < threshold)
        if mode == "all":
            return bool(np.max(vars_active) < threshold)
        if mode == "sum":
            return bool(np.sum(vars_active) < threshold)
        raise ValueError(f"Unknown collapse mode: {mode}")

    def step(self, record_ews: bool = True) -> None:
        cfg = self.cfg
        mean_z = np.mean(self.Z, axis=0)
        drift = -cfg.c * (self.Z - mean_z)

        if cfg.locked:
            z0 = self.Z[:, 0]
            drift[:, 0] += -(z0**3 - cfg.a * z0)
            if cfg.p > 1:
                drift[:, 1 : cfg.p] = drift[:, [0]]
        else:
            zk = self.Z[:, : cfg.p]
            drift[:, : cfg.p] += -(zk**3 - cfg.a * zk)

        if cfg.tamed:
            # Tamed Euler-Maruyama: preserves sign and zeros, bounds |drift * dt| < 1
            drift = drift / (1.0 + cfg.dt * np.abs(drift))

        noise = math.sqrt(2.0 * cfg.sigma**2 * cfg.dt) * self.rng.normal(
            size=(cfg.N, self.d)
        )
        mut_noise = math.sqrt(2.0 * cfg.D_mut * cfg.dt) * self.rng.normal(
            size=(cfg.N, cfg.p)
        )

        if cfg.locked and cfg.p > 1:
            # Same collective noise kick on every locked active coordinate
            noise[:, 1 : cfg.p] = noise[:, [0]]
            mut_noise[:, 1 : cfg.p] = mut_noise[:, [0]]

        self.Z[:, : cfg.p] += drift[:, : cfg.p] * cfg.dt + noise[:, : cfg.p] + mut_noise
        if self.d > cfg.p:
            self.Z[:, cfg.p :] += drift[:, cfg.p :] * cfg.dt + noise[:, cfg.p :]

        if cfg.locked and cfg.p > 1:
            # Guard against accumulated floating-point rounding drift
            self.Z[:, 1 : cfg.p] = self.Z[:, [0]]

        if not np.all(np.isfinite(self.Z)):
            raise FloatingPointError(
                f"Non-finite state at step {self.step_idx} (t={self.t:.4f}); "
                f"use tamed=True or smaller dt"
            )

        self.step_idx += 1
        self.t = self.step_idx * cfg.dt

        if cfg.repair_threshold is not None:
            metric = (
                self.mean_variance()
                if cfg.repair_thresh_mode == "per_dim"
                else self.diversity()
            )
            if metric < cfg.repair_threshold:
                if cfg.locked:
                    shock_0 = self.rng.normal(0.0, cfg.repair_strength, (cfg.N, 1))
                    shock = np.repeat(shock_0, cfg.p, axis=1)
                else:
                    shock = self.rng.normal(0.0, cfg.repair_strength, (cfg.N, cfg.p))
                self.Z[:, : cfg.p] += shock
                self.repair_events += 1
                self.total_repair_cost += float(np.sum(shock**2))

        if record_ews and cfg.ews_interval_steps > 0:
            if self.step_idx % cfg.ews_interval_steps == 0:
                self._record_ews()

    def _record_ews(self) -> None:
        mvar = self.mean_variance()
        self.history["time"].append(self.t)
        self.history["sum_var"].append(mvar * self.cfg.p)
        self.history["mean_var"].append(mvar)
        self.history["max_abs_mean"].append(self.max_abs_mean())
        w = self.cfg.ews_window
        if len(self.history["mean_var"]) >= w:
            recent = np.asarray(self.history["mean_var"][-w:], dtype=float)
            sd = float(np.std(recent, ddof=1)) if len(recent) > 1 else 0.0
            self.history["var_div"].append(sd**2)
            x, y = recent[:-1], recent[1:]
            if np.std(x) > 1e-12 and np.std(y) > 1e-12:
                self.history["lag1_acf"].append(float(np.corrcoef(x, y)[0, 1]))
            else:
                self.history["lag1_acf"].append(0.0)
            if sd > 1e-12:
                centered = recent - np.mean(recent)
                self.history["skew"].append(
                    float(np.mean(centered**3) / (np.std(recent) ** 3 + 1e-12))
                )
            else:
                self.history["skew"].append(0.0)

    def simulate(
        self,
        t_max: float,
        collapse_threshold: float,
        collapse_mode: CollapseMode = "any",
        check_every_steps: int = 5,
        record_ews: bool = True,
    ) -> Tuple[float, bool, bool]:
        """Run until collapse or t_max.

        Returns (time, collapsed, censored) with collapsed == (not censored).
        """
        max_steps = int(round(t_max / self.cfg.dt))
        while self.step_idx < max_steps:
            self.step(record_ews=record_ews)
            if self.step_idx % check_every_steps == 0:
                if self.is_collapsed(collapse_threshold, mode=collapse_mode):
                    return float(self.t), True, False
        return float(t_max), False, True


# ===================== Calibration =====================

def estimate_steady_diversity(
    p: int,
    c: float,
    reps: int = 5,
    burn_time: float = 40.0,
    sample_time: float = 10.0,
    sample_every_steps: int = 20,
    base_seed: int = 10000,
    per_dim: bool = True,
    **cfg_kwargs,
) -> float:
    """Replicate-averaged quasi-stationary diversity (per-dim or summed)."""
    vals: List[float] = []
    for r in range(reps):
        cfg = ModelConfig(p=p, c=c, repair_threshold=None, seed=base_seed + r, **cfg_kwargs)
        model = HighDimDiversityModel(cfg)
        burn_steps = int(round(burn_time / cfg.dt))
        sample_steps = int(round(sample_time / cfg.dt))
        for _ in range(burn_steps):
            model.step(record_ews=False)
        samples: List[float] = []
        for s in range(sample_steps):
            model.step(record_ews=False)
            if s % sample_every_steps == 0:
                samples.append(model.mean_variance() if per_dim else model.diversity())
        vals.append(float(np.mean(samples)))
    return float(np.mean(vals))


def calibrate_c(
    p: int,
    mode: CalibrationMode,
    fixed_c: float = 0.25,
    target_div: float = 0.5,
    bounds: Tuple[float, float] = (0.02, 1.5),
    reps: int = 5,
    **cfg_kwargs,
) -> Tuple[float, bool]:
    """Return (c_star, hit_bound).

    In mode="fixed", per-dimension barrier and c_crit are identical across p
    for uncoupled active dimensions, so fixed_c is returned directly.
    """
    if mode == "fixed":
        return float(fixed_c), False

    per_dim = mode == "per_dim_diversity"

    def objective(c_val: float) -> float:
        est = estimate_steady_diversity(
            p=p, c=float(c_val), reps=reps, per_dim=per_dim, **cfg_kwargs
        )
        return abs(est - target_div)

    res = minimize_scalar(
        objective, bounds=bounds, method="bounded", options={"xatol": 5e-3}
    )
    c_star = float(res.x)
    lo, hi = bounds
    hit_bound = (c_star <= lo + 0.01) or (c_star >= hi - 0.01)
    return c_star, hit_bound


# ===================== Survival & Bootstrap Statistics =====================

def bootstrap_ci(
    data: List[float] | np.ndarray,
    n_boot: int = 2000,
    ci: float = 0.95,
    stat: Callable[[np.ndarray], float] = np.mean,
    seed: int = 0,
) -> Tuple[float, float, float]:
    """Deterministic nonparametric bootstrap CI using a single seeded RNG."""
    arr = np.asarray(data, dtype=float)
    n = len(arr)
    if n == 0:
        return float("nan"), float("nan"), float("nan")
    point = float(stat(arr))
    if n == 1:
        return point, point, point
    rng = default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    samples = arr[idx]
    if stat is np.mean:
        boots = np.mean(samples, axis=1)
    elif stat is np.median:
        boots = np.median(samples, axis=1)
    else:
        boots = np.array([float(stat(row)) for row in samples], dtype=float)
    alpha = 1.0 - ci
    lo = float(np.percentile(boots, 100.0 * alpha / 2.0))
    hi = float(np.percentile(boots, 100.0 * (1.0 - alpha / 2.0)))
    return point, lo, hi


def kaplan_meier_curve(
    times: np.ndarray, collapsed: np.ndarray
) -> Tuple[np.ndarray, np.ndarray]:
    """Right-censored Kaplan-Meier estimator S(t).

    Event indicator is collapsed == True (1); censored observations are 0.
    Returns (event_times, survival_probs) including (0.0, 1.0).
    """
    t = np.asarray(times, dtype=float)
    ev = np.asarray(collapsed, dtype=bool)
    order = np.argsort(t)
    t = t[order]
    ev = ev[order]

    event_times = np.unique(t[ev])
    out_t = [0.0]
    out_s = [1.0]
    s = 1.0
    for ti in event_times:
        n_risk = int(np.sum(t >= ti))
        d_i = int(np.sum((t == ti) & ev))
        if n_risk > 0:
            s *= 1.0 - d_i / n_risk
        out_t.append(float(ti))
        out_s.append(float(s))
    return np.asarray(out_t, dtype=float), np.asarray(out_s, dtype=float)


def km_median_and_rmst(
    times: np.ndarray, collapsed: np.ndarray, t_max: float
) -> Tuple[Optional[float], float]:
    """Compute KM median (None if S(t_max) > 0.5) and RMST on [0, t_max]."""
    km_t, km_s = kaplan_meier_curve(times, collapsed)
    below = np.where(km_s <= 0.5)[0]
    median = float(km_t[below[0]]) if len(below) > 0 else None

    # Area under step function S(t) over [0, t_max]
    rmst = 0.0
    for i in range(len(km_t) - 1):
        t0 = km_t[i]
        t1 = min(km_t[i + 1], t_max)
        if t1 > t0:
            rmst += km_s[i] * (t1 - t0)
        if km_t[i + 1] >= t_max:
            return median, float(rmst)
    if km_t[-1] < t_max:
        rmst += km_s[-1] * (t_max - km_t[-1])
    return median, float(rmst)


def summarize_survival(
    rows: List[TrialResult], t_max: float, n_boot: int = 2000, seed: int = 0
) -> SurvivalSummary:
    assert len(rows) > 0
    times = np.array([r.time for r in rows], dtype=float)
    collapsed = np.array([r.collapsed for r in rows], dtype=bool)
    median, rmst = km_median_and_rmst(times, collapsed, t_max)

    rng = default_rng(seed)
    n = len(rows)
    if n > 1:
        boot_rmst = np.empty(n_boot, dtype=float)
        for b in range(n_boot):
            idx = rng.integers(0, n, size=n)
            _, boot_rmst[b] = km_median_and_rmst(times[idx], collapsed[idx], t_max)
        lo = float(np.percentile(boot_rmst, 2.5))
        hi = float(np.percentile(boot_rmst, 97.5))
    else:
        lo = hi = rmst

    first = rows[0]
    n_col = int(np.sum(collapsed))
    return SurvivalSummary(
        p=first.p,
        c=first.c,
        locked=first.locked,
        collapse_mode=first.collapse_mode,
        n=n,
        n_collapsed=n_col,
        n_censored=n - n_col,
        frac_collapsed=n_col / n,
        frac_censored=(n - n_col) / n,
        km_median=median,
        rmst=rmst,
        rmst_ci_lo=lo,
        rmst_ci_hi=hi,
        t_max=t_max,
    )


def summarize_repair(
    rows: List[RepairResult], n_boot: int = 2000, seed: int = 0
) -> RepairSummary:
    assert len(rows) > 0
    events = [float(r.repair_events) for r in rows]
    total_cost = [r.total_repair_cost for r in rows]
    cost_per_dim = [r.repair_cost_per_dim for r in rows]
    cost_per_agent_dim = [r.repair_cost_per_agent_dim for r in rows]

    ev_m, ev_lo, ev_hi = bootstrap_ci(events, n_boot=n_boot, seed=seed)
    tc_m, tc_lo, tc_hi = bootstrap_ci(total_cost, n_boot=n_boot, seed=seed + 1)
    cd_m, cd_lo, cd_hi = bootstrap_ci(cost_per_dim, n_boot=n_boot, seed=seed + 2)
    cad_m = float(np.mean(cost_per_agent_dim))
    first = rows[0]
    return RepairSummary(
        p=first.p,
        c=first.c,
        locked=first.locked,
        n=len(rows),
        mean_events=ev_m,
        events_ci_lo=ev_lo,
        events_ci_hi=ev_hi,
        mean_total_cost=tc_m,
        total_cost_ci_lo=tc_lo,
        total_cost_ci_hi=tc_hi,
        mean_cost_per_dim=cd_m,
        cost_per_dim_ci_lo=cd_lo,
        cost_per_dim_ci_hi=cd_hi,
        mean_cost_per_agent_dim=cad_m,
    )


# ===================== Experiment Runners =====================

def run_collapse_trial(
    p: int,
    c: float,
    trial: int,
    t_max: float,
    threshold: float,
    collapse_mode: CollapseMode,
    locked: bool,
    seed: int,
    **cfg_kwargs,
) -> TrialResult:
    cfg = ModelConfig(
        p=p,
        c=c,
        locked=locked,
        repair_threshold=None,
        seed=seed,
        **cfg_kwargs,
    )
    model = HighDimDiversityModel(cfg)
    t_end, collapsed, censored = model.simulate(
        t_max=t_max,
        collapse_threshold=threshold,
        collapse_mode=collapse_mode,
        record_ews=False,
    )
    return TrialResult(
        p=p,
        c=c,
        trial=trial,
        locked=locked,
        collapse_mode=collapse_mode,
        threshold=threshold,
        time=t_end,
        collapsed=collapsed,
        censored=censored,
        final_sum_var=model.diversity(),
        final_mean_var=model.mean_variance(),
        final_max_abs_mean=model.max_abs_mean(),
    )


def run_repair_trial(
    p: int,
    c: float,
    trial: int,
    t_max: float,
    repair_threshold: float,
    repair_thresh_mode: RepairThreshMode,
    repair_strength: float,
    collapse_threshold: float,
    locked: bool,
    seed: int,
    **cfg_kwargs,
) -> RepairResult:
    cfg = ModelConfig(
        p=p,
        c=c,
        locked=locked,
        repair_threshold=repair_threshold,
        repair_thresh_mode=repair_thresh_mode,
        repair_strength=repair_strength,
        seed=seed,
        **cfg_kwargs,
    )
    model = HighDimDiversityModel(cfg)
    t_end, collapsed, censored = model.simulate(
        t_max=t_max,
        collapse_threshold=collapse_threshold,
        collapse_mode="all",
        record_ews=False,
    )
    return RepairResult(
        p=p,
        c=c,
        trial=trial,
        locked=locked,
        repair_threshold=repair_threshold,
        repair_thresh_mode=repair_thresh_mode,
        t_end=t_end,
        collapsed=collapsed,
        censored=censored,
        repair_events=model.repair_events,
        total_repair_cost=model.total_repair_cost,
        repair_cost_per_dim=model.total_repair_cost / p,
        repair_cost_per_agent_dim=model.total_repair_cost / (cfg.N * p),
    )


def legacy_draft_diagnostic(
    p_values: List[int],
    c_legacy: float = 0.8,
    collapse_eps: float = 1e-4,
    t_max: float = 40.0,
    reps: int = 5,
) -> Dict[str, object]:
    """Check whether the chat draft's default regime ever crosses collapse_eps=1e-4."""
    ref = mckean_vlasov_reference(a=1.0, c=c_legacy, D_tot=0.15**2 + 0.02)
    per_p = {}
    for p in p_values:
        rows = [
            run_collapse_trial(
                p=p,
                c=c_legacy,
                trial=r,
                t_max=t_max,
                threshold=collapse_eps,
                collapse_mode="sum",
                locked=False,
                seed=900000 + p * 100 + r,
                N=200,
                a=1.0,
                sigma=0.15,
                D_mut=0.02,
                dt=0.01,
                init_spread=3.0,
                tamed=True,
            )
            for r in range(reps)
        ]
        per_p[str(p)] = {
            "n_collapsed": sum(int(x.collapsed) for x in rows),
            "n_trials": reps,
            "mean_final_sum_var": float(np.mean([x.final_sum_var for x in rows])),
            "mean_final_mean_var": float(np.mean([x.final_mean_var for x in rows])),
            "mean_final_max_abs_mean": float(np.mean([x.final_max_abs_mean for x in rows])),
        }
    return {
        "c_legacy": c_legacy,
        "collapse_eps": collapse_eps,
        "t_max": t_max,
        "c_crit_exact": ref.c_crit,
        "polarized_var_per_dim_theory": ref.var_polarized,
        "diverse_state_stable_at_c_legacy": ref.diverse_state_stable,
        "per_p": per_p,
    }


def write_csv(path: Path, records: List[object]) -> None:
    if not records:
        return
    rows = [asdict(r) for r in records]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def make_plot(
    out_path: Path,
    any_summaries: List[SurvivalSummary],
    all_summaries: List[SurvivalSummary],
    locked_summaries: List[SurvivalSummary],
    repair_summaries: List[RepairSummary],
) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))

    # Panel 1: RMST vs p for any, all, and locked control
    ax = axes[0]
    for label, s_list, fmt in [
        ("any dim collapses", any_summaries, "o-"),
        ("all dims collapse", all_summaries, "s-"),
        ("locked control (index-1)", locked_summaries, "^--"),
    ]:
        ps = np.array([s.p for s in s_list])
        m = np.array([s.rmst for s in s_list])
        lo = m - np.array([s.rmst_ci_lo for s in s_list])
        hi = np.array([s.rmst_ci_hi for s in s_list]) - m
        ax.errorbar(ps, m, yerr=[lo, hi], fmt=fmt, capsize=4, label=label)
    ax.set_xlabel("Active dimensions p")
    ax.set_ylabel("RMST (time units, 95% bootstrap CI)")
    ax.set_title("Collapse survival vs p (c fixed)")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)

    # Panel 2: Repair events vs p
    ax = axes[1]
    ps = np.array([s.p for s in repair_summaries])
    ev = np.array([s.mean_events for s in repair_summaries])
    ev_lo = ev - np.array([s.events_ci_lo for s in repair_summaries])
    ev_hi = np.array([s.events_ci_hi for s in repair_summaries]) - ev
    ax.errorbar(ps, ev, yerr=[ev_lo, ev_hi], fmt="o-", capsize=4, color="teal")
    ax.set_xlabel("Active dimensions p")
    ax.set_ylabel("Repair events (95% bootstrap CI)")
    ax.set_title("Repair event count vs p")
    ax.grid(True, alpha=0.3)

    # Panel 3: Total vs per-dim repair cost
    ax = axes[2]
    tc = np.array([s.mean_total_cost for s in repair_summaries])
    tc_lo = tc - np.array([s.total_cost_ci_lo for s in repair_summaries])
    tc_hi = np.array([s.total_cost_ci_hi for s in repair_summaries]) - tc
    cd = np.array([s.mean_cost_per_dim for s in repair_summaries])
    cd_lo = cd - np.array([s.cost_per_dim_ci_lo for s in repair_summaries])
    cd_hi = np.array([s.cost_per_dim_ci_hi for s in repair_summaries]) - cd
    ax.errorbar(ps, tc, yerr=[tc_lo, tc_hi], fmt="s-", capsize=4, label="total cost")
    ax.errorbar(ps, cd, yerr=[cd_lo, cd_hi], fmt="o--", capsize=4, label="cost / p")
    ax.set_xlabel("Active dimensions p")
    ax.set_ylabel("Sum(shock^2) (95% bootstrap CI)")
    ax.set_title("Repair cost decomposition vs p")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)

    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


# ===================== Self-Test =====================

def run_self_tests() -> None:
    """Falsification and invariant checks on model, integrator, and stats."""
    # 1. Exact McKean-Vlasov c_crit check
    c_crit = solve_c_crit(a=1.0, D_tot=0.15**2 + 0.02)
    assert 0.044 < c_crit < 0.052, f"Unexpected c_crit={c_crit}"

    # 2. Collapsed / censored flags must NOT be inverted
    res_col = run_collapse_trial(
        p=1, c=0.5, trial=0, t_max=100.0, threshold=0.10,
        collapse_mode="any", locked=False, seed=1,
        N=100, a=1.0, sigma=0.15, D_mut=0.02, dt=0.01, init_spread=2.0,
    )
    assert res_col.collapsed is True and res_col.censored is False, res_col
    assert res_col.time < 100.0 and res_col.final_mean_var < 0.10

    res_cen = run_collapse_trial(
        p=1, c=0.02, trial=0, t_max=5.0, threshold=0.10,
        collapse_mode="any", locked=False, seed=2,
        N=100, a=1.0, sigma=0.15, D_mut=0.02, dt=0.01, init_spread=2.0,
    )
    assert res_cen.collapsed is False and res_cen.censored is True, res_cen
    assert abs(res_cen.time - 5.0) < 1e-12

    # 3. True locked control keeps Z[:, k] == Z[:, 0] on init, steps, and repairs
    m_lock = HighDimDiversityModel(
        ModelConfig(
            N=60, p=4, c=0.5, dt=0.01, repair_threshold=0.5,
            repair_strength=0.3, locked=True, seed=7,
        )
    )
    for _ in range(50):
        m_lock.step()
        for k in range(1, 4):
            assert np.allclose(m_lock.Z[:, k], m_lock.Z[:, 0]), f"Unlocked dim {k}"
    assert abs(m_lock.diversity() - 4.0 * m_lock.mean_variance()) < 1e-10

    # 4. Tamed Euler remains finite for extreme |Z_0| = 20 at dt = 0.01
    m_big = HighDimDiversityModel(ModelConfig(N=20, p=2, dt=0.01, tamed=True, seed=3))
    m_big.Z[:] = 20.0
    for _ in range(20):
        m_big.step(record_ews=False)
    assert np.all(np.isfinite(m_big.Z))

    # 5. Kaplan-Meier analytic check on hand-computed censored dataset
    # Times: 2 (ev), 4 (cens), 6 (ev), 8 (ev), 10 (cens); t_max=10
    # S(0)=1, S(2)=4/5=0.8, S(6)=0.8*(2/3)=8/15, S(8)=8/15*(1/2)=4/15
    # RMST = 2*1 + 4*0.8 + 2*(8/15) + 2*(4/15) = 2 + 3.2 + 1.6 = 6.8
    km_t = np.array([2.0, 4.0, 6.0, 8.0, 10.0])
    km_ev = np.array([True, False, True, True, False])
    med, rmst = km_median_and_rmst(km_t, km_ev, t_max=10.0)
    assert med == 8.0, f"KM median={med}"
    assert abs(rmst - 6.8) < 1e-12, f"KM RMST={rmst}"

    # 6. Integer EWS step sampling records exact count
    m_ews = HighDimDiversityModel(
        ModelConfig(N=40, p=2, dt=0.01, ews_interval_steps=10, ews_window=5, seed=9)
    )
    for _ in range(100):
        m_ews.step(record_ews=True)
    assert len(m_ews.history["time"]) == 10, len(m_ews.history["time"])
    assert len(m_ews.history["lag1_acf"]) == 6, len(m_ews.history["lag1_acf"])

    # 7. Bootstrap determinism and bounds
    pt1, lo1, hi1 = bootstrap_ci([1.0, 2.0, 3.0, 4.0, 10.0], n_boot=500, seed=42)
    pt2, lo2, hi2 = bootstrap_ci([1.0, 2.0, 3.0, 4.0, 10.0], n_boot=500, seed=42)
    assert (pt1, lo1, hi1) == (pt2, lo2, hi2) and lo1 <= pt1 <= hi1

    # 8. Legacy draft threshold (collapse_eps=1e-4 at c=0.8) lies below thermal floor
    leg = legacy_draft_diagnostic([1, 2], c_legacy=0.8, collapse_eps=1e-4, t_max=5.0, reps=2)
    assert leg["diverse_state_stable_at_c_legacy"] is False
    assert leg["per_p"]["1"]["n_collapsed"] == 0
    assert leg["per_p"]["1"]["mean_final_mean_var"] > 0.01

    print("SELF_TEST PASS (8/8 checks)")


# ===================== CLI / Main =====================

def run_experiment(args: argparse.Namespace) -> Dict[str, object]:
    t_start = time.time()
    p_values = [int(x) for x in args.p_values.split(",")]
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    D_tot = args.sigma**2 + args.D_mut
    ref = mckean_vlasov_reference(a=args.a, c=args.c, D_tot=D_tot)

    cfg_kwargs = dict(
        N=args.N,
        a=args.a,
        sigma=args.sigma,
        D_mut=args.D_mut,
        dt=args.dt,
        init_spread=args.init_spread,
        init_mode=args.init_mode,
        tamed=True,
    )

    c_map: Dict[int, float] = {}
    hit_bound_map: Dict[int, bool] = {}
    for p in p_values:
        c_star, hit_bound = calibrate_c(
            p=p,
            mode=args.calibrate,
            fixed_c=args.c,
            target_div=args.target_div,
            reps=5,
            **cfg_kwargs,
        )
        c_map[p] = c_star
        hit_bound_map[p] = hit_bound

    collapse_any_rows: List[TrialResult] = []
    collapse_all_rows: List[TrialResult] = []
    locked_rows: List[TrialResult] = []
    repair_rows: List[RepairResult] = []

    any_summaries: List[SurvivalSummary] = []
    all_summaries: List[SurvivalSummary] = []
    locked_summaries: List[SurvivalSummary] = []
    repair_summaries: List[RepairSummary] = []

    for p in p_values:
        c_p = c_map[p]
        sub_any = [
            run_collapse_trial(
                p=p, c=c_p, trial=tr, t_max=args.t_max_collapse,
                threshold=args.var_eps, collapse_mode="any", locked=False,
                seed=200000 + p * 1000 + tr, **cfg_kwargs,
            )
            for tr in range(args.n_trials)
        ]
        sub_all = [
            run_collapse_trial(
                p=p, c=c_p, trial=tr, t_max=args.t_max_collapse,
                threshold=args.var_eps, collapse_mode="all", locked=False,
                seed=200000 + p * 1000 + tr, **cfg_kwargs,
            )
            for tr in range(args.n_trials)
        ]
        sub_lock = [
            run_collapse_trial(
                p=p, c=c_p, trial=tr, t_max=args.t_max_collapse,
                threshold=args.var_eps, collapse_mode="any", locked=True,
                seed=200000 + p * 1000 + tr, **cfg_kwargs,
            )
            for tr in range(args.n_trials)
        ]
        sub_rep = [
            run_repair_trial(
                p=p, c=c_p, trial=tr, t_max=args.t_max_repair,
                repair_threshold=args.repair_thresh,
                repair_thresh_mode=args.repair_thresh_mode,
                repair_strength=args.repair_strength,
                collapse_threshold=1e-8,
                locked=False,
                seed=300000 + p * 1000 + tr, **cfg_kwargs,
            )
            for tr in range(args.n_trials)
        ]

        collapse_any_rows.extend(sub_any)
        collapse_all_rows.extend(sub_all)
        locked_rows.extend(sub_lock)
        repair_rows.extend(sub_rep)

        any_summaries.append(summarize_survival(sub_any, args.t_max_collapse, args.n_boot, seed=10 + p))
        all_summaries.append(summarize_survival(sub_all, args.t_max_collapse, args.n_boot, seed=20 + p))
        locked_summaries.append(summarize_survival(sub_lock, args.t_max_collapse, args.n_boot, seed=30 + p))
        repair_summaries.append(summarize_repair(sub_rep, args.n_boot, seed=40 + p))

    legacy_diag = legacy_draft_diagnostic(p_values, c_legacy=0.8, collapse_eps=1e-4, t_max=40.0, reps=5)

    # Save CSV artifacts in output_dir
    write_csv(out_dir / "collapse_any.csv", collapse_any_rows)
    write_csv(out_dir / "collapse_all.csv", collapse_all_rows)
    write_csv(out_dir / "collapse_locked.csv", locked_rows)
    write_csv(out_dir / "repair_costs.csv", repair_rows)

    if args.plot:
        make_plot(
            out_dir / "saddle_index_results.png",
            any_summaries,
            all_summaries,
            locked_summaries,
            repair_summaries,
        )

    elapsed = round(time.time() - t_start, 2)
    summary: Dict[str, object] = {
        "status": "PROPOSED",
        "agent": "Perplexity (task thread)",
        "model_self_report": "Gemini Helium",
        "runtime": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "elapsed_seconds": elapsed,
        },
        "parameters": {
            "p_values": p_values,
            "N": args.N,
            "a": args.a,
            "c": args.c,
            "sigma": args.sigma,
            "D_mut": args.D_mut,
            "D_tot": D_tot,
            "dt": args.dt,
            "init_spread": args.init_spread,
            "init_mode": args.init_mode,
            "calibrate": args.calibrate,
            "target_div": args.target_div,
            "var_eps": args.var_eps,
            "t_max_collapse": args.t_max_collapse,
            "repair_thresh": args.repair_thresh,
            "repair_thresh_mode": args.repair_thresh_mode,
            "repair_strength": args.repair_strength,
            "t_max_repair": args.t_max_repair,
            "n_trials": args.n_trials,
            "n_boot": args.n_boot,
            "integrator": "tamed_euler_maruyama",
        },
        "c_by_p": {str(p): c_map[p] for p in p_values},
        "calibration_hit_bound": {str(p): hit_bound_map[p] for p in p_values},
        "mckean_vlasov_reference": asdict(ref),
        "collapse_any": [asdict(s) for s in any_summaries],
        "collapse_all": [asdict(s) for s in all_summaries],
        "collapse_locked_control": [asdict(s) for s in locked_summaries],
        "repair_summary": [asdict(s) for s in repair_summaries],
        "legacy_draft_diagnostic": legacy_diag,
        "scope_note": (
            "Active dimensions are uncoupled in the drift (only optional repair "
            "couples them via a global variance check). Thus any-dim collapse "
            "follows min-of-p order statistics and all-dim collapse follows "
            "max-of-p order statistics, NOT a coupled exp(-(p/2) log lambda_+) "
            "Kramers prefactor."
        ),
    }

    summary_path = Path(args.summary_json) if args.summary_json else out_dir / "results_summary.json"
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(f"c_crit (McKean-Vlasov, N->inf) = {ref.c_crit:.5f}  "
          f"(at c={args.c}, diverse_stable={ref.diverse_state_stable}, "
          f"DeltaV_1={ref.single_agent_barrier:.4f}, var_pol={ref.var_polarized:.4f})")
    print(f"Elapsed: {elapsed:.2f}s | Summary: {summary_path}")
    for tag, slist in [
        ("ANY", any_summaries),
        ("ALL", all_summaries),
        ("LOCKED", locked_summaries),
    ]:
        print(f"\n--- Collapse ({tag}) ---")
        for s in slist:
            med_s = "None" if s.km_median is None else f"{s.km_median:.1f}"
            print(
                f"p={s.p} c={s.c:.3f}: collapsed={s.n_collapsed}/{s.n} "
                f"({s.frac_collapsed:.2f}), KM_med={med_s}, "
                f"RMST={s.rmst:.1f} [{s.rmst_ci_lo:.1f}, {s.rmst_ci_hi:.1f}]"
            )
    print("\n--- Repair ---")
    for s in repair_summaries:
        print(
            f"p={s.p} c={s.c:.3f}: events={s.mean_events:.2f} "
            f"[{s.events_ci_lo:.2f}, {s.events_ci_hi:.2f}], "
            f"total_cost={s.mean_total_cost:.1f} "
            f"[{s.total_cost_ci_lo:.1f}, {s.total_cost_ci_hi:.1f}], "
            f"cost/p={s.mean_cost_per_dim:.1f} "
            f"[{s.cost_per_dim_ci_lo:.1f}, {s.cost_per_dim_ci_hi:.1f}]"
        )
    return summary


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Saddle-index diversity experiment (PROPOSED)")
    p.add_argument("--self-test", action="store_true", help="Run invariant/falsification tests and exit")
    p.add_argument("--p-values", default="1,2,3,4")
    p.add_argument("--N", type=int, default=200)
    p.add_argument("--a", type=float, default=1.0)
    p.add_argument("--c", type=float, default=0.25)
    p.add_argument("--sigma", type=float, default=0.15)
    p.add_argument("--D-mut", dest="D_mut", type=float, default=0.02)
    p.add_argument("--dt", type=float, default=0.01)
    p.add_argument("--init-spread", type=float, default=3.0)
    p.add_argument("--init-mode", choices=["gaussian", "bimodal_sym"], default="gaussian")
    p.add_argument(
        "--calibrate",
        choices=["fixed", "per_dim_diversity", "total_diversity"],
        default="fixed",
    )
    p.add_argument("--target-div", type=float, default=0.5)
    p.add_argument("--var-eps", type=float, default=0.10)
    p.add_argument("--t-max-collapse", type=float, default=150.0)
    p.add_argument("--repair-thresh", type=float, default=0.25)
    p.add_argument("--repair-thresh-mode", choices=["per_dim", "sum"], default="per_dim")
    p.add_argument("--repair-strength", type=float, default=0.3)
    p.add_argument("--t-max-repair", type=float, default=100.0)
    p.add_argument("--n-trials", type=int, default=30)
    p.add_argument("--n-boot", type=int, default=1000)
    p.add_argument("--output-dir", default="output")
    p.add_argument("--summary-json", default="")
    p.add_argument("--plot", action="store_true")
    return p


def main() -> None:
    args = build_parser().parse_args()
    if args.self_test:
        run_self_tests()
        return
    run_experiment(args)


if __name__ == "__main__":
    main()
