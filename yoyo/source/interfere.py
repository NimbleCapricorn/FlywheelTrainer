"""Pairwise overlap check for the yo-yo module (and the later motor stage). Writes ../interference_output.txt"""
import os, io, contextlib, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    import yoyo as Y
items = [(n, s) for n, s, c, g in Y.parts if g not in ("rack",)]
lines = []
for (n1, s1), (n2, s2) in itertools.combinations(items, 2):
    b1, b2 = s1.BoundingBox(), s2.BoundingBox()
    if b1.xmax < b2.xmin or b2.xmax < b1.xmin or b1.ymax < b2.ymin or b2.ymax < b1.ymin or b1.zmax < b2.zmin or b2.zmax < b1.zmin:
        continue
    v = s1.intersect(s2).Volume()
    if v > 1.0:
        lines.append(f"{v:10.0f} mm3  {n1[:55]}  <->  {n2[:55]}")
txt = "Overlaps > 1 mm3 (rack reference excluded):\n" + ("\n".join(lines) if lines else "none") + "\n"
open(os.path.join(os.environ.get("YOYO_OUT", os.path.join(HERE, "..")), "interference_output.txt"), "w").write(txt); print(txt)
