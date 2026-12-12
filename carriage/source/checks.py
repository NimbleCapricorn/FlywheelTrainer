"""Hand checks for the fixed carriage (v2). Run: python3 checks.py  (no CadQuery needed)."""
import math, os
OUTF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "checks_output.txt")
T_PEAK, T_DES = 1310.0, 3900.0            # rope tension: drive peak and design load (drive README)
Rp, ZC, YD = 40.0, 61.0, -178.0            # sheave pitch radius, centre height, rope drop line (from carriage.py)
YS = YD - Rp
z_tab, y_f, y_r = -18.0, -265.0, -150.0    # tab centre height, front/rear tab centres (locked)
C0_6204 = 6.55e3                           # per bearing (SKF 6204-2RSH, drive README source), two per sheave
out = {}

def case(T, w):
    th = math.radians(w)
    d = (-math.sin(th), -math.cos(th))                      # outgoing direction (y, z)
    p = (YS + Rp*math.cos(th), ZC - Rp*math.sin(th))         # exit point
    forces = [((YD, ZC), (0.0, T)), (p, (T*d[0], T*d[1]))]  # incoming rope pulls straight up at the +Y tangent
    Fy = sum(f[1][0] for f in forces); Fz = sum(f[1][1] for f in forces)
    M = sum((pt[0] - y_f)*f[1] - (pt[1] - z_tab)*f[0] for pt, f in forces)
    R_r = -M/(y_r - y_f); R_f = -Fz - R_r                    # lip reactions (negative = lip pushes down = uplift held)
    axle = 2*T*math.sin(th/2)
    return dict(Fy=Fy, Fz=Fz, stop=-Fy, R_front=R_f, R_rear=R_r, axle=axle, SF_6204=2*C0_6204/axle)

for label, T in (("peak", T_PEAK), ("design", T_DES)):
    cs = {w: case(T, w) for w in range(90, 181, 5)}
    out[f"{label}: force into closed end (max, N)"] = round(max(c["stop"] for c in cs.values()))
    out[f"{label}: uplift (min..max, N)"] = (round(min(c["Fz"] for c in cs.values())), round(max(c["Fz"] for c in cs.values())))
    out[f"{label}: front tab lip load (worst, N)"] = round(max(abs(c["R_front"]) for c in cs.values()))
    out[f"{label}: rear tab lip load (worst, N)"] = round(max(abs(c["R_rear"]) for c in cs.values()))
    out[f"{label}: sheave bearing SF (2x 6204, worst wrap 180)"] = round(min(c["SF_6204"] for c in cs.values()), 2)
    worst_tab = max(max(abs(c["R_front"]), abs(c["R_rear"])) for c in cs.values())
    M = worst_tab/2*10.0                                     # per lip, 10 mm lever to the wall
    out[f"{label}: lip bending (10 thk x 50 long, MPa)"] = round(6*M/(50*10**2), 1)
    out[f"{label}: force on index pin in plane (N)"] = 0
out["design: axle D20 double shear (MPa)"] = round(2*T_DES/(2*math.pi*20**2/4), 1)
dm = (20 + 47)/2
for mu in (0.0015, 0.005):
    out[f"sheave bearing loss % mu={mu} (wrap 90 / 180)"] = (round(100*mu*dm/(2*Rp)*2*math.sin(math.radians(45)), 3), round(100*mu*dm/(2*Rp)*2, 3))
out["clearance drive lowest stop -> cheek top (mm)"] = 130 - (ZC + 50)
out["socket offset 2 mm -> rope angle at drive, lowest stop (deg)"] = round(math.degrees(math.atan(2/117)), 2)
# option 'straight_from_drum'
L0 = 430 - ZC
out["straight-from-drum: drum to carriage sheave at lowest stop (mm)"] = L0
out["straight-from-drum: fleet angle at lowest stop, grooved half-width 45 (deg)"] = round(math.degrees(math.atan(45/L0)), 1)
out["straight-from-drum: distance needed, 12 x half-width (NSW) (mm)"] = 12*45
out["straight-from-drum: raise lowest stop by (mm)"] = 12*45 - L0
with open(OUTF, "w") as f:
    for k, v in out.items():
        line = f"{k:<80} {v}"; print(line); f.write(line + "\n")
