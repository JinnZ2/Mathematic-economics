<!-- SPDX-License-Identifier: CC0-1.0 -->
# field_vs_desk: the same week, in the same units, in a cab and at a desk

Status: PROPOSED, 2026-12-07. Co-authored (Kavik + Claude). `field_vs_desk.py` (stdlib) prints its assumptions before
its results; output in `output_2026-12-07.txt`. Order-of-magnitude engineering estimates, not measurements. The year
is a CONSTRUCTED season profile until station normals for a route replace it; office figures are [NC].

Owner, voice 2026-12-07: "the most blasé energy accounting aspect. So when they compare my job with an office job,
somebody who is in the field actually living these conditions for this many hours versus somebody writing about
these conditions from outside." And: "about how much time I get at home ... for social maneuvering or ... scheduling
appointments or doctor's visits or ... errands ... so many things that people take for granted and yet are a massive
amount of my constraints."

```text
                                 cab                                   desk
hours in the workplace           120 h/week (70 on duty, 50 off duty   40 h/week
                                 in the same box)
climate held                     -50 F to 100+ F, humid unless frozen  building, about 21 C
heat moved per year (mid)        about 8,600 kWh (7,500-9,800 over     1,560-3,120 kWh at design load all
                                 the shell-area band)                  hours (an upper bound) [NC]
who pays                         fuel for the truck; when the heat is  the building's bill
                                 not run, the deficit is unsupplied
                                 and the person bears the exposure
body's share at -35 C            3.6%; asleep needs about 10 clo       not applicable
volume per person                4-6 m3, answering for 115 m3 of cargo  not compared
water carried in and out         12.5-15 L over the 120 h              not applicable
awake and not working            32 h/week (2 home days, before travel  67 h/week
                                 to the truck)
at home at all                   48 h of 168                           123 h of 168
business hours reachable         0 h if home days fall on a weekend;   0 h without leave, but in town every
                                 up to 16 h if on weekdays             weekday
thermal cycles on the equipment  one per drop (cool down, start up):   near steady state, on the building's
                                 at -35 C a full cycle is about 120 K, maintenance budget
                                 against a 50 K cycle about 5.3x (SnPb,
                                 n 1.9) or 10.2x (SAC305, n 2.65) [NC],
                                 each against its own 50 K baseline;
                                 a board MAY pass its dew point on a
                                 cold start (needs board temperature)
heater and APU hours             each hour spent now is gone for the   not applicable
                                 night it is needed (owner)
gating sensors in series         start only if all N read good: r^N;   a failed sensor = a service ticket in a
                                 at r = 0.99 per cold start, 20        heated building
                                 sensors start 82% of the time, 40
                                 start 67% [illustrative; assumes the
                                 gates fail independently]; a failed
                                 start in deep cold leaves the person
                                 to supply the heat
insulation upgrade               halving U halves the shell term at    not applicable
                                 most; fresh air is untouched; at -35 C
                                 breathing air alone takes more heat
                                 than the body makes, so no insulation
                                 lets the body hold the cab
                                 crossover: fresh air alone outruns
                                 the body below -22 C awake (125 W),
                                 below -7.5 C asleep (80 W); Kimi's
                                 inputs: -16..-22 C (WO-X16, CARRIED)
time until help                  UNKNOWN per route; up to 5 days       minutes, in town
                                 (owner); at -35 C about 406 kWh net
                                 over 5 days awake (411 asleep), from
                                 fuel on board, or not supplied; the
                                 body at rest (80 W) makes about 10
                                 kWh in 120 h (one basis each: Kimi,
                                 WO-X18 A1)
provisioning (owner, first-hand) five days of food and drink loaded   kitchen and stores by car,
                                 Friday at departure, or a deviation   unpriced shower at home
                                 to a truck-accessible stop (engine
                                 off: one more cool-down and start;
                                 paid shower; captive prices: a truck
                                 fits fewer places than a car)
contract-limited repair          only listed vendors: added distance   facilities staff on site
                                 and hours UNKNOWN; VOID, never zero
the downstream chain             no delivery -> rural workforce not    not applicable
                                 supplied -> mines, mills, timber and
                                 farms lose their operators; which
                                 inputs come from rural areas: UNKNOWN
```

Corrected after WO-X18 (GPT, Indus, Grok): the printed assumptions and payer line now match the README (Indus);
"captive pricing" narrowed to few alternatives, the price gap unmeasured (GPT, Indus); the OSHA question answered
by the 2007 preamble: extraordinary clothing for unusually severe weather is the employer's cost, artificial cold
(freezers) is outside the weather exception; open: whether -50 F here is "unusually severe" (GPT, Indus; Grok read
the rule without the preamble); heat recovery measured on a truck cab (Aalto 2022, via Indus) and its effect on the
crossover; DEF behaviour in cold, no rate found; parking density per state (FHWA); a 2013 price basket, n = 1.

What this corrects in the as-received page (`../as_received_cab/AUDIT_2026-12-07.md`): the year is seasons, not
fifty-two coldest weeks (B1); desk and cab on one scale, so no claim that the desk uses more (B2); volume over volume,
19-29 : 1 (B3); shell area as a band (B4); a resting body at 80 W (B5); water over all 120 h (B6). Added: summer,
with heat and the moisture the ventilation brings in to remove (98% relative humidity at dawn, peak heat in the
afternoon, at different hours); and the time account.

Added after the owner's voice note (09:53): the reliability account, thermal cycles per drop, condensation on
each cold start, heater hours as a spent reserve. Drops per day are UNKNOWN; 4, 8, 12 are shown only for the shape.

Corrected after WO-X16 (GPT, Indus, Grok): heating 18 C and cooling 24 C now a deadband (setpoints; with 125 W internal gain the outdoor band needing nothing
is about 16-22 C, Indus WO-X17; RH not controlled inside it, GPT WO-X17), not a switch on outdoor
temperature; sun only on summer days; humidity ratio from vapour pressure (ASHRAE Fundamentals Ch.1); solder exponent
shown for SnPb 1.9 and SAC305 2.65 (at 120 K: 5.3x and 10.2x their own 50 K baselines, ratio 1.93; the earlier
"1.75x" and "6x" were pre-fix figures, GPT and Indus, WO-X17); condensation on a board
"possible", needing the board's own temperature; r^N marked as an independence assumption; the five-day wait's heat
marked as fuel or an unsupplied deficit, not "the body" (80 W makes about 10 kWh in 120 h); the clo figure marked as
a dry-resistance estimate, not a safety rating; "no cab near U 0.1 is known here", not "does not exist". The year
total moved from about 9,300 to about 8,600 kWh.

Added after Aisha (WO-X16): who can refuse (alternative income beside every cost row), and what a fair comparison
still lacks (pay per hour of presence, health outcomes, who pays, exit cost, desk-side costs, variation), all
UNKNOWN until sourced; the time account now prints its sleep, commute and business-hour assumptions beside its numbers.

Not modelled: wind; a running reefer beside the sleeper; outdoor hours at pre-trip, fuelling and unloading (UNKNOWN);
travel to the truck (UNKNOWN); whether a float route's home days are known far enough ahead to book (UNKNOWN); real
cab geometry and U-value; office occupancy density and load per m2 (assumed, [NC]).
