# SPDX-License-Identifier: CC0-1.0
"""agreement_drift: read a conflict as drift from an agreed baseline, not as rhetoric.

Co-authored (Kavik + Claude). Stdlib only. PROPOSED tool, first iteration 2026-12-07.

Shape (owner, voice 2026-12-07): "this was the intention. Uh, this side drifted from this, this side
drifted from that. This was a misunderstanding ... This side uh, decided that they wanted something
else, so their goals changed ... and then here we have a conflict."

    baseline term ──► party A now ──► drift? cause?
                 └──► party B now ──► drift? cause?
    conflict = a term where the drift lines meet

A case file holds parties, and baseline terms (what was agreed, when, source). Every term carries one row
per party, always (same scale both ways); a row nobody has filled stays UNKNOWN, never dropped.
The checker refuses a case that breaks that, and reports per term: who drifted, why, and whether
the term is a crossing. It gives no verdict on any party and never totals blame.
"""
import json
import sys

DRIFT = {"HELD", "DRIFTED", "UNKNOWN", "NOT_A_PARTY"}   # NOT_A_PARTY: GPT (membership), Indus (WO-X14 D4)
CAUSE = {"MISUNDERSTANDING", "GOAL_CHANGED", "OUTSIDE_SHOCK", "TERM_MEANING_SHIFTED",
         "CAPACITY_LOST", "REACTION_TO_OTHER", "NOT_APPLICABLE", "UNKNOWN"}
STATUS = {"OBSERVED", "DERIVED", "PROPOSED", "CARRIED", "UNKNOWN"}   # UNKNOWN is a state (P3; Indus D5)
# term-identity gate (Indus, WO-X13 part E): do both parties mean the same thing by the term?
REFERENT = {"SAME", "DIFFERENT", "UNKNOWN"}
ROW_KEYS = {"party", "drift", "cause", "now", "since", "source", "status"}
# Aisha, WO-X14 Q3/Q4: power to hold the agreement differs; a "both drifted" reading must show it
POWER = {"HIGH", "LOW", "COMPARABLE", "UNKNOWN"}
# Aisha, WO-X14 Q3: many agreements are spoken or customary
FORM = {"WRITTEN", "SPOKEN", "CUSTOMARY", "IMPLIED", "UNKNOWN"}
# how far the source was read, kept apart from the claim's status so rows can move between this tool and the
# trade_flow map (Kimi, WO-X14 fixcheck B3)
READ_DEPTH = {"PRIMARY_TEXT", "CARRIED", "NC", "UNKNOWN"}


def _no_source(v):
    """empty, whitespace, UNKNOWN, or anything that is not text counts as no source (whitespace bypass: GPT, WO-X16
    B-new1; a bare number such as 0: GPT, WO-X17 A2-01)"""
    return not isinstance(v, str) or v.strip() == "" or v.strip().upper().startswith("UNKNOWN")


