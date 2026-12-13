"""Yo-yo (isoinertial) flywheel module, motor-ready (2026-12-13). Concept-level CAD, not for fabrication.
Same rack bracket, same strap/rope drop line (X -303, Y -178) and same hanger bolt pattern as the motorized drive,
so the platform carriage and the swivel head serve both modules.
Frame: the DRIVE frame. X along the shaft, -Y toward the user, +Z up, upright centre X = Y = 0; Z = 0 is the yo-yo shaft axis.
Run:  python3 yoyo.py   -> STEP / STL / DXF / parameters into ../ (YOYO_OUT overrides)."""
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "trainer-drivetrain", "source"))
import cadquery as cq
from cadquery import Vector as V
from parts import box, cyl, cylX, cylY, cylZ, tube, fuse, timing_pulley, belt_loop, centre_for_belt, m8325s
os.environ.setdefault("OUT", "/tmp/drive_ref_unused")
import assembly as A                                  # rack + bracket reference and the drive's drop line

OUT = os.environ.get("YOYO_OUT", os.path.join(HERE, ".."))
P = dict(
    # strap reel = the clamped member of a friction slip pack (caps strap force at slip_T / r)
    core_d=34.0, strap_w=20.0, strap_t=1.1, strap_gap=23.0, reel_flange_t=5.0, reel_flange_d=84.0,
    facing_t=3.0, fixed_flange_t=10.0, fixed_flange_d=84.0, shoulder_d=30.0,
    pressure_plate_t=8.0, belleville_stack=12.0, belleville_d=50.0, km_nut_t=11.0, km_nut_d=45.0,
    slip_T=63.0,                       # N m, set by the KM5 nut on the Belleville stack (calibrate, see README)
    shaft_d=25.0,                      # 42CrMo4 QT, D25 bearing seats
    # frame (6082-T6 plates, as the drive) and bearings: UCF205 4-bolt flange units (bolt-on -> cells later)
    plate_t=12.0, y_back=-59.5, y_front=-275.0, z_bot=-170.0, ucf_sq=86.0, ucf_bolt=64.0, ucf_h=27.0,
    # disc hub + discs (outboard, quick change: 2 drive pins + ball-lock pin)
    hub_flange_d=120.0, hub_flange_t=22.0, spigot_d=40.0, spigot_len=66.0, pin_pcd=80.0, pin_d=10.0,
    discs=[("A", 250.0, 3.0), ("B", 300.0, 5.0), ("C", 400.0, 5.0), ("D", 400.0, 10.0), ("E", 400.0, 10.0)],
    guard_d=450.0, guard_t=2.0,
    # later motor stage (drawn ghosted): HTD 8M 30 mm 22T:72T, belt 8M-800 (ASSUMED length)
    belt_L=800.0, motor_angle_deg=90.0,
    # strap pose for the snapshot: payout stored on the reel
    payout_shown=0.5, strap_stub=420.0,
)
XR, YS, ZS = A.XH, A.Y_ROPE, 0.0      # reel centre on the drive's drop line
pt = P["plate_t"]
parts = []
def add(n, s, c, g): parts.append((n, s, c, g))
ALU, STEEL, DARK, BLACK, RED, STRAP, FRIC, GUARD, BRASS = ((0.75, 0.77, 0.80), (0.55, 0.57, 0.60), (0.25, 0.26, 0.28),
    (0.08, 0.08, 0.09), (0.80, 0.10, 0.10), (0.95, 0.75, 0.15), (0.45, 0.25, 0.15), (0.30, 0.55, 0.75), (0.80, 0.65, 0.30))
DISC_C = {"A": (0.85, 0.30, 0.25), "B": (0.95, 0.65, 0.20), "C": (0.30, 0.65, 0.35), "D": (0.25, 0.40, 0.75), "E": (0.45, 0.30, 0.70)}

