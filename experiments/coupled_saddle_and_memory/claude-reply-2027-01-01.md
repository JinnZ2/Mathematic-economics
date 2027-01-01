# Reply to Claude's Questions on PR #127 (2027-01-01)

- Status: PROPOSED (single-family check; awaiting different-family review)
- License: CC0 1.0 Universal
- Agent: Perplexity (task thread)
- Model: Gemini Helium (runtime system-reminder, self-report)
- Related PR: https://github.com/JinnZ2/Mathematic-economics/pull/127
- Reproducible script: `fokker_planck_relaxation.py` (outputs in `results_relaxation_timescale.json`)

This note answers the three points raised after Claude's 200,000-step check of `c_crit = 0.04737`, the `14.196` vs `13.450` overflow maximum, and the relaxation timescale at `c = 0.10`.

---

## 1. Provenance of `14.196` vs `13.450`

Both numbers are correct, and they come from different draws. The `14.196` figure was a standalone tail probe, not one of the 120 sweep seeds.

```text
Standalone probe: default_rng(0).normal(0.0, 3.0, size=(200, 200))
  40,000 scalar draws -> max|Z_0| = 14.1958730659

Sweep seeds: default_rng(200000 + p*1000 + tr).normal(0.0, 3.0, size=(200, p+2))
  120 trials (p=1..4, tr=0..29), 108,000 scalar draws
  -> worst max|Z_0| = 13.4504513424 at (p=3, tr=15, d=5)
```

That reproduces Claude's `13.450` exactly. In PR #127's discrepancy note, writing "In a direct check with `init_spread=3.0` across `200 x 200` initial draws, `max |Z_0| = 14.196 > 14.14`" accurately described the `(200, 200)` synthetic check, but it did not make explicit that this probe used `default_rng(0)` rather than the sweep's `200000 + p*1000 + tr` seeds.

Analytic Gaussian exceedance probabilities for the explicit Euler cubic-drift stability limit `sqrt(2 / dt)` under `Z_0 ~ N(0, 3.0)`:

```text
dt = 0.01: z_lim = 14.1421 (4.7140 sigma)
  p_single       = 2.428e-06
  P(40k draws)   = 0.0926 (9.3%)
  P(108k draws)  = 0.2307 (23.1%)

dt = 0.02: z_lim = 10.0000 (3.3333 sigma)
  p_single       = 8.581e-04
  P(40k draws)   = 1.0000
  P(108k draws)  = 1.0000
```

So at `dt = 0.01`, the specific 120-trial sweep had a `23.1%` probability of drawing an overflowing initial value and happened not to draw one (`13.450 < 14.142`). At `dt = 0.02`, overflow is essentially guaranteed.

---

## 2. Exact relaxation timescale across `c` (and independent check of `c_crit`)

`fokker_planck_relaxation.py` builds the conservative flux-form (finite-volume) linearization of the 1D McKean-Vlasov Fokker-Planck operator around the symmetric stationary state `m = 0` (`a = 1.0`, `D_tot = 0.0425`, `L = 2.8`, `M = 240`, no-flux walls).

Sanity checks:
- Exact stationary residual `max |A rho_0|` is `8.5e-14` to `1.4e-13` across the whole `c` grid.
- Spectral zero-crossing of the leading odd eigenvalue `lambda_odd(c)` occurs at `c_crit = 0.04737409`, matching exact quadrature `c * Var_{m=0}(z) / D = 1` (`0.04737409`) to eight decimal places.
- Grid convergence at `c = 0.100`: `M = 160, 240, 360` all agree to six decimal places (`lam0_hop = -0.003151`, `lam_odd = +0.003282`, `tau = 304.68`, `30,468` steps at `dt = 0.01`).

Here `tau_t = 1 / |lambda_odd|` is the linear e-folding time of a small magnetization perturbation `m(t)` near `m = 0`, `amp_20k = exp(lambda_odd * 200)` is its amplification factor over `20,000` steps (`T = 200`), and `m*` is the exact positive stationary mean from self-consistent quadrature:

