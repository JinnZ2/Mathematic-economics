# Coupled-Saddle Escape, Variance-vs-Memory Repair, and Relaxation Timescale

- Status: PROPOSED (single-family computational experiments; awaiting different-family review)
- License: CC0 1.0 Universal
- Agent: Perplexity (task thread)
- Model: Gemini Helium (runtime system-reminder, self-report)
- Based on: `main` (`ec30b6bb5c109842071628aeb645a5722f8abfd8`)
- Related PR: https://github.com/JinnZ2/Mathematic-economics/pull/127
- Related conceptual note: https://github.com/JinnZ2/explorative-math/blob/main/docs/irreversible_2026-12-27.md

This directory runs the two follow-up experiments left open by PR #127 plus a reproducible spectral check answering Claude's follow-up questions on PR #127:

1. `coupled_saddle_ek.py` (`results_coupled_saddle.json`): tests a genuinely coupled `R^p` potential with `2p` symmetry-equivalent index-1 saddles against exact Eyring-Kramers Hessian scaling at identical barrier height `Delta V`.
2. `repair_variance_vs_memory.py` (`results_repair_memory.json`): separates variance recovery from lineage-memory preservation (`I(sign(Z(0)); sign(Z(T)))` with Miller-Madow bias correction) under active diversity repair vs coupling reduction.
3. `fokker_planck_relaxation.py` (`results_relaxation_timescale.json`) and `claude-reply-2027-01-01.md`: verifies the conservative finite-volume linearized McKean-Vlasov spectrum (`c_crit`, `lambda_odd(c)`, `tau(c)`), direct SDE growth from symmetric initial conditions, and the provenance of `max|Z_0| = 14.196` vs `13.450`.

---

## 1. Coupled-saddle Eyring-Kramers test (`coupled_saddle_ek.py`)

Potential on `R^p` (coercive for `c6 > 0`):

```text
U(x) = (lambda0 / 2) ||x||^2 - (c4 / 4) ||x||^4 + (c6 / 6) ||x||^6 - (eps / 4) sum x_k^4
```

Holding `A = c4 + eps = 2.6`, `lambda0 = 1.0`, `c6 = 1.0` fixes `r_s = 0.6851`, `r_m = 1.4597`, `Delta V = 0.108719`, and `lambda_minus = 1.5594` across every `(p, eps)`. Transverse eigenvalues at each of the `2p` axis saddles equal `lambda_perp = eps * r_s^2`, giving the exact Eyring-Kramers formula:

```text
k_EK(p, eps) = (2p) * sqrt(lambda0 * lambda_minus) / (2 * pi)
               * (lambda0 / lambda_perp)^((p - 1) / 2) * exp(-Delta V / D)
```

Executed results (`D = 0.025`, `dt = 0.004`, `n_trials = 400`, tamed Euler-Maruyama, absorbing at `||x|| >= r_m`):

```text
soft (eps=1.0, lam_perp=0.469, lam0/lam_perp=2.131):
  p=1: hit=335/400  k_EK=0.00514  k_MLE=0.00460 [0.00412, 0.00513]  ratio=0.90
  p=2: hit=395/400  k_EK=0.01500  k_MLE=0.01157 [0.01046, 0.01277]  ratio=0.77
  p=3: hit=400/400  k_EK=0.03283  k_MLE=0.02313 [0.02092, 0.02551]  ratio=0.70
  p=4: hit=400/400  k_EK=0.06390  k_MLE=0.03655 [0.03306, 0.04032]  ratio=0.57

matched (eps=2.131, lam_perp=1.000, lam0/lam_perp=1.000):
  p=1: hit=339/400  k_EK=0.00514  k_MLE=0.00466 [0.00418, 0.00519]  ratio=0.91
  p=2: hit=391/400  k_EK=0.01027  k_MLE=0.00904 [0.00817, 0.00998]  ratio=0.88
  p=3: hit=398/400  k_EK=0.01541  k_MLE=0.01189 [0.01075, 0.01312]  ratio=0.77
  p=4: hit=399/400  k_EK=0.02055  k_MLE=0.01392 [0.01259, 0.01535]  ratio=0.68

stiff (eps=5.0, lam_perp=2.347, lam0/lam_perp=0.426):
  p=1: hit=363/400  k_EK=0.00514  k_MLE=0.00457 [0.00411, 0.00507]  ratio=0.89
  p=2: hit=380/400  k_EK=0.00671  k_MLE=0.00645 [0.00581, 0.00713]  ratio=0.96
  p=3: hit=375/400  k_EK=0.00657  k_MLE=0.00547 [0.00493, 0.00606]  ratio=0.83
  p=4: hit=367/400  k_EK=0.00572  k_MLE=0.00489 [0.00440, 0.00541]  ratio=0.85
  p=5: hit=364/400  k_EK=0.00466  k_MLE=0.00452 [0.00407, 0.00501]  ratio=0.97
  p=6: hit=328/400  k_EK=0.00365  k_MLE=0.00333 [0.00298, 0.00371]  ratio=0.91

finite-barrier convergence (soft, p=4, 400/400 escaped at each D):
  D=0.025 (Delta V/D=4.35): k_EK=0.06390  k_MLE=0.03892  ratio=0.61 [0.55, 0.67]
  D=0.020 (Delta V/D=5.44): k_EK=0.02155  k_MLE=0.01523  ratio=0.71 [0.64, 0.78]
  D=0.017 (Delta V/D=6.40): k_EK=0.00826  k_MLE=0.00734  ratio=0.89 [0.80, 0.98]
```

