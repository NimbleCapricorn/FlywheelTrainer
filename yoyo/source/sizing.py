"""Yo-yo (isoinertial) flywheel module: sizing numbers behind the CAD.
Run:  python3 sizing.py  -> prints a report and writes ../sizing_results.json
Units: SI inside, mm in the printout where noted. Everything here is a model, not a measurement."""
import math, json, os, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("YOYO_OUT", os.path.join(HERE, ".."))
RHO = 7850.0                              # steel
G = 9.81
out = {}
def line(s=""): print(s); REPORT.append(s)
REPORT = []

# ----------------------------------------------------------------- inputs (chosen here, see README)
S = dict(
    strap_w=20e-3, strap_t=1.1e-3,            # 20 mm Dyneema webbing, 1.1 mm, 12.8 kN break (extremtextil 20 mm)
    strap_break=12.8e3,
    core_r=17e-3,                              # reel core radius (D34 steel hub)
    payout_max=1.30,                           # longest working payout the reel holds (flies ~1.0 m + margin)
    design_load=3.9e3,                         # project design rope load (3 x 1.31 kN); here capped by the slip hub
    slip_T=63.0,                               # slip-hub torque (N m): 3.9 kN at the bare-core strap radius
    shaft_d=25e-3, brg_a=0.0675, brg_b=0.0799, # UCF205 units: reel 67.5 / 79.9 mm from the bearings (yoyo.py GEO, 2026-12-14)
    brg_C=14.0e3, brg_C0=7.8e3,                # UC205 insert (NSK/SKF class): C 14 kN, C0 7.8 kN
    G_motor=72/22,                             # later motor stage: HTD 8M 30 mm 22T:72T (same pulleys as drum-direct stage 2)
    motor_T=6.6, motor_wmax=4800*2*math.pi/60, # M8325s peak torque (80 A x 0.083), no-load at 48 V (100 KV)
    hub_I=0.0030,                              # shaft + disc hub + slip-pack plates, from CAD volumes (kg m2), above the clutch
    reel_I=0.0004,                             # strap reel + 0.5 m of strap, from CAD: the only inertia BELOW the clutch
)
t, r0 = S["strap_t"], S["core_r"]
rc0 = r0 + t/2                                 # strap centreline radius of the first layer

# ----------------------------------------------------------------- 1. strap winding geometry
def wound_len(phi, r_in=rc0, tt=t):           # Archimedean spiral, phi = shaft angle from the anchor (rad)
    return r_in*phi + tt*phi**2/(4*math.pi)
def r_at(phi, r_in=rc0, tt=t): return r_in + tt*phi/(2*math.pi)
def phi_for(L, r_in=rc0, tt=t):               # invert wound_len
    a, b, c = tt/(4*math.pi), r_in, -L
    return (-b + math.sqrt(b*b - 4*a*c))/(2*a) if a > 0 else L/r_in
def r_for(L, r_in=rc0, tt=t): return r_at(phi_for(L, r_in, tt), r_in, tt)

line("=== 1. Strap reel geometry (20 x 1.1 mm webbing on a D34 core) ===")
for L in (0.3, 0.5, 0.7, 1.0, 1.3):
    ph = phi_for(L); r = r_at(ph)
    line(f"payout {L:4.2f} m: {ph/(2*math.pi):5.2f} turns, strap radius {rc0*1e3:4.1f} -> {r*1e3:4.1f} mm, "
         f"felt-mass ratio start/end (r_max/r_min)^2 = {(r/rc0)**2:4.2f}")
r_full = r_for(S["payout_max"])
flange_r = r_full + 0.010
out["reel"] = dict(rc0_mm=rc0*1e3, r_at_payout_max_mm=r_full*1e3, flange_d_mm=2*flange_r*1e3,
                   turns_at_payout_max=phi_for(S["payout_max"])/(2*math.pi))
line(f"reel must hold {S['payout_max']} m -> outer strap radius {r_full*1e3:.1f} mm; flange OD >= {2*flange_r*1e3:.0f} mm (10 mm lip)")
line("")

