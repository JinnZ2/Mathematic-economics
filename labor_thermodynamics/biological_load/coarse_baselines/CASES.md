Status: PROPOSED casebook, 2026-12-07. Case 1 OBSERVED from family returns; cases 2-3 from the owner's voice and
Claude's recall, every figure [NC] until a family sources it (JinnZ2 WO-X22 part G).
written by: Claude (claude-opus-5-5) · coarse baselines · 2026-12-07 · co-authored, CC0

# When the measuring scale is coarser than the hazard

Owner, voice 2026-12-07: "let's put those in as examples of how coarse grain averaging has failed in engineering" ·
"those were not 500 year floods in a matter of 10 years. Okay, that's not supposed to happen. And so those dams were
not prepared for that." · "We have dam failures and we have unknown information that we're basing judgments on,
and the judgments end up being wrong." · "standards that cover up things that we actually need to know."

```text
pattern   a standard picks a scale (in space or in time) coarser than the hazard
          -> the extreme falls between the points, or outside the record
          -> the standard reports it as absent, or as rare
          -> equipment, rules and structures are sized to that
          -> they fail on the event the standard could not see
rule      the measuring scale must be at least as fine as the thing that hurts, and a stationary record is not a
          design basis when the climate is moving [PROPOSED]
```

```text
case 1   cold pockets on delivery routes                                        OBSERVED (WO-X19, WO-X20)
  scale  airport stations; a complete-winter filter; a 50 km reanalysis grid
  missed days at or below -50 F: Tower 2S 7, Embarrass 8, Couderay 5, Cotton 4, Babbitt 2 (1991-2020); records to -60 F
  read   airports 0; grid 0; station minus grid up to 27.5 F
  cost   the cab, its heater and the driver's kit sized to a baseline that never saw the night (field_vs_desk)
  design 50-year coldest night, every day kept: pockets -56 to -62 F, airports -39 to -54 F; the airport baseline
         cost 4 to 16 F of design value (Indus, WO-X22). The order that chose airports was Claude's (WO-X19 B1)

case 2   Driftless Area floods and the Coon Creek dams, Wisconsin               VOICE + CARRIED [NC]
  owner  "500 year floods in a matter of 10 years ... not supposed to happen"; she drives the Driftless routes
         (13% grades, icy in winter)
  recall floods described as 500-year or worse in August 2007, June 2008, August 2018; small flood-control dams
         built in the 1950s-60s on that era's rainfall statistics; in August 2018 several failed in the Coon Creek
         watershed (Vernon County); NOAA Atlas 14 (2013) had raised Midwest rainfall estimates, but built dams keep
         the old values. Which agency built and rates them (owner: the Army Corps has records; Claude's recall: USDA
         NRCS/SCS PL-566 dams), which dams, which design storm: all to source
  scale  a short, stationary rainfall record; "1-in-500" read as a fixed rarity
  check  a 0.2% chance per year at one site; across a region of many streams repeats come by chance too; three
         in about a decade in one area still says the baseline moved (climate, land use, or a short record)

case 3   AMOC strength in coarse ocean models                                    CARRIED [NC]
  owner  "using the low resolution and not getting the AMOC actually shown ... at higher resolution you could
         actually see that it's slowing down ... at the other resolution, people could just debate it to death"
  recall coarse models smooth the narrow boundary currents and deep overflows that carry the AMOC; eddy-resolving
         models and the RAPID array (since 2004) resolve more. Whether and how much it is slowing: disputed, both
         sides to be read
  scale  model grid coarser than the currents
```

Field cases (owner, first-hand, 2026-12-07): a Fargo blizzard at -20 F where the DEF interlock shut the truck down
and her own heat and gear got it restarted; a three-day Green Bay blizzard "not on the records"; a Wisconsin tornado
"not even on the forecast". Planning to the average would have left the person as the only backup, or moved the risk
onto rescuers driving the same shut roads (field_vs_desk, FIELD CASES). A fourth: I-94 shut by freezing rain under
snow, about two years ago; the refuge at Rothsay was itself shut, pipes and doors frozen, and she helped the staff out.

Closure days per winter on one road [CARRIED, InForum ~2023-04-07, NDDOT data]: I-94 in North Dakota 0 (2020-21),
9 (2021-22), 20 (2022-23). A mean over those winters describes none of them. Wisconsin, Michigan and later winters:
UNKNOWN, queued.

The same shape as the hazard register's "unusually severe": a rarity read off a coarse or stale record decides who
pays. Counterpart: design standards that size to a tail event (WO-X22 A).

## Added 2026-12-07 from WO-X22 (Kimi), WO-X23 (Indus), WO-X24 (Aisha)