# ============================================================ X stations along the shaft (outboard = -X)
g2 = P["strap_gap"]/2
x_rf_o = XR - g2 - P["reel_flange_t"]                 # reel outer flange, outboard face
x_rf_i = XR + g2 + P["reel_flange_t"]
x_fix0 = x_rf_o - P["facing_t"] - P["fixed_flange_t"]  # fixed friction flange (keyed, against the D30 shoulder)
x_sh0 = x_fix0 - 8.0                                   # D30 shoulder
x_pp1 = x_rf_i + P["facing_t"] + P["pressure_plate_t"]
x_bs1 = x_pp1 + P["belleville_stack"]
x_nut1 = x_bs1 + P["km_nut_t"]
XO_in = x_sh0 - 2.0; XO_out = XO_in - pt               # outboard side plate
XI_in = x_nut1 + 4.0; XI_out = XI_in + pt              # inboard side plate
XB_o = XO_out - P["ucf_h"]/2                           # bearing centres (flange units on the outer faces)
XB_i = XI_out + P["ucf_h"]/2
x_hub0 = XO_out - P["ucf_h"] - 4.0                     # disc hub flange inner face
x_hub1 = x_hub0 - P["hub_flange_t"]
x_sp1 = x_hub1 - P["spigot_len"]
x_pul0 = XI_out + P["ucf_h"] + 8.0                     # motor pulley seat (keyed), 38 mm face
x_pul1 = x_pul0 + 40.0
x_sh_i = x_pul1 + 4.0                                  # shaft inboard end (outboard end set after the disc stack)

# ============================================================ RACK + BRACKET (from the drive model, unchanged)
for n_, s, c, g in A.parts:
    if g == "rack":
        add(n_, s, c, "rack")

# ============================================================ FRAME
spine = box(XO_out, 40.0, P["y_back"], P["y_back"] + pt, P["z_bot"] - 12, 175.0)
for (x, z) in [(-28, 10), (28, 10), (-28, -165), (28, -165)]:
    spine = spine.cut(cylY(10.5, -70, -40, x, z))          # same 4 x M10 pattern as the drive's spine plate
add("spine_plate (12 mm 6082-T6, drive's 4 x M10 pattern)", spine, ALU, "frame")

def side(x0, x1, ztop):
    sp = box(x0, x1, P["y_front"], P["y_back"], P["z_bot"], ztop)
    sp = sp.cut(cylX(52 + 1, x0 - 1, x1 + 1, YS, ZS))     # clearance for the UC insert housing spigot
    h = P["ucf_bolt"]/2
    for dy in (-h, h):
        for dz in (-h, h):
            sp = sp.cut(cylX(12.5, x0 - 1, x1 + 1, YS + dy, ZS + dz))
    return sp
sideO = side(XO_out, XO_in, 130.0)
sideI = side(XI_in, XI_out, 330.0)                          # taller: motor bracket bolts on later
for (dy, dz) in [(-60, 250), (60, 250), (-60, 175), (60, 175)]:
    sideI = sideI.cut(cylX(8.5, XI_in - 1, XI_out + 1, YS + dy, dz))   # 4 x M8 for the future motor bracket
add("side_plate_outboard (12 mm 6082-T6)", sideO, ALU, "frame")
add("side_plate_inboard (12 mm 6082-T6, motor bracket holes)", sideI, ALU, "frame")
bp = box(XO_out, XI_out, P["y_front"], P["y_back"], P["z_bot"] - 12, P["z_bot"])
bp = bp.cut(box(XR - 16, XR + 16, YS - 36, YS + 36, P["z_bot"] - 20, P["z_bot"] + 5))      # strap slot (tangent swings +-r)
for yy in (YS - 79.5, YS + 79.5):                       # the swivel-head hanger's 4 x M10 pattern, same as the drive
    for xx in (-325.0, -290.0):
        bp = bp.cut(cylZ(10.5, -200, -150, xx, yy))
add("bottom_plate (12 mm, strap slot + hanger pattern)", bp, ALU, "frame")
add("top_tie (12 mm)", box(XO_in, XI_in, P["y_front"], P["y_front"] + 30, 118, 130), ALU, "frame")
add("back_tie (12 mm)", box(XO_in, XI_in, P["y_back"] - 30, P["y_back"], 118, 130), ALU, "frame")

