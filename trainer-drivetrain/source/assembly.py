"""Motorized cable trainer - one machine (drive module + rack bracket + electronics).
Run:  python3 assembly.py  -> writes STEP/STL into OUT.
Coordinates: X along the drum shaft, -Y toward the user, +Z up, upright centre at X=Y=0."""
import math, os, json
import cadquery as cq
from cadquery import Vector as V
from parts import *
import printed

OUT = os.environ.get("OUT", "/mnt/project-files/cad/trainer-drivetrain")

# ============================================================ PARAMETERS
P = dict(
    # rack (Q3 open: hole pitch and wall thickness ASSUMED)
    upright=75.0, upright_wall=3.0, hole_d=25.5, hole_pitch=50.8,
    # frame plates (6082-T6 aluminium assumed)
    plate_t=12.0, plate_gap=112.0,
    # drum (requirements doc M4: 51 mm root, single-layer helical groove, 5 mm pitch)
    drum_root_d=51.0, rope_d=5.0, groove_pitch=5.0, wraps_working=15, wraps_dead=3,
    drum_y=-150.0, drum_z=0.0,
    # belt stages (chosen here): 44/18 x 50/22 = 5.56:1 -> N/r = 198.5 /m at the 28 mm rope radius
    s1_pitch=5, s1_small=18, s1_big=44, s1_belt_w=25, s1_belt_L=375,   # HTD 5M
    s2_pitch=8, s2_small=22, s2_big=50, s2_belt_w=30, s2_belt_L=576,   # HTD 8M
    s2_angle_deg=80.0,          # direction drum -> intermediate shaft, from +Y toward rack (deg from horizontal)
    # level-wind (proposed): TR10x2 screw, 3M belt 40T:16T => 5 mm per drum rev = groove pitch
    lw_screw_lead=2.0, lw_drum_T=40, lw_screw_T=16,
    # rope path
    trav_pitch_r=28.0, fixed_pitch_r=43.0,
    # load-cell sheave (turned 2026-12-13 so the rope exits DOWN to the platform carriage)
    cell_sheave_x=-260.0,       # moved from -200 so the cell anchor clears the level-wind screw support
    cell_offset_y=45.0,         # cell sits behind the rope plane (+Y), clear of the incoming rope
    cell_anchor_dist=170.0,     # sheave centre -> cell anchor eye, along the cell axis
    rope_stub=400.0,            # rope drawn this far below the sheave (the carriage is a separate package)
    x_rope_display=12.5,        # where the rope leaves the drum in this snapshot
)
# Rope path variant (2026-12-13). "levelwind" (default): level-wind + turned load-cell sheave, as built in PR 3.
# "drum_direct": no level-wind and no load-cell sheave; the rope drops straight off a larger drum (see ../../drum-direct/).
ROPE_PATH = os.environ.get("ROPE_PATH", "levelwind")
if ROPE_PATH == "drum_direct":
    P.update(drum_root_d=75.0, wraps_working=7, wraps_dead=3,    # r = 40 mm, 1.76 m travel, 35 mm working walk
             s2_big=72, s2_belt_L=680)                            # 22T:72T keeps N/r = 198/m (7.94:1 overall)
pt, gap = P["plate_t"], P["plate_gap"]
XL_in, XR_in = -gap/2, gap/2                   # inner faces
XL_out, XR_out = XL_in - pt, XR_in + pt
XL_c, XR_c = XL_in - pt/2, XR_in + pt/2        # bearing centre planes
DY, DZ = P["drum_y"], P["drum_z"]
rope_r = P["drum_root_d"]/2 + P["rope_d"]/2     # rope centreline radius on drum = 28
Y_ROPE = DY - rope_r                           # rope plane leaving the drum (front tangent)

parts = []      # (name, shape, colour, group)
def add(name, shape, colour, group):
    parts.append((name, shape, colour, group))

ALU, STEEL, DARK, BLACK, PRINT, PCB, BELT, ROPE, COPPER = (
    (0.75, 0.77, 0.80), (0.55, 0.57, 0.60), (0.25, 0.26, 0.28), (0.08, 0.08, 0.09),
    (0.95, 0.45, 0.10), (0.10, 0.45, 0.20), (0.15, 0.15, 0.15), (0.95, 0.85, 0.20), (0.75, 0.45, 0.2))
RACK, PSU_C, RED = (0.15, 0.20, 0.35), (0.62, 0.62, 0.58), (0.80, 0.10, 0.10)

# ============================================================ RACK + BRACKET
u = P["upright"]/2
rack = box(-u, u, -u, u, -600, 600).cut(box(-u + P["upright_wall"], u - P["upright_wall"],
                                            -u + P["upright_wall"], u - P["upright_wall"], -601, 601))
for k in range(-11, 12):
    z = k*P["hole_pitch"]
    rack = rack.cut(cylX(P["hole_d"], -50, 50, 0, z))
add("rack_upright_75x75 (reference)", rack, RACK, "rack")