# ----------------------------------------------------------------- 2. option comparison: what core radius costs
line("=== 2. Options: core radius vs disc mass, felt-mass swing and motor fit ===")
line("Target: 1,500 kg felt mass at mid-stroke of a 0.5 m squat (heavy end, YoYo-class), solid steel D400 discs")
def disc_I(D, tk, bore=0.0405):
    m = RHO*math.pi*((D/2)**2 - (bore/2)**2)*tk
    return m, 0.5*m*((D/2)**2 + (bore/2)**2)
m400, I400 = disc_I(0.400, 0.001)                    # per mm thickness
rows = []
for name, r_in, tt in [("strap, D20 core (YoYo-like)", 0.010 + t/2, t), ("strap, D34 core (chosen)", rc0, t),
                       ("strap, D50 core", 0.025 + t/2, t), ("rope, D51 grooved drum, r 28 const", 0.028, 0.0)]:
    rmid = r_for(0.25, r_in, tt) if tt else r_in
    rend = r_for(0.5, r_in, tt) if tt else r_in
    I_need = 1500*rmid**2
    mdisc = I_need/I400*m400
    # motor later: choose G so 2.3 m/s at the smallest radius stays under no-load speed; force at the largest radius
    Gm = S["motor_wmax"]*r_in/2.3
    F_lo = S["motor_T"]*Gm/rend
    rows.append(dict(option=name, r_min_mm=r_in*1e3, r_mid_mm=rmid*1e3, r_end_mm=rend*1e3,
                     swing=(rend/r_in)**2, I_needed=I_need, disc_mass_kg=mdisc, G_motor=Gm, motor_force_at_rmax_N=F_lo,
                     torque_at_3k9_Nm=3900*rend))
    line(f"{name:38s} r {r_in*1e3:4.1f}-{rend*1e3:4.1f} mm, swing x{(rend/r_in)**2:4.2f}, I {I_need:5.3f} kg m2 = "
         f"{mdisc:5.1f} kg of D400 disc | motor G {Gm:4.2f}, force at r_max {F_lo:5.0f} N | shaft torque @3.9 kN {3900*rend:5.1f} N m")
out["options"] = rows
line("Rope on a D51 drum needs ~2x the disc mass of the D34 strap reel; a D20 core halves it again but swings x2.5 in felt mass")
line("Rope at r 12 mm is ruled out separately: D/d = 5 for a 5 mm rope (HMPE wants >= 8-10, see README)")
line("")

# ----------------------------------------------------------------- 3. disc set
line("=== 3. Disc set (laser-cut S235/S355, bore 40.5, 2 x D10.5 drive-pin holes on PCD 80) ===")
DISCS = [("A", 0.250, 0.003), ("B", 0.300, 0.005), ("C", 0.400, 0.005), ("D", 0.400, 0.010), ("E", 0.400, 0.010)]
dinfo = {}
for k, D, tk in DISCS:
    m, I = disc_I(D, tk); dinfo[k] = (m, I, D, tk)
    line(f"disc {k}: D{D*1e3:.0f} x {tk*1e3:.0f} mm  {m:5.2f} kg  I {I:7.4f} kg m2")
rmid_sq = r_for(0.25)                                  # mid-stroke radius of a 0.5 m pull
rmid_acc = r_for(0.20)
combos = []
for n in range(0, len(DISCS) + 1):
    for c in itertools.combinations([d[0] for d in DISCS], n):
        if "E" in c and "D" not in c: continue          # D and E are identical; count once
        I = S["hub_I"] + sum(dinfo[k][1] for k in c); m = sum(dinfo[k][0] for k in c)
        combos.append(("+".join(c) or "none", I, m))
