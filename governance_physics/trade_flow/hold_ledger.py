# SPDX-License-Identifier: CC0-1.0
"""hold_ledger: what goods in staging physically spend while held, and exactly why they are held.

Co-authored (Kavik + Claude). Stdlib only. PROPOSED tool, first iteration 2026-12-07.

Owner, voice 2026-12-07: "if we're looking at items, uh, on a ship to X place, now that is in staging ...
What kind of waste is happening? And is it administrative ... we need to define those terms exactly.
Because otherwise, saying it's held up by contract is like, could it be a, a verbal contract? Is it a
contract that says to keep it out because of political reasons? ... the word contract is a slippery slope."

    hold ──► cause (one closed kind, with the fields that kind must name; a bare word is refused)
        └──► spend rows: billed | pays_physically (unit, per what) | clock_to_harm | clock_to_relief
             (the notice's cost-row check, NOTICE_FOR_AI_ROLE_LIMIT.md in JinnZ2, applied to freight)

Rules:
  - "contract", "administrative", "paperwork", "red tape", "policy" alone are not causes. Each cause kind
    names the instrument, who holds the release, and what it says it is for.
  - a contract states its form: WRITTEN / VERBAL / IMPLIED / UNKNOWN, and its stated purpose:
    COMMERCIAL / POLITICAL / SECURITY / SAFETY / UNKNOWN. UNKNOWN is a legal answer; blank is not.
  - every spend row has a unit and a basis (per what, of what). Rows in different units are never summed;
    energy rows in a joule-convertible unit are totalled in MJ, everything else is listed by unit.
  - billed empty and pays_physically empty = VOID (never zero). "Not billed" is not "costs nothing".
  - money is allowed only as a row marked money_proxy, and the report asks what physical flow sits under it.
  - who GAINS from the delay is a required ledger of its own (delay_gain), beside who pays. Owner, voice
    2026-12-07: "how much leverage can you get by having something stored for a delay ... knowing that
    somebody else will have to pay ... it adds to apparently the GDP or the stock market value. So because
    of that, there's incentive in delay as well, and that has to be allocated and at least noted."
    A gain row names who holds the goods or the release, what they gain (price, leverage, position), and
    where it is counted as value (inventory in GDP, book value, market value), or UNKNOWN. Recording a gain
    says the incentive exists; it does not say the holder caused or chose the delay.
"""
import json
import sys

CAUSE_FIELDS = {
    "STATUTE":           ["citation", "release_by"],
    "REGULATION":        ["citation", "release_by"],
    "ADMIN_PROCESSING":  ["office", "step", "legal_clock", "release_by"],
    "CONTRACT":          ["form", "parties", "clause", "stated_purpose", "release_by"],
    "EXPORT_CONTROL":    ["instrument", "issuing_state", "release_by"],
    "SANCTION":          ["instrument", "issuing_state", "release_by"],
    "COURT_ORDER":       ["court", "case", "release_by"],
    "PHYSICAL":          ["constraint", "measure"],
    "UNKNOWN":           [],
}
CONTRACT_FORM = {"WRITTEN", "VERBAL", "IMPLIED", "UNKNOWN"}
PURPOSE = {"COMMERCIAL", "POLITICAL", "SECURITY", "SAFETY", "UNKNOWN"}
BARE_WORDS = {"contract", "administrative", "admin", "paperwork", "red tape", "policy", "bureaucracy",
              "regulatory", "compliance"}
# energy units convertible to MJ (exact factors)
TO_MJ = {"MJ": 1.0, "GJ": 1000.0, "kWh": 3.6, "MWh": 3600.0, "J": 1e-6, "kJ": 1e-3}


def _void(v):
    return v in (None, "", "EMPTY")


