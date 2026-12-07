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
              │     CLAIM       a claim staked on land or a resource; held_as ASSET (its loss is money) or LIVED_ON
              │                 (its loss is physical) or UNKNOWN (Indus, WO-X18: otherwise it duplicates one of them)
              │     DEPENDENTS  people whose body or income rides on the holder's: partner, children, those in care
              │                 (Aisha, Indus, GPT, WO-X18, each on its own) [PROPOSED kind]
              │     PERMISSION  a withdrawable permission: visa, work permit, licence, clearance, route authority
              │                 (Indus, WO-X18) [PROPOSED kind]
              │     INHERITANCE a debt, harm or loss arriving from earlier generations that shapes what the holder
              │                 can recover from (Aisha, WO-X18) [PROPOSED kind]
              │     OTHER       a kind not listed (basis says what it is)
              ├─► what: the recorded fact, with source and read depth; value if known, else UNKNOWN
              │   status: DOCUMENTED · INFERRED · UNKNOWN (Aisha, WO-X18: a stake adds a question to a voice,
              │           and removes none)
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
Readings printed (DERIVED from rewards and error_borne_by, printed with that basis; never a verdict on a person):
  - DECOUPLED:          BELIEF + OTHERS. Where drift and variation can grow unchecked; look hardest
  - COUPLED:            PHYSICAL_OUTCOME + HOLDER, and something returns (delay not NEVER, strength not 0);
                        otherwise COUPLED_IN_FORM (GPT, WO-X18: nothing comes back)
  - PHYSICAL_ELSEWHERE: PHYSICAL_OUTCOME + OTHERS or SHARED: the physical consequence lands on someone else
  - BELIEF_SELF:        BELIEF + HOLDER or SHARED: paid for belief, error on the holder
  - MIXED:              rewards BOTH (Indus, WO-X18: the old PARTLY_COUPLED bucket held opposites)
  - OPEN:               UNKNOWN in either of the two; listed under measure next
  strength, delay and reversible are printed beside every reading; a DECOUPLED stake with strength 0.01 is not the
  same as one with strength 1 (Indus, WO-X18), and the reader is shown both