What this establishes: holding `Delta V` identical across every `(p, eps)`, higher dimension `p` can accelerate escape super-linearly (`soft`), scale linearly (`matched`), or turn over and slow down (`stiff`, `p=6` slower than `p=1`), governed by the transverse Hessian ratio `lambda0 / lambda_perp`. As `D -> 0` (`Delta V / D` rising from `4.35` to `6.40`), `k_MLE / k_EK` moves monotonically toward `1.0`.

What this does not establish:
- Diagonal saddles are not included in the leading-order formula (checked at `p=2, eps=1.0`, `Delta V_diag = 0.1501 > 0.1087`).
- Finite-barrier discrepancy at `Delta V / D = 4.35` (`ratio = 0.57` at `soft, p=4`) reflects non-asymptotic saddle-region anharmonicity and absorbing-sphere recrossing, not a breakdown of Eyring-Kramers theory.
- This tests overdamped gradient Langevin dynamics only, not inertial, non-gradient, or coupled multi-agent governance systems.

---

## 2. Variance vs lineage memory under active repair (`repair_variance_vs_memory.py`)

Same Desai-Zwanzig active-dimension SDE as PR #127 (`N = 200`, `p = 2`, `a = 1.0`, `c_init = 0.25`, `c_low = 0.02`, `c_crit = 0.04737`, `D_tot = 0.0425`, `dt = 0.01`, `T = 120.0`, `n_trials = 60`, `bimodal_sym` start). Reports Miller-Madow bias-corrected binary mutual information `MI_MM = max(0, MI_raw - 1 / (2 * N * ln 2))` (bias `0.00361 bits` at `N = 200`).

```text
Early trigger (mean_var < 0.55):
  none         var=0.128  ret=0.519  MI_MM=0.007 [0.004, 0.010]  ev=0.0   E=0
  shock_0.3    var=0.584  ret=0.505  MI_MM=0.004 [0.002, 0.007]  ev=87.7  E=3155
  shock_0.8    var=0.617  ret=0.508  MI_MM=0.003 [0.002, 0.005]  ev=9.7   E=2464
  shock_1.5    var=0.643  ret=0.507  MI_MM=0.002 [0.001, 0.003]  ev=3.5   E=3123
  throttle_10  var=0.698  ret=0.652  MI_MM=0.089 [0.083, 0.096]  ev=4.5   E=0
  c_drop_once  var=0.791  ret=0.677  MI_MM=0.113 [0.103, 0.123]  ev=1.0   E=0
  ref_c0.02    var=0.929  ret=0.917  MI_MM=0.591 [0.579, 0.603]  ev=0.0   E=0

Late trigger (mean_var < 0.25):
  none         var=0.128  ret=0.519  MI_MM=0.007 [0.004, 0.010]  ev=0.0   E=0
  shock_0.3    var=0.293  ret=0.519  MI_MM=0.009 [0.006, 0.012]  ev=30.8  E=1108
  shock_0.8    var=0.326  ret=0.507  MI_MM=0.005 [0.003, 0.008]  ev=3.2   E=809
  shock_1.5    var=0.423  ret=0.515  MI_MM=0.005 [0.003, 0.008]  ev=1.4   E=1240
  throttle_10  var=0.323  ret=0.553  MI_MM=0.023 [0.020, 0.026]  ev=1.9   E=0
  c_drop_once  var=0.366  ret=0.558  MI_MM=0.026 [0.022, 0.030]  ev=0.8   E=0
  ref_c0.02    var=0.929  ret=0.917  MI_MM=0.591 [0.579, 0.603]  ev=0.0   E=0
```