# ============================================================ BEARINGS: UCF205 flange units (outer faces)
def ucf(xface, direction):
    sq, h = P["ucf_sq"], P["ucf_h"]
    x0, x1 = (xface, xface + direction*14) if direction > 0 else (xface + direction*14, xface)
    body = box(x0, x1, YS - sq/2, YS + sq/2, ZS - sq/2, ZS + sq/2)
    xb0, xb1 = sorted((xface, xface + direction*h))
    boss = cylX(62, xb0, xb1, YS, ZS)
    u = fuse(body, boss).cut(cylX(P["shaft_d"] + 0.5, xb0 - 1, xb1 + 1, YS, ZS))
    hb = P["ucf_bolt"]/2
    for dy in (-hb, hb):
        for dz in (-hb, hb):
            u = u.cut(cylX(12, xb0 - 1, xb1 + 1, YS + dy, ZS + dz))
    return u
add("UCF205 flange unit outboard (C 14 kN, C0 7.8 kN)", ucf(XO_out, -1), DARK, "bearing")
add("UCF205 flange unit inboard", ucf(XI_out, +1), DARK, "bearing")

# ============================================================ SHAFT
x_stack_end_ = x_hub1 - sum(d[2] + 0.5 for d in P["discs"])
x_sh_o = x_stack_end_ - 8.0                            # shaft ends inside the spigot, clear of the ball-lock pin
shaft = fuse(cylX(P["shaft_d"], x_sh_o, x_sh_i, YS, ZS), cylX(P["shoulder_d"], x_sh0, x_fix0, YS, ZS))
add("shaft D25 (42CrMo4 QT, D30 shoulder, M25x1.5 for the KM5 nut, keyways)", shaft, STEEL, "shaft")

# ============================================================ SLIP PACK + STRAP REEL
fd, rd = P["fixed_flange_d"], P["reel_flange_d"]
add("fixed_friction_flange D84 (keyed)", tube(fd, P["shaft_d"], (x_fix0, YS, ZS), (x_fix0 + P["fixed_flange_t"], YS, ZS)), STEEL, "slip")
add("friction_facing outboard (D84/D44, 3 mm)", tube(fd, 44, (x_rf_o - P["facing_t"], YS, ZS), (x_rf_o, YS, ZS)), FRIC, "slip")
add("friction_facing inboard", tube(fd, 44, (x_rf_i, YS, ZS), (x_rf_i + P["facing_t"], YS, ZS)), FRIC, "slip")
reel = fuse(tube(rd, P["shaft_d"] + 3, (x_rf_o, YS, ZS), (XR - g2, YS, ZS)),
            tube(P["core_d"], P["shaft_d"] + 3, (XR - g2 - 0.01, YS, ZS), (XR + g2 + 0.01, YS, ZS)),
            tube(rd, P["shaft_d"] + 3, (XR + g2, YS, ZS), (x_rf_i, YS, ZS)))
# strap anchor: D6 hardened dowel half-sunk in a groove on the core surface, ends in both flanges (double shear);
# the strap end is a sewn loop around it, so the strap can leave the core in either direction (yo-yo reversal)
anchor = cylX(6, x_rf_o + 1, x_rf_i - 1, YS, ZS + P["core_d"]/2)
reel = reel.cut(anchor)
add("strap_reel (D34 core, D84 flanges; rides on 2 x DU 2520 bushes)", reel, STEEL, "slip")
add("strap_anchor_dowel D6 (in both flanges)", anchor, BLACK, "slip")
add("DU_bush_2520 x2 (shown as one)", tube(P["shaft_d"] + 3, P["shaft_d"], (x_rf_o, YS, ZS), (x_rf_i, YS, ZS)), BRASS, "slip")
add("pressure_plate D84 (keyed, slides)", tube(fd, P["shaft_d"], (x_rf_i + P["facing_t"], YS, ZS), (x_pp1, YS, ZS)), STEEL, "slip")
add("Belleville stack DIN 2093 50x25.4 (ASSUMED, sized to ~3.5 kN)", tube(P["belleville_d"], 25.4, (x_pp1, YS, ZS), (x_bs1, YS, ZS)), DARK, "slip")
add("KM5 locknut + MB5 tab washer (sets slip torque)", tube(P["km_nut_d"], P["shaft_d"], (x_bs1, YS, ZS), (x_nut1, YS, ZS)), BLACK, "slip")

