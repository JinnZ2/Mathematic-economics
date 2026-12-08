#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0
"""field_vs_desk.py - the same person-hours, in the same units, in a sleeper cab and at an office desk.

Co-authored (Kavik + Claude), 2026-12-07. Stdlib only. Order-of-magnitude engineering estimates, not measurements.
Every assumption prints before its result. Corrects the as-received page (../as_received_cab, AUDIT_2026-12-07.md):
a year is seasons, not the coldest week (B1); office and cab on one scale (B2); volume over volume (B3); shell area
as a band (B4); a resting body at BMR (B5); water over the whole 120 h (B6). Adds summer: heat and moisture to remove.

Owner, voice 2026-12-07: post "the most blase energy accounting ... when they compare my job with an office job,
somebody who is in the field actually living these conditions for this many hours versus somebody writing about
these conditions from outside." And: "it gets up to ... over 100 ... 98% humidity in the summer ... If it's not
below 32 degrees, then it's humid." (Peak heat and peak humidity at different hours of the day.)

Run: python3 field_vs_desk.py
"""
import math

CP_AIR, H_FG, RHO = 1005.0, 2.45e6, 1.25     # J/kg.K; J/kg latent heat of water; kg/m3 (taken constant)
# ---- the box (as received; area as a band, B4) ----
A_SHELL = (18.0, 21.0, 24.0)      # m2: as received / mid / a box with the page's own floor and 2.1 m headroom
U = 3.0                            # W/m2.K mid of the received band 2-4
CAB_M3, CARGO_M3 = (4.0, 6.0), 115.0
VENT_M3_H = 9.0
T_IN_WINTER, T_IN_SUMMER, RH_IN = 18.0, 24.0, 0.50
SOLAR_W = 600.0                    # W absorbed through glass and roof in summer sun, parked [NC: not measured]
BMR, LIGHT = 80.0, 125.0           # W
# ---- the year (CONSTRUCTED profile: replace with station normals for the route) ----
# (label, ambient C, relative humidity, hours of the 120-h week spent at that ambient, weeks per year)
SEASONS = [   # sun: W absorbed while parked; only the summer day carries it (other seasons' sun UNKNOWN, taken 0)
    ("deep winter  -50..-20 F", -35.0, 0.70, 120, 8, 0.0),
    ("winter        -20..20 F", -15.0, 0.75, 120, 14, 0.0),
    ("shoulder       20..50 F",   3.0, 0.85, 120, 12, 0.0),
    ("mild           50..75 F",  18.0, 0.90, 120, 10, 0.0),
    ("summer day    75..100+ F", 33.0, 0.60, 60, 8, SOLAR_W),  # afternoon heat, humidity lower at peak heat
    ("summer night/dawn  humid", 22.0, 0.98, 60, 8, 0.0),      # the 98% reading comes at dawn; no sun
]
DAYS, ON_DUTY = 5, 70
# driver type is its own variable (owner, voice 2026-12-07 13:39: "if you're accounting this for your average driver
# and they have a dedicated route, that's one thing ... if you're doing it for a float driver, that has to be its own
# little variable"). Shapes only; every number UNKNOWN until sourced.
DRIVER_TYPES = {
    "DEDICATED": {
        "route set": "one known route",
        "exposure basis": "that route's own weather, all days",
        "kit sized to": "that route's worst night",
        "selection on bad days": "none beyond the route",
    },
    "FLOAT": {
        "route set": "any route in the region that comes open",
        "exposure basis": "weighted toward the worst days: call-offs cluster when it is too cold or the gear is"
                          " missing, and the float driver fills them (owner, voice 13:38)",
        "kit sized to": "the worst place on any route that can be assigned (Grand Forks to the cold pockets)",
        "selection on bad days": "positive: the open routes are the bad-weather routes [owner VOICE; rate UNKNOWN]",
    },
}
# ---- the desk (assumptions with no source in hand: [NC]) ----
OFFICE_W_PER_M2 = (50.0, 100.0)    # building heating or cooling delivered per floor m2 at design conditions [NC]
OFFICE_M2_PER_PERSON = 15.0        # [NC]
DESK_H, COMMUTE_OUTDOOR_H = 40, 2  # h/week at the desk; h/week exposed outdoors [NC]
# ---- the rest of the week (owner, voice 2026-12-07 09:51: time at home, for people, for appointments and errands)
WEEK_H, SLEEP_H_PER_DAY = 168, 8.0
DESK_COMMUTE_H = 5.0               # h/week [NC]
YARD_TRAVEL_H = "UNKNOWN"          # h/week getting to and from the truck: not stated
BUSINESS = (9, 17)                 # the hours offices, clinics and counters are open, Mon-Fri [NC]


def p_sat(t_c):
    """saturation vapour pressure, kPa (Magnus)"""
    return 0.61094 * math.exp(17.625 * t_c / (t_c + 243.04))


def w_air(t_c, rh):
    """humidity ratio, kg water / kg dry air: W = 0.622 p_v / (P - p_v), p_v = RH * p_sat (ASHRAE Fundamentals
    Ch.1; corrected from RH * W_sat after GPT, WO-X16 A2a)"""
    pv = rh * p_sat(t_c)
    return 0.622 * pv / (101.325 - pv)


def t_dew(t_c, rh):
    """dew point, C (Magnus)"""
    g = math.log(rh) + 17.625 * t_c / (t_c + 243.04)
    return 243.04 * g / (17.625 - g)


def load(t_out, rh_out, area, sun=0.0):
    """watts to add (+) or remove (-) with setpoints 18 C (heating) and 24 C (cooling): a deadband, not a switch on
    outdoor temperature (GPT, WO-X16 A2b). Returns (net watts, latent watts removed). With 125 W of internal gain the
    OUTDOOR band that needs nothing is about 16-22 C, not 18-24 (Indus, WO-X17 A1-f1). Inside the deadband humidity
    is not controlled: RH floats; a held 50% RH would need its own moisture balance (GPT, WO-X17 A1-01)."""
    m = VENT_M3_H / 3600.0 * RHO
    k = area * U + m * CP_AIR
    gains = LIGHT + sun
    heat = k * (T_IN_WINTER - t_out) - gains
    if heat > 0:
        return heat, 0.0
    latent = m * max(0.0, w_air(t_out, rh_out) - w_air(T_IN_SUMMER, RH_IN)) * H_FG
    cool = k * (t_out - T_IN_SUMMER) + gains + latent
    if cool > 0:
        return -cool, latent
    return 0.0, 0.0