PIN_Z = (-5*P["hole_pitch"], -1*P["hole_pitch"])   # 4 hole pitches apart (203 mm)
bt = 8.0
br_front = box(-u - bt - 0.5, u + bt + 0.5, -u - 10, -u, -300, 30)
br_sides = fuse(box(-u - bt - 0.5, -u - 0.5, -u - 10, u + 20, -300, 30),
                box(u + 0.5, u + bt + 0.5, -u - 10, u + 20, -300, 30))
bracket = fuse(br_front, br_sides)
for z in PIN_Z:
    bracket = bracket.cut(cylX(25.6, -60, 60, 0, z))
for z in (-150, -100):
    bracket = bracket.cut(cylX(10.5, -60, 60, u + 10, z - 5))   # clamp-bar bolts
for (x, z) in [(-28, 10), (28, 10), (-28, -165), (28, -165)]:
    bracket = bracket.cut(cylY(10.5, -60, -30, x, z))           # M10 to spine plate
add("rack_bracket (S355 8 mm, welded)", bracket, DARK, "rack")
for z in PIN_Z:
    add(f"rack_pin_D25_z{int(z)}", fuse(cylX(25, -u - bt - 6, u + bt + 6, 0, z),
                                        cylX(38, -u - bt - 12, -u - bt - 1, 0, z)), STEEL, "rack")
clamp = box(-u - 0.5, u + 0.5, u + 3, u + 15, -170, -85)
for z in (-155, -105):
    clamp = clamp.cut(cylX(10.5, -60, 60, u + 10, z))
clamp = clamp.cut(cylY(12.5, u, u + 20, 0, -128))
add("clamp_bar (anti-rattle, R2)", clamp, DARK, "rack")
add("clamp_screw_M12", cylY(12, u - 0.0, u + 30, 0, -128), STEEL, "rack")

# ============================================================ FRAME PLATES
Y_BACK, Y_FRONT = -59.5, -260.0
Z_BOT = -170.0
spine = box(XL_out, XR_out, Y_BACK, -47.5, -182, 175)
for (x, z) in [(-28, 10), (28, 10), (-28, -165), (28, -165)]:
    spine = spine.cut(cylY(10.5, -70, -40, x, z))
add("spine_plate (to rack bracket)", spine, ALU, "frame")

def side_plate(x0, x1, ztop):
    return box(x0, x1, Y_FRONT, Y_BACK, Z_BOT, ztop)

Lp = side_plate(XL_out, XL_in, 300.0)
Rp = side_plate(XR_in, XR_out, 175.0)
# bearing bores
Lp = Lp.cut(cylX(47, XL_out - 1, XL_in + 1, DY, DZ))
Rp = Rp.cut(cylX(47, XR_in - 1, XR_out + 1, DY, DZ))

# ---------- stage 2 geometry
pd = lambda T, p: T*p/math.pi
s2d, s2D = pd(P["s2_small"], 8), pd(P["s2_big"], 8)
C2 = centre_for_belt(P["s2_belt_L"], s2D, s2d)
a2 = math.radians(P["s2_angle_deg"])
IY, IZ = DY + C2*math.cos(a2), DZ + C2*math.sin(a2)
s1d, s1D = pd(P["s1_small"], 5), pd(P["s1_big"], 5)
C1 = centre_for_belt(P["s1_belt_L"], s1D, s1d)
MY, MZ = IY, IZ + C1
Rp = Rp.cut(cylX(42, XR_in - 1, XR_out + 1, IY, IZ))
add("side_plate_L (12 mm 6082-T6, line-bored with R)", Lp, ALU, "frame")
add("side_plate_R (12 mm 6082-T6)", Rp, ALU, "frame")
tie = box(XL_in, XR_in, Y_FRONT, Y_FRONT + 30, 163, 175)
add("top_tie", tie, ALU, "frame")

# bottom plate carries level-wind, load-cell sheave and the rope-exit fairlead
BPX0, BPY0 = -340.0, -312.0
bp = box(BPX0, XR_out, BPY0, Y_BACK, -182, -170)
bp = bp.cut(box(-50, 50, Y_ROPE - 17, Y_ROPE + 17, -190, -160))           # rope slot
add("bottom_plate (12 mm; FEA needed for arm loads)", bp, ALU, "frame")

# ============================================================ DRUM SHAFT LINE
drum_len = (P["wraps_working"] + P["wraps_dead"])*P["groove_pitch"]       # 90 mm grooved
add("drum_shaft_D20 (42CrMo4 QT)", cylX(20, -76, 127, DY, DZ), STEEL, "drive")
drum = cylX(P["drum_root_d"], -drum_len/2, drum_len/2, DY, DZ)
for k in range(int(drum_len/P["groove_pitch"]) + 1):                      # groove crests (cosmetic)
    x = -drum_len/2 + k*P["groove_pitch"]
    drum = drum.fuse(cylX(P["drum_root_d"] + 3.5, x - 0.6, x + 0.6, DY, DZ))
