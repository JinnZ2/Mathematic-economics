<!-- SPDX-License-Identifier: CC0-1.0 -->
# trade_flow: the trade-policy bottleneck as a flow

Status: PROPOSED first iteration, 2026-12-07. Co-authored (Kavik + Claude). A map of where trade
policy queues, built from sources read through a fetch tool (CARRIED depth; `nodes.json` names each
source). Nothing measured here. Not part of `DECLARED.json`'s test. No verdict on any country or
party, and no blame: the question is where the flow stops and what would move it.

Owner, voice 2026-12-07: "Instead of the rhetoric going back and forth and trying to point out
fingers as who's to blame, let's just solve the damn bottleneck." And earlier, on applying the same
scale: "if we're going to apply these kind of standards to China, then we need to look inside."
Starting point: Peter Zeihan's remark (podcast, not heard by Claude) that the US trade office
(USTR) is the bottleneck; the owner reads it as a flow metric, not a business interest.

## The flow (nodes in `nodes.json`)

```text
policy decision ──► USTR (186 → 230 FTE) ──► duties / agreements ──► CBP at the border ──► importers
   │                   ▲  load: one Section 301 case, 60 partners, 1,600+ comments,          │
   │                   │  100+ witnesses, 45+ governments, Mar 12 → Jul 24 2026             ▼
   │                   │                                                      refunds owed (IEEPA)
   │                Commerce 232 exclusions: 324,284 requests (2018-21);       → CIT, CBP; none
   │                143 days average with objections; 17,064 pending (2021)    reported paid yet
   │
   ├──► partner ministries ◄── consultations; retaliation          (slots UNKNOWN, NOT_RUN)
   │
   ├──► China MOFCOM licensing (rare earths): 45-day window, "months" observed;
   │    "small licensing team" a bottleneck; capacity vs design left open
   │
   └──► disputes ──► WTO panels ──► Appellate Body: capacity ZERO since 2019-12-11
                                     (US blocked appointments); MPIA bypass, US not a party
```

## The loop that adds instability (DERIVED, Claude's reading)

```text
measure ──► counter-measure ──► counter-counter-measure ...
  every turn adds load to the same narrow lanes (USTR, BIS, MOFCOM licensing, courts)
  and no lane has a damper: the appeal body that once settled disputes has no members
  so disputes that would have been settled now stay open, and stay in the rhetoric
```

## What would move it (PROPOSED; the dock rules applied to every side alike)

```text
1  widen the lane        staff each queue to its load, and publish load and staff side by side
                         (USTR asks for 301 FTE itself; BIS and MOFCOM staffing UNKNOWN)
2  owner and clock       every request, exclusion, licence and consultation has a named owner and a
                         stated clock, with the observed wait published against it (BIS had guidelines;
                         MOFCOM has a 45-day window; both missed them)
3  stable mandate        terms that survive the next turn, so partners stop waiting to see
                         (US fast track lapsed; tariffs moved from IEEPA to 122 to 301 in five months)
4  a working damper      a dispute path every party is in; today the Appellate Body has no members
                         and the bypass (MPIA) excludes the US and India
5  count physical flow   what actually stops at the border and on the dock, in units of goods and
                         days, beside the money (detention-style proxies price nothing until late)
```

## Gaps (kept as slots, not dropped)

EU machinery, the 60 partners' ministries, current BIS backlog (2021 is the last count read), USTR's
statutory clocks, MOFCOM application counts, fast-track status (carried, not re-checked). Next
iteration: fill those, and add physical series (port dwell, customs clearance days) beside the
institutional ones.