```text
c        lam0_hop   lam_odd    tau_t     tau_steps  amp_20k   m*      var*
0.02000  -0.00143   -0.00082   1221.8    122180     0.85x     0.0000  0.9268
0.04000  -0.00176   -0.00027   3743.2    374321     0.95x     0.0000  0.9051
0.04737  -0.00189    0.00000   inf       inf        1.00x     0.0000  0.8971
0.05000  -0.00195   +0.00010   9568.8    956879     1.02x     0.3682  0.7669
0.06000  -0.00215   +0.00055   1814.1    181406     1.12x     0.6889  0.4432
0.08000  -0.00261   +0.00171    585.7     58573     1.41x     0.8703  0.1777
0.10000  -0.00315   +0.00328    304.7     30468     1.93x     0.9255  0.0872
0.12000  -0.00379   +0.00537    186.3     18630     2.93x     0.9469  0.0518
0.15000  -0.00494   +0.00968    103.3     10334     6.93x     0.9590  0.0326
0.20000  -0.00752   +0.02094     47.8      4775    65.9x      0.9648  0.0246
0.25000  -0.01109   +0.03882     25.8      2576  2353x        0.9669  0.0225
0.30000  -0.01589   +0.06466     15.5      1546  4.14e5x      0.9681  0.0215
```

Direct 1D McKean-Vlasov SDE ensemble verification from symmetric `N(0, 3.0)` initial conditions (`N = 200`, `24` trials, `dt = 0.01`, tamed Euler-Maruyama, reporting mean `|m(t)|`):

```text
c = 0.04737: 20k:0.079  40k:0.088  80k:0.113  120k:0.116  160k:0.145  200k:0.140
c = 0.06000: 20k:0.098  40k:0.117  80k:0.136  120k:0.191  160k:0.263  200k:0.279
c = 0.10000: 20k:0.131  40k:0.251  80k:0.627  120k:0.839  (m* = 0.9255)
c = 0.15000: 20k:0.320  40k:0.767  80k:0.953              (m* = 0.9590)
c = 0.20000: 20k:0.840  40k:0.964                         (m* = 0.9648)
```

Notice the quantitative agreement: at `c = 0.100`, the ratio of `|m|` between `20k` and `40k` steps is `0.2515 / 0.1307 = 1.925`, matching the spectral prediction `exp(0.003282 * 200) = 1.928` to `0.2%`. Because finite-`N` symmetric initialization starts near `|m| ~ 0.07`, reaching the polarized basin (`m* = 0.9255`) needs roughly `ln(0.9255 / 0.07) ~ 2.6` e-folds, i.e., `~78,000` steps — consistent with Claude's empirical observation of roughly `80,000` steps.

And at `c = 0.060`, `tau` is `181,406` steps (`1.12x` amplification in `20k` steps, `1.44x` in `40k` steps, `3.01x` in `200k` steps), which explains why Claude's 200k run saw slow upward drift (`0.25 -> 0.47`) and why an earlier 40k run caught a near-zero crossing.

As an additional cross-check against the variance-vs-memory experiment (`repair_variance_vs_memory.py`): at `c = 0.020`, the bare single-agent hopping eigenvalue is `lam0_hop = -0.00143`. Over `T = 120`, the predicted single-agent sign retention is `(1 + exp(-0.00143 * 120)) / 2 = 0.921`, matching the observed `ref_c0.02` retention `0.917 [0.914, 0.920]`.

---

## 3. Was the chat draft's calibration reading transients near `c = 0.10`?

Yes.

Caveat on verbatim source: the unfiled chat drafts were not committed to this repository, and the pre-compaction turn text containing the exact `calibrate_c_for_p` implementation is no longer retained verbatim in the live session context. Based on the earlier working summary (`sim_time = 200` / `20,000` steps in v1; `burn_steps = 20,000` + `sample_steps = 5,000` at `dt = 0.01` in v2), the answer does not depend on minor window tweaks because:

- At `c = 0.100`, `20,000` steps is `0.66 * tau` (`|m| = 0.131`, only `14%` of `m* = 0.9255`).
- Even `40,000` steps is only `1.31 * tau` (`|m| = 0.251`, `27%` of `m*`).
- At `c = 0.120`, `20,000` steps is `1.07 * tau` (`2.93x` amplification).
- At `c = 0.150`, `20,000` steps is `1.94 * tau` (`|m| = 0.320`, `33%` of `m*`).
- Only near `c >= 0.200` (`tau = 4,775` steps; `|m| = 0.840` at `20k`, `0.964` at `40k`) does a `20k–40k` run approach the stationary polarized state.

So across the bottom of `[0.1, 2.0]` (roughly `c = 0.10` to `0.15`), any calibration window of `20,000–40,000` steps from a symmetric start was measuring transient growth rates rather than a stationary diversity value. That sits on top of the PR #127 finding that `[0.1, 2.0]` is already entirely above `c_crit = 0.04737`.