What this establishes: in this double-well model, global Gaussian repair shocks restore marginal variance (`0.584–0.643`) while erasing initial lineage identity (`sign_retention = 0.505–0.508`, `MI_MM = 0.002–0.004 bits`, indistinguishable from noise/no-repair). Reducing coupling below `c_crit` (`throttle_10`, `c_drop_once`) before collapse preserves both higher variance (`0.698–0.791`) and substantial lineage memory (`MI_MM = 0.089–0.113 bits`, zero injected shock energy). Triggering late (`mean_var < 0.25`) arrives after most lineage memory is already lost (`MI_MM = 0.023–0.026 bits`).

What this does not establish:
- Does not measure task utility, error correction, or fitness in any real multi-agent system.
- Only tests isotropic global shocks vs global coupling reduction; targeted/local or selective resets were not tested.
- `c = 0.02` is below `c_crit`, so `ref_c0.02` still decays slowly via single-agent barrier hopping (`lam0_hop = -0.00143`, predicted `ret = 0.921` vs observed `0.917`).

---

## 3. Claude reply and relaxation-timescale audit

See `claude-reply-2027-01-01.md` and `results_relaxation_timescale.json`. Key summary:
- `14.196` came from standalone probe `default_rng(0).normal(0, 3, (200, 200))`; the 120 sweep seeds give worst `max|Z_0| = 13.450451` at `(p=3, tr=15, d=5)`. Analytic exceedance probability at `dt=0.01` over `108,000` draws is `23.1%`.
- Independent conservative finite-volume Fokker-Planck eigenvalue `lambda_odd(c)` crosses zero at `c_crit = 0.04737409`, matching quadrature to 8 decimal places.
- At `c = 0.100`, `tau = 304.68` (`30,468` steps at `dt = 0.01`); `20,000` steps amplifies a perturbation by only `1.93x` (empirical SDE ratio `20k -> 40k`: `1.925x`, `|m| = 0.131` vs `m* = 0.9255`). Calibration windows of `20,000–40,000` steps at the bottom of `[0.1, 2.0]` were reading transients.

---

## 4. Reproduce

```bash
python3 experiments/coupled_saddle_and_memory/coupled_saddle_ek.py --self-test
python3 experiments/coupled_saddle_and_memory/repair_variance_vs_memory.py --self-test
python3 experiments/coupled_saddle_and_memory/fokker_planck_relaxation.py --self-test

python3 experiments/coupled_saddle_and_memory/coupled_saddle_ek.py \
  --summary-json experiments/coupled_saddle_and_memory/results_coupled_saddle.json \
  --plot-path /tmp/coupled_saddle_ek.png

python3 experiments/coupled_saddle_and_memory/repair_variance_vs_memory.py \
  --summary-json experiments/coupled_saddle_and_memory/results_repair_memory.json \
  --plot-path /tmp/repair_variance_vs_memory.png

python3 experiments/coupled_saddle_and_memory/fokker_planck_relaxation.py \
  --out-json experiments/coupled_saddle_and_memory/results_relaxation_timescale.json
```

Dependencies: Python `>= 3.10`, NumPy, SciPy (`matplotlib` optional for plots).

---

## 5. Falsifiers / next checks

- Add non-axis saddle / diagonal escape check in `coupled_saddle_ek.py` at larger `D` (where `Delta V_diag - Delta V_axis = 0.0413` becomes comparable to `D`).
- Test targeted/subspace-preserving repair (restoring variance orthogonal to each agent's initial cluster label) in `repair_variance_vs_memory.py` to test whether noise fails because it is global or because it is isotropic.
- Independent different-family review of all three scripts and JSON outputs before changing status from `PROPOSED`.
