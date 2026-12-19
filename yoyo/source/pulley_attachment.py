"""Rack pulley attachment (2026-12-19): a pin-on strap roller higher up the same upright. The yo-yo module sits low with
the 180-degree exit pointing UP; the strap runs up to this roller and leaves toward the user (face pulls, rows, high pulls).
Frame: the rack frame of the drive/yo-yo (X along the module shaft, -Y toward the user, +Z up, upright centre X = Y = 0).
This attachment's own datum: Z = 0 at the roller centre. The pins sit in rack holes like the module bracket's.
Run from source/:  python3 pulley_attachment.py  -> ../pulley/ (STEP, parts, render, pulley_output.txt)"""
import os, io, sys, math, json, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "trainer-drivetrain", "source"))
with contextlib.redirect_stdout(io.StringIO()):
    import yoyo as Y
import cadquery as cq
from cadquery import Vector as V
from parts import box, cyl, cylX, cylY, cylZ, tube, fuse

OUT = os.path.join(os.environ.get("YOYO_OUT", os.path.join(HERE, "..")), "pulley"); os.makedirs(f"{OUT}/parts", exist_ok=True)
P = dict(upright=75.0, wall=3.0, hole_pitch=50.8, bt=8.0,
         pin_z=(-2*50.8, 2*50.8),          # pins 4 hole pitches apart, symmetric about the roller centre height
         rhs=80.0, rhs_t=5.0,              # arm: SHS 80 x 80 x 5 S355J2H
         cheek_t=10.0, roller_pitch_r=40.0, axle_d=20.0,
         exit_deg=0.0)                     # strap leaves horizontally toward the user (0); + = upward face pull
u, bt = P["upright"]/2, P["bt"]
XR, YS = Y.XR, Y.YS
YC = YS - P["roller_pitch_r"]              # roller centre: its rear tangent sits on the strap line coming up from the module
ZC = 0.0
parts = []
def add(n, s, c, g="pulley"): parts.append((n, s, c, g))
DARK, STEEL, ALU, RACK, STRAP, RED = (0.25, 0.26, 0.28), (0.55, 0.57, 0.60), (0.75, 0.77, 0.80), (0.15, 0.20, 0.35), (0.95, 0.75, 0.15), (0.8, 0.1, 0.1)

# ---- upright reference
rk = box(-u, u, -u, u, -500, 400).cut(box(-u + P["wall"], u - P["wall"], -u + P["wall"], u - P["wall"], -501, 401))
for k in range(-9, 8):
    rk = rk.cut(cylX(25.5, -50, 50, 0, k*P["hole_pitch"]))
add("rack upright 75 x 75 (reference)", rk, RACK, "rack")

# ---- U bracket (as the module's: 8 mm S355 wrap around the upright's front), welded to the arm
z0, z1 = P["pin_z"][0] - 45, P["pin_z"][1] + 45
br = fuse(box(-u - bt - 0.5, u + bt + 0.5, -u - 10, -u, z0, z1),
          box(-u - bt - 0.5, -u - 0.5, -u - 10, u + 20, z0, z1), box(u + 0.5, u + bt + 0.5, -u - 10, u + 20, z0, z1))
for z in P["pin_z"]:
    br = br.cut(cylX(25.6, -60, 60, 0, z))
# ---- arm: SHS along -X from the bracket's outboard side to the roller plane, front face flush with the bracket front
a = P["rhs"]; ta = P["rhs_t"]
ya0, ya1 = -u - 10 - a, -u - 10
xa0, xa1 = XR - 30.0, -u - bt - 0.5
arm = box(xa0, xa1, ya0, ya1, ZC - a/2, ZC + a/2).cut(box(xa0 - 1, xa1 + 1, ya0 + ta, ya1 - ta, ZC - a/2 + ta, ZC + a/2 - ta))
arm = arm.fuse(box(xa0, xa0 + 6, ya0, ya1, ZC - a/2, ZC + a/2))            # end cap
# ---- cheeks: 10 mm plates either side of the roller, from the arm's front face forward past the roller
gap = 22.0/2 + 1.5
ch_y0, ch_y1 = YC - 55.0, ya0 + 0.01
cheeks = []
for s_ in (-1, 1):
    xc0 = XR + s_*gap if s_ > 0 else XR - gap - P["cheek_t"]
    ck = box(xc0, xc0 + P["cheek_t"], ch_y0, ch_y1, ZC - a/2, ZC + 50.0)
    ck = ck.fuse(cylX(110, xc0, xc0 + P["cheek_t"], YC, ZC)).cut(cylX(P["axle_d"] + 0.5, xc0 - 1, xc0 + P["cheek_t"] + 1, YC, ZC))
    ck = ck.cut(cylX(10.5, xc0 - 1, xc0 + P["cheek_t"] + 1, YC - 30.0, ZC - 45.0))       # tie rod hole (front, below the roller)
    cheeks.append(ck)
