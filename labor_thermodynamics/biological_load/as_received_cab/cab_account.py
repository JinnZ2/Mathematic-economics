#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0
"""cab_account.py - every figure in driver_accounting.html, regenerated.

Stdlib only. Prints its assumptions before its results, because a number without its
assumption is a claim, not a measurement.

These are order-of-magnitude engineering estimates. The largest uncertainty is the shell
U-value, which is why it is carried as a band rather than a point.

Run: python3 cab_account.py
"""
CP_AIR = 1005.0        # J/kg.K
RHO_COLD = 1.45        # kg/m3, about -40 C
DIESEL_MJ_L = 36.0     # LHV, MJ per litre
GAL_L = 3.78541

# ---- assumptions -----------------------------------------------------------
A_CAB = 18.0           # m2 wetted shell of a sleeper cab
U_BAND = (2.0, 3.0, 4.0)   # W/m2.K: optimistic / mid / pessimistic
T_IN = 18.0            # C, indoor target sitting still
VENT_M3_H = 9.0        # outdoor air, about 2.5 L/s per person
BMR = 80.0             # W
TDEE = 125.0           # W, light-work daily average (about 2600 kcal/day)
FLOOR_M2 = 3.8
BUNK_M2 = 1.8
RIG_M = 24.4           # 80 ft
CARGO_M3 = 115.0
CUBICLE_M2 = 2.25

DAYS, ON_DUTY = 5, 70
OCC_H = DAYS * 24                      # 120
OFF_H = OCC_H - ON_DUTY                # 50
YEAR_H = DAYS * 52 * 24                # 6240

ENGINE_KG, COOLANT_KG = 1200.0, 43.0
C_IRON, C_COOLANT = 460.0, 3300.0
IDLE_L_H = 3.0
COOLANT_SHARE = (0.30, 0.40)
DIESEL_PRICE = 4.00                    # $/gal
HOUSE_KWH = 11000.0
HOUSE_M2 = 150.0

SUPPLY = [("engine idle, 15 L Class 8", 3.0, 6.0),   # L/h, kW delivered
          ("APU", 1.0, 2.5),
          ("diesel bunk heater", 0.4, 2.0)]
SERVICE_H = (500, 1000, 2000, 5000)


def box_watts(U, amb):
    """Heat the box must make good: shell conduction plus heating the outdoor air."""
    dT = T_IN - amb
    shell = U * A_CAB * dT
    vent = (VENT_M3_H / 3600.0) * RHO_COLD * CP_AIR * dT
    return shell, vent, shell + vent