# strap wound on the reel (cosmetic) and leaving downward on the user side (-Y) toward the carriage
L = P["payout_shown"]; t = P["strap_t"]; rc0 = P["core_d"]/2 + t/2
a_, b_ = t/1000/(4*math.pi), rc0/1000
phi = (-b_ + math.sqrt(b_*b_ + 4*a_*L))/(2*a_)
r_out = rc0 + t*phi/(2*math.pi)
add(f"strap wound ({L} m stored, r {rc0:.1f} -> {r_out:.1f} mm)", tube(2*r_out, P["core_d"], (XR - P["strap_w"]/2, YS, ZS), (XR + P["strap_w"]/2, YS, ZS)), STRAP, "strap")
zt = P["z_bot"] - 12 - P["strap_stub"]
add("strap 20 x 1.1 Dyneema (12.8 kN break) leaving the reel", box(XR - P["strap_w"]/2, XR + P["strap_w"]/2, YS - r_out - t/2, YS - r_out + t/2, zt, ZS), STRAP, "strap")

# ============================================================ DISC HUB + DISCS (outboard)
hub = fuse(cylX(P["hub_flange_d"], x_hub1, x_hub0, YS, ZS), cylX(P["spigot_d"], x_sp1, x_hub1, YS, ZS))
hub = hub.cut(cylX(P["shaft_d"], x_sh_o - 1, x_hub0 + 1, YS, ZS).translate(V(0, 0, 0)))
hub = hub.cut(cylZ(10.5, ZS - 25, ZS + 25, x_sp1 + 5, YS))   # ball-lock pin cross hole
for k in range(4):                                       # shaft-lock: 4 radial holes in the flange rim
    hub = hub.cut(cylZ(8.5, ZS + 40, ZS + 70, x_hub0 - 6, YS).rotate(V(0, YS, ZS), V(1, YS, ZS), 90*k))
add("disc_hub (keyed + end bolt; D40 spigot, 2 drive pins PCD 80)", hub, STEEL, "hub")
for s in (-1, 1):
    add("drive_pin D10", cylX(P["pin_d"], x_sp1 + 6, x_hub1, YS, ZS + s*P["pin_pcd"]/2), STEEL, "hub")
x = x_hub1
disc_shapes = {}
for (k, D, tk) in sorted(P["discs"], key=lambda d: -d[2]):    # heaviest next to the bearing
    d = cylX(D, x - tk, x, YS, ZS).cut(cylX(P["spigot_d"] + 0.5, x - tk - 1, x + 1, YS, ZS))
    for s in (-1, 1):
        d = d.cut(cylX(P["pin_d"] + 0.5, x - tk - 1, x + 1, YS, ZS + s*P["pin_pcd"]/2))
    add(f"disc {k} D{D:.0f} x {tk:.0f} (laser-cut steel)", d, DISC_C[k], "discs")
    disc_shapes[k] = d.translate(V(-(x - tk/2), -YS, -ZS))
    x -= tk + 0.5
x_stack_end = x
add("spacer ring 10 mm (swap for optional disc F)", tube(70, P["spigot_d"] + 0.5, (x - 10, YS, ZS), (x, YS, ZS)), DARK, "hub")
add("retaining_cap D70 (on the spigot)", tube(70, P["spigot_d"] + 0.5, (x - 16, YS, ZS), (x - 10.5, YS, ZS)), RED, "hub")
add("ball-lock pin D10 (lanyard)", cylZ(10, ZS - 30, ZS + 30, x_sp1 + 5, YS), RED, "hub")

