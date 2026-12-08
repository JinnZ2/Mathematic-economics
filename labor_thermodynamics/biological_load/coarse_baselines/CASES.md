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
             (NRCS tables 3-4, rainfall not river flow)
  counts     NRCS 2019 p5, both watersheds (GPT WO-X24 C2 [C]): 15 dams with auxiliary (emergency) spillway flow;
             9 overtopped; 5 breached = 4 overtopped and breached (CC21, CC23, CC29, Mlsna) + WFK1 breached on
             auxiliary spillway flow without overtopping; 5 overtopped without breaching. Coon Creek alone (Vernon
             County resolution 2024-09-19): 7 overtopped, 3 failed. The "12 / 5" (Kimi, NRCS 2026 deck): deck not
             located by GPT; Indus reads it as Coon Creek overtopped-or-exceeded plus the five breaches. 12: OPEN
  cause      two separate statements, kept apart (Indus, GPT WO-X24 A3):
             (1) NRCS 2019 p20: "There is no evidence that the five dams breached because the hydrologic design
                 criteria was insufficient." An absence of evidence about hydrology, not a cause named
             (2) the report elsewhere names breach mechanisms: abutment and spillway erosion, weak or fractured
                 sandstone, seepage
             Four of five exceeded design capacity; WFK1 did not overtop (auxiliary spillway flow only). The earlier
             line here read exceedance as the cause, and the correction after it read (1) as naming a geotechnical
             cause; neither is the report's sentence. Whether "in every case ... exceeded its hydrologic design
             limits" (Indus's quote) holds for WFK1 depends on which limit: OPEN
  coarse     the coarse input the forensic record does show is spatial: at CC23 the geotechnical borings sat ~900 ft
  input      upstream of the dam axis (GPT). Remote samples standing in for the site, the same shape as an airport
             standing in for a pocket
  age        planned 50-year service life exceeded (NRCS); O&M agreements per dam NC. Atlas 14 (2013) above TP-40
             (1961) for the 100-yr 24-h rainfall: Kimi gives +24 to +36.5% by county; GPT finds a draft 2013
             comparison with Ashland +38% and no statewide range: the range is OPEN
  outcome    NRCS RODs 2024: decommission all 14 Coon Creek (county resolution confirms) and 9 West Fork Kickapoo
             dams; the decommission notch is sized to pass "up to the 100-year flood event" (Kimi). Whether that is
             the same stationary method: check the hydrology first (GPT)
  holder     roles split (GPT): SCS/NRCS designed (PL-566); counties sponsor; WI DNR oversees hazard; the Corps'
             National Inventory of Dams holds inventory records. The owner's Army Corps recollection is one of those
             roles, not the designer
  2007       15.10 in / 24 h at Hokah, MINNESOTA (MN DNR daily observation, 19 Aug; rainfall, not a Wisconsin
             gauge; GPT); "1.95x the published 100-yr depth" (Kimi): comparator UNKNOWN. 2008: 21 peak-of-record in
             32 USGS southern WI gauges (Kimi, GPT), not all 500-yr
"three 500-year floods in a decade" [R: Indus, Kimi, GPT WO-X23]
  one gauge, ~10 yr   P(>=3) ~1.7e-6 under a stationary, independent model: very unlikely, not impossible; it does
                      not by itself prove the baseline moved (GPT WO-X24 A4, corrected G7). Region and window were
                      chosen after the events, so no exact p-value exists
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
  extreme winter planning figure 67,208 MW vs 76,819 MW ESTIMATED no-shed demand (not load served; GPT WO-X24);
  1989 more severe by local temperature or estimated heating demand per capita, not at every station; deaths "at
  least 111" (June report) and 246 (Texas DSHS, as of Oct 27, certifier records, direct, indirect and possible):
  an earlier and a later count by different methods (T3, GPT), both kept; a third frame: excess-death estimate
  426-978 (BuzzFeed; Kimi). 111+ was the Texas Tribune count carried by Doss-Gollin
Edenville / Sanford dams, Michigan, 2020 [CARRIED: GPT WO-X23 G4, independent forensic team final report p S-6]
  a 25-50 yr rainfall produced a 100-200 yr flood (35% runoff vs 12% in 1986); the embankment failed by static
  liquefaction at a section not analysed: two sections evaluated on a ~6,000 ft embankment. Sanford downstream then
  overtopped (a different mechanism; GPT WO-X24, report sec 3.3 p34). Coarse sampling of the ground, not of the
  weather; the 35% / 12% runoff figures are the ones to verify first (Indus)
