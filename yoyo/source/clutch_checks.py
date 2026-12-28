"""Hand checks of the keys, the bonded flange and the strap anchor (2026-12-28), before the round three order.
Run: python3 clutch_checks.py -> ../clutch_checks_output.txt"""
import contextlib, io, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    import yoyo as Y
P, R = Y.P, Y.d25/2
L, bad = [], []
def line(s=""): print(s); L.append(s)
def check(ok, s):
    line(("  ok    " if ok else "  PROBLEM ") + s)
    if not ok: bad.append(s)

T = P["slip_T"]; Tw = 1310*0.0276                      # slip torque; working torque at the full strap pack
RE, T1, CH = 355.0, 4.0, 0.4                           # S355 yield; key depth in the shaft; corner lost to chamfers
flank = 7.0 - T1 - CH
line("Keys: DIN 6885 A 8 x 7. A round-ended key carries torque only on its straight part (length minus 8 mm).")
line(f"Slip torque {T:g} N m, half on each friction face; working torque {Tw:.0f} N m (1.31 kN on the full strap pack).")
def press(Tq, l): return 1000*Tq/(R*l*flank)
line("\nFixed flange")
p = press(T/2, 2.0)
line(f"  key alone, 8x7x10: 2 mm straight, {p:.0f} MPa against {RE:.0f} MPa yield: not enough, so the bore must be bonded")
area = (math.pi*2*R - 8)*P["fixed_flange_t"]
tau = 29.0*0.3
Tb = tau*area*R/1000
check(Tb > 1.5*T/2, f"whole bore bonded with Loctite 638: {area:.0f} mm2 at {tau:.1f} MPa holds {Tb:.0f} N m, needed {T/2:.1f} N m (SF {Tb/(T/2):.1f}). "
      "29 MPa is the data sheet's static value on steel; 0.3 is my allowance for heat, gap and repeated load")
line("\nPressure plate (slides, so it can't be bonded)")
k0 = Y.x_rf_i + 1.0; full_end = k0 + P["pp_key_full"]; pp0 = Y.x_rf_i + P["facing_t"]
l = min(full_end, Y.x_pp1) - max(k0 + 4, pp0)
check(press(T/2, l) < RE/1.5, f"stepped 8x7x16 key: {l:.1f} mm straight in the plate, {press(T/2, l):.0f} MPa at slip, {press(Tw/2, l):.0f} MPa at the working load (yield {RE:.0f})")
check(Y.x_pp1 - full_end >= 1.0, f"the high part ends {Y.x_pp1 - full_end:.1f} mm before the disc springs (room for facing wear)")
check(R - T1 + P["pp_key_tail_h"] < R, f"the low part sits {T1 - P['pp_key_tail_h']:.1f} mm below the shaft surface, under the springs")
check(Y.x_bs1 - (k0 + P["pp_key_l"]) >= 1.5, f"the key ends {Y.x_bs1 - (k0 + P['pp_key_l']):.1f} mm before the MB 5 washer, whose tab uses the same keyway")
check(k0 + 20 <= Y.x_pp1 or P["pp_key_l"] < 20, f"(a plain 20 mm key would reach {k0 + 20 - Y.x_pp1:.0f} mm into the springs, bore 25.4)")
line("\nHub")
kh0 = 3.0; kh1 = kh0 + 22.0                            # from the shaft end
check(kh0 >= 0 and 30.0 - kh1 >= Y.U["A0"] - Y.U["A"] - P["hub_gap"] + 1.0, f"8x7x22 key ends {30 - kh1 - (Y.U['A0'] - Y.U['A'] - P['hub_gap']):.1f} mm before the bearing's inner ring")
lh = min(22.0 - 8.0, 30.0 - P["hub_runout_l"] - P["hub_relief_l"] - 0.0)
check(press(T, lh - 2) < RE/1.5, f"about {lh - 2:.0f} mm of straight key in the slotted bore: {press(T, lh - 2):.0f} MPa at slip")
W = math.pi*(P["spigot_d"]**4 - P["hub_runout_d"]**4)/(32*P["spigot_d"])
check(28*9.81*57*3/W < 0.2*RE, f"spigot wall at the run-out groove {(P['spigot_d'] - P['hub_runout_d'])/2:.2f} mm: {28*9.81*57*3/W:.0f} MPa bending with 28 kg of discs and a factor 3 for knocks")
check(P["hub_cbore_d"] >= 20.5, f"counterbore D{P['hub_cbore_d']:g} takes the D20 washer and the 16 mm screw head")
line("\nStrap anchor in the reel")
F = 3590.0; gap = P["strap_gap"]
wall = P["anchor_r"] - P["anchor_groove_d"]/2 - Y.BU["D"]/2
check(wall >= 1.2, f"core wall under the groove {wall:.1f} mm to the bush bore")
check((P["anchor_groove_d"] - 6)/2 >= Y.CAT["STRAP"]["t"] + 0.3, f"{(P['anchor_groove_d'] - 6)/2:.1f} mm around the dowel for the {Y.CAT['STRAP']['t']:g} mm webbing")
M = F/2*(gap/2 + P["reel_flange_t"]/2) - F*20/8
s = M/(math.pi*6**3/32)
check(s < 1500/1.5, f"6 mm dowel across the {gap:g} mm gap: {s:.0f} MPa bending at the {F/1000:.2f} kN slip cap, no friction help. Use a hardened ISO 8734 pin (about 60 HRC, 1500 MPa assumed)")
line("\nRESULT: " + ("all ok" if not bad else f"{len(bad)} problem(s)"))
open(os.path.join(os.environ.get("YOYO_OUT", os.path.join(HERE, "..")), "clutch_checks_output.txt"), "w").write("\n".join(L) + "\n")
