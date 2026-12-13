"""Primitive helpers and off-the-shelf / printed part generators.
All dimensions in mm. Global frame: X = shaft axis (parallel to rack face),
Y = away from rack toward user is NEGATIVE, Z = up. Upright centre at X=Y=0."""
import math
import cadquery as cq
from cadquery import Vector as V

# ---------------------------------------------------------------- primitives
def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))

def cyl(d, p0, p1):
    p0, p1 = V(*p0), V(*p1)
    return cq.Solid.makeCylinder(d / 2, (p1 - p0).Length, p0, (p1 - p0).normalized())

def cylX(d, x0, x1, y, z): return cyl(d, (x0, y, z), (x1, y, z))
def cylY(d, y0, y1, x, z): return cyl(d, (x, y0, z), (x, y1, z))
def cylZ(d, z0, z1, x, y): return cyl(d, (x, y, z0), (x, y, z1))

def tube(do, di, p0, p1):
    return cyl(do, p0, p1).cut(cyl(di, p0, p1))

def fuse(*shapes):
    s = shapes[0]
    for o in shapes[1:]:
        s = s.fuse(o)
    return s.clean()

def cut(s, *others):
    for o in others:
        s = s.cut(o)
    return s

def _hull(pts):
    pts = sorted(set(pts))
    def cross(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

def _circle_pts(c, r, n=90):
    return [(round(c[0] + r*math.cos(2*math.pi*i/n), 4), round(c[1] + r*math.sin(2*math.pi*i/n), 4)) for i in range(n)]

def belt_loop(c1, r1, c2, r2, x0, width, t):
    """Open belt around two pulleys whose axes are along X. c=(y,z), r = pitch radius.
    Modelled as the belt back only (from the pulley OD outward), teeth omitted."""
    def prism(off):
        pts = _hull(_circle_pts(c1, r1 + off) + _circle_pts(c2, r2 + off))
        return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(pts).close().extrude(width).val()
    return prism(t*0.6).cut(prism(-0.4))

def belt_length(C, D, d):
    return 2*C + math.pi*(D + d)/2 + (D - d)**2/(4*C)

def centre_for_belt(L, D, d):
    lo, hi = abs(D-d)/2 + 1, L
    for _ in range(80):
        m = (lo+hi)/2
        if belt_length(m, D, d) < L: lo = m
        else: hi = m
    return (lo+hi)/2

# ------------------------------------------------------------ catalogue parts
def bearing(d, D, B, x, y, z):
    """Deep-groove ball bearing, axis X, centred at x."""
    return tube(D, d, (x - B/2, y, z), (x + B/2, y, z))

def timing_pulley(teeth, pitch, belt_w, bore, x, y, z, hub_d=None, hub_l=0):
    """Timing pulley, axis X, face centred at x. Teeth not modelled (pitch dia shown)."""
    pd = teeth*pitch/math.pi
    od = pd - (1.14 if pitch == 5 else 1.37)          # HTD pitch-line differential
    face = belt_w + 4
    body = cylX(od, x - face/2, x + face/2, y, z)
    fl = 1.5
    flanges = fuse(cylX(od + 8, x - face/2 - fl, x - face/2, y, z),
                   cylX(od + 8, x + face/2, x + face/2 + fl, y, z))
    s = fuse(body, flanges)
    if hub_l:
        s = fuse(s, cylX(hub_d, x + face/2 + fl, x + face/2 + fl + hub_l, y, z))
    return cut(s, cylX(bore, x - 200, x + 200, y, z)), pd

def m8325s(stator_face_x, y, z, direction=+1):
    """ODrive M8325s: dia 92, 46.5 mounting plane->top plane, M4 on PCD40 (stator),
    M3 on PCD31 + 3 mm pin on rotor top. Source: odriverobotics.com/shop/m8325s.
    Hole count not published: 4 assumed. direction=+1 means body extends toward +X."""
    x0 = stator_face_x
    x1 = x0 + direction*46.5
    xs = sorted([x0, x1])
    stator_boss = cylX(52, xs[0], xs[0] + 6, y, z) if direction > 0 else cylX(52, xs[1]-6, xs[1], y, z)
    can = cylX(92, xs[0] + (6 if direction > 0 else 0), xs[1] - (0 if direction > 0 else 6), y, z)
    s = fuse(stator_boss, can)
    # cosmetic rotor slots
    for k in range(12):
        a = 2*math.pi*k/12
        s = s.cut(box(xs[0]+14, xs[1]-8, -1.5, 1.5, 44, 48).rotate(V(0,0,0), V(1,0,0), math.degrees(a)).translate(V(0, y, z)))
    for k in range(4):   # stator M4 holes on PCD40
        a = 2*math.pi*k/4 + math.pi/4
        s = s.cut(cylX(4, x0 - 1*direction, x0 + 8*direction, y + 20*math.cos(a), z + 20*math.sin(a)))
    return s

def odrive_pro(x_face, y, z, normal=-1):
    """ODrive Pro on heat spreader. Board 64 x 51 x 17.5; spreader M4 on 60x60 -> 68x68x5 plate assumed.
    Source: docs.odriverobotics.com pro-datasheet. normal = direction the board faces (+/-X)."""
    n = normal
    spreader = box(*sorted([x_face, x_face + n*5]), y - 34, y + 34, z - 34, z + 34)
    board = box(*sorted([x_face + n*5, x_face + n*(5+17.5)]), y - 25.5, y + 25.5, z - 32, z + 32)
    return spreader, board

def psu_lrs600(x_face, yc, zc, normal=-1):
    """Mean Well LRS-600N2-48: 225 x 124 x 41 mm, 0.95 kg, built-in fan. Source: Mean Well spec sheet."""
    return box(*sorted([x_face, x_face + normal*41]), yc - 62, yc + 62, zc - 112.5, zc + 112.5)

def regen_clamp(x_face, y, z, normal=-1):
    """ODrive Regen Clamp 66 x 50 x 15.3 on heat spreader (M4 70x70 -> 78x78x5 assumed)."""
    n = normal
    spreader = box(*sorted([x_face, x_face + n*5]), y - 39, y + 39, z - 39, z + 39)
    board = box(*sorted([x_face + n*5, x_face + n*20.3]), y - 33, y + 33, z - 25, z + 25)
    return spreader, board

def hs300(x_face, y, z, normal=-1):
    """Arcol HS300 aluminium-housed resistor, body 127.7 x 41.8 x 45.5, fixing centres 104 x 59
    (Rapid Online listing). Long axis along Z here. Flange width ~72 assumed."""
    n = normal
    flange = box(*sorted([x_face, x_face + n*6]), y - 36, y + 36, z - 63.85, z + 63.85)
    body = box(*sorted([x_face, x_face + n*41.8]), y - 22.75, y + 22.75, z - 63.85, z + 63.85)
    s = fuse(flange, body)
    for sy in (-29.5, 29.5):
        for sz in (-52, 52):
            s = s.cut(cyl(5.5, (x_face - 10, y + sy, z + sz), (x_face + 10, y + sy, z + sz)))
    return s

def fan(size, thick, centre, axis):
    """Axial fan, generic. axis = 'X','Y','Z'."""
    cx, cy, cz = centre
    h = size/2; t = thick/2
    if axis == 'X': s = box(cx-t, cx+t, cy-h, cy+h, cz-h, cz+h); bore = cylX(size-4, cx-t-1, cx+t+1, cy, cz)
    elif axis == 'Y': s = box(cx-h, cx+h, cy-t, cy+t, cz-h, cz+h); bore = cylY(size-4, cy-t-1, cy+t+1, cx, cz)
    else: s = box(cx-h, cx+h, cy-h, cy+h, cz-t, cz+t); bore = cylZ(size-4, cz-t-1, cz+t+1, cx, cy)
    s = s.cut(bore)
    if axis == 'X': hub = cylX(size*0.38, cx-t, cx+t, cy, cz)
    elif axis == 'Y': hub = cylY(size*0.38, cy-t, cy+t, cx, cz)
    else: hub = cylZ(size*0.38, cz-t, cz+t, cx, cy)
    return s.fuse(hub)

def sbeam_cell(p_a, p_b):
    """S-beam load cell between two rod-end eyes p_a -> p_b (cell body ~61 x 51 x 20,
    LC103B-500 class). Returns (cell_body, rods)."""
    pa, pb = V(*p_a), V(*p_b)
    L = (pb - pa).Length
    d = (pb - pa).normalized()
    mid = pa + d*(L/2)
    body = cq.Solid.makeBox(20, 51, 61, V(-10, -25.5, -30.5))
    # orient body: its local Z -> d
    zaxis = V(0, 0, 1)
    ang = math.degrees(math.acos(max(-1, min(1, zaxis.dot(d)))))
    ax = zaxis.cross(d)
    if ax.Length > 1e-9:
        body = body.rotate(V(0,0,0), ax, ang)
    body = body.translate(mid)
    rods = fuse(cyl(12, pa, mid - d*30.5), cyl(12, mid + d*30.5, pb),
                cq.Solid.makeSphere(9, pa), cq.Solid.makeSphere(9, pb))
    return body, rods

def sheave(pitch_r, rope_d, width, centre, axis):
    """Rope sheave. Groove modelled as a V; axis 'X','Y','Z'."""
    cx, cy, cz = centre
    root = 2*(pitch_r - rope_d/2)
    od = 2*(pitch_r + rope_d*0.9)
    def c(d, a0, a1):
        if axis == 'X': return cylX(d, cx+a0, cx+a1, cy, cz)
        if axis == 'Y': return cylY(d, cy+a0, cy+a1, cx, cz)
        return cylZ(d, cz+a0, cz+a1, cx, cy)
    w = width/2
    s = fuse(c(od, -w, -w+2.5), c(root, -w+2.5, w-2.5), c(od, w-2.5, w))
    return s.cut(c(10, -w-1, w+1))

def rope_polyline(points, d=5):
    segs = [cyl(d, points[i], points[i+1]) for i in range(len(points)-1)]
    segs += [cq.Solid.makeSphere(d/2, V(*p)) for p in points[1:-1]]
    return fuse(*segs)

def arc_points(centre, r, a0, a1, plane, n=10):
    """Points on an arc. plane 'XZ' (axis Y), 'XY' (axis Z), 'YZ' (axis X); angles deg."""
    out = []
    for i in range(n+1):
        a = math.radians(a0 + (a1-a0)*i/n)
        u, v = r*math.cos(a), r*math.sin(a)
        cx, cy, cz = centre
        if plane == 'XZ': out.append((cx+u, cy, cz+v))
        elif plane == 'XY': out.append((cx+u, cy+v, cz))
        else: out.append((cx, cy+u, cz+v))
    return out

# ---------------------------------------------------------------- mains inlet (added 2026-12-12)
# SCHURTER DD11.0121.1111: IEC 60320 C14 inlet, 2-pole line switch (IEC 61058-1), 2-pole 5x20 fuse holder,
# 10 A / 250 VAC, screw-on front mount, panel up to 8 mm, 4.8 mm quick-connect terminals.
# Panel cut-out 28.1 x 47.1 (DigiKey listing; matches the toleranced 47.1 in the Schurter drawing).
# Screw centres 65 (toleranced dimension in the drawing, read as the flange screw pitch: CONFIRM).
# Front flange and body depth are envelopes read from the drawing values, not exact.
DD11 = dict(cut_w=28.1, cut_h=47.1, screw_pitch=65.0, screw_d=3.4,
            flange_w=31.6, flange_h=75.0, front=6.0, body_w=27.7, body_h=46.7, body_len=40.0, term_len=10.3)

def dd11_inlet(x, y_panel, z, out_dir=+1):
    """C14 power-entry module in a wall whose OUTER face is at y = y_panel; out_dir = +1 if outside is +Y.
    Long axis of the cut-out along Z. Returns one solid (flange + front + body + terminal envelope)."""
    d = DD11; s = out_dir
    def yb(a, b): return sorted([y_panel + s*a, y_panel + s*b])
    front = box(x - d["flange_w"]/2, x + d["flange_w"]/2, *yb(0, d["front"]), z - d["flange_h"]/2, z + d["flange_h"]/2)
    body = box(x - d["body_w"]/2, x + d["body_w"]/2, *yb(0, -d["body_len"]), z - d["body_h"]/2, z + d["body_h"]/2)
    term = box(x - 10, x + 10, *yb(-d["body_len"], -d["body_len"] - d["term_len"]), z - 18, z + 18)
    sh = fuse(front, body, term)
    for sz in (-1, 1):
        sh = sh.cut(cylY(d["screw_d"], y_panel - 20, y_panel + 20, x, z + sz*d["screw_pitch"]/2))
    return sh

def c13_plug(x, y_face, z, out_dir=+1, length=80.0):
    """Reference envelope of a 10 A C13 cord-set connector plugged into the inlet (body ~ 25 x 37, plus strain relief)."""
    s = out_dir
    return box(x - 12.5, x + 12.5, *sorted([y_face, y_face + s*length]), z - 18.5, z + 18.5)

def mains_box(x_mount, y0, y1, z0, z1, depth=50.0, t=1.5, normal=-1):
    """Folded 1.5 mm aluminium mains enclosure, open on the face away from the mounting plate (closed by mains_box_lid).
    x_mount = mounting face (the tray's outer face); grows along normal*X."""
    xa, xb = sorted([x_mount, x_mount + normal*(depth - t)])
    outer = box(xa, xb, y0, y1, z0, z1)
    if normal < 0: inner = box(xa - 1, xb - t, y0 + t, y1 - t, z0 + t, z1 - t)
    else:          inner = box(xa + t, xb + 1, y0 + t, y1 - t, z0 + t, z1 - t)
    return outer.cut(inner)

def mains_box_lid(x_mount, y0, y1, z0, z1, depth=50.0, t=1.5, normal=-1):
    xo = x_mount + normal*depth
    return box(*sorted([xo, xo - normal*t]), y0, y1, z0, z1)

# ---------------------------------------------------------------- e-stop chain (added 2026-12-13)
# Envelopes only (catalogue-class sizes, not one specific drawing): check against the parts you buy.
def m12_receptacle(x, y_face, z, out_dir=+1, pins=12):
    """M12 A-coded panel receptacle, PG9 front mount in a wall whose outer face is at y = y_face.
    Envelope: 20 x 20 flange (3 mm), M12 coupling thread 12 mm proud, PG9 body + nut and solder cups 22 mm behind."""
    s = out_dir
    def yb(a, b): return sorted([y_face + s*a, y_face + s*b])
    fl = box(x - 10, x + 10, *yb(0, 3), z - 10, z + 10)
    th = cyl(12, (x, y_face + s*3, z), (x, y_face + s*15, z))
    rear = cyl(15.2, (x, y_face - s*4, z), (x, y_face - s*22, z))
    nut = box(x - 9.5, x + 9.5, *yb(-4, -8), z - 9.5, z + 9.5)
    return fuse(fl, th, rear, nut)

def m8_receptacle(x, y_face, z, out_dir=+1):
    """M8 3-pin panel receptacle, front mount (M8x0.5 body), envelope."""
    s = out_dir
    fl = cyl(12, (x, y_face, z), (x, y_face + s*2.5, z))
    th = cyl(8, (x, y_face + s*2.5, z), (x, y_face + s*11, z))
    rear = cyl(8, (x, y_face - s*4, z), (x, y_face - s*16, z))
    nut = cyl(11, (x, y_face - s*4, z), (x, y_face - s*7, z))
    return fuse(fl, th, rear, nut)

def m12_plug(x, y_tip, z, out_dir=+1, length=45.0, cable=True, cable_len=40.0, d=20.0):
    """Moulded M12 plug (knurled nut d 20) seated on a receptacle thread whose tip is at y_tip.
    If cable is False this is a closed cap (the solo shorting plug)."""
    s = out_dir
    p = [cyl(d, (x, y_tip - s*12, z), (x, y_tip + s*6, z)),
         cyl(15, (x, y_tip + s*6, z), (x, y_tip + s*(length - 12), z))]
    if cable:
        p.append(cyl(6.5, (x, y_tip + s*(length - 12), z), (x, y_tip + s*(length - 12 + cable_len), z)))
    return fuse(*p)

def m8_plug(x, y_tip, z, out_dir=+1, cable_len=40.0):
    s = out_dir
    return fuse(cyl(10, (x, y_tip - s*8.5, z), (x, y_tip + s*4, z)), cyl(9, (x, y_tip + s*4, z), (x, y_tip + s*28, z)),
                cyl(4.5, (x, y_tip + s*28, z), (x, y_tip + s*(28 + cable_len), z)))

def dc_contactor(x_mount, yc, zc, normal=+1):
    """Single-pole 48 V DC contactor, SW80 class (Albright: 100 A interrupted / 125 A thermal, 600 A break at 48 V DC,
    M8 studs, optional aux contact on SW80A/SW80C). ENVELOPE ~ 62 x 62 x 100 mounted on its side bracket so it fits the
    82 mm gap between the tray and side plate L: main axis along Z, studs up. Confirm against the Albright drawing."""
    n = normal
    xa, xb = sorted([x_mount, x_mount + n*3])
    bracket = box(xa, xb, yc - 40, yc + 40, zc - 50, zc + 20)
    xc = x_mount + n*(3 + 31 - 1.0)         # 1 mm overlap with the bracket (a tangent contact breaks the boolean)
    body = fuse(cylZ(62, zc - 45, zc + 30, xc, yc), box(*sorted([x_mount + n*2, xc]), yc - 25, yc + 25, zc - 45, zc + 10))
    cap = cylZ(50, zc + 30, zc + 42, xc, yc)
    studs = fuse(cylZ(8, zc + 42, zc + 60, xc, yc - 14), cylZ(8, zc + 42, zc + 60, xc, yc + 14))
    aux = box(xc - 8, xc + 8, yc + 26, yc + 40, zc - 30, zc + 5)          # aux-contact block (SW80C)
    return fuse(bracket, body, cap, aux), studs

def precharge(x_mount, yc, zc, normal=+1):
    """Precharge: 12 V automotive (ISO mini) relay 28 x 28 x 25 + 22 ohm 25 W aluminium-clad resistor (50 x 28 x 16)."""
    n = normal
    rel = box(*sorted([x_mount, x_mount + n*25]), yc - 14, yc + 14, zc - 14, zc + 14)
    res = box(*sorted([x_mount, x_mount + n*16]), yc - 14, yc + 14, zc - 70, zc - 20)
    return rel, res

def din_module(x_rail_face, y0, y1, z0, z1, depth=75.0, normal=-1):
    """DIN-rail module (force-guided relay K1, 22.5 mm wide) on the 35 mm rail."""
    return box(*sorted([x_rail_face, x_rail_face + normal*depth]), y0, y1, z0, z1)
