# SPDX-License-Identifier: CC0-1.0
"""conflict_map: sort a contention into what it is made of, and mark what to measure next.

Co-authored (Kavik + Claude). Stdlib only. PROPOSED tool, first iteration 2026-12-07.

Owner, voice 2026-12-07: "How are you supposed to know which ones are real, which ones are not, and what is behind
why they are real? if we're not even accurately able to assess anything ... Those are things that can be accessed
and actually looked at once the scope, the accurate scope, is defined." And: "a mapping tool that AI could get.
There'd be a lot of open spots because a lot of things would be unknown, but at least it would be a starting place."

    contention ──► claims (one per party, as each states it)
               ├─► scope: the terms, and whether both sides mean the same thing (SAME / DIFFERENT / UNKNOWN)
               ├─► physical layer: the flow or stock underneath, in units, or UNKNOWN
               ├─► history: the agreement and each side's drift (../agreement_drift), or UNKNOWN
               └─► sort: REAL_SCARCITY · GOAL_CONFLICT · MEASUREMENT_GAP · LABEL_FOR_MEASUREMENT · OTHER · UNKNOWN,
                   each with its basis; several may hold at once
    every UNKNOWN cell becomes a line in "measure next": the empty cells are the trail markers

Rules the checker enforces:
  - one claim row per party (same scale both ways); a missing claim is UNKNOWN, never dropped
  - REAL_SCARCITY needs a physical row with a measured value (a scarcity no one has measured is UNKNOWN)
  - LABEL_FOR_MEASUREMENT needs a scope term whose referent is DIFFERENT or UNKNOWN
  - GOAL_CONFLICT needs each side's stated goal with a source
  - every sort entry names its basis; none names a motive
No verdict on any party; nothing is totalled.
"""
import json
import math
import re
import sys

SORTS = {"REAL_SCARCITY", "GOAL_CONFLICT", "MEASUREMENT_GAP", "LABEL_FOR_MEASUREMENT", "OTHER", "UNKNOWN"}
# OTHER: a kind not in the list (basis must say what it is); UNKNOWN: not yet measured. Two different states (Kimi, WO-X16 W5)
REFERENT = {"SAME", "DIFFERENT", "UNKNOWN"}
STATUS = {"OBSERVED", "DERIVED", "PROPOSED", "CARRIED", "UNKNOWN"}
MOTIVE_WORDS = ("intend", "intention", "deliberate", "on purpose", "wants to harm", "scheme", "plot", "orchestrat",
                "campaign to", "in order to harm", "designed to hurt")   # stems; scanned in title, claims and bases (Kimi, WO-X16 B4)


def _unk(v):
    return v is None or str(v).strip() == "" or str(v).strip().upper().startswith("UNKNOWN")


