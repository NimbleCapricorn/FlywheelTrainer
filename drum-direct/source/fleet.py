"""Drum-direct rope exit: fleet angle, travel, gearing and torque for candidate drums.
Run:  python3 fleet.py  -> ../fleet_results.json + table on stdout.
The rope leaves the drum's front tangent and drops straight to the first thing that fixes it sideways:
the platform carriage sheave, or the swivel head under the drive. Its sideways position walks one groove
pitch per drum turn, so the worst fleet angle is atan(half the working walk / drop), with the fixed point
centred on the working window.
"""
import math, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.environ.get("OUT", os.path.join(HERE, ".."))

PITCH, ROPE_D = 5.0, 5.0
RATIO0, R0 = 50/22*44/18, 28.0                     # today: 5.56 : 1 at r = 28 mm
KT, I_PK = 0.083, 80.0                              # Nm/A, A (3 s)
T_MOTOR_PK = KT*I_PK                                # 6.64 Nm
S1 = 44/18                                          # stage 1 unchanged
S2_SMALL_RATED = 24.8                               # Nm, HTD 8M 30 mm 22T at 100 rpm (ContiTech tables, see drivetrain README)
PLAT_T, LOWEST = 70.0, 200.0                        # platform thickness, lowest drive stop above floor
BRACKET_BELOW_DRUM = 300.0                          # rack bracket bottom = drive's lowest part once the LC sheave is gone
CARRIAGE_TANGENT = 61.0                             # carriage sheave: rope meets it 61 mm above the platform top
HARD_MARGIN = 0.30                                  # m, virtual-flywheel spec: hard rope-out limit 0.3 m before the last working wrap
LIMITS = (2.0, 5.0)                                 # deg: requirement M5 / Ingersoll Rand (grooved), NSW rigging guide max (grooved)

OPTIONS = [
    # name, root diameter, working wraps, note
    ("A: today's drum, full travel", 51.0, 15, "no gear change"),
    ("B: today's drum, travel cut", 51.0, 9, "no gear change; just a shorter rope"),
    ("C: D75 drum (modelled)", 75.0, 7, "stage 2 becomes 22T:72T"),
    ("D: D95 drum", 95.0, 5, "ratio 9.9:1, stage 2 small pulley over its rating"),
]
HEAD_DROPS = (361.0, 450.0)                         # mm, drum axis -> head sheave tangent: compact head / modelled head

def row(name, root_d, wraps, note):
    r = (root_d + ROPE_D)/2
    travel = wraps*2*math.pi*r/1000
    h = wraps*PITCH/2
    ratio = RATIO0*r/R0
    s2_big = 22*ratio/S1
    L_plat = PLAT_T*0 + (-PLAT_T + LOWEST + BRACKET_BELOW_DRUM) - CARRIAGE_TANGENT
    fa = lambda L: math.degrees(math.atan(h/L))
    out = dict(option=name, note=note, root_d_mm=root_d, rope_radius_mm=r, working_wraps=wraps,
               travel_m=round(travel, 2), usable_to_hard_limit_m=round(travel - HARD_MARGIN, 2),
               half_walk_mm=h, ratio=round(ratio, 2), stage2_big_teeth=round(s2_big, 1),
               N_over_r_per_m=round(ratio/(r/1000), 1),
               rope_force_at_motor_peak_N=round(T_MOTOR_PK*ratio/(r/1000)),
               drum_torque_at_motor_peak_Nm=round(T_MOTOR_PK*ratio, 1),
               stage2_small_pulley_torque_Nm=round(T_MOTOR_PK*S1*(ratio/RATIO0 if s2_big > 80 else 1), 1),
               fleet_platform_lowest_stop_deg=round(fa(L_plat), 2),
               drop_platform_lowest_mm=L_plat,
               raise_lowest_stop_for_2deg_mm=round(max(0, h/math.tan(math.radians(2)) - L_plat)),
               fleet_head_deg={int(L): round(fa(L), 2) for L in HEAD_DROPS},
               head_drop_for_2deg_mm=round(h/math.tan(math.radians(2))))
    return out

if __name__ == "__main__":
    rows = [row(*o) for o in OPTIONS]
    json.dump(dict(limits_deg=LIMITS, head_drops_mm=HEAD_DROPS, options=rows), open(f"{OUTD}/fleet_results.json", "w"), indent=1)
    for r in rows:
        print(json.dumps(r))