```text
Coon Creek dams, 2018 [CARRIED: NRCS 2019 forensic report, NRCS PEIS 2024; Indus, Kimi, GPT WO-X23]
  design     per dam, not one number: CC23 principal spillway 25-yr / 4.6 in, freeboard 100-yr / 5.79 in; CC21
             principal 100-yr; others undocumented (GPT). Original rainfall data and station years UNKNOWN. "TP-40"
             is Kimi's and Grok's label; GPT: not shown without the original plan
  event      radar rainfall 9.4-11 in / 24 h (300-600 yr assigned), 7.1-7.8 in / 6 h (~400 yr) at the five dams
             (NRCS tables 3-4, rainfall not river flow); overtopped / failed counts differ by source: 15 / 9 / 4+1
             (Indus) vs 12 / 5 (Kimi, NRCS 2026 deck): OPEN
  cause      CORRECTED (G7). NRCS 2019 p20: "There is no evidence that the five dams breached because the hydrologic
             design criteria was insufficient." Four of five exceeded design capacity (and "in every case where a
             breach occurred, the dam had already exceeded its hydrologic design limits", Indus); WFK1 did not
             overtop. Mechanisms named: abutment and spillway erosion, weak fractured sandstone, seepage. This file
             earlier read exceedance as the cause; the record does not support that
  coarse     the coarse input the forensic record does show is spatial: at CC23 the geotechnical borings sat ~900 ft
  input      upstream of the dam axis (GPT). Remote samples standing in for the site, the same shape as an airport
             standing in for a pocket
  age        many past their 50-year O&M agreements; Atlas 14 (2013) raised the 100-yr 24-h rainfall 24-36.5%
             over TP-40 (1961) across Wisconsin counties (Kimi)
  outcome    NRCS RODs 2024: decommission all 14 Coon Creek and 9 West Fork Kickapoo dams; the decommission notch is
             sized to pass "up to the 100-year flood event" (Kimi: the same stationary class)
  holder     roles split (GPT): SCS/NRCS designed (PL-566); counties sponsor; WI DNR oversees hazard; the Corps'
             National Inventory of Dams holds inventory records. The owner's Army Corps recollection is one of those
             roles, not the designer
  2007       15.10 in / 24 h, 1.95x the published 100-yr depth (Kimi); 2008: 21 USGS record gauges (Kimi, GPT)
"three 500-year floods in a decade" [R: Indus, Kimi, GPT WO-X23]
  one gauge, ~10 yr   P(>=3) ~1e-6: not chance; the baseline moved or the record is wrong
  a region            depends on gauge count and correlation: N=32 independent 0.034, N=64 0.17 (GPT); N=60-120
                      15-49% (Kimi). Same watersheds hit in 2007 and 2018: ~2.2e-4 (Kimi)
  stage is not flow   Steuben 2018 crested higher than 2008 on less discharge (GPT); rainfall return periods are not
                      flood return periods (Edenville: a 25-50 yr rain gave a 100-200 yr flood)
  gauge ranks [R GPT] Baraboo 2008 #1 of 87 yr; La Farge 2018 #1 of 82; Steuben 2008 #1 of 87
  so                  the sentence is regional unless it names gauges; per-gauge discharge AEP for 2007 and 2018 UNKNOWN
AMOC and model resolution [CARRIED: Indus G3]
  mean state  eddy-rich models 3-4 Sv stronger (20-25%) than ~100 km models (Hirschi 2020)
  not monotonic  25-km NEMO >20% weakening, 10-km CESM ~10% (Roberts 2020, GPT); RAPID -1.3 -> -0.8 Sv/decade
              after a cable correction (Volkov 2024)
  trend       higher resolution declines faster (Roberts 2020) vs no obvious influence of resolution on the forced
              response (Jackson 2022): OPEN, both kept; the owner's resolution point is documented for the mean
ERCOT, February 2021 [CARRIED: Kimi WO-X22 G4, Doss-Gollin 2021; one family]
  extreme winter planning figure 67,208 MW vs 76,819 MW realized no-shed peak; 1989 was colder at several stations;
  deaths 111+ (Doss-Gollin) vs official 246 (Kimi, WO-X23): two counts, both kept
Edenville / Sanford dams, Michigan, 2020 [CARRIED: GPT WO-X23 G4, independent forensic team final report p S-6]
  a 25-50 yr rainfall produced a 100-200 yr flood (35% runoff vs 12% in 1986); the embankment failed by static
  liquefaction at a section not analysed: two sections evaluated on a ~6,000 ft embankment. Coarse sampling of the
  ground, not of the weather
the cold tail itself [CARRIED: Indus, Kimi, GPT WO-X23 H]
  the coldest night warms faster than the winter mean at most stations since ~1980 and is flat at others (Intl Falls,
  Hibbing, Embarrass, Grand Forks AP). One regional number would hide which places carry which trend
the completeness filter [CARRIED: Kimi WO-X22 C]
  a "complete winters only" rule removes the record winters; an averaging rule applied to time

Outside engineering: the sheltered station in people [Aisha WO-X24, all NC, candidates until primary texts are read]
  pulse oximeters calibrated on lighter skin; eGFR race coefficient (dropped 2021); trial sites at academic centres;
  King v. Ann Arbor (1979) on home language. Same shape: the instrument or the sample sits where measuring is easy,
  and the result is applied to everyone
```

## Absorbed cost: when prevention works, the record shows nothing (2026-12-07)

```text
owner [OBSERVED, voice 16:00]   "I have never missed a delivery ... I deliver in all of these things on time. So that
                                is the result of the way that I prepare for every single outlook of every single
                                case." And: "when you are prepared for these kind of things, nothing does show up in
                                the records."
reading [DERIVED]               an on-time record is read as "the routes are fine". The loss was paid in advance, by
                                the worker's kit, planning, body and judgment, so it never reaches a record. A clean
                                outcome column is not evidence of a low hazard; it can be evidence of an absorbed
                                one. Same shape as the airport: the record is taken where the cost does not land
named elsewhere [NC, Claude's   "John Henryism" (Sherman James): high-effort coping that beats the odds, with the
 recall]                        cost appearing later in the body (blood pressure); "weathering" (Arline Geronimus):
                                sustained load wearing bodies down while other records look normal. Both documented
                                in Black communities in the US; primary texts to read (WO-X24-AISHA-C, next order)
to measure                      per-stop: what the worker's preparation absorbed (gear, heat, hours, rescues), dated;
                                the stake tool's error_borne_by = WORKER, with no record that reaches the decider
```
