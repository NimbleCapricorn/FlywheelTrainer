"""Fabrication drawings for the yo-yo module, generated from the part definitions in yoyo.py.
Run:  python3 drawings.py  -> ../drawings/yoyo_drawings.pdf (+ one PNG per sheet for quick viewing)."""
import os, io, contextlib, math, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    import yoyo as Y
import matplotlib
import numpy as np
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, Polygon, Rectangle

OUT = os.path.join(os.environ.get("YOYO_OUT", os.path.join(HERE, "..")), "drawings")
os.makedirs(OUT, exist_ok=True)
REV = "B (2026-12-17)" + (" + 180-deg exit (2026-12-19), frame holes 2026-12-21" if Y.ARC else "")
GEN = ("Dimensions in mm." if title == "strap" else "General tolerances ISO 2768-mK. Dimensions in mm. Break sharp edges 0.3. The STEP file is the master for anything not dimensioned.")

def sheet(title, material, qty, notes):
    fig = plt.figure(figsize=(16.54, 11.69))            # A3 landscape
    ax = fig.add_axes([0.04, 0.30, 0.92, 0.66]); ax.set_aspect("equal"); ax.axis("off")
    tb = fig.add_axes([0.04, 0.02, 0.92, 0.26]); tb.axis("off")
    tb.add_patch(Rectangle((0, 0), 1, 1, fill=False, lw=1.2, transform=tb.transAxes))
    tb.text(0.01, 0.88, f"{title}", fontsize=16, weight="bold", transform=tb.transAxes)
    rev = "C (2026-12-24, 77 inside, rear bar 14 mm further back)" if title.startswith("rack bracket") else "A (2026-12-28)" if title == "strap" else "C (2026-12-28, keys and strap anchor)" if title in ("disc hub", "strap reel", "fixed friction flange", "pressure plate", "pressure plate key") else REV
    tb.text(0.01, 0.76, f"Material: {material}    Qty per machine: {qty}    Rev {rev}    Yo-yo flywheel module (FlywheelTrainer/yoyo)",
            fontsize=10, transform=tb.transAxes)
    import textwrap
    lines = [(k, ln) for n in list(notes) + [GEN] for k, ln in enumerate(textwrap.wrap(n, 210) or [""])]
    y, step = 0.64, min(0.052, 0.61/max(len(lines), 1))       # shrink the line pitch so long note lists stay inside the box
    for k, ln in lines:
        tb.text(0.01, y, ("- " if k == 0 else "  ") + ln, fontsize=8 if step >= 0.04 else 7.2, transform=tb.transAxes); y -= step
    return fig, ax

def hdim(ax, x0, x1, y, txt, off=0):
    ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", lw=0.7))
    ax.text((x0 + x1)/2, y + off, txt, ha="center", va="bottom", fontsize=7.5)

