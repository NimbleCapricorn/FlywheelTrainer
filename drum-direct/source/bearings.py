"""Drum-shaft bearing loads, static safety, L10 life and shaft bending: today's drive vs drum-direct.
Run:  python3 bearings.py  -> ../bearings_results.json + table on stdout.
Shaft along X. Loads: rope tension straight down (-Z) at the rope's X on the drum (swept over the working
window), and the stage-2 belt hub load at the drum pulley. Reactions at the two 6204-2RS bearings by statics.
Belt: T_tight = T_i + F_e/2, T_slack = T_i - F_e/2 (T_slack >= 0); strands at +-beta to the centre line,
sin(beta) = (R - r)/C. F_e = drum torque / pulley pitch radius.
6204-2RSH: C = 13.5 kN, C0 = 6.55 kN (RS 233-7116).
"""
import math, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "trainer-drivetrain", "source"))
from parts import centre_for_belt
OUTD = os.path.join(HERE, "..")

C_DYN, C0 = 13500.0, 6550.0
D_SHAFT = 20.0
T_MOTOR_PK = 0.083*80                     # Nm motor peak
PD = lambda T, p: T*p/math.pi
V = dict(
    today=dict(xL=-62.0, xR=62.0, x_pulley=90.0, r=28.0, big=50, belt=576, window=(-30.0, 45.0), ratio=50/22*44/18),
    drum_direct=dict(xL=-50.0, xR=50.0, x_pulley=90.0, r=40.0, big=72, belt=680, window=(-10.0, 25.0), ratio=72/22*44/18),
)
S2_ANGLE = math.radians(80.0)              # drum -> intermediate shaft direction in the YZ plane (from +Y toward +Z)

def hub_load(F_e, T_i, R, r_small, C, sign):
    beta = math.asin((R - r_small)/C)
    Tt = T_i + F_e/2; Ts = T_i - F_e/2
    if Ts < 0: Tt, Ts = F_e, 0.0           # slack side unloaded: tight side carries everything
    u = np.array([math.cos(S2_ANGLE), math.sin(S2_ANGLE)])
    rot = lambda a: np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    return Tt*(rot(sign*beta) @ u) + Ts*(rot(-sign*beta) @ u)        # (Y, Z) force on the drum shaft

def reactions(v, T_rope, F_e, T_i, x_rope, sign):
    R = PD(v["big"], 8)/2; rs = PD(22, 8)/2
    C = centre_for_belt(v["belt"], 2*R, 2*rs)
    Fb = hub_load(F_e, T_i, R, rs, C, sign)
    Fr = np.array([0.0, -T_rope])
    s = v["xR"] - v["xL"]
    RR = -(Fr*(x_rope - v["xL"]) + Fb*(v["x_pulley"] - v["xL"]))/s
    RL = -(Fr + Fb) - RR
    # bending moment: max over the span and at R (overhang of the pulley)
    M_R = np.linalg.norm(Fb)*(v["x_pulley"] - v["xR"])
    M_rope = np.linalg.norm(RL*(x_rope - v["xL"]))
    return np.linalg.norm(RL), np.linalg.norm(RR), max(M_R, M_rope), C

def case(v, T_rope, F_e, T_i):
    worst = (0, 0, 0)
    xs = np.linspace(*v["window"], 15)
    for x in xs:
        for sg in (-1, 1):
            L, Rr, M, C = reactions(v, T_rope, F_e, T_i, x, sg)
            worst = (max(worst[0], L), max(worst[1], Rr), max(worst[2], M))
    return worst

if __name__ == "__main__":
    out = {}
    for name, v in V.items():
        R = PD(v["big"], 8)/2/1000; r = v["r"]/1000
        Fe = lambda T: T*r/R                                    # belt effective tension for rope tension T
        Fe_pk = T_MOTOR_PK*v["ratio"]/R
        rows = {}
        for Ti_fac in (0.6, 1.0):                               # belt pretension per strand, as a fraction of F_e at motor peak
            Ti = Ti_fac*Fe_pk
            cases = {
                "slack rope (pretension only)": (0.0, 0.0),
                "continuous 992 N": (992.0, Fe(992.0)),
                "peak 1310 N": (1310.0, Fe(1310.0)),
                "L3 3900 N, belt capped at motor peak": (3900.0, Fe_pk),
                "L3 3900 N, belt proportional (conservative)": (3900.0, Fe(3900.0)),
            }
            res = {}
            for k, (T, F) in cases.items():
                L, Rr, M = case(v, T, F, Ti)
                P = max(L, Rr)
                res[k] = dict(L_N=round(L), R_N=round(Rr), worst_bearing_static_SF=round(C0/P, 2),
                              shaft_M_Nm=round(M/1000, 1), shaft_bending_MPa=round(32*M/(math.pi*D_SHAFT**3), 0))
            P_life = max(res["continuous 992 N"]["L_N"], res["continuous 992 N"]["R_N"])
            L10_rev = (C_DYN/P_life)**3*1e6
            revs_per_rep = 2*0.7/(2*math.pi*r)                   # 0.7 m out and back
            res["L10 at continuous load"] = dict(P_N=P_life, L10_Mrev=round(L10_rev/1e6, 1),
                                                 reps_millions=round(L10_rev/revs_per_rep/1e6, 2), revs_per_rep=round(revs_per_rep, 2))
            rows[f"T_i = {Ti_fac} x F_e,pk ({Ti:.0f} N)"] = res
        # bearing misalignment from shaft bending under the rope alone (simply supported, rope anywhere in the window)
        E, I = 210e3, math.pi*D_SHAFT**4/64; Ls = v["xR"] - v["xL"]
        slope = lambda P: max(max(P*b*(Ls**2 - b**2), P*a*(Ls**2 - a**2))/(6*E*I*Ls)
                              for a in [x - v["xL"] for x in np.linspace(*v["window"], 15)] for b in [Ls - a])
        tilt = {k: round(math.degrees(slope(P))*60, 1) for k, P in (("peak 1310 N", 1310.0), ("L3 3900 N", 3900.0))}
        out[name] = dict(bearing_tilt_arcmin=tilt, belt_centre_mm=round(centre_for_belt(v["belt"], PD(v["big"], 8), PD(22, 8)), 1),
                         F_e_at_motor_peak_N=round(Fe_pk), cases=rows)
    json.dump(out, open(f"{OUTD}/bearings_results.json", "w"), indent=1)
    for n, o in out.items():
        print("==", n, "belt C", o["belt_centre_mm"], "F_e,pk", o["F_e_at_motor_peak_N"], "tilt", o["bearing_tilt_arcmin"])
        for ti, res in o["cases"].items():
            print("  ", ti)
            for k, r_ in res.items(): print("     ", f"{k:45s}", r_)
