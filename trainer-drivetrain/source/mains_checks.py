"""Mains-entry checks (2026-12-12): electrical sizing from datasheets + geometric clearances in the assembly.
Run: python3 mains_checks.py"""
import math
# ---- electrical (sources in README "Mains inlet")
I_ac_230 = 7.5        # A typ, LRS-600N2 spec "AC CURRENT 12A/115VAC 7.5A/230VAC"
I_inrush = 60.0       # A typ cold start at 230 VAC (same spec)
I_leak_psu = 2.0      # mA max at 240 VAC (same spec)
I_inlet = 10.0        # A, DD11 IEC rating (Schurter DD11 datasheet)
P_pole_max = 1.6      # W per pole, DD11 2-pole fuse holder at 23 C
In = 10.0             # A, chosen fuse T10AH 5x20 (Schurter SPT 0001.2514)
Ud_typ, Ud_max = 0.070, 0.100   # V, SPT 10 A voltage drop typ/max at In
out = {}
out["inlet_load_ratio"] = I_ac_230/I_inlet
out["fuse_load_ratio"] = I_ac_230/In
# fuse resistance ~ Ud/In; dissipation at the PSU's full-load current (cold-resistance approximation, I^2 R)
out["fuse_W_at_7.5A_typ"] = (Ud_typ/In)*I_ac_230**2
out["fuse_W_at_7.5A_max"] = (Ud_max/In)*I_ac_230**2
out["fuse_W_limit_per_pole"] = P_pole_max
out["inrush_over_In"] = I_inrush/In       # SPT pre-arc at 10 In: min 10 ms
out["touch_current_budget_mA (62368-1 limit 3.5)"] = 3.5 - I_leak_psu
for k, v in out.items(): print(f"{k:45s} {v:8.2f}")

# ---- geometry
import assembly as A
names = {n: (s, g) for n, s, _, g in A.parts}
mains = [n for n in names if n.startswith(("mains_box", "IEC_C14", "C13_cordset", "cable_gland", "PE_stud"))]
def dist(a, b):
    return a.distance(b) if hasattr(a, "distance") else None
import cadquery as cq
def mind(sa, sb):
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    d = BRepExtrema_DistShapeShape(sa.wrapped, sb.wrapped); d.Perform(); return d.Value()
targets = [n for n, (s, g) in names.items() if g in ("rope", "exit", "drive", "levelwind", "loadcell", "rack")
           or "cell" in n.lower() or "sheave" in n.lower()]
print("\nMin clearance from the mains entry to moving parts, rope path and rack (mm):")
rows = []
for t in targets:
    d = min(mind(names[m][0], names[t][0]) for m in mains)
    rows.append((d, t))
for d, t in sorted(rows)[:12]: print(f"  {d:7.1f}  {t}")
# carriage proposal: rope drops vertically at X -243, Y -178 below the load-cell sheave (carriage thread)
drop = cq.Edge.makeLine(cq.Vector(-243, -178, -273), cq.Vector(-243, -178, -2000))
d = min(mind(names[m][0], drop) for m in mains)
print(f"  {d:7.1f}  proposed vertical rope drop (carriage concept, X -243 Y -178)")
# interference of the new parts with everything else
print("\nOverlaps > 1 mm^3 involving the mains parts and the LV panel:")
new = mains + ["PRINT lv_connector_panel"]
hit = False
for m in new:
    for n, (s, g) in names.items():
        if n == m or n in new: continue
        try: v = names[m][0].intersect(s).Volume()
        except Exception: v = -1
        if abs(v) > 1: print(f"  {v:8.1f}  {m}  x  {n}"); hit = True
if not hit: print("  none")