FL_D = P["drum_root_d"] + 17                                             # end flanges (68 on the D51 drum)
drum = fuse(drum, cylX(FL_D, -drum_len/2 - 5, -drum_len/2, DY, DZ), cylX(FL_D, drum_len/2, drum_len/2 + 5, DY, DZ))
drum = drum.cut(cylX(28, -100, 100, DY, DZ))
add(f"rope_drum D{P['drum_root_d']:.0f} root x {drum_len:.0f} grooved (5 mm pitch)", drum, ALU, "drive")
add("locking_assembly 20x28 (ASSUMED size)", tube(28, 20, (-drum_len/2, DY, DZ), (-drum_len/2 + 18, DY, DZ)), STEEL, "drive")
for (a, b) in [(XL_c + 7, -drum_len/2 - 5), (drum_len/2 + 5, XR_c - 7)]:
    add("shaft_spacer", tube(28, 20.2, (a, DY, DZ), (b, DY, DZ)), STEEL, "drive")
add("bearing_6204-2RS_L", bearing(20, 47, 14, XL_c, DY, DZ), BLACK, "drive")
add("bearing_6204-2RS_R", bearing(20, 47, 14, XR_c, DY, DZ), BLACK, "drive")

# rope wound on drum (cosmetic) + rope leaving
X_WIN = -drum_len/2 + (P["wraps_dead"] + P["wraps_working"]/2)*P["groove_pitch"]   # centre of the working window
if ROPE_PATH == "drum_direct":
    P["x_rope_display"] = X_WIN
xr = P["x_rope_display"]
for k in range(1, 7):
    x = xr + k*P["groove_pitch"]
    if x < drum_len/2 - 2:
        add(f"rope_wrap_{k}", cq.Solid.makeTorus(rope_r, P["rope_d"]/2, V(x, DY, DZ), V(1, 0, 0)), ROPE, "rope")

# ---------- stage 2: 22T -> 50T HTD 8M, 30 mm
X_S2 = XR_out + 22
p50, _ = timing_pulley(P["s2_big"], 8, 30, 20, X_S2, DY, DZ, hub_d=60, hub_l=0)
add("pulley_HTD8M_50T_30mm (taper bush 1610)", p50, STEEL, "drive")
p22, _ = timing_pulley(P["s2_small"], 8, 30, 20, X_S2, IY, IZ)
add("pulley_HTD8M_22T_30mm", p22, STEEL, "drive")
add(f"belt_HTD_{P['s2_belt_L']}-8M-30", belt_loop((DY, DZ), s2D/2, (IY, IZ), s2d/2, X_S2 - 15, 30, 5.6), BELT, "drive")

# ---------- intermediate shaft
XO_in, XO_out = 112.0, 124.0
XB_in, XB_out = 210.0, 222.0
add("intermediate_shaft_D20", cylX(20, XR_in - 2, XB_out + 6, IY, IZ), STEEL, "drive")
add("bearing_6004-2RS_R", bearing(20, 42, 12, XR_c, IY, IZ), BLACK, "drive")
add("bearing_6004-2RS_B", bearing(20, 42, 12, (XB_in + XB_out)/2, IY, IZ), BLACK, "drive")

# ---------- O plate (motor plate) and B plate (outboard bridge)
Op = box(XO_in, XO_out, -215, -45, 95, 300)
Op = Op.cut(cylX(24, XO_in - 1, XO_out + 1, IY, IZ)).cut(cylX(30, XO_in - 1, XO_out + 1, MY, MZ))
for k in range(4):
    a = 2*math.pi*k/4 + math.pi/4
    Op = Op.cut(cylX(4.5, XO_in - 1, XO_out + 1, MY + 20*math.cos(a), MZ + 20*math.sin(a)))
add("motor_plate_O (12 mm)", Op, ALU, "frame")
Bp = box(XB_in, XB_out, -180, -70, 100, 300)
Bp = Bp.cut(cylX(42, XB_in - 1, XB_out + 1, IY, IZ)).cut(cylX(26, XB_in - 1, XB_out + 1, MY, MZ))
add("bridge_plate_B (10-12 mm)", Bp, ALU, "frame")
for (y, z) in [(-205, 110), (-205, 165), (-70, 105), (-70, 165)]:
    add("standoff_R-O_D16", cylX(16, XR_out, XO_in, y, z), STEEL, "frame")
for (y, z) in [(-170, 110), (-80, 110), (-170, 290), (-80, 290)]:
    add("standoff_O-B_D16", cylX(16, XO_out, XB_in, y, z), STEEL, "frame")