def check(case):
    errs = []
    parties = case.get("parties") or []
    if len(parties) < 2:
        errs.append("a contention needs at least two parties")
    if not case.get("contentions"):
        errs.append("no contentions: write NOT_RUN instead of an empty map")
    for c in case.get("contentions", []):
        cid = c.get("id", "?")
        for k in ("id", "stated_as", "claims", "scope", "physical", "history", "sort"):
            if k not in c:
                errs.append(f"{cid}: missing {k} (write UNKNOWN or an empty list, never leave it out)")
        names = [r.get("party") for r in c.get("claims", [])]
        if sorted(names) != sorted(parties):
            errs.append(f"{cid}: claims for {sorted(names)} but parties are {sorted(parties)} (one per party, exactly)")
        # a motive word in the contention is refused; in a claim it is allowed only as a party's own words, marked
        # attributed: true, with that party's source (the escape the message names now works: Kimi, GPT, WO-X17)
        # the goal field is scanned too (Kimi, WO-X18 A4: a listed motive word in the required goal passed)
        text = str(c.get("stated_as", "")) + " " + " ".join(
            str(r.get("claim", "")) + " " + str(r.get("goal", "")) for r in c.get("claims", [])
            if not (r.get("attributed") is True and isinstance(r.get("source"), str) and not _unk(r.get("source"))))
        hit = [w for w in MOTIVE_WORDS if w in text.lower()]
        if hit:
            errs.append(f"{cid}: the contention or a claim states a motive {hit}; if it is a party's own words, put it "
                        "in that party's claim with attributed: true and the party's source; otherwise restate the fact "
                        "(Kimi, WO-X16 B4; WO-X17)")
        if not c.get("scope"):
            errs.append(f"{cid}: scope is empty; record each term, or one row with the term and referent UNKNOWN "
                        "(Indus, WO-X17 A4-f1)")
        for t in c.get("scope", []):
            if _unk(t.get("term")):
                errs.append(f"{cid}: a scope row has no term (Kimi, WO-X16 B2)")
            elif len(str(t.get("term")).strip()) < 3:
                errs.append(f"{cid}: scope term {t.get('term')!r} under 3 characters (Indus, WO-X18: the rule held only "
                            "inside one sort)")
            if t.get("referent") not in REFERENT:
                errs.append(f"{cid}: scope term {t.get('term')!r} referent {t.get('referent')!r} not in {sorted(REFERENT)}")
        for p in c.get("physical", []):
            for k in ("flow", "unit", "value", "per", "source"):
                if k not in p:
                    errs.append(f"{cid}: physical row {p.get('flow', '?')!r} missing {k}")
            v = p.get("value")
            if isinstance(v, float) and not math.isfinite(v):
                errs.append(f"{cid}: physical row {p.get('flow', '?')!r} value {v!r} is not finite; write UNKNOWN "
                            "(Indus, WO-X18)")
        sorts = c.get("sort", [])
        if not sorts:
            errs.append(f"{cid}: sort is empty; write UNKNOWN with a basis")
        for s in sorts:
            kind = s.get("kind")
            if kind not in SORTS:
                errs.append(f"{cid}: sort {kind!r} not in {sorted(SORTS)}")
            if _unk(s.get("basis")) and kind != "UNKNOWN":
                errs.append(f"{cid}: sort {kind} needs a basis")
            if s.get("status") not in STATUS:
                errs.append(f"{cid}: sort {kind} status {s.get('status')!r} not in {sorted(STATUS)}")
            if any(w in str(s.get("basis", "")).lower() for w in MOTIVE_WORDS):
                errs.append(f"{cid}: sort {kind} basis reads a motive; record the fact, not the intent")
            if kind == "REAL_SCARCITY" and not any(
                    isinstance(p.get("value"), (int, float)) and not isinstance(p.get("value"), bool)
                    and math.isfinite(p.get("value")) and not _unk(p.get("unit"))
                    and not _unk(p.get("source")) and not _unk(p.get("need_or_limit"))
                    for p in c.get("physical", [])):
                errs.append(f"{cid}: REAL_SCARCITY needs a physical row with a measured value, a source, and the need or "
                            "limit it falls short of (need_or_limit); a number alone is not a scarcity (GPT, WO-X16 D5)")
            if kind == "LABEL_FOR_MEASUREMENT" and not any(
                    t.get("referent") in ("DIFFERENT", "UNKNOWN") and not _unk(t.get("source"))
                    and len(str(t.get("term", "")).strip()) >= 3
                    and re.search(r"(?<!\w)" + re.escape(str(t.get("term", "")).strip().lower()) + r"(?!\w)",
                                  (c.get("stated_as", "") + " " + " ".join(
                                      str(r.get("claim", "")) for r in c.get("claims", []))).lower())
                    for t in c.get("scope", [])):
                errs.append(f"{cid}: LABEL_FOR_MEASUREMENT needs a sourced scope term, DIFFERENT or UNKNOWN, that appears "
                            "in the contention or a claim (GPT, WO-X16 D8)")
            if kind == "GOAL_CONFLICT" and any(_unk(r.get("goal_source")) or _unk(r.get("goal")) for r in c.get("claims", [])):
                errs.append(f"{cid}: GOAL_CONFLICT needs each side's stated goal (goal) with a source (goal_source) "
                            "(GPT, WO-X16 D6)")
            if kind == "GOAL_CONFLICT":
                goals = [str(r.get("goal", "")).strip().lower() for r in c.get("claims", [])]
                if len(set(goals)) < len(goals):
                    errs.append(f"{cid}: GOAL_CONFLICT with two identical goals is not a conflict (GPT, WO-X17)")
                inc = c.get("incompatibility") or {}
                if _unk(inc.get("why")) or _unk(inc.get("source")):
                    errs.append(f"{cid}: GOAL_CONFLICT needs incompatibility {{why, source}}: why the goals cannot both be "
                                "met; different goals can be jointly feasible (GPT, WO-X17)")
    return errs


def measure_next(case):
    out = []
    for c in case["contentions"]:
        cid = c["id"]
        for r in c["claims"]:
            if _unk(r.get("claim")):
                out.append(f"{cid}: {r['party']}'s own statement of the contention")
            if _unk(r.get("goal")):
                out.append(f"{cid}: {r['party']}'s stated goal, with a source")
        for t in c["scope"]:
            if t.get("referent") == "UNKNOWN":
                out.append(f"{cid}: whether both sides mean the same thing by {t.get('term')!r}")
        if not c["physical"]:
            out.append(f"{cid}: any physical flow under the contention, in units")
        for p in c["physical"]:
            if _unk(p.get("value")):
                out.append(f"{cid}: {p['flow']} ({p['unit']}, {p['per']})")
        if _unk(c["history"]):
            out.append(f"{cid}: the original agreement and each side's drift")
        for s in c["sort"]:
            if s["kind"] == "UNKNOWN":
                out.append(f"{cid}: what the contention is made of ({s.get('basis') or 'no basis yet'})")
    return out


def render(case):
    lines = [f"map: {case.get('map')}", f"status: {case.get('status')}", ""]
    for c in case["contentions"]:
        lines.append(f"{c['id']}  {c['stated_as']}")
        lines.append("    sort: " + " + ".join(f"{s['kind']} [{s['status']}]" + (f" ({s.get('basis')})" if s['kind'] == "OTHER" else "")
                                       for s in c["sort"]))
        refs = ", ".join(f"{t.get('term', '?')}={t.get('referent', '?')}" for t in c["scope"]) or "none recorded"
        lines.append(f"    scope: {refs}")
        known = sum(1 for p in c["physical"] if not _unk(p.get("value")))
        lines.append(f"    physical rows: {len(c['physical'])} ({known} with a value)")
    nxt = measure_next(case)
    lines += ["", f"measure next ({len(nxt)} empty cells; count rule: one per UNKNOWN cell):"] + [f"  - {x}" for x in nxt]
    return "\n".join(lines)


def main(argv):
    if len(argv) != 2:
        print("usage: python3 conflict_map.py <map.json>")
        return 2
    with open(argv[1], encoding="utf-8") as f:
        case = json.load(f)
    errs = check(case)
    if errs:
        print("REFUSED:")
        print("\n".join("  " + e for e in errs))
        return 1
    print(render(case))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
