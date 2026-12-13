"""Wiring diagrams for the hardwired e-stop chain (2026-12-13). Run: OUT=... python3 wiring.py
-> renders/13_estop_loops.png (+ .svg), renders/14_power_and_control.png (+ .svg).
Schematic level: shows topology and pin numbers, not wire gauges or terminal numbers of specific parts."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

OUT = os.environ.get("OUT", "/mnt/project-files/cad/trainer-drivetrain")
os.makedirs(f"{OUT}/renders", exist_ok=True)
BLUE, ORANGE, GREY, RED = "#1f5fb4", "#d9730d", "#6b6f76", "#c0262d"

def nc_contact(ax, x, y, label, colour):
    """NC contact symbol centred at (x, y) on a horizontal wire, 0.6 wide."""
    ax.plot([x - 0.3, x - 0.12], [y, y], color=colour, lw=2)
    ax.plot([x + 0.12, x + 0.3], [y, y], color=colour, lw=2)
    ax.plot([x - 0.12, x + 0.14], [y + 0.0, y - 0.13], color=colour, lw=2)      # blade resting closed
    ax.plot([x + 0.12, x + 0.12], [y, y - 0.16], color=colour, lw=2)
    ax.text(x, y + 0.17, label, ha="center", va="bottom", fontsize=8.5)

def coil(ax, x, y, label, colour):
    ax.add_patch(Rectangle((x - 0.28, y - 0.13), 0.56, 0.26, fc="white", ec=colour, lw=2, zorder=3))
    ax.text(x, y + 0.2, label, ha="center", va="bottom", fontsize=8.5)

def pin(ax, x, y, label, colour):
    ax.plot([x], [y], marker="o", ms=6, mfc="white", mec=colour, mew=2)
    ax.text(x, y - 0.2, label, ha="center", va="top", fontsize=8, color="#333")

def supply(ax, x, y, text, colour):
    ax.text(x, y, text, ha="right", va="center", fontsize=9, color=colour, fontweight="bold")

# ------------------------------------------------------------------ figure 1: the four loops
fig, ax = plt.subplots(figsize=(17, 9.6))
ax.set_xlim(-1.6, 16.2); ax.set_ylim(-2.9, 9.4); ax.axis("off")
cols = [("MACHINE A (tray)", 0.0, 3.1), ("PENDANT A\n(M12 8-pin)", 3.3, 2.0), ("LINK CABLE (M12 12-pin,\ncrossover junction)", 5.5, 3.9),
        ("PENDANT B\n(M12 8-pin)", 9.6, 2.0), ("MACHINE B (tray)", 11.8, 3.6)]
for i, (t, x0, w) in enumerate(cols):
    ax.add_patch(Rectangle((x0, 1.5), w, 7.0, color=["#eef2f7", "#fff6d6", "#f2f2f2", "#fff6d6", "#eef2f7"][i], zorder=0))
    ax.text(x0 + w/2, 8.85, t, ha="center", va="center", fontsize=10.5, fontweight="bold")

def rung(y, colour, ls, owner, ch, rev=False):
    """One loop: owner's +12 V -> owner's button (OWN block) -> owner link pin -> partner link pin -> partner's button
    (P block) -> back over the link -> owner's load (K1 coil for ch1, opto for ch2) -> owner's 0 V."""
    a_pin_out, a_pin_ret = (1, 2) if ch == 1 else (3, 4)
    p_pin_in, p_pin_ret = (5, 6) if ch == 1 else (7, 8)
    pend_own, pend_p = (("1-2", "5-6") if ch == 1 else ("3-4", "7-8"))
    load = "K1 coil" if ch == 1 else "opto -> Teensy"
    if not rev:
        xs = dict(sup=0.9, load=2.3, own=4.3, lo1=5.9, lo2=6.25, lp1=8.65, lp2=9.0, pc=10.6)
    else:
        xs = dict(sup=14.6, load=13.2, own=10.6, lo1=9.0, lo2=8.65, lp1=6.25, lp2=5.9, pc=4.3)
    yr = y - 0.55                          # return path
    lw = 2.2
    # outgoing
    ax.plot([xs["sup"], xs["own"] + (0.3 if rev else -0.3)], [y, y], color=colour, ls=ls, lw=lw)
    nc_contact(ax, xs["own"], y, f"{'A' if owner=='A' else 'B'} button, OWN block ch{ch}\n(pendant pins {pend_own})", colour)
    ax.plot([xs["own"] + (-0.3 if rev else 0.3), xs["lo1"]], [y, y], color=colour, ls=ls, lw=lw)
    pin(ax, xs["lo1"], y, f"{owner}{a_pin_out}", colour)
    partner = "B" if owner == "A" else "A"
    ax.plot([xs["lo1"], xs["lp1"]], [y, y], color=colour, ls=ls, lw=lw)
    pin(ax, xs["lp1"], y, f"{partner}{p_pin_in}", colour)
    ax.plot([xs["lp1"], xs["pc"] - (0.3 if not rev else -0.3)], [y, y], color=colour, ls=ls, lw=lw)
    nc_contact(ax, xs["pc"], y, f"{partner} button, P block ch{ch}\n(pendant pins {pend_p})", colour)
    # turn back
    xturn = xs["pc"] + (0.6 if not rev else -0.6)
    ax.plot([xs["pc"] + (0.3 if not rev else -0.3), xturn, xturn, xs["lp2"]], [y, y, yr, yr], color=colour, ls=ls, lw=lw)
    pin(ax, xs["lp2"], yr, f"{partner}{p_pin_ret}", colour)
    ax.plot([xs["lp2"], xs["lo2"]], [yr, yr], color=colour, ls=ls, lw=lw)
    pin(ax, xs["lo2"], yr, f"{owner}{a_pin_ret}", colour)
    ax.plot([xs["lo2"], xs["load"]], [yr, yr], color=colour, ls=ls, lw=lw)
    coil(ax, xs["load"], yr, load, colour)
    ax.plot([xs["load"] + (-0.28 if not rev else 0.28), xs["sup"]], [yr, yr], color=colour, ls=ls, lw=lw)
    supply(ax, xs["sup"] - 0.05 if not rev else xs["sup"] + 1.3, y, f"+12 V {owner}", colour)
    supply(ax, xs["sup"] - 0.05 if not rev else xs["sup"] + 1.3, yr, f"0 V {owner}", colour)

rung(7.6, BLUE, "-", "A", 1); rung(6.0, BLUE, "--", "A", 2)
rung(4.1, ORANGE, "-", "B", 1, rev=True); rung(2.5, ORANGE, "--", "B", 2, rev=True)
ax.text(-1.5, 1.2,
    "Each machine powers ONLY its own loop (blue = A, orange = B; solid = ch1 to the K1 relay -> contactor, dashed = ch2 to the Teensy).\n"
    "Each button carries two 2-NC blocks: OWN (this machine's loop) and P (the partner's loop), so pressing EITHER button opens BOTH machines' loops.\n"
    "Link cable: A1-4 <-> B5-8 and A5-8 <-> B1-4 (crossover in the junction); 9 CAN_H, 10 CAN_L, 11 CAN_GND straight through; 12 not connected.\n"
    "Running solo: the yellow shorting plug bridges 1-2 and 3-4 (own loop skips the partner) and 11-12 (Teensy reads 'solo').\n"
    "Unplugging the link cable or a pendant, or a broken wire, opens the loop = STOP. Releasing a button never restarts: reset from the app.",
    fontsize=9.5, va="top", ha="left", family="monospace")
ax.set_title("Hardwired e-stop chain for two paired machines: one link cable carries both loops and the CAN bus", fontsize=13, fontweight="bold")
fig.savefig(f"{OUT}/renders/13_estop_loops.png", dpi=130, bbox_inches="tight"); fig.savefig(f"{OUT}/renders/13_estop_loops.svg", bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------------------------ figure 2: one machine, power + control
fig, ax = plt.subplots(figsize=(17, 10))
ax.set_xlim(-0.5, 17); ax.set_ylim(-1.6, 10.2); ax.axis("off")
def blk(x, y, w, h, t, fc="#eef2f7", ec="#333"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04", fc=fc, ec=ec, lw=1.4))
    ax.text(x + w/2, y + h/2, t, ha="center", va="center", fontsize=9)
def wire(xs, ys, c="#222", lw=2.2, ls="-"):
    ax.plot(xs, ys, color=c, lw=lw, ls=ls)
# power path (top)
ax.text(0, 9.7, "48 V POWER PATH", fontsize=11, fontweight="bold")
blk(0, 7.6, 2.0, 1.3, "PSU\nLRS-600N2-48\n(+, -)", "#e8e8e3")
wire([2.0, 3.0], [8.25, 8.25]); blk(3.0, 7.9, 1.2, 0.7, "F1 bus fuse\n(DIN rail)")
wire([4.2, 5.4], [8.25, 8.25])
ax.plot([5.4], [8.25], "ko", ms=5)
wire([5.4, 6.1], [8.25, 8.25]); blk(6.1, 7.75, 1.8, 1.0, "KM1 main\n(SW80C class,\n600 A break @ 48 V)", "#fde2e1")
wire([5.4, 5.4, 6.2], [8.25, 9.25, 9.25]); blk(6.2, 9.0, 1.6, 0.55, "K2 + R 22 Ω 25 W\nprecharge", "#fff1d6")
wire([7.8, 8.6, 8.6], [9.25, 9.25, 8.25]); wire([7.9, 9.4], [8.25, 8.25])
ax.plot([9.4], [8.25], "ko", ms=5); ax.text(9.4, 8.45, "switched bus", ha="center", fontsize=8.5)
wire([9.4, 10.2], [8.25, 8.25]); blk(10.2, 7.85, 1.8, 0.8, "ODrive Pro\n(DC+, DC-)")
wire([9.4, 9.4, 10.2], [8.25, 7.0, 7.0]); blk(10.2, 6.6, 1.8, 0.8, "Regen Clamp\n+ HS300 2 Ω")
ax.text(12.3, 7.25, "The clamp stays on the ODrive side of KM1, so a motor still\nturning after KM1 opens (back-EMF above the bus voltage)\n"
        "is clamped instead of pumping the ODrive's capacitors.", fontsize=8.5, va="center")
wire([5.4, 5.4], [8.25, 6.6]); blk(4.4, 5.9, 2.0, 0.7, "DC-DC 48 -> 12 V\n(always on)")
wire([6.4, 7.2], [6.25, 6.25]); ax.text(7.25, 6.25, "+12 V rail: Teensy, fans, loops, coils", va="center", fontsize=9)

# control rungs
ax.text(0, 5.0, "CONTROL (machine A shown; B is identical)", fontsize=11, fontweight="bold")
ys = [4.3, 3.4, 2.5, 1.6, 0.7, -0.2, -1.1]
rows = [
 ("+12 V", ["e-stop loop ch1 (both buttons, link)", "K1 coil (force-guided, 1NO + 1NC mirror)"], "#1f5fb4"),
 ("+12 V", ["K1 NO", "Q1 Teensy ARM (low-side FET)", "KM1 coil, diode + zener suppressor"], "#c0262d"),
 ("+12 V", ["K1 NO (same contact)", "Q2 Teensy PRECHARGE (<= 1 s)", "K2 coil"], "#c0262d"),
 ("+12 V", ["e-stop loop ch2 (both buttons, link)", "opto -> Teensy  ESTOP_CH2"], "#1f5fb4"),
 ("+12 V", ["K1 NC mirror", "opto -> Teensy  K1_RELEASED"], "#555"),
 ("+12 V", ["KM1 aux (SW80C)", "opto -> Teensy  KM1_CLOSED"], "#555"),
 ("PNP", ["carriage-lock sensor (M8)", "opto output in series with Teensy ENABLE", "ODrive ENABLE"], "#2e7d32"),
]
for y, (src, items, c) in zip(ys, rows):
    ax.text(0.9, y, src, ha="right", va="center", fontsize=9, color=c, fontweight="bold")
    x = 1.0
    for it in items:
        w = 0.25 + 0.085*len(it)
        wire([x, x + 0.4], [y, y], c); x += 0.4
        blk(x, y - 0.27, w, 0.54, it, "#ffffff", c); x += w
    wire([x, x + 0.4], [y, y], c); ax.text(x + 0.45, y, "0 V", va="center", fontsize=9)
ax.text(10.6, 4.55,
    "STOP (either button, cable pulled, wire broken)\n"
    "  ch2 -> Teensy sets the ODrive to IDLE (~1 ms) and logs it\n"
    "  ch1 -> K1 drops -> KM1 coil loses power whatever the\n"
    "         Teensy does; contact opens in ~8-20 ms with a\n"
    "         diode + zener suppressor (Albright SW80 data)\n"
    "  = IEC 60204-1 stop category 0: torque removed, rope slack\n\n"
    "START / RESET (only from the app, never on button release)\n"
    "  1 loops closed (ch1 + ch2), K1 pulled in, K1 NC open\n"
    "  2 KM1_CLOSED reads open  (else: contactor welded, refuse)\n"
    "  3 Q2 on: precharge through 22 Ω until ODrive Vbus >= 90 %\n"
    "  4 Q1 on: KM1 closes, KM1_CLOSED confirms, Q2 off\n"
    "  5 carriage locked -> ENABLE; ODrive to closed loop\n\n"
    "LINK SENSE (pin 12): low = shorting plug (solo), high = cable\n"
    "  pairing in the app is allowed only with the cable AND the\n"
    "  partner seen on CAN2",
    fontsize=9, va="top", family="monospace",
    bbox=dict(boxstyle="round,pad=0.5", fc="#f7f7f7", ec="#999"))
ax.set_title("One machine: what the e-stop loops switch, and how the Teensy supervises it", fontsize=13, fontweight="bold")
fig.savefig(f"{OUT}/renders/14_power_and_control.png", dpi=130, bbox_inches="tight"); fig.savefig(f"{OUT}/renders/14_power_and_control.svg", bbox_inches="tight")
plt.close(fig)
print("wrote 13_estop_loops, 14_power_and_control")