# ---------- motor + stage 1: 18T -> 40T HTD 5M, 25 mm
add("motor_ODrive_M8325s", m8325s(XO_out, MY, MZ, +1), DARK, "drive")
add("encoder_board (placeholder, inside O plate)", box(XO_in - 5, XO_in - 1, MY - 15, MY + 15, MZ - 15, MZ + 15), PCB, "electronics")
X_S1 = 188.0
p18, _ = timing_pulley(P["s1_small"], 5, 25, 10, X_S1, MY, MZ)
add("pulley_HTD5M_18T_25mm (bolted to rotor, M3 PCD31)", p18, STEEL, "drive")
add("motor_pulley_stub_D10", cylX(10, X_S1 + 10, XB_out + 3, MY, MZ), STEEL, "drive")
add("bearing_6000-2RS_B (outboard support)", bearing(10, 26, 8, (XB_in + XB_out)/2, MY, MZ), BLACK, "drive")
p40, _ = timing_pulley(P["s1_big"], 5, 25, 20, X_S1, IY, IZ)
add("pulley_HTD5M_40T_25mm", p40, STEEL, "drive")
add(f"belt_HTD_{P['s1_belt_L']}-5M-25", belt_loop((MY, MZ), s1d/2, (IY, IZ), s1D/2, X_S1 - 12.5, 25, 3.8), BELT, "drive")
add("fan_80x80x25_motor (12 V)", fan(80, 25, (167, MY - 46 - 25 - 12.5 - 2, MZ), 'Y'), BLACK, "electronics")
duct = printed.motor_fan_duct().rotate(V(0, 0, 0), V(1, 0, 0), -90).translate(V(167, MY - 46 - 25 - 2, MZ))
add("PRINT motor_fan_duct", duct, PRINT, "printed")

# ============================================================ LEVEL-WIND (proposed)
lw_dT, lw_sT = P["lw_drum_T"], P["lw_screw_T"]
LWY, LWZ = Y_ROPE, -292.0   # screw in the rope plane, just below the rope exit
X_LWP = 120.0
pl1, _ = timing_pulley(lw_dT, 3, 9, 20, X_LWP, DY, DZ)
pl2, _ = timing_pulley(lw_sT, 3, 9, 10, X_LWP, LWY, LWZ)
add("pulley_3M_40T_9mm (drum shaft +X end, level-wind drive)", pl1, STEEL, "levelwind")
add("pulley_3M_16T_9mm (screw)", pl2, STEEL, "levelwind")
add("belt_3M_672_9mm (nearest std; check)", belt_loop((DY, DZ), pd(lw_dT, 3)/2, (LWY, LWZ), pd(lw_sT, 3)/2, X_LWP - 4.5, 9, 2.4), BELT, "levelwind")
add("leadscrew_TR10x2 (ball screw preferred, see notes)", cylX(10, -125, X_LWP + 6, LWY, LWZ), STEEL, "levelwind")
for xc in (-112.0, 55.0):
    blk = fuse(box(xc - 12, xc + 12, LWY - 15, LWY + 15, LWZ - 13, LWZ + 13),
               box(xc - 12, xc + 12, LWY + 15, LWY + 23, LWZ - 13, -182))      # hanger on the +Y side, clear of the rope
    blk = blk.cut(cylX(10.5, xc - 20, xc + 20, LWY, LWZ))
    add(f"screw_support_BK10/BF10_{int(xc)}", blk, DARK, "levelwind")
add("linear_rail_MGN12", box(-100, 45, -156, -144, -190, -182), STEEL, "levelwind")
cx = xr - P["trav_pitch_r"]          # traverse sheave centre X
add("MGN12H_carriage", box(cx - 22.7, cx + 22.7, -163.5, -136.5, -195, -185), DARK, "levelwind")
yoke = fuse(box(cx - 22, cx + 22, -215, -136, -210, -195),
            box(cx - 18, cx + 18, -170, -166, LWZ - 10, -195),
            box(cx - 18, cx + 18, -190, -186, LWZ - 10, -195),
            box(cx - 18, cx + 18, -190, -166, LWZ - 12, LWZ + 10))           # nut block in line with the rope
yoke = yoke.cut(cylX(10.5, cx - 30, cx + 30, LWY, LWZ))
add("traverse_yoke (with TR10 nut)", yoke, ALU, "levelwind")
ZS = -245.0
add("traverse_sheave D51 tread", sheave(P["trav_pitch_r"], 5, 12, (cx, Y_ROPE, ZS), 'Y'), STEEL, "levelwind")
add("traverse_axle", cylY(10, -192, -164, cx, ZS), STEEL, "levelwind")