# shaft lock (disc changes): spring plunger in a tab on the outboard plate, into the hub flange holes
xl = x_hub0 - 6
lock_tab = box(xl - 12, XO_out, YS - 15, YS + 15, ZS + 92, ZS + 104).cut(cylZ(16.5, ZS + 90, ZS + 106, xl, YS))
add("shaft_lock_tab (bolted to the outboard plate)", lock_tab, ALU, "frame")
add("shaft_lock_plunger GN617-8 class (radial, into the hub flange rim)", fuse(cylZ(8, ZS + 52, ZS + 92, xl, YS),
    cylZ(16, ZS + 92, ZS + 118, xl, YS), cylZ(24, ZS + 118, ZS + 132, xl, YS)), RED, "lock")

# ============================================================ GUARDS
gd = P["guard_d"]; gt = P["guard_t"]
gx0, gx1 = x_sp1 - 12, XO_out - P["ucf_h"] - 1
guard = tube(gd, gd - 2*gt, (gx0, YS, ZS), (gx1, YS, ZS))
guard = guard.cut(box(gx0 - 1, gx1 + 1, YS - 30, YS + 30, ZS - gd, ZS - gd/2 + 40))   # drain / inspection slot
add("disc_guard drum D450 (1.5-2 mm steel, perforated)", guard, GUARD, "guard")
add("disc_guard lid (removable, 2 x captive knobs, interlock optional)", cylX(gd, gx0 - gt, gx0, YS, ZS), GUARD, "guard_lid")
rg = box(XO_in, XI_in, YS - 55, YS - 52, P["z_bot"], 110).cut(box(XR - 15, XR + 15, YS - 60, YS - 50, P["z_bot"] - 1, P["z_bot"] + 1))
add("reel_front_cover (polycarbonate 3 mm)", rg, (0.70, 0.85, 0.95), "guard")
add("reel_back_cover", box(XO_in, XI_in, YS + 52, YS + 55, P["z_bot"], 110), (0.70, 0.85, 0.95), "guard")

# ============================================================ MOTOR-READY: pulley seat now, motor stage later (ghosted)
add("pulley_seat_spacer (prototype: plain collar on the keyed seat)", tube(40, P["shaft_d"], (x_pul0, YS, ZS), (x_pul1, YS, ZS)), STEEL, "shaft")
pd = lambda T: T*8/math.pi
C2 = centre_for_belt(P["belt_L"], pd(72), pd(22))
am = math.radians(P["motor_angle_deg"])
MY, MZ = YS + C2*math.cos(am), ZS + C2*math.sin(am)
xm = (x_pul0 + x_pul1)/2
_tp = lambda r: r[0] if isinstance(r, tuple) else r
add("LATER: 72T HTD 8M-30 pulley (taper bush)", _tp(timing_pulley(72, 8, 30, P["shaft_d"], xm, YS, ZS)), DARK, "retrofit")
add("LATER: 22T HTD 8M-30 motor pulley", _tp(timing_pulley(22, 8, 30, 10, xm, MY, MZ)), DARK, "retrofit")
add(f"LATER: belt 8M-{P['belt_L']:.0f}-30", belt_loop((YS, ZS), pd(72)/2, (MY, MZ), pd(22)/2, xm - 15, 30, 5.6), BLACK, "retrofit")
mb = fuse(box(x_pul1 + 6, x_pul1 + 18, MY - 70, MY + 70, 160, MZ + 70),
          box(XI_out, x_pul1 + 18, YS + 50, YS + 70, 160, 270), box(XI_out, x_pul1 + 18, YS - 70, YS - 50, 160, 270))
add("LATER: motor bracket (bolts to the 4 x M8 holes)", mb, ALU, "retrofit")
try:
    add("LATER: M8325s motor", m8325s(x_pul1 + 18, MY, MZ, +1), DARK, "retrofit")
except Exception as e:
    add("LATER: M8325s motor (envelope)", cylX(92, x_pul1 + 18, x_pul1 + 18 + 46.5, MY, MZ), DARK, "retrofit")

