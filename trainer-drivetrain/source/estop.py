"""E-stop chain, off-drive parts (2026-12-13): e-stop pendant for the platform, the paired-mode link cable and the
solo shorting plug. Run: OUT=... python3 estop.py  -> estop_parts.step + renders/12_estop_parts.png.
Envelopes only. Local frame per part; they are laid out side by side for review, not in machine coordinates."""
import os
import cadquery as cq
from cadquery import Vector as V
from parts import box, cyl, cylX, cylY, cylZ, fuse, m12_plug

OUT = os.environ.get("OUT", "/mnt/project-files/cad/trainer-drivetrain")
YEL, RED, BLK, GRY, STEEL = (0.95, 0.80, 0.10), (0.80, 0.10, 0.10), (0.12, 0.12, 0.13), (0.45, 0.47, 0.50), (0.55, 0.57, 0.60)
parts = []
def add(n, s, c): parts.append((n, s, c))

# ---------------- e-stop pendant: Eaton RMQ-Titan M22 class surface enclosure 72 W x 80 H x 100 D (M22-PV/KC02/IY
# datasheet), 38 mm pull-release mushroom (red on yellow, ISO 13850), TWO 2-NC contact elements (M22-K02):
# block "OWN" for this machine's loop, block "P" for the partner's loop. Cable out through an M20 gland to a 5 m
# M12 8-pin cordset. Mounted on a bracket on a post at the platform edge, hand height, outside the rope's path.
W, H, D = 72.0, 80.0, 100.0
enc = box(-W/2, W/2, -D/2, D/2, 0, H)
enc = enc.cut(box(-W/2 + 3, W/2 - 3, -D/2 + 3, D/2 - 3, 3, H - 3))
add("pendant_enclosure_yellow (M22-IY1 class, 72x80x100)", enc, YEL)
add("e-stop_mushroom_D38_red (pull-release)", fuse(cylZ(28, H, H + 18, 0, 0), cylZ(38, H + 18, H + 25, 0, 0),
                                                 cq.Solid.makeSphere(23, V(0, 0, H + 13)).intersect(box(-19, 19, -19, 19, H + 25, H + 40))), RED)
add("contact_element_2NC_OWN (M22-K02 class)", box(-22, -1, -12, 12, 20, H - 5), GRY)
add("contact_element_2NC_P   (M22-K02 class)", box(1, 22, -12, 12, 20, H - 5), GRY)
add("cable_gland_M20", fuse(cylY(24, -D/2 - 14, -D/2, 0, 22), cylY(20, -D/2 - 26, -D/2 - 14, 0, 22)), BLK)
add("pendant_cable_8-core (5 m cordset, stub)", cylY(6.5, -D/2 - 26, -D/2 - 160, 0, 22), BLK)
br = fuse(box(-W/2 - 5, W/2 + 5, -D/2, D/2, -5, 0), box(-W/2 - 5, -W/2, -D/2, D/2, -5, 60),
          box(W/2, W/2 + 5, -D/2, D/2, -5, 60))
for sy in (-30, 30):
    br = br.cut(cylZ(6.5, -6, 1, 0, sy))
add("pendant_bracket (2 mm steel, to platform post; 2 x M6)", br, STEEL)

# ---------------- link cable: two moulded M12 12-pin male cordsets joined in an IP67 inline junction where the
# e-stop pairs cross over (1-4 <-> 5-8); CAN H/L/GND straight through; pin 12 not connected.
X1 = 260.0
add("link_M12_12-pin_male_end_A", m12_plug(X1, 0, 40, +1, length=45, cable=True, cable_len=60), BLK)
add("link_cable_12-core_A (stub)", cylY(7.5, 92, 180, X1, 40), BLK)
jb = box(X1 - 30, X1 + 30, 180, 290, 20, 60)
add("link_inline_junction_IP67 (crossover inside)", jb, GRY)
add("link_cable_12-core_B (stub)", cylY(7.5, 290, 378, X1, 40), BLK)
add("link_M12_12-pin_male_end_B", m12_plug(X1, 470, 40, -1, length=45, cable=True, cable_len=60), BLK)

# ---------------- solo shorting plug: M12 12-pin male cap, bridges 1-2, 3-4 (own loop skips the partner) and 11-12
# (tells the Teensy it is running solo). Yellow so it is obvious when it is fitted.
add("solo_shorting_plug_M12_12-pin (1-2, 3-4, 11-12 bridged)", m12_plug(420, 0, 40, +1, length=38, cable=False), YEL)

def build():
    a = cq.Assembly(name="estop_parts")
    for i, (n, s, c) in enumerate(parts):
        a.add(cq.Workplane().add(s), name=f"{i:02d}_{n}"[:60].replace(" ", "_").replace("/", "-"), color=cq.Color(*c))
    return a

if __name__ == "__main__":
    os.makedirs(f"{OUT}/renders", exist_ok=True)
    build().save(f"{OUT}/estop_parts.step")
    import vtk
    from render_util import actor_for, shoot
    acts = [actor_for(s, c) for n, s, c in parts]
    shoot(f"{OUT}/renders/12_estop_parts.png", acts, (-500, -700, 450), (210, 160, 40),
          "E-stop pendant (2 x 2-NC blocks), paired-mode link cable with crossover junction, solo shorting plug", zoom=1.6)
