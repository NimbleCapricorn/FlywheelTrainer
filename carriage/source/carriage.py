"""Plane-of-motion carriage, v2 (simplified 2026-12-12): FIXED sheave block that drops into a receiver
slot in the platform and slides 60 mm to lock. No swivel, no rotation.
Run:  python3 carriage.py  -> writes STEP/STL into OUT (default: the package folder).
Frame (same axes as the drive model): X along the drum shaft, -Y toward the user, +Z up.
Upright centre at X = Y = 0. Z = 0 is the PLATFORM TOP SURFACE (floor is at -plat_t).

The rope drops vertically from the drive onto the carriage sheave, whose plane (YZ) is fixed. The user pulls
in that plane, toward -Y, anywhere from horizontal (wrap 90 deg) to straight up (wrap 180 deg).
DRIVE_EXIT (env var) selects how the rope leaves the drive:
  "cell_sheave_down"   - keep level-wind + load-cell sheave, sheave turned 90 deg so the rope exits downward (default)
  "straight_from_drum" - remove level-wind, load-cell sheave and fairlead; rope drops straight off the drum
                         (builds the drive with ROPE_PATH=drum_direct: D75 drum, see ../../drum-direct/)
"""
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "trainer-drivetrain", "source"))
import cadquery as cq
from cadquery import Vector as V
from parts import box, cyl, cylX, cylY, cylZ, fuse, rope_polyline, sheave

OUT = os.environ.get("CARRIAGE_OUT", os.path.join(HERE, ".."))
DRIVE_EXIT = os.environ.get("DRIVE_EXIT", "cell_sheave_down")

# ============================================================ PARAMETERS
P = dict(
    plat_t=70.0,                      # NEW platform, ASSUMED 70 mm deep; floor at Z = -70
    drive_min_above_floor=200.0,      # user: crossbeams ~200 mm up -> lowest drive position
    # receiver slot (welded steel, flush with the platform top)
    rc_y_closed=-291.0, rc_y_open=-45.0, rc_cav_w=70.0, rc_open_w=34.0, rc_wall=12.0,
    lip_t=10.0, cav_h=16.0, base_t=10.0, flange_w=150.0,
    # carriage shoe: two tabs under the lips, 60 mm slide to lock
    tab_len=50.0, tab_t=12.0, tab_w=66.0, neck_w=30.0, slide=60.0,
    shoe_y0=-290.0, shoe_y1=-125.0,   # locked position (front tab against the closed end)
    body_w=80.0, body_t=12.0,
    idx_x=28.0, idx_y=-133.0, idx_pin_d=10.0,   # GN 617.1-10 class plunger into a hole in the lip (carries no load)
    # sheave (plane YZ, axle along X)
    sheave_pitch_d=80.0, rope_d=5.0, sheave_w=22.0, sheave_od=92.0, axle_d=20.0,   # 2x 6204-2RS
    cheek_t=8.0, cheek_gap=1.5, cheek_r=50.0,
    wrap_deg=150.0, handle_dist=900.0,           # pose shown
)
plat_t = P["plat_t"]
Rp = P["sheave_pitch_d"]/2

os.environ.setdefault("OUT", "/tmp/drive_ref_unused")
if DRIVE_EXIT == "straight_from_drum":
    os.environ.setdefault("ROPE_PATH", "drum_direct")
import assembly as A
YD = A.Y_ROPE                                            # rope plane in front of the drum (-178)
if DRIVE_EXIT == "cell_sheave_down":
    XD = A.XH                                            # -303: leaves the turned load-cell sheave
    drive_lowest_below_drum = -(A.Z_ROPE - 2*A.rf - 5)   # rim of the turned sheave (364)
    SKIP = {"rack", "rope"}                              # drive model already has the turned load-cell sheave (2026-12-13)
else:
    XD = A.X_WIN                                         # centre of the drum's working window; rope walks +-half of it
    drive_lowest_below_drum = 300.0                      # rack bracket bottom
    SKIP = {"rack", "exit", "rope", "loadcell", "levelwind"}