def check(case):
    """Return (errors, report). errors non-empty = case refused."""
    errs = []
    parties = case.get("parties") or []
    if len(parties) < 1:
        errs.append("a case needs at least one party (one party = drift from its own commitment; never a crossing)")
    if len(set(parties)) < len(parties):
        errs.append(f"duplicate parties {sorted({p for p in parties if parties.count(p) > 1})}: a party cannot cross "
                    "itself (GPT, WO-X17 A2-02)")
    report = []
    if not case.get("terms"):
        errs.append("a case with no terms measures nothing; write NOT_RUN instead of an empty case (GPT, WO-X14 B04)")
    for t in case.get("terms", []) or []:
        tid = t.get("id", "?")
        for k in ("id", "agreed", "when", "source", "status", "rows"):
            if k not in t:
                errs.append(f"{tid}: missing {k}")
        if t.get("status") not in STATUS:
            errs.append(f"{tid}: status {t.get('status')!r} not in {sorted(STATUS)}")
        ref = t.get("referent", "UNKNOWN")
        if ref not in REFERENT:
            errs.append(f"{tid}: referent {ref!r} not in {sorted(REFERENT)}")
        if t.get("form", "UNKNOWN") not in FORM:
            errs.append(f"{tid}: form {t.get('form')!r} not in {sorted(FORM)}")
        names = [r.get("party") for r in t.get("rows", [])]
        dup = sorted({n for n in names if names.count(n) > 1})
        if dup:
            errs.append(f"{tid}: duplicate rows for {dup} (one row per party, exactly; GPT, WO-X14 B02)")
        rows = {r.get("party"): r for r in t.get("rows", [])}
        if set(rows) != set(parties):
            errs.append(f"{tid}: rows for {sorted(rows)} but parties are {sorted(parties)} "
                        "(one row per party, always)")
        for p, r in rows.items():
            miss = ROW_KEYS - set(r)
            if miss:
                errs.append(f"{tid}/{p}: missing {sorted(miss)}")
            if r.get("drift") not in DRIFT:
                errs.append(f"{tid}/{p}: drift {r.get('drift')!r} not in {sorted(DRIFT)}")
            if r.get("cause") not in CAUSE:
                errs.append(f"{tid}/{p}: cause {r.get('cause')!r} not in {sorted(CAUSE)}")
            if r.get("drift") == "HELD" and r.get("cause") not in ("NOT_APPLICABLE", "UNKNOWN"):
                errs.append(f"{tid}/{p}: HELD with a cause")
            if r.get("drift") == "DRIFTED" and r.get("cause") == "NOT_APPLICABLE":
                errs.append(f"{tid}/{p}: DRIFTED needs a cause or UNKNOWN")
            if r.get("drift") == "UNKNOWN" and r.get("cause") not in ("UNKNOWN",):
                errs.append(f"{tid}/{p}: drift UNKNOWN with a cause {r.get('cause')!r}; a cause needs a known drift "
                            "(or mark the party NOT_A_PARTY) (Indus, WO-X14 D4)")
            if r.get("drift") == "NOT_A_PARTY" and r.get("cause") != "NOT_APPLICABLE":
                errs.append(f"{tid}/{p}: NOT_A_PARTY takes cause NOT_APPLICABLE")
            if r.get("status") not in STATUS:
                errs.append(f"{tid}/{p}: status {r.get('status')!r}")
            if r.get("read_depth", "UNKNOWN") not in READ_DEPTH:
                errs.append(f"{tid}/{p}: read_depth {r.get('read_depth')!r} not in {sorted(READ_DEPTH)} "
                            "(read depth is its own field; status says what kind of claim it is)")
            if r.get("status") in ("PRIMARY_TEXT", "NC"):   # CARRIED is legal in both
                errs.append(f"{tid}/{p}: {r.get('status')!r} is a read depth: put it in read_depth")
            if r.get("power_to_hold", "UNKNOWN") not in POWER:
                errs.append(f"{tid}/{p}: power_to_hold {r.get('power_to_hold')!r} not in {sorted(POWER)}")
            if ref == "SAME" and _no_source(r.get("measure")):
                errs.append(f"{tid}/{p}: referent SAME needs each row's measure (what is counted, in what unit); "
                            "SAME cannot be self-certified (GPT, WO-X14 B03)")
            if r.get("drift") != "UNKNOWN" and _no_source(r.get("source")) and r.get("status") != "PROPOSED":
                errs.append(f"{tid}/{p}: a drift reading needs a source (or status PROPOSED)")
        if ref == "SAME":
            ms = {str(rows.get(p, {}).get("measure", "")).strip().lower() for p in parties}
            if len(ms) > 1:
                errs.append(f"{tid}: referent SAME but the rows measure different things {sorted(ms)}")
        members = [p for p in parties if rows.get(p, {}).get("drift") != "NOT_A_PARTY"]
        # a baseline needs the agreed text AND a source for it; text with source UNKNOWN is not a sourced commitment
        # (GPT, WO-X17 A2-03)
        no_text = _no_source(t.get("agreed"))
        no_baseline = no_text or _no_source(t.get("source"))
        base_word = "NO_BASELINE" if no_text else "BASELINE_UNSOURCED"   # absent vs present-unsourced (Indus, WO-X18)
        drifted = [p for p in parties if rows.get(p, {}).get("drift") == "DRIFTED"]
        mutual = len(drifted) >= 2 and all(rows[p].get("cause") == "REACTION_TO_OTHER" for p in drifted)
        unknown = [p for p in members if rows.get(p, {}).get("drift", "UNKNOWN") == "UNKNOWN"]
        if not members:
            kind = "NO_MEMBERS"   # every party NOT_A_PARTY: nothing to score (GPT, WO-X16)
        elif no_baseline:
            # nothing agreed is known, so nothing to drift from (Indus, WO-X14 D3); both reasons shown
            kind = f"{base_word} + NOT_COMPARABLE" if ref == "DIFFERENT" else base_word
        elif ref == "DIFFERENT":
            kind = "NOT_COMPARABLE"
        elif ref == "UNKNOWN" and len(drifted) >= 2:
            kind = "OPEN (referent UNKNOWN)"   # a crossing needs the same thing on both sides (GPT, WO-X14 B01)
        elif len(drifted) >= 2 and mutual:
            kind = "MUTUAL_REACTION"   # each drift a reaction to the other: the spiral (Indus, WO-X14)
        elif len(drifted) >= 2:
            kind = "CROSSING"
        elif drifted and unknown:
            kind = "OPEN (other side UNKNOWN)"
        elif drifted:
            kind = "ONE_SIDED"
        elif unknown:
            kind = "OPEN"
        else:
            kind = "HELD"
        if kind in ("CROSSING", "MUTUAL_REACTION", "ONE_SIDED") and any(
                rows[p].get("status") == "PROPOSED" for p in drifted):
            kind += " [rests on PROPOSED rows]"   # a proposal is not a sourced crossing (GPT, WO-X18)
        report.append({"term": tid, "kind": kind, "referent": ref,
                       "power": {p: rows.get(p, {}).get("power_to_hold", "UNKNOWN") for p in parties},
                       "depth": {p: rows.get(p, {}).get("read_depth", "UNKNOWN") for p in parties},
                       "rows": {p: (rows.get(p, {}).get("drift"), rows.get(p, {}).get("cause"))
                                for p in parties}})
    return errs, report


