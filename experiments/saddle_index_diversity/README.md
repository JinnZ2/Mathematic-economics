# Saddle-Index Diversity Experiment

- Status: **PROPOSED** (single-family computational experiment; no independent different-family review yet)
- License: **CC0 1.0 Universal**
- Agent: Perplexity (task thread)
- Model: Gemini Helium (runtime system-reminder, self-report)
- Companion note: [discrepancy-note-2026-12-31.md](discrepancy-note-2026-12-31.md)
- Output record: [results_summary.json](results_summary.json)

This directory files the revised `HighDimDiversityModel` experiment in `JinnZ2/Mathematic-economics` outside the vendored subtrees (`core/`, `calibration/`, `physics_guard/`, `labor_thermodynamics/`) and outside stdlib-only `audit/`. It relates conceptually to [`audit/monoculture_collapse_predictor.py`](../../audit/monoculture_collapse_predictor.py) (which uses a 1D phenomenological Kramers barrier `D0 * diversity - k * consolidation * broadcast`), but tests an explicit `N`-agent, `p`-active-dimension Desai-Zwanzig mean-field SDE instead of an assumed barrier formula.

---

## Model

```text
dZ_{i,k} = [-(Z_{i,k}^3 - a Z_{i,k}) - c (Z_{i,k} - mean_k)] dt
           + sqrt(2 * sigma^2 * dt) dW_{i,k}
           + sqrt(2 * D_mut * dt) dW_mut_{i,k}       for k = 0 .. p-1

dZ_{i,k} = -c (Z_{i,k} - mean_k) dt
           + sqrt(2 * sigma^2 * dt) dW_{i,k}         for k = p .. d-1
```

Integrated with tamed Euler-Maruyama (`drift / (1 + dt * abs(drift))`) so tail draws from broad Gaussian initializations cannot overflow the cubic drift. Reference for tamed Euler stability: Hutzenthaler, Jentzen & Kloeden (2012).

Because the `p` active dimensions are uncoupled in the drift (coupled only when active repair inspects a global diversity statistic), this model tests **order-statistic fragility of `p` independent mean-field modes**, not a coupled `p`-index Kramers saddle.

---

## Verified run summary (`results_summary.json`)

Parameters: `p in {1,2,3,4}`, `N=200`, `a=1.0`, `c=0.25`, `sigma=0.15`, `D_mut=0.02` (`D_tot=0.0425`), `dt=0.01`, `init_spread=3.0`, `init_mode="gaussian"`, `calibrate="fixed"`, `var_eps=0.10`, `t_max_collapse=150.0`, `repair_thresh=0.25` (`per_dim`), `repair_strength=0.3`, `t_max_repair=100.0`, `n_trials=30`, `n_boot=1000`. Runtime: `436.82 s` (Python `3.14.8` / NumPy `2.6.0` as recorded in JSON).

Exact 1D McKean-Vlasov (`N -> inf`) reference:
- `c_crit = 0.04737` (supercritical pitchfork where `c * Var_{m=0}(z) / D_tot = 1`)
- At `c = 0.25`: `diverse_state_stable = False`, `single_agent_barrier = 0.1406`, `var_polarized = 0.0225`

Observed right-censored survival (RMST over `[0, 150]` with 95% bootstrap CI):
- `collapse_mode="any"` (first active dim drops below `0.10`):
  - `p=1`: `27/30` collapsed (`0.90`), KM median `97.5`, RMST `98.8 [89.2, 109.1]`
  - `p=2`: `30/30` collapsed (`1.00`), KM median `81.5`, RMST `81.2 [74.2, 87.1]`
  - `p=3`: `30/30` collapsed (`1.00`), KM median `70.8`, RMST `69.2 [64.4, 73.8]`
  - `p=4`: `30/30` collapsed (`1.00`), KM median `67.3`, RMST `66.7 [62.9, 70.5]`
- `collapse_mode="all"` (all active dims drop below `0.10`):
  - `p=1`: `27/30` collapsed (`0.90`), KM median `97.5`, RMST `98.8 [88.9, 109.1]`
  - `p=2`: `26/30` collapsed (`0.87`), KM median `124.0`, RMST `115.4 [105.6, 124.4]`
  - `p=3`: `25/30` collapsed (`0.83`), KM median `115.9`, RMST `114.2 [104.4, 123.3]`
  - `p=4`: `26/30` collapsed (`0.87`), KM median `120.7`, RMST `119.7 [113.1, 126.2]`