ZDRUM = -plat_t + P["drive_min_above_floor"] + drive_lowest_below_drum
ZB1 = P["body_t"]
ZC = ZB1 + P["sheave_od"]/2 + 3.0
YS = YD - Rp                                             # sheave centre Y (rope comes down on its +Y side)

parts = []
def add(name, shape, colour, group): parts.append((name, shape, colour, group))
STEEL, DARK, ROPE, RED, BLACK, BLUE = ((0.55, 0.57, 0.60), (0.25, 0.26, 0.28), (0.95, 0.85, 0.20),
                                       (0.80, 0.10, 0.10), (0.08, 0.08, 0.09), (0.2, 0.4, 0.8))
PLAT, RACK = (0.55, 0.42, 0.30), (0.15, 0.20, 0.35)

# ============================================================ PLATFORM + RECEIVER (fixed)
y0, y1 = P["rc_y_closed"], P["rc_y_open"]
fw, cw, ow, wt = P["flange_w"]/2, P["rc_cav_w"]/2, P["rc_open_w"]/2, P["rc_wall"]
Z_LIP0 = -P["lip_t"]; Z_CAV0 = Z_LIP0 - P["cav_h"]; Z_BASE0 = Z_CAV0 - P["base_t"]
plat = box(-700, 500, -1500, -45, -plat_t, 0).cut(box(XD - fw - 2, XD + fw + 2, y0 - wt - 2, y1 + 1, -plat_t - 1, 1))
add("platform (NEW, placeholder 70 mm)", plat, PLAT, "platform")
# weldment built from plates: base, two side walls, two end walls, two lip bars with drop-in windows
rc = fuse(box(XD - fw, XD + fw, y0 - wt, y1, Z_BASE0, Z_CAV0),                       # base / mounting flange
          box(XD - fw, XD - cw, y0 - wt, y1, Z_CAV0 - 0.01, 0),                        # side wall + flange top (-X)
          box(XD + cw, XD + fw, y0 - wt, y1, Z_CAV0 - 0.01, 0),                        # side wall + flange top (+X)
          box(XD - cw - 0.01, XD + cw + 0.01, y0 - wt, y0, Z_CAV0 - 0.01, 0),          # closed end (load stop)
          box(XD - cw - 0.01, XD + cw + 0.01, y1 - wt, y1, Z_CAV0 - 0.01, 0))          # far end
tabs_locked = [(P["shoe_y0"], P["shoe_y0"] + P["tab_len"]), (P["shoe_y1"] - P["tab_len"], P["shoe_y1"])]
wins = sorted((a + P["slide"] - 1, b + P["slide"] + 1) for (a, b) in tabs_locked)
edges = [y0 - 0.01] + [v for w in wins for v in w] + [y1 - wt + 0.01]
for i in range(0, len(edges), 2):                                                     # lip segments between windows
    for sx in (-1, 1):
        xa, xb = sorted((XD + sx*ow, XD + sx*(cw + 0.01)))
        if edges[i + 1] - edges[i] > 1: rc = rc.fuse(box(xa, xb, edges[i], edges[i + 1], Z_LIP0, 0))
rc = rc.clean()
rc = rc.cut(cylZ(P["idx_pin_d"] + 0.5, Z_LIP0 - 1, 1, XD + P["idx_x"], P["idx_y"]))
for yy in (y0 + 15, (y0 + y1)/2, y1 - 25):                               # M10 to the platform frame
    for sx in (-1, 1):
        rc = rc.cut(cylZ(11, Z_BASE0 - 1, 1, XD + sx*(fw - 18), yy))
add("receiver_slot (S355 weldment, flush; lip windows + index hole)", rc, DARK, "receiver")
add("inductive_sensor_M12 (pin engaged -> ODrive enable)", cylZ(12, -plat_t + 4, Z_BASE0, XD + P["idx_x"], P["idx_y"]), BLUE, "receiver")

