"""E-stop chain checks (2026-12-13): loop electrical budget + clearances/overlaps of the new parts.
Run: python3 estop_checks.py"""
# ---- electrical (inputs are stated assumptions; see README "E-stop chain")
V12 = 12.0
I_K1 = 0.060         # A, force-guided relay coil ~0.7 W at 12 V (ASSUMED; check the K1 you buy)
I_opto = 0.010       # A, ch2 opto input with series resistor (design value)
R_core = 0.036       # ohm/m, 0.5 mm^2 copper (ASSUMED cordset cross-section; 0.25 mm^2 would double it)
L_pend, L_link = 5.0, 5.0   # m, pendant cordset and link cable (ASSUMED)
P_coil_lo, P_coil_hi = 7.0, 13.0   # W, Albright SW80 continuous coil range (SW80P data sheet)
C_bus_assumed = 2000e-6            # F, ODrive Pro + Regen Clamp bus capacitance ASSUMED (not published in the datasheet we read)
R_pre, V_bus = 22.0, 48.0
out = {}
# worst loop: own pendant (out+back) + link out + partner pendant (out+back) + link back
L_loop = 2*L_pend + 2*L_link + 2*L_pend
out["ch1 loop length, m"] = L_loop
out["ch1 loop drop at K1 coil current, V"] = I_K1*R_core*L_loop
out["ch2 loop drop, V"] = I_opto*R_core*L_loop
out["KM1 coil current 12 V, A (lo..hi)"] = f"{P_coil_lo/V12:.2f}..{P_coil_hi/V12:.2f}"
out["  -> through K1 NO + Q1 only; NOT through the loop/M12 pins"] = ""
out["precharge peak current, A"] = V_bus/R_pre
out["precharge peak power in R, W"] = V_bus**2/R_pre
tau = R_pre*C_bus_assumed
out["precharge tau (assumed C), ms"] = tau*1e3
out["time to 90 % (2.3 tau), ms"] = 2.3*tau*1e3
out["energy into R per precharge, J (= C V^2 / 2)"] = 0.5*C_bus_assumed*V_bus**2
for k, v in out.items():
    print(f"{k:55s} {v if isinstance(v, str) else round(v, 3)}")

# ---- geometry
import assembly as A
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
def mind(a, b):
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped); d.Perform(); return d.Value()
names = {n: (s, g) for n, s, _, g in A.parts}
new = [n for n, (s, g) in names.items() if g in ("estop", "estop_plugs") or n.startswith(("K1_", "KM1", "K2_", "R_pre", "PRINT lv"))]
mates = {("M12_12-pin_A-coded_receptacle_PG9 (link)", "M12_12-pin_SHORTING_PLUG"), ("M12_8-pin_A-coded_receptacle_PG9 (pendant)", "M12_8-pin_plug"),
         ("M8_3-pin_receptacle", "M8_3-pin_plug")}
def is_mate(a, b):
    return any((a.startswith(x) and b.startswith(y)) or (b.startswith(x) and a.startswith(y)) for x, y in mates) or {a, b} <= {"KM1_DC_contactor_48V_SW80C-class (12 V coil, aux contact) ENVELOPE", "KM1_M8_studs"}
print("\nOverlaps > 1 mm^3 involving the new parts (mating plug/receptacle pairs excluded):")
hit, seen = False, set()
for m in new:
    for n, (s, g) in names.items():
        if n == m or (n, m) in seen or is_mate(m, n): continue
        seen.add((m, n))
        v = names[m][0].intersect(s).Volume()
        if abs(v) > 1: print(f"  {v:8.1f}  {m}  x  {n}"); hit = True
if not hit: print("  none")
print("\nMin clearance from KM1 / precharge to moving parts and the rope (mm):")
moving = [n for n, (s, g) in names.items() if g in ("drive", "levelwind", "loadcell", "rope", "exit")]
for m in [n for n in new if n.startswith(("KM1", "K2_", "R_pre"))]:
    d, t = min((mind(names[m][0], names[t][0]), t) for t in moving)
    print(f"  {d:7.1f}  {m[:45]}  <-  {t}")
print("\nMin clearance from KM1 to plate L (inner face of the 82 mm gap) and the brake resistor (mm):")
for t in ("side_plate_L (12 mm 6082-T6, line-bored with R)", "brake_resistor_Arcol_HS300_2R (on L plate = heatsink)"):
    print(f"  {mind(names['KM1_DC_contactor_48V_SW80C-class (12 V coil, aux contact) ENVELOPE'][0], names[t][0]):7.1f}  {t}")