# ============================================================ LOAD-CELL SHEAVE (fixed 90 deg wrap, rope exits DOWN)
# Changed 2026-12-13: the sheave now lies in the XZ plane (axle along Y). The rope arrives along -X over its top
# and leaves vertically DOWN at X = XF - rf, Y = Y_ROPE, toward the platform carriage. The wrap is still 90 deg.
Z_ROPE = ZS - P["trav_pitch_r"]          # rope height after traverse sheave (-273)
rf = P["fixed_pitch_r"]
XF = P["cell_sheave_x"]
C_LC = V(XF, Y_ROPE, Z_ROPE - rf)        # sheave centre
add("loadcell_sheave D81 tread (XZ plane, rope exits down)", sheave(rf, 5, 12, (C_LC.x, C_LC.y, C_LC.z), 'Y'), STEEL, "loadcell")
add("loadcell_axle", cylY(10, Y_ROPE - 14, Y_ROPE + 52, C_LC.x, C_LC.z), STEEL, "loadcell")
# Rope force on the sheave: T(-X) + T(-Z) -> resultant T*sqrt2 along (-1,0,-1). The cell reacts it along +d.
# In the rope plane the reaction line runs straight into the incoming rope, so the cell sits CELL_DY behind the
# plane (+Y). A link along d with every other link perpendicular to d still carries the whole d-component;
# the offset moment goes into the stabiliser links.
dcell = V(1, 0, 1).normalized()
CELL_DY = P["cell_offset_y"]
off = V(0, CELL_DY, 0)
yk_arm_end = C_LC + off + dcell*62
yk = fuse(cylY(24, Y_ROPE - 12, Y_ROPE - 8, C_LC.x, C_LC.z), cylY(24, Y_ROPE + 8, Y_ROPE + 52, C_LC.x, C_LC.z),
          cyl(16, (C_LC.x, C_LC.y + CELL_DY, C_LC.z), (yk_arm_end.x, yk_arm_end.y, yk_arm_end.z)),
          cylY(16, yk_arm_end.y - 14, yk_arm_end.y + 14, yk_arm_end.x, yk_arm_end.z))
add("loadcell_sheave_yoke", yk, ALU, "loadcell")
anchor = C_LC + off + dcell*P["cell_anchor_dist"]
cell, rods = sbeam_cell((yk_arm_end.x, yk_arm_end.y, yk_arm_end.z), (anchor.x, anchor.y, anchor.z))
add("loadcell_S-beam_500kg (LC103B-500 class)", cell, (0.2, 0.4, 0.8), "loadcell")
add("loadcell_rod_ends_M12", rods, STEEL, "loadcell")
add("loadcell_anchor_bracket", box(anchor.x - 15, anchor.x + 15, anchor.y - 15, anchor.y + 15, anchor.z - 15, -182), DARK, "loadcell")
dperp = V(-1, 0, 1).normalized()          # perpendicular to the cell, in the sheave plane
s0 = C_LC + off + dperp*8
s1 = C_LC + off + dperp*95
add("stabiliser_link (two-force, ~0 load in-plane)", cyl(10, (s0.x, s0.y, s0.z), (s1.x, s1.y, s1.z)), STEEL, "loadcell")
add("stabiliser_anchor", box(s1.x - 10, s1.x + 10, s1.y - 10, s1.y + 10, s1.z - 10, -182), DARK, "loadcell")
XH = XF - rf                              # rope drop line X (Y = Y_ROPE)
Z_EXIT = C_LC.z                           # rope leaves the sheave here, going down

# ============================================================ ROPE PATH (front plate + fairlead removed 2026-12-13)
pts = [(xr, Y_ROPE, DZ), (xr, Y_ROPE, ZS)]
pts += arc_points((cx, Y_ROPE, ZS), P["trav_pitch_r"], 0, -90, 'XZ', 8)[1:]
pts += [(XF, Y_ROPE, Z_ROPE)]
pts += arc_points((C_LC.x, Y_ROPE, C_LC.z), rf, 90, 180, 'XZ', 8)[1:]
pts += [(XH, Y_ROPE, Z_EXIT - P["rope_stub"])]
add("rope_UHMWPE_D5 (continues down to the platform carriage)", rope_polyline(pts, 5), ROPE, "rope")

