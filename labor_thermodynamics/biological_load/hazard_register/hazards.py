# SPDX-License-Identifier: CC0-1.0
"""hazard register: what is hazardous to a human body, one list asked of every workplace.
written by: Claude (claude-opus-5-5) · hazard register · 2026-12-07 · co-authored, CC0. Stdlib only. PROPOSED.
Owner, voice 2026-12-07: "exposure to temperatures beyond this range is considered hazardous" - a body threshold.
Aisha (WO-X21-AISHA): classes, presence/dose/duration/control supplier, counts per class only, sensitivity table.
WO-X21 (GPT, Indus): the vocabularies are fixed here, in code, not read from the data; every workplace on the roster
answers every hazard; a YES or a NO needs evidence, otherwise UNKNOWN; no total; a dose is UNKNOWN or {value, unit}.
"""
import json
import sys

STATUS = {"SOURCED", "NC_CLAUDE_RECALL", "NO_BODY_THRESHOLD", "UNKNOWN"}
CLASSES = {"THERMAL", "CHEMICAL_BIOLOGICAL", "MECHANICAL", "OPTICAL_RADIATION", "SUPPLY", "TIME_RHYTHM",
           "SOCIAL_PSYCHOLOGICAL", "ACCESS_RECOVERY", "EVENT"}
BASIS = {"PHYSIOLOGY", "EPIDEMIOLOGY", "LEGAL"}
PRESENCE = {"YES", "NO", "UNKNOWN"}
CONTROL = {"EMPLOYER", "WORKER", "PUBLIC", "NONE", "UNKNOWN"}
FORBIDDEN = {"total", "score", "sum", "index"}


def _blank(v):
    return not isinstance(v, str) or v.strip() == "" or v.strip().upper().startswith("UNKNOWN")


def _dose_ok(d):
    return d == "UNKNOWN" or (isinstance(d, str) and not _blank(d)) or (
        isinstance(d, dict) and isinstance(d.get("value"), (int, float)) and not isinstance(d.get("value"), bool)
        and not _blank(d.get("unit")))


def check(r):
    errs = []
    if FORBIDDEN & {k.lower() for k in r}:
        errs.append("a total or score key is present; counts per class only (P9)")
    ids = [h["id"] for h in r["hazards"]]
    if len(set(ids)) != len(ids):
        errs.append("duplicate hazard ids")
    for h in r["hazards"]:
        if h.get("status") not in STATUS:
            errs.append(f"{h['id']}: status {h.get('status')!r} not in {sorted(STATUS)}")
        if h.get("class") not in CLASSES:
            errs.append(f"{h['id']}: class {h.get('class')!r}")
        if h.get("basis") not in BASIS:
            errs.append(f"{h['id']}: basis {h.get('basis')!r}")
        if h.get("status") == "SOURCED" and _blank(h.get("source")):
            errs.append(f"{h['id']}: SOURCED needs a source")
        if h.get("status") == "SOURCED" and _blank(h.get("hazardous")):
            errs.append(f"{h['id']}: SOURCED needs the threshold itself")
    roster = r.get("workplaces") or []
    if len(roster) < 2:
        errs.append("the roster needs at least two workplaces (one list, compared)")
    if sorted(roster) != sorted(r["exposure"]):
        errs.append(f"workplaces on the roster {sorted(roster)} vs answered {sorted(r['exposure'])}: none may vanish")
    for side, row in r["exposure"].items():
        if sorted(row) != sorted(ids):
            errs.append(f"{side}: must answer every hazard, one list for every workplace")
        for k, v in row.items():
            if not isinstance(v, dict):
                errs.append(f"{side}/{k}: cell must be an object")
                continue
            for f in ("presence", "dose", "duration", "control_supplier", "evidence"):
                if f not in v:
                    errs.append(f"{side}/{k}: {f} missing (write UNKNOWN)")
            if v.get("presence") not in PRESENCE:
                errs.append(f"{side}/{k}: presence {v.get('presence')!r}")
            if v.get("presence") in ("YES", "NO") and _blank(v.get("evidence")):
                errs.append(f"{side}/{k}: {v.get('presence')} needs evidence; otherwise UNKNOWN")
            if v.get("control_supplier") not in CONTROL:
                errs.append(f"{side}/{k}: control_supplier {v.get('control_supplier')!r}")
            for f in ("dose", "duration"):
                if f in v and not _dose_ok(v[f]):
                    errs.append(f"{side}/{k}: {f} {v[f]!r} must be UNKNOWN, a described value, or {{value, unit}}")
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
    out += ["", "count per class: YES / UNKNOWN (never one total; lines, not harm; co-linked lines are not independent)"]
    out.append(f"  {'class':<22}" + "".join(f"{s:<14}" for s in short))
    for c, hs in by.items():
        cells = ""
        for s in sides:
            y = sum(r['exposure'][s][h['id']]['presence'] == 'YES' for h in hs)
            u = sum(r['exposure'][s][h['id']]['presence'] == 'UNKNOWN' for h in hs)
            cells += f"{y} / {u}".ljust(14)
        out.append(f"  {c:<22}{cells}")
    out.append("sourced thresholds: " + str(sum(h["status"] == "SOURCED" for h in r["hazards"])) + f" of {len(r['hazards'])}")
    for k, v in r.get("notes", {}).items():
        out.append(f"note {k}: {v}")
    return "\n".join(out)


if __name__ == "__main__":
    r = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "hazards.json"))
    e = check(r)
    if e:
        print("INVALID:\n" + "\n".join("  " + x for x in e))
        sys.exit(1)
    print(render(r))