combos.sort(key=lambda z: z[1])
line(f"felt mass M = I / r^2 at mid-stroke of a 0.5 m pull (r = {rmid_sq*1e3:.1f} mm); hub/shaft/reel alone I = {S['hub_I']}")
ladder = []
for name, I, m in combos:
    ladder.append(dict(discs=name, I=I, disc_mass=m, felt_mass_mid=I/rmid_sq**2))
    line(f"  {name:10s} I {I:6.4f} kg m2  discs {m:5.1f} kg  felt {I/rmid_sq**2:6.0f} kg")
out["disc_ladder"] = ladder
line("")

# ----------------------------------------------------------------- 4. rep simulation (variable radius)
line("=== 4. Rep model: user pulls with a linear force-velocity profile F = F0 (1 - v/v0), brakes over the last third of the eccentric ===")
line("Energy check: with no losses, eccentric braking force over a fraction f of the ROM = (mean concentric force) / f, whatever the inertia or radius")
def rep(I, F0, rom, v0=2.5, brake_frac=1/3, dt=1e-4):
    # concentric: strap goes from wound (payout rom stored) to fully unwound. phi from anchor.
    phi = phi_for(rom); w = 0.0; x = 0.0; tt_ = 0.0; vmax = 0.0
    while phi > 0:
        r = r_at(phi)
        F = F0*max(0.0, 1 - r*w/v0)
        alpha = (F*r)/I
        w += alpha*dt; phi -= w*dt; x += r*w*dt; tt_ += dt; vmax = max(vmax, r*w)
    w_bot = w; v_bot = rc0*w; t_con = tt_
    E = 0.5*I*w*w
    # eccentric: rewind from anchor; user free for (1-f), then constant braking force that stops at rom
    phi = 0.0; x = 0.0; tt_ = 0.0
    Fb = E/(brake_frac*rom)
    vmax_e = 0.0
    while w > 0 and x < rom*1.5:
        r = r_at(phi)
        Fu = Fb if x >= (1 - brake_frac)*rom else 0.0
        w -= (Fu*r)/I*dt; phi += w*dt; x += r*w*dt; tt_ += dt; vmax_e = max(vmax_e, r*w)
    return dict(I=I, F0=F0, F_con_mean=E/rom, rom=rom, t_con=t_con, v_peak_con=vmax, v_mean_con=rom/t_con, shaft_rpm=w_bot*60/(2*math.pi),
                KE_J=E, F_ecc_peak=Fb, ecc_overrun_m=x - rom, v_peak_ecc=vmax_e)
EX = [("curl", 250, 0.45), ("lateral/face pull", 350, 0.60), ("row", 800, 0.60), ("RDL/deadlift", 1600, 0.55),
      ("squat (strap force)", 1800, 0.50), ("split squat", 1100, 0.45)]   # F0 = ASSUMED strap force at zero speed
sims = []
for exname, F, rom in EX:
    for name, I, m in combos:
        s = rep(I, F, rom); s.update(ex=exname, discs=name); sims.append(s)
out["rep_sims"] = sims
# pick, per exercise, the configs that land mean concentric velocity in a training band
BANDS = {"curl": (0.4, 0.9), "lateral/face pull": (0.4, 1.0), "row": (0.4, 0.9), "RDL/deadlift": (0.3, 0.8),
         "squat (strap force)": (0.3, 0.8), "split squat": (0.3, 0.8)}
line("mean concentric velocity band used: 0.3-0.8 m/s for big lifts, 0.4-1.0 for accessories (velocity-based selection; see README)")
for exname, F, rom in EX:
    lo, hi = BANDS[exname]
    ok = [s for s in sims if s["ex"] == exname and lo <= s["v_mean_con"] <= hi]
    line(f"  {exname:20s} F0 {F:5d} N ROM {rom:.2f} m -> discs giving {lo}-{hi} m/s mean: " +
         ", ".join(f"{s['discs']} ({s['v_mean_con']:.2f} m/s, mean F {s['F_con_mean']:.0f} N, {s['KE_J']:.0f} J)" for s in (ok[:2] + ok[-2:] if len(ok) > 4 else ok)))