weld = fuse(br, arm, *cheeks)
add("pulley bracket weldment (S355: U bracket 8 mm + SHS 80x80x5 arm + 2 x 10 mm cheeks)", weld, DARK)
for z in P["pin_z"]:
    add(f"1in lynch-pin rack pin z{z:.0f}", fuse(cylX(25, -u - bt - 6, u + bt + 22, 0, z), cylX(38, -u - bt - 12, -u - bt - 1, 0, z)), STEEL)
    add(f"lynch pin z{z:.0f}", cylY(6, -20, 20, u + bt + 14, z), RED)
add("strap roller (yoyo strap_roller, 2 x 6204-2RS)", Y.strap_roller((XR, YC, ZC)), ALU)
add("axle D20 + 2 x M20 nuts", cylX(P["axle_d"], XR - gap - P["cheek_t"] - 12, XR + gap + P["cheek_t"] + 12, YC, ZC), STEEL)
add("tie rod M10 + spacer tube D16", cylX(16, XR - gap, XR + gap, YC - 30.0, ZC - 45.0), STEEL)

# ---- strap: up from the module (rear tangent on Y = YS), over the roller, out toward the user
t = 1.1; r_ = P["roller_pitch_r"]
def strap_quad(p0, p1):
    d = (p1[0] - p0[0], p1[1] - p0[1]); L = math.hypot(*d); n = (-d[1]/L*t/2, d[0]/L*t/2)
    q = [(p0[0] - n[0], p0[1] - n[1]), (p1[0] - n[0], p1[1] - n[1]), (p1[0] + n[0], p1[1] + n[1]), (p0[0] + n[0], p0[1] + n[1])]
    return cq.Workplane("YZ", origin=(XR - 10, 0, 0)).polyline(q).close().extrude(20.0).val()
ex = math.radians(P["exit_deg"])
up = strap_quad((YS, ZC - 700.0), (YS, ZC))
arcpts = [(YC + r_*math.cos(math.radians(a_)), ZC + r_*math.sin(math.radians(a_))) for a_ in range(0, 91 + int(P["exit_deg"]), 10)]
segs = [strap_quad(arcpts[i], arcpts[i + 1]) for i in range(len(arcpts) - 1)]
p_top = arcpts[-1]
out = strap_quad(p_top, (p_top[0] - 600*math.cos(ex), p_top[1] + 600*math.sin(ex)))
add("strap (up from the module, out to the user)", fuse(up, out, *segs), STRAP, "strap")

# ============================================================ statics and sizing
L = []
def line(s=""): L.append(s); print(s)
line("=== Rack pulley attachment: free body and sizing ===")
line("Setup: yo-yo module low on the rack, 180-deg exit pointing UP; strap runs up to this roller and leaves toward the user.")
line("")
line("1. Free body of rack + module + pulley (the strap between module and roller is internal):")
line("   - the module is pulled UP with F, the roller DOWN with F: these cancel inside the rack.")
line("   - what is left is the user's pull: F toward the user at the roller height h.")
line("   So the redirect does NOT take the horizontal load off the rack. Net outside load = F horizontal at h,")
line("   overturning moment = F x h, exactly as a direct horizontal exit at height h.")
for lab, F in (("working 1.31 kN", 1310.0), ("slip cap 3.59 kN", 3590.0)):
    for h in (1.2, 1.6):
        line(f"   {lab}, roller at {h} m: horizontal {F:.0f} N, overturning moment {F*h:.0f} N m about the floor")
