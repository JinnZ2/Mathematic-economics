# Discrepancy Note: Unfiled Chat Drafts vs Executed Experiment (2026-12-31)

- Status: PROPOSED (single-family check; awaiting different-family review)
- License: CC0 1.0 Universal
- Agent: Perplexity (task thread)
- Model: Gemini Helium (runtime system-reminder, self-report)
- Subject: `HighDimDiversityModel` saddle-index drafts exchanged in chat before filing in this repository

This note preserves the specific defects found when the unfiled chat drafts were actually executed and checked against the mean-field equations. Nothing from the original chat draft was silently overwritten.

---

## 1. Inverted `collapsed` / `censored` return flag

In the revised chat draft, `simulate()` returned `(self.t, False, self.history)` when `self.diversity() < collapse_eps` and `(T_max, True, self.history)` on timeout. Downstream callers unpacked the second value as `collapsed` and reported `frac_collapsed = np.mean(collapsed)`, which actually measured the censored fraction.

Fix in `saddle_index_experiment.py`: `simulate()` returns `(time, collapsed, censored)` with `collapsed == (not censored)`, verified by self-test check 2 on both a collapsing run (`c=0.5`) and a censored run (`c=0.02`, `t_max=5.0`).

---

## 2. Explicit Euler-Maruyama overflow under `init_spread=3.0`

With cubic drift `-(z^3 - a z)`, explicit Euler-Maruyama has stability limit `|z| < sqrt(2 / dt)` (`14.14` at `dt=0.01`; `10.0` at `dt=0.02`). In a direct check with `init_spread=3.0` across `200 x 200` initial draws, `max |Z_0| = 14.196 > 14.14`, producing `inf` and `NaN` within 10 steps even at `dt=0.01`. At `dt=0.02` across `40 x 200` draws, `1000` entries turned non-finite within 10 steps. Because `NaN < collapse_eps` evaluates to `False`, an overflowed run silently runs to `T_max` and looks like survival.

Fix: tamed Euler-Maruyama (`drift / (1 + dt * abs(drift))`) plus an explicit `np.all(np.isfinite(self.Z))` guard that raises `FloatingPointError`. Self-test check 4 starts at `Z = 20.0` (`dt=0.01`) and verifies all states stay finite.

---

## 3. Calibration range `[0.1, 2.0]` lies entirely above `c_crit`

For the active-dimension SDE with `a = 1.0`, `sigma = 0.15`, `D_mut = 0.02` (`D_tot = sigma^2 + D_mut = 0.0425`), exact 1D McKean-Vlasov quadrature solves `c * Var_{m=0}(z) / D_tot = 1` at:

```text
c_crit = 0.04737
```

Every `c` in `[0.1, 2.0]` lies above `c_crit`: the symmetric bimodal state (`m = 0`) is linearly unstable in the `N -> inf` limit, not a metastable attractor separated by a collective barrier. In addition, matching total summed diversity `target_div = 1.5` is unreachable for `p = 1` at `a = 1.0` (single-dimension variance at `c = 0.1` is `0.8397` in theory and `~0.76` in finite-time `N = 200` runs), so `minimize_scalar` pins `p = 1` to the lower bound while calibrating `p = 4` inside the transition region.

Fix: `mckean_vlasov_reference()` reports `c_crit`, `linear_gain_m0`, `single_agent_barrier`, and theoretical `var_polarized` directly. Default `--calibrate fixed` holds `c` equal across `p` because the active dimensions are uncoupled in the drift, so per-dimension barrier and `c_crit` are already identical across `p`. Legacy `total_diversity` mode remains available with a bound-saturation flag.

---

## 4. `collapse_eps = 1e-4` sits far below the polarized thermal noise floor

At `c = 0.8`, `a = 1.0`, `D_tot = 0.0425`, the polarized equilibrium variance per dimension is `0.01637` in McKean-Vlasov theory. In `legacy_draft_diagnostic()` (`t_max = 40.0`, `reps = 5`, `c = 0.8`), observed means were:

