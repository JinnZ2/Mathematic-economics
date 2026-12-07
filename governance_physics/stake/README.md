Status: PROPOSED tool, first iteration 2026-12-07. Implemented: kinds, loop fields, checker, render, 12 tests (pass
within tested scope). Not established: that the six kinds are complete (OTHER holds what they miss); any reading of a
named person; whether the loop fields settle the families' 2-2 split on WO-X13/X14 part D.
written by: Claude (claude-opus-5-5) · stake de-weld · 2026-12-07 · co-authored, CC0

# stake: one word, six kinds, and the loop each one sits in

Owner, voice 2026-12-07: "it's a welded term and maybe we need to de-weld it" · "having a stake is valid in all of
those, but the feedback loop is where the variation and deviation come in" · "if I get the physics wrong ... my body
pays the consequence of it ... that is different from somebody who writes about it and doesn't experience any of the
consequences."

```text
"stake" ──► KIND  MONEY · ROLE · REPUTATION · IDENTITY · EXPOSURE · CLAIM (held_as ASSET / LIVED_ON) ·
                  DEPENDENTS · PERMISSION · INHERITANCE (the last three PROPOSED, WO-X18) · (OTHER + basis)
         status    DOCUMENTED · INFERRED · UNKNOWN (Aisha, WO-X18)
                  every holder is asked all six, one scale; not found = UNKNOWN, printed
         └► LOOP  rewards         PHYSICAL_OUTCOME · BELIEF · BOTH · UNKNOWN
                  error_borne_by  HOLDER · OTHERS · SHARED · UNKNOWN   (+ who, when not the holder)
                  delay           {value, unit} · NEVER · UNKNOWN
                  strength        0..1 · UNKNOWN
                  reversible      YES · NO · UNKNOWN   (PROPOSED slot: the body's case is NO)
reading [DERIVED from rewards + error_borne_by, printed with that basis; never a motive]:
   PHYSICAL_OUTCOME + HOLDER  → COUPLED            the error comes back (COUPLED_IN_FORM if delay NEVER or strength 0)
   BELIEF + OTHERS            → DECOUPLED          drift can grow unchecked: look hardest here
   PHYSICAL_OUTCOME + OTHERS  → PHYSICAL_ELSEWHERE someone else bears the physical consequence
   BELIEF + HOLDER            → BELIEF_SELF
   BOTH                       → MIXED
   one UNKNOWN in the two     → OPEN               listed under measure next
```

Why the kind alone was not enough: the WO-X13/X14 split (Grok, Kimi: affiliation gives a direction-only flag; GPT,
Indus: an affiliation is not a directional stake) was argued over the word. Under this split an affiliation is a ROLE
row; the question becomes its loop: what it rewards, who bears the error. That is a recorded fact to look up, not a
reading of why someone speaks (WO-X13 P6 stands).

After WO-X18 (GPT, Indus, Grok; Aisha):

```text
kinds added      DEPENDENTS (Aisha, Indus, GPT, each on its own: a stake held through others' bodies or income),
                 PERMISSION (Indus: visa, permit, licence, clearance; the field_vs_desk refusal-room line already
                 named it), INHERITANCE (Aisha: a debt or harm from earlier generations). PROPOSED until read
CLAIM            held_as ASSET or LIVED_ON, else it duplicates MONEY or EXPOSURE (Indus)
sources          a number or a list no longer passes as a source (GPT, Indus: the drift bug, here too)
reading          was a function of two fields with opposite cases in one bucket; now printed with its basis, the
                 old PARTLY_COUPLED split, COUPLED needs something to return (Indus, GPT)
the 2-2 split    Pettis / Sachs case files from GPT, Indus, Grok (dispatch/returns/WO-X18/): ROLE is a sourced fact
                 for both; no direction flag from affiliation alone (all three); EXPOSURE reads the same for both
                 (neither bears the physical consequence of the industries named); every loop cell OPEN: no pay
                 rule, review rule or funder condition is public for either. The split relocates to the ROLE row's
                 loop, a fact to look up, not a word to argue over (Indus); GPT counts it T1 partial, T5 if a
                 directional inference persists
use against      Aisha: identity read as a stake can disqualify the voices that live with the consequence, the
people           "interested" local vs the "neutral" distant writer. Rule kept: a stake adds a question to a voice
                 and removes none; the same questions for every party
```

Weaknesses
```text
W1  "rewards" is hard to source for a named person; most rows will stay OPEN until a pay or review rule is found
W2  strength as one number flattens a loop that varies by season or case (the cab's reversibility is NO only in deep cold)
W3  the kinds can overlap (an employer's pay is MONEY and ROLE); a fact may sit in two rows, kept, not merged
W4  the gates check that a field is filled, not that it is true (as in conflict_map W7)
W5  the motive check is a word list: "his conclusion follows his funder's interest" passed until added; the next
    unlisted phrasing will pass (GPT, Indus, WO-X18)
```

Run: `python3 stake.py example_cab_vs_desk.json` · tests: `python3 -m unittest test_stake`
