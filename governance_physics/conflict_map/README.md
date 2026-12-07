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
because no measured scarcity and no sourced statement of either side's goal is on file; the cells to measure next as printed by the tool (count changes as rows are added; GPT, WO-X17).
The map says where the work is, not what the answer is.

Run: `python3 conflict_map.py map_us_china.json` · tests: `python3 -m unittest test_conflict_map`

## Advantages and weaknesses (asked for by the owner, voice 2026-12-07, "so it's all open, for anybody and everything to assess")

Owner: "it will progress things forward instead of cycling in place." Claude's list (voice, 2026-12-07), PROPOSED,
none tested:

```text
advantages
  A1  breaks loops        a dispute stuck in rhetoric becomes named empty cells someone can go and fill
  A2  cumulative          a filled cell stays filled; the next reader starts further along
  A3  shows cheap fixes   some contentions turn out to be one word with two meanings, fixable without anyone giving
                          up a resource
weaknesses
  W1  false certainty     a tidy table of mostly UNKNOWN can still read as authoritative; the unknowns must stay loud
                          (the report prints the count of empty cells under every map for that reason)
  W2  the categories      whoever writes the sort list shapes the answers, as the answer keys did in earlier work
      steer               orders; the five sorts themselves need other families to check and break them
  W3  slow and costly     filling the physical layer takes measurement; the people who hold the real numbers
                          (workers, rural communities) are often the hardest to reach
  W4  misuse of a gap     an empty cell can be cited as "no evidence" to wave a real conflict away. An UNKNOWN cell
                          means not measured, never "measured and absent"
```

  W5  instrumented only   the physical-row gate can exclude lived experience that has not yet been instrumented;
                          the map then under-weights the field conditions it was meant to surface (Grok, WO-X16)

  W6  closed list         UNKNOWN did double duty ("not measured" and "fits no kind"); an OTHER sort now holds a kind
                          the list lacks, with its basis (Kimi, WO-X16)
  W7  shape, not content  the gates check that a field is filled, not that it is true; a source string is not a
                          source (Kimi, WO-X16 B1-B4; partly closed by WO-X16 fixes)

  W8  keyword gates       a motive in words outside the list passes ("weaponising ... to hurt": Indus, WO-X17); a party's
                          own motive claim passes only marked attributed with its source. No word list verifies motive
  W9  substring is not a  a term now needs 3+ characters and a whole-word match in the contention or a claim; that still
      link                does not prove the term carries the contention (GPT, WO-X17 A4-01)

Add to this list when a family or a reader finds another; keep the first wording when a line is corrected.
