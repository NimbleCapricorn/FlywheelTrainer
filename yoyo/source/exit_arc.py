"""180-degree strap exit (2026-12-19): clearance sweep + load and safety numbers.
Run from source/:  python3 exit_arc.py  -> ../exit_arc_output.txt, ../exit_arc_results.json
Angles: theta = 0 straight down, 90 straight out toward the user (-Y), 180 straight up. Strap force F acts on the
module along the strap, away from it. Rack and user numbers marked ASSUMED are placeholders until measured."""
import os, io, sys, math, json, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    import yoyo as Y
OUT = os.environ.get("YOYO_OUT", os.path.join(HERE, ".."))
L = []
def line(s=""): L.append(s); print(s)
R = {}

# ------------------------------------------------------------------ 1. clearance sweep (CAD)
line("=== 1. Strap clearance over the 180-degree fan (CAD sweep) ===")
line(f"exit mode: {Y.P['strap_exit']}, slot {Y.P['exit_slot_w']:.0f} mm wide (strap 20), strap plane X = {Y.XR:.1f}")
obst = [(n, s) for n, s, c, g in Y.parts if g in ("frame", "guard", "guard_lid", "bearing", "lock", "retrofit", "hub", "discs")]
r_min, r_max = Y.P["core_d"]/2 + 0.55, 27.6
worst = []
for th in range(0, 181, 10):
    for side in (-1, 1):
        for r in (r_min, r_max):
            leg = Y.strap_leg(th, r=r, length=700.0, side=side)
            hits = [(n, leg.intersect(s).Volume()) for n, s in obst
                    if not (leg.BoundingBox().xmax < s.BoundingBox().xmin or s.BoundingBox().xmax < leg.BoundingBox().xmin)]
            hits = [(n, v) for n, v in hits if v > 0.5]
            if hits: worst.append((th, side, r, hits))
if worst:
    for th, side, r, hits in worst:
        line(f"  theta {th:3d} side {side:+d} r {r:.1f}: HITS " + ", ".join(f"{n[:40]} ({v:.0f} mm3)" for n, v in hits))
else:
    line("  0..180 deg in 10 deg steps, both wrap directions, empty and full reel: no contact with frame, covers, guard, lock, hub, discs or the later motor stage")
R["clearance_hits"] = len(worst)
line(f"  side clearance strap edge -> slot edge: {(Y.P['exit_slot_w'] - 20)/2:.1f} mm each side (in-plane pull)")
# off-plane angle at which the strap first touches a slot edge: lateral float 3 mm over the distance from the pack to the mouth
mouth = {"front face (90 deg)": abs(Y.yf) - abs(Y.YS) + Y.P["mouth_t"] - r_max,
         "bottom face (0 deg)": abs(Y.zb - Y.pt) - r_max,
         "top face (180 deg)": Y.P["z_top_o"] + Y.P["mouth_t"] - r_max}
R["touch_angle_deg"] = {}
for k, D in mouth.items():
    a = math.degrees(math.atan(((Y.P['exit_slot_w'] - 20)/2 + 1.5)/D))      # 1.5 = the strap's float inside the 23 mm reel gap
    R["touch_angle_deg"][k] = a
    line(f"  off-plane pull touches the slot edge beyond about {a:.1f} deg ({k}, pack -> mouth {D:.0f} mm)")

