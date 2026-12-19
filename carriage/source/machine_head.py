"""Machine-mounted swivel head (2026-12-13): hangs under the drive on the vertical rope line, for flies,
rows and face pulls. The head swivels freely about the incoming rope, so the rope reaches the load-cell
sheave vertically whatever the pull direction.
Frame: the DRIVE frame (drum axis at Z = 0), X along the drum shaft, -Y toward the user, +Z up.
Run:  python3 machine_head.py  -> STEP/STL/params into ../machine_mount ; python3 machine_render.py -> renders.
"""
import math, os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "trainer-drivetrain", "source"))
import cadquery as cq
from cadquery import Vector as V
from parts import box, cyl, cylX, cylY, cylZ, tube, fuse, rope_polyline, sheave
os.environ.setdefault("OUT", "/tmp/drive_ref_unused")
import assembly as A

OUT = os.environ.get("MOUNT_OUT", os.path.join(HERE, "..", "machine_mount"))
P = dict(
    # hanger (S355 weldment bolted under the drive's bottom plate)
    plate_t=12.0, plate_x0=-340.0, plate_x1=-275.0, plate_dy=55.0, end_plate_ztop=-265.0,
    ring_od=170.0, ring_bore=112.0, ring_top=-375.0, ring_h=50.0,
    # cartridge (non-rotating): spigot in the ring, flange under it, bearing housing below
    spigot_d=110.0, flange_d=170.0, flange_t=10.0, housing_d=110.0, housing_h=40.0,
    idx_pin_d=10.0,                       # GN 617.1-10 class radial plunger, holds the head's weight only
    # swivel: 2x SKF 32010 X (50 x 80 x 20), O arrangement, hollow shaft 50/40 (rope + D30 stop ball pass through)
    shaft_od=50.0, shaft_id=40.0, trb_D=80.0, trb_B=20.0,
    tt_d=130.0, tt_t=10.0,
    # head
    sheave_pitch_d=80.0, rope_d=5.0, sheave_w=22.0, sheave_od=92.0, axle_d=20.0,     # 2x 6204-2RS
    cheek_t=8.0, cheek_gap=1.5, cheek_r=50.0,
    azimuth_deg=-90.0, wrap_deg=100.0, handle_dist=900.0,                           # pose shown: row toward the user
)
# HANGER_PATTERN=yoyo_arc (2026-12-19): the yo-yo module's 180-degree strap exit opens its bottom plate into a fork,
# so the 4 x M10 hanger holes move onto the prong centres (X -329 / -270) and the hanger plates grow to reach them.
# Default ("drive") is unchanged.
if os.environ.get("HANGER_PATTERN", "drive") == "yoyo_arc":
    P.update(plate_x0=-345.0, plate_x1=-255.0)
    HANGER_BOLT_X = (-329.0, -270.0)
else:
    HANGER_BOLT_X = (P["plate_x0"] + 15, P["plate_x1"] - 15)
XD, YD = A.XH, A.Y_ROPE
Rp = P["sheave_pitch_d"]/2
RT = P["ring_top"]; RB = RT - P["ring_h"]
FL0 = RB - P["flange_t"]
HB = FL0 - P["housing_h"]                    # housing bottom
TT1 = HB - 8.0; TT0 = TT1 - P["tt_t"]        # turntable (rotating), 8 mm below the housing
ZC = TT0 - 3.0 - P["sheave_od"]/2            # sheave centre

parts = []
def add(n, s, c, g): parts.append((n, s, c, g))
STEEL, DARK, ALU, ROPE, RED, BLACK, BRG = ((0.55, 0.57, 0.60), (0.25, 0.26, 0.28), (0.75, 0.77, 0.80),
                                           (0.95, 0.85, 0.20), (0.80, 0.10, 0.10), (0.08, 0.08, 0.09), (0.7, 0.6, 0.3))
HANG = (0.20, 0.45, 0.30)

# ============================================================ HANGER (fixed to the drive)
t = P["plate_t"]; x0, x1 = P["plate_x0"], P["plate_x1"]
yin_m, yin_p = YD - P["plate_dy"], YD + P["plate_dy"]          # inner faces
side_m = box(x0, x1, yin_m - t, yin_m, RT, -182)
side_p = box(x0, x1, yin_p, yin_p + t, RT, -182)
tab_m = box(x0, x1, yin_m - t - 25, yin_m - t + 0.01, -194, -182)
tab_p = box(x0, x1, yin_p + t - 0.01, yin_p + t + 25, -194, -182)
endp = box(x0, x0 + t, yin_m - t, yin_p + t, RT, P["end_plate_ztop"])
ring = cylZ(P["ring_od"], RB, RT, XD, YD).cut(cylZ(P["ring_bore"], RB - 1, RT + 1, XD, YD))
hanger = fuse(side_m, side_p, tab_m, tab_p, endp, ring)
for (yy) in (yin_m - t - 12.5, yin_p + t + 12.5):
    for xx in HANGER_BOLT_X:
        hanger = hanger.cut(cylZ(10.5, -200, -180, xx, yy))           # M10 into the bottom plate
