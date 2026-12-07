# SPDX-License-Identifier: CC0-1.0
"""stake: the word "stake" taken apart into its kinds, and each stake's coupling to its feedback loop.

Co-authored (Kavik + Claude). Stdlib only. PROPOSED tool, first iteration 2026-12-07.
written by: Claude (claude-opus-5-5) · stake de-weld · 2026-12-07

Owner, voice 2026-12-07: "it's a welded term and maybe we need to de-weld it." And: "having a stake is valid in all
of those, but the feedback loop is where the variation and deviation come in, and that is where a bunch of problems
come in if not identified." And: "if I get the physics wrong ... my body pays the consequence of it ... that is
different from somebody who writes about it and doesn't experience any of the consequences."

    stake row ──► KIND (what the word is carrying here)
              │     MONEY       holdings, pension, funder, employer pay
              │     ROLE        the institution spoken for; a job that depends on the answer
              │     REPUTATION  earlier public positions
              │     IDENTITY    a community, nation or field one belongs to
              │     EXPOSURE    living with the physical consequence (body, home, equipment)
              │     CLAIM       a claim staked on land or a resource
              │     OTHER       a kind not listed (basis says what it is)
              ├─► what: the recorded fact, with source and read depth; value if known, else UNKNOWN
              └─► LOOP (how coupled that stake is to its feedback loop)
                    rewards         PHYSICAL_OUTCOME (paid for being right about what happens) · BELIEF (paid when
                                    the claim is believed, true or not) · BOTH · UNKNOWN
                    error_borne_by  HOLDER · OTHERS · SHARED · UNKNOWN   (+ error_borne_who: who, when OTHERS/SHARED)
                    delay           hours / days / years as a number with unit, NEVER, or UNKNOWN
                    strength        share of the holder's outcome riding on it, 0..1, or UNKNOWN
                    reversible      YES · NO · UNKNOWN: can the holder recover from being wrong (PROPOSED slot,
                                    Claude: "homeostasis or alive-ability" is the owner's case of NO)

Rules the checker enforces:
  - every kind and loop value comes from its closed set; UNKNOWN is a value, never a dropped field
  - a filled (non-UNKNOWN) loop value names its source
  - no row reads a motive; a stake is a recorded fact, never a reading of why someone speaks (WO-X13 P6)
  - one scale: every holder in a case gets the same six kinds asked, an unasked kind is printed as UNKNOWN
Readings printed (DERIVED from the fields, never a verdict on a person):
  - DECOUPLED: rewards BELIEF and error_borne_by OTHERS. Where drift and variation can grow unchecked; look hardest
  - COUPLED:   rewards PHYSICAL_OUTCOME and error_borne_by HOLDER
  - anything with an UNKNOWN in rewards or error_borne_by: OPEN, and listed under measure next
"""
import json
import sys

KINDS = ("MONEY", "ROLE", "REPUTATION", "IDENTITY", "EXPOSURE", "CLAIM")
KIND_SET = set(KINDS) | {"OTHER"}
REWARDS = {"PHYSICAL_OUTCOME", "BELIEF", "BOTH", "UNKNOWN"}
BORNE = {"HOLDER", "OTHERS", "SHARED", "UNKNOWN"}
REVERSIBLE = {"YES", "NO", "UNKNOWN"}
READ_DEPTH = {"PRIMARY_TEXT", "CARRIED", "VOICE", "NC", "UNKNOWN"}
LOOP_FIELDS = ("rewards", "error_borne_by", "delay", "strength", "reversible")
MOTIVE_WORDS = ("intend", "intention", "deliberate", "on purpose", "in order to", "wants to", "scheme", "plot",
                "biased because", "bought", "shill", "orchestrat")


def _unk(v):
    return v is None or (isinstance(v, str) and v.strip().upper() in ("", "UNKNOWN"))