heavy = [x for x in sims if x["discs"] == combos[-1][0]]
for x in heavy:
    line(f"  heaviest set ({x['discs']}) {x['ex']:20s}: mean {x['v_mean_con']:.2f} m/s, mean F {x['F_con_mean']:.0f} N, "
         f"late-brake eccentric peak {x['F_ecc_peak']:.0f} N (before the slip-hub cap)")
worst = max(sims, key=lambda s: s["shaft_rpm"])
line(f"fastest shaft in any sim: {worst['shaft_rpm']:.0f} rpm ({worst['ex']}, discs {worst['discs']}); "
     f"biggest stored energy: {max(s['KE_J'] for s in sims):.0f} J")
line("")

# ----------------------------------------------------------------- 5. shock if the handle jams (let go, handle hits the carriage)
line("=== 5. Handle jam / let-go: flywheel stopped by the strap ===")
k_strap = S["strap_break"]/(0.03*1.0)          # HMPE webbing ~3 % elongation at break (assumed), 1 m free strap
for E in (50, 200, 600):
    F_peak = math.sqrt(2*E*k_strap)
    line(f"  stored {E:4d} J, no slip hub: peak strap force ~ {F_peak/1e3:5.1f} kN (k = {k_strap/1e3:.0f} kN/m, 1 m strap)")
r_cap_lo = rc0; r_cap_hi = r_full
line(f"  with the slip hub at {S['slip_T']} N m: strap force capped at {S['slip_T']/r_cap_hi/1e3:.2f}-{S['slip_T']/r_cap_lo/1e3:.2f} kN "
     f"(r {r_cap_hi*1e3:.1f} -> {r_cap_lo*1e3:.1f} mm), plus the reel's own small inertia below")
# hub-only (below the clutch) shock: hub_I small
E_hub = 0.5*S["reel_I"]*(2.3/rc0)**2
line(f"  the reel alone (below the clutch) at 2.3 m/s strap: {E_hub:.1f} J -> {math.sqrt(2*E_hub*k_strap)/1e3:.1f} kN if jammed (not capped, but small)")
out["shock"] = dict(k_strap=k_strap, slip_cap_kN=(S["slip_T"]/r_cap_hi/1e3, S["slip_T"]/r_cap_lo/1e3), hub_only_E=E_hub)
line("")

# ----------------------------------------------------------------- 6. shaft, bearings, strap
line("=== 6. Shaft, bearings, strap at the capped force ===")
Fcap = S["slip_T"]/rc0
Mb = Fcap*S["brg_a"]*S["brg_b"]/(S["brg_a"] + S["brg_b"])
sig = 32*Mb/(math.pi*S["shaft_d"]**3)
tau = 16*S["slip_T"]/(math.pi*S["shaft_d"]**3)
line(f"  cap force {Fcap/1e3:.2f} kN, reel {S['brg_a']*1e3:.0f}/{S['brg_b']*1e3:.0f} mm from the bearings: M {Mb:.0f} N m, bending {sig/1e6:.0f} MPa, "
     f"torsion {tau/1e6:.0f} MPa in D25 (C45 yield ~ 340 MPa; 42CrMo4 QT ~ 650)")
P_brg = Fcap*S["brg_b"]/(S["brg_a"] + S["brg_b"])
line(f"  UC205 bearing static load {P_brg/1e3:.2f} kN (outboard, the worse one) -> SF {S['brg_C0']/P_brg:.1f} on C0 7.8 kN")
P_work = 1200*S["brg_b"]/(S["brg_a"] + S["brg_b"])
revs_per_rep = 2*phi_for(0.5)/(2*math.pi)
L10 = (S["brg_C"]/P_work)**3*1e6
line(f"  life at 1.2 kN strap force: L10 = {L10/1e6:.0f} M rev = {L10/revs_per_rep/1e6:.0f} M reps ({revs_per_rep:.1f} rev per 0.5 m rep)")
line(f"  strap: break {S['strap_break']/1e3:.1f} kN; sewn ends at ~60 % efficiency (assumed) -> {0.6*S['strap_break']/1e3:.1f} kN, "
     f"SF {0.6*S['strap_break']/Fcap:.1f} on the cap, {0.6*S['strap_break']/1310:.1f} on 1.31 kN working")