PZ = (RB + RT)/2
hanger = hanger.cut(cylX(P["idx_pin_d"] + 0.5, XD - P["ring_od"]/2 - 1, XD - P["ring_bore"]/2 + 1, YD, PZ))
add("hanger (S355 weldment: side plates, end plate, socket ring)", hanger, HANG, "hanger")
add("index_plunger_GN617.1-10 class (radial, carries head weight only)",
    fuse(cylX(P["idx_pin_d"], XD - P["spigot_d"]/2 + 6, XD - P["ring_od"]/2, YD, PZ),
         cylX(20, XD - P["ring_od"]/2 - 18, XD - P["ring_od"]/2, YD, PZ),
         cylX(26, XD - P["ring_od"]/2 - 34, XD - P["ring_od"]/2 - 18, YD, PZ)), RED, "hanger")

# ============================================================ CARTRIDGE (fixed when clipped in)
cart = fuse(cylZ(P["spigot_d"], RB, RT - 1, XD, YD), cylZ(P["flange_d"], FL0, RB, XD, YD), cylZ(P["housing_d"], HB, FL0, XD, YD))
cart = cart.cut(cylZ(P["trb_D"] - 8, HB - 1, RT, XD, YD))
cart = cart.cut(cylZ(P["trb_D"], RT - 1 - P["trb_B"], RT, XD, YD)).cut(cylZ(P["trb_D"], HB - 1, HB + P["trb_B"], XD, YD))
cart = cart.cut(cylX(P["idx_pin_d"] + 0.5, XD - P["spigot_d"]/2 - 1, XD - P["spigot_d"]/2 + 7, YD, PZ))
add("cartridge (spigot + flange + bearing housing)", cart, STEEL, "cartridge")
add("TRB_32010X_upper", tube(P["trb_D"], P["shaft_od"], (XD, YD, RT - 1 - P["trb_B"]), (XD, YD, RT - 1)), BRG, "swivel")
add("TRB_32010X_lower", tube(P["trb_D"], P["shaft_od"], (XD, YD, HB), (XD, YD, HB + P["trb_B"])), BRG, "swivel")
add("hollow_swivel_shaft_50/40 (rope and stop ball pass through)", tube(P["shaft_od"], P["shaft_id"], (XD, YD, TT1), (XD, YD, RT - 1)), STEEL, "swivel")

# ============================================================ HEAD (rotates freely)
def head(az, wrap, with_rope=False):
    a = math.radians(az)
    n = V(math.cos(a), math.sin(a), 0); tt = V(-math.sin(a), math.cos(a), 0)
    C = V(XD, YD, ZC) + n*Rp
    out = [("turntable_D130", tube(P["tt_d"], P["shaft_id"], (XD, YD, TT0), (XD, YD, TT1)))]
    sh = sheave(Rp, P["rope_d"], P["sheave_w"], (0, 0, 0), 'Y').cut(cyl(47, (0, -12, 0), (0, 12, 0)))
    out.append(("sheave_D80pitch (2x 6204-2RS)", sh.rotate(V(0, 0, 0), V(0, 0, 1), az).translate(C)))
    off = P["sheave_w"]/2 + P["cheek_gap"] + P["cheek_t"]/2
    for s in (-1, 1):
        blk = box(-30, Rp, -P["cheek_t"]/2, P["cheek_t"]/2, 0, TT0 - ZC + 0.01)          # local x = n, z rel. ZC; open below the sheave
        dsk = cyl(2*P["cheek_r"], (Rp, -P["cheek_t"]/2, 0), (Rp, P["cheek_t"]/2, 0))
        ck = fuse(blk, dsk).cut(cyl(P["axle_d"] + 0.5, (Rp, -10, 0), (Rp, 10, 0)))
        ck = ck.translate(V(0, s*off, 0)).rotate(V(0, 0, 0), V(0, 0, 1), az).translate(V(XD, YD, ZC))
        out.append((f"cheek_plate_8mm_{'L' if s < 0 else 'R'}", ck))
    a0, a1 = C - tt*(off + 8), C + tt*(off + 8)
    out.append(("sheave_axle_D20", cyl(P["axle_d"], (a0.x, a0.y, a0.z), (a1.x, a1.y, a1.z))))
    for zz in (TT0 - 14, ZC + 5):                            # tie bars behind the rope; NONE under the sheave
        p = V(XD, YD, zz) + n*(-22)
        q0, q1 = p - tt*(off + 4), p + tt*(off + 4)
        out.append(("cheek_tie_bar_D16", cyl(16, (q0.x, q0.y, q0.z), (q1.x, q1.y, q1.z))))
    if with_rope:
        th = math.radians(wrap)
        pts = [tuple(C + n*(-Rp*math.cos(th*i/12)) + V(0, 0, -Rp*math.sin(th*i/12))) for i in range(13)]
        d = n*math.sin(th) + V(0, 0, -math.cos(th))
        end = V(*pts[-1]) + d*P["handle_dist"]
        out.append(("rope_out", (pts, end, d)))
    return out

