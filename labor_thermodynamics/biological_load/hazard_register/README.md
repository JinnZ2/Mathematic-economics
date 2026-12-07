Status: PROPOSED register, 2026-12-07. 50 hazards (H23-H50 from Aisha, WO-X21-AISHA), body thresholds; 0 of 50
thresholds sourced (all from Claude's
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

After Aisha (WO-X21-AISHA):

```text
classes     THERMAL · CHEMICAL_BIOLOGICAL · MECHANICAL · SUPPLY · TIME_RHYTHM · SOCIAL_PSYCHOLOGICAL ·
            ACCESS_RECOVERY · EVENT (by how the hazard reaches the body)
per line    basis PHYSIOLOGY / EPIDEMIOLOGY / LEGAL (harassment and inability to leave rest on studies and law)
per place   presence · dose · duration · control_supplier (EMPLOYER / WORKER / PUBLIC / NONE): the cab's gear and
            the office's heating both show on the same list
count       per class, never one total; a brief low dose and a daily high dose count the same, so dose and
            duration print beside it
sensitivity pregnancy, age, disability, chronic conditions, medication, body size, prior injury, skin or eye,
            cannot leave, not acclimatized. Rules: it feeds the duty to adapt the job, never screening; every
            entry names a control; disclosure is the worker's choice
```

Tolerance band (owner, voice 14:13): people who handle outside conditions have a wider band, "just their makeup",
and some need more shelter, "and that's fine. But to say that being sheltered is the default and that anything
outside of that is just taken for granted, then that part of the flexibility of those other human beings is not
being accounted for as its skill. So obviously it's going to be utilized and misused and abused." Recorded: the draw
on a wider band is counted (hours beyond the sheltered band, per class), never a reason to push past it.

This is the other side of "unusually severe": that phrase asks how rare the weather is; this register asks whether
the body is past its range, whatever the weather's rarity.

Run: `python3 hazards.py hazards.json`
