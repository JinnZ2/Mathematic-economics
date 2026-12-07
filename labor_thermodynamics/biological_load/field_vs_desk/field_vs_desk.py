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
SEASONS = [
    ("deep winter  -50..-20 F", -35.0, 0.70, 120, 8),
    ("winter        -20..20 F", -15.0, 0.75, 120, 14),
    ("shoulder       20..50 F",   3.0, 0.85, 120, 12),
    ("mild           50..75 F",  18.0, 0.90, 120, 10),
    ("summer day    75..100+ F", 33.0, 0.60, 60, 8),    # afternoon heat, humidity lower at peak heat
    ("summer night/dawn  humid", 22.0, 0.98, 60, 8),    # the 98% reading comes at dawn
]
DAYS, ON_DUTY = 5, 70
# ---- the desk (assumptions with no source in hand: [NC]) ----
OFFICE_W_PER_M2 = (50.0, 100.0)    # building heating or cooling delivered per floor m2 at design conditions [NC]
OFFICE_M2_PER_PERSON = 15.0        # [NC]
DESK_H, COMMUTE_OUTDOOR_H = 40, 2  # h/week at the desk; h/week exposed outdoors [NC]
# ---- the rest of the week (owner, voice 2026-12-07 09:51: time at home, for people, for appointments and errands)
WEEK_H, SLEEP_H_PER_DAY = 168, 8.0
DESK_COMMUTE_H = 5.0               # h/week [NC]
YARD_TRAVEL_H = "UNKNOWN"          # h/week getting to and from the truck: not stated
BUSINESS = (9, 17)                 # the hours offices, clinics and counters are open, Mon-Fri [NC]


def w_sat(t_c):
    """humidity ratio at saturation, kg water / kg dry air (Magnus, 101.325 kPa)"""
    p = 0.61094 * math.exp(17.625 * t_c / (t_c + 243.04))
    return 0.622 * p / (101.325 - p)


def t_dew(t_c, rh):
    """dew point, C (Magnus)"""
    g = math.log(rh) + 17.625 * t_c / (t_c + 243.04)
    return 243.04 * g / (17.625 - g)


def load(t_out, rh_out, area):
    """watts to add (+) or remove (-) to hold the cab; and the latent part removed in summer"""
    m = VENT_M3_H / 3600.0 * RHO
    if t_out < T_IN_WINTER:
        dT = T_IN_WINTER - t_out
        return area * U * dT + m * CP_AIR * dT - LIGHT, 0.0
    dT = t_out - T_IN_SUMMER
    sensible = area * U * dT + m * CP_AIR * dT + LIGHT + SOLAR_W
    latent = m * max(0.0, rh_out * w_sat(t_out) - RH_IN * w_sat(T_IN_SUMMER)) * H_FG
    return -(sensible + latent), latent


