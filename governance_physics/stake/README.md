Status: PROPOSED tool, first iteration 2026-12-07. Implemented: kinds, loop fields, checker, render, 11 tests (pass
within tested scope). Not established: that the six kinds are complete (OTHER holds what they miss); any reading of a
named person; whether the loop fields settle the families' 2-2 split on WO-X13/X14 part D.
written by: Claude (claude-opus-5-5) · stake de-weld · 2026-12-07 · co-authored, CC0

# stake: one word, six kinds, and the loop each one sits in

Owner, voice 2026-12-07: "it's a welded term and maybe we need to de-weld it" · "having a stake is valid in all of
those, but the feedback loop is where the variation and deviation come in" · "if I get the physics wrong ... my body
pays the consequence of it ... that is different from somebody who writes about it and doesn't experience any of the
consequences."

```text
"stake" ──► KIND  MONEY · ROLE · REPUTATION · IDENTITY · EXPOSURE · CLAIM · (OTHER + basis)
                  every holder is asked all six, one scale; not found = UNKNOWN, printed
         └► LOOP  rewards         PHYSICAL_OUTCOME · BELIEF · BOTH · UNKNOWN
                  error_borne_by  HOLDER · OTHERS · SHARED · UNKNOWN   (+ who, when not the holder)
                  delay           {value, unit} · NEVER · UNKNOWN
                  strength        0..1 · UNKNOWN
                  reversible      YES · NO · UNKNOWN   (PROPOSED slot: the body's case is NO)
reading [DERIVED, never a motive]:
   PHYSICAL_OUTCOME + HOLDER  → COUPLED         the error comes back to the one who made it
   BELIEF + OTHERS            → DECOUPLED       drift can grow unchecked: look hardest here
   one UNKNOWN in the two     → OPEN            listed under measure next
   any other mix              → PARTLY_COUPLED
```

Why the kind alone was not enough: the WO-X13/X14 split (Grok, Kimi: affiliation gives a direction-only flag; GPT,
Indus: an affiliation is not a directional stake) was argued over the word. Under this split an affiliation is a ROLE
row; the question becomes its loop: what it rewards, who bears the error. That is a recorded fact to look up, not a
reading of why someone speaks (WO-X13 P6 stands).

Weaknesses
```text
W1  "rewards" is hard to source for a named person; most rows will stay OPEN until a pay or review rule is found
W2  strength as one number flattens a loop that varies by season or case (the cab's reversibility is NO only in deep cold)
W3  the kinds can overlap (an employer's pay is MONEY and ROLE); a fact may sit in two rows, kept, not merged
W4  the gates check that a field is filled, not that it is true (as in conflict_map W7)
```

Run: `python3 stake.py example_cab_vs_desk.json` · tests: `python3 -m unittest test_stake`
