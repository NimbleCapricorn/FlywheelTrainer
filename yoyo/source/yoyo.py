"""Yo-yo (isoinertial) flywheel module, motor-ready. Fabrication release rev B (2026-12-17: cost-down of the turned parts).
Single source: every made part is defined ONCE here, as a FLAT part (laser/waterjet profile + holes + post-ops) or a
TURNED part (axial profile + bores + features). The 3D model, the DXF cut files, the drawings (drawings.py) and the
BOM (bom.py) are all generated from these definitions.
Same rack bracket, same strap/rope drop line (X -303, Y -178) and same hanger bolt pattern as the motorized drive.
Frame: the DRIVE frame. X along the shaft, -Y toward the user, +Z up, upright centre X = Y = 0; Z = 0 is the shaft axis.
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

# ============================================================ CATALOGUE PARTS (checked 2026-12-14, sources in README)
CAT = dict(
    UCF205=dict(d=25.0, L=95.0, J=70.0, A=27.0, A0=35.8, A1=13.0, A2=16.0, N=12.0, B=34.1, S=14.3, Cr=14.0e3, C0r=7.85e3,
                d1_ir=33.8, G=5.0,
                src="NTN UCF205 bearing finder; norelem 24210-25205 (Landefeld) has the same A2 16 / L 35.8 / L2 27 / B 95 / E 70, "
                    "flange L3 14 (NTN A1 13)"),
    # A2 = mounting face -> raceway centre, checked 2026-12-21: A0 = A2 + (B - S) = 16 + 19.8 = 35.8 holds for NTN, FYH and
    # norelem (16 + 34 - 14.3 = 35.7), so A0 is measured from the same face. The set-screw end of the inner ring (d1_ir 33.8,
    # set screws G = 5 from that end) therefore stands A0 - A = 8.8 mm proud of the housing boss, toward the hub / pulley.
    KM5=dict(thread="M25x1.5", d2=38.0, B=7.0, src="SKF KM 5 (25 x 38 x 7)"),
    MB5=dict(t=1.25, tab_w=5.0, M=23.0, d2=42.0, src="DIN 5406 MB 5: s 1.25, inner tab b1 5, f (M) 23, OD 42 (checked 2026-12-21): "
             "the tab reaches 2.0 below the D25 surface into the 8 x 4.0 keyway (2.0 floor clearance, 3 mm side play)"),
    BELLEVILLE=dict(De=50.0, Di=25.4, t=2.0, l0=3.4, h0=1.4, n_series=3, src="DIN 2093 series B 50 x 25.4 x 2"),
    BUSH=dict(name="SKF PCM 252815 E (PTFE composite)", d=25.0, D=28.0, L=15.0, n=2),
    PLUNGER=dict(name="GN 617.1-8-AK (indexing plunger, rest position)", d1=8.0, thread="M16x1.5", l3=26.0, l2=7.0),
    BALLPIN=dict(name="GN 113.2-10-45 class ball-lock pin with lanyard", d1=10.0, grip=45.0),
    STRAP=dict(name="Dyneema webbing 20 mm, 1.1 mm, 1280 daN", w=20.0, t=1.1, brk=12.8e3),
    CIRCLIP=dict(name="DIN 471 25 x 1.2 (A25)", groove_d=23.9, groove_w=1.3, s=1.22, src="kugellager-express A25 page"),
    BAR=dict(name="42CrMo4+QT bright bar D25 h9 (cold drawn/peeled)", d=25.0, tol="h9 (0/-0.052)"),
)
U, KM, BV, BU = CAT["UCF205"], CAT["KM5"], CAT["BELLEVILLE"], CAT["BUSH"]

P = dict(
    core_d=34.0, strap_gap=23.0, reel_flange_t=5.0, reel_flange_d=84.0,
    facing_t=3.0, facing_id=44.0, fixed_flange_t=10.0, fixed_flange_d=84.0, shoulder_d=30.0, shoulder_l=8.0,
    pressure_plate_t=8.0, bv_working_s=0.70,           # each disc compressed 0.70 mm (0.5 h0) -> ~3.5 kN, see sizing
    slip_T=63.0, shaft_d=25.0,
    plate_t=12.0, spine_t=20.0, y_back=-67.5, y_front=-275.0, z_bot=-170.0, z_top_o=130.0, z_top_i=330.0, spine_z0=-195.0, spine_z1=175.0,
    hub_flange_d=120.0, hub_flange_t=28.0, spigot_d=40.0, spigot_len=68.0, pin_pcd=80.0, pin_d=10.0, hub_gap=6.0,
    # 2026-12-28, before the round three order: room for the strap's loop around the dowel, and for the keys (clutch_checks.py)
    anchor_r=20.0, anchor_groove_d=9.0,    # was r 17 with a D6 groove: no room for the webbing under the dowel, and zero wall to the bush bore
    pp_key_l=16.0, pp_key_full=8.5, pp_key_tail_h=3.8,   # stepped key: full height only inside the pressure plate, low under the springs
    hub_runout_d=32.5, hub_runout_l=4.0, hub_cbore_d=21.0,   # slotting run-out before the hub's web; D21 so the D20 washer fits (was D18)
    hub_relief_d=40.0, hub_relief_l=5.0,   # 2026-12-21: clears the UC205 inner ring end (D33.8, 35.8 from the face; hub face at 33)
    discs=[("A", 250.0, 3.0, "S235JR"), ("B", 300.0, 5.0, "S235JR"), ("C", 400.0, 5.0, "S235JR"),
           ("D", 400.0, 10.0, "S235JR"), ("E", 400.0, 10.0, "S235JR")],
    guard_d=450.0, guard_ring_hole=170.0, cover_t=1.5,
    belt_L=800.0, motor_angle_deg=90.0,
    payout_shown=0.5, strap_stub=420.0,
    # 2026-12-19: 180-degree strap exit. "arc180" = the strap may leave anywhere from straight down, through straight
    # out toward the user, to straight up (in the reel's plane): front and top opened, bottom slot runs out to the front
    # edge, top tie moved behind the strap fan, hanger holes moved onto the bottom plate's prongs.
    # "down" = rev B as released (bottom slot only). Override with YOYO_EXIT=down.
    strap_exit=os.environ.get("YOYO_EXIT", "arc180"),
    exit_slot_w=26.0,              # strap 20 + 3 per side; the reel gap is 23, so the slot edges keep the strap inside the flanges
    exit_pose_deg=float(os.environ.get("YOYO_EXIT_POSE", "90")),   # strap drawn in the model: 0 down, 90 toward the user, 180 up
    tie_y_back=-120.0,             # arc180: top tie occupies Y -120..-140, behind the strap fan (fan is at Y <= -150.4)
    hanger_x_arc=(-329.0, -270.0), # arc180: hanger M10 holes on the centres of the two bottom-plate prongs
    mouth_t=10.0,                  # arc180: front strips and top cover become 10 mm 6082: the handle bumper stops against them
                                   # with up to the slip cap (3.6 kN) after a let-go, which 1.5 mm steel can't take (exit_arc.py)
)
ARC = P["strap_exit"] == "arc180"
XR, YS, ZS = A.XH, A.Y_ROPE, 0.0      # reel centre on the drive's drop line
pt = P["plate_t"]
# Frame screw lengths and hole positions, checked by fastener_checks.py (2026-12-21) and used by bom.py.
SCREWS = dict(spine_side=30, side_bottom=25, cover=20, tie=25, side_cover=25, bracket=30, bearing=40, hub_key=22)
spine_bot_dx = (-15.0, 30.0)       # was -25: that hole ran into the outboard side plate's M6 hole in the bottom plate
tie_m5_dx, tie_m5_depth = 14.0, 14.0   # top cover -> top tie, about the reel centre. Was on the prong centres: ran into the tie's M8 end holes
parts = []
def add(n, s, c, g): parts.append((n, s, c, g))
ALU, STEEL, DARK, BLACK, RED, STRAP, FRIC, GUARD, BRASS = ((0.75, 0.77, 0.80), (0.55, 0.57, 0.60), (0.25, 0.26, 0.28),
    (0.08, 0.08, 0.09), (0.80, 0.10, 0.10), (0.95, 0.75, 0.15), (0.45, 0.25, 0.15), (0.30, 0.55, 0.75), (0.80, 0.65, 0.30))
DISC_C = {"A": (0.85, 0.30, 0.25), "B": (0.95, 0.65, 0.20), "C": (0.30, 0.65, 0.35), "D": (0.25, 0.40, 0.75), "E": (0.45, 0.30, 0.70)}

# ============================================================ X stations along the shaft (outboard = -X)
g2 = P["strap_gap"]/2
x_rf_o, x_rf_i = XR - g2 - P["reel_flange_t"], XR + g2 + P["reel_flange_t"]
x_fix0 = x_rf_o - P["facing_t"] - P["fixed_flange_t"]
x_sh0 = x_fix0 - P["shoulder_l"]
x_pp1 = x_rf_i + P["facing_t"] + P["pressure_plate_t"]
bv_len = BV["n_series"]*(BV["l0"] - P["bv_working_s"])
x_bs1 = x_pp1 + bv_len
x_mb1 = x_bs1 + CAT["MB5"]["t"]
x_nut1 = x_mb1 + KM["B"]
XO_in = x_sh0 - 2.0; XO_out = XO_in - pt
XI_in = float(math.ceil(x_nut1 + 8.0)); XI_out = XI_in + pt              # 8 mm: room to back the nut off 3 mm and for the hook spanner
XB_o, XB_i = XO_out - U["A2"], XI_out + U["A2"]          # bearing centres
x_hub0 = XO_out - U["A"] - P["hub_gap"]
x_hub1 = x_hub0 - P["hub_flange_t"]
x_sp1 = x_hub1 - P["spigot_len"]
x_sh_o = x_hub0 - 30.0                                   # shaft end inside the hub (hub seat 30 mm)
x_pul0 = XI_out + U["A"] + 8.0; x_pul1 = x_pul0 + 40.0   # motor pulley seat (plain: taper-lock pulley), 30 mm belt
# NB the inner ring ends at XI_out + A0 (35.8), 0.8 mm into this seat: set the taper-lock pulley >= 2 mm clear of the ring
x_sh_i = x_pul1 + 2.0
x_th0, x_th1 = float(math.floor(x_bs1 - 4.0)), float(math.ceil(x_nut1 + 3.0))                # M25x1.5 thread (nut adjustable +-3)

# ============================================================ generic builders
def _place(shape, origin, u, v, w):
    """local (x,y,z) -> origin + x*u + y*v + z*w"""
    from OCP.gp import gp_Trsf
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    tr = gp_Trsf()
    tr.SetValues(*[float(a) for a in (u[0], v[0], w[0], origin[0], u[1], v[1], w[1], origin[1], u[2], v[2], w[2], origin[2])])
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, tr, True).Shape())

FLAT = {}     # name -> dict(outline, holes, edge_holes, t, material, qty, finish, placement, colour, group, notes)
def flat(name, outline, t, material, qty, placement, holes=(), edge_holes=(), colour=ALU, group="frame", notes="",
         cutouts=(), make3d=True):
    """outline: ("rect", u0, u1, v0, v1) | ("circle", r) | ("poly", [(u,v)...]); holes: (u, v, d, label);
    cutouts: inner polygons/rects; edge_holes: (u, v, du, dv, d, depth, label) drilled from an edge into the plate."""
    FLAT[name] = d = dict(outline=outline, holes=list(holes), edge_holes=list(edge_holes), t=t, material=material, qty=qty,
                          placement=placement, notes=notes, cutouts=list(cutouts))
    if not make3d: return d
    if outline[0] == "rect":
        _, u0, u1, v0, v1 = outline
        s = cq.Workplane("XY").polyline([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]).close().extrude(t).val()
    elif outline[0] == "circle":
        s = cq.Workplane("XY").circle(outline[1]).extrude(t).val()
    else:
        s = cq.Workplane("XY").polyline(outline[1]).close().extrude(t).val()
    for c in cutouts:
        if c[0] == "rect":
            _, u0, u1, v0, v1 = c; s = s.cut(box(u0, u1, v0, v1, -1, t + 1))
        elif c[0] == "circle":
            _, cu, cv, r = c; s = s.cut(cyl(2*r, (cu, cv, -1), (cu, cv, t + 1)))
    for (hu, hv, hd, _) in holes:
        s = s.cut(cyl(hd, (hu, hv, -1), (hu, hv, t + 1)))
    for (hu, hv, du, dv, hd, depth, _) in edge_holes:
        s = s.cut(cyl(hd, (hu - du, hv - dv, t/2), (hu + du*depth, hv + dv*depth, t/2)))
    o, u_, v_, w_ = placement
    add(name, _place(s, o, u_, v_, w_), colour, group)
    return d

TURNED = {}   # name -> dict(segments=[(len, d, tol, note)], bores=[(z0, len, d, tol)], features=[...], material, qty)
def turned(name, segments, bores, features, material, qty, axis_x0, direction=+1, colour=STEEL, group="shaft",
           extra_cuts=(), y=None, z=None, add3d=True):
    """Axial profile along +local axis from datum 0. 3D: axis along global X starting at axis_x0, toward `direction`."""
    TURNED[name] = dict(segments=segments, bores=bores, features=features, material=material, qty=qty)
    if not add3d: return None
    y = YS if y is None else y; z = ZS if z is None else z
    s, acc = None, 0.0
    for (L, d, tol, note) in segments:
        a, b = axis_x0 + direction*acc, axis_x0 + direction*(acc + L)
        c = cylX(d, min(a, b), max(a, b), y, z)
        s = c if s is None else s.fuse(c)
        acc += L
    for (z0, L, d, tol) in bores:
        a, b = axis_x0 + direction*z0, axis_x0 + direction*(z0 + L)
        s = s.cut(cylX(d, min(a, b) - 0.01, max(a, b) + 0.01, y, z))
    for c in extra_cuts:
        s = s.cut(c)
    s = s.clean()
    add(name, s, colour, group)
    return s

def keyway_cut(x0, x1, d_shaft, depth, w=8.0, up=+1):
    """shaft keyway (cut from the shaft top), length along X, ROUND ENDS (R = w/2) as an end mill cuts it
    (DIN 6885 form A key seat). x0..x1 is the overall slot length."""
    zt = ZS + up*d_shaft/2
    za, zb = (zt - up*depth, zt + 5) if up > 0 else (zt, zt + depth)
    r = w/2
    k = box(x0 + r, x1 - r, YS - w/2, YS + w/2, za, zb)
    return k.fuse(cylZ(w, za, zb, x0 + r, YS)).fuse(cylZ(w, za, zb, x1 - r, YS))

# ============================================================ RACK + BRACKET (from the drive model, unchanged)
for n_, s, c, g in A.parts:
    if g == "rack":
        add(n_, s, c, "rack")

# ============================================================ FRAME: bolted 12 mm 6082-T6, no welding
yb, yf, zb = P["y_back"], P["y_front"], P["z_bot"]
side_edge_back = [(zz, "M6 x 18 deep, tap drill 5.0 (to spine)") for zz in (-140.0, -20.0, 100.0)]
bot_y = (-238.0, -167.0, -80.0)            # bottom plate sits BETWEEN the side plates, screwed through them into its ends (-238, was -255: hit the hanger holes)
side_edge_front = [(zz, "M5 x 12 deep, tap drill 4.2 (front cover)") for zz in (-120.0, 0.0, 100.0)]
def side_plate(name, x_face, ztop, extra_holes=(), extra_edge=()):
    h = U["J"]/2
    holes = [(YS, ZS, 60.0, "D60 clearance for the UC insert ring")]
    holes += [(YS + dy, ZS + dz, 11.0, "D11 for M10 (UCF205)") for dy in (-h, h) for dz in (-h, h)]
    holes += [((P["tie_y_back"] - 10.0) if ARC else -262.0, 120.0, 9.0, "D9 for M8 (top tie)")] if ztop > 125 else []
    holes += [(yy, zb - pt/2, 6.6, "D6.6 for M6 (into the bottom plate end)") for yy in bot_y]
    holes += list(extra_holes)
    if ARC and ztop > 200:     # inboard plate rises above the top cover: 3 x M6 into the 10 mm top cover's edge
        holes += [(yy, P["z_top_o"] + 5.0, 6.6, "D6.6 for M6 (into the top cover edge, arc180)") for yy in (-260.0, -205.0, -150.0)]
    edges = [(yb, zz, 1, 0, 5.0, 18.0, lab) for zz, lab in side_edge_back]
    edges += [(yf, zz, -1, 0, 4.2, 12.0, lab) for zz, lab in side_edge_front]
    edges += list(extra_edge)
    # local u = global Y, v = global Z, w = global X from the plate's -X face
    return flat(name, ("rect", yf, yb, zb - pt, ztop), pt, "EN AW-6082-T651", 1,
                ((x_face, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)), holes, edges,
                notes="Waterjet/laser. Faces as rolled. Edge holes and tapped face holes are post-ops (drill/tap).")
side_plate("side_plate_outboard", XO_out, P["z_top_o"],
           extra_holes=[(YS + dy, ZS + dz, 5.0, "M6 tapped (guard ring)") for dy in (-80, 80) for dz in (-80, 80)]
                       + [(YS, ZS + 60.0, 5.0, "M6 tapped (lock bracket)"), (YS, ZS + 78.0, 5.0, "M6 tapped (lock bracket)")],
           extra_edge=[(yy, P["z_top_o"], 0, 1, 4.2, 12.0, "M5 x 12 deep (top cover)") for yy in (-230.0, -110.0)])
side_plate("side_plate_inboard", XI_in, P["z_top_i"],
           extra_holes=[(YS + dy, dz, 9.0, "D9 for M8 (future motor bracket)") for dy in (-60, 60) for dz in (175.0, 250.0)])

spine_holes = [(x, z, 10.5, "D10.5 for M10 (rack bracket, as the drive)") for x in (-28.0, 28.0) for z in (10.0, -165.0)]
for xc in (XO_out + pt/2, XI_in + pt/2):
    spine_holes += [(xc, zz, 6.6, "D6.6 for M6 (side plate)") for zz, _ in side_edge_back]
spine_holes += [(XR + dx, zb - 6.0, 6.6, "D6.6 for M6 (bottom plate)") for dx in spine_bot_dx]
flat("spine_plate", ("rect", XO_out, 40.0, P["spine_z0"], P["spine_z1"]), P["spine_t"], "EN AW-6082-T651", 1,
     ((0, yb + P["spine_t"], 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), spine_holes,
     notes="Waterjet/laser, all holes through. 20 mm (not 12): it carries the strap's twist to the rack bracket, see sizing 10.")

bp_holes = []
sw2 = P["exit_slot_w"]/2; y_slot_rear = YS + 36.0
if ARC:
    bp_holes += [(xx, YS + dy, 11.0, "D11 for M10 (swivel-head hanger, arc180 pattern X -329/-270)") for xx in P["hanger_x_arc"] for dy in (-79.5, 79.5)]
    bp_outline = ("poly", [(XO_in, yf), (XR - sw2, yf), (XR - sw2, y_slot_rear), (XR + sw2, y_slot_rear), (XR + sw2, yf), (XI_in, yf), (XI_in, yb), (XO_in, yb)])
    bp_cut, bp_note = [], (f"Fork: strap slot {P['exit_slot_w']:.0f} wide, open to the front edge (180-degree exit). Round all slot edges R3 "
                           "on both faces (the strap may bear on them in an off-plane pull). Prongs carry the hanger holes.")
else:
    bp_holes += [(xx, YS + dy, 11.0, "D11 for M10 (swivel-head hanger, same pattern as the drive)") for xx in (-325.0, -290.0) for dy in (-79.5, 79.5)]
    bp_outline = ("rect", XO_in, XI_in, yf, yb)
    bp_cut, bp_note = [("rect", XR - 16, XR + 16, YS - 36, YS + 36)], "Strap slot 32 x 72, edges broken R1 (strap must not touch: check after assembly)."
flat("bottom_plate", bp_outline, pt, "EN AW-6082-T651", 1,
     ((0, 0, zb - pt), (1, 0, 0), (0, 1, 0), (0, 0, 1)), bp_holes,
     edge_holes=[(XR + dx, yb, 0, 1, 5.0, 18.0, "M6 x 18 deep (spine)") for dx in spine_bot_dx]
                + [(XO_in, yy, -1, 0, 5.0, 18.0, "M6 x 18 deep (outboard side plate)") for yy in bot_y]
                + [(XI_in, yy, 1, 0, 5.0, 18.0, "M6 x 18 deep (inboard side plate)") for yy in bot_y],
     cutouts=bp_cut, notes=bp_note)
tie_len = XI_in - XO_in
flat("top_tie", ("rect", 0.0, tie_len, 0.0, 20.0), 20.0, "EN AW-6082-T6 bar 20 x 20", 1,
     ((XO_in, P["tie_y_back"] if ARC else -252.0, 110.0), (1, 0, 0), (0, 0, 1), (0, -1, 0)),
     edge_holes=[(0.0, 10.0, -1, 0, 6.8, 18.0, "M8 x 18 deep"), (tie_len, 10.0, 1, 0, 6.8, 18.0, "M8 x 18 deep")],
     notes="Saw-cut bar, both ends faced square, M8 x 18 tapped in each end. Top face carries 2 x M5 (top cover).")

# ============================================================ BEARINGS: 2 x UCF205 (bought), on the plate outer faces
def ucf(xface, direction):
    L_, h = U["L"], U["A"]
    x0, x1 = sorted((xface, xface + direction*U["A1"]))
    body = box(x0, x1, YS - L_/2, YS + L_/2, ZS - L_/2, ZS + L_/2)
    xb0, xb1 = sorted((xface, xface + direction*h))
    xr0, xr1 = sorted((xface, xface + direction*U["A0"]))                 # inner ring's set-screw end, proud of the boss
    u = fuse(body, cylX(62, xb0, xb1, YS, ZS), cylX(U["d1_ir"], xr0, xr1, YS, ZS)).cut(cylX(P["shaft_d"] + 0.5, xr0 - 1, xr1 + 1, YS, ZS))
    hb = U["J"]/2
    for dy in (-hb, hb):
        for dz in (-hb, hb):
            u = u.cut(cylX(U["N"], xb0 - 1, xb1 + 1, YS + dy, ZS + dz))
    return u
add("UCF205 flange unit outboard (NTN/FYH/SKF; C 14 kN, C0 7.85 kN)", ucf(XO_out, -1), DARK, "bearing")
add("UCF205 flange unit inboard", ucf(XI_out, +1), DARK, "bearing")

# ============================================================ TURNED PARTS
d25 = P["shaft_d"]
# ---- shaft: datum = outboard end, segments toward +X (inboard)
L_hub = 30.0
# rev B: one plain D25 h9 bar, no turned-down diameters. The old D30 shoulder is a DIN 471 circlip; no pulley keyway
# (the later 72T pulley sits on a taper-lock bush). Machining left: cut, face, 1 thread, 1 groove, 3 keyways, centre tap.
CC = CAT["CIRCLIP"]
x_gr1 = x_fix0; x_gr0 = x_gr1 - CC["groove_w"]                    # circlip groove: the fixed flange bears on the ring
seg = [(L_hub, d25, "h9", "hub seat (hub bored to suit), keyway 8 P9 x 4.0 x 25, centre M10 x 22 deep"),
       (x_gr0 - (x_sh_o + L_hub), d25, "h9", "outboard UC205 seat (set screws, spot-face 2 x 90 deg)"),
       (CC["groove_w"], CC["groove_d"], "groove", "DIN 471 groove for A25 circlip, d 23.9 0/-0.21 x 1.3 H13, sharp inner corner R0.1 max"),
       (x_th0 - x_gr1, d25, "h9", "fixed flange (key 8x7x10), reel bushes, pressure plate (sliding key 8x7x20)"),
       (x_th1 - x_th0, d25, "M25x1.5", "M25x1.5-6g thread for the KM 5 nut; keyway K3 runs on through it for the MB 5 washer tab"),
       (x_pul0 - x_th1, d25, "h9", "inboard UC205 seat (set screws)"),
       (x_sh_i - x_pul0, d25, "h9", "plain pulley seat for the later motor stage (taper-lock bush, no keyway)")]
kw = [keyway_cut(x_sh_o + 3, x_sh_o + 28, d25, 4.0),
      keyway_cut(x_fix0 + 0.5, x_fix0 + 10.5, d25, 4.0),
      keyway_cut(x_rf_i + 1.0, x_th1, d25, 4.0),                     # pressure plate (sliding) + MB 5 tab slot
      cylX(8.5, x_sh_o - 1, x_sh_o + 22, YS, ZS)]                    # M10 tap drill at the end
turned("shaft", seg, [], [
    "Stock: 42CrMo4+QT (1.7225+QT) bright bar D25 h9, cold drawn or peeled; AISI 4140 pre-hardened (4140 HT / PH) is acceptable. Hardness 28-34 HRC, EN 10204 3.1 certificate. Overall length %.1f, face both ends, chamfer 0.5 x 45 deg." % (x_sh_i - x_sh_o),
    "No turned-down diameters: the bar's own D25 h9 surface is every seat (h9 = 25.000 / 24.948). Straightness <= 0.05 over the length.",
    "Circlip groove DIN 471 for A25: d 23.9 0/-0.21, width 1.3 H13 (1.30 / 1.44), from %.1f to %.1f, sharp inner corner R0.1 max. Thread M25x1.5-6g from %.1f to %.1f (16 long) for the KM 5 nut. Centre tap M10 x 22 deep at the datum end." % (x_gr0 - x_sh_o, x_gr1 - x_sh_o, x_th0 - x_sh_o, x_th1 - x_sh_o),
    "Keyways K1-K3: DIN 6885, 8 P9 wide x 4.0 deep, round ends R4 (end mill, form A keys), all in line on one side (table on the drawing). Do not substitute C45 or mild steel: the groove and thread are notches in rotating bending (sizing 11).",
], "42CrMo4+QT (or AISI 4140 pre-hard), 28-34 HRC", 1, x_sh_o, +1, extra_cuts=kw)
add("circlip DIN 471 A25", tube(31.0, CC["groove_d"], (x_gr0 + 0.04, YS, ZS), (x_gr0 + 0.04 + CC["s"], YS, ZS)), BLACK, "slip")

# ---- fixed friction flange (outboard of the reel) and pressure plate (inboard)
# rev B: laser-cut plates instead of turned parts. Bore laser-cut undersize and reamed; key notch laser-cut.
def slip_plate(name, x0, tk, ream, notch_w, face_note, extra_note):
    holes = []
    notch = [("keyhole", 0.0, 0.0, 12.0, notch_w, d25/2 + 3.3)]       # ONE contour: D24 bore (reamed to 25 after) + key notch, t2 = 3.3
    flat(name, ("circle", P["fixed_flange_d"]/2), tk, "S355J2", 1, ((x0, YS, ZS), (0, 1, 0), (0, 0, 1), (1, 0, 0)),
         holes, cutouts=notch, colour=STEEL, group="slip", make3d=False,
         notes=f"Laser cut from {tk:.0f} mm S355J2 (cold-levelled sheet); the bore is cut D24.0 with the key notch as one contour. Post-ops: ream the bore to 25 {ream}, "
               f"break the bore edge 0.3 max (it bears on the circlip/springs). {face_note} {extra_note}")
    s3 = cylX(P["fixed_flange_d"], x0, x0 + tk, YS, ZS).cut(cylX(d25, x0 - 1, x0 + tk + 1, YS, ZS))
    s3 = s3.cut(box(x0 - 1, x0 + tk + 1, YS - notch_w/2, YS + notch_w/2, ZS + 11.0, ZS + d25/2 + 3.3))
    add(name, s3, STEEL, "slip")
slip_plate("fixed_friction_flange", x_fix0, P["fixed_flange_t"], "H7", 8.0,
           "Friction face (inboard): flat 0.05; if the cut plate is worse, skim it (one facing pass).",
           "Bond the WHOLE bore and the 8x7x10 key to the shaft with Loctite 638: the key alone is too short (clutch_checks.py). Bond a 3 mm friction annulus D84/D44 to the inboard face.")
slip_plate("pressure_plate", x_rf_i + P["facing_t"], P["pressure_plate_t"], "F7", 8.2,
           "Friction face (outboard): flat 0.05, skim if needed. Inboard face is the Belleville seat.",
           "Notch 8.2 wide so the plate slides on the stepped 8x7x16 key (drawing K_pressure_plate_key). Bond a 3 mm friction annulus D84/D44 to the outboard face.")
add("friction facing outboard (3 mm, D84/D44)", tube(P["fixed_flange_d"], P["facing_id"], (x_rf_o - P["facing_t"], YS, ZS), (x_rf_o, YS, ZS)), FRIC, "slip")
add("friction facing inboard", tube(P["fixed_flange_d"], P["facing_id"], (x_rf_i, YS, ZS), (x_rf_i + P["facing_t"], YS, ZS)), FRIC, "slip")

# ---- the three keys (DIN 6885 A 8 x 7: 4.0 in the shaft, 3.0 above it)
def key_a(x0, L_, h_top):
    """Round-ended key from x0 to x0 + L_, from the keyway floor to h_top above it."""
    zf = ZS + d25/2 - 4.0
    return box(x0 + 4, x0 + L_ - 4, YS - 4, YS + 4, zf, zf + h_top).fuse(cylZ(8, zf, zf + h_top, x0 + 4, YS)).fuse(cylZ(8, zf, zf + h_top, x0 + L_ - 4, YS))
def pressure_plate_key(x0=0.0):
    k = key_a(x0, P["pp_key_l"], 7.0)
    return k.cut(box(x0 + P["pp_key_full"], x0 + P["pp_key_l"] + 1, YS - 5, YS + 5, ZS + d25/2 - 4.0 + P["pp_key_tail_h"], ZS + 30))
add("key 8x7x22 (hub)", key_a(x_sh_o + 3, 22.0, 7.0), BLACK, "hub")
add("key 8x7x10 (fixed flange)", key_a(x_fix0 + 0.5, 10.0, 7.0), BLACK, "slip")
add("key 8x7x16 stepped (pressure plate)", pressure_plate_key(x_rf_i + 1.0), BLACK, "slip")

# ---- strap reel (rides on 2 bushes; both flange outer faces are the friction counterfaces)
rf = P["reel_flange_t"]
anchor = cylX(6, x_rf_o + 0.5, x_rf_i - 0.5, YS, ZS + P["anchor_r"])
anchor_hole = cylX(6, x_rf_o - 1, x_rf_i + 1, YS, ZS + P["anchor_r"])
anchor_groove = cylX(P["anchor_groove_d"], x_rf_o + rf, x_rf_i - rf, YS, ZS + P["anchor_r"])   # core only
reel = turned("strap_reel",
       [(rf, P["reel_flange_d"], "", "flange, outer face = friction counterface"),
        (P["strap_gap"], P["core_d"], "-0.1", "strap core, edges R1, Ra 1.6"),
        (rf, P["reel_flange_d"], "", "flange, outer face = friction counterface")],
       [(0, 2*rf + P["strap_gap"], BU["D"], "H7")],
       ["C45 or 42CrMo4, D90 bar. Bore 28 H7 for 2 x PCM 252815 E pressed flush from each side.",
        "Both outer faces: flat 0.02, parallel 0.03, Ra 0.8-1.6 (friction counterfaces). Inner flange faces R1 at the core.",
        f"Anchor: D6 H7 hole through both flanges at r = {P['anchor_r']:g} from the axis. Between the flanges, a D{P['anchor_groove_d']:g} groove in the core on the same centre (floor at r = {P['anchor_r'] - P['anchor_groove_d']/2:g}): the strap's loop passes UNDER the dowel there. Break the groove edges R0.5.",
        "Dowel ISO 8734 6 x 32 m6, pressed, retained by the strap loop + Loctite 638. Break all strap edges R0.5."],
       "C45", 1, x_rf_o, +1, group="slip", extra_cuts=[anchor_hole, anchor_groove])
add("strap_anchor_dowel ISO 8734 6x32", anchor, BLACK, "slip")
add("bushes 2 x PCM 252815 E", tube(BU["D"], BU["d"], (x_rf_o, YS, ZS), (x_rf_i, YS, ZS)), BRASS, "slip")
add("Belleville 3 x DIN 2093 B 50x25.4x2 in series (working)", tube(BV["De"], BV["Di"], (x_pp1, YS, ZS), (x_bs1, YS, ZS)), DARK, "slip")
add("MB 5 tab washer", tube(CAT["MB5"]["d2"], d25, (x_bs1, YS, ZS), (x_mb1, YS, ZS)), BLACK, "slip")
add("KM 5 locknut (M25x1.5, 38 x 7)", tube(KM["d2"], d25, (x_mb1, YS, ZS), (x_nut1, YS, ZS)), BLACK, "slip")

# strap wound (cosmetic) and leaving downward on the user side (-Y)
L = P["payout_shown"]; t = CAT["STRAP"]["t"]; rc0 = P["core_d"]/2 + t/2
a_, b_ = t/1000/(4*math.pi), rc0/1000
phi = (-b_ + math.sqrt(b_*b_ + 4*a_*L))/(2*a_)
r_out = rc0 + t*phi/(2*math.pi)
add(f"strap wound ({L} m stored)", tube(2*r_out, P["core_d"] + 0.2, (XR - 10, YS, ZS), (XR + 10, YS, ZS)), STRAP, "strap")
zt = zb - pt - P["strap_stub"]
def strap_leg(theta_deg, r=None, length=None, side=+1):
    """Straight strap leaving the pack at angle theta (0 = down, 90 = toward the user, 180 = up), tangent on `side`."""
    r = r_out if r is None else r; length = (P["strap_stub"] + 182.0) if length is None else length
    th = math.radians(theta_deg); d = (-math.sin(th), -math.cos(th)); nrm = (d[1], -d[0])
    p0 = (YS + side*r*nrm[0], ZS + side*r*nrm[1]); p1 = (p0[0] + d[0]*length, p0[1] + d[1]*length)
    h = (nrm[0]*t/2, nrm[1]*t/2)
    quad = [(p0[0] - h[0], p0[1] - h[1]), (p1[0] - h[0], p1[1] - h[1]), (p1[0] + h[0], p1[1] + h[1]), (p0[0] + h[0], p0[1] + h[1])]
    return cq.Workplane("YZ", origin=(XR - 10, 0, 0)).polyline(quad).close().extrude(20.0).val()
if ARC:
    add(f"strap 20 x 1.1 Dyneema leaving the reel ({P['exit_pose_deg']:.0f} deg)", strap_leg(P["exit_pose_deg"]), STRAP, "strap")
else:
    add("strap 20 x 1.1 Dyneema leaving the reel", box(XR - 10, XR + 10, YS - r_out - t/2, YS - r_out + t/2, zt, ZS), STRAP, "strap")

# ---- disc hub: datum = inner face (toward the bearing), axis toward -X
hb_ = P["hub_flange_t"]; sp = P["spigot_len"]
hub_cuts = [cylZ(10.0, ZS - 25, ZS + 25, x_sp1 + 7.0, YS)]                       # ball-lock cross hole (H11 -> 10.1)
for s_ in (-1, 1):
    hub_cuts.append(cylX(P["pin_d"], x_hub0 - hb_ + 0.01 - 0.0, x_hub0 - hb_ + 14.0, YS, ZS + s_*P["pin_pcd"]/2))
for k in range(4):
    hub_cuts.append(cylZ(8.5, ZS + 48, ZS + 61, x_hub0 - 7.0, YS).rotate(V(0, YS, ZS), V(1, YS, ZS), 90*k))
hub_cuts.append(box(x_hub0 - 30, x_hub0 + 0.1, YS - 4, YS + 4, ZS + 11.0, ZS + d25/2 + 3.3))   # keyway 8 JS9
turned("disc_hub", [(hb_, P["hub_flange_d"], "", "flange: 2 drive-pin holes, 4 radial lock holes"),
                    (sp, P["spigot_d"], "h8", "disc spigot")],
       [(0, P["hub_relief_l"], P["hub_relief_d"], "relief"), (P["hub_relief_l"], 30.0 - P["hub_relief_l"], d25, "fit"),
        (30.0 - P["hub_runout_l"], P["hub_runout_l"], P["hub_runout_d"], "run-out"),
        (30.0, 8.0, 11.0, ""), (38.0, hb_ + sp - 38.0, P["hub_cbore_d"], "")],
       ["S355J2, D125 bar. Bore D25, from the relief to 30 deep, BORED TO SUIT the measured shaft: 0.005-0.020 clearance (h9 bar varies 0/-0.052)."
        " Relief D%.0f x %.0f deep in the inner face: the UC205 inner ring stands 2.8 mm into the hub's plane (A0 35.8 vs 27 + 6 gap)." % (P["hub_relief_d"], P["hub_relief_l"]) +
        " Web 8 mm with D11; counterbore D21 for the M10 end bolt and its D20 washer.",
        "Keyway 8 JS9, 28.3 from the opposite bore wall (t2 = 3.3), slotted from the relief side along the whole bore. It is blind, so first turn the run-out groove D32.5 x 4 (26 to 30 from the inner face). It can't be broached.",
        "2 x D10 H7 x 14 deep on PCD 80 for ISO 8734 10 x 50 m6 drive pins (protrude 36).",
        "4 x D8.5 radial x 13 deep in the flange rim, 7 mm from the inner face, at 90 deg (shaft lock).",
        "Ball-lock cross hole D10 H11 through the spigot, 7 mm from its end. Spigot D40 h8, Ra 1.6.",
        "Retained by M10 x 30 ISO 4762 10.9 + D20 washer into the shaft end (Loctite 243, 50 N m)."],
       "S355J2", 1, x_hub0, -1, group="hub", extra_cuts=hub_cuts)
for s_ in (-1, 1):
    add("drive pin ISO 8734 10x50", cylX(P["pin_d"], x_hub0 - hb_ - 36, x_hub0 - hb_ + 14, YS, ZS + s_*P["pin_pcd"]/2), STEEL, "hub")
add("end bolt M10x30 + washer", fuse(cylX(16, x_hub0 - 50, x_hub0 - 40, YS, ZS), cylX(20, x_hub0 - 40, x_hub0 - 38, YS, ZS), cylX(10, x_hub0 - 38, x_hub0 - 14, YS, ZS)), BLACK, "hub")

# ---- strap roller (for the platform carriage and the swivel head; replaces the rope sheave)
def strap_roller(c, w=22.0, d_surf=78.9, lip=1.0, lip_h=3.0):
    """Same D20 axle, same 2 x 6204-2RS (D47 bore), same 22 mm width as the rope sheave it replaces."""
    x, y, z = c
    r = fuse(cylX(d_surf, x - w/2 + lip, x + w/2 - lip, y, z),
             cylX(d_surf + 2*lip_h, x - w/2, x - w/2 + lip, y, z), cylX(d_surf + 2*lip_h, x + w/2 - lip, x + w/2, y, z))
    return r.cut(cylX(47, x - 12, x + 12, y, z))
turned("strap_roller", [(1.0, 84.9, "", "lip"), (20.0, 78.9, "", "strap face, crowned 0.3 on diameter"), (1.0, 84.9, "", "lip")],
       [(0, 22.0, 47.0, "N7")],
       ["6082-T6 or S355, D90 bar. Bore 47 N7 for 2 x 6204-2RS pressed (+ 0.5 mm centre spacer ring, as the sheave).",
        "Qty 2: one for the platform carriage, one for the swivel head. Same axle and cheeks as the rope sheave."],
       "EN AW-6082-T6", 2, 0.0, +1, add3d=False)

# ============================================================ FLAT: discs, spacer, cap, calibration lever, lock bracket
x = x_hub1
disc_shapes = {}
for (k, D, tk, mat) in sorted(P["discs"], key=lambda d: -d[2]):
    holes = [(0, 0, P["spigot_d"] + 0.5, "D40.5 (spigot)")] + [(0, s_*P["pin_pcd"]/2, P["pin_d"] + 0.5, "D10.5 (drive pin)") for s_ in (-1, 1)]
    flat(f"disc_{k}", ("circle", D/2), tk, mat, 1, ((x - tk, YS, ZS), (0, 1, 0), (0, 0, 1), (1, 0, 0)), holes,
         colour=DISC_C[k], group="discs", notes=f"Laser cut, deburr bore and holes. Mark '{k}' and mass. No balancing. Keep paint out of the three holes.")
    x -= tk                       # the discs touch: they are clamped against the hub
x_stack_end = x
# 2027-01-01: one spacer ring per disc thickness. With a disc taken off, its ring goes on instead, so the stack is always the
# same length. Without them a single disc could slide off the drive pins (disc A starts at 37 mm, the pins end at 36) and
# tilt up to 9.5 deg on the spigot. Ring D68, not 70: a D70 ring touches the pins' inner edge (r 35). Cap 10 mm, not 6: it
# comes from the same sheet as the discs. The foam ring takes up what is left and the plates' thickness tolerance (stack_check.py).
_ring_hole = [(0, 0, P["spigot_d"] + 0.5, "D40.5")]
for nm, tk, r_, col, lab in (("spacer_ring_10", 10.0, 34.0, DARK, "3 off: stand in for discs D, E and the optional F. Deburr"),
                             ("retaining_cap", 10.0, 35.0, RED, "Ball-lock pin bears on it. Foam ring bonded to its inner face")):
    if nm == "retaining_cap":
        add("foam ring D68/D41 x 5 (closed-cell EPDM), compressed", tube(68.0, 41.0, (x_sp1 + 12.0 + tk, YS, ZS), (x, YS, ZS)), BLACK, "hub")
        x = x_sp1 + 12.0 + tk
    flat(nm, ("circle", r_), tk, "S235JR", 3 if nm == "spacer_ring_10" else 1, ((x - tk, YS, ZS), (0, 1, 0), (0, 0, 1), (1, 0, 0)),
         _ring_hole, colour=col, group="hub", notes=lab)
    x -= tk
for nm, tk, q, lab in (("spacer_ring_5", 5.0, 2, "2 off: stand in for discs B and C. Deburr"), ("spacer_ring_3", 3.0, 1, "stands in for disc A. Deburr")):
    flat(nm, ("circle", 34.0), tk, "S235JR", q, ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)), _ring_hole, make3d=False, group="hub", notes=lab)
add("ball-lock pin GN 113.2-10 (lanyard)", cylZ(10, ZS - 30, ZS + 30, x_sp1 + 7.0, YS), RED, "hub")
flat("calibration_lever", ("poly", [(-30, -30), (330, -10), (330, 10), (-30, 30)]), 10.0, "S235JR", 1,
     ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)),
     [(0, 0, P["spigot_d"] + 0.5, "D40.5 (spigot)"), (300.0, 0, 13.0, "D13 hang point at 300 mm")], make3d=False,
     notes="Calibration tool, not in the assembly. Slides on the spigot and drive pins like a disc; hang the test weight at the D13 hole (300 mm).")
FLAT["calibration_lever"]["holes"] += [(0, s_*P["pin_pcd"]/2, 10.5, "D10.5 (drive pin)") for s_ in (-1, 1)]
FLAT["calibration_lever"]["outline"] = ("poly", [(-55, -55), (330, -12), (330, 12), (-55, 55)])

# lock bracket: L profile cut from 20 mm 6082 (profile in XZ, thickness along Y), bolted to the outboard plate face
xl = x_hub0 - 7.0                      # radial lock-hole plane
lb_pts = [(XO_out - 12, 52.0), (XO_out, 52.0), (XO_out, 84.0), (xl - 14, 84.0), (xl - 14, 63.0), (XO_out - 12, 63.0)]
flat("lock_bracket", ("poly", [(px, pz) for px, pz in lb_pts]), 20.0, "EN AW-6082-T651", 1,
     ((0, YS + 10, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), [],
     edge_holes=[(xl, 63.0, 0, 1, 14.0, 21.0, "M16x1.5 tapped through (plunger GN 617.1-8)"),
                 (XO_out, 60.0, -1, 0, 6.6, 12.0, "D6.6 through, M6 x 25 into the plate"),
                 (XO_out, 78.0, -1, 0, 6.6, 12.0, "D6.6 through, M6 x 25 into the plate")], group="frame",
     notes="Waterjet/laser profile, then 3 post-op holes in the profile plane (E1-E3). Shim under the 12 mm leg "
           "so the plunger pin engages >= 5 mm in the hub's radial hole.")
add("plunger GN 617.1-8-AK (into the hub rim)", fuse(cylZ(8, ZS + 52, ZS + 63, xl, YS), cylZ(16, ZS + 63, ZS + 84, xl, YS), cylZ(19, ZS + 84, ZS + 110, xl, YS),
    cylZ(31, ZS + 110, ZS + 126, xl, YS)), RED, "lock")

# ============================================================ RACK PIN SLEEVE (option B, 2026-12-19): lets the person's 5/8" (15.9 mm)
# screw-on magpins hold the bracket in the rack's 1" (25.5 mm) holes. The SLEEVE is the load pin (OD 25, through bracket +
# upright); the 5/8" magpin passes through it and only retains it axially (its head traps the sleeve). Not in any assembly
# STEP (the drive's plain pins sit there); exported to parts/ and drawn. Option A is a bought clevis pin + ring cotter (BOM).
_bo = A.RB.XO                                    # outer face of a bracket side plate (46.5 in rev C)
turned("rack_pin_sleeve", [(5.0, 38.0, "", "head (Ø38 x 5 washer welded on, or turned in one from Ø40 bar)"),
                           (2*_bo + 1.5, 25.0, "-0.1", "body: through bracket + upright, protrudes 1 to 1.5 mm for the magpin head to bear on")],
       [(0, 5.0 + 2*_bo + 1.5, 16.0, "slide fit for a 5/8 in (15.9) pin")],
       ["E355+SR precision tube 25 x 4.5 (EN 10305-1, ID 16.0), saw to 94.5; or 42CrMo4/S355 Ø40 bar turned in one with the head.",
        "Check the 5/8 in magpin slides through; ream 16.2 if the tube is tight. Break both bore edges 0.5.",
        "Qty 2 (one per bracket pin hole). The sleeve carries the load (up to ~14 kN per wall, bracket_check_output.txt); the magpin only retains it.",
        "The magpin's head goes on one side and its own nut on the far side, trapping the sleeve (the person's magpins come with nuts)."],
       "E355+SR", 2, -_bo - 5.0, +1, group="rack_opt", y=0.0, z=A.RB.PIN_Z[1])

# ============================================================ RACK BRACKET (2026-12-22, measured rack: 75 mm upright, 50 mm pitch)
# Geometry lives in trainer-drivetrain/source/rack_bracket.py (shared with the motor drive); these are its cut parts.
RB = A.RB
_z = lambda z: z - RB.Z0
flat("rack_bracket_front", ("rect", 0.0, RB.FRONT_W, 0.0, RB.Z1 - RB.Z0), RB.T_FRONT, "S355J2", 1, ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)),
     [(x + RB.FRONT_W/2, _z(z), 8.5, "M10 tapped through (spine bolts)") for x, z in RB.BOLTS], make3d=False,
     notes="Laser/plasma cut 8.5 and tap M10 after welding. Outer face flat within 0.5 after welding (the spine plate bolts onto it). No nuts: the inner face lies against the upright.")
flat("rack_bracket_side", ("rect", 0.0, RB.Y_REAR - RB.Y_FRONT, 0.0, RB.Z1 - RB.Z0), RB.T_SIDE, "S355J2", 2, ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)),
     [(0.0 - RB.Y_FRONT, _z(z), RB.PIN_BORE, "D26 rack pin (25 mm pin)") for z in RB.PIN_Z]
     + [(RB.BAR_Y0 + RB.BAR_T/2 - RB.Y_FRONT, _z(RB.BAR_Z + dz), 9.0, "D9 for M8 (rear bar)") for dz in (-RB.BAR_BOLT_DZ, RB.BAR_BOLT_DZ)], make3d=False,
     notes="Two identical plates. The two D26 holes must be 200.0 +-0.2 apart. The long edge at x = 0 is welded to the front plate: bevel it 45 deg from the OUTER face (one left, one right). Chamfer the INNER edge at the far side (x = 115.5) 2 x 45 deg and leave no burr: it slides over the rack paint.")
flat("rack_bracket_rear_bar", ("rect", 0.0, RB.BAR_L, 0.0, RB.BAR_H), RB.BAR_T, "S235JR flat bar 60 x 20", 1, ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)),
     [(RB.BAR_L/2, RB.BAR_H/2, 10.2, "M12 tapped through (push screw)")],
     [(xe, RB.BAR_H/2 + dz, dx, 0, 6.8, 20.0, "M8 x 20 deep (side plate)") for xe, dx in ((0.0, -1), (RB.BAR_L, 1)) for dz in (-RB.BAR_BOLT_DZ, RB.BAR_BOLT_DZ)],
     make3d=False, notes="Saw from flat bar. Sits behind the upright; its M12 screw presses on the upright through a swivel plastic pad and stops rattle. Saw to 77.0 0/-0.2, or file it to the measured inside width. The two pins carry the load.")

# ============================================================ GUARDS (laser-cut 1.5-2 mm DC01) and covers
gd = P["guard_d"]
gx1 = XO_out                                    # ring sits on the outboard plate face
gx0 = x_sp1 - 14.0                              # lid plane
glen = gx1 - 2.0 - gx0
ring_holes = [(dy, dz, 6.6, "D6.6 for M6 (to the plate)") for dy in (-80, 80) for dz in (-80, 80)]
ring_holes += [(0.0 + 0.95*gd/2*math.cos(math.radians(a)), 0.95*gd/2*math.sin(math.radians(a)), 4.2, "D4.2 rivet (drum tab)")
               for a in range(0, 360, 60)]
flat("guard_ring", ("circle", gd/2), 2.0, "DC01 2 mm", 1, ((gx1 - 2.0, YS, ZS), (0, 1, 0), (0, 0, 1), (1, 0, 0)),
     ring_holes, cutouts=[("circle", 0.0, 0.0, P["guard_ring_hole"]/2)], colour=GUARD, group="guard",
     notes="Laser cut. Powder coat. UCF205 housing and lock bracket sit inside the D170 hole.")
add("guard drum (rolled perforated strip, see flat pattern)", tube(gd, gd - 3, (gx0, YS, ZS), (gx1 - 2.0, YS, ZS)), GUARD, "guard")
circ = math.pi*(gd - 1.5)
tab_pts = [(i*circ/6 + circ/12, 0) for i in range(6)]
flat("guard_drum_strip", ("rect", 0.0, circ + 20.0, -12.0, glen + 12.0), 1.5, "DC01 1.5 mm perforated Rv 5-8 (or plain)", 1,
     ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)),
     [(u, -6.0, 4.2, "D4.2 rivet (ring tab)") for u, _ in tab_pts] + [(u, glen + 6.0, 4.2, "D4.2 (lid knob tab)") for u, _ in tab_pts[::2]]
     + [(circ + 10.0, glen*f, 4.2, "D4.2 seam rivet") for f in (0.2, 0.5, 0.8)] + [(10.0, glen*f, 4.2, "D4.2 seam rivet") for f in (0.2, 0.5, 0.8)],
     make3d=False, notes=f"Flat pattern: {circ + 20:.0f} x {glen + 24:.0f}. Fold the 12 mm edge strips into tabs (cut reliefs between rivets) "
                         f"and roll to D{gd:.0f} with a 20 mm seam overlap. Services roll this; or use a plain 2 mm sheet.")
flat("guard_lid", ("circle", gd/2 + 6.0), 2.0, "DC01 2 mm (or 4 mm polycarbonate)", 1,
     ((gx0 - 2.0, YS, ZS), (0, 1, 0), (0, 0, 1), (1, 0, 0)),
     [(0.95*gd/2*math.cos(math.radians(a)), 0.95*gd/2*math.sin(math.radians(a)), 6.6, "D6.6 for M6 knob (GN 5337.1 class)") for a in (0, 120, 240)],
     colour=GUARD, group="guard_lid", notes="Three captive knobs into rivet nuts on the drum tabs.")
TRIM = (" Round both slot edges R3 on both faces and polish (strap bears on them in an off-plane pull; ISO 20957-1 asks r >= 2.5 on accessible edges)."
        " The handle bumper stops against this part after a let-go: up to 3.6 kN at the slip cap.")
mt = P["mouth_t"]
if ARC:
    tie_hx = (XR - tie_m5_dx, XR + tie_m5_dx)                               # clear of the M8 holes in the tie ends
    for nm_, xa, xb, xc in (("front_cover_outboard", XO_out, XR - sw2, XO_out + pt/2), ("front_cover_inboard", XR + sw2, XI_out, XI_in + pt/2)):
        flat(nm_, ("rect", xa, xb, zb - pt, P["z_top_o"] + mt), mt, "EN AW-6082-T651", 1,
             ((0, yf, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), [(xc, zz, 5.5, "D5.5 for M5") for zz, _ in side_edge_front],
             colour=(0.70, 0.85, 0.95), group="guard",
             notes=f"One of two front strips: the {P['exit_slot_w']:.0f} mm gap between them is the strap's exit slot (180-degree exit)." + TRIM)
    flat("top_cover", ("poly", [(XO_out, yf), (XR - sw2, yf), (XR - sw2, y_slot_rear), (XR + sw2, y_slot_rear), (XR + sw2, yf),
                                (XI_in, yf), (XI_in, yb), (XO_out, yb)]), mt, "EN AW-6082-T651", 1,
         ((0, 0, P["z_top_o"]), (1, 0, 0), (0, 1, 0), (0, 0, 1)),
         [(XO_out + pt/2, yy, 5.5, "D5.5 for M5 (outboard plate top edge)") for yy in (-230.0, -110.0)]
         + [(xx, P["tie_y_back"] - 10.0, 5.5, "D5.5 for M5 (top tie)") for xx in tie_hx],
         edge_holes=[(XI_in, yy, 1, 0, 5.0, 15.0, "M6 x 15 deep (from the inboard side plate)") for yy in (-260.0, -205.0, -150.0)],
         colour=(0.70, 0.85, 0.95), group="guard",
         notes="Fork: the slot continues the front gap over the top (strap can leave straight up). Remove to reach the KM 5 nut." + TRIM)
    FLAT["top_tie"]["notes"] += (f" Drill/tap 2 x M5 x {tie_m5_depth:.0f} in the top face at {tie_hx[0] - XO_in:.0f} and {tie_hx[1] - XO_in:.0f} mm from the outboard end. "
                                 "arc180: the tie sits BEHIND the reel (Y -120..-140) so the upward strap passes in front of it.")
else:
    flat("front_cover", ("rect", XO_out, XI_out, zb - pt, P["z_top_o"]), P["cover_t"], "DC01 1.5 mm", 1,
         ((0, yf, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)),
         [(xc, zz, 5.5, "D5.5 for M5") for xc in (XO_out + pt/2, XI_in + pt/2) for zz, _ in side_edge_front],
         colour=(0.70, 0.85, 0.95), group="guard", notes="Closes the reel from the user side.")
    flat("top_cover", ("rect", XO_out, XI_in, yf, yb), P["cover_t"], "DC01 1.5 mm", 1,
         ((0, 0, P["z_top_o"]), (1, 0, 0), (0, 1, 0), (0, 0, 1)),
         [(XO_out + pt/2, yy, 5.5, "D5.5 for M5 (outboard plate top edge)") for yy in (-230.0, -110.0)]
         + [(XO_in + tie_len*f, -262.0, 5.5, "D5.5 for M5 (top tie)") for f in (0.3, 0.7)],
         colour=(0.70, 0.85, 0.95), group="guard", notes="Remove to reach the KM 5 nut with an HN 5 hook spanner.")
    FLAT["top_tie"]["notes"] += " Drill/tap 2 x M5 x 10 in the top face at 30 % and 70 % of the length."

# ============================================================ MOTOR-READY (ghosted, not in this release)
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
add("LATER: M8325s motor", m8325s(x_pul1 + 18, MY, MZ, +1), DARK, "retrofit")

def strap_path(pts_yz, x_c, w=20.0, t=1.1):
    """Flat strap along a path in a YZ plane (strap width along X)."""
    wp = cq.Workplane("YZ", origin=(x_c - w/2, 0, 0)).polyline(pts_yz).offset2D(t/2, "intersection")
    return wp.extrude(w).val()

GEO = dict(reel_centre_x=XR, shaft_y=YS, bearing_centres_x=(XB_o, XB_i), bearing_span=XB_i - XB_o,
           reel_from_bearings=(XR - XB_o, XB_i - XR), reel_x=(x_rf_o, x_rf_i), disc_stack_x=(x_stack_end, x_hub1),
           hub_overhang_from_bearing=XB_o - (x_stack_end + x_hub1)/2, guard_lowest_z=ZS - gd/2, frame_lowest_z=P["spine_z0"],
           belt_centre_distance=C2, motor_centre=(MY, MZ), strap_radius_shown=r_out, shaft_x=(x_sh_o, x_sh_i),
           shaft_length=x_sh_i - x_sh_o, belleville_stack_working=bv_len, side_plate_inner_gap=XI_in - XO_in,
           strap_exit=P["strap_exit"], exit_slot=(XR - sw2, XR + sw2, y_slot_rear), strap_fan_rear_y=YS + 27.6,
           top_tie_y=(P["tie_y_back"] - 20.0, P["tie_y_back"]) if ARC else (-272.0, -252.0))

GROUPS_MODULE = {"frame", "bearing", "shaft", "slip", "strap", "hub", "discs", "guard", "guard_lid", "lock"}
def build(groups, name="yoyo"):
    assy = cq.Assembly(name=name)
    for i, (n, s, c, g) in enumerate(parts):
        if g in groups:
            assy.add(s, name=f"{i:03d}_{n[:40]}".replace(" ", "_").replace("/", "-"), color=cq.Color(*c))
    return assy

def matcode(m):
    return "6082" if "6082" in m else m.split()[0]

def write_dxf(name, d, path):
    import ezdxf
    import drawings_shift as _ds
    d = _ds.shifted(d)
    doc = ezdxf.new("R2010"); doc.units = ezdxf.units.MM; msp = doc.modelspace()
    o = d["outline"]
    if o[0] == "rect":
        _, u0, u1, v0, v1 = o; msp.add_lwpolyline([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], close=True)
    elif o[0] == "circle":
        msp.add_circle((0, 0), o[1])
    else:
        msp.add_lwpolyline(o[1], close=True)
    for c in d["cutouts"]:
        if c[0] == "rect":
            _, u0, u1, v0, v1 = c; msp.add_lwpolyline([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], close=True)
        elif c[0] == "keyhole":
            msp.add_lwpolyline(_ds.keyhole_pts(*c[1:]), close=True)
        else:
            msp.add_circle((c[1], c[2]), c[3])
    for (hu, hv, hd, lab) in d["holes"]:
        msp.add_circle((hu, hv), hd/2)
    doc.saveas(path)

if __name__ == "__main__":
    for sub in ("parts", "dxf"):
        os.makedirs(f"{OUT}/{sub}", exist_ok=True)
    for f in os.listdir(f"{OUT}/parts"):
        os.remove(f"{OUT}/parts/{f}")
    for f in os.listdir(f"{OUT}/dxf"):
        os.remove(f"{OUT}/dxf/{f}")
    build(GROUPS_MODULE).save(f"{OUT}/yoyo_module.step")
    build(GROUPS_MODULE | {"rack", "retrofit"}, "yoyo_with_rack_and_motor").save(f"{OUT}/yoyo_with_rack_and_later_motor.step")
    by_name = {n: s for n, s, c, g in parts}
    for nm in TURNED:
        s = by_name.get(nm) if nm != "strap_roller" else strap_roller((0, 0, 0))
        cq.exporters.export(cq.Workplane().add(s), f"{OUT}/parts/{nm}.step")
    for nm, d in FLAT.items():
        tag = f"{nm}_t{d['t']:g}_{matcode(d['material'])}"
        write_dxf(nm, d, f"{OUT}/dxf/{tag}.dxf")
        if nm in by_name:
            cq.exporters.export(cq.Workplane().add(by_name[nm]), f"{OUT}/parts/{nm}.step")
    cq.exporters.export(cq.Workplane().add(RB.weldment()), f"{OUT}/parts/rack_bracket_weldment.step")
    cq.exporters.export(cq.Workplane().add(pressure_plate_key()), f"{OUT}/parts/pressure_plate_key.step")
    cq.exporters.export(cq.Workplane().add(RB.rear_bar()), f"{OUT}/parts/rack_bracket_rear_bar.step")
    if ARC:      # the swivel-head hanger with the arc180 bolt pattern (machine_head.py, HANGER_PATTERN=yoyo_arc)
        os.environ["HANGER_PATTERN"] = "yoyo_arc"
        sys.path.insert(0, os.path.join(HERE, "..", "..", "carriage", "source"))
        import io as _io, contextlib as _cl
        with _cl.redirect_stdout(_io.StringIO()):
            import machine_head as MH
        hg = [s for n, s, c, g in MH.parts if n.startswith("hanger")][0]
        cq.exporters.export(cq.Workplane().add(hg), f"{OUT}/parts/hanger_arc180.step")
    json.dump(dict(params=P, catalogue=CAT, derived=GEO), open(f"{OUT}/parameters_used.json", "w"), indent=1, default=float)
    print(json.dumps(GEO, indent=1, default=float))