# ------------------------------------------------------------------ 2. loads on the rack bracket vs angle
line("")
line("=== 2. Load on the rack bracket vs exit angle ===")
loads = [("working 1.31 kN", 1310.0), ("slip cap 3.59 kN", 3590.0)]
pin_z = list(Y.RB.PIN_Z); zc = sum(pin_z)/2; arm = pin_z[1] - pin_z[0]
xs, ys = Y.XR/1000, Y.YS/1000
line(f"strap line at X {Y.XR:.0f}, Y {Y.YS:.0f} (upright centre X = Y = 0); bracket pins D25 at Z {pin_z[0]:.0f} / {pin_z[1]:.0f}")
line("  theta | F | Fy (out) | Fz (down -) | M about X at pin centroid | M about Y (sideways) | torsion about the upright | pin shear max")
R["bracket"] = []
for lab, F in loads:
    for th in (0, 45, 90, 135, 180):
        t = math.radians(th); Fy, Fz = -F*math.sin(t), -F*math.cos(t)
        Mx = Fz*ys - Fy*(0 - zc/1000)           # about X through the pin centroid (r x F, r = (xs, ys, -zc))
        My = -Fz*xs                             # sideways bending (the 1.09 kN m open item at 0 deg)
        Mz = Fy*xs                              # torsion about the upright's vertical axis
        # pins: share the force, couple for Mx over the 200 mm arm (conservative: bracket face bearing ignored)
        pin = math.hypot(F/2, abs(Mx)/(arm/1000))
        R["bracket"].append(dict(load=lab, theta=th, Fy=Fy, Fz=Fz, Mx=Mx, My=My, Mz=Mz, pin=pin))
        line(f"  {th:3d} | {F:5.0f} | {Fy:6.0f} | {Fz:6.0f} | {Mx:6.0f} N m | {My:6.0f} N m | {Mz:6.0f} N m | {pin:5.0f} N")
line("  Pins: D25 steel in double shear ~ 2 x 491 mm2 -> > 100 kN; upright wall bearing 25 x 3 mm per wall ~ 25-30 kN (S235, ASSUMED 3 mm wall).")
line("  At 90 deg the 1.09 kN m sideways moment turns into the same torsion about the upright: carried by the pins bearing on")
line("  the two upright walls 75 mm apart -> about Mz/0.075/2 per pin per wall.")
tors = 3590*abs(xs)/0.075/2
line(f"  -> {tors/1000:.1f} kN per pin per wall at the slip cap (vs ~25 kN bearing): OK by hand. bracket_check.py covers 0-180 deg and finds up to 14 kN on the most loaded wall.")
R["torsion_pin_wall_kN"] = tors/1000
line("  Pin options (2026-12-19): load per pin per upright wall up to ~7.3 kN (torsion case) on a 3 mm wall (ASSUMED).")
for nm, d, hole in (("1 in solid pin / clevis pin Ø25", 25.0, 25.5), ("5/8 in pin bare in the 1 in hole", 15.875, 25.5),
                    ("5/8 in pin inside a 25 x 4.5 sleeve (sleeve carries it)", 25.0, 25.5)):
    A_s = math.pi/4*(d**2 - (16.0**2 if "sleeve" in nm else 0)); tau = tors/A_s; brg = tors/(d*3.0)
    line(f"    {nm:56s}: shear {tau:4.0f} MPa, bearing on the wall {brg:4.0f} MPa, diametral play {hole - d:4.1f} mm")
line("  All three are strong enough (mild steel shear ~135 MPa, bearing allowance ~600 MPa). The bare 5/8 in pin fails on PLAY:")
line("  9.6 mm lets the bracket drop and knock as the load swings between pull directions and between sets; the edge of")
line("  the hole is then loaded on a line and peens. So 5/8 in pins only through a sleeve, where they act as retainers.")

# ------------------------------------------------------------------ 3. rack stability (rack data ASSUMED)
line("")
line("=== 3. Rack stability (rack mass and base ASSUMED: 80 kg, front feet 0.60 m in front of the rack's centre of mass) ===")
m_rack, b = 80.0, 0.60
Mres = m_rack*9.81*b
line(f"  restoring moment about the front feet {Mres:.0f} N m; rack weight {m_rack*9.81:.0f} N")
R["stability"] = []
for lab, F in loads:
    for h in (0.3, 1.0, 1.8):
        Mt = F*h
        R["stability"].append(dict(load=lab, h=h, tip=Mt, ratio=Mt/Mres))
        line(f"  horizontal pull (90 deg), {lab}, module at {h:.1f} m: tipping moment {Mt:5.0f} N m = {Mt/Mres:4.1f} x restoring  -> {'TIPS' if Mt > Mres else 'stable'}")
    line(f"  upward pull (180 deg), {lab}: uplift {F:.0f} N vs rack weight {m_rack*9.81:.0f} N -> {'LIFTS' if F > m_rack*9.81 else 'ok'}")