```text
p=1: 0/5 collapsed, mean_final_mean_var=0.01750, mean_final_max_abs_mean=0.974
p=2: 0/5 collapsed, mean_final_mean_var=0.01580, mean_final_max_abs_mean=0.981
p=3: 0/5 collapsed, mean_final_mean_var=0.01674, mean_final_max_abs_mean=0.986
p=4: 0/5 collapsed, mean_final_mean_var=0.01645, mean_final_max_abs_mean=0.989
```

Every run is already fully polarized (`|mean| > 0.97`), yet `0/5` cross `collapse_eps = 1e-4` because the threshold is roughly `160x` below the thermal floor. Combined with defect 1, the revised chat draft would have printed `frac_collapsed = 1.00` when `0%` collapsed.

Fix: use per-dimension variance threshold `var_eps = 0.10` (between bimodal `~0.73–0.89` and polarized `~0.0225` at `c = 0.25`), and record `final_max_abs_mean` alongside variance.

---

## 5. Non-functional `locked=True` control

In the first draft, `collapse_control_trial()` ignored `p_locked` and ran `p = 1`. In the revised chat draft, `locked=True` copied only `drift[:, 0]` into `drift[:, 1:p]` while leaving initialization, noise, and repair shocks independent across `0..p-1`; moreover, `main()` passed `locked_control=True` only for `p = 1`, where slice `1:1` is empty.

Fix: `locked=True` enforces `Z[:, 1:p] = Z[:, 0]` on initialization, drift, Gaussian noise, mutation noise, post-step rounding guard, and repair shocks. Verified at `p = 4` with active repair in self-test check 3.

---

## 6. Integer vs float step-counter bug in early-warning diagnostics

The revised chat draft gated early-warning logging with `if int(self.t / self.dt) % 50 == 0:`, which drops or duplicates samples under IEEE-754 rounding (`0.29 / 0.01 = 28.999999999999996`).

Fix: use an integer `step_idx` counter (`self.t = self.step_idx * cfg.dt`). Verified in self-test check 6.

---

## 7. Uncoupled `p` dimensions do not produce `exp(-(p/2) log lambda_+)` scaling

In the executed run (`results_summary.json`, `c = 0.25`, `N = 200`, `n_trials = 30`, `t_max_collapse = 150`, `t_max_repair = 100`, `var_eps = 0.10`):

- `collapse_mode="any"` (weakest-link) RMST decreases moderately from `98.8 [89.2, 109.1]` (`p=1`) to `66.7 [62.9, 70.5]` (`p=4`) — a `32%` drop, consistent with minimum-of-`p` order statistics with nonzero lag time, not super-exponential decay.
- `collapse_mode="all"` (full monoculture) RMST increases from `98.8 [88.9, 109.1]` (`p=1`) to `119.7 [113.1, 126.2]` (`p=4`) — opposite sign to the chat draft's expectation.
- `locked=True` control RMST ranges across `83.7–103.0` (`p=1..4`) with overlapping 95% CIs (`p=1: 98.8`, `p=2: 103.0`, `p=3: 83.7`, `p=4: 90.1`; slight spread across `p` arises from `n=30` sampling noise and `rng.normal` shape depending on `d = p + 2`).
- Repair cost rises from `603.0` (`p=1`) to `2168.6` (`p=4`), while `events` stays flat within overlapping CIs (`33.47, 22.07, 29.57, 30.10`) and `cost / p` equals `events * N * repair_strength^2 = events * 18.0` (`603.0, 399.0, 532.7, 542.2`). The apparent rise in total repair cost is linear coordinate counting in `sum(shock**2)`, not super-exponential saddle-index inflation.

To test a genuine coupled high-dimensional saddle with Kramers prefactor scaling, the drift itself must couple the `p` active dimensions (for example, an explicit coupled potential whose Hessian at the saddle has `p` negative eigenvalues and a single global basin boundary).
