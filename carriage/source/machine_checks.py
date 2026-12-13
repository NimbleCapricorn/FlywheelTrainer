"""Hand checks for the machine-mounted swivel head. Run: python3 machine_checks.py (no CadQuery needed).
Drive frame: drum axis at Z = 0. Geometry numbers match machine_head.py (see ../machine_mount/parameters_used.json)."""
import math, os
OUTF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "machine_mount", "checks_output.txt")
T_PEAK, T_DES = 1310.0, 3900.0
Rp, ZC = 40.0, -542.0
Z_UB, Z_LB = -386.0, -465.0                 # 32010 X centres (simple supports at the centres: conservative for an O pair)
Z_RING_BOT, RING_H, FLANGE_R = -425.0, 50.0, 85.0
Z_PLATE = -182.0                            # hanger top, under the drive's bottom plate
C0_TRB, Y0_TRB, C0_6204 = 88e3, 0.8, 6.55e3 # SKF 32010 X C0 (RS 0461546); 6204 C0
out = {}

def case(T, w):
    th = math.radians(w)
    dn, dz = math.sin(th), -math.cos(th)                    # outgoing direction in the head's (n, z) plane
    pn, pz = Rp - Rp*math.cos(th), ZC - Rp*math.sin(th)       # exit point
    Fn, Fz = T*dn, T*(1 + dz)                               # incoming rope pulls straight up on the axis
    def M_about(z0): return pn*(T*dz) - (pz - z0)*(T*dn)    # moment of the outgoing rope (incoming is on the axis)
    s = Z_UB - Z_LB
    R_l = -M_about(Z_UB)/s; R_u = -Fn - R_l
    Fr = max(abs(R_u), abs(R_l)); P0 = max(Fr, 0.5*Fr + Y0_TRB*Fz)
    M_ring = abs(M_about(Z_RING_BOT))
    restoring = Fz*FLANGE_R                                 # uplift presses the flange onto the ring underside
    spigot_edge = max(0.0, M_ring - restoring)/RING_H
    M_top = abs(M_about(Z_PLATE))
    return dict(Fn=Fn, Fz=Fz, SF_TRB=C0_TRB/P0, axle=2*T*math.sin(th/2), spigot_edge=spigot_edge, M_top=M_top)

for label, T in (("peak", T_PEAK), ("design", T_DES)):
    cs = {w: case(T, w) for w in range(45, 151, 5)}          # pulls from 45 deg down to 60 deg up
    out[f"{label}: vertical force on head, min..max (N; never downward)"] = (round(min(c['Fz'] for c in cs.values())), round(max(c['Fz'] for c in cs.values())))
    out[f"{label}: load on the weight-retaining plunger from the rope (N)"] = 0
    out[f"{label}: swivel 2x 32010 X, worst static SF"] = round(min(c['SF_TRB'] for c in cs.values()), 1)
    out[f"{label}: sheave 2x 6204, worst static SF"] = round(min(2*C0_6204/c['axle'] for c in cs.values()), 2)
    out[f"{label}: spigot edge load in the ring, worst (N)"] = round(max(c['spigot_edge'] for c in cs.values()))
    Mt = max(c['M_top'] for c in cs.values())
    out[f"{label}: bending at the hanger top (N*m)"] = round(Mt/1000)
    I_y = 2*12*65**3/12                                     # two 12 x 65 side plates, force along X (weak way)
    out[f"{label}: side-plate bending, force along X (MPa)"] = round(Mt/(I_y/32.5), 1)
dm = (20 + 47)/2
out["sheave bearing loss % (mu 0.0015..0.005, wrap 90)"] = (round(100*0.0015*dm/(2*Rp)*2*math.sin(math.radians(45)), 2), round(100*0.005*dm/(2*Rp)*2*math.sin(math.radians(45)), 2))
out["swivel aligning: rope force needed to overcome ~0.3 N*m TRB friction at 5 deg misalignment (N)"] = round(0.3/(0.06*math.sin(math.radians(5))))
with open(OUTF, "w") as f:
    for k, v in out.items():
        line = f"{k:<90} {v}"; print(line); f.write(line + "\n")
