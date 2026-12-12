"""Hand checks behind the README. Every input is labelled with its source."""
import math
g = 9.81
Kt = 0.083                       # Nm/A, ODrive motors page
T_cont, T_peak = 5.0, 6.6        # Nm forced-air continuous / 3 s peak (ODrive forum, 60 A / 80 A)
r_root, d_rope = 25.5, 5.0
r = (r_root + d_rope/2)/1000     # rope centreline radius, m
N1, N2 = 44/18, 50/22
N = N1*N2
out = {}
out["ratio"] = N
out["N_over_r"] = N/r
out["F_cont_N"] = T_cont*N/r
out["F_peak_N"] = T_peak*N/r
out["F_cont_doc_5to1_N"] = T_cont*5/r
out["v_noload_ms"] = (100*48/60)/N*2*math.pi*r
# belt capacity (ContiTech HTD tables, 100 rpm, kW -> Nm)
cap_5M25_18T = 0.103e3/(2*math.pi*100/60)
cap_8M30_22T = 0.26e3/(2*math.pi*100/60)
out["stage1_capacity_Nm"] = cap_5M25_18T
out["stage1_SF_peak"] = cap_5M25_18T/T_peak
out["stage1_SF_cont"] = cap_5M25_18T/T_cont
out["stage2_torque_peak_Nm"] = T_peak*N1
out["stage2_capacity_Nm"] = cap_8M30_22T
out["stage2_SF_peak"] = cap_8M30_22T/(T_peak*N1)
cap_5M15_16T = 0.050e3/(2*math.pi*100/60)
out["5M15_16T_capacity_Nm (rejected)"] = cap_5M15_16T
# shaft
F3 = 3900.0; span = 0.124; d = 0.020
M = F3*span/4; Tq = F3*r
sig = 32*M/(math.pi*d**3)/1e6; tau = 16*Tq/(math.pi*d**3)/1e6
vm = math.sqrt(sig**2 + 3*tau**2)
out.update(shaft_M_Nm=M, shaft_T_Nm=Tq, sigma_MPa=sig, tau_MPa=tau, vonMises_MPa=vm,
           SF_42CrMo4=650/vm, SF_C45=340/vm, SF_S235=235/vm)
# bearings (SKF via RS: 6204-2RSH C 13.5 / C0 6.55 kN; 6004-2RSH C 9.95 / C0 5.0 kN)
Fe2 = T_peak*N/(50*8/math.pi/2/1000)          # stage-2 effective pull at 50T pitch radius
belt_shaft = 2.0*Fe2                           # assume shaft load ~2x effective pull (pretension), rule of thumb
R_R = F3/2 + belt_shaft*(span + 0.028)/span
out.update(stage2_eff_pull_N=Fe2, belt_shaft_load_N=belt_shaft, bearing_R_load_L3_N=R_R, SF_static_6204_L3=6550/R_R)
# fleet angle without level-wind
half = (18*5 - 5)/2
out["fleet_angle_deg_first_sheave_200mm"] = math.degrees(math.atan(half/200))
out["min_distance_grooved_5deg_mm"] = 12*half
# level-wind
lead = 2.0; eta_tr = 0.35; eta_ball = 0.9
F_ax = T_peak*N/r
Tscr_tr = F_ax*lead/1000/(2*math.pi*eta_tr); Tscr_ball = F_ax*4/1000/(2*math.pi*eta_ball)
out.update(screw_axial_N=F_ax, drum_drag_TR_Nm=Tscr_tr*2.5, rope_force_lost_TR_N=Tscr_tr*2.5/r,
           drum_drag_ball_Nm=Tscr_ball*1.25, rope_force_lost_ball_N=Tscr_ball*1.25/r)
out["MGN12H_pitch_moment_L2_Nm"] = F_ax*0.019
out["MGN12H_pitch_moment_L3_Nm"] = 3900*0.019
# regen resistor thermal (L plate as heatsink)
m_plate = 0.470*0.200*0.012*2700
A = 2*0.470*0.200; h = 7.0
E_set = 25e3
out.update(L_plate_kg=m_plate, dT_per_set_K=E_set/(m_plate*900), tau_min=m_plate*900/(h*A)/60,
           dT_steady_140W_K=140/(h*A))
out["brake_current_A_2ohm_52V"] = 52/2
for k, v in out.items():
    print(f"{k:42s} {v:10.2f}" if isinstance(v, float) else f"{k:42s} {v}")
