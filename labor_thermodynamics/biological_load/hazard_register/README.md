Status: PROPOSED register, 2026-12-07. 22 hazards, body thresholds; 0 of 22 thresholds sourced (all from Claude's
recall or UNKNOWN); sourcing queued for the families. One list asked of the cab and the desk.
written by: Claude (claude-opus-5-5) · hazard register · 2026-12-07 · co-authored, CC0

Owner, voice 2026-12-07: "what is considered hazardous for any human being. That needs to be just a this is
hazardous. So, exposure to temperatures beyond this range is considered hazardous." · "We need to define these
things versus what an office worker is exposed to as well. They have their own things."

```text
hazard ─► threshold set by the body (not region, job or rarity) ─► status SOURCED / NC_CLAUDE_RECALL / UNKNOWN
       └► exposure per workplace: YES / NO / UNKNOWN, same list for every workplace
kinds   cold · heat · water · food · chemical (road salt, diesel exhaust, oils, coolant, CO) · noise · vibration ·
        lifting · slips · sleep · sitting · access to help and toilets · indoor air · repetitive motion
count   one per hazard present, never a score; dose and duration are separate cells, UNKNOWN until measured
```

This is the other side of "unusually severe": that phrase asks how rare the weather is; this register asks whether
the body is past its range, whatever the weather's rarity.

Run: `python3 hazards.py hazards.json`