out["structure"] = dict(F_cap=Fcap, shaft_bending_MPa=sig/1e6, shaft_torsion_MPa=tau/1e6, brg_SF0=S["brg_C0"]/P_brg,
                        L10_Mrev=L10/1e6, strap_SF_cap=0.6*S["strap_break"]/Fcap)
line("")

# ----------------------------------------------------------------- 7. later motor retrofit
line("=== 7. Motor retrofit (M8325s + ODrive Pro, one belt stage 22T:72T 8M, ratio %.2f) ===" % S["G_motor"])
Gm = S["G_motor"]
for L in (0.0, 0.5, 1.0, 1.3):
    r = r_for(L) if L > 0 else rc0
    F = S["motor_T"]*Gm/r; v = S["motor_wmax"]/Gm*r
    line(f"  payout stored {L:3.1f} m, r {r*1e3:4.1f} mm: motor force {F:5.0f} N, no-load strap speed {v:4.2f} m/s, N/r {Gm/r:5.0f} /m")
Tbelt = S["motor_T"]*Gm
line(f"  belt torque on the 72T = {Tbelt:.1f} N m (motor-limited; discs are on the reel shaft so user force never crosses the belt)")
J_rotor = 4e-4                                   # ASSUMED M8325s rotor inertia (Q1 open)
line(f"  motor rotor (assumed {J_rotor} kg m2) adds {J_rotor*Gm**2/rmid_sq**2:.0f} kg of felt mass at mid-stroke - leave it coupled")
line("  virtual mode (discs off): the drive's own felt mass is hub %.0f kg + rotor %.0f kg at mid-stroke, below the 150 kg the virtual-flywheel sim renders"
     % (S["hub_I"]/rmid_sq**2, J_rotor*Gm**2/rmid_sq**2))
line("  hybrid mode (discs on): the motor can only ADD force (eccentric boost) up to the figures above; it cannot make the discs feel lighter")
out["motor"] = dict(G=Gm, belt_T=Tbelt)
line("")
# ----------------------------------------------------------------- 8. equivalence to published YoYo Squat inertias
line("=== 8. What our settings equal on a YoYo Squat (r = 10 mm shaft, strap winding on itself) ===")
ry = 0.010 + t/2
r_mid_yoyo = r_for(0.225, ry, t)                 # mid-stroke of a 0.45 m half squat
line(f"YoYo-class reel, mid-stroke strap radius {r_mid_yoyo*1e3:.1f} mm (strap thickness ASSUMED equal to ours)")
for name, I, m in [combos[0], combos[1], combos[4], combos[8], combos[16], combos[-1]]:
    M = I/rmid_sq**2
    line(f"  ours {name:10s} felt {M:5.0f} kg  ~ YoYo {M*r_mid_yoyo**2:5.3f} kg m2")
I_F = S["hub_I"] + sum(dinfo[k][1] for k in "ABCDE") + dinfo["D"][1]
line(f"  ours + optional 6th disc F (D400 x 10): felt {I_F/rmid_sq**2:5.0f} kg ~ YoYo {I_F/rmid_sq**2*r_mid_yoyo**2:5.3f} kg m2")
line("Published YoYo work uses 0.11 / 0.22 / 0.33 kg m2 (Munoz-Lopez 2022). Calibrating this model to its 0.32 m/s mean at 0.11")
line("needs F0 ~ 350 N, i.e. far lower net strap force than the F0 values in section 4: treat section 4 velocities as upper bounds.")
out["yoyo_equiv"] = dict(r_mid_yoyo_mm=r_mid_yoyo*1e3, I_with_F=I_F)
line("")
# ----------------------------------------------------------------- 9. slip pack setting (fabrication release)
line("=== 9. Slip pack: Belleville stack and nut setting ===")
E_, nu_ = 206e3, 0.3
def bv_force(De, Di, t_, h0, s_):          # Almen-Laszlo (DIN EN 16983), no friction; matches DIN 2093 tables (12.0 kN for 50x25.4x3)
    d = De/Di; K1 = (1/math.pi)*((d - 1)/d)**2/((d + 1)/(d - 1) - 2/math.log(d))
    return 4*E_/(1 - nu_**2)*t_**4/(K1*De**2)*(s_/t_)*((h0/t_ - s_/t_)*(h0/t_ - s_/(2*t_)) + 1)
