# Machine-mounted swivel head (concept)

This is a swivel sheave head that clips in **under the drive** for flies, rows and face pulls. It is the option you chose on 2026-12-13. The rope already drops vertically from the turned load-cell sheave, and the head swivels freely about that same line. Whichever way you pull, the rope reaches the load cell at the same angle. This is concept-level CAD, **not ready for fabrication**.

Frame: the **drive's** frame. The drum axis is at Z = 0, X runs along the drum shaft and −Y points toward the user. The head moves with the drive, so you set the pull height by setting the drive height.

## How it's built

| Part | What it is |
|---|---|
| Hanger (green) | S355 weldment bolted (4 × M10) under the drive's bottom plate. It has two 12 mm side plates either side of the rope plane, an end plate and a Ø170 × 50 socket ring on the rope line (X −303, Y −178). It stays on the drive |
| Cartridge | A Ø110 spigot pushes up into the ring, with a Ø170 flange under it. A GN 617.1-class radial plunger in the ring clicks into the spigot |
| Swivel | 2 × SKF 32010 X tapered roller bearings, O arrangement, on a **hollow shaft (50/40)**. The rope runs down through it |
| Head | Ø130 turntable, two 8 mm cheek plates, a Ø80-pitch sheave on 2 × 6204-2RS, Ø20 axle. The tie bars sit behind the rope, and the cheeks are **open under the sheave** |

## Why the clip can't release under load

With the rope pulled from above and the handle pulled in any direction, the vertical force on the head is T × (1 + d_z). For every pull from 45° downward to 60° upward this is **upward**: 0.38–2.4 kN at peak and 1.1–7.3 kN at design load. The rope therefore always presses the flange up against the ring.

- **The plunger only carries the head's weight** when the rope is slack. No rope load reaches it.
- **Horizontal loads** go into the spigot inside the 50 mm-deep ring.
- If the plunger is pulled while the rope is under load, nothing happens: the head stays pressed up until the rope goes slack.

## Swapping between the platform carriage and the machine head

1. With the rope slack, lift the rope out of the sheave groove downward. The cheeks are open under the sheave, and the 25 mm gap passes the 5 mm rope.
2. Pull the plunger and lower the cartridge. The rope and its Ø30 stop ball pass through the 40 mm shaft bore, so neither the handle nor the ball has to come off.
3. Reverse the steps to fit the head back on.

## Checks (`checks_output.txt`, from `../source/machine_checks.py`)

Pulls are checked from 45° downward to 60° upward, in any direction around the head.

| Check | Peak (1.31 kN) | Design (3.9 kN) |
|---|---|---|
| Swivel bearings, 2 × 32010 X ([C0 88 kN](https://se.rs-online.com/web/p/rullager/0461546)), worst static SF | 26 | 8.9 |
| Sheave bearings, 2 × 6204, worst static SF | 5.2 | 1.74 |
| Spigot edge load in the ring | 2.1 kN | 6.3 kN |
| Bending at the hanger top | 0.53 kN·m | **1.57 kN·m** |
| Side-plate bending, force along X (the weak direction) | 31 MPa | 93 MPa (S355: SF ≈ 3.8 to yield) |
| Plunger load from the rope | 0 | 0 |

`interference_output.txt`: the only overlaps are intended joints (turntable to cheeks, tie bars in the cheeks, rope in the groove). Nothing touches the drive. The socket ring clears the load-cell sheave rim by 11 mm.

## Findings that challenge the idea

1. **The hanger lowers the drive by 61 mm.** Its ring bottom is at −425 mm, against −364 mm for the load-cell sheave, so it becomes the drive's lowest part. At the lowest stop (200 mm above the floor) the hanger would sit about 42 mm **into** the platform carriage. Either raise the lowest stop by about 45 mm, or make the hanger removable as well. Raising the stop is simpler, and it costs 45 mm of floor-pull range of motion.
2. **The rope leaves the head 582 mm below the drum** (horizontal pull). For a row at about 1.0 m, the drum sits at about 1.6 m. Check the drive's travel on the upright covers that.
3. **1.57 kN·m on the drive's bottom plate at design load.** It is 12 mm aluminium, cantilevered, and already flagged for FEA. The hanger adds a new load case: a horizontal pull 400 mm below the plate. The hanger's own plates are fine; the bottom plate and its joint to the side plates are what need checking.
4. **Low-load tracking.** The preloaded TRB pair has roughly 0.3 N·m of friction (estimated, not measured). Below about 60 N of rope tension, the head can lag about 5° behind the pull direction before the rope turns it. Under real loads it follows within a degree. If light warm-up sets feel draggy, use a lighter preload or deep-groove bearings.
5. **The sheave is downstream of the load cell**, as on the platform: 0.09–0.3% bearing loss, plus unmeasured rope bending loss. Calibrate once with a reference load.

## Files

| File | What it is |
|---|---|
| `machine_head_assembly.step` | Hanger, cartridge, swivel and head |
| `machine_head_with_drive.step` | The above, plus the drive and the rope |
| `stl/` | Hanger, cartridge, hollow shaft, cheek plate, turntable |
| `renders/` | 4 images: iso view, close-up, section, fly sweep from above |
| `../source/machine_head.py`, `machine_render.py`, `machine_checks.py`, `machine_interfere.py` | The model and its scripts (CadQuery 2.x) |