def render(case, report):
    out = [f"case: {case.get('case')}", f"status: {case.get('status')}", ""]
    w = max([len(r["term"]) for r in report] + [4])
    for r in report:
        cells = "  ".join(f"{p}={d}/{c}[{r['depth'][p]}]" for p, (d, c) in r["rows"].items())
        out.append(f"{r['term']:<{w}}  {r['kind']:<26}  {cells}")
        if r["kind"] in ("CROSSING", "MUTUAL_REACTION"):
            out.append(" " * (w + 2) + "power to hold: " + "  ".join(f"{p}={v}" for p, v in r["power"].items())
                       + "  (a crossing is not an even split of fault; Aisha, WO-X14)")
    kinds = {}
    for r in report:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    nc = sum(1 for r in report if r["referent"] == "DIFFERENT")
    out += ["", f"excluded as NOT_COMPARABLE (parties mean different things by the term): {nc}"]
    out += ["", "terms by kind (count rule: one per term; no blame total): "
            + json.dumps(kinds, sort_keys=True)]
    return "\n".join(out)


def main(argv):
    if len(argv) != 2:
        print("usage: python3 drift.py <case.json>")
        return 2
    with open(argv[1], encoding="utf-8") as f:
        case = json.load(f)
    errs, report = check(case)
    if errs:
        print("REFUSED:")
        print("\n".join("  " + e for e in errs))
        return 1
    print(render(case, report))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