# ============================================================ DRUM-DIRECT VARIANT (ROPE_PATH=drum_direct)
# Drop the level-wind, the load-cell sheave and their rope; the rope leaves the drum's front tangent and falls
# straight down. A short bottom plate carries the head socket ring (part of ../../drum-direct/source/dd_head.py).
if ROPE_PATH == "drum_direct":
    parts[:] = [q for q in parts if q[3] not in ("levelwind", "loadcell", "rope") and not q[0].startswith("bottom_plate")]
    BP_DD = dict(x0=-100.0, x1=100.0, y0=-285.0, y1=Y_BACK)
    bp = box(BP_DD["x0"], BP_DD["x1"], BP_DD["y0"], BP_DD["y1"], -182, -170)
    bp = bp.cut(cylZ(60, -190, -160, X_WIN, Y_ROPE))                          # rope passes through the socket bore
    for k in range(6):                                                         # M10 to the head socket ring
        a = 2*math.pi*k/6 + math.pi/6
        bp = bp.cut(cylZ(10.5, -190, -160, X_WIN + 70*math.cos(a), Y_ROPE + 70*math.sin(a)))
    add("bottom_plate_drum_direct (12 mm; carries the head socket)", bp, ALU, "frame")
    # Bolt-on drum bearing blocks on the plates' INNER faces (decision 2026-12-13: sensorless first, cells later).
    # The plates get a plain 60 mm window; each 6204 sits in a 12 mm block held by 4x M8. To add force sensing later,
    # swap a block for one that hangs on a shear-beam cell (vertical) with a horizontal guide; the plates don't change.
    parts[:] = [q for q in parts if not (q[0].startswith("side_plate_") or q[0].startswith("bearing_6204")
                                         or q[0].startswith("shaft_spacer"))]
    BB = 110.0                                                                # block size (Y and Z)
    Lp2 = side_plate(XL_out, XL_in, 300.0).cut(cylX(60, XL_out - 1, XL_in + 1, DY, DZ))
    Rp2 = side_plate(XR_in, XR_out, 175.0).cut(cylX(60, XR_in - 1, XR_out + 1, DY, DZ)).cut(cylX(42, XR_in - 1, XR_out + 1, IY, IZ))
    bolts = [(DY + sy*40, DZ + sz*40) for sy in (-1, 1) for sz in (-1, 1)]
    for (y, z) in bolts:
        Lp2 = Lp2.cut(cylX(8.5, XL_out - 1, XL_in + 1, y, z)); Rp2 = Rp2.cut(cylX(8.5, XR_in - 1, XR_out + 1, y, z))
    add("side_plate_L (12 mm 6082-T6, 60 mm window for the bearing block)", Lp2, ALU, "frame")
    add("side_plate_R (12 mm 6082-T6, 60 mm window for the bearing block)", Rp2, ALU, "frame")
    XBL, XBR = XL_in + 6, XR_in - 6                                           # bearing centres: span 100 mm (was 124)
    for nm, x0, x1, xc in (("L", XL_in, XL_in + 12, XBL), ("R", XR_in - 12, XR_in, XBR)):
        blk = box(x0, x1, DY - BB/2, DY + BB/2, DZ - BB/2, DZ + BB/2).cut(cylX(47, x0 - 1, x1 + 1, DY, DZ))
        for (y, z) in bolts: blk = blk.cut(cylX(6.8, x0 - 1, x1 + 1, y, z))   # M8 tapped
        add(f"drum_bearing_block_{nm} (S355 12 mm, bolt-on; cell-ready)", blk, DARK, "drive")
        add(f"bearing_6204-2RS_{nm}", bearing(20, 47, 14, xc, DY, DZ), BLACK, "drive")
    for (a, b) in [(XBL + 7, -drum_len/2 - 5), (drum_len/2 + 5, XBR - 7)]:
        add("shaft_spacer", tube(28, 20.2, (a, DY, DZ), (b, DY, DZ)), STEEL, "drive")
    for k in range(1, 8):
        x = xr + k*P["groove_pitch"]
        if x < drum_len/2 - 2:
            add(f"rope_wrap_{k}", cq.Solid.makeTorus(rope_r, P["rope_d"]/2, V(x, DY, DZ), V(1, 0, 0)), ROPE, "rope")
    add("rope_UHMWPE_D5 (straight off the drum)", rope_polyline([(xr, Y_ROPE, DZ), (xr, Y_ROPE, DZ - 520)], 5), ROPE, "rope")

# ============================================================ ELECTRONICS
X_TRAY_IN = XL_out - 82        # -150
X_TRAY = X_TRAY_IN - 4         # outer face -154
TY0, TY1, TZ0, TZ1 = -264.0, -52.0, -165.0, 300.0
tray = box(X_TRAY, X_TRAY_IN, TY0, TY1, TZ0, TZ1)
add("electronics_tray (4 mm aluminium)", tray, ALU, "electronics")
for (y, z) in [(-252, -150), (-252, 290), (-64, -150), (-64, 290), (-252, 70), (-64, 185)]:
    add("tray_standoff_D12", cylX(12, X_TRAY_IN, XL_out, y, z), STEEL, "electronics")

def on_tray(shape, y, z, extra_rot=0):
    s = shape.rotate(V(0, 0, 0), V(0, 0, 1), extra_rot) if extra_rot else shape
    return s.rotate(V(0, 0, 0), V(0, 1, 0), -90).translate(V(X_TRAY, y, z))