the cold tail itself [R: Indus, GPT WO-X24 C1]
  absolute level: annual minimum and 2nd percentile warm 1.2-1.5x the DJF mean (medians, 31 stations); relative to
  the mean (spread): less. Near-zero point estimates at several stations (Intl Falls, Grand Forks AP, Hibbing), 
  negative at two short records. 19 of 31 positive, 12 negative on GPT's relative measure. One regional number would
  hide which places carry which trend. Indus: T5 (level or spread); Kimi WO-X24 C1: dissolved, no station changes
  sign once the statistic is fixed (shape: sig+ at 5, sig- at 2; level: sig+ at 10; Intl Falls exactly flat, Tower
  level +2.47 sig). Sorted (G8): two propositions, each with its own truth; what is left is which one a design rule
  names, a choice, not a disagreement about the data
the completeness filter [CARRIED: Kimi WO-X22 C]
  a "complete winters only" rule CAN remove the record winters (it did at Tower, Embarrass, Cotton); an averaging rule
  applied to time. Keep observed extremes regardless of a year's fit eligibility (GPT)

Outside engineering: the sheltered station in people [Aisha WO-X24 candidates; primary text by GPT, Indus WO-X24 E]
  pulse oximetry   Sjoding et al., NEJM 2020;383:2477 [C]: among SpO2 92-96%, arterial < 88% in 11.7% of
                   MEASUREMENTS in Black vs 3.6% in White patients (Michigan; 17.0 vs 6.2% in a 178-hospital
                   cohort); measurements, not patients; FDA 2025-01-07 draft guidance (non-disparate performance,
                   Monk scale), not final
  eGFR             NKF-ASN 2021: race-free CKD-EPI equation REFITTED (not the coefficient deleted); OPTN race-neutral
                   rule 2022-07-27; waiting-time modification effective 2023-01-05 for eligible Black candidates with
                   documentation, not automatic [C, GPT]
  trial enrolment  FDA Drug Trials Snapshots 2020: 8% Black, 75% White, 6% Asian, 11% Hispanic, 32,000 participants,
                   53 approvals [C]; that cohort only; the site-location mechanism UNSOURCED
  home language    King v. Ann Arbor, 473 F.Supp. 1371, 1382-83 (E.D. Mich. 1979; liability 1978-12-29, remedy 1979;
                   counsel Gabe Kaimowitz, Michigan Legal Services, not "Gabrielle Kurz": Kimi), 20 USC 1703(f): failure to
                   account for the home language in teaching standard English reading can be a barrier [C]; the
                   court required appropriate action, not one program
  housing          FHA Underwriting Manual 1938 para 937 [C, GPT]: neighbourhood racial composition and "change in
                   occupancy" treated as negative risk in valuation: a group-level rule applied to each property; a
                   rule, not a fitted average. Louis v. SafeRent (D. Mass.) [C, Kimi]: a tenant score built on average
                   lease performance applied to voucher holders whose rent is ~73% publicly paid; motion to dismiss
                   denied 2023; settled 2024-11-20 (~$2.275M, product changes): settled, not adjudicated
  shape            the instrument or the sample sits where measuring is easy, and the result is applied to everyone
```

## Absorbed cost: when prevention works, the record shows nothing (2026-12-07)

```text
owner [OBSERVED, voice 16:00]   "I have never missed a delivery ... I deliver in all of these things on time. So that
                                is the result of the way that I prepare for every single outlook of every single
                                case." And: "when you are prepared for these kind of things, nothing does show up in
                                the records."
reading [DERIVED]               an on-time record can be read as "the routes are fine". Preparation and exposure costs
                                (kit, planning, body, judgment) may not appear in the delivery record; their size and
                                the losses they avoided are unmeasured here (GPT WO-X28 E: narrowed). A clean
                                outcome column is not evidence of a low hazard; it can be evidence of an absorbed
                                one. Same shape as the airport: the record is taken where the cost does not land
named elsewhere [NC, Claude's   "John Henryism" (Sherman James): high-effort coping that beats the odds, with the
 recall]                        cost appearing later in the body (blood pressure); "weathering" (Arline Geronimus):
                                sustained load wearing bodies down while other records look normal. Both documented
                                in Black communities in the US; primary texts to read (WO-X24-AISHA-C, next order)
to measure                      per-stop: what the worker's preparation absorbed (gear, heat, hours, rescues), dated;
                                the stake tool's error_borne_by: WORKER for what she reports carrying; other parties'
                                share UNKNOWN (more than one bearer possible); which records reach the decider: to check
