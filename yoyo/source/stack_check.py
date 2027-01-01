"""Disc stack on the hub spigot (2027-01-01, before the discs are ordered): every disc combination must stay on the drive
pins and be clamped. Run: python3 stack_check.py -> ../stack_check_output.txt"""
import contextlib, io, itertools, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    import yoyo as Y
P, F = Y.P, Y.FLAT
L, bad = [], []
def line(s=""): print(s); L.append(s)
def check(ok, s):
    line(("  ok    " if ok else "  PROBLEM ") + s)
    if not ok: bad.append(s)
T = {k: t for k, _, t, _ in P["discs"]}; D = {k: d for k, d, _, _ in P["discs"]}
room = P["spigot_len"] - 7.0 - 5.0          # hub face to the near side of the D10 ball-lock pin
pins = 36.0; cap = F["retaining_cap"]["t"]; clr = 0.5
line(f"Room between the hub face and the ball-lock pin: {room:g} mm. Drive pins stand {pins:g} mm proud.")
line("\nWithout a ring for each missing disc (one 10 mm spacer and a 6 mm cap, the earlier build)")
for s in ("A", "B", "C", "AB", "BD", "ABCDE"):
    st = sum(T[k] for k in s); slack = room - st - 16.0
    k = max(s, key=lambda q: -T[q]); inner = st - T[k] + slack
    line(f"  {s:6s} slack {slack:4.0f} mm, disc {k} can move out to {inner:.0f} mm" + ("  -> OFF the drive pins" if inner >= pins else ""))
line("  a loose disc can tilt on the spigot by " + ", ".join(f"{k} {math.degrees(math.atan(clr/T[k])):.1f} deg ({D[k]/2*math.sin(math.atan(clr/T[k])):.0f} mm at the rim)" for k in T))
line("\nWith a spacer ring for each missing disc")
rings = sorted([t for n, t in (("spacer_ring_10", 10.0), ("spacer_ring_5", 5.0), ("spacer_ring_3", 3.0)) for _ in range(F[n]["qty"])])
need = sorted(list(T.values()) + [10.0])
check(rings == need, f"rings {rings} match the discs plus the optional F {need}")
stack = sum(need); gap = room - stack - cap
ok = True
for n in range(1, 6):
    for s in itertools.combinations(T, n):
        k = max(s, key=lambda q: -T[q])                  # outermost = thinnest; its inner face must leave 2 mm of pin in it with no foam at all
        ok &= sum(T[q] for q in s) - T[k] + gap + 2.0 <= pins
line(f"  stack {stack:g} + cap {cap:g} mm leaves {gap:g} mm for the 5 mm foam ring, whichever discs are on")
check(1.5 <= gap <= 4.0, "nominal gap suits a 5 mm foam ring. ASSUMED sheet tolerance about +-0.3 mm per plate: likely 2 to 4 mm in practice, so measure before cutting the foam")
check(ok, "in every combination the outermost disc keeps at least 2 mm on the drive pins even with the foam missing (with foam: its full thickness)")
line("  If the optional disc F is ever added, the discs are 43 mm thick and the pins must become 10 x 60 (they stand 36 mm proud now)")
check(P["pin_pcd"]/2 - P["pin_d"]/2 - (F["spacer_ring_10"]["outline"][1] + clr/2) > 0.5, "rings clear the drive pins")
line("\nDrive at the slip clutch's limit (63 N m, all on one thin disc)")
f = 1000*P["slip_T"]/(P["pin_pcd"]/2)
check(f/2/(10.0*3.0) < 235/1.5, f"disc A: {f/2:.0f} N per pin, {f/2/(10*3):.0f} MPa on two pins, {f/(10*3):.0f} MPa if only one touches (S235 yield 235)")
line("\nOut of balance")
line(f"  the bore lets the discs sit {clr/2:g} mm off centre: 28 kg at 750 rpm gives {28*clr/2000*(750*math.pi/30)**2:.0f} N of shake. G6.3 would need 0.086 mm, so this is NOT G6.3, but it is small next to the 1,310 N strap load")
line("\nRESULT: " + ("all ok" if not bad else f"{len(bad)} problem(s)"))
open(os.path.join(os.environ.get("YOYO_OUT", os.path.join(HERE, "..")), "stack_check_output.txt"), "w").write("\n".join(L) + "\n")