r_eff = (84 + 44)/4/1e3                    # uniform-wear mean radius of a D84/D44 facing
line(f"facings D84/D44 -> effective radius {r_eff*1e3:.0f} mm, 2 friction faces")
for mu in (0.30, 0.35, 0.40, 0.45):
    FN = S["slip_T"]/(2*mu*r_eff)
    line(f"  mu {mu:.2f}: clamp needed for {S['slip_T']:.0f} N m = {FN/1e3:.2f} kN")
line("3 x DIN 2093 B 50 x 25.4 x 2 (h0 1.4) in series: force vs deflection per disc, and nut travel from first contact")
tbl = []
for f in (0.2, 0.3, 0.4, 0.5, 0.6, 0.75):
    sd = f*1.4; F = bv_force(50, 25.4, 2.0, 1.4, sd)
    line(f"  s = {sd:.2f} mm/disc ({f:.2f} h0): {F/1e3:.2f} kN, nut travel {3*sd:.2f} mm = {3*sd/1.5:.2f} turns of M25x1.5; "
         f"slip torque at mu 0.35: {2*0.35*r_eff*F:.0f} N m")
    tbl.append(dict(s=sd, F=F))
F_set = bv_force(50, 25.4, 2.0, 1.4, 0.70); F_worn = bv_force(50, 25.4, 2.0, 1.4, 0.70 - 0.5/3)
line(f"design point 0.70 mm/disc = {F_set/1e3:.2f} kN; after 0.5 mm total facing wear {F_worn/1e3:.2f} kN "
     f"(-{(1 - F_worn/F_set)*100:.0f} % slip torque): re-check the setting every few months")
line(f"calibration lever: slip at {S['slip_T']:.0f} N m = {S['slip_T']/0.3/9.81:.1f} kg hung at 300 mm (strap tied to an anchor)")
out["slip_pack"] = dict(r_eff=r_eff, F_set=F_set, F_worn=F_worn, table=tbl)
line("")

# ----------------------------------------------------------------- 10. frame hand checks at the slip cap (FEA still recommended)
line("=== 10. Frame hand checks at the slip cap ===")
Fc = S["slip_T"]/rc0
Fo = Fc*S["brg_b"]/(S["brg_a"] + S["brg_b"]); Fi = Fc - Fo
lever_y = 0.178 - 0.0675                   # bearing line to the spine front face
Mo = Fo*lever_y
zs = [0.030, 0.150, 0.270]                 # back-edge M6 bolts above the plate's bottom edge
k = Mo/sum(z*z for z in zs)
line(f"  bearing loads {Fo/1e3:.2f} kN outboard / {Fi/1e3:.2f} kN inboard; side plate cantilever {lever_y*1e3:.0f} mm -> {Mo:.0f} N m")
line(f"  3 x M6 8.8 into the plate's back edge: max tension {k*zs[-1]:.0f} N + shear {Fo/3:.0f} N per bolt "
     f"(M6 8.8 proof 16 kN; 18 mm thread in 6082 >> 5 kN pull-out)")
