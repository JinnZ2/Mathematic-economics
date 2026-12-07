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

    print("WATER AND AIR")
    for lpd in (2.5, 3.0):
        print(f"  {lpd} L/day over {DAYS*24} h in the box: {lpd*DAYS:.1f} L carried in and back out")
    print(f"  summer dawn at 98% RH: the ventilation alone carries {load(22, 0.98, 21)[1]:.0f} W of moisture to remove")
    print("\nNOT MODELLED: wind; a running reefer next to the sleeper; outdoor hours during pre-trip, fuelling and")
    print("unloading (UNKNOWN); the desk worker's commute exposure (taken as 2 h/week, [NC]); real cab geometry and U.")


if __name__ == "__main__":
    main()