- `locked=True` control (all `p` active dims constrained to `Z[:, 0]`):
  - `p=1`: `27/30`, RMST `98.8 [89.8, 109.5]`
  - `p=2`: `27/30`, RMST `103.0 [92.4, 113.9]`
  - `p=3`: `28/30`, RMST `83.7 [74.2, 93.1]`
  - `p=4`: `29/30`, RMST `90.1 [82.2, 98.5]`

Observed active repair over `[0, 100]` (`repair_thresh=0.25` per-dim, expected `shock^2` per event = `N * p * repair_strength^2 = 18.0 * p`):
- `p=1`: events `33.47 [22.63, 43.94]`, total cost `603.0 [402.0, 811.8]`, `cost/p = 603.0 [408.4, 812.9]`
- `p=2`: events `22.07 [13.07, 32.34]`, total cost `798.1 [460.0, 1135.7]`, `cost/p = 399.0 [235.5, 574.8]`
- `p=3`: events `29.57 [23.03, 36.17]`, total cost `1598.2 [1245.9, 1964.5]`, `cost/p = 532.7 [411.7, 657.7]`
- `p=4`: events `30.10 [22.73, 37.57]`, total cost `2168.6 [1609.3, 2729.0]`, `cost/p = 542.2 [405.3, 674.8]`

---

## What this establishes and what it does NOT establish

Establishes (within this simulated SDE and parameter set):
1. In the uncoupled mean-field double-well model, raising `p` shortens time-to-first-dimension collapse (`any`: `-32%` RMST from `p=1` to `p=4`) and lengthens time-to-full-monoculture (`all`: `+21%` RMST from `p=1` to `p=4`).
2. Locking all `p` active coordinates together (`locked=True`) keeps survival near the `p=1` baseline (`83.7–103.0` RMST, overlapping CIs), separating dimensional multiplicity from coordinate count.
3. Under a per-dimension variance repair trigger, the growth in `sum(shock**2)` from `603` to `2169` is accounted for by `N * p * repair_strength^2` per shock, not by a rising trigger rate.
4. At `c = 0.8` and `collapse_eps = 1e-4`, `0/5` trajectories cross the threshold at any `p` because the polarized thermal variance floor is `~0.0164` per dimension.

Does NOT establish:
- Does not establish or refute coupled-saddle Kramers prefactor scaling `exp(-(p/2) log lambda_+)`, because the drift here is uncoupled across active dimensions.
- Does not test metastable barrier escape below `c_crit` (`c < 0.04737`), where finite-`N` escape times exceed practical `T_max` at `N = 200`.
- Does not establish empirical claims about biological, ecological, or institutional systems.
- Has no independent different-family review yet (`G11`).

## Falsifiers

- If repeating the uncoupled experiment with larger `n_trials` (`>= 200`) and identical RNG streams for `Z[:, 0]` across `p` yields `RMST(any)` decreasing exponentially in `p` or `events(p)` rising super-linearly with `p` under `repair_thresh_mode="per_dim"`, the order-statistic / linear-cost interpretation above is falsified.
- If `c_crit` computed via direct finite-`N` hysteresis disagrees materially from `0.04737` beyond finite-size scaling `O(N^{-1/2})`, the McKean-Vlasov reference solver has an error.

---

## How to run

Dependencies: `numpy`, `scipy` (and `matplotlib` only if `--plot` is passed).

```bash
python3 experiments/saddle_index_diversity/saddle_index_experiment.py --self-test

python3 experiments/saddle_index_diversity/saddle_index_experiment.py \
  --p-values 1,2,3,4 --n-trials 30 --t-max-collapse 150 --t-max-repair 100 \
  --output-dir output --summary-json output/results_summary.json --plot
```

Note on reproducibility: `locked=True` draws `(N, d)` normals with `d = p + 2`, so changing `p` alters the RNG stream shape even at fixed trial seed; compare `locked=True` vs `locked=False` at matched `p`, or increase `n_trials` for tighter cross-`p` locked-baseline CIs.