def main():
    print("=" * 78)
    print("ASSUMPTIONS")
    print("=" * 78)
    print(f"  shell {A_CAB:.0f} m2 | U {U_BAND[0]}-{U_BAND[2]} W/m2K (mid {U_BAND[1]}) | indoor {T_IN:.0f} C")
    print(f"  ventilation {VENT_M3_H:.0f} m3/h | body BMR {BMR:.0f} W, light-work average {TDEE:.0f} W")
    print(f"  occupancy {DAYS} days x 24 h = {OCC_H} h/week; {ON_DUTY} h on duty; {OFF_H} h break in the box")
    print()

    print("=" * 78)
    print("01  THE ENVELOPE")
    print("=" * 78)
    print(f"  habitable floor {FLOOR_M2:.1f} m2 | bunk {BUNK_M2:.1f} m2 | rig {RIG_M:.1f} m | cargo {CARGO_M3:.0f} m3")
    print(f"  responsibility : habitable = {CARGO_M3/FLOOR_M2:.0f} : 1")
    print(f"  office cubicle {CUBICLE_M2:.2f} m2 -> the cab is {'LARGER' if FLOOR_M2 > CUBICLE_M2 else 'smaller'}")
    print()

    print("=" * 78)
    print("02  THE TIME BUDGET")
    print("=" * 78)
    print(f"  occupancy {OCC_H} h/wk = {YEAR_H} h/yr")
    print(f"  on duty   {ON_DUTY} h/wk = {ON_DUTY*52} h/yr ({100*ON_DUTY/OCC_H:.0f}% of the time in the box)")
    print(f"  break     {OFF_H} h/wk = {OFF_H*52} h/yr  vs a full-time job's 2080 h")
    print()

    print("=" * 78)
    print("03  THE THERMAL BUDGET   (row values are printed verbatim into the table)")
    print("=" * 78)
    print(f"  {'ambient':<22}{'box loses':>16}{'body share':>12}{'bought:own':>14}")
    for name, amb in [("-50 F / -45.6 C", -45.6), ("-30 F / -34.4 C", -34.4), ("-20 F / -28.9 C", -28.9),
                      ("0 F / -17.8 C", -17.8), ("freezing / 0 C", 0.0)]:
        lo = box_watts(U_BAND[0], amb)[2] / 1000.0
        mid = box_watts(U_BAND[1], amb)[2]
        hi = box_watts(U_BAND[2], amb)[2] / 1000.0
        print(f"  {name:<22}{lo:5.1f}-{hi:4.1f} kW{100*TDEE/mid:9.1f}%"
              f"{lo*1000/TDEE:5.0f}-{hi*1000/TDEE:3.0f}x")
    mid50 = box_watts(U_BAND[1], -45.6)[2]
    print(f"\n  at -50 F, mid case: {mid50:.0f} W needed; body covers {100*TDEE/mid50:.1f}%;"
          f" {100*(1-TDEE/mid50):.1f}% is a cash transaction")
    print()

    print("=" * 78)
    print("04  THE FUEL BUDGET")
    print("=" * 78)
    need_kwh = mid50 * OCC_H / 1000.0
    print(f"  heat needed over {OCC_H} h at -50 F, mid case: {need_kwh:.0f} kWh")
    print(f"  {'supply':<27}{'kW':>6}{'run h':>8}{'L':>8}{'gal':>8}  feasible?")
    for name, lph, kw in SUPPLY:
        run_h = need_kwh / kw
        L = run_h * lph
        print(f"  {name:<27}{kw:6.1f}{run_h:8.0f}{L:8.0f}{L/GAL_L:8.1f}  "
              f"{'yes' if run_h <= OCC_H else 'NO - more hours than the week holds'}")
    eng_L = (need_kwh / 6.0) * 3.0
    print(f"\n  engine route: {eng_L:.0f} L = {eng_L/GAL_L:.1f} gal"
          f" = ${eng_L/GAL_L*DIESEL_PRICE:.0f}/week = ${eng_L/GAL_L*DIESEL_PRICE*52:.0f}/year")
    print()
    print("  energy to bring the engine to operating temperature (fuel burned before the cab sees heat):")
    for name, amb in [("-50 F", -45.6), ("-20 F", -28.9), ("-10 F", -23.3), ("0 F", -17.8)]:
        e = (ENGINE_KG * C_IRON + COOLANT_KG * C_COOLANT) * (80.0 - amb) * 1.20
        print(f"    {name:<8}{e/1e6:6.0f} MJ   -> {e/1e3/10000/3600*1000:4.1f} h at 10 kW,"
              f" {e/1e3/6000/3600*1000:4.1f} h at 6 kW")
    fuel_mj_h = IDLE_L_H * DIESEL_MJ_L
    print(f"    idle fuel {fuel_mj_h:.0f} MJ/h; {COOLANT_SHARE[0]:.0%}-{COOLANT_SHARE[1]:.0%} to coolant"
          f" = {fuel_mj_h*COOLANT_SHARE[0]:.0f}-{fuel_mj_h*COOLANT_SHARE[1]:.0f} MJ/h")
    print()

    print("=" * 78)
    print("05  THE RELIABILITY ACCOUNT")
    print("=" * 78)
    for s in SERVICE_H:
        print(f"  {s:5d} h service interval -> consumed in {s/OCC_H:4.1f} weeks ({s/OCC_H/4.33:4.1f} months)"
              " if run continuously")
    print()
    print("  insulation a resting body needs to break even with no cab heat (1 clo = 0.155 m2K/W):")
    for name, amb in [("-50 F", -45.6), ("-30 F", -34.4), ("-20 F", -28.9),
                      ("-10 F", -23.3), ("0 F", -17.8), ("freezing", 0.0)]:
        R = 1.8 * (33.0 - amb) / TDEE
        print(f"    {name:<9}{R/0.155:4.1f} clo")
    print("    (typical winter sleeping bag 3-5 clo; expedition 6-8)")
    print()

    print("=" * 78)
    print("06  THE AIR CONSTRAINT")
    print("=" * 78)
    for vol in (4.0, 6.0):
        ppm_h = 0.0052 / (vol * 1000.0) * 3600.0 * 1e6
        print(f"  {vol:.0f} m3 cab: +{ppm_h:.0f} ppm/h; 5000 ppm reached in {(5000-420)/ppm_h:.1f} h")
    vent_w = box_watts(U_BAND[1], -45.6)[1]
    print(f"  heating {VENT_M3_H:.0f} m3/h of outdoor air from -45.6 C costs {vent_w:.0f} W")
    print()

    print("=" * 78)
    print("07  WATER")
    print("=" * 78)
    for lpd in (2.5, 3.0):
        print(f"  {lpd:.1f} L/day x {70/24:.2f} days = {lpd*70/24:.1f} L through the body, no toilet")
    print(f"  a 20 L can lasts {20/2.5:.1f} days at 2.5 L/day; DEF freezes at about -11 C / 12 F")
    print()

    print("=" * 78)
    print("08  THE COMPARISON")
    print("=" * 78)
    print(f"  office occupant: {50*15:.0f}-{100*15:.0f} W purchased by the employer, 21 C")
    print(f"  driver: {mid50:.0f} W purchased by the driver, {TDEE:.0f} W produced by the body")
    print(f"  ratio purchased : own = {mid50/TDEE:.1f}x")
    yr_kwh = mid50 * YEAR_H / 1000.0
    print(f"\n  annual heat: {yr_kwh:,.0f} kWh for {FLOOR_M2:.1f} m2"
          f" = {yr_kwh/HOUSE_KWH:.1f}x a house's {HOUSE_KWH:,.0f} kWh")
    print(f"  per m2: {yr_kwh/FLOOR_M2:,.0f} kWh/m2.yr vs a house's {HOUSE_KWH/HOUSE_M2:.0f}"
          f" -> {(yr_kwh/FLOOR_M2)/(HOUSE_KWH/HOUSE_M2):.0f}x worse")
    print()
    print("=" * 78)
    print("Not modelled: wind (raises shell loss), a refrigerated trailer (a second engine at the")
    print("sleeper), food and its storage, and the count of pull-ins per corridor that accept an")
    print("80-ft combination. Those are marked UNKNOWN in the page, not estimated.")
    print("=" * 78)


if __name__ == "__main__":
    main()
