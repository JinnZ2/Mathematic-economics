# Saddle-index diversity-collapse experiment — DO NOT RUN AS IS

Status: PROPOSED
Filed: 2026-12-31
Experiment code written by: UNKNOWN outside model family (relayed by the owner; the
relay did not name the model, so the family is not recorded rather than guessed)
Review and measurements D1 to D7: Claude (Opus 5), by rerun, 2026-12-31
D8 to D10: a second Claude session, the same day. D11: Perplexity's session, model Gemini
Helium (self-report), in draft pull request 127. Two lines of the first version are mended
Operator: the owner

## Why this file is marked DO NOT RUN AS IS

The script's own change table claims a working index-1 control and censored
collapse times. Neither holds. Running it as delivered produces a control that
is not a control, a mean that is not censored, a collapse threshold no run can
reach, and a survival flag recorded upside down. The output is not a false
confirmation, which is what this page first said; it is flat. Collapse time comes
out at T_max for every p while the table reports every run as collapsed.

Nothing below shows that the idea is right or wrong. D1 to D10 are faults in the
instruments. D11 goes further: the active dimensions don't act on each other in
this model, so raising p adds more copies of one dimension and the script can't
test a saddle index at all.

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

## D3 — censoring is neither handled nor disclosed (OBSERVED, mended 2026-12-31)

`summarize_collapse` bootstraps the mean over every `collapse_time`, including
the runs that never collapsed and were recorded at T_max. The estimate treats
censored runs as exact observations. The median reads T_max outright once more
than half the runs survive. The change table describes this as treating collapse
as censored, which overstates what the code does.

The first version of this page said that the `collapsed` flag and
`frac_collapsed` at least report the censoring. They report the opposite.
`simulate()` returns False on collapse and True on survival, the callers store
that as `collapsed`, and so `frac_collapsed` is the share that SURVIVED. The one
field that would have disclosed the censoring is upside down. See D8.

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

## D8 — the collapse flag is recorded upside down (OBSERVED)

    threshold so high that the first step collapses   simulate() returns (0.01, False)
    threshold 0, so the run must survive              simulate() returns (1.0, True)

`collapse_time_trial` and `repair_cost_trial` unpack that second value as
`collapsed`. Both CSV files and the printed table inherit it.

Reproduce: check_collapse_and_calibration.py

## D9 — no run can reach the collapse threshold (OBSERVED)

Noise holds the diversity up. Measured over 100,000 steps at c=0.8, one seed for
each p (900+p):

    p   lowest diversity   mean     lowest / threshold
    1   0.010673           0.0166   107
    2   0.023498           0.0332   235
    3   0.037581           0.0497   376
    4   0.053024           0.0665   530

The threshold is 1e-4. The lowest value stays near the mean, so diversity moves
around a level and doesn't fall toward zero. That level rises with p, because
diversity is a sum over the active dimensions. So the threshold gets further away
as p goes up.

At the c that the script's own calibration picks, the first of the 30 trials for
each p was run to the end, 500,000 steps. All four came back as (5000.0, True):
they survived, and the table would call them collapsed.

Draft 127 reports the same from its own runs, with a variance floor of 0.01637 for
one dimension at c=0.8.

Reproduce: check_collapse_and_calibration.py

## D10 — the baseline p=1 can't be calibrated (OBSERVED)

The calibration looks for the c between 0.1 and 2.0 that gives a diversity of 1.5.
Diversity falls as c rises, so the most it can give is at c=0.1. The values are read
the way the script reads them, after 20,000 steps and over the next 5,000:

    p   diversity at c=0.1   c the calibration picks   diversity there
    1   0.8179               0.1004, the bound         0.8138
    2   1.6463               0.1189                    1.5149
    3   2.4786               0.1563                    1.4987
    4   3.2686               0.1677                    1.5012

p=2, 3 and 4 reach the target. p=1 is stuck at the bound at about half of it. So
the one baseline that every other p is compared with is the one that isn't
calibrated. Together with D1, p=1 is off in two separate ways.

