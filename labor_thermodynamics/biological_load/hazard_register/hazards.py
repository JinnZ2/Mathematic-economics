# SPDX-License-Identifier: CC0-1.0
"""hazard register: what is hazardous to a human body, one list asked of every workplace.
written by: Claude (claude-opus-5-5) · hazard register · 2026-12-07 · co-authored, CC0. Stdlib only. PROPOSED.
Owner, voice 2026-12-07: "exposure to temperatures beyond this range is considered hazardous" - a body threshold,
not a regional, job or rarity one. Aisha (WO-X21-AISHA): classes by how the hazard reaches the body; per workplace
presence, dose, duration and who supplies the control; a count per class, never one total; a basis field; a
sensitivity table that adds an adaptation duty and removes no one.
"""
import json
import sys


def check(r):
    errs = []
    ids = [h["id"] for h in r["hazards"]]
    if len(set(ids)) != len(ids):
        errs.append("duplicate hazard ids")
    for h in r["hazards"]:
        if h.get("status") not in r["threshold_status"]:
            errs.append(f"{h['id']}: status {h.get('status')!r}")
        if h.get("class") not in r["classes"]:
            errs.append(f"{h['id']}: class {h.get('class')!r}")
        if h.get("basis") not in r["basis_values"]:
            errs.append(f"{h['id']}: basis {h.get('basis')!r}")
        if h.get("status") == "SOURCED" and (not isinstance(h.get("source"), str) or h["source"].strip().upper() in ("", "UNKNOWN")):
            errs.append(f"{h['id']}: SOURCED needs a source")
    for side, row in r["exposure"].items():
        if sorted(row) != sorted(ids):
            errs.append(f"{side}: must answer every hazard, one list for every workplace")
        for k, v in row.items():
            for f in ("presence", "dose", "duration", "control_supplier"):
                if f not in v:
                    errs.append(f"{side}/{k}: {f} missing (write UNKNOWN)")
            if v.get("presence") not in r["exposure_values"]:
                errs.append(f"{side}/{k}: presence {v.get('presence')!r}")
            if v.get("control_supplier") not in r["control_values"]:
                errs.append(f"{side}/{k}: control_supplier {v.get('control_supplier')!r}")
    return errs


def render(r):
    sides = list(r["exposure"])
    short = [s.split(" (")[0] for s in sides]
    out = ["HAZARD REGISTER (body thresholds; one list, every workplace)", ""]
    by = {c: [h for h in r["hazards"] if h["class"] == c] for c in r["classes"]}
    for c, hs in by.items():
        out.append(c)
        for h in hs:
            cells = " | ".join(f"{r['exposure'][s][h['id']]['presence']:<7}{r['exposure'][s][h['id']]['control_supplier'][:8]:<9}"
                               for s in sides)
            out.append(f"  {h['id']:<4} {h['quantity'][:52]:<52} [{h['basis'][:5]} {h['status'][:9]:<9}] {cells}")
    out += ["", "count per class (presence YES; never one total, dose and duration UNKNOWN beside every count):"]
    out.append(f"  {'class':<22}" + "".join(f"{s:<8}" for s in short))
    for c, hs in by.items():
        out.append(f"  {c:<22}" + "".join(f"{sum(r['exposure'][s][h['id']]['presence'] == 'YES' for h in hs):<8}" for s in sides))
    out.append("  (columns: presence then control supplier per workplace in the table above)")
    out.append("sourced thresholds: " + str(sum(h["status"] == "SOURCED" for h in r["hazards"])) + f" of {len(r['hazards'])}")
    out.append("sensitivity table: rows named, entries UNKNOWN; rules: adapt, never screen; every entry names a control; "
               "disclosure is the worker's")
    out.append("tolerance band (owner): a wider band is drawn on by the work; the draw is recorded, never a reason to push "
               "past it; values UNKNOWN")
    return "\n".join(out)


if __name__ == "__main__":
    r = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "hazards.json"))
    e = check(r)
    if e:
        print("INVALID:\n" + "\n".join("  " + x for x in e))
        sys.exit(1)
    print(render(r))