def check(case):
    errs = []
    holders = case.get("holders", [])
    if not holders:
        errs.append("no holders")
    for h in holders:
        name = h.get("name")
        if _unk(name):
            errs.append("a holder has no name")
            continue
        for i, s in enumerate(h.get("stakes", [])):
            at = f"{name}/stake[{i}]"
            k = s.get("kind")
            if k not in KIND_SET:
                errs.append(f"{at}: kind {k!r} not in {sorted(KIND_SET)}")
            if k == "OTHER" and _unk(s.get("basis")):
                errs.append(f"{at}: OTHER needs a basis saying what kind it is")
            if s.get("read_depth", "UNKNOWN") not in READ_DEPTH:
                errs.append(f"{at}: read_depth {s.get('read_depth')!r} not in {sorted(READ_DEPTH)}")
            if not _unk(s.get("what")) and _unk(s.get("source")):
                errs.append(f"{at}: the fact {s.get('what')!r} has no source")
            loop = s.get("loop", {})
            for f in LOOP_FIELDS:
                if f not in loop:
                    errs.append(f"{at}: loop.{f} missing (write UNKNOWN, do not drop it)")
            if loop.get("rewards", "UNKNOWN") not in REWARDS:
                errs.append(f"{at}: loop.rewards {loop.get('rewards')!r} not in {sorted(REWARDS)}")
            if loop.get("error_borne_by", "UNKNOWN") not in BORNE:
                errs.append(f"{at}: loop.error_borne_by {loop.get('error_borne_by')!r} not in {sorted(BORNE)}")
            if loop.get("error_borne_by") in ("OTHERS", "SHARED") and _unk(loop.get("error_borne_who")):
                errs.append(f"{at}: error borne by {loop['error_borne_by']}: say who (error_borne_who), or UNKNOWN is not allowed here")
            if loop.get("reversible", "UNKNOWN") not in REVERSIBLE:
                errs.append(f"{at}: loop.reversible {loop.get('reversible')!r} not in {sorted(REVERSIBLE)}")
            st = loop.get("strength", "UNKNOWN")
            if not _unk(st) and not (isinstance(st, (int, float)) and not isinstance(st, bool) and 0 <= st <= 1):
                errs.append(f"{at}: loop.strength {st!r} must be 0..1 or UNKNOWN")
            d = loop.get("delay", "UNKNOWN")
            if not (_unk(d) or d == "NEVER" or (isinstance(d, dict) and isinstance(d.get("value"), (int, float))
                                                 and not isinstance(d.get("value"), bool) and d["value"] >= 0
                                                 and not _unk(d.get("unit")))):
                errs.append(f"{at}: loop.delay {d!r} must be {{value, unit}}, NEVER or UNKNOWN")
            if any(not _unk(loop.get(f)) for f in LOOP_FIELDS) and _unk(loop.get("source")):
                errs.append(f"{at}: a filled loop value needs loop.source")
            text = " ".join(str(v) for v in (s.get("what"), s.get("basis"), loop.get("note"))).lower()
            hit = [w for w in MOTIVE_WORDS if w in text]
            if hit:
                errs.append(f"{at}: reads a motive {hit}; record the fact, not the why")
    return errs


def reading(loop):
    r, b = loop.get("rewards", "UNKNOWN"), loop.get("error_borne_by", "UNKNOWN")
    if "UNKNOWN" in (r, b):
        return "OPEN"
    if r == "BELIEF" and b == "OTHERS":
        return "DECOUPLED"
    if r == "PHYSICAL_OUTCOME" and b == "HOLDER":
        return "COUPLED"
    return "PARTLY_COUPLED"


def _fmt_delay(d):
    return f"{d['value']} {d['unit']}" if isinstance(d, dict) else str(d)


def render(case):
    out = [f"STAKE MAP: {case.get('title', '')}", "kinds asked of every holder, one scale: " + " ".join(KINDS), ""]
    measure = []
    for h in case["holders"]:
        out.append(f"{h['name']}")
        by_kind = {}
        for s in h.get("stakes", []):
            by_kind.setdefault(s["kind"], []).append(s)
        for k in list(KINDS) + (["OTHER"] if "OTHER" in by_kind else []):
            rows = by_kind.get(k)
            if not rows:
                out.append(f"  {k:<11} UNKNOWN (not asked or not found)")
                measure.append(f"{h['name']}: {k} not recorded")
                continue
            for s in rows:
                L = s.get("loop", {})
                rd = reading(L)
                out.append(f"  {k:<11} {s.get('what', 'UNKNOWN')}  [{s.get('read_depth', 'UNKNOWN')}]")
                out.append(f"  {'':<11} loop: rewards {L.get('rewards')} · error on {L.get('error_borne_by')}"
                           + (f" ({L['error_borne_who']})" if not _unk(L.get('error_borne_who')) else "")
                           + f" · delay {_fmt_delay(L.get('delay'))} · strength {L.get('strength')}"
                           + f" · reversible {L.get('reversible')}  -> {rd} [DERIVED]")
                for f in LOOP_FIELDS:
                    if _unk(L.get(f)):
                        measure.append(f"{h['name']}: {k} loop.{f}")
        out.append("")
    out.append("MEASURE NEXT (every UNKNOWN cell):")
    out += [f"  - {m}" for m in measure] or ["  none"]
    out.append("")
    out.append("DECOUPLED marks where the loop does not return the error to the holder; it is not a motive and not a")
    out.append("verdict on the person. A stake of any kind is valid to hold; the loop is what is read.")
    return "\n".join(out)


if __name__ == "__main__":
    case = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "example_cab_vs_desk.json"))
    e = check(case)
    if e:
        print("INVALID:")
        print("\n".join("  " + x for x in e))
        sys.exit(1)
    print(render(case))