"""
import json
import sys

KINDS = ("MONEY", "ROLE", "REPUTATION", "IDENTITY", "EXPOSURE", "CLAIM", "DEPENDENTS", "PERMISSION", "INHERITANCE")
STAKE_STATUS = {"DOCUMENTED", "INFERRED", "UNKNOWN"}
HELD_AS = {"ASSET", "LIVED_ON", "UNKNOWN"}
DELAY_UNITS = {"hours", "days", "weeks", "months", "years", "night", "nights"}
KIND_SET = set(KINDS) | {"OTHER"}
REWARDS = {"PHYSICAL_OUTCOME", "BELIEF", "BOTH", "UNKNOWN"}
BORNE = {"HOLDER", "OTHERS", "SHARED", "UNKNOWN"}
REVERSIBLE = {"YES", "NO", "UNKNOWN"}
READ_DEPTH = {"PRIMARY_TEXT", "CARRIED", "VOICE", "NC", "UNKNOWN"}
LOOP_FIELDS = ("rewards", "error_borne_by", "delay", "strength", "reversible")
MOTIVE_WORDS = ("intend", "intention", "deliberate", "on purpose", "in order to", "wants to", "scheme", "plot",
                "biased because", "bought", "shill", "orchestrat", "follows his funder", "follows her funder",
                "funder's interest", "loyalty drives", "drives his claims", "drives her claims", "benefit from it")
# a word list cannot verify motive (W5); these stems are the breaks GPT and Indus found in WO-X18


def _unk(v):
    return v is None or (isinstance(v, str) and v.strip().upper() in ("", "UNKNOWN"))


def _no_src(v):
    """a source must be text, non-empty, not UNKNOWN: a number or a list is not a source (GPT, Indus, WO-X18;
    the same bug WO-X17 fixed in agreement_drift)"""
    return not isinstance(v, str) or v.strip() == "" or v.strip().upper().startswith("UNKNOWN")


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
            if not _unk(s.get("what")) and _no_src(s.get("source")):
                errs.append(f"{at}: the fact {s.get('what')!r} has no source (text, not a number or a list)")
            if s.get("status", "UNKNOWN") not in STAKE_STATUS:
                errs.append(f"{at}: status {s.get('status')!r} not in {sorted(STAKE_STATUS)}")
            if k == "CLAIM" and s.get("held_as", "UNKNOWN") not in HELD_AS:
                errs.append(f"{at}: CLAIM held_as {s.get('held_as')!r} not in {sorted(HELD_AS)}")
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
                                                 and d["value"] != float("inf") and d.get("unit") in DELAY_UNITS)):
                errs.append(f"{at}: loop.delay {d!r} must be {{finite value, unit in {sorted(DELAY_UNITS)}}}, NEVER or "
                            "UNKNOWN (GPT, WO-X18)")
            if loop.get("error_borne_by") in ("OTHERS", "SHARED") and _no_src(loop.get("error_borne_who")):
                pass   # reported above
            if any(not _unk(loop.get(f)) for f in LOOP_FIELDS) and _no_src(loop.get("source")):
                errs.append(f"{at}: a filled loop value needs loop.source")
            extra = sorted(set(loop) - set(LOOP_FIELDS) - {"source", "note", "error_borne_who"})
            if extra:
                errs.append(f"{at}: loop has keys the checker does not read {extra}; an unread field can carry an "
                            "unsourced claim (Kimi, WO-X18 B1b)")
            text = " ".join(str(v) for v in (s.get("what"), s.get("basis"), loop.get("note"),
                                             loop.get("error_borne_who"))).lower()   # Kimi, WO-X18 B1a
            hit = [w for w in MOTIVE_WORDS if w in text]
            if hit:
                errs.append(f"{at}: reads a motive {hit}; record the fact, not the why")
    return errs


def reading(loop):
    """label from rewards and error_borne_by only; render prints it with that basis and the other three fields"""
    r, b = loop.get("rewards", "UNKNOWN"), loop.get("error_borne_by", "UNKNOWN")
    if "UNKNOWN" in (r, b):
        return "OPEN"
    if r == "BOTH":
        return "MIXED"
    if r == "BELIEF":
        return "DECOUPLED" if b == "OTHERS" else "BELIEF_SELF"
    if b == "HOLDER":
        if loop.get("delay") == "NEVER" or loop.get("strength") == 0:
            return "COUPLED_IN_FORM"
        return "COUPLED"
    return "PHYSICAL_ELSEWHERE"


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
            kw = 12
            rows = by_kind.get(k)
            if not rows:
                out.append(f"  {k:<{kw}} UNKNOWN (not asked or not found)")
                measure.append(f"{h['name']}: {k} not recorded")
                continue
            for s in rows:
                L = s.get("loop", {})
                rd = reading(L)
                extra = f" ({s.get('basis')})" if k == "OTHER" else (f" held_as {s.get('held_as', 'UNKNOWN')}" if k == "CLAIM" else "")
                out.append(f"  {k:<{kw}} {s.get('what', 'UNKNOWN')}{extra}  [{s.get('read_depth', 'UNKNOWN')}; "
                           f"{s.get('status', 'UNKNOWN')}]")
                for fld in ("what", "source"):
                    if _unk(s.get(fld)) or (fld == "source" and _no_src(s.get(fld))):
                        measure.append(f"{h['name']}: {k} {fld}")
                if s.get("read_depth", "UNKNOWN") == "UNKNOWN":
                    measure.append(f"{h['name']}: {k} read_depth")
                out.append(f"  {'':<{kw}} loop: rewards {L.get('rewards')} · error on {L.get('error_borne_by')}"
                           + (f" ({L['error_borne_who']})" if not _unk(L.get('error_borne_who')) else "")
                           + f" · delay {_fmt_delay(L.get('delay'))} · strength {L.get('strength')}"
                           + f" · reversible {L.get('reversible')}  -> {rd} (from rewards, error_borne_by) [DERIVED]")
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