add("PSU_MeanWell_LRS-600N2-48", psu_lrs600(X_TRAY, -198, 185, -1), PSU_C, "electronics")
sp, bd = odrive_pro(X_TRAY, -94, 230, -1)
add("ODrive_Pro_heat_spreader", sp, (0.6, 0.6, 0.65), "electronics")
add("ODrive_Pro_board", bd, PCB, "electronics")
add("PRINT odrive_fan_shroud", on_tray(printed.odrive_fan_shroud(), -94, 230), PRINT, "printed")
add("fan_40x40x10_odrive", fan(40, 10, (X_TRAY - 34 - 5, -94, 230), 'X'), BLACK, "electronics")
add("PRINT mcu_adc_carrier", on_tray(printed.mcu_adc_carrier(), -94, 117), PRINT, "printed")
add("Teensy_4.1 (61x18)", box(X_TRAY - 4 - 13, X_TRAY - 4 - 11.4, -94 - 9, -94 + 9, 117 - 18 - 31, 117 - 18 + 31), PCB, "electronics")
add("ADC_board_24bit (placeholder 50x40)", box(X_TRAY - 4 - 8.6, X_TRAY - 4 - 7, -94 - 25, -94 + 25, 117 + 36 - 20, 117 + 36 + 20), PCB, "electronics")
# ---- Mains entry (2026-12-12): SCHURTER DD11.0121.1111 C14 + 2-pole switch + 2-pole 5x20 fuse holder (T10AH, see README)
# in an earthed, folded 1.5 mm aluminium box. The inlet faces +Y (toward the rack), so the cord runs back to the
# upright and hangs inside the rack, away from the user side and from the rope / load-cell zone below Z = -180.
MB = dict(y0=-142.0, y1=-60.0, z0=-45.0, z1=55.0, depth=50.0, t=1.5)
MB_X = X_TRAY - MB["depth"]/2                    # inlet centre line in X (-179)
MB_Z = (MB["z0"] + MB["z1"])/2                   # inlet centre line in Z (5)
mbox = mains_box(X_TRAY, MB["y0"], MB["y1"], MB["z0"], MB["z1"], MB["depth"], MB["t"])
mbox = mbox.cut(box(MB_X - DD11["cut_w"]/2, MB_X + DD11["cut_w"]/2, MB["y1"] - 5, MB["y1"] + 5,
                    MB_Z - DD11["cut_h"]/2, MB_Z + DD11["cut_h"]/2))                       # C14 cut-out 28.1 x 47.1
for sz in (-1, 1):
    mbox = mbox.cut(cylY(DD11["screw_d"], MB["y1"] - 5, MB["y1"] + 5, MB_X, MB_Z + sz*DD11["screw_pitch"]/2))
GLAND_Y = MB["y0"] + 17
mbox = mbox.cut(cylZ(16.2, MB["z1"] - 5, MB["z1"] + 5, MB_X, GLAND_Y))                    # M16 gland to the PSU
add("mains_box (1.5 mm Al, earthed; tool-removable lid)", mbox, (0.70, 0.72, 0.74), "electronics")
add("mains_box_lid", mains_box_lid(X_TRAY, MB["y0"], MB["y1"], MB["z0"], MB["z1"], MB["depth"], MB["t"]),
    (0.70, 0.72, 0.74), "mains_lid")
add("IEC_C14_inlet_Schurter_DD11.0121.1111 (fused, 2-pole switch)", dd11_inlet(MB_X, MB["y1"], MB_Z, +1), BLACK, "electronics")
add("C13_cordset_plug (reference)", c13_plug(MB_X, MB["y1"] + DD11["front"], MB_Z + 8, +1), (0.2, 0.2, 0.2), "mains_ref")
add("cable_gland_M16 (inlet -> PSU AC terminals)", fuse(cylZ(22, MB["z1"], MB["z1"] + 4, MB_X, GLAND_Y),
                                                     cylZ(14, MB["z1"] + 4, MB["z1"] + 18, MB_X, GLAND_Y)), BLACK, "electronics")
EARTH_Y, EARTH_Z = MB["y1"] - 25, MB["z0"] + 14                                          # PE stud inside, below the inlet body
add("PE_stud_M4 (box + tray bond; star washers, bare metal)", fuse(cylX(4, X_TRAY - MB["t"] - 14, X_TRAY + 4, EARTH_Y, EARTH_Z),
                                                                cylX(7, X_TRAY - MB["t"] - 3.2, X_TRAY - MB["t"], EARTH_Y, EARTH_Z)),
    STEEL, "electronics")
LVP_Y, LVP_Z = -60.0, -71.5                     # LV panel: face outer side at Y = -60, centre height Z = -71.5
add("PRINT lv_connector_panel", on_tray(printed.lv_connector_panel(), LVP_Y, LVP_Z), PRINT, "printed")
sp, bd = regen_clamp(X_TRAY, -200, -10, -1)
add("RegenClamp_heat_spreader", sp, (0.6, 0.6, 0.65), "electronics")
add("RegenClamp_board", bd, PCB, "electronics")
add("PRINT regen_clamp_cover", on_tray(printed.regen_clamp_cover(), -200, -10), PRINT, "printed")
add("DIN_rail_35 (fuse, terminals)", box(X_TRAY - 7.5, X_TRAY, -250, -60, -132, -97), STEEL, "electronics")
add("DC-DC_48to12V (fans; placeholder)", box(X_TRAY - 30, X_TRAY - 7.5, -245, -195, -140, -90), (0.3, 0.3, 0.6), "electronics")
add("terminal_blocks", box(X_TRAY - 45, X_TRAY - 7.5, -165, -70, -132, -97), (0.3, 0.6, 0.3), "electronics")
add("brake_resistor_Arcol_HS300_2R (on L plate = heatsink)", hs300(XL_out, -97, 95, -1), COPPER, "electronics")