# ============================================================ CARRIAGE (shown locked)
sh0, sh1 = P["shoe_y0"], P["shoe_y1"]
body = box(XD - P["body_w"]/2, XD + P["body_w"]/2, sh0 - 5, sh1 + 5, 0.5, ZB1)
neck = box(XD - P["neck_w"]/2, XD + P["neck_w"]/2, sh0, sh1, Z_CAV0 + 2 + P["tab_t"] - 0.01, 0.5)
shoe = fuse(body, neck, *[box(XD - P["tab_w"]/2, XD + P["tab_w"]/2, a, b, Z_CAV0 + 2, Z_CAV0 + 2 + P["tab_t"]) for (a, b) in tabs_locked])
shoe = shoe.cut(cylZ(16, 0, ZB1 + 1, XD + P["idx_x"], P["idx_y"]))
add("carriage_base (S355: body plate, neck, two tabs)", shoe, STEEL, "carriage")
ix, iy = XD + P["idx_x"], P["idx_y"]
add("index_plunger_GN617.1-10 class (no load, rest position)",
    fuse(cylZ(P["idx_pin_d"], Z_LIP0 + 1, ZB1, ix, iy), cylZ(20, ZB1, ZB1 + 18, ix, iy), cylZ(26, ZB1 + 18, ZB1 + 34, ix, iy)), RED, "carriage")

off = P["sheave_w"]/2 + P["cheek_gap"] + P["cheek_t"]/2
for s in (-1, 1):
    x0, x1 = XD + s*off - P["cheek_t"]/2, XD + s*off + P["cheek_t"]/2
    ck = fuse(box(x0, x1, YS, YD + 30, ZB1 - 0.01, ZC + P["cheek_r"]), box(x0, x1, YS - P["cheek_r"] + 10, YD + 30, ZB1 - 0.01, ZC),
              cylX(2*P["cheek_r"], x0, x1, YS, ZC))
    ck = ck.cut(cylX(P["axle_d"] + 0.5, x0 - 1, x1 + 1, YS, ZC))
    add(f"cheek_plate_8mm_{'L' if s < 0 else 'R'} (S355, welded to base)", ck, DARK, "carriage")
add("sheave_D80pitch (D/d 16, 2x 6204-2RS)", sheave(Rp, P["rope_d"], P["sheave_w"], (XD, YS, ZC), 'X').cut(cylX(47, XD - 12, XD + 12, YS, ZC)), STEEL, "carriage")
add("sheave_axle_D20 (M20 bolt)", cylX(P["axle_d"], XD - off - 10, XD + off + 10, YS, ZC), STEEL, "carriage")
for zz in (ZB1 + 22, ZC + P["cheek_r"] - 14):
    add("cheek_tie_bar_D16", cylX(16, XD - off - 4, XD + off + 4, YD + 20, zz), STEEL, "carriage")

# ============================================================ DRIVE (reference, at its lowest stop)
dz = ZDRUM - A.DZ
for name, s, c, g in A.parts:
    if g in SKIP: continue
    add("DRIVE " + name, s.translate(V(0, 0, dz)), c, "drive")
xr = A.P["x_rope_display"]
def arcXZ(c, r, a0, a1, n=10):
    return [(c[0] + r*math.cos(math.radians(a0 + (a1 - a0)*i/n)), c[1], c[2] + r*math.sin(math.radians(a0 + (a1 - a0)*i/n))) for i in range(n + 1)]
if DRIVE_EXIT == "cell_sheave_down":
    cs_c = (A.XF, YD, A.Z_ROPE - A.rf + dz)
    cx = xr - A.P["trav_pitch_r"]
    pts = [(xr, YD, ZDRUM), (xr, YD, A.ZS + dz)] + arcXZ((cx, YD, A.ZS + dz), A.P["trav_pitch_r"], 0, -90, 8)[1:]
    pts += arcXZ(cs_c, A.rf, 90, 180, 8)
    Z_EXIT = A.Z_ROPE - A.rf + dz