```

## Buffers sized by the carried record (2026-12-07)

```text
owner [OBSERVED, voice 16:1x-16:21]
  consequence   "the consequences ... borne the most heavy in the rural areas ... with no outside help. So ...
                if the freeze ... could get up to negative 50 ... at any given year, that means the pipes have to be
                designed or your water freezes and your family, your neighbors, everybody goes without water."
  carried       "The authorities said that the information was not supposed to happen or could never happen, and
                yet it did. And so those are the stories that we carry through. And that is why we build and design
                to those kind of standards instead of what anybody says."
  buffer        "our idea of planning or the amount of buffer we give ourselves ... is going to be very different from
                those that are used to ... nice, comfortable offices ... But it's also the reason why those buffers
                are so important. And what those buffers could teach in a changing environment."
  example       "we carry stories from 1880s talking about ... places that were covered over with snow so much you
                could not get out of your house."
reading [DERIVED]
  where outside help is far, more of a design error is borne locally (household, neighbours, community), so the
  margin is built in up front: pipes below the deepest frost remembered, not the average; a cab kit past the
  forecast (Green Bay). In a sheltered workspace (a physical condition: heated, lit, dry, help nearby; JinnZ2
  projects/core/language-notes.md "Sheltered", owner) the bad night does not reach the work site, so a buffer sized
  for it is not exercised there; a decision rule that scores only normal outcomes can classify it as excess. Sheltered
  and exposed are positions in the system, not moral qualities of the people in them (GPT, correcting its WO-X28 E).
  The exposure conditions of the people who wrote a given rule: UNKNOWN (not documented); which rule a given office
  uses: to check, not presumed. The carried stories she cites record times an official claim
  ("could never happen") was wrong; each account keeps its own place and time. Her practice: design past the
  average toward the extremes remembered, revised when a worse one comes (a practice she describes, not a numerical
  method for every structure). ASCE 7-28 and NOAA Atlas 15 add non-stationarity in specific places (WO-X22); which
  earlier editions handled change, and how: not surveyed here (GPT WO-X28 E: narrowed from "only now")
documented 1880s winters on the northern plains, candidates for the stories' kind [NC, Claude's recall, to source]
  the 1880-81 winter in Dakota Territory (trains stopped for months; De Smet); the January 1888 blizzard across
  Dakota Territory and Nebraska. Not claimed as the owner's stories; these are written records of the same kind of
  event, to set beside them
to source  NWS and state climatology records of 1880s snow depth and duration in the Upper Midwest; frost depth
           design rules (state plumbing codes) vs the deepest frost observed
sourced (WO-X29: Kimi and Indus, 2026-12-07; [C], their source texts filed in JinnZ2 dispatch/returns/WO-X29)
  1880-81   1880-10-15 to about 1881-04-11; De Smet cut off by rail 114 days; drifts 15-25 ft; coldest winter on
            record at Omaha; no station snow-depth series exists (missing, not reconstructed) (Kimi)
  Jan 1888  12 Jan: 4-12 in new snow, month-end cover 4-24 in, drifts 5-20 ft (drifts are not depth); Bismarck
            -37 F (Kimi, Indus). DISPUTED, both kept (Indus WO-X31 E): Huron "+40s F morning to -27 F night" (Kimi:
            Census Bureau story) vs Signal Service noon +20 F, 10 PM -17 F, overnight -28 F (Indus; a +40s reading
            that day belongs to Gibson, Kansas); "-58 F at Neche" (Kimi: press dispatch) vs Indus: that figure met
            dated February 1936; the storm's lowest reading in Indus's sources -56.8 F at Poplar River
  codes     MN: water service 12 in below maximum frost, burial to 72 in (Zone I) (Kimi; Indus: 54-72 in by zone);
            WI: 48 in or deeper frost penetration, table to 10 ft in gravelly sand; ND: sized to the AVERAGE local
            frost (UPC 609.1 as adopted; state amendments repealed 2020) (Kimi)
  observed  MN 95 in (2014, MnDOT Otter Tail sensors, which max out at 96 in): about 2 ft past the 72 in burial;
            Wausau's 8-ft water main froze in 2014; Carrington ND's 8-ft main broke in 2019 (Kimi). Indus: deepest
            observed frost UNKNOWN on its own read (MnDOT frost/thaw data named, not fetched)
  physics   frost depth follows the air-freezing index and is reduced by deep snow cover, which insulates; a cold,
            snowy winter like Jan 1888 is a poor candidate for record frost [DERIVED, Indus, NC]. Record frost came
            in 2014 and 2019 (above), not from the 1880s stories' kind of winter
  reading   MN anchors its code to the maximum frost, ND to the average: same model-code family, opposite statistical
            anchor (Kimi). The observed record has run past both
```
