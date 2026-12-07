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

DRIFT = {"HELD", "DRIFTED", "UNKNOWN"}
CAUSE = {"MISUNDERSTANDING", "GOAL_CHANGED", "OUTSIDE_SHOCK", "TERM_MEANING_SHIFTED",
         "CAPACITY_LOST", "REACTION_TO_OTHER", "NOT_APPLICABLE", "UNKNOWN"}
STATUS = {"OBSERVED", "DERIVED", "PROPOSED", "CARRIED"}
# term-identity gate (Indus, WO-X13 part E): do both parties mean the same thing by the term?
REFERENT = {"SAME", "DIFFERENT", "UNKNOWN"}
ROW_KEYS = {"party", "drift", "cause", "now", "since", "source", "status"}


def check(case):
    """Return (errors, report). errors non-empty = case refused."""
    errs = []
    parties = case.get("parties") or []
    if len(parties) < 2:
        errs.append("a case needs at least two parties")
    report = []
    for t in case.get("terms", []):
        tid = t.get("id", "?")
        for k in ("id", "agreed", "when", "source", "status", "rows"):
            if k not in t:
                errs.append(f"{tid}: missing {k}")
        if t.get("status") not in STATUS:
            errs.append(f"{tid}: status {t.get('status')!r} not in {sorted(STATUS)}")
        ref = t.get("referent", "UNKNOWN")
        if ref not in REFERENT:
            errs.append(f"{tid}: referent {ref!r} not in {sorted(REFERENT)}")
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
            if r.get("status") not in STATUS:
                errs.append(f"{tid}/{p}: status {r.get('status')!r}")
            if r.get("drift") != "UNKNOWN" and not r.get("source") and r.get("status") != "PROPOSED":
                errs.append(f"{tid}/{p}: a drift reading needs a source (or status PROPOSED)")
        drifted = [p for p in parties if rows.get(p, {}).get("drift") == "DRIFTED"]
        unknown = [p for p in parties if rows.get(p, {}).get("drift", "UNKNOWN") == "UNKNOWN"]
        if ref == "DIFFERENT":
            kind = "NOT_COMPARABLE"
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
        report.append({"term": tid, "kind": kind, "referent": ref,
                       "rows": {p: (rows.get(p, {}).get("drift"), rows.get(p, {}).get("cause"))
                                for p in parties}})
    return errs, report


def render(case, report):
    out = [f"case: {case.get('case')}", f"status: {case.get('status')}", ""]
    w = max([len(r["term"]) for r in report] + [4])
    for r in report:
        cells = "  ".join(f"{p}={d}/{c}" for p, (d, c) in r["rows"].items())
        out.append(f"{r['term']:<{w}}  {r['kind']:<26}  {cells}")
    kinds = {}
    for r in report:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    nc = kinds.get("NOT_COMPARABLE", 0)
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