def main():
    print("ASSUMPTIONS")
    print(f"  shell {A_SHELL[0]:.0f}/{A_SHELL[1]:.0f}/{A_SHELL[2]:.0f} m2, U {U} W/m2K, vent {VENT_M3_H} m3/h, "
          f"hold {T_IN_WINTER:.0f} C winter / {T_IN_SUMMER:.0f} C {RH_IN:.0%} summer, sun {SOLAR_W:.0f} W [NC]")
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
    for name, t, rh, h_wk, wk in SEASONS:
        w, lat = load(t, rh, A_SHELL[1])
        hrs = h_wk * wk
        kwh = abs(w) * hrs / 1000
        tot += kwh
        desk = f"{OFFICE_W_PER_M2[0]*OFFICE_M2_PER_PERSON:.0f}-{OFFICE_W_PER_M2[1]*OFFICE_M2_PER_PERSON:.0f}"
        print(f"  {name:<27}{t:7.0f}C{rh:6.0%}{w/1000:9.2f}kW{lat:7.0f}W{hrs:7d}{kwh:9.0f}{desk:>14}")
    yr_h = sum(s[3] * s[4] for s in SEASONS)
    print(f"  total over {yr_h} h in the box: {tot:,.0f} kWh/yr moved to hold the cab (mid area)")
    lo = sum(abs(load(t, rh, A_SHELL[0])[0]) * h * wk for _, t, rh, h, wk in SEASONS) / 1000
    hi = sum(abs(load(t, rh, A_SHELL[2])[0]) * h * wk for _, t, rh, h, wk in SEASONS) / 1000
    print(f"  band over shell area {A_SHELL[0]:.0f}-{A_SHELL[2]:.0f} m2: {lo:,.0f}-{hi:,.0f} kWh/yr\n")

    print("THE DESK, SAME UNITS")
    d_lo = OFFICE_W_PER_M2[0] * OFFICE_M2_PER_PERSON * DESK_H * 52 / 1000
    d_hi = OFFICE_W_PER_M2[1] * OFFICE_M2_PER_PERSON * DESK_H * 52 / 1000
    print(f"  {d_lo:,.0f}-{d_hi:,.0f} kWh/yr per occupant at design load all {DESK_H*52} h (an upper bound: buildings run "
          "below design most hours)")
    print("  who pays: desk -> the building's bill; cab -> fuel bought for the truck, or the body when it is not run\n")

    print("THE BODY'S SHARE, WHEN THE HEAT IS NOT RUN")
    for name, t, rh, *_ in SEASONS:
        if t < T_IN_WINTER:
            clo = 1.8 * (33.0 - t) / BMR / 0.155
            share = LIGHT / (load(t, rh, A_SHELL[1])[0] + LIGHT)
            print(f"  {name:<27} body covers {share:5.1%} of the cab's loss; asleep (80 W) needs about {clo:4.1f} clo")
    print("  (winter sleeping bag 3-5 clo, expedition 6-8; at rest the body makes BMR, not working output)\n")

    print("THE REST OF THE WEEK (time, not heat)")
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
    print("  people: the driver's social hours are the 2 home days; the desk worker has evenings every day\n")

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
        cond = "yes" if t < dew_in else "no"
        rel = (dT / 50.0) ** 2.0     # Coffin-Manson, damage per cycle ~ dT^n, n about 2 for solder [NC]
        print(f"  {name:<27} cycle {dT:5.0f} K | damage per cycle x{rel:4.1f} of a 50 K cycle | cold surfaces below the"
              f" cab's dew point ({dew_in:.0f} C): {cond}")
        print(f"  {'':<27} cycles/week at 4, 8, 12 drops/day x {DAYS} days: {4*DAYS}, {8*DAYS}, {12*DAYS}"
              f" -> x{4*DAYS*rel:5.0f}, x{8*DAYS*rel:5.0f}, x{12*DAYS*rel:5.0f} 50-K-cycle equivalents")
    print("  cycle depth assumes a full cold soak; a short drop cools only partway (how far, per stop length: UNKNOWN);")
    print("  the n = 2 exponent is a typical solder-fatigue value [NC]; the multipliers show shape, not a life")
    print()
    print("THE SENSOR ACCOUNT: gating sensors in series (owner, voice 2026-12-07 09:54)")
    print("  'if the sensor says ... I can't turn on the truck ... If the DEF sensor is out, I can't turn on the truck. So")
    print("  the truck becomes a cold block of steel, and I have to try to warm the truck in other ways so that the fuel")
    print("  doesn't freeze ... every added sensor in conditions like this add to the load that I have to balance'")
    print("  ('depth' in the voice transcript read as DEF, the exhaust fluid sensor: Claude's reading of the dictation)")
    print("  if each of N sensors can block a start, the truck starts only if all N read good: P(start) = r^N")
    print(f"  {'r per cold start':<18}" + "".join(f"{'N='+str(n):>9}" for n in (5, 10, 20, 40)))
    for r in (0.999, 0.995, 0.99, 0.98):
        print(f"  {r:<18}" + "".join(f"{r**n:9.1%}" for n in (5, 10, 20, 40)))
    print("  r falls in the cold (condensation on connectors, contraction, frozen fluid around a probe) [NC: no failure")
    print("  data per temperature in hand]. Values above are illustrative, not measured rates")
    print("  a failed start at -35 C: no engine heat -> fuel near its cloud and gel points (diesel blend dependent, [NC])")
    print("  -> the person supplies the heat by other means, on their own body and time, until the truck runs")
    print("  design point: an interlock that stops on a sensor fault is 'fail-safe' for the machine; in deep cold the")
    print("  stopped state is not a safe state for the person in it. Each added gating sensor multiplies the chance of")
    print("  that state; who carries it is the driver, not the sensor's designer")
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
        need = f"{u_need:.2f} W/m2K" if u_need > 0 else "none: ventilation alone exceeds the body"
        print(f"  {name:<27}{cells[0]:>10}{cells[1]:>9}{cells[2]:>9}   {need}")
    print("  halving U halves the shell term; the ventilation term (fresh air to breathe) does not move. A cab with")
    print("  glass, doors and seams near U 0.1 does not exist [DERIVED from the arithmetic; curtain and insulation")
    print("  products not measured here]. Insulation lowers the bill; it does not remove the need for bought heat\n")

    print("WHEN NOTHING AROUND THE TRUCK WORKS (owner, voice 2026-12-07 09:58)")
    print("  'when I'm delivering to these areas, there's nobody that's going to come and save me ... if they are coming")
    print("  to save me, they're going to be five days ... only certain people can come and help you if you have a tire")
    print("  blowout' ")
    w35 = load(-35.0, 0.7, A_SHELL[1])[0]
    print(f"  time until help          UNKNOWN per route; owner reports up to 5 days. At -35 C the cab still needs")
    print(f"                           {w35/1000:.1f} kW: {w35*120/1000:,.0f} kWh over 5 days, from fuel on board or the body")
    print("  contract-limited repair  only listed vendors may work on the truck: added distance and hours UNKNOWN; a")
    print("                           cost with no line on any bill (VOID, never zero)")
    print("  the downstream chain     freight that cannot reach a rural stop -> the people there are not supplied ->")
    print("                           the mine, the mill, the timber and farm operations, their repair and their software")
    print("                           lose the people who run them. Which raw materials come from the areas served:")
    print("                           UNKNOWN in this file; the question to ask of every supply-chain account is")
    print("                           whether any of its inputs come from rural areas, and if yes, whether the rural")
    print("                           delivery leg is in it\n")

    print("WATER AND AIR")
    for lpd in (2.5, 3.0):
        print(f"  {lpd} L/day over {DAYS*24} h in the box: {lpd*DAYS:.1f} L carried in and back out")
    print(f"  summer dawn at 98% RH: the ventilation alone carries {load(22, 0.98, 21)[1]:.0f} W of moisture to remove")
    print("\nNOT MODELLED: wind; a running reefer next to the sleeper; outdoor hours during pre-trip, fuelling and")
    print("unloading (UNKNOWN); the desk worker's commute exposure (taken as 2 h/week, [NC]); real cab geometry and U.")


if __name__ == "__main__":
    main()
