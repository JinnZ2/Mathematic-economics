# SPDX-License-Identifier: CC0-1.0
"""hazard register: what is hazardous to a human body, one list asked of every workplace.
written by: Claude (claude-opus-5-5) · hazard register · 2026-12-07 · co-authored, CC0. Stdlib only. PROPOSED.
Owner, voice 2026-12-07: "exposure to temperatures beyond this range is considered hazardous" - a body threshold,
not a regional, job or rarity one. Thresholds from Claude's recall stay NC_CLAUDE_RECALL until a family sources them.
"""
import json
import sys

def check(r):
    errs = []
    ids = [h["id"] for h in r["hazards"]]
    for h in r["hazards"]:
        if h.get("status") not in r["threshold_status"]:
            errs.append(f"{h['id']}: status {h.get('status')!r}")
        if h.get("status") == "SOURCED" and (not isinstance(h.get("source"), str) or h["source"].strip().upper() in ("", "UNKNOWN")):
            errs.append(f"{h['id']}: SOURCED needs a source")
    for side, row in r["exposure"].items():
        if sorted(row) != sorted(ids):
            errs.append(f"{side}: must answer every hazard, one list for every workplace")
        for k, v in row.items():
            if v not in r["exposure_values"]:
                errs.append(f"{side}/{k}: {v!r}")
    return errs

def render(r):
    sides = list(r["exposure"])
    out = ["HAZARD REGISTER (body thresholds; one list, every workplace)", ""]
    out.append(f"{'id':<4} {'kind':<10} {'threshold [status]':<70} " + " | ".join(s.split(' (')[0] for s in sides))
    for h in r["hazards"]:
        cells = " | ".join(f"{r['exposure'][s][h['id']]:<7}" for s in sides)
        out.append(f"{h['id']:<4} {h['kind']:<10} {(h['quantity'] + ': ' + h['hazardous'])[:58]:<58} [{h['status'][:9]}] {cells}")
    counts = {s: {v: list(r["exposure"][s].values()).count(v) for v in r["exposure_values"]} for s in sides}
    out += ["", "count rule: one per hazard present, not a score; dose and duration are separate and UNKNOWN"]
    out += [f"  {s}: {c}" for s, c in counts.items()]
    out.append("sourced thresholds: " + str(sum(h["status"] == "SOURCED" for h in r["hazards"])) + f" of {len(r['hazards'])}")
    return "\n".join(out)

if __name__ == "__main__":
    r = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "hazards.json"))
    e = check(r)
    if e:
        print("INVALID:\n" + "\n".join("  " + x for x in e)); sys.exit(1)
    print(render(r))