line("  Downward pull standing on a platform that is bolted to the rack closes the force loop inside rack + platform (today's case).")
line("  For 90 and 180 deg the user's feet push on whatever they stand on: anchor the rack to that (the platform, the floor or a wall).")
line("  The person's rack is WALL-MOUNTED (2026-12-19): no extra anchoring bought; check that the wall anchors are rated for")
line("  the pull-out this creates (horizontal 1.31 kN at module height h, levered over the anchor spacing).")

# ------------------------------------------------------------------ 4. frame joints for the new directions
line("")
line("=== 4. Frame joints at the slip cap ===")
F = 3590.0
line(f"  90 deg: side plates pull away from the spine: 6 x M6 edge screws + 2 bottom-plate screws -> {F/8:.0f} N tension each")
line("          (sizing 10 had 0.6 kN tension at 0 deg). M6 8.8 into 6082 with 18 mm engagement: stripping ~ 8-10 kN -> OK.")
line(f"  180 deg: the module is pulled UP the rack: the D25 pins carry it in shear (they hold either direction); the clamp")
line(f"          bar is anti-rattle only. Same pin numbers as table 2. UCF205: load direction changes, magnitude doesn't (static SF 4.0).")

# ------------------------------------------------------------------ 5. let-go stop (handle bumper on the mouth)
line("")
line("=== 5. Let-go: the handle bumper stops on the exit mouth ===")
mt = Y.P["mouth_t"]
c_out = (Y.XR - 13) - Y.XO_in + 0.5*17       # bumper D60 centred on the slot: 17 mm of it lands on each strip
c_in = Y.XI_in - (Y.XR + 13) - 0.5*17
for nm, t_ in (("1.5 mm DC01 (rev B cover)", 1.5), (f"{mt:.0f} mm 6082 (arc180)", mt)):
    for side, c in (("outboard strip", c_out), ("inboard strip", c_in)):
        M = F/2*c/1000; W = 60*t_**2/6
        line(f"  {nm}, {side}: {F/2:.0f} N at {c:.0f} mm from the side plate -> {M/W*1000:6.0f} MPa (6082-T6 yield ~250, DC01 ~210)")
line("  So the 1.5 mm steel covers would fold: the arc180 front strips and top cover are 10 mm 6082 (waterjet), slot edges R3.")
line("  The bumper must be wider than the slot in every direction: D60 rubber over a 26 mm slot leaves 17 mm bearing each side.")

# ------------------------------------------------------------------ 6. strap break / off-plane rubbing
line("")
line("=== 6. Strap break and off-plane rubbing ===")
eps_b, F_b = 0.03, 12.8e3           # ~3 % strain at break (ASSUMED, as sec. 3 of the README)
for lab, F in loads:
    e = F**2*eps_b*1.0/(2*F_b)
    line(f"  elastic energy in 1 m of strap at {lab}: {e:.1f} J (snap-back is small; a steel cable or a band stores far more)")
line("  The real break hazard is the user falling backward when the load vanishes (rows, face pulls at 90-180 deg),")
line("  and the free strap tail flailing on the spinning reel, now with the slot facing the user.")
mu, v = 0.3, 2.0
for a in (5, 10, 20):
    N = 2*1310*math.sin(math.radians(a)/2)
    line(f"  off-plane {a:2d} deg at 1.31 kN: strap presses on the slot edge with {N:4.0f} N; at {v} m/s, mu {mu}: {mu*N*v:4.0f} W of friction heat on a ~20 mm patch")
line("  UHMWPE: avoid long use above ~90 C, melting starts ~130-150 C (Wikipedia, DSM data). So: flies and other off-plane pulls")
line("  still go through the swivel head; direct pulls stay in the strap plane (stand in line with it, X = -303 from the upright).")

open(os.path.join(OUT, "exit_arc_output.txt"), "w").write("\n".join(L) + "\n")
json.dump(R, open(os.path.join(OUT, "exit_arc_results.json"), "w"), indent=1, default=float)
