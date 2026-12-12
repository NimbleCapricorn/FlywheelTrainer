"""Pairwise interference check: carriage vs receiver, and carriage vs drive at its lowest stop."""
import itertools, carriage as A
want = {"receiver", "carriage", "drive", "drive_change"}
items = [(n, s, g) for n, s, c, g in A.parts if g in want]
for (n1, s1, g1), (n2, s2, g2) in itertools.combinations(items, 2):
    if g1 in ("drive", "drive_change") and g2 in ("drive", "drive_change"): continue
    v = s1.intersect(s2).Volume()
    if v > 1.0: print(f"{v:9.1f} mm3  {n1}  <->  {n2}")
print("done")