def check(hold):
    errs = []
    for k in ("id", "goods", "where", "since", "cause", "spend", "delay_gain"):
        if k not in hold:
            errs.append(f"missing {k}")
    c = hold.get("cause", {})
    kind = c.get("kind") if isinstance(c, dict) else None
    if kind is None:
        errs.append("cause must be an object with a kind, not a word")
    elif kind not in CAUSE_FIELDS:
        errs.append(f"cause kind {kind!r} not in {sorted(CAUSE_FIELDS)}")
    else:
        for f in CAUSE_FIELDS[kind]:
            if _void(c.get(f)):
                errs.append(f"cause {kind} must name {f} (UNKNOWN is allowed, blank is not)")
        for f, v in c.items():
            if f != "kind" and isinstance(v, str) and v.strip().lower() in BARE_WORDS:
                errs.append(f"cause.{f} is the bare word {v!r}: say which instrument, clause or step")
        if kind == "CONTRACT":
            if c.get("form") not in CONTRACT_FORM:
                errs.append(f"contract form {c.get('form')!r} not in {sorted(CONTRACT_FORM)}")
            if c.get("stated_purpose") not in PURPOSE:
                errs.append(f"contract stated_purpose {c.get('stated_purpose')!r} not in {sorted(PURPOSE)}")
    for i, r in enumerate(hold.get("spend", [])):
        tag = f"spend[{i}] {r.get('what', '?')}"
        for k in ("what", "billed", "pays_physically", "clock_to_harm", "clock_to_relief", "source"):
            if k not in r:
                errs.append(f"{tag}: missing {k}")
        p = r.get("pays_physically")
        if isinstance(p, dict):
            for k in ("value", "unit", "per"):
                if k not in p:
                    errs.append(f"{tag}: pays_physically needs value, unit and per (basis)")
            if " of " not in str(p.get("per", "")) and p.get("per") not in ("UNKNOWN",):
                errs.append(f"{tag}: per must say per what, of what (e.g. 'kWh per day of one 40ft reefer')")
        if r.get("money_proxy") and not r.get("physical_under"):
            errs.append(f"{tag}: money_proxy row must name physical_under (or UNKNOWN)")
    dg = hold.get("delay_gain")
    if dg is not None and not (isinstance(dg, list) and dg):
        errs.append("delay_gain must list at least one row; a row may be all UNKNOWN, an empty list is not allowed")
    for i, g in enumerate(dg or [] if isinstance(dg, list) else []):
        for k in ("who", "holds", "gains", "counted_as", "source"):
            if _void(g.get(k)) and k != "source":
                errs.append(f"delay_gain[{i}]: must name {k} (UNKNOWN is allowed, blank is not)")
    return errs


def _side(v):
    """yes / none / unknown for one side of a cost row. EMPTY = known none; UNKNOWN = not known."""
    if _void(v):
        return "none"
    if v == "UNKNOWN" or str(v).startswith("UNKNOWN"):
        return "unknown"
    if isinstance(v, dict) and not isinstance(v.get("value"), (int, float)):
        return "yes, amount unknown"
    return "yes"


def ledger(hold):
    rows, mj, by_unit, void = [], 0.0, {}, 0
    for r in hold["spend"]:
        b, p = _side(r.get("billed")), _side(r.get("pays_physically"))
        if b in ("none", "unknown") and p in ("none", "unknown"):
            state = f"VOID (billed {b}, physical {p})"
            void += 1
        else:
            state = f"billed {b} · physical {p}"
        raw = r.get("pays_physically")
        if isinstance(raw, dict) and isinstance(raw.get("value"), (int, float)):
            u, key = raw["unit"], f"{raw['unit']} ({raw['per']})"
            if u in TO_MJ:
                mj += raw["value"] * TO_MJ[u]
            else:
                by_unit[key] = by_unit.get(key, 0) + raw["value"]
        rows.append((r["what"], state, r.get("clock_to_harm"), r.get("clock_to_relief")))
    return rows, mj, by_unit, void


def render(hold):
    rows, mj, by_unit, void = ledger(hold)
    c = hold["cause"]
    out = [f"hold: {hold['id']} · {hold['goods']} · {hold['where']} · since {hold['since']}",
           f"status: {hold.get('status', 'UNKNOWN')}",
           "cause: " + c["kind"] + "  " + "  ".join(f"{k}={c.get(k)}" for k in CAUSE_FIELDS[c["kind"]]), ""]
    w = max(len(r[0]) for r in rows) if rows else 4
    for what, state, harm, relief in rows:
        out.append(f"  {what:<{w}}  {state:<46} harm {harm}  ·  relief {relief}")
    out += ["", f"energy rows totalled: {mj:g} MJ (joule-convertible rows only)",
            "other units, never summed across units: " + (json.dumps(by_unit) if by_unit else "none"),
            f"VOID rows (no known bill and no known physical figure; not zero): {void}"]
    out += ["", "who gains from the delay (an incentive noted, not a cause claimed):"]
    for g in hold["delay_gain"]:
        out.append(f"  {g['who']} · holds {g['holds']} · gains {g['gains']} · counted as {g['counted_as']}")
    if any(r.get("money_proxy") for r in hold["spend"]):
        out.append("money rows present: each is a proxy; see physical_under")
    return "\n".join(out)


def main(argv):
    if len(argv) != 2:
        print("usage: python3 hold_ledger.py <hold.json>")
        return 2
    with open(argv[1], encoding="utf-8") as f:
        holds = json.load(f)
    holds = holds if isinstance(holds, list) else [holds]
    bad = 0
    for h in holds:
        errs = check(h)
        if errs:
            bad += 1
            print(f"REFUSED {h.get('id', '?')}:")
            print("\n".join("  " + e for e in errs))
        else:
            print(render(h))
        print()
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