else:
    pts = [(XD, YD, ZDRUM)]
    Z_EXIT = ZDRUM
th = math.radians(P["wrap_deg"])
pts += [(XD, YD, ZC)]                                                    # vertical drop to the sheave's +Y tangent
arc = [(XD, YS + Rp*math.cos(th*i/12), ZC - Rp*math.sin(th*i/12)) for i in range(13)]
d = V(0, -math.sin(th), -math.cos(th))
end = V(*arc[-1]) + d*P["handle_dist"]
pts += arc[1:] + [(end.x, end.y, end.z)]
add("rope_UHMWPE_D5", rope_polyline(pts, 5), ROPE, "rope")
add("rope_stop_ball_D30", cq.Solid.makeSphere(15, V(*arc[-1]) + d*60), RED, "rope")
add("handle_ring (placeholder)", cq.Solid.makeTorus(30, 6, end, V(0, 0, 1)), BLACK, "rope")
for w in (95, 180):                                                      # ghost poses: horizontal and vertical pull
    t2 = math.radians(w)
    a2 = [(XD, YS + Rp*math.cos(t2*i/12), ZC - Rp*math.sin(t2*i/12)) for i in range(13)]
    d2 = V(0, -math.sin(t2), -math.cos(t2)); e2 = V(*a2[-1]) + d2*700
    add(f"ghost_rope_wrap{w}", rope_polyline(a2 + [(e2.x, e2.y, e2.z)], 5), ROPE, "ghost")

u = 37.5
rack = box(-u, u, -u, u, -plat_t, 1800).cut(box(-u + 3, u - 3, -u + 3, u - 3, -plat_t - 1, 1801))
for k in range(-14, 26):
    z = ZDRUM + k*50.8
    if -plat_t + 20 < z < 1780: rack = rack.cut(cylX(25.5, -50, 50, 0, z))
add("rack_upright_75x75 (reference)", rack, RACK, "rack")

drive_low = -plat_t + P["drive_min_above_floor"]
GEO = dict(DRIVE_EXIT=DRIVE_EXIT, drop_x=XD, drop_y=YD, sheave_centre_y=YS, ZDRUM=ZDRUM, Z_EXIT=Z_EXIT, ZC=ZC,
           cheek_top=ZC + P["cheek_r"], drive_lowest_above_platform=drive_low, vertical_rope_at_lowest=Z_EXIT - ZC,
           low_exit_height=ZC - Rp, drum_to_carriage_sheave_mm=ZDRUM - ZC)

CARRIAGE_GROUPS = {"receiver", "carriage"}
def build(groups):
    assy = cq.Assembly(name="carriage")
    for i, (n, s, c, g) in enumerate(parts):
        if g not in groups: continue
        assy.add(cq.Workplane().add(s), name=f"{i:03d}_{n}"[:60].replace(" ", "_").replace("/", "-"), color=cq.Color(*c))
    return assy

if __name__ == "__main__":
    os.makedirs(f"{OUT}/stl", exist_ok=True)
    build(CARRIAGE_GROUPS).save(f"{OUT}/carriage_assembly.step")
    build(CARRIAGE_GROUPS | {"platform", "drive", "drive_change", "rack", "rope"}).save(f"{OUT}/carriage_with_drive_layout.step")
    keys = {"receiver_slot": "receiver_slot", "carriage_base": "carriage_base", "cheek_plate_8mm_L": "cheek_plate", "sheave_D80pitch": "sheave"}
    for n, s, c, g in parts:
        for k, fn in keys.items():
            if n.startswith(k):
                cq.exporters.export(cq.Workplane().add(s), f"{OUT}/stl/{fn}.stl", tolerance=0.05, angularTolerance=0.1)
                cq.exporters.export(cq.Workplane().add(s), f"{OUT}/stl/{fn}.step")
    json.dump(dict(params=P, derived=GEO), open(f"{OUT}/parameters_used.json", "w"), indent=1)
    print(json.dumps(GEO, indent=1))