def main():
    print("ASSUMPTIONS")
    print(f"  shell {A_SHELL[0]:.0f}/{A_SHELL[1]:.0f}/{A_SHELL[2]:.0f} m2, U {U} W/m2K, vent {VENT_M3_H} m3/h, "
          f"setpoints {T_IN_WINTER:.0f} C heat / {T_IN_SUMMER:.0f} C cool (outdoor no-load band about 16-22 C with the body's"
          f" 125 W; RH not controlled inside it), sun {SOLAR_W:.0f} W summer days only [NC]")
    print(f"  body {LIGHT:.0f} W awake-light-work, {BMR:.0f} W at rest | office {OFFICE_W_PER_M2[0]:.0f}-"
          f"{OFFICE_W_PER_M2[1]:.0f} W/m2 x {OFFICE_M2_PER_PERSON:.0f} m2/person [NC]")
    print("  year: CONSTRUCTED season profile (hours, weeks), not station normals; replace for a real route\n")

    print("THE SAME WEEK, TWO WORKPLACES")
    print(f"  in the workplace      cab {DAYS*24} h/week ({ON_DUTY} on duty, {DAYS*24-ON_DUTY} off duty in the same box)"
          f" | desk {DESK_H} h/week")
    print(f"  volume per person     cab {CAB_M3[0]:.0f}-{CAB_M3[1]:.0f} m3 | cargo answered for {CARGO_M3:.0f} m3 "
          f"-> {CARGO_M3/CAB_M3[1]:.0f}-{CARGO_M3/CAB_M3[0]:.0f} : 1 (m3 over m3)\n")

    print("THE YEAR, BY SEASON (mid shell area)    + = heat to add, - = heat to remove")
    print(f"  {'season':<27}{'ambient':>8}{'RH':>6}{'cab load':>10}{'latent':>8}{'h/yr':>7}{'kWh/yr':>9}"
          f"{'desk W':>14}")
    tot = 0.0
    for name, t, rh, h_wk, wk, sun in SEASONS:
        w, lat = load(t, rh, A_SHELL[1], sun)
        hrs = h_wk * wk
        kwh = abs(w) * hrs / 1000
        tot += kwh
        desk = f"{OFFICE_W_PER_M2[0]*OFFICE_M2_PER_PERSON:.0f}-{OFFICE_W_PER_M2[1]*OFFICE_M2_PER_PERSON:.0f}"
        print(f"  {name:<27}{t:7.0f}C{rh:6.0%}{w/1000:9.2f}kW{lat:7.0f}W{hrs:7d}{kwh:9.0f}{desk:>14}")
    yr_h = sum(x[3] * x[4] for x in SEASONS)
    print(f"  total over {yr_h} h in the box: {tot:,.0f} kWh/yr moved to hold the cab (mid area)")
    lo = sum(abs(load(t, rh, A_SHELL[0], sun)[0]) * h * wk for _, t, rh, h, wk, sun in SEASONS) / 1000
    hi = sum(abs(load(t, rh, A_SHELL[2], sun)[0]) * h * wk for _, t, rh, h, wk, sun in SEASONS) / 1000
    print(f"  band over shell area {A_SHELL[0]:.0f}-{A_SHELL[2]:.0f} m2: {lo:,.0f}-{hi:,.0f} kWh/yr\n")

    print("THE DESK, SAME UNITS")
    d_lo = OFFICE_W_PER_M2[0] * OFFICE_M2_PER_PERSON * DESK_H * 52 / 1000
    d_hi = OFFICE_W_PER_M2[1] * OFFICE_M2_PER_PERSON * DESK_H * 52 / 1000
    print(f"  {d_lo:,.0f}-{d_hi:,.0f} kWh/yr per occupant at design load all {DESK_H*52} h (an upper bound: buildings run "
          "below design most hours)")
    print("  the 15 m2/person above is [NC]; CBECS 2018 offices imply about 47 m2 per worker counting common space (Indus,")
    print("  WO-X19), so the line above under-counts the desk. Three readings of CBECS, each its own basis [CARRIED]:")
    print("    site energy per worker, all end uses        9,759 kWh/yr (Indus: 33.3 MBtu/worker; 1.13x the cab's figure)")
    print("    of which space heating 30% + ventilation 20% 4,880 kWh/yr (Indus)")
    print("    heating only at 15 m2/person                 0.9-1.7 MWh/yr (Kimi); at 100 ft2: 589 heating, 1,923 total (GPT)")
    print("  not the same quantity as the cab row: site energy bought vs heat moved; the comparison needs one basis (T2,")
    print("  WO-X19). On the payer the readings agree: the desk's heat is a premises bill")
    print("  who pays: desk -> the building's bill; cab -> fuel bought for the truck; when it is not run the deficit is")
    print("  unsupplied and the person bears the exposure (the body does not pay it: Indus, WO-X18)\n")

    print("THE BODY'S SHARE, WHEN THE HEAT IS NOT RUN")
    for name, t, rh, *_ in SEASONS:
        if t < T_IN_WINTER - 1:
            clo = 1.8 * (33.0 - t) / BMR / 0.155
            share = LIGHT / (load(t, rh, A_SHELL[1])[0] + LIGHT)
            print(f"  {name:<27} body covers {share:5.1%} of the cab's gross loss; asleep (80 W) needs about {clo:4.1f} clo")
    print("  (winter sleeping bag 3-5 clo, expedition 6-8; at rest the body makes BMR, not working output)")
    print("  the clo figure is a dry-resistance estimate: radiation, evaporation, contact and breathing losses are not")
    print("  in it; it is not a sleeping-bag safety rating or a survivability limit (GPT, WO-X16 A1)\n")

    print("THE REST OF THE WEEK (time, not heat)")
    print(f"  assumptions: sleep {SLEEP_H_PER_DAY:.0f} h/day both sides; desk commute {DESK_COMMUTE_H:.0f} h/week [NC]; travel to"
          f" the truck {YARD_TRAVEL_H}; {7-DAYS} home days; business hours Mon-Fri {BUSINESS[0]}-{BUSINESS[1]} [NC]")
    home_days = 7 - DAYS
    drv_awake_home = home_days * (24 - SLEEP_H_PER_DAY)
    desk_awake_off = WEEK_H - DESK_H - DESK_COMMUTE_H - 7 * SLEEP_H_PER_DAY
    biz_day_h = BUSINESS[1] - BUSINESS[0]
    print(f"  awake and not working   driver {drv_awake_home:.0f} h/week (2 home days, before travel to the truck: "
          f"{YARD_TRAVEL_H}) | desk {desk_awake_off:.0f} h/week")
    print(f"  at home at all          driver {home_days*24} h of 168 | desk {WEEK_H - DESK_H - DESK_COMMUTE_H:.0f} h of 168")
    print(f"  business hours reachable (when appointments, offices and counters are open, Mon-Fri {BUSINESS[0]}-{BUSINESS[1]}):")
    print(f"    driver, home days on a weekend: 0 h | home days on weekdays: up to {home_days*biz_day_h} h"
          " (a float driver's home days move; which, UNKNOWN week to week)")
    print(f"    desk: 0 h without leave, but in town: a lunch hour or a late start reaches a counter the same day")
    print("  a scheduled appointment needs a known day: whether a float driver knows home days far enough ahead: UNKNOWN")
    print("  people: the driver's social hours are the 2 home days; the desk worker has evenings every day")

    print("  THE OWNER'S WEEK, first-hand (voice 2026-12-07 12:02): out 'Friday morning, very early'; ending 'Tuesday night")
    print("  if I get to end Tuesday night, if I don't work Wednesday ... to get the 34 hours before I start on Friday")
    print("  again ... the rest of the time I am responsible for the truck and whatever trailer it is put up on.'")
    print("  clock times are bands [NC]: end Tue 18:00-24:00, depart Fri 02:00-06:00")
    def window(end_day, end_h, dep_h):            # hours from end (day index, Tue = 1) to Friday (day 4) departure
        return (4 - end_day) * 24 - end_h + dep_h
    for label, end_day in (("ends Tuesday night", 1), ("works Wednesday too", 2)):
        lo, hi = window(end_day, 24, 2), window(end_day, 18, 6)
        fits = "fits" if lo >= 34 else ("fits only at the wide end" if hi >= 34 else "does not fit")
        print(f"    {label:<20} home window {lo}-{hi} h; the 34-h restart {fits}; responsible for truck and trailer "
              f"{168 - hi}-{168 - lo} h of 168 [DERIVED]")
    print("    home days fall Wednesday-Thursday, weekdays: business hours reachable Thursday, and Wednesday only if it")
    print("    is not worked [DERIVED from the stated days]")
    print("    the 34 h is a federal reset of the on-duty clock (off duty, 34 consecutive hours) [CARRIED]; it is rest")
    print("    required by rule, counted inside the home window, not added to it")
    print("    'responsible' is not 'on duty': off-duty hours away from home still carry custody of truck and load")
    print("    (owner); for the desk worker, custody after hours: UNKNOWN per job (Claude, PROPOSED as the same-scale row)\n")

    print("THE RELIABILITY ACCOUNT: every hour and every cycle spends equipment life")
    print("  owner, voice 2026-12-07 09:53: every hour on the APU or bunk heater is an hour it will not be reliable;")
    print("  condensation comes and goes with each on and off; the truck cools at every delivery and heats again at")
    print("  start-up, compounding over the drops in a day; using the heat now spends it for the night it is needed")
    drops = "UNKNOWN"
    print(f"  drops per day: {drops} (shown for 4, 8, 12 to see the shape; not her numbers)")
    t_op = 85.0                      # C engine coolant / electronics bay near the engine, warm [NC]
    for name, t, rh, *_ in SEASONS[:3]:
        dT = t_op - t
        dew_in = t_dew(T_IN_WINTER, 0.40)
        cond = "possible" if t < dew_in else "no"
        rel = (dT / 50.0) ** 1.9     # Norris-Landzberg / Coffin-Manson proxy, n 1.9 (SnPb solder)
        rel_sac = (dT / 50.0) ** 2.65  # n 2.65 for SAC305 lead-free solder (Indus, WO-X16 A)
        print(f"  {name:<27} cycle {dT:5.0f} K | damage per cycle x{rel:4.1f} (SnPb, n 1.9) to x{rel_sac:4.1f} (SAC305,"
              f" n 2.65) of a 50 K cycle | condensation on a cold board: {cond} (needs the board's own temperature)")
        print(f"  {'':<27} cycles/week at 4, 8, 12 drops/day x {DAYS} days: {4*DAYS}, {8*DAYS}, {12*DAYS}"
              f" -> x{4*DAYS*rel:5.0f}, x{8*DAYS*rel:5.0f}, x{12*DAYS*rel:5.0f} 50-K-cycle equivalents (SnPb)")
    print("  cycle depth assumes a full cold soak; a short drop cools only partway (how far, per stop length: UNKNOWN);")
    print("  exponents: SnPb about 1.9, SAC305 about 2.65 (Indus, WO-X16; NASA PEM guidelines via GPT); a delta-T power")
    print("  law is a proxy that depends on material, dwell, ramp and failure mode; 85 C coolant is not the board's")
    print("  temperature; a service interval is not a failure life (GPT, WO-X16 A2c). Shape, not a life")
    print()
    print("THE SENSOR ACCOUNT: gating sensors in series (owner, voice 2026-12-07 09:54)")
    print("  'if the sensor says ... I can't turn on the truck ... If the DEF sensor is out, I can't turn on the truck. So")
    print("  the truck becomes a cold block of steel, and I have to try to warm the truck in other ways so that the fuel")
    print("  doesn't freeze ... every added sensor in conditions like this add to the load that I have to balance'")
    print("  ('depth' in the voice transcript read as DEF, the exhaust fluid sensor: Claude's reading of the dictation)")
    print("  if each of N sensors can block a start, the truck starts only if all N read good: P(start) = r^N")
    print("  r^N assumes the sensors fail independently (NIST series model); if they fail together (one cold soak, one")
    print("  wet harness) the joint chance differs, and non-sensor causes are not in it (GPT, WO-X16 A2d)")
    print(f"  {'r per cold start':<18}" + "".join(f"{'N='+str(n):>9}" for n in (5, 10, 20, 40)))
    for r in (0.999, 0.995, 0.99, 0.98):
        print(f"  {r:<18}" + "".join(f"{r**n:9.1%}" for n in (5, 10, 20, 40)))
    print("  r falls in the cold (condensation on connectors, contraction, frozen fluid around a probe) [NC: no failure")
    print("  data per temperature in hand]. Values above are illustrative, not measured rates")
    print("  a failed start at -35 C: no engine heat -> fuel near its cloud and gel points (diesel blend dependent, [NC])")
    print("  -> the person supplies the heat by other means, on their own body and time, until the truck runs")
    print("  design point: an interlock that stops on a sensor fault is 'fail-safe' for the machine; in deep cold the")
    print("  stopped state is not a safe state for the person in it. Each added independent gate with the same r multiplies")
    print("  the chance of STARTING by r, so the chance of a stopped state, 1 - r^N, grows (GPT, WO-X17: it is the start")
    print("  probability that multiplies, not the failure); fully shared-cause gates would not compound. Who carries the")
    print("  stopped state is the driver, not the sensor's designer")
    print("  DEF in cold [CARRIED, Indus and GPT, WO-X18]: DEF freezes near -12 C and the SCR system is designed to freeze")
    print("  and thaw, its tank heated by engine coolant (NHTSA TSB MC-10175592); level monitors do not run below 4 C, and")
    print("  ice or crystals set false low-level codes as the tank thaws (Stellantis TSB 18-034-21); a failed quality")
    print("  sensor can derate the engine until the truck is undrivable (CARB field evaluation 2020: one no-start at")
    print("  1,570 miles, DEF heater code). A failure or no-start RATE by ambient temperature: NONE_FOUND (all three)")
    print("  desk equivalent: a failed office sensor means a service ticket in a heated building\n")
    print("  heater hours: each hour run is an hour off its service interval (500 h = about 4 weeks at 120 h/week)")
    print("  the trade, per night: run it (spend reliability, and the condensation cycle on its boards) or absorb the")
    print("  cold in the body and keep the heater for the night it cannot be done without")
    print("  desk equivalent: building plant runs near steady state; no daily cold-soak cycle on the occupant's")
    print("  equipment; its wear is on the building's maintenance budget, not the occupant's night\n")

    print("WHAT AN INSULATION UPGRADE CAN AND CANNOT DO (owner, voice 2026-12-07 09:58: 'this has a bunk heater, this")
    print("has insulation ... that's great, but the physics of it still doesn't change')")
    print(f"  {'season':<27}{'mid U=3':>10}{'U=1.5':>9}{'U=0.75':>9}   U for the body alone (125 W) to hold 18 C")
    m = VENT_M3_H / 3600.0 * RHO * CP_AIR
    for name, t, rh, *_ in SEASONS[:3]:
        dT = T_IN_WINTER - t
        cells = []
        for u in (3.0, 1.5, 0.75):
            cells.append(f"{(u * A_SHELL[1] * dT + m * dT) / 1000:8.2f}kW")
        u_need = (LIGHT - m * dT) / (A_SHELL[1] * dT)
        need = f"{u_need:.2f} W/m2K" if u_need > 0 else "none: unrecovered ventilation alone exceeds the body"
        print(f"  {name:<27}{cells[0]:>10}{cells[1]:>9}{cells[2]:>9}   {need}")
    t_cross = T_IN_WINTER - LIGHT / m
    t_cross_rest = T_IN_WINTER - BMR / m
    print(f"  crossover [DERIVED]: below {t_cross:.0f} C outside, unrecovered fresh air ({VENT_M3_H} m3/h) alone takes more heat than")
    print(f"  the body makes AWAKE at light work ({LIGHT:.0f} W); ASLEEP ({BMR:.0f} W) the same model crosses at {t_cross_rest:.1f} C")
    print("  (Indus, GPT, WO-X17: name which body). Below the crossover no U at all lets that body hold the cab, and the")
    print("  vent term, not the shell, is the term that binds. Kimi (WO-X16, CARRIED, its own inputs): crossover -16..-22 C; U needed 0.07-0.11 W/m2K against")
    print("  about 0.6 for an aerogel panel. Different inputs from the rows above; both kept, not reconciled")
    print("  halving U halves the shell term; the ventilation term (fresh air to breathe) does not move. No cab with")
    print("  glass, doors and seams near U 0.1 is known here [NC: not a proof that none can exist]; heat-recovery")
    print("  ventilation would shrink the vent term (GPT, WO-X16 A2e). Insulation lowers the bill; it does not remove")
    print("  the need for bought heat")
    print("  heat recovery [CARRIED, Indus WO-X18: Aalto University thesis 2022, measured on a Scania R20H cab in a climate")
    print("  chamber]: exhaust ventilation was 7-42% of heat loss; an air-to-air recovery unit cut heating load 20-53%, with")
    print("  1.7-3.3x the electrical draw. No OEM fitting found (GPT, Grok, Indus). On this model, sensible effectiveness")
    for eta in (0.3, 0.5):
        print(f"    eta {eta}: crossover awake {T_IN_WINTER - LIGHT / (m * (1 - eta)):.0f} C, asleep "
              f"{T_IN_WINTER - BMR / (m * (1 - eta)):.0f} C [DERIVED; ignores fan power, frost, shell]")
    print("")

    print("WHEN NOTHING AROUND THE TRUCK WORKS (owner, voice 2026-12-07 09:58)")
    print("  'when I'm delivering to these areas, there's nobody that's going to come and save me ... if they are coming")
    print("  to save me, they're going to be five days ... only certain people can come and help you if you have a tire")
    print("  blowout' ")
    w35 = load(-35.0, 0.7, A_SHELL[1])[0]
    print(f"  time until help          UNKNOWN per route; owner: help 'going to be five days' on these routes (voice,")
    print(f"                           09:58); the five-day work stretch (12:01) is a different quantity (GPT, WO-X18).")
    print(f"                           For a five-day wait at -35 C the cab still needs")
    print(f"                           {w35/1000:.1f} kW net: {w35*120/1000:,.0f} kWh over 5 days. The body cannot supply it:")
    w35_rest = w35 + LIGHT - BMR                 # same cab, the person asleep: 45 W less internal gain
    print(f"                           at 80 W it makes about {BMR*120/1000:.0f} kWh in 120 h; asleep the net is {w35_rest*120/1000:,.0f} kWh"
          " (one basis per line, GPT WO-X17); the rest comes from fuel on")
    print("                           board, or is not supplied and the cab and the person cool (GPT, WO-X16 A2f)")
    print("  communities, same scale (WO-X19 F; Aisha's rows) [CARRIED]")
    print("    grocery distance   USDA ERS 2010, nearest large grocery: all US median 0.8 mi, tribal areas 3.3 mi; 80th")
    print("                       percentile 2.2 vs 9.9 mi (Indus). Clinic, repair shop, fuel in hours, beside non-Native")
    print("                       towns of the same size: UNKNOWN (no matched source; GPT, Indus, Grok)")
    print("    hospital time      Alaska ACCAP modelled multimodal time, e.g. Aleknagik 43 min, Allakaket 2 h, Adak")
    print("                       'unreachable' in the model network (GPT); a model, not a rescue clock")
    print("    collective cost    Alaska: search and rescue costs reimbursable by the state (AS 18.60.130); the labour is")
    print("                       community volunteers and village public safety officers, in no budget line (GPT, Indus)")
    print("    seasonal skill     recognized as observation and credit (Sea Ice for Walrus Outlook with Native ice")
    print("                       observers: GPT), as curriculum, not as pay (Indus)")
    print("  FIELD CASES, first-hand (owner, voice 2026-12-07 15:00-15:04) [OBSERVED, owner]")
    print("    Fargo, about two winters ago: three days stuck in a blizzard at -20 F; the DEF system would not regen, warned it")
    print("      would fail, and shut the truck off. 'My warmth kept my truck alive and able to turn back on and do its regen'")
    print("      - with gear 'way beyond its ratings' she warmed the system until it registered DEF. Help for a forced regen")
    print("      would have had to come from Grand Rapids, in a blizzard, with the roads shut")
    print("    Green Bay, last winter: three days stuck in a blizzard while the roads were plowed out; 'not on the records'")
    print("      date candidate [C, GPT WO-X24 B2]: 2026-03-14..16, NWS Green Bay event report: 26.6 in at the airport, gusts")
    print("      59 mph, whiteouts, tow bans. Not confirmed as her storm")
    print("      what 'not on the records' meant (owner, voice 2026-12-07 16:17) [OBSERVED]: the FORECAST. 'it wasn't supposed")
    print("      to be as bad as what it was ... I planned my route on ... what the snowstorm said it was going to do, and then")
    print("      what ended up happening is what got me stranded in Green Bay for 3 days.' The plan used the published forecast")
    print("      and road information; the storm exceeded it. A route planned to the forecast inherits the forecast's error;")
    print("      the kit sized past it is what covered the gap [DERIVED]. To source: the NWS forecasts (snow totals, wind) issued")
    print("      before the candidate storm vs the observed values (NWS forecast archive, Iowa Environmental Mesonet)")
    print("      first read [C, NWS Green Bay briefing 3 PM 2026-03-13, via oneida-nsn.gov]: storm totals 8-12, 12-18 and 15-20 in")
    print("      by area, 'localized areas to 24+', gusts 35-45 mph; observed at Green Bay airport 26.6 in (second-largest")
    print("      storm on record, WI State Climatology Office) and gusts 59 mph (NWS GRB). Area-wide briefing, not a Green Bay")
    print("      point forecast; the observed values sit above its stated ranges")
    print("      forecast vintages [C, Kimi + Indus WO-X29 A, NWS GRB products]: watch 03-12 ~52 h lead 12-18 in; warning")
    print("      03-13 ~30 h lead 14-24 in (Kimi) / 12-20 in deterministic at 2 days (Indus); blizzard warning added 03-14")
    print("      ~6-21 h before that phase; probabilistic 50-80% for 18+ in at 1.5 days was closest (Indus). Observed: GRB")
    print("      26.6 in (CLI daily sum 27.2, both kept), Wausau 33.8, lakeshore maxima 30-34, drifts 6-10 ft; gust 59 mph")
    print("      GRB. Exceedance holds at the NWS office and 1 SE Green Bay; NOT at two CoCoRaHS city sites (17.3 in low end,")
    print("      Indus): one storm, a 17-27 in spread inside one city. A route planned on the mid-week numbers met about")
    print("      1.5-2x what was forecast at the airport [DERIVED, Kimi]")
    print("      the counterfactual (owner, voice 16:24) [OBSERVED]: other drivers in that storm were 'abandoned in a parking")
    print("      lot'; their companies called motels and arranged pickups 'so that they could go to the motel with whatever they")
    print("      needed'; '911 calls to go pick up a driver because they're cold'; 'people stranded in little boxes like this")
    print("      for three days'. Unprepared, the cost moves to the carrier (motel, transport) and to emergency responders in")
    print("      the same storm [DERIVED]; prepared, it is carried in the cab and no record shows it (CASES: absorbed cost).")
    print("      WI climatology: >160 motorists stuck in Outagamie County; interstates stood for 4-5 h in Jackson County [C]")
    print("      Kimi WO-X24 B2 also dates Green Bay to 2026-03-14..16 (NWS GRB event page: Sat evening to Mon evening)")
    print("      FARGO candidate [R, Kimi: GHCN Fargo Hector AP]: 2025-02-11..13, exactly three days <= -20 F; winter 2023-24")
    print("      had zero such days. ROTHSAY candidate (Kimi): 2025-11-25, NDDOT closed I-94 Valley City-Fargo 'due to icy'")
    print("      roads, MnDOT no-travel advisory Alexandria-Moorhead, Fargo rain then falling temperatures; Rothsay Truck Stop")
    print("      = exit 38. Owner (voice 16:27): 'it could have been a year ago' - what is kept is 'what you can expect")
    print("      because these are the conditions that could harm your life', the constraint, not the date. Leading candidate:")
    print("      2025-11-25 (sequence, closures, exit match): CONFIRMED by the owner, voice 2026-12-07 16:32; the place was")
    print("      never in doubt ('Rothsay, because that was the place that had all of their pipes frozen. That I had to chip")
    print("      the ladies out the door so the ladies could get out'). Her reckoning (voice 16:30): 'last year' = Green Bay,")
    print("      spring 2026; the year before that = 2025. Both Fargo (2025-02-11..13) and Rothsay (2025-11-25) fall in 2025:")
    print("      consistent with her account [DERIVED]")
    print("      exit 37, not 38 (owner, voice 16:30) [OBSERVED]: an incident between 37 and 38 made the road look shut there;")
    print("      she left I-94 at 37, already off the closed freeway, and reached the truck stop at 38 by the local road.")
    print("      Route knowledge used under closure: where the refuge is, and which exit still reaches it [DERIVED]")
    print("      exits 37 and 38 (owner, voice 2026-12-07 20:10) [OBSERVED]: both reach the Rothsay truck stop; the number")
    print("      reads 37 one direction and 38 the other, and the map label can differ from the sign")
    print("    Wisconsin: a tornado that was 'not even on the forecast anywhere'")
    print("    range planned for: the Canadian border to Iowa, the Driftless, North Dakota, South Dakota at times; every event")
    print("      in that range, covered in the cab, with the driver as 'the warmer maintainer of whatever goes wrong'")
    print("    the rescue cost an unprepared truck transfers [DERIVED from her words]: 'if the adaptation is that everybody's")
    print("      going to save you, then you're putting the people's lives that are going to save you ... at risk. Then pretty")
    print("      soon, who's going to save anybody?' A kit sized to the average does not remove the risk; it moves it onto the")
    print("      rescuers, in the same storm, on the same shut roads. In the stake terms: the error lands on OTHERS")
    print("    a DEF interlock built for the machine's compliance stopped the truck at -20 F, within the -40 C ratings; the person")
    print("      was the backup. Event dates and NDDOT/WisDOT closure records for these storms: to source")
    print("    I-94 west-central Minnesota, about two years ago (owner, voice 2026-12-07 15:0x): freezing rain first, then snow")
    print("      on top, then the temperature 'dropped way down'. I-94 shut while she was on it; first safe place: Rothsay")
    print("      (exit 37 to the truck stop at exit 38; see below). The truck stop there had shut: pipes and doors")
    print("      frozen; she helped the staff get out so they could go home. The refuge itself had failed; the driver was")
    print("      the responder. Date: 2025-11-25, CONFIRMED by the owner (voice 2026-12-07 16:32; see the ROTHSAY lines")
    print("      above). This line was first written with date UNKNOWN and candidates Feb 2022, Feb 2023, late Nov 2025;")
    print("      kept as history, superseded (stale line found by GPT, WO-X25)")
    print("    the same day as this record (owner, 2026-12-07): ice through the area, route planned around it, pallets")
    print("      returned for a dock that could not reach anyone, a stuck car pushed out. 'It's like this daily ... all the")
    print("      dates run together'; 'you just have to expect it every winter ... This winter is actually pretty darn good'")
    print("  HOW OFTEN THE ROADS SHUT (closure days per winter) [CARRIED, InForum ~2023-04-07, from NDDOT and MnDOT data;")
    print("    the article's own counts; the DOT day tables were not found (GPT, Indus WO-X24)]")
    print("    winter      I-94 ND                  I-29 ND     I-94 MN Moorhead-Alexandria")
    print("    2020-21     0 (press summary, weather) 0          per-year counts not given; 'a handful of times' in")
    print("    2021-22     9 days                   11 days       5 winters, 3 of them with none (MnDOT, via InForum)")
    print("    2022-23     20 days                  14 days     2 days (MnDOT, via InForum, that winter only)")
    print("    2023-24 on  dated lower bounds only (GPT WO-X24 B1): ND I-94 >= 2 dates 2025-26 (2025-11-25, 2026-04-04); ND I-29")
    print("                >= 1 2024-25 (2025-01-17), >= 1 2025-26 (2025-11-25); MN I-94 westbound incident closure near Downer")
    print("                2025-11-25; WI I-94 2026-03-15 north of Black River Falls; U.P. M-28 during the 2026-03-14..20 storm.")
    print("                Totals UNKNOWN; holder: state 511 / traffic management centre logs")
    print("    WI US-2, U.P. US-2 and US-41, Driftless, MN state highways: UNKNOWN (MnDOT District 2 releases show closures")
    print("      2025-12-18, 2026-01-16)")
    print("    unit (GPT): a closure 'day' can mean any segment, any direction, any hours; count direction, duration and type,")
    print("      and advisories separately")
    print("    reading [DERIVED, corrected G7 after GPT and Indus WO-X24]: on one road the count ran 0, 9, 20 days over three")
    print("      winters (the 0 from a press summary); a cab kit sized to a 'normal' winter is sized to a number that does not")
    print("      hold still. (The earlier 'order of magnitude' rested on a zero.) A closure count also misses what she reports:")
    print("      no-travel advisories with the road open, ice under snow, refuges shut")
    print("  WIND CLOSURES AND THE LIGHT BACKHAUL (owner, voice 2026-12-07 15:4x) [OBSERVED, owner]")
    print("    wind gusts shut the Superior/Duluth bridges and the Mackinac Bridge 'often enough'; wind closures also shut I-94")
    print("      for light loads. From the far-out stops she comes back to the regional distribution center either EMPTY or")
    print("      with a load of pallets, 'way too light for the bridges'; 'neither of those is suitable'. Backhauls with real")
    print("      weight (eggs, Wisconsin; cargo) run in the sheltered southern areas and are 'easy'")
    print("    Mackinac Bridge rule [CARRIED, MDOT and Mackinac Bridge Authority FAQ, sustained wind, not gusts]: 20-35 mph")
    print("      high-profile vehicles max 20 mph; 35-50 escort required; 50-65 closed to high-profile vehicles; 65+ closed")
    print("      to all. 'Semi-tractor trailers' are high-profile; the rule does not separate loaded from empty")
    print("    physics [DERIVED, scoped after GPT WO-X24 A2]: on level, straight road with comparable load distribution, the")
    print("      overturning moment from a side wind scales with side area and height; the resisting moment with weight and")
    print("      track width; the ideal threshold wind goes as sqrt(weight), so doubling the weight raises it by about 1.4x [R].")
    print("      An empty or pallet-light trailer keeps the side area with less weight, so it tips or is pushed at a lower wind")
    print("      than the same rig loaded. NOT universal: on sharp curves a fully loaded rig can be the more vulnerable")
    print("      (University of Wyoming MPC22-457, US DOT repository, figs 5.5-5.6, simulated) [C via GPT]; gusts, yaw, centre of")
    print("      pressure, ice and steering also decide. A rule written for 'high-profile vehicles' at one wind speed covers the")
    print("      loaded and the empty rig with one number")
    print("    another rule: WYDOT runs a weight-based wind closure program since 2023 that names 53 ft enclosed trailers and")
    print("      sets closures by gross weight (GPT, WO-X24 B3) [C]: the load-state distinction exists elsewhere in rule")
    print("    exposure [OBSERVED, owner]: on runs to far stops the return leg is light or empty; the share of her miles in that")
    print("      configuration: UNKNOWN (not logged)")
    print("    published numbers (Kimi WO-X24 B3) [C]: Young 2010, FHWA-WY-10/05F (Wyoming crashes): average wind at crash")
    print("      38 mph empty vs 51 mph loaded; Nevada models: sliding 32 / 43 mph, overturning 62 / 84 mph empty / loaded; Saiidi")
    print("      & Maragakis 1995: empty 40 mph overturn, 29 mph slide. Empty ~0.6-0.75x loaded, near the sqrt(weight) estimate")
    print("    still to source: a measured overturn or lane-push wind for an empty vs loaded 53 ft van in this region;")
    print("      Blatnik / Bong numeric wind rules (Superior 2020 hazard plan notes wind closures, no numbers); Mackinac")
    print("      restriction days per winter (Bridge Authority logs)")
    print("  contract-limited repair  only listed vendors may work on the truck: added distance and hours UNKNOWN; a")
    print("                           cost with no line on any bill (VOID, never zero)")
    print("  the downstream chain     freight that cannot reach a rural stop -> the people there are not supplied ->")
    print("                           the mine, the mill, the timber and farm operations, their repair and their software")
    print("                           can lose the people who run them, depending on stock cover, substitutes and time")
    print("                           (GPT, WO-X18: conditional, not certain). Which raw materials come from the areas served:")
    print("                           UNKNOWN in this file; the question to ask of every supply-chain account is")
    print("                           whether any of its inputs come from rural areas, and if yes, whether the rural")
    print("                           delivery leg is in it\n")

    print("PROVISIONING AND ACCESS (owner, voice 2026-12-07 12:01, first-hand: 'I am that source. I am the worker living")
    print("these conditions')")
    print("  'Five days for me, I take off from home Friday morning, very early, and I have to have all of my food and all")
    print("  of my drinks in here at that time. Or I have to deviate from my route and go find somewhere to park the truck,")
    print("  turn off the truck to go inside ... their shower, which I have to pay for ... any truck stops, you're a")
    print("  captive audience. You can't fit at places that cars can.'")
    print("  branch A: carry it   five days of food and drink loaded at departure, kept in the cab; storage, cooling")
    print("                       and spoilage across the week's temperatures: UNKNOWN; mass and volume: UNKNOWN")
    print("  branch B: stop for it  every stop off the route is a deviation: miles, minutes, hours-of-service clock,")
    print("                       a parking place that fits the truck, and the engine OFF while inside. Engine off =")
    print("                       one more cool-down and one more start, which belong in the reliability and sensor")
    print("                       accounts above (each start is a draw on r^N) [DERIVED]; shower: paid, price UNKNOWN")
    print("  few alternatives     owner, first-hand: 'you're a captive audience. You can't fit at places that cars can.'")
    print("                       Vehicle size excludes most car-sized lots [DERIVED]; truck-only spaces also exist that a")
    print("                       car cannot use, so it is not a strict subset (GPT, Indus, WO-X18). Few alternatives is")
    print("                       sourced; how far prices sit above car-accessible stores is not (the line said 'price is")
    print("                       taken', a market claim beyond the source: GPT, Indus)")
    print("    prices [CARRIED, Indus]  one 2013 journalist's basket, one truck stop vs one Walmart: ketchup 2.49 vs 0.87,")
    print("                       bar soap 1.29 vs 0.53, peanut butter 4.69 vs 2.99, milk 4.29 vs 3.99, an apple 0.69 vs")
    print("                       0.99 USD. n = 1, 2013: a sample, not a measured gap. NATSO driver survey: perceived")
    print("                       higher prices for some categories (GPT). Matched current basket: NONE_FOUND")
    print("    parking [CARRIED, FHWA Jason's Law, 2014 data; GPT and Indus read the same table]  spaces per mile of NHS:")
    print("                       MN 0.75 (4,266), WI 1.22 (7,813), MI 1.11 (7,392); rural and urban together; a")
    print("                       rural-route count: NONE_FOUND")
    print("  desk, same scale     food from home or a store in reach (by car, transit or foot, hours and access vary);")
    print("                       a kitchen; a shower at home, not billed per use, but its water, energy and time are")
    print("                       paid elsewhere (GPT, WO-X18);")
    print("                       no engine to cool or restart. Desk-side food cost: UNKNOWN")
    print("  who supplies         owner, voice 12:02: 'whatever kind of items I need for homeostasis in these conditions,")
    print("  homeostasis          I have to provide. I have to provide everything.' Rows (supplier: field | desk):")
    print("                       food, drink: worker | worker, with stores in reach; cold-rated clothing and bedding:")
    print("                       worker | home bedding, building heat at work; hygiene, shower: worker, paid | building restroom, home shower;")
    print("                       medicine, first aid: worker | worker, with a pharmacy in reach; water: worker | the")
    print("                       building's tap. Cab heat and the truck: carrier's equipment, run by the worker.")
    print("                       owner, voice 12:03: 'basically, it's like expedition gear ... in any kind of")
    print("                       emergency. So I have to purchase or make all of my clothing.' The clothing standard")
    print("                       is set by the worst night with no heat and help days away, not the average day;")
    print("                       bought or made by the worker; cost, wear and replacement: UNKNOWN")
    print("  worker-supplied      owner, voice 12:04-12:05: 'I have to have furs. yak wool, merino wool doesn't cut it ...")
    print("  cold-weather PPE     merino wool is good for an inside layer, but every night you need to change that ...")
    print("                       put on another base layer just to go to sleep, and air it out so that the moisture can")
    print("                       evaporate' · 'whether it is mukluks or six layers and yak wool outside ... that has to be")
    print("                       provided for by the worker.' Name: 'worker-supplied cold-weather PPE' (existing words,")
    print("                       Claude; owner agreed); 'there really isn't a good name for what is needed' (owner)")
    print("    system [OBSERVED, owner]  outer: furs, yak wool, up to six layers, mukluks; base: merino, worn while working,")
    print("                       swapped for a dry base layer to sleep; the worked layer aired overnight to dry")
    print("    why the swap [DERIVED]  sweat held in a base layer lowers its insulation; asleep, the body makes about 80 W")
    print("                       (above), so a wet layer at night draws on the smallest heat budget of the day")
    print("    count               at least two base layers in rotation; mass, cost, wear and replacement: UNKNOWN")
    print("    who pays [29 CFR 1910.132(h)(4)(iii)]  the employer 'is not required to pay for ... ordinary clothing ...")
    print("                       used solely for protection from weather, such as winter coats, jackets, gloves,")
    print("                       parkas'. The 2007 final rule preamble (72 FR, 2007-11-15), as read by GPT and Indus,")
    print("                       repeated in OSHA directive CPL 02-01-050 (2011): 'In the rare case that ordinary weather")
    print("                       gear is not sufficient to protect the employee, and special equipment or extraordinary")
    print("                       clothing is needed to protect the employee from unusually severe weather conditions,")
    print("                       the employer is required to pay for such protection.' Clothing for artificial extreme")
    print("                       cold (freezers) is outside the weather exception. 1910.132(h)(6): an employee may not be")
    print("                       required to provide or pay for PPE outside the listed exceptions (Indus). Claude fetched")
    print("                       the OSHA page and confirmed the passage's opening and close [C].")
    print("    so                  the earlier 'UNKNOWN' is answered against this file's first framing: extraordinary")
    print("                       cold-weather gear is the employer's cost under the rule. Open, narrower: whether -50 F on")
    print("                       these routes is 'unusually severe' or the ordinary winter there; whether the gear is")
    print("                       needed beyond ordinary weather gear; employer status (an owner-operator is their own")
    print("                       employer). Grok read the rule as leaving outdoor extreme cold under the exception; it")
    print("                       read the rule and secondary pages, not the preamble (triage T4, WO-X18)")
    print("    which agency       FMCSA rules reach the cab in parts: sleeper-berth size, exits, ventilation and bedding")
    print("                       (49 CFR 393.76), heater construction (393.77), ELD mounting (395.22(g)); none sets a cab")
    print("                       temperature range or seat or control ergonomics (GPT, Indus, Kimi, WO-X19). OSHA yields only")
    print("                       where FMCSA has exercised authority over that condition (OSH Act 4(b)(1); 1989 OSHA memo,")
    print("                       Kimi; Chao v. Mallard Bay Drilling 2002, GPT). Cab climate: no rule from either [CARRIED]")
    print("    heat and cold      OSHA heat rule: proposed 2024-08-30, hearings June-July 2025, no final rule as of")
    print("                       2026-12 (all four families); triggers heat index 80 F / 90 F; a vehicle is covered unless")
    print("                       air conditioning holds it below 80 F. Cold: no OSHA standard, none proposed (all)")
    print("    ergonomics         OSHA's 2000 standard, repealed by Congress 2001 (Pub. L. 107-5); nothing mandatory since")
    print("    reefer             cold from a refrigerated trailer the worker loads or enters is artificial cold, the")
    print("                       freezer case; whether that applies to a given task: UNKNOWN [DERIVED from the preamble]")
    print("    'unusually severe', against what (WO-X19; Aisha's four baselines; GPT, Indus, Kimi, Grok wrote them out)")
    print("      the preamble, the directive and the state plans give no comparator: NONE_FOUND (all four)")
    print("      station data [R, GPT and Kimi on NOAA records, 30 winters 1991-2020]: 1-in-10 coldest night")
    print("        International Falls -45 F (both) · Marquette -28 F (both) · Rhinelander -30 to -32 F · Duluth -31 F")
    print("        days at or below -40 F per winter: International Falls 0.5 (GPT) / 0.7 (Kimi); the others 0")
    print("        -50 F ambient at these stations in 1991-2020: 0 (GPT, Kimi). State records: MN -60 F (Tower 1996)")
    print("      stations used: International Falls, Duluth, Rhinelander (airport and co-op), Marquette, Sault Ste Marie")
    print("        (GPT, Kimi): mostly airports. The owner delivers to small places in cold pockets (Tower, Embarrass,")
    print("        Minong named, voice 13:34): 'I don't usually work in the cities ... I'm delivering in the small areas")
    print("        where these cold extremes and pockets always exist.' Cold air drains into low ground at night, so")
    print("        airports read warmer than the pockets [DERIVED]; Tower holds the MN record, -60 F (1996). The station")
    print("        table is a sample of the wrong places for this route: a selection bias, now named")
    print("      owner: -50 F on her routes 'sometimes' [VOICE]. WO-X20 read the pocket stations (NOAA co-op, GHCN-Daily):")
    print("        days at or below -50 F observed 1991-2020 [R, GPT; Grok on ACIS agrees for Tower and Embarrass]:")
    print("          Tower 2S 7 · Embarrass 8 · Couderay 5 · Cotton 4 · Babbitt 2   (airports: 0)")
    print("        records: Tower -60 F (1996-02-02) · Embarrass -57 · Cotton -56 (2019) · Couderay -55 · Babbitt -51 ·")
    print("          Minong -51 (1972) · Nome -54 · Bettles -70 · Tok -71")
    print("        the earlier 0 hid them: every one fell in a winter with a missing day, and the method kept only")
    print("        complete winters (GPT found its own filter erased them). Rule now: report the complete-winter")
    print("        statistic AND every observed extreme AND the missing-day count; a missing day never erases a cold one")
    print("        the owner's report stands on the station record; Z2 closed toward her (place, then method)")
    print("      the grid (NASA MERRA-2, Indus, the only source its sandbox could reach): 0 days at -50 F at every pocket;")
    print("        station minus grid runs -5.5 F (Minong) to +27.5 F (Vanderbilt). A smooth product cannot resolve a")
    print("        pocket in either direction; it is what a rule writer would reach for (Indus). Station > grid > dash")
    print("      the dash reading: the outside-air sensor sits near the bumper, mirror or condenser; engine heat raises")
    print("        it at idle; at key-on with a warm engine it shows the last stored value, then moves 1 F a minute above")
    print("        19 mph (Ford, Mack service notes, via Indus). Error band at -40 F: NONE_FOUND. Wind chill is another")
    print("        quantity: -40 F air in a 20 mph wind reads -74 F on the NWS chart (Indus)")
    print("      Kimi (WO-X20, ACIS, same method as WO-X19 B1): pockets 6-19 F colder on the 1-in-10 night; days at -50 F per")
    print("        winter 0.31 Embarrass, 0.22 Cotton, 0.17 Couderay, 0.11 Babbitt, 0.07 Tower; airports 0.00. Three families agree")
    print("      roadside sensors (MnDOT/NDDOT RWIS, Kimi): air at or below -40 F at the roadside on a few nights (2019, 2021);")
    print("        pavement 13-16 F WARMER than air on the coldest nights (roadbed heat), except a Fargo site (bridge) colder")
    print("        than air in all three winters pulled. Minong RWIS archive: NONE_FOUND")
    print("      Grand Forks and Fargo: ambient -50 F absent; wind chill at or below -40 on most days at or below -20 F; worst")
    print("        -64 and -62 (Kimi); NDDOT closes roads for blowing snow and zero visibility, not for a thermometer reading")
    print("      design values, every observed day kept (Indus, WO-X22, GHCN-Daily via GPT's WO-X20 files; Gumbel, 90% interval;")
    print("        'assuming a stationary climate') [R]:")
    print("                      record   99.6% day   50-yr night        100-yr night")
    print("        Tower 2S      -60.0    -41.1       -58.8 (-62 to -55)  -62.1 (-66 to -58)")
    print("        Embarrass     -56.9    -42.0       -61.8 (-67 to -56)  -65.7 (-71 to -59)")
    print("        Cotton        -56.0    -40.0       -59.1 (-62 to -55)  -62.9 (-67 to -58)")
    print("        Couderay 7W   -54.9    -35.0       -56.5 (-61 to -52)  -60.7 (-66 to -55)")
    print("        Minong 5WSW   -51.0    -35.3       -60.3 (-66 to -54)  -64.8 (-71 to -57)")
    print("        airports: Intl Falls -54.3 / Duluth -44.3 / Rhinelander AP -39.2 / Marquette -39.6 (50-yr night)")
    print("        the airport baseline cost 4 to 16 F of design value and removed the -50 F days at four of five (Indus);")
    print("        the row that did it was Claude's own WO-X19 B1 order")
    print("        GPT (WO-X22, cold-year blocks July-June, partial warm years excluded): 50-yr night Tower -54.5, Embarrass")
    print("        -55.4, Cotton -56.2, Couderay -54.1, Babbitt -58.9, Minong -54.2; airports Intl Falls -50.9, Duluth -41.8,")
    print("        Rhinelander AP -37.3. Indus's values run 2-6 F colder: block definition and fit differ (T2); both kept.")
    print("        GPT keeps a dissent: Minong read 0.9 F WARMER than Hayward airport on matched dates; not every pocket is")
    print("        colder on every statistic")
    print("      the equipment's own ratings (GPT, WO-X22 A): Tower's -60 F is -51 C, 11 C below the -40 C low end of SAE J1455,")
    print("        the heavy-truck electronics test practice, and below a catalogue bunk heater's -40 C operating floor")
    print("        (Webasto example). J1455 allows the measured local temperature to replace its table. This does not show")
    print("        a part failed; it shows the table does not cover the observed night")
    print("      which standard sizes a cab: none found (Indus, Grok). MIL-STD-810 puts northern Minnesota in Basic Cold")
    print("        (-32 C), 15.5 F warmer than Tower's 99.6% day; its Severe Cold (-51 C, -60 F) is the category the")
    print("        pockets reach (Indus, Grok). ASHRAE and MIL-STD-810 size to a percentile of hours, never a mean")
    print("      a moving climate (DECOMPOSED, not settled; WO-X23, WO-X24). Indus withdrew 'the cold tail stays nearly where it")
    print("        was' as a regional statement. On the same stations and years (WO-X24 C1, Indus 31 stations, GPT 40):")
    print("          absolute level of the cold tail  annual minimum Tmin +1.06 F/decade, 2nd pct of DJF Tmin +0.76, DJF mean")
    print("                                           Tmin +0.56 (medians, Indus): the extreme warms 1.2-1.5x the mean")
    print("          tail RELATIVE to the mean (spread)  +0.24 (Indus): the spread narrows less than the mean warms")
    print("          stations                         near-zero point estimates on the annual minimum at Intl Falls AP, Grand")
    print("                                           Forks AP, Rhinelander, Fargo, Hibbing, Ely; negative at Babbitt, Cook 8NE")
    print("                                           (short records); largest positive Solon Springs, Sault Ste Marie.")
    print("                                           'Near zero' is a point estimate, not an equivalence test (GPT)")
    print("        REAL DISAGREEMENT (T5, Indus WO-X24): whether 'amplified warming of cold extremes' is a claim about the LEVEL")
    print("        of the tail or its SPREAD. Both are computable and point opposite ways here. Blackport & Fyfe's exact")
    print("        statistic (2nd pct of daily MEAN) needs TMAX; GPT's pooled quantile regression on (Tmax+Tmin)/2 is the nearest")
    print("        run. Mean warming and persisting extremes coexist; a finite zero count is not zero risk")
    print("        what it does to design [corrected G7, GPT WO-X24 A3]: a stationary fit to a warming record is NOT guaranteed")
    print("        to be conservative; it depends on the tail model, the trend, the sampling and the risk level. The observed")
    print("        record is a witnessed value, not a physical limit and not a forecast; the observed coldest night plus a stated")
    print("        margin can serve as a MINIMUM design requirement. Fewer -40 F nights is not none: Tower logged 27 such days in")
    print("        2000-2024 (Indus). ASCE 7-28 and NOAA Atlas 15 are adding non-stationary values; ASHRAE's remain historical")
    print("        (Indus). GPT: 'only going to get more extreme' holds as a design stance (keep the recorded extreme and a")
    print("        margin), not as a forecast for cold in particular")
    print("      the filter that hid the record (Kimi, WO-X22 C): a >=120-day complete-winter filter EXCLUDED the record winters")
    print("        at Tower (1996), Embarrass (1996), Cotton (2019); under it the BOUNDED fit's endpoint at Tower is -55.6 F")
    print("        against an observed -59.98 F: a fitted support that excludes what happened. (A 100-yr return level alone")
    print("        excludes nothing; GPT.) All days kept, the observed record sits at or beyond the fitted 100-yr night at 10 of")
    print("        12 stations")
    print("        GPT: 'design to the tail' is right for sizing, too broad as a universal claim; AASHTO uses averages to classify")
    print("        and ASHRAE's design percentile leaves some cold hours outside it. Odds of a 1-in-100 night in 30 years: 26%")
    print("      float route (owner, voice 13:35-13:36): 'you have to be prepared for all of the variables' - the next")
    print("        delivery can be any stop in the region (Grand Forks, Fargo, Marquette, Sault Ste Marie, the pockets),")
    print("        so the kit is sized to the worst place on any route that can be assigned, not to one route's worst")
    print("        night [DERIVED]: the cost an average or an airport baseline hides")
    print("  DRIVER TYPE, its own variable (owner, voice 13:39)")
    for k in ("route set", "exposure basis", "kit sized to", "selection on bad days"):
        print(f"    {k:<22} dedicated: {DRIVER_TYPES['DEDICATED'][k]}")
        print(f"    {'':<22} float:     {DRIVER_TYPES['FLOAT'][k]}")
    print("    to measure: call-off rate by weather (cold, snow, wind) and which drivers fill those routes: UNKNOWN")
    print("    nearest measured case (Kimi, WO-X21 F): nursing float pools; a DEDICATED float pool was protective (odds ratio")
    print("      0.93-0.96), ad hoc floating was harmful. UPS and USPS contracts meter cover-driver use. Trucking: NONE_FOUND")
    print("    scope of the first-hand rows: the owner's experience is float driving (voice 13:39: 'what it's like to have a")
    print("    regular route, I don't know ... I don't have a dedicated route'). Every owner-sourced row in this file is a")
    print("    FLOAT record; the dedicated column is Claude's construction, PROPOSED, not from her experience")
    print("      two axes, not one (GPT): how rare the weather is, and whether ordinary gear can control the exposure;")
    print("        a frequent extreme can still need employer-paid gear")
    print("      the job's-own-exposure baseline read as rarity: the more routine the extreme, the less the employer owes;")
    print("        a perverse incentive in the rule's silence (Indus). Read as insufficiency of ordinary gear it does not")
    print("        have that flaw (GPT): two different rules under one name (T1)")
    print("      regional baseline: the coldest address is owed least for the cold it lives with (Indus); Canada's isolated-")
    print("        post allowance is keyed to place, not measured conditions (GPT, Indus)")
    print("    desk, same scale    a winter coat for the walk from the car; the building holds the rest")
    print("                       Desk-side rows: Claude, PROPOSED; values and costs on both sides: UNKNOWN")
    print("  billed to            worker, unless the carrier reimburses: per carrier, UNKNOWN; an unreimbursed meal or")
    print("                       shower is a cost with no line on the carrier's books (VOID, never zero)\n")

    print("WHO CAN REFUSE, AND WHAT A FAIR COMPARISON STILL LACKS (Aisha, WO-X16; every value UNKNOWN until sourced)")
    print("  refusal room        alternative income: yes / no / UNKNOWN, beside every cost row; a visa, a debt or one")
    print("                      employer in town leaves the least room")
    print("  pay per hour        per on-duty hour and per hour of presence (120 h in the box vs 40 at a desk): UNKNOWN")
    print("  health outcomes     injury, sleep, cardiovascular, mental health per job, with sources: UNKNOWN")
    print("  who pays            employer / worker / public clinic / family, each billed, unbilled or UNKNOWN")
    print("  exit cost           cost and time to change jobs, each side: UNKNOWN")
    print("  desk-side costs     commute, sedentary load, layoff exposure, on the same scale: UNKNOWN")
    print("  variation           by region, carrier and season, each side: UNKNOWN")
    print("  time until help     source: the owner, first-hand (VOICE, 2026-12-07 12:01): the work stretch is five days")
    print("                      from an early Friday departure, supplied from what is loaded at departure or bought")
    print("                      at truck-accessible stops. Typical time until help on a breakdown, as distinct from")
    print("                      the five-day stretch: UNKNOWN\n")

    print("WATER AND AIR")
    for lpd in (2.5, 3.0):
        print(f"  {lpd} L/day over {DAYS*24} h in the box: {lpd*DAYS:.1f} L carried in and back out")
    d_net, d_lat = load(22, 0.98, A_SHELL[1])
    print(f"  moisture brought in by ventilation: summer day {load(33, 0.60, A_SHELL[1], SOLAR_W)[1]:.0f} W; dawn at 98% RH"
          f" {d_lat:.0f} W, against a net cooling need of {abs(d_net):.0f} W (air cooler than 24 C offsets the rest):"
          " at dawn the load is mostly water, not heat")
    print("  the person's own moisture (breath, sweat) is not in it (Indus, GPT WO-X16)")
    print("\nNOT MODELLED: wind; a running reefer next to the sleeper; outdoor hours during pre-trip, fuelling and")
    print("unloading (UNKNOWN); the desk worker's commute exposure (taken as 2 h/week, [NC]); real cab geometry and U.")


if __name__ == "__main__":
    main()