def turned_sheet(name, d):
    segs, bores = d["segments"], d["bores"]
    segnotes = [f"Section {i + 1} (Ø{dia:g} {tol} x {L:g}): {note}" for i, (L, dia, tol, note) in enumerate(segs)]
    fig, ax = sheet(name.replace("_", " "), d["material"], d["qty"], list(d["features"]) + segnotes)
    z = 0.0; prof = []
    for (L, dia, tol, note) in segs:
        prof += [(z, dia/2), (z + L, dia/2)]; z += L
    Ltot = z; dmax = max(s[1] for s in segs)
    up = [(0, 0)] + prof + [(Ltot, 0)]
    ax.add_patch(Polygon(up, closed=True, fill=True, fc="#dde3ea", ec="k", lw=1.0))
    ax.add_patch(Polygon([(px, -py) for px, py in up], closed=True, fill=True, fc="#dde3ea", ec="k", lw=1.0))
    ax.plot([-8, Ltot + 8], [0, 0], "k-.", lw=0.6)
    for (z0, L, dia, tol) in bores:
        ax.add_patch(Rectangle((z0, -dia/2), L, dia, fill=True, fc="white", ec="k", lw=0.8, ls="--"))
        if len(bores) == 1: ax.text(z0 + L/2, 0, f"bore Ø{dia:g} {tol}", ha="center", va="center", fontsize=7.5, color="b")
    if len(bores) > 1:                                              # several short bores: number them and list them beside the part
        for k, (z0, L, dia, tol) in enumerate(bores):
            ax.text(z0 + L/2, 0, f"B{k + 1}", ha="center", va="center", fontsize=6.5, color="b", bbox=dict(fc="white", ec="none", pad=0.4))
            ax.text(Ltot + 18, 24 - k*8, f"B{k + 1}: Ø{dia:g} {tol}, from {z0:g} to {z0 + L:g}", fontsize=8.5, color="b", va="center")
    if name == "strap_reel":                                        # section through the strap gap: dowel and groove
        ra, rg = Y.P["anchor_r"], Y.P["anchor_groove_d"]/2; cx = Ltot + 95
        ax.add_patch(Circle((cx, 0), dmax/2, fc="#dde3ea", ec="k", lw=1.0)); ax.add_patch(Circle((cx, 0), Y.P["core_d"]/2, fc="#aab6c3", ec="k", lw=1.0))
        ax.add_patch(Circle((cx, ra), rg, fc="#dde3ea", ec="r", lw=0.9)); ax.add_patch(Circle((cx, ra), 3, fc="white", ec="k", lw=0.9))
        ax.add_patch(Circle((cx, 0), Y.BU["D"]/2, fc="white", ec="k", lw=1.0))
        ax.plot([cx - 48, cx + 48], [0, 0], "k-.", lw=0.5); ax.plot([cx, cx], [-48, 48], "k-.", lw=0.5)
        ax.annotate("", (cx - 10, 0), (cx - 10, ra), arrowprops=dict(arrowstyle="<->", lw=0.7)); ax.text(cx - 11, 8, f"{ra:g}", ha="right", fontsize=8.5)
        ax.annotate(f"Ø6 H7 through both flanges\nØ{2*rg:g} groove in the core only", (cx + 4, ra + 1), (cx + 48, ra + 18), fontsize=8.5, color="r", arrowprops=dict(arrowstyle="->", color="r"))
        ax.text(cx, -dmax/2 - 8, "SECTION THROUGH THE STRAP GAP", ha="center", fontsize=9, weight="bold")
    z = 0.0
    for (L, dia, tol, note) in segs:                                # threads: thin dashed minor-diameter lines
        if tol.startswith("M"):
            rm = dia/2 - 0.92
            for sg in (1, -1): ax.plot([z, z + L], [sg*rm, sg*rm], "k--", lw=0.5)
        z += L
    # chain dimensions underneath, diameters above
    z = 0.0; ybase = -dmax/2 - 14
    for i, (L, dia, tol, note) in enumerate(segs):
        hdim(ax, z, z + L, ybase - (i % 2)*9, f"{L:g}")
        ax.text(z + L/2, dia/2 + 3 + (i % 2)*9, f"({i + 1}) Ø{dia:g} {tol}".strip(), ha="center", va="bottom", fontsize=8, weight="bold")
        z += L
    hdim(ax, 0, Ltot, ybase - 26, f"overall {Ltot:g}")
    # keyways: red outline in the profile with a short tag INSIDE the shaft (no text above the profile, where the
    # section labels are), then their own red dimension rows from the datum below the overall length, and a table.
    kws = d.get("keyways", [])
    ylo = ybase - 26
    for k, (tag, z0, z1, w, depth, fit, use) in enumerate(kws):
        r = dmax/2
        ax.add_patch(Rectangle((z0, r - depth), z1 - z0, depth, fill=True, fc="white", ec="r", lw=0.9))
        ax.text((z0 + z1)/2, r - depth - 1.0, tag, ha="center", va="top", fontsize=7.5, color="r", weight="bold")
        yk = ylo - 11 - k*9
        ax.plot([z0, z0], [-r, yk - 1], "r:", lw=0.5); ax.plot([z1, z1], [-r, yk - 1], "r:", lw=0.5)
        ax.annotate("", (0, yk), (z0, yk), arrowprops=dict(arrowstyle="<->", lw=0.6, color="r"))
        if z0 >= 12: ax.text(z0/2, yk + 0.5, f"{z0:g}", ha="center", va="bottom", fontsize=7, color="r")
        else: ax.text(-2, yk, f"{z0:g}", ha="right", va="center", fontsize=7, color="r")
        ax.annotate("", (z0, yk), (z1, yk), arrowprops=dict(arrowstyle="<->", lw=0.6, color="r"))
        ax.text(z1 + 2, yk - 1.2, f"{tag}: {z1 - z0:g} long", ha="left", va="bottom", fontsize=7, color="r")
    if kws:
        ylo = ylo - 11 - len(kws)*9
        ax.text(0, ylo - 4, "Keyways (DIN 6885, all on the same side, in line; positions from the datum = outboard end face):",
                fontsize=8, weight="bold", va="top")
        for k, (tag, z0, z1, w, depth, fit, use) in enumerate(kws):
            ax.text(0, ylo - 11 - k*6.5, f"{tag}:  {w:g} {fit} wide x {depth:g} deep (t1), round ends R{w/2:g} (end-milled),  from {z0:g} to {z1:g} ({z1 - z0:g} long).  {use}",
                    fontsize=7.5, color="r", va="top")
        ylo = ylo - 11 - len(kws)*6.5
    ax.set_xlim(-15, Ltot + (210 if name == "strap_reel" else 75 if len(bores) > 1 else 15)); ax.set_ylim(min(-dmax/2 - 50, ylo - 6), dmax/2 + 30)
    return fig