T_tw = Fc*lever_y
for tsp in (0.012, 0.020):
    J = (1/3)*0.370*tsp**3; tau = T_tw/((1/3)*0.370*tsp**2)
    th = T_tw*0.300/(26e9*J)
    line(f"  spine {tsp*1e3:.0f} mm as an open plate in torsion ({T_tw:.0f} N m over ~300 mm): tau {tau/1e6:.0f} MPa, twist {math.degrees(th):.2f} deg"
         f" (at 1.31 kN: {math.degrees(th)*1310/Fc:.2f} deg)")
M_side = Fc*0.303
line(f"  sideways moment at the rack bracket (drop line 303 mm from the upright): {M_side:.0f} N m, same as the drive's own check")
out["frame"] = dict(Fo=Fo, Fi=Fi, M_side=M_side, T_twist=T_tw)
line("")
# ----------------------------------------------------------------- 11. rev B shaft: plain bar, notches in rotating bending
line("=== 11. Rev B shaft (plain D25 h9 bar, DIN 471 groove instead of a D30 shoulder, no pulley keyway) ===")
line("The strap load is fixed in direction while the shaft turns, so every notch sees fully reversed bending once per revolution.")
# stations from parameters_used.json (yoyo.py GEO): bearings at -370.5 / -223.0, reel centre -303.0
xo, xi, xr = -370.5, -223.0, -303.0
span = xi - xo
def M_at(F, x):                                   # simply supported, load at the reel centre
    Ro, Ri = F*(xi - xr)/span, F*(xr - xo)/span
    return (Ro*(x - xo) if x <= xr else Ri*(xi - x))/1000.0
def W(d): return math.pi*(d/1000)**3/32
b_k, t_k = 8.0, 4.0
W_key = (math.pi*25**3/32 - b_k*t_k*(25 - t_k)**2/(2*25))*1e-9
notches = [  # name, x (mm), section modulus, Kf (textbook-level estimate)
    ("DIN 471 groove (d 23.9)", -333.15, W(23.9), 4.0),
    ("pressure-plate keyway (end at -285.5)", -285.5, W_key, 2.0),
    ("M25x1.5 thread root (d3 23.16), start at -272", -272.0, W(23.16), 2.8)]
mats = [("42CrMo4+QT, Rm ~1000", 1000e6), ("C45+C bright, Rm ~650", 650e6)]
line("  endurance limit estimate: 0.45 Rm x 0.85 (surface) x 0.9 (size); Kf from textbook ranges, not measured")
loads = [("working 1.31 kN", 1310.0), ("boosted eccentric 2.5 kN (sec. 8)", 2500.0), ("slip cap 3.59 kN (rare)", 3590.0)]
res11 = {}
for nm, x, Wn, Kf in notches:
    for ln, F in loads:
        sig = Kf*M_at(F, x)/Wn
        res11[(nm, ln)] = sig
        line(f"  {nm:46s} {ln:34s} M {M_at(F, x):5.1f} N m -> local {sig/1e6:5.0f} MPa; " +
             ", ".join(f"SF {0.45*Rm*0.85*0.9/sig:4.1f} ({mn.split(',')[0]})" for mn, Rm in mats))
Re = 750e6
FN = math.pi*23.9e-3*0.55e-3*Re/2
line(f"  groove axial capacity (projected flank 0.55 mm at Re/2, 42CrMo4+QT): ~{FN/1e3:.0f} kN vs the 3.5 kN clutch clamp. Ring rating: check the maker's DIN 471 table")
line("  -> with 42CrMo4+QT every notch keeps SF > 1.5 in fatigue at the boosted eccentric load; C45 falls to SF 1.5 (boost) and 1.0 (cap) at the groove. Keep 42CrMo4+QT.")
out["rev_b_shaft"] = {f"{k[0]} | {k[1]}": v/1e6 for k, v in res11.items()}
line("")
with open(os.path.join(OUT, "sizing_results.json"), "w") as f: json.dump(dict(inputs=S, **out), f, indent=1, default=float)
with open(os.path.join(OUT, "sizing_output.txt"), "w") as f: f.write("\n".join(REPORT) + "\n")
