# Rosetta link

**PROPOSED**, 2026-12-29. Written by Claude for the owner. No second model family has reviewed it.
Read at: this repo [`442a72b`](https://github.com/JinnZ2/Mathematic-economics/commit/442a72b209c3e39eb168ee46decf2a8f3070cbb3), Rosetta-Shape-Core [`8306c18`](https://github.com/JinnZ2/Rosetta-Shape-Core/commit/8306c186277cc5a122bd1e5f2fe0946ccd21cd27).

[Rosetta-Shape-Core](https://github.com/JinnZ2/Rosetta-Shape-Core) already points to this repo. This page is the link back.

Rosetta-Shape-Core is the system of relations itself. [Geometric-to-Binary-Computational-Bridge](https://github.com/JinnZ2/Geometric-to-Binary-Computational-Bridge) explains how to run it with feedback and control. A shape there is what comes out of the relations. It is not a fixed box to sort things into, and the number of corners is not set in advance. (The owner's framing, 2026-12-29, recorded in Rosetta's [draft pull request 61](https://github.com/JinnZ2/Rosetta-Shape-Core/pull/61), not merged when this was written.)

## How the two connect

Both read an equation as an instrument: it reports a flow, and only inside the conditions it was made for. This repo does that for energy, labour and claims on them. Rosetta sorts the same relations by the kind of physics they use, so that an economic flow can be set beside a heat flow or a river.

This is a coupling, not an arrow: a change on either side should be readable on the other.

| what they share | here | in Rosetta | carried by code today? |
|---|---|---|---|
| each equation and what it reads | `equations.yaml` | `bridges/mathematic-economics-bridge.json`, families and a "detects" line per equation | one way, labels only: no equation is run there. OBSERVED |
| the scope a rate is true in | `schemas/claim_contract.py` | `scope` in `src/rosetta_shape_core/entry.py` | no. PROPOSED |
| the edge where an equation stops measuring | the signal distortions | mapped as boundary types in the same bridge | one way, by description. OBSERVED |

## EXPLANATION GAP?

Rosetta gives each of 13 equations one shape and one thing it detects, and most of the named equations here are written as a ratio at one moment. Only one of the 14, UFR, is written as a rate of change. This repo's own reading frame says the rate is the point.

PROPOSED reading: the idea is larger than either file shows. These are traces already in this repo, quoted as they stand and not filled in:

| where | commit | the words |
|---|---|---|
| `DIFFERENTIAL_FRAME.md:10` | [`cc91604c`](https://github.com/JinnZ2/Mathematic-economics/commit/cc91604c), 2026-04-26 | `` Read every term as `dX/dt under scope`, not as `X-the-thing`. `` |
| `schemas/claim_contract.py:204` | [`cc91604c`](https://github.com/JinnZ2/Mathematic-economics/commit/cc91604c), 2026-04-26 | `rate_equation: str` |
| `equations.yaml:359` | [`1a1bbabc`](https://github.com/JinnZ2/Mathematic-economics/commit/1a1bbabc), 2026-03-22 | `formula: "d(top_1pct_wealth)/dt / d(bottom_50pct_wealth)/dt"` |
| `AI/temporal_energy.py:72` | [`b8eea441`](https://github.com/JinnZ2/Mathematic-economics/commit/b8eea441), 2026-02-02 | `# (This would be learned from causal inference, placeholder here)` |

## What does not line up today

- Rosetta's bridge has 13 equations. `equations.yaml` here now has 14 named ones. OBSERVED.
- Rosetta's explorer reads the shape and family names in the bridge (`src/rosetta_shape_core/_bridges.py`). It does not read or run the equations. OBSERVED.

Nothing above was corrected in either repo.

## Open (VOID)

- The rate form of the other 13 named equations.
- What Rosetta should hold when an equation's shape changes as its terms move. Its bridge has room for one shape.
- Whether the connection stated here holds. That is for a reviewer from another model family, and then the owner.

No `.fieldlink.json` was changed or added. Rosetta's own count of one-way links reads those files, so it will still list this repo until one is.
