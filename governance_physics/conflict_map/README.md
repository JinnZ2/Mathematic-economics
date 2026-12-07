<!-- SPDX-License-Identifier: CC0-1.0 -->
# conflict_map: what a contention is made of, and where to measure next

Status: PROPOSED tool, first iteration 2026-12-07. Co-authored (Kavik + Claude). `conflict_map.py` passes its seven
tests; nothing more established. First case `map_us_china.json` is built only from material other families have
already read (WO-X13, WO-X14); WO-X15 returns are kept out until their consolidation. No verdict on any party.

Owner, voice 2026-12-07: "How are you supposed to know which ones are real, which ones are not, and what is behind
why they are real? if we're not even accurately able to assess anything." And: "a mapping tool that AI could get.
There'd be a lot of open spots because a lot of things would be unknown, but at least it would be a starting place,
a stepping stone, something we didn't have yesterday."

```text
contention ──► claims       one per party, in that party's own words, with a source (or UNKNOWN)
           ├─► scope        each term: both sides mean the same thing? SAME / DIFFERENT / UNKNOWN
           ├─► physical     the flow or stock underneath, in units, or UNKNOWN
           ├─► history      the agreement and each side's drift (../agreement_drift), or UNKNOWN
           └─► sort         REAL_SCARCITY · GOAL_CONFLICT · MEASUREMENT_GAP · LABEL_FOR_MEASUREMENT · UNKNOWN
                            (several at once; each with a basis; never a motive)
every UNKNOWN cell → one line under "measure next": the empty cells are the trail markers
```

Gates: a scarcity needs a measured physical value; a label-for-measurement needs a term the sides do not share; a
goal conflict needs both sides' stated goals with sources; one claim per party; no motive words in a basis.

First case (OBSERVED, output_2026-12-07.txt): five contentions; none sorts as REAL_SCARCITY or GOAL_CONFLICT yet,
because no measured scarcity and no sourced statement of either side's goal is on file; 29 cells to measure next.
The map says where the work is, not what the answer is.

Run: `python3 conflict_map.py map_us_china.json` · tests: `python3 -m unittest test_conflict_map`