# ============================================================ E-STOP CHAIN (2026-12-13)
# Hardwired, phone-independent. Each machine has its own dual-channel loop through BOTH machines' e-stop buttons:
#   ch1 -> K1 force-guided relay -> DC contactor KM1 coil (hard cut of the 48 V feed to ODrive + Regen Clamp)
#   ch2 -> opto input on the Teensy (commands IDLE at once, logs the stop)
# The link cable (M12 12-pin) carries both machines' loops plus the paired-mode CAN; a shorting plug closes the
# partner segment when the machine runs alone. See README "E-stop chain" and renders/10..12.
LVP = printed.LV_PANEL
def lv_world(key):
    xc, zc, d = LVP[key]
    return X_TRAY - zc, LVP_Z + xc                       # world X, world Z of a panel hole
Y_FACE = LVP_Y                                           # outer (+Y) side of the panel face
for key, pins in (("link", 12), ("pendant", 8)):
    x, z = lv_world(key)
    add(f"M12_{pins}-pin_A-coded_receptacle_PG9 ({key})", m12_receptacle(x, Y_FACE, z, +1, pins), BLACK, "estop")
x, z = lv_world("carriage")
add("M8_3-pin_receptacle (carriage-lock sensor)", m8_receptacle(x, Y_FACE, z, +1), BLACK, "estop")
x, z = lv_world("led")
add("status_LED_8mm (armed / stopped / reset needed)", fuse(cylY(8, Y_FACE - 8, Y_FACE + 4, x, z),
                                                         cylY(10, Y_FACE, Y_FACE + 2, x, z)), (0.1, 0.7, 0.2), "estop")
x, z = lv_world("link")
add("M12_12-pin_SHORTING_PLUG (solo use; swap for link cable to pair)", m12_plug(x, Y_FACE + 15, z, +1, length=38, cable=False),
    (0.95, 0.80, 0.10), "estop_plugs")
x, z = lv_world("pendant")
add("M12_8-pin_plug + cable to e-stop pendant (platform)", m12_plug(x, Y_FACE + 15, z, +1), (0.2, 0.2, 0.2), "estop_plugs")
x, z = lv_world("carriage")
add("M8_3-pin_plug + cable to carriage-lock sensor", m8_plug(x, Y_FACE + 11, z, +1), (0.2, 0.2, 0.2), "estop_plugs")
# K1: force-guided relay (EN 61810-3, 1 NO + 1 NC mirror) on the DIN rail, between the DC-DC and the terminal blocks
add("K1_force-guided_relay_22.5mm_DIN (e-stop ch1 -> contactor coil)", din_module(X_TRAY - 7.5, -192.0, -169.5, -156.5, -72.5, 68.0),
    (0.85, 0.85, 0.82), "electronics")
# KM1 DC contactor + precharge on the INNER face of the tray (82 mm gap to plate L), wired through grommeted tray holes
KM_Y, KM_Z = -205.0, -100.0
km, studs = dc_contactor(X_TRAY_IN, KM_Y, KM_Z, +1)
add("KM1_DC_contactor_48V_SW80C-class (12 V coil, aux contact) ENVELOPE", km, (0.15, 0.15, 0.17), "electronics")
add("KM1_M8_studs", studs, COPPER, "electronics")
rel, res = precharge(X_TRAY_IN, -140.0, -80.0, +1)
add("K2_precharge_relay_12V (ISO mini)", rel, (0.15, 0.15, 0.17), "electronics")
add("R_precharge_22R_25W (Al-clad)", res, COPPER, "electronics")

# ============================================================ EXPORT
def build_assembly():
    assy = cq.Assembly(name="trainer_machine")
    for i, (n, s, c, g) in enumerate(parts):
        assy.add(cq.Workplane().add(s), name=f"{i:02d}_{n}"[:60].replace(" ", "_").replace("/", "-"),
                 color=cq.Color(*c))
    return assy

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(f"{OUT}/stl_printed", exist_ok=True)
    build_assembly().save(f"{OUT}/trainer_machine_assembly.step")
    for k, f in printed.PRINTED.items():
        cq.exporters.export(cq.Workplane().add(f()), f"{OUT}/stl_printed/{k}.stl", tolerance=0.05, angularTolerance=0.1)
        cq.exporters.export(cq.Workplane().add(f()), f"{OUT}/stl_printed/{k}.step")
    geo = dict(C1_mm=C1, C2_mm=C2, I=(IY, IZ), M=(MY, MZ), ratio=(P["s1_big"]/P["s1_small"])*(P["s2_big"]/P["s2_small"]),
               bearing_span_mm=XR_c - XL_c, drum_grooved_mm=drum_len)
    json.dump(dict(params=P, derived=geo), open(f"{OUT}/parameters_used.json", "w"), indent=1, default=str)
    print(json.dumps(geo, default=str))
