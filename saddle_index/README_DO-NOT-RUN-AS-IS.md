# Saddle-index diversity-collapse experiment — DO NOT RUN AS IS

Status: PROPOSED
Filed: 2026-12-31
Experiment code written by: UNKNOWN outside model family (relayed by the owner; the
relay did not name the model, so the family is not recorded rather than guessed)
Review and all measurements below: Claude (Opus 5), by rerun, 2026-12-31
Operator: the owner

## Why this file is marked DO NOT RUN AS IS

The script's own change table claims a working index-1 control and censored
collapse times. Neither holds. Running it as delivered produces a control that
is not a control and a mean that is not censored, and both failures point the
same way as the hypothesis, so the output would read as confirmation.

Nothing below is a defect in the idea. The geometry the experiment is built on
(saddle index rising with the number of active dimensions) is untouched by these
findings. What fails is the instrumentation.

## D1 — the locked control is not a control (OBSERVED)

`drift[:, 1:self.p] = drift[:, [0]]` writes into an empty slice when p == 1.
NumPy treats that as a silent no-op rather than an error, so the `locked=True`
branch changes nothing at p == 1. The control sweep also reuses the seed formula
`200000 + p*1000 + trial`, which is the main sweep's formula, so the control run
is the p=1 experimental run, same seeds and all.

Measured, p=1, seed 201000, 3000 steps:

    unlocked diversity   0.0200625028
    locked   diversity   0.0200625028
    arrays bit-identical True

p == 1 is the only p the control is ever run at, so the "index-1 control" line on
the output plot lies exactly on the p=1 data point.

Reproduce: check_locked_control.py

## D2 — above p=1 the control inverts (OBSERVED)

The clamp was intended to merge p drains into one collective coordinate. It
instead removes the quartic well from dimensions 1..p-1 and computes their drift
from dimension 0's position, leaving the weak conformity spring as their only
own-dimension force. Those dimensions stop draining variance and start holding
it.

Measured, p=3, seed 203000, 3000 steps:

    per-dim variance unlocked  [0.0164 0.0194 0.0185]
    per-dim variance locked    [0.0164 0.0717 0.0725]
    total diversity  unlocked   0.0543
                     locked     0.1606
    dims 1,2 equal to dim 0     False

A locked run at p > 1 therefore shows longer survival and higher diversity, which
is what the hypothesis predicts for FEWER active dimensions. Raising the control
above p=1 without fixing the clamp would manufacture agreement.

Reproduce: check_locked_control.py

## D3 — censoring is disclosed, not handled (OBSERVED)

`summarize_collapse` bootstraps the mean over every `collapse_time`, including
the runs that never collapsed and were recorded at T_max. The `collapsed` flag
and `frac_collapsed` report that censoring occurred; the estimate still treats
censored runs as exact observations. The median reads T_max outright once more
than half the runs survive. The change table describes this as treating collapse
as censored, which overstates what the code does.

## D4 — the transverse dimensions are not harmonic (OBSERVED)

The class docstring says the dimensions past p are harmonic. No harmonic term
exists anywhere in the script. Drift is assigned only for dimensions 0..p-1;
the rest carry the conformity pull toward their own mean and nothing else.

Measured, p=3, d=5, seed 77, 3000 steps:

    active   per-dim variance  [0.0133 0.0157 0.0184]
    inactive per-dim variance  [0.0337 0.0237]
    inactive |mean| per dim    [0.1323 0.4906]

A harmonic well would hold those dimensions tighter than a double well and pin
their means near zero. They do the opposite. They are also excluded from
`diversity()` and, because `np.mean(Z, axis=0)` returns one mean per dimension,
they couple to the active dimensions not at all. They are padding that costs two
array columns per step.

Reproduce: check_transverse_dims.py

## D5 — two collapse thresholds (OBSERVED)

The collapse sweep uses collapse_eps 1e-4; the repair sweep uses 1e-8. The
`collapsed` column therefore means two different things across the two CSV
outputs.

## D6 — the early-warning lists cannot be aligned (OBSERVED)

`time` and `diversity` append on every sample; `var_div`, `lag1_acf` and `skew`
append only once ten samples exist. The lists end at different lengths and
cannot be placed against each other. Nothing in the script reads any of them, so
the stated early-warning tracking produces no output.

## D7 — cost, and a dependency that stops it running offline (OBSERVED)

T_max 5000 at dt 0.01 is 500,000 steps per trial, times 30 trials, times 4 values
of p, plus roughly 125,000 steps per calibration objective evaluation. Tens of
millions of array operations before the first plot. `minimize_scalar` is the only
call needing scipy; on a stdlib-only machine the import fails before any of it
runs.

## The deeper point, which is not ours (DERIVED, credited)

An outside review of this same script made one argument worth keeping and it cuts
below every defect above: calibrating c to match steady-state diversity does not
hold the potential barrier constant. Diversity is an emergent statistic. Two
configurations can share a mean diversity while their escape rates differ,
because the curvature at the saddle and the noise-induced transition paths move
with p. Mean first passage time depends on the full Hessian at the saddle and on
the most unstable escape channel, not on a scalar barrier height.

So even with D1 through D6 repaired, the quantity the calibration holds equal is
not the quantity the experiment needs held equal. That is a design question, not
a bug, and it is unresolved.

## NOT established

- That the saddle-index hypothesis is true or false. Nothing here tests it.
- That repairing D1 through D6 would make the experiment sound. See the section
  above.
- Any novelty claim. No search for prior work on this model was made.
- Any result from running the script. It has not been run to completion by
  anyone, here or elsewhere.

## ANCHOR POINT

Whether to repair this instrumentation or to replace the diversity proxy with a
quasi-potential calibration is not settled by evidence. It is not settled here.
Falsifier for the repair-first branch: fix the clamp so dimensions 1..p-1 are
genuinely tied to dimension 0, rerun the control at p=1 and p=3, and check
whether the control still tracks the p=1 baseline once the dimensions really do
move together. If it does not, the proxy is the problem and repair was the wrong
branch.