for nme, s in head(P["azimuth_deg"], P["wrap_deg"], True):
    if nme == "rope_out": rope_out = s; continue
    add(nme, s, ALU if "turntable" in nme else (DARK if "cheek_plate" in nme else STEEL), "head")
for az, wr in ((-30, 90), (-150, 90), (0, 110)):              # fly sweep and a face pull, ghosted
    for nme, s in head(az, wr, True):
        if nme == "rope_out":
            pts, end, d = s; add(f"ghost_rope_{az}", rope_polyline(pts + [tuple(end)], 5), ROPE, "ghost")
        elif "sheave" in nme or "cheek_plate" in nme:
            add(f"ghost_{nme}_{az}", s, DARK, "ghost")

# ============================================================ DRIVE (reference) + rope
for n_, s, c, g in A.parts:
    if g in ("rope",): continue
    add("DRIVE " + n_, s, c, "drive")
pts = [(A.P["x_rope_display"], YD, A.DZ), (A.P["x_rope_display"], YD, A.ZS)]
cx = A.P["x_rope_display"] - A.P["trav_pitch_r"]
def arcXZ(c, r, a0, a1, k=8):
    return [(c[0] + r*math.cos(math.radians(a0 + (a1 - a0)*i/k)), c[1], c[2] + r*math.sin(math.radians(a0 + (a1 - a0)*i/k))) for i in range(k + 1)]
pts += arcXZ((cx, YD, A.ZS), A.P["trav_pitch_r"], 0, -90)[1:]
pts += arcXZ((A.C_LC.x, YD, A.C_LC.z), A.rf, 90, 180)
pts += [(XD, YD, ZC)]
rp, rend, rdir = rope_out
pts += [tuple(p) for p in rp[1:]] + [tuple(rend)]
add("rope_UHMWPE_D5", rope_polyline(pts, 5), ROPE, "rope")
add("rope_stop_ball_D30", cq.Solid.makeSphere(15, V(*rp[-1]) + rdir*60), RED, "rope")
add("handle_ring (placeholder)", cq.Solid.makeTorus(30, 6, rend, V(0, 0, 1)), BLACK, "rope")

GEO = dict(axis_x=XD, axis_y=YD, ring_top=RT, ring_bottom=RB, housing_bottom=HB, sheave_centre_z=ZC,
           horizontal_exit_below_drum=-(ZC - Rp), head_bottom_below_drum=-(ZC - P["sheave_od"]/2),
           bearing_upper_centre=RT - 1 - P["trb_B"]/2, bearing_lower_centre=HB + P["trb_B"]/2,
           sheave_rim_to_ring_clearance=(A.C_LC.z - A.rf - 5) - RT)

MOUNT_GROUPS = {"hanger", "cartridge", "swivel", "head"}
def build(groups):
    assy = cq.Assembly(name="machine_head")
    for i, (n_, s, c, g) in enumerate(parts):
        if g in groups:
            assy.add(cq.Workplane().add(s), name=f"{i:03d}_{n_}"[:60].replace(" ", "_").replace("/", "-"), color=cq.Color(*c))
    return assy

if __name__ == "__main__":
    os.makedirs(f"{OUT}/stl", exist_ok=True)
    build(MOUNT_GROUPS).save(f"{OUT}/machine_head_assembly.step")
    build(MOUNT_GROUPS | {"drive", "rope"}).save(f"{OUT}/machine_head_with_drive.step")
    keys = {"hanger": "hanger", "cartridge": "cartridge", "hollow_swivel_shaft": "hollow_shaft", "cheek_plate_8mm_L": "cheek_plate", "turntable": "turntable"}
    done = set()
    for n_, s, c, g in parts:
        if g not in MOUNT_GROUPS: continue
        for k, fn in keys.items():
            if n_.startswith(k) and fn not in done:
                cq.exporters.export(cq.Workplane().add(s), f"{OUT}/stl/{fn}.stl", tolerance=0.05, angularTolerance=0.1)
                cq.exporters.export(cq.Workplane().add(s), f"{OUT}/stl/{fn}.step"); done.add(fn)
    json.dump(dict(params=P, derived=GEO), open(f"{OUT}/parameters_used.json", "w"), indent=1)
    print(json.dumps(GEO, indent=1))
