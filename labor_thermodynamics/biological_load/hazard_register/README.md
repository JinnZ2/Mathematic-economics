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

After WO-X21 (GPT, Indus; Grok answered in principle without the repo):

```text
checker        was a vocabulary check (Indus: 9 of 11 mutations passed; GPT: a whole workplace could vanish, every
               YES could flip to NO). Now: vocabularies fixed in code; a roster of workplaces that cannot shrink;
               a YES or a NO needs evidence or it is UNKNOWN; no total key; a dose is UNKNOWN or {value, unit}.
               test_hazards.py holds the mutations
cells          the cab keeps YES only where the owner named the condition (evidence field quotes her); Claude's
               added lines went to UNKNOWN. The desk's NOs were true of the room, not of the worker's day (the
               commute): all to UNKNOWN until evidenced (Indus). Counts print YES / UNKNOWN per class
classes        UV and glare to OPTICAL_RADIATION; indoor air to CHEMICAL_BIOLOGICAL; EVENT kept and flagged as a cause
               class; co-linked lines named (not independent)
polarity       supply lines H43-H46 now read YES = the supply is missing (GPT)
thresholds     a fourth state, NO_BODY_THRESHOLD (Indus: 30 of 50 rows have none in any standard). H3 sourced: the
               ACGIH schedule stops work at -43 C with no wind (via Indus, CARRIED). GPT's and Indus's sourced files
               are in sourced_candidates/, not merged: their methods differ; reconcile next
reconciled     two families now: Indus (WO-X22) and Kimi (WO-X22 E, 0 divergent rows): 14 of 50 net sourced body
               thresholds; 30 rows UNKNOWN vs NO_BODY_THRESHOLD are compatible states, scoped "no body threshold; a
               regulatory number exists" where one does (H28, H31, H39, H47). Both files in sourced_candidates/;
               hazards.json not yet updated row by row (next: apply, then a third read)
third read     WO-X24, GPT and Indus (each [C] for its rows; proposals, file unedited):
               Indus: 37 of 51 rows differ only in vocabulary; states NUMBER / BAND / LEGAL_NO_NUMBER /
               NO_BODY_THRESHOLD / UNKNOWN; no evidence disagreement. GPT: 51 rows adjudicated, legal numbers kept as
               a separate criterion type, not promoted to body thresholds; H2 frostbite chart has three bands, not
               four. Lumped rows to split (both): H8 -> NaCl / CaCl2 / MgCl2 brines; H11 -> coolant / battery acid /
               brake dust / DEF; H27 -> respirable crystalline silica (OSHA PEL 50 ug/m3, action level 25,
               1910.1053) / wood dust / grain dust: the lumped row hid the one number. H51: no body threshold for a
               non-professional responder (Grok, GPT, Indus); OSHA 1910.151(b) "near proximity" duty on the
               employer; bloodborne standard excludes unanticipated Good Samaritan acts; USFA: "Do not try to fight
               the fire yourself" (public guidance). Next: apply the splits and states in hazards.json, then a read
Kimi third read (WO-X24 D): H2 the NWS chart has three frostbite bands (30 / 10 / 5 min), Indus's 15-min band
               is wrong (G7; GPT the same); H31, H32, H39 carried SOURCED_NUMBER against their own NONE_FOUND text:
               UNKNOWN, scoped; H51 UNKNOWN (NFPA 1710 / 1720 are deployment standards for departments, rural
               volunteer <= 14 min; Good Samaritan laws shield liability; no lay-responder body threshold) vs
               Indus LEGAL_NO_NUMBER: OPEN. Splits: H11 and H27 split by all three; H8 split (GPT, Indus) vs one
               row (Kimi: same mechanism, route, control): OPEN
tolerance      cold tolerance varies by about 10 F in shivering onset and 8-fold in onset time in healthy groups
               (Indus); no heat-side distribution found
```

This is the other side of "unusually severe": that phrase asks how rare the weather is; this register asks whether
the body is past its range, whatever the weather's rarity.

Run: `python3 hazards.py hazards.json`
