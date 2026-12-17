"""Datum shift for flat parts (shared by yoyo.py DXF export and drawings.py)."""
def shifted(d):
    """copy of a FLAT part with the lower-left of its outline at (0, 0) (circles stay centred)"""
    o = d["outline"]
    if o[0] == "rect": du, dv = o[1], o[3]
    elif o[0] == "poly": du, dv = min(p[0] for p in o[1]), min(p[1] for p in o[1])
    else: du, dv = 0.0, 0.0
    e = dict(d)
    if o[0] == "rect": e["outline"] = ("rect", 0.0, o[2] - o[1], 0.0, o[4] - o[3])
    elif o[0] == "poly": e["outline"] = ("poly", [(p[0] - du, p[1] - dv) for p in o[1]])
    e["cutouts"] = [(c[0], c[1] - du, c[2] - du, c[3] - dv, c[4] - dv) if c[0] == "rect" else
                    (c[0], c[1] - du, c[2] - dv) + tuple(c[3:]) for c in d["cutouts"]]
    e["holes"] = [(hu - du, hv - dv, hd, lab) for (hu, hv, hd, lab) in d["holes"]]
    e["edge_holes"] = [(hu - du, hv - dv, a, b, hd, dp, lab) for (hu, hv, a, b, hd, dp, lab) in d["edge_holes"]]
    return e


def keyhole_pts(cu, cv, r, w, top, n=120):
    """single closed contour: bore of radius r with a key notch of width w up to v = cv + top (for laser CAM)"""
    import math
    a0 = math.asin((w/2)/r)                      # notch meets the circle at +-w/2
    pts = [(cu + w/2, cv + top), (cu - w/2, cv + top), (cu - w/2, cv + r*math.cos(a0))]
    for k in range(n + 1):                       # arc from the notch's left edge, round the bottom, to its right edge
        t = math.pi/2 + a0 + (2*math.pi - 2*a0)*k/n
        pts.append((cu + r*math.cos(t), cv + r*math.sin(t)))
    return pts
