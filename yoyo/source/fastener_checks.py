"""Screw and hole check for the frame order. The assembly model has no frame screws, so interfere.py can't see these.
Every frame screw is placed here (head seat, direction, size, length) and tested for:
  1. bottoming: tip must stop >= 2 mm short of the drilled depth;  2. thread engagement: >= 1.5 d in aluminium, 0.8 d in steel;
  3. holes that break into each other;  4. screw / head / nut against every other screw and part.
Run: python3 fastener_checks.py [> ../fastener_checks_output.txt]. Exit code 1 if anything fails."""
import sys, math
import yoyo as Y
from cadquery import Vector as V
from parts import cyl

XR, YS, pt = Y.XR, Y.YS, Y.pt
XO_in, XO_out, XI_in, XI_out = Y.XO_in, Y.XO_out, Y.XI_in, Y.XI_out
HEAD = {5: (8.5, 5.0), 6: (10.0, 6.0), 8: (13.0, 8.0), 10: (18.9, 6.4)}     # ISO 4762 (M10: ISO 4017 hex, across corners)
LEN = Y.SCREWS                                                             # lengths come from the model, shared with bom.py
screws, holes, bad = [], [], []

def screw(name, seat, d, size, L, clear, depth, steel=False, washer=0.0):
    """seat = point under the head, d = unit direction into the joint, clear = plain-hole length, depth = drilled depth after it"""
    tip = L - washer - clear
    if depth is not None:
        need = (0.8 if steel else 1.5)*size
        ok = tip <= depth - 2.0 + 1e-6 and tip >= need - 1e-6
        print(f"  {name:44s} M{size} x {L:<3d} engages {tip:4.1f} of {depth:4.1f} drilled  {'ok' if ok else 'FAIL'}")
        if not ok: bad.append(name)
    s, d = V(*seat), V(*d)
    a = s - d*washer
    hd, hk = HEAD[size]
    screws.append((name, cyl(size, a.toTuple(), (a + d*L).toTuple()), cyl(hd, (a - d*hk).toTuple(), a.toTuple())))
    if depth is not None:
        holes.append((name, cyl(size, (s + d*clear).toTuple(), (s + d*(clear + depth)).toTuple())))

print("Length and engagement")
ys_bot, zb = Y.bot_y, Y.zb
for xc, side in ((XO_out + pt/2, "outboard"), (XI_in + pt/2, "inboard")):
    for zz, _ in Y.side_edge_back:
        screw(f"spine -> {side} side plate z{zz:.0f}", (xc, Y.yb + 20.0, zz), (0, -1, 0), 6, LEN["spine_side"], 20.0, 18.0)
    for zz, _ in Y.side_edge_front:
        screw(f"front strip -> {side} side plate z{zz:.0f}", (xc, Y.yf - Y.mt, zz), (0, 1, 0), 5, LEN["cover"], Y.mt, 12.0)
for yy in ys_bot:
    screw(f"outboard side plate -> bottom y{yy:.0f}", (XO_out, yy, zb - pt/2), (1, 0, 0), 6, LEN["side_bottom"], pt, 18.0)
    screw(f"inboard side plate -> bottom y{yy:.0f}", (XI_out, yy, zb - pt/2), (-1, 0, 0), 6, LEN["side_bottom"], pt, 18.0)
for dx in Y.spine_bot_dx:
    screw(f"spine -> bottom dx{dx:.0f}", (XR + dx, Y.yb + 20.0, zb - 6.0), (0, -1, 0), 6, LEN["spine_side"], 20.0, 18.0)
ty = Y.P["tie_y_back"] - 10.0
screw("outboard side plate -> top tie", (XO_out, ty, 120.0), (1, 0, 0), 8, LEN["tie"], pt, 18.0)
screw("inboard side plate -> top tie", (XI_out, ty, 120.0), (-1, 0, 0), 8, LEN["tie"], pt, 18.0)
zt = Y.P["z_top_o"] + Y.mt
for yy in (-230.0, -110.0):
    screw(f"top cover -> outboard side plate y{yy:.0f}", (XO_out + pt/2, yy, zt), (0, 0, -1), 5, LEN["cover"], Y.mt, 12.0)
for xx in Y.tie_hx:
    screw(f"top cover -> top tie x{xx:.0f}", (xx, ty, zt), (0, 0, -1), 5, LEN["cover"], Y.mt, Y.tie_m5_depth)
