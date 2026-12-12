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
