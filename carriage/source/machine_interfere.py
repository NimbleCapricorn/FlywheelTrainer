"""Interference: mount parts vs each other and vs the drive."""
import itertools, machine_head as M
items = [(n, s, g) for n, s, c, g in M.parts if g in ("hanger", "cartridge", "swivel", "head", "drive", "rope")]
for (n1, s1, g1), (n2, s2, g2) in itertools.combinations(items, 2):
    if g1 == g2 == "drive" or "rope" in (g1, g2) and not ({g1, g2} & {"hanger", "cartridge", "head", "swivel"}): continue
    if g1 == "drive" and g2 == "drive": continue
    b1, b2 = s1.BoundingBox(), s2.BoundingBox()
    if b1.xmax < b2.xmin or b2.xmax < b1.xmin or b1.ymax < b2.ymin or b2.ymax < b1.ymin or b1.zmax < b2.zmin or b2.zmax < b1.zmin: continue
    v = s1.intersect(s2).Volume()
    if v > 1.0: print(f"{v:9.1f} mm3  {n1}  <->  {n2}")
print("done")