line("   Who carries it depends on where the user's feet push:")
line("   - feet on the floor (or a platform not tied to the rack): floor friction under the rack + the WALL ANCHORS.")
line("     With the feet as a pivot and anchors at height H, anchor pull-out ~ F x h / H: at 1.31 kN, h 1.6 m, H 2.0 m -> ~1.05 kN.")
line("   - feet on a platform BOLTED to the rack's feet: the user pushes the platform toward the rack with F, which")
line("     cancels the strap's pull inside rack + platform. The wall anchors see ~0; the couple F x (h - foot height)")
line("     goes through the rack-to-platform bolts. This is what protects the anchors (or a foot bar bolted to the rack base).")
F = 3590.0
# resultant on the roller: strap in (pulling DOWN along -Z) + strap out (pulling toward the user, -Y, tilted up by ex)
Fin = (0.0, 0.0, -F); Fout = (0.0, -F*math.cos(ex), F*math.sin(ex))
Rv = tuple(Fin[i] + Fout[i] for i in range(3)); Rm = math.sqrt(sum(c*c for c in Rv))
line("")
line(f"2. Roller resultant at the slip cap (exit {P['exit_deg']:.0f} deg): {Rm:.0f} N, components Y {Rv[1]:.0f}, Z {Rv[2]:.0f} (90 deg wrap -> F x 1.41)")
# moments about the pin centroid (0, -u, 0)
r = (XR/1000, (YC - (-u))/1000, 0.0)
M = (r[1]*Rv[2] - r[2]*Rv[1], r[2]*Rv[0] - r[0]*Rv[2], r[0]*Rv[1] - r[1]*Rv[0])
line(f"   moments at the pins: about X {M[0]:.0f}, about Y (sideways) {M[1]:.0f}, about Z (torsion on the upright) {M[2]:.0f} N m")
arm_p = P["pin_z"][1] - P["pin_z"][0]
pin_couple = abs(M[0])/(arm_p/1000)
pin = math.hypot(Rm/2, pin_couple)
tors = abs(M[2])/0.075/2 + abs(M[1])/(arm_p/1000)/2
line(f"   pin shear (force share + X-couple over {arm_p:.0f} mm): {pin:.0f} N per pin -> 1in pin, 2 shear planes: {pin/2/491:.0f} MPa")
line(f"   bearing per pin per upright wall (torsion over 75 mm + sideways couple): ~{tors:.0f} N -> {tors/(25*3):.0f} MPa on a 3 mm wall (ASSUMED)")
# arm root
rr = ((XR - xa1)/1000, (YC - (ya0 + ya1)/2)/1000, 0.0)
Ma = (rr[1]*Rv[2] - rr[2]*Rv[1], rr[2]*Rv[0] - rr[0]*Rv[2], rr[0]*Rv[1] - rr[1]*Rv[0])
I = (a**4 - (a - 2*ta)**4)/12; W = I/(a/2)
sig = (abs(Ma[1]) + abs(Ma[2]))*1e3/W
tau = abs(Ma[0])*1e3/(2*(a - ta)**2*ta)
line(f"   arm root (SHS {a:.0f}x{a:.0f}x{ta:.0f}): bending {abs(Ma[1]):.0f} + {abs(Ma[2]):.0f} N m -> {sig:.0f} MPa at the corner, torsion {abs(Ma[0]):.0f} N m -> {tau:.0f} MPa")
line(f"   S355: SF {355/math.hypot(sig, math.sqrt(3)*tau):.1f} to yield at the cap; at 1.31 kN working the stress range is {sig*1310/3590:.0f} MPa (weld detail ~FAT 71: fine)")
sp = 22.0 + 2*1.5 + P["cheek_t"]
Mx = Rm*sp/4/1000
line(f"   axle D20 (span {sp:.0f} mm, centre load): {Mx*1e3/(math.pi*20**3/32):.0f} MPa; 2 x 6204-2RS C0 6.55 kN each -> static SF {2*6550/Rm:.1f}")
line(f"   cheeks 10 mm S355: bearing at the axle {Rm/2/(20*10):.0f} MPa")
line("")
line("3. Strap length: the leg from the module to the roller is dead length (not on the reel). With the module at its lowest")
line("   stop and the roller at 1.6 m that is ~1.3 m, plus ~0.6 m ROM + handle: buy 4 m of webbing instead of 3.")
open(f"{OUT}/pulley_output.txt", "w").write("\n".join(L) + "\n")

if __name__ == "__main__":
    assy = cq.Assembly(name="rack_pulley_attachment")
    for i, (n, s, c, g) in enumerate(parts):
        assy.add(s, name=f"{i:02d}_{n[:40]}".replace(" ", "_").replace("/", "-"), color=cq.Color(*c))
    assy.save(f"{OUT}/rack_pulley_attachment.step")
    cq.exporters.export(cq.Workplane().add(weld), f"{OUT}/parts/pulley_bracket_weldment.step")
    json.dump(dict(params=P, roller_centre=(XR, YC, ZC), resultant_cap_N=Rm), open(f"{OUT}/parameters_used.json", "w"), indent=1)
    # render
    import types
    src = open(os.path.join(HERE, "render.py")).read()
    src = src[:src.index("XR, YS = Y.XR, Y.YS")]                     # only the helper functions, not the yo-yo shots
    RD = types.ModuleType("rd"); RD.__dict__["__file__"] = os.path.join(HERE, "render.py")
    exec(compile(src, "render_helpers", "exec"), RD.__dict__)
    RD.OUT = OUT
    acts = RD.actors_for(parts)
    RD.shot("pulley_iso.png", acts, (XR - 900, YS - 1300, 600), (XR / 2, YS - 80, -60), zoom=1.3,
            title="Rack pulley attachment: strap comes UP from the yo-yo module, over the roller, out toward the user")
    RD.shot("pulley_side.png", acts, (XR - 1800, YC - 100, 0), (XR, YC + 40, -80), zoom=1.4,
            title="Side view along the roller axis")