from drawings_shift import shifted

def flat_sheet(name, d):
    d = shifted(d)
    fig, ax = sheet(name.replace("_", " "), f"{d['material']}, t = {d['t']:g}", d["qty"],
                    ([d["notes"]] if d["notes"] else []) + ["Cut file: dxf/" + f"{name}_t{d['t']:g}_{Y.matcode(d['material'])}.dxf (1:1, mm)"])
    o = d["outline"]
    if o[0] == "rect":
        _, u0, u1, v0, v1 = o; ax.add_patch(Rectangle((u0, v0), u1 - u0, v1 - v0, fill=True, fc="#e8edf2", ec="k", lw=1.1))
        bb = (u0, u1, v0, v1)
        hdim(ax, u0, u1, v0 - 18, f"{u1 - u0:g}")
        ax.annotate("", (u1 + 15, v0), (u1 + 15, v1), arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.text(u1 + 18, (v0 + v1)/2, f"{v1 - v0:g}", rotation=90, va="center", fontsize=7.5)
        ax.text(u0, v0 - 32, "datum (0, 0) = lower-left corner as drawn (same as the DXF)", fontsize=7)
    elif o[0] == "circle":
        ax.add_patch(Circle((0, 0), o[1], fill=True, fc="#e8edf2", ec="k", lw=1.1)); bb = (-o[1], o[1], -o[1], o[1])
        ax.text(0, -o[1] - 14, f"Ø{2*o[1]:g}", ha="center", fontsize=8.5, weight="bold")
    else:
        ax.add_patch(Polygon(o[1], closed=True, fill=True, fc="#e8edf2", ec="k", lw=1.1))
        us = [p[0] for p in o[1]]; vs = [p[1] for p in o[1]]; bb = (min(us), max(us), min(vs), max(vs))
        for (pu, pv) in o[1]:
            ax.text(pu, pv, f"({pu:g},{pv:g})", fontsize=6.5, color="#555")
    for c in d["cutouts"]:
        if c[0] == "rect":
            _, a0, a1, b0, b1 = c; ax.add_patch(Rectangle((a0, b0), a1 - a0, b1 - b0, fill=True, fc="white", ec="k", lw=0.9))
            ax.text((a0 + a1)/2, (b0 + b1)/2, f"slot {a1 - a0:g} x {b1 - b0:g}", ha="center", va="center", fontsize=7)
        elif c[0] == "keyhole":
            import drawings_shift as _ds
            ax.add_patch(Polygon(_ds.keyhole_pts(*c[1:]), closed=True, fill=True, fc="white", ec="k", lw=0.9))
            ax.text(c[1], c[2], f"Ø{2*c[3]:g} cut,\nream Ø25", ha="center", va="center", fontsize=6.5)
            ax.text(c[1] + c[4]/2 + 2, c[2] + c[5] - 1, f"notch {c[4]:g} wide,\ntop {c[5]:g} from centre", fontsize=6.5)
        else:
            ax.add_patch(Circle((c[1], c[2]), c[3], fill=True, fc="white", ec="k", lw=0.9))
            ax.text(c[1], c[2], f"Ø{2*c[3]:g}", ha="center", va="center", fontsize=7.5)
    rows = []
    for i, (hu, hv, hd, lab) in enumerate(d["holes"]):
        ax.add_patch(Circle((hu, hv), hd/2, fill=True, fc="white", ec="k", lw=0.7))
        ax.text(hu + hd/2 + 1, hv + hd/2 + 1, str(i + 1), fontsize=6.5, color="b")
        rows.append(f"H{i + 1}: ({hu:.1f}, {hv:.1f})  Ø{hd:g}  {lab}")
    for j, (hu, hv, du, dv, hd, depth, lab) in enumerate(d["edge_holes"]):
        ax.plot([hu, hu + du*depth], [hv, hv + dv*depth], "r--", lw=1.0)
        ax.text(hu + du*(depth + 2), hv + dv*(depth + 2), f"E{j + 1}", fontsize=6.5, color="r")
        rows.append(f"E{j + 1}: edge hole at ({hu:.1f}, {hv:.1f}), direction ({du:g},{dv:g}), {lab}")
    w = bb[1] - bb[0]; h = bb[3] - bb[2]
    tx = bb[1] + 40 + 0.05*w
    ax.text(tx, bb[3], "Holes (centre coordinates):", fontsize=8.5, weight="bold")
    for k, r in enumerate(rows[:46]):
        ax.text(tx, bb[3] - (k + 1)*max(h, 150)/40, r, fontsize=6.8)
    if len(rows) > 46:
        ax.text(tx, bb[3] - 47*max(h, 150)/40, f"... {len(rows) - 46} more in the DXF", fontsize=6.8)
    ax.set_xlim(bb[0] - 30, tx + max(w, 200)*1.25); ax.set_ylim(bb[2] - 45, bb[3] + 25)
    return fig

# ------------------------------------------------------------------ marks (keyways etc.) for the turned drawings
x0 = Y.x_sh_o
Y.TURNED["shaft"]["keyways"] = [
    ("K1", 3.0, 28.0, 8, 4.0, "P9", "Hub seat: hub keyway JS9, key 8x7x22 at the shaft-end side (a 25 would touch the bearing ring)."),
    ("K2", round(Y.x_fix0 + 0.5 - x0, 2), round(Y.x_fix0 + 10.5 - x0, 2), 8, 4.0, "P9", "Fixed friction flange: key 8x7x10, bonded in the flange notch."),
    ("K3", round(Y.x_rf_i + 1 - x0, 2), round(Y.x_th1 - x0, 2), 8, 4.0, "P9",
     "Pressure plate: key 8x7x20 (plate slides on it, notch 8.2); the slot runs on through the M25x1.5 thread for the MB 5 tab."),
]

def key_sheet():
    """The pressure plate's stepped key: a standard key filed down where it runs under the disc springs."""
    L, f, t = Y.P["pp_key_l"], Y.P["pp_key_full"], Y.P["pp_key_tail_h"]
    fig, ax = sheet("pressure plate key", "DIN 6885 A 8 x 7 x 16, C45+C (bought), filed to shape", 1, [
        f"Start from a standard 8 x 7 x 16 round-ended key. File or mill the last {L - f:g} mm down to {t:g} high. Keep the two 8 mm wide flanks untouched.",
        "The low end points at the disc springs and the KM 5 nut. It must sit below the shaft surface: the springs have only 0.2 mm of play per side on the shaft.",
        "The high end sits in the pressure plate's notch. The plate must slide along it by hand. Glue the key into the shaft's keyway only, never to the plate."])
    k = 6.0
    pr = [(0, 0), (L, 0), (L, t), (f, t), (f, 7), (0, 7)]
    ax.add_patch(Polygon([(k*a, k*b) for a, b in pr], closed=True, fc="#dde3ea", ec="k", lw=1.2))
    ax.plot([-10, k*L + 10], [k*4, k*4], "b--", lw=0.8); ax.text(k*L + 12, k*4, "shaft surface (4.0)", color="b", fontsize=8, va="center")
    hdim(ax, 0, k*f, k*7 + 8, f"{f:g}"); hdim(ax, 0, k*L, -12, f"{L:g}"); ax.text(-4, k*3.5, "7", ha="right", va="center", fontsize=9)
    ax.text(k*(f + L)/2, k*t/2, f"{t:g} high", ha="center", va="center", fontsize=9); ax.text(k*L/2, -26, "SIDE VIEW (6 x)", ha="center", fontsize=9, weight="bold")
    y0 = -90.0
    ax.add_patch(Rectangle((k*4, y0), k*(L - 8), k*8, fc="#dde3ea", ec="none")); th = np.linspace(np.pi/2, 1.5*np.pi, 40)
    out = [(k*(4 + 4*np.cos(q)), y0 + k*(4 + 4*np.sin(q))) for q in th] + [(k*(L - 4 - 4*np.cos(q)), y0 + k*(4 + 4*np.sin(q))) for q in th[::-1]]
    ax.add_patch(Polygon(out, closed=True, fc="#dde3ea", ec="k", lw=1.2)); ax.plot([k*f]*2, [y0, y0 + k*8], "k-", lw=0.8)
    ax.text(k*L + 6, y0 + k*4, "8 wide, ends R4", va="center", fontsize=9); ax.text(k*L/2, y0 - 14, "TOP VIEW (6 x)", ha="center", fontsize=9, weight="bold")
    ax.set_xlim(-60, 220); ax.set_ylim(y0 - 25, 65)
    return fig

def strap_sheet():
    """Sewing sheet for the strap: two plain loops, no daisy chain (its pockets are weaker than the slip cap)."""
    fig, ax = sheet("strap", "Dyneema webbing 20 x 1.1, 12.8 kN break (extremtextil 71975, SK75)", 1, [
        "Loop A goes around a 6 mm steel pin inside a 23 mm wide reel: bare webbing only, no sleeve or padding. Finished width at most 21 mm, including thread and edges.",
        "Loop B takes an 8-12 mm steel connector. A thin protective sleeve is welcome.",
        "Stitching: load-bearing box-X or bar-tack pattern of the shop's choice for thin Dyneema, polyester or Dyneema thread. Please state the pattern and the thread.",
        "Lap A at most 80 long and 4 thick, because it is wound onto a 34 mm core. No knots, no twist: both loops lie in the same plane as the webbing.",
        "SAMPLE: one short strap with the same loops A and B, 300-400 long. Pull it to break over a 6 mm pin at loop A. Required: at least 7.7 kN. Please report the load and where it broke.",
        "FINISHED STRAP: pull once to 5.4 kN (550 kg), hold 1 min, over a 6 mm pin at loop A. No broken stitches or slip allowed.",
        "Length L (pin centre to the inside end of loop B) is given with the order. Tolerance +-10. Not climbing or fall-arrest equipment. Not to scale."])
    y = 40.0
    for a, b in ((34, 82), (218, 262)): ax.add_patch(Rectangle((a, y - 2.4), b - a, 4.8, fc="#9fb0c2", ec="k", lw=0.8))
    ax.plot([82, 218], [y, y], "k-", lw=2.4)
    for xa, xb, h in ((14, 34, 6.5), (300, 262, 9)):
        q = np.linspace(0, np.pi, 40); L = xb - xa
        for sg in (1, -1): ax.plot(xa + L*(1 - np.cos(q))/2, y + sg*h*np.sin(q)**0.6, "k-", lw=2.4)
    ax.add_patch(Circle((21, y), 4.2, fc="#c0392b", ec="k", lw=0.8)); ax.text(21, y + 15, "6 mm pin", ha="center", fontsize=9, color="#c0392b")
    for a, t in ((24, "LOOP A: 15 inside, laid flat"), (281, "LOOP B: 50 inside, laid flat")): ax.text(a, y + 26, t, ha="center", fontsize=9.5, weight="bold")
    ax.text(58, y + 7, "lap A, max. 80", ha="center", fontsize=9); ax.text(240, y + 7, "lap B", ha="center", fontsize=9)
    hdim(ax, 21, 300, y - 24, "L"); ax.text(160, y - 40, "SIDE VIEW", ha="center", fontsize=9, weight="bold")
    yt = -45.0
    ax.add_patch(Rectangle((14, yt - 10), 286, 20, fc="#dde3ea", ec="k", lw=1.2))
    for a, b in ((34, 82), (218, 262)):
        ax.add_patch(Rectangle((a + 3, yt - 7), b - a - 6, 14, fill=False, ec="b", lw=1.0, ls="--")); ax.plot([a + 3, b - 3], [yt - 7, yt + 7], "b--", lw=1.0); ax.plot([a + 3, b - 3], [yt + 7, yt - 7], "b--", lw=1.0)
    ax.text(150, yt, "20 wide", ha="center", va="center", fontsize=9); ax.text(160, yt - 22, "TOP VIEW (stitch pattern is an example)", ha="center", fontsize=9, weight="bold")
    ax.set_xlim(-30, 340); ax.set_ylim(yt - 32, y + 40)
    return fig

def bracket_sheet():
    """Weldment drawing of the rack bracket: front view, side view, top section with the weld."""
    R = Y.RB; h = R.Z1 - R.Z0; fw = R.FRONT_W; dy = R.Y_REAR - R.Y_FRONT
    fig, ax = sheet("rack bracket weldment", "S355J2 (front plate 10, side plates 8)", 1, [
        "Weld both long joints full length (330) FROM OUTSIDE: single-bevel full-penetration weld (HV 8, 45 deg bevel on the side plate) plus an a3 fillet on top. EN ISO 5817 level C or better.",
        "NO weld or root bead standing more than 0.5 inside the U: the upright sits in that corner. Grind the root if needed.",
        "Inside width 77.0 +0.5/0 AFTER welding, over the full height (bare or painted). Clamp the plates on a 77 mm spacer and hold the 26 mm holes in line with two 25 mm bars while tacking and welding.",
        "Check: two 25 mm bars must slide through both side plates together. Pin holes 200.0 +-0.2 apart. Front face flat within 0.5. Then tap the 4 x M10.",
        "Cut parts: dxf/rack_bracket_front and rack_bracket_side (2 x). Rear bar is separate, bolted with 4 x M8 x 25. Paint or zinc after tapping; mask the M10 threads.",
        "Chamfer the INNER rear edges of both side plates 2 x 45 deg, full height, no burrs. The bracket slides onto a painted upright with these edges first. The customer fits a 0.5 mm liner to the inner side faces.",
        "Fits an upright of 75 x 75 over the paint with 25.5 holes on 50 mm pitch in its SIDE faces."])
    # front view (seen from the user), side view, top section
    x0 = 0.0
    ax.add_patch(Rectangle((x0, 0), fw, h, fc="#e8edf2", ec="k", lw=1.1))
    for sx in (-1, 1):
        for xx in (R.XI, R.XO): ax.plot([x0 + fw/2 + sx*xx]*2, [0, h], "k--", lw=0.5)
    for x, z in R.BOLTS:
        ax.add_patch(Circle((x0 + fw/2 + x, z - R.Z0), 5, fc="white", ec="k", lw=0.8))
    ax.text(x0 + fw/2, h - 34, "4 x M10", ha="center", fontsize=7.5); hdim(ax, x0, x0 + fw, -16, f"{fw:g}"); hdim(ax, x0 + fw/2 - 28, x0 + fw/2 + 28, h + 8, "56")
    ax.text(x0 + fw/2, -36, "FRONT", ha="center", fontsize=9, weight="bold")
    for z, t in ((R.BOLTS[2][1], "135"), (R.BOLTS[0][1], "310")): ax.text(x0 - 4, z - R.Z0, t, ha="right", va="center", fontsize=7.5)
    x1 = fw + 90
    ax.add_patch(Rectangle((x1, 0), R.T_FRONT, h, fc="#cfd8e2", ec="k", lw=1.1)); ax.add_patch(Rectangle((x1 + R.T_FRONT, 0), dy, h, fc="#e8edf2", ec="k", lw=1.1))
    px = x1 + R.T_FRONT - R.Y_FRONT
    for z in R.PIN_Z:
        ax.add_patch(Circle((px, z - R.Z0), R.PIN_BORE/2, fc="white", ec="k", lw=0.9)); ax.text(px + 16, z - R.Z0 - 14, "Ø26", fontsize=7.5)
        ax.text(x1 - 4, z - R.Z0, f"{z - R.Z0:g}", ha="right", va="center", fontsize=7.5)
    for dz in (-R.BAR_BOLT_DZ, R.BAR_BOLT_DZ): ax.add_patch(Circle((x1 + R.T_FRONT + R.BAR_Y0 + R.BAR_T/2 - R.Y_FRONT, R.BAR_Z + dz - R.Z0), 4.5, fc="white", ec="k", lw=0.8))
    ax.text(x1 + R.T_FRONT + dy + 5, R.BAR_Z - R.Z0, f"2 x Ø9 at\nz {R.BAR_Z - R.BAR_BOLT_DZ - R.Z0:g} / {R.BAR_Z + R.BAR_BOLT_DZ - R.Z0:g}", fontsize=7.5, va="center")
    ax.annotate("", (px, R.PIN_Z[0] - R.Z0), (px, R.PIN_Z[1] - R.Z0), arrowprops=dict(arrowstyle="<->", lw=0.8)); ax.text(px + 3, 175, "200.0 ±0.2", fontsize=8.5, weight="bold", rotation=90, va="center")
    hdim(ax, x1, px, h + 8, f"{px - x1:g}"); hdim(ax, x1, x1 + R.T_FRONT + dy, -16, f"{R.T_FRONT + dy:g}"); ax.text(x1 + 55, -36, "SIDE", ha="center", fontsize=9, weight="bold")
    ax.annotate("", (x1 + R.T_FRONT + dy + 45, 0), (x1 + R.T_FRONT + dy + 45, h), arrowprops=dict(arrowstyle="<->", lw=0.7)); ax.text(x1 + R.T_FRONT + dy + 48, h/2, f"{h:g}", rotation=90, va="center", fontsize=7.5)
    k = 1.8; cx, cy = x1 + 400, 60.0                       # section, 1.8 x, user side at the bottom
    P_ = lambda x, y: (cx + k*x, cy + k*(y - R.Y_FRONT + R.T_FRONT))
    def rect(xa, xb, ya, yb, **kw): ax.add_patch(Rectangle(P_(xa, ya), k*(xb - xa), k*(yb - ya), **kw))
    rect(-37.5, 37.5, -37.5, 37.5, fc="none", ec="#888", lw=0.9, ls="--"); ax.text(*P_(0, 0), "upright 75 x 75\n(over paint)", ha="center", va="center", fontsize=8, color="#666")
    rect(-fw/2, fw/2, R.Y_FRONT - R.T_FRONT, R.Y_FRONT, fc="#cfd8e2", ec="k", lw=1.1)
    for sx in (-1, 1):
        a, b = sorted((sx*R.XI, sx*R.XO)); rect(a, b, R.Y_FRONT, R.Y_REAR, fc="#e8edf2", ec="k", lw=1.1)
        o = sx*R.XO; ax.add_patch(Polygon([P_(sx*R.XI, R.Y_FRONT), P_(o + sx*4.2, R.Y_FRONT), P_(o, R.Y_FRONT + 10)], closed=True, fc="#c0392b", ec="#c0392b"))
    rect(-R.BAR_L/2, R.BAR_L/2, R.BAR_Y0, R.BAR_Y0 + R.BAR_T, fc="#dfe6d8", ec="k", lw=0.9); ax.text(*P_(0, R.BAR_Y0 + R.BAR_T/2), "rear bar (bolted)", ha="center", va="center", fontsize=7.5)
    for ya, yb, w2 in ((37.5, 40.5, 10.5), (40.5, 47.5, 6.4), (50.9, R.BAR_Y0, 6.0), (R.Y_REAR - 4, 37.5 + R.SCREW_L, 6.0)): rect(-w2, w2, ya, yb, fc="#444", ec="k", lw=0.6)
    ax.annotate("M12 screw with\nswivel pad Ø21\n(not supplied)", P_(10.5, 39), P_(R.XO + 22, 34), fontsize=7.5, arrowprops=dict(arrowstyle="->", lw=0.7))
    ax.annotate("inner edges\n2 x 45°", P_(R.XI + 1, R.Y_REAR - 1), P_(R.XO + 22, R.Y_REAR - 6), fontsize=8, color="#c0392b", arrowprops=dict(arrowstyle="->", color="#c0392b"))
    hdim(ax, P_(-R.XI, 0)[0], P_(R.XI, 0)[0], P_(0, R.Y_REAR)[1] + 50, "77.0 +0.5/0 after welding")
    ax.annotate("HV 8 full penetration + a3,\nfrom outside, 330 long, both sides", P_(R.XO + 3, R.Y_FRONT + 3), P_(R.XO + 22, R.Y_FRONT + 26), fontsize=8, color="#c0392b", arrowprops=dict(arrowstyle="->", color="#c0392b"))
    ax.text(*P_(0, R.Y_FRONT - R.T_FRONT - 12), "SECTION FROM ABOVE (1.8 x)", ha="center", fontsize=9, weight="bold")
    ax.set_xlim(-40, cx + 260); ax.set_ylim(-50, h + 30)
    return fig

def assembly_sheet(pdf):
    fig = plt.figure(figsize=(16.54, 11.69))
    fig.text(0.04, 0.95, "Yo-yo flywheel module: fabrication drawings, rev " + REV, fontsize=18, weight="bold")
    imgs = ["01_iso_user_side.png", "03_section.png", "02_iso_open.png", "06_retrofit.png"]
    rd = os.path.join(HERE, "..", "renders")
    for i, im in enumerate(imgs):
        p = os.path.join(rd, im)
        if os.path.exists(p):
            a = fig.add_axes([0.03 + (i % 2)*0.48, 0.48 - (i // 2)*0.44, 0.46, 0.44]); a.imshow(plt.imread(p)); a.axis("off")
    fig.text(0.04, 0.02, "Index: this sheet, turned parts (" + ", ".join(Y.TURNED) + "), then flat parts (" + ", ".join(Y.FLAT) + "). "
             "BOM and assembly sequence: BOM.md / ASSEMBLY.md.", fontsize=8, wrap=True)
    pdf.savefig(fig); plt.close(fig)

def save_one(f, stem):
    """one sheet -> PNG preview + its own PDF (drawings/pdf/), so a single part can be sent to a shop on its own"""
    f.savefig(os.path.join(OUT, f"{stem}.png"), dpi=70)
    f.savefig(os.path.join(OUT, "pdf", f"{stem}.pdf"), metadata={"CreationDate": None, "ModDate": None})

if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "pdf"), exist_ok=True)
    with PdfPages(os.path.join(OUT, "yoyo_drawings.pdf")) as pdf:
        assembly_sheet(pdf)
        for nm, d in Y.TURNED.items():
            f = turned_sheet(nm, d); pdf.savefig(f); save_one(f, f"T_{nm}"); plt.close(f)
        for nm, d in Y.FLAT.items():
            f = flat_sheet(nm, d); pdf.savefig(f); save_one(f, f"F_{nm}"); plt.close(f)
        f = key_sheet(); pdf.savefig(f); save_one(f, "K_pressure_plate_key"); plt.close(f)
        f = bracket_sheet(); pdf.savefig(f); save_one(f, "W_rack_bracket_weldment"); plt.close(f)
        f = strap_sheet(); pdf.savefig(f); save_one(f, "S_strap_sewing"); plt.close(f)
    print("wrote", os.path.join(OUT, "yoyo_drawings.pdf"), len(Y.TURNED) + len(Y.FLAT) + 4, "sheets, plus one PDF per part in drawings/pdf/")