GEO = dict(reel_centre_x=XR, shaft_y=YS, bearing_centres_x=(XB_o, XB_i), bearing_span=XB_i - XB_o,
           reel_x=(x_rf_o, x_rf_i), disc_stack_x=(x_stack_end, x_hub1), hub_overhang_from_bearing=XB_o - (x_stack_end + x_hub1)/2,
           guard_lowest_z=ZS - gd/2, frame_lowest_z=P["z_bot"] - 12, belt_centre_distance=C2, motor_centre=(MY, MZ),
           strap_radius_shown=r_out, strap_tangent_y=(YS - r_out, YS + r_out), shaft_x=(x_sh_o, x_sh_i))

# ============================================================ STRAP ROLLER: drops into the platform carriage and the swivel head
def strap_roller(c, w=22.0, d_surf=78.9, lip=1.0, lip_h=3.0):
    """Replaces the D80-pitch rope sheave: same D20 axle, same 2 x 6204-2RS (D47 bore), same 22 mm width.
    Strap centreline sits on the old rope pitch radius (40 mm), so nothing else in either carriage moves."""
    x, y, z = c
    r = fuse(cylX(d_surf, x - w/2 + lip, x + w/2 - lip, y, z),
             cylX(d_surf + 2*lip_h, x - w/2, x - w/2 + lip, y, z), cylX(d_surf + 2*lip_h, x + w/2 - lip, x + w/2, y, z))
    return r.cut(cylX(47, x - 12, x + 12, y, z))

def strap_path(pts_yz, x_c, w=20.0, t=1.1):
    """Flat strap along a path in a YZ plane (strap width along X)."""
    wp = cq.Workplane("YZ", origin=(x_c - w/2, 0, 0)).polyline(pts_yz).offset2D(t/2, "intersection")
    return wp.extrude(w).val()

GROUPS_MODULE = {"frame", "bearing", "shaft", "slip", "strap", "hub", "discs", "guard", "guard_lid", "lock"}
def build(groups, name="yoyo"):
    assy = cq.Assembly(name=name)
    for i, (n, s, c, g) in enumerate(parts):
        if g in groups:
            assy.add(s, name=f"{i:03d}_{n[:40]}".replace(" ", "_").replace("/", "-"), color=cq.Color(*c))
    return assy

if __name__ == "__main__":
    os.makedirs(f"{OUT}/parts", exist_ok=True)
    build(GROUPS_MODULE).save(f"{OUT}/yoyo_module.step")
    build(GROUPS_MODULE | {"rack", "retrofit"}, "yoyo_with_rack_and_motor").save(f"{OUT}/yoyo_with_rack_and_later_motor.step")
    keep = {"shaft D25": "shaft", "strap_reel": "strap_reel", "fixed_friction_flange": "fixed_friction_flange",
            "pressure_plate": "pressure_plate", "disc_hub": "disc_hub", "side_plate_outboard": "side_plate_outboard",
            "side_plate_inboard": "side_plate_inboard", "bottom_plate": "bottom_plate", "spine_plate": "spine_plate"}
    for n, s, c, g in parts:
        for k, fn in keep.items():
            if n.startswith(k):
                cq.exporters.export(cq.Workplane().add(s), f"{OUT}/parts/{fn}.step")
    cq.exporters.export(cq.Workplane().add(strap_roller((0, 0, 0))), f"{OUT}/parts/strap_roller.step")
    cq.exporters.export(cq.Workplane().add(strap_roller((0, 0, 0))), f"{OUT}/parts/strap_roller.stl", tolerance=0.05, angularTolerance=0.1)
    import ezdxf                                          # flat profiles for laser cutting (thickness in the file name)
    for (k, D, tk) in P["discs"]:
        doc = ezdxf.new("R2010"); doc.units = ezdxf.units.MM; msp = doc.modelspace()
        msp.add_circle((0, 0), D/2); msp.add_circle((0, 0), (P["spigot_d"] + 0.5)/2)
        for sgn in (-1, 1):
            msp.add_circle((0, sgn*P["pin_pcd"]/2), (P["pin_d"] + 0.5)/2)
        doc.saveas(f"{OUT}/parts/disc_{k}_D{D:.0f}_t{tk:.0f}.dxf")
    json.dump(dict(params=P, derived=GEO), open(f"{OUT}/parameters_used.json", "w"), indent=1, default=float)
    print(json.dumps(GEO, indent=1, default=float))
