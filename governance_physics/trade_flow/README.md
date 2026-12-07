<!-- SPDX-License-Identifier: CC0-1.0 -->
# trade_flow: the trade-policy bottleneck as a flow

Status: PROPOSED second iteration, 2026-12-07, after reads by four other model families (WO-X13: GPT,
Indus, Grok, Kimi). Co-authored (Kavik + Claude). A map of where trade policy queues, built from
sources read through fetch tools (CARRIED depth unless `nodes.json` says PRIMARY_TEXT). Nothing measured
here. **Not established:** that any node is the bottleneck. The one claim the first iteration started from
(USTR as the bottleneck) is not supported by the clock field: the 2026 Section 301 determinations made so far
fell inside their 12-month statutory clock (track 1 complete; track 2, 14 of 16 economies determined). No verdict on any country or party, and no blame.

Owner, voice 2026-12-07: "Instead of the rhetoric going back and forth and trying to point out fingers as
who's to blame, let's just solve the damn bottleneck." And: apply the same scale both ways.

## The flow, corrected (nodes in `nodes.json`)

```text
policy ──► USTR  S&E FTE 186 → 230; with trust fund 211 → 274 → 301 requested
  │          track 1: 60 investigations, 82 → 134 days to duties   ┐ inside the
  │          track 2: "structural excess capacity", 259 days,       ┘ 12-month clock
  │                   14 of 16 determined (Mexico, Norway not yet)
  │
  ├──► Commerce 232 exclusions: CLOSED 2025-02-10 (not cleared: 17,064 pending in 2021, fate UNKNOWN)
  ├──► IEEPA removed (court) → Section 122 bridge scheduled to its 150-day end → refunds:
  │      $127.7bn certified to Treasury by 2026-10-23; per-importer wait UNKNOWN
  ├──► China MOFCOM licences: 45 WORKING days with excluded intervals; "months" observed (qualitative);
  │      counts not published (asked, none given); EU plants report lines stopped
  ├──► EU: anti-dumping 14 months, anti-subsidy 13 (WTO ceiling 18); anti-coercion tool in force, never used
  ├──► partners: India 97 days rebuttal → final (12.5% → 10%); Brazil → WTO consultations 2026-07-27
  └──► WTO: panels work; Appellate Body cannot sit since 2019-12-11 (last member out 2020-11-30)
```

## Where the flow actually stops (DERIVED from the nodes; each line is a reading, not a measurement)

```text
a scheduled window to its end      the Section 122 bridge (150 of 150 days; scheduled, not a processing delay)
stopped with nothing behind it    WTO appeals (no body to hear them); 232 pending requests (process ended,
                                  their fate unknown)
slow by report, count withheld    MOFCOM licences (no published counts; a clock in working days)
not shown as a delay              USTR (determinations so far inside the clock; 2 of 16 open); EU (no delay figures)
```

## The loop (PROPOSED hypothesis, not measured)

```text
measure → counter-measure → …   may add load to the same offices.
Iteration 1 said "no lane has a damper"; the families showed that is too strong:
panels still rule, the MPIA bypass exists, and Brazil is now testing the dispute path.
What is missing is the appeal stage, not every settling path.
Testing it needs cycle counts, alternative paths and congestion attribution (GPT).
```

## What would move it (PROPOSED; the same rule for every side)

```text
1 publish load and staff per stage, in one unit per field (mandate · resource · arrivals · throughput ·
  stock · delay · clock · as-of), so stages can be compared at all
2 a named owner and a clock on every request, with the observed wait published against it
  (MOFCOM: publish counts; Commerce: say what became of the closed queue)
3 stable terms: the bridge ran out its ceiling; fast track has been expired since 2021-07-01
4 restore the appeal stage, or a bypass every party is in
5 count goods and days stopped, and who waits and who pays, not only money
```

## Hold ledger: what held goods spend, why they are held, who gains (`hold_ledger.py`, PROPOSED)

