<!-- SPDX-License-Identifier: CC0-1.0 -->
# agreement_drift: a conflict read as drift from what was agreed

Status: PROPOSED tool, first iteration, 2026-12-07. Co-authored (Kavik + Claude). `drift.py` checks a
case file and reports drift per agreed term; it passes its own tests (`test_drift.py`) and nothing more is
established. The first case (`case_us_china_trade.json`) is a skeleton: most rows are UNKNOWN, and the
filled ones are CARRIED (statements from Claude or a fetch tool's summary, not re-read at source).
No verdict on any party; blame is never totalled.

Owner, voice 2026-12-07: "this was the intention. Uh, this side drifted from this, this side drifted from
that. This was a misunderstanding as to what led to the drift on this side. This side uh, decided that
they wanted something else, so their goals changed ... and then here we have a conflict." And: "it is
exactly like code ... set it up in a way that AIs can see and can analyze from that ... instead of
analyzing like the rhetoric."

## Shape

```text
term (what was agreed · when · source)
  ├─ party A now ── HELD | DRIFTED | UNKNOWN ── cause
  └─ party B now ── HELD | DRIFTED | UNKNOWN ── cause

cause   MISUNDERSTANDING · GOAL_CHANGED · OUTSIDE_SHOCK · TERM_MEANING_SHIFTED ·
        CAPACITY_LOST · REACTION_TO_OTHER · NOT_APPLICABLE · UNKNOWN
kind    NOT_COMPARABLE (referent DIFFERENT) · CROSSING (both drifted) · ONE_SIDED · OPEN · HELD
referent SAME | DIFFERENT | UNKNOWN per term: the term-identity gate (Indus, WO-X13); a comparison prints
        how many terms it excluded
```

## Rules the checker enforces

```text
one row per party on every term      same scale both ways; a missing row refuses the case
UNKNOWN stays                        never dropped, never read as HELD
HELD carries no cause                DRIFTED carries a cause or UNKNOWN
a drift reading names a source       or is marked PROPOSED
closed sets                          no free-text verdict words ("BLAME" refused)
```

A drift inside one party (T5, US tariff authority: executive vs Congress and court) is a row of its own,
so a domestic shift is not read as the other side's move.

## Run

```sh
python3 drift.py case_us_china_trade.json     # output_2026-12-07.txt
python3 -m unittest test_drift
```

## Next

Fill the UNKNOWN rows from WO-X13 returns (JinnZ2 `dispatch/orders/WO-X13.md`) and the sources each
row names; add the same terms read in Chinese (part D) so TERM_MEANING_SHIFTED can be tested, not guessed.
Other cases to try on the same shape: the US-ROK alliance (wartime operational control), Okinawa basing.