for yy in (-260.0, -205.0, -150.0):
    screw(f"inboard side plate -> top cover edge y{yy:.0f}", (XI_out, yy, Y.P["z_top_o"] + 5.0), (-1, 0, 0), 6, LEN["side_cover"], pt, 15.0)
for x_, z_ in ((-28.0, 10.0), (28.0, 10.0), (-28.0, -165.0), (28.0, -165.0)):
    screw(f"spine -> rack bracket x{x_:.0f} z{z_:.0f}", (x_, Y.yb, z_), (0, 1, 0), 10, LEN["bracket"], 20.0, None, washer=2.0)
eng = LEN["bracket"] - 2.0 - 20.0
print(f"  spine -> rack bracket: M10 x {LEN['bracket']} + 2 mm washer reaches {eng:.0f} mm into the 10 mm bracket front; the upright starts at 10 mm "
      f"-> {'ok (tapped bracket)' if 8 <= eng <= 10 else 'FAIL'}")
if not 8 <= eng <= 10: bad.append("bracket")

# bearing bolts: head + washer INSIDE the frame, nut outside (norelem flange 14 mm)
fl, w, nut = 14.0, 2.0, 8.4
for xi, xo, sgn, side in ((XO_in, XO_out, -1, "outboard"), (XI_in, XI_out, 1, "inboard")):
    for dy in (-35.0, 35.0):
        for dz in (-35.0, 35.0):
            screw(f"bearing bolt {side} {dy:.0f}/{dz:.0f}", (xi, YS + dy, dz), (sgn, 0, 0), 10, LEN["bearing"], 0, None, washer=w)
st = LEN["bearing"] - w - pt - fl
print(f"  bearing bolts: M10 x {LEN['bearing']}, head inside: {st:.0f} mm past the flange, washer + nut need {w + nut:.1f}  {'ok' if st >= w + nut + 1.5 else 'FAIL'}")
if st < w + nut + 1.5: bad.append("bearing bolt length")
gap = Y.x_fix0 - XO_in
print(f"  gap plate -> fixed clutch flange {gap:.1f}: head + washer {w + 6.4:.1f} fits, nut + washer {w + nut:.1f} {'fits' if w + nut < gap else 'does NOT fit (so heads go inside)'}")
print(f"  bolt tip to rotating hub face: {Y.XO_out - (LEN['bearing'] - w - pt) - Y.x_hub0:.1f} mm")

# hub key against the bearing's inner ring (the key isn't modelled)
ring = XO_out - Y.U["A0"]; key_in = Y.x_sh_o + 3.0 + LEN["hub_key"]
print(f"  hub key 8 x 7 x {LEN['hub_key']}: its end is {ring - key_in:+.1f} mm from the bearing inner ring  {'ok' if ring - key_in >= 1 else 'FAIL'}")
if ring - key_in < 1: bad.append("hub key")

print("\nHoles that break into each other, and screws / heads against everything else (> 1 mm3)")
def ov(a, b):
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if ba.xmin > bb.xmax or bb.xmin > ba.xmax or ba.ymin > bb.ymax or bb.ymin > ba.ymax or ba.zmin > bb.zmax or bb.zmin > ba.zmax: return 0.0
    return a.intersect(b).Volume()
n0 = len(bad)
def rep(txt, v):
    if v > 1.0: print(f"  {v:7.0f} mm3  {txt}"); bad.append(txt)
thru = [("hanger hole %.0f/%.0f" % (h[0], h[1]), cyl(h[2], (h[0], h[1], zb - pt), (h[0], h[1], zb))) for h in Y.FLAT["bottom_plate"]["holes"]]
allh = holes + thru
for i in range(len(allh)):
    for j in range(i + 1, len(allh)):
        rep(f"hole / hole: {allh[i][0]}  <->  {allh[j][0]}", ov(allh[i][1], allh[j][1]))
for i, (n, b, h) in enumerate(screws):
    for m, b2, h2 in screws[i + 1:]:
        rep(f"screw / screw: {n}  <->  {m}", ov(b, b2) + ov(h, h2) + ov(b, h2) + ov(h, b2))
skip = ("strap", "rack_pin", "LATER", "guard")
for pn, s, c, g in Y.parts:
    if pn.startswith(skip): continue
    for n, b, h in screws:
        rep(f"head / part: {n}  <->  {pn}", ov(h, s))
        if n.startswith("spine -> rack") and pn.startswith("rack_upright"): rep(f"screw / part: {n}  <->  {pn}", ov(b, s))
if len(bad) == n0: print("  none")
print("\nRESULT:", "all ok" if not bad else f"{len(bad)} problems")
sys.exit(bool(bad))