Owner, voice 2026-12-07: the map counts whether each office met its own clock, not what the goods and
people waiting on it spend; "contract" and "administrative" must be defined exactly; and delay has an
incentive ("having something stored for a delay ... knowing that somebody else will have to pay ... it adds
to apparently the GDP or the stock market value") that "has to be allocated and at least noted".

```text
hold ──► cause    one kind: STATUTE · REGULATION · ADMIN_PROCESSING · CONTRACT · EXPORT_CONTROL ·
                  SANCTION · COURT_ORDER · PHYSICAL · UNKNOWN, each with the fields it must name
                  CONTRACT: form WRITTEN / VERBAL / IMPLIED / UNKNOWN · parties · clause ·
                            stated purpose COMMERCIAL / POLITICAL / SECURITY / SAFETY / UNKNOWN · release by
                  ADMIN_PROCESSING: office · step · legal clock · release by
                  a bare word ("contract", "administrative", "red tape", "policy") is refused
     ├──► spend   per row: billed · pays_physically {value, unit, per what of what} · clock to harm ·
     │            clock to relief; energy units totalled in MJ, other units never summed;
     │            no known bill and no known physical figure = VOID, never zero; money only as a proxy
     │            row naming the physical flow under it
     └──► gain    who holds the goods or the release · what they gain · where it is counted as value
                  (inventory in GDP, book or market value) · source. Required, even if UNKNOWN.
                  An incentive noted, not a cause claimed.
```

`holds_example.json` has two skeletons (magnets awaiting an export licence; a reefer held under an
unnamed contract) and one hold refused on purpose. Their values are UNKNOWN until a real hold is read from a
source. Tests: `python3 -m unittest test_hold_ledger` (the numbers in the test fixture are CONSTRUCTED).

## Same scale check

```text
"overcapacity" vs 产能过剩   in Chinese official text a sectoral condition the state concedes and says it is
                            cutting; in US determinations "structural excess capacity" is a defined legal
                            term used for a tariff (Indus). Same word, two referents: compare only after
                            matching them (see ../agreement_drift)
port dwell (median days)    2022: US 5.1, China 3.7 · 2024: US 3.4, China 4.0. The direction flips with the
                            window, so neither reading ranks either side
```

coverage (Indus, WO-X14)    the fields are now on one scale; the coverage is not: 4 US nodes, 1 China, 1 EU,
                            1 aggregate partner node, 1 multilateral; and fixes 1-3 mostly name US offices.
                            The map shows US machinery in more detail because more of it was read, not because
                            the stops are there. Equal coverage before any side is compared

## Gaps (kept as slots)

57 partners (3 to 6 read); the inclusions process status (sources conflict); what became of the 17,064 pending
232 requests; MOFCOM application counts; per-importer refund waits; who waits and who pays at every node;
port and dock workers' hours (the only physical series counts containers, not people); the four families' second read of this iteration.

## Corrections from WO-X13 (each family named; full returns in JinnZ2 `dispatch/returns/WO-X13/`)

```text
USTR FY2026 230 FTE / $65M is one fund; combined 274 / $88M; rise 27, not 71      GPT, Indus
"one Section 301 case" → 60 investigations; two more tracks exist                  GPT; Indus
USTR statutory clock 12 months, met in both 2026 tracks                            Indus (GPT: statute)
232 exclusion lane closed 2025-02-10, not a backlog                                Indus, GPT, Grok (partial)
IEEPA refunds: $127.7bn certified; the 314-day clock misread                       GPT (one family)
Section 122 ran its 150-day ceiling                                                Indus (one family)
MOFCOM: 45 working days with exclusions; "both missed" was an overclaim             GPT, Grok
Appellate Body: cannot sit since 2019-12-11; last member out 2020-11-30             GPT
"no lane has a damper" too strong; India's MPIA status past its source             Indus, GPT
"capacity" carried four units; no as-of dates                                     Indus, GPT
TPA expired 2021-07-01, not renewed: the carried value was right                   Indus, GPT, Grok
EU, partners, physical series: slots filled                                        Indus, GPT
```

Kimi (WO-X13, read after the second iteration; applied in a follow-up):
two March 2026 dockets confirmed, determination date 06-02 vs 06-05 in conflict; 232 closure confirmed at bis.gov;
6-3 needs the opinion as its source; refunds begun (second family); EU anti-dumping limit 14 months (primary) vs 18
(secondary); China's reciprocal investigations 2026-03-27; MOFCOM's 所谓 "so-called"; G20 trade ministers without an
outcome document; port and clearance series on different measures per side.

WO-X14 (GPT, first return of the reread): track 2 is 14 of 16, not finished ("both finished" was Claude's
applying of Indus's finding); the 06-02 / 06-05 conflict resolved as determination and publication; EU 18
months removed, anti-dumping 14 and anti-subsidy 13; Section 122 a scheduled end, not a measured delay; MOFCOM
counts "not located", not "never published"; dwell readings are two samples, not a trend; Canada, Japan and UK
rows still to carry with their own locators.
WO-X14 (Indus, Grok): Indus agrees EU 18 is wrong and withdraws it; the Appellate Body dates resolve in shape (WTO
annual report: in 2019 "no Division of the Appellate Body could be established to hear the appeal", WT/DS436/22);
Indus names the coverage imbalance above; Grok confirms its own WO-X13 values applied as meant.
WO-X14 (Kimi): EU 18 months restored as the WTO Anti-Dumping Agreement's outer ceiling (Art. 5.10), not the EU's
limit: Claude's removal was half wrong; $127.7bn refunds confirmed (second family); a third Federal Register event
(Notice of Actions, 2026-07-28); track 2's open two have dates; the partner count rule restated (7 of 60 with a row).

Claude's error, recorded: the order pinned a JinnZ2 head (4c2ffca) that did not contain the order itself.