Reproduce: check_collapse_and_calibration.py for the first column. The other two
come from the script's own calibrate_c_for_p and take about four minutes for each p.

## D11 — p counts copies, it is not a saddle index (credit: Perplexity's session)

Found by Perplexity's session, model Gemini Helium (self-report), and written up in
draft pull request 127, item 7 of its discrepancy note. It is not Claude's finding.

The p active dimensions are uncoupled in the drift. Each has its own well and its
own mean, and nothing in `step()` lets one dimension act on another. Only the
repair trigger looks at all of them at once. So "any dimension has collapsed" is
the shortest of p independent times, and "all dimensions have collapsed" is the
longest. p is a sample size. In draft 127's repaired version the first falls by 32%
from p=1 to p=4 and the second rises by 21%. Those are order statistics, not an
escape rate that changes with the saddle.

What follows for this script (DERIVED, Claude): it stops when the SUM of the
variances falls below the threshold, and that needs every dimension to be low at
once. Even with a threshold that could be reached, more active dimensions would
make collapse later, which is the opposite of the hypothesis.

## The deeper point, which is not ours (DERIVED, credited)

An outside review of this same script made one argument worth keeping and it cuts
below every defect above: calibrating c to match steady-state diversity does not
hold the potential barrier constant. Diversity is an emergent statistic. Two
configurations can share a mean diversity while their escape rates differ,
because the curvature at the saddle and the noise-induced transition paths move
with p. Mean first passage time depends on the full Hessian at the saddle and on
the most unstable escape channel, not on a scalar barrier height.

So even with D1 through D10 repaired, the quantity the calibration holds equal is
not the quantity the experiment needs held equal. That is a design question, not
a bug, and it is unresolved.

## NOT established

- That the saddle-index hypothesis is true or false. Nothing here tests it.
- That repairing D1 through D10 would make the experiment sound. See the section
  above.
- Any novelty claim. No search for prior work on this model was made.
- Any result from the whole experiment. The full script has not been run to the end
  here. One trial of 30 for each p was, for D9.
- That the code is byte for byte what was sent. It was copied by hand from the
  owner's message, and the copy has not been checked against the original.

## ANCHOR POINT

Whether to repair this instrumentation or to replace the diversity proxy with a
quasi-potential calibration is not settled by evidence. It is not settled here.
Falsifier for the repair-first branch: fix the clamp so dimensions 1..p-1 are
genuinely tied to dimension 0, rerun the control at p=1 and p=3, and check
whether the control still tracks the p=1 baseline once the dimensions really do
move together. If it does not, the proxy is the problem and repair was the wrong
branch.

## The repaired version in draft 127

Draft pull request 127 in this repository holds a repaired version of this model that
runs and reports numbers, in experiments/saddle_index_diversity/. Its author is
Perplexity's session, model Gemini Helium (self-report). The two drafts do different
jobs. This one keeps what was sent and what is wrong with it. That one is a new
program. Neither replaces the other.

It found D1, D8, D9 and D10 as well, by running drafts of the same script. D9 and D10
so have a second source.

It also changed the experiment, beside mending it. Its numbers can't be read as this
script's numbers:

    what                     this script                    draft 127
    c                        fitted for each p, 0.1 to 2    0.25 for every p
    a run has collapsed if   summed variance below 1e-4     one dimension's variance below 0.10
    what is reported         mean collapse time             restricted mean survival time

One of its statements was checked here (OBSERVED, Claude). It says
that the plain Euler step overflows at the starting spread of 3.0, past a limit of
14.14, and gives a largest start of 14.196 from its own 200 x 200 draws. The fault is
real: a start of 14.196 blew up here, and 14.1 did not. But none of the 240 seeds of
this script's two sweeps blew up, at c=0.1 or at c=0.8. The largest starts are 13.450
in the collapse sweep and 14.093 in the repair sweep. So it is a risk in this script
and not something that happens in its planned runs.
