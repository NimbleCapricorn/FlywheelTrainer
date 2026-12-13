# Plane-of-motion carriage, v2: fixed clip-in sheave block (concept)

The carriage is a fixed sheave block. It drops into a receiver slot in the platform and slides 60 mm toward the user to lock, and a spring pin clicks in. It does not swivel or rotate. The rope comes **vertically** down from the drive onto the sheave, and the user pulls in the sheave's plane, toward the user, at any angle from horizontal to straight up. This is concept-level CAD for layout and design review. It is **not ready for fabrication**.

As of 2026-12-12; it replaces v1, the twist-lock swivel version, which is kept as `cad/carriage_v1_swivel.zip` in the project files. All dimensions are in mm. The axes match the drive model: X runs along the drum shaft, −Y points toward the user, +Z is up, and the upright's centre is at X = Y = 0. **Z = 0 is the platform's top surface.**

## What changed from v1, and why

You asked for a clip-in that doesn't rotate and no extra pulley, with the carriage pulley always in line with the drum.

- **Removed:** the swivel head, the turntable, the tapered-roller swivel bearings and the twist-lock socket. The carriage is now one welded block: base, two cheek plates and one sheave.
- **"Extra pulley":** I took this to mean the red pulley under the drive in the v1 renders. That pulley isn't extra: it is the drive's **existing load-cell sheave**, turned 90° so the rope leaves downward. It is still drawn in v2, because removing it has costs (see "How the rope leaves the drive"). The model can build either way.

## What you told me, and what I assumed

| Item | Value | Source |
|---|---|---|
| Drive height | Moves up and down the upright on a roller; lowest position about 200 mm above the floor | You |
| Platform | New, built to suit | You |
| Carriage | Fixed clip-in, no rotation, pulley in line with the drive | You |
| Movements on the platform | Gravity-style lifts: squats, split and Cossack squats, deadlifts, curls. All are near-vertical pulls in the sheave's plane | You (2026-12-13) |
| Movements with the carriage mounted on the machine | Face pulls, flies, rows: a swivel head under the drive, see `machine_mount/README.md` | You (2026-12-13) |
| Platform thickness | 70 mm | **Assumed** |
| Design loads | 1,310 N peak rope force; 3.9 kN design rope load | Drive README |

## How the clip works, and why it can't release under load

1. The two tabs on the carriage base drop through two windows in the receiver's lips.
2. You slide the carriage **60 mm toward the user**. The tabs go under the lips and the front tab stops against the closed end. A GN 617.1-class spring plunger then clicks into a hole in the lip. The plunger has a [rest position](https://www.ganternorm.com/en/products/3.1-Indexing-locking-blocking-with-pins-and-ball-shaped-elements/Indexing-plungers/GN-617.1-Indexing-Plungers-Steel-with-Rest-Position), so it can be held open with a twist.
3. To remove the carriage: pull the plunger, slide it 60 mm back, and lift it out.

For any in-plane pull, the net rope force on the carriage is **T × (ẑ + d)**: the incoming rope pulls straight up, and the outgoing rope pulls toward the user and up.

- **The horizontal part always points toward the user**, from 0 to T. It pushes the carriage **into the closed end**, the opposite way to the release slide. Under load the carriage can't be slid out, because the rope holds it in.
- **The vertical part is always uplift**, from T to 2T (2.6 kN at peak, 7.8 kN at design load). The lips carry it, through the tabs.
- **The plunger carries no load** from in-plane pulls. Its only job is to stop the carriage being slid out by hand when the rope is slack. An inductive sensor under the plunger hole should gate the ODrive enable, so the motor can't run unless the carriage is locked.

## Checks (`checks_output.txt`, from `source/checks.py`)

| Check | Peak (1.31 kN) | Design (3.9 kN) |
|---|---|---|
| Force into the closed end | 1.31 kN | 3.9 kN |
| Uplift | 1.31–2.62 kN | 3.9–7.8 kN |
| Worst tab load on the lips | 1.58 kN | 4.7 kN |
| Lip bending (10 mm S355, 50 mm long) | 9.5 MPa | 28 MPa |
| Sheave bearings, 2 × 6204-2RS (C0 6.55 kN each) | SF 5.0 | **SF 1.7** (upsized from v1's 6203: 1.2) |
| Axle Ø20, double shear | n/a | 12 MPa |
| Index plunger load, in-plane pulls | 0 | 0 |
| Cheek top below the drive at its lowest stop | 19 mm clearance | |

The only overlaps `interfere.py` finds are intended welded or bolted joints (cheeks on the base, tie bars in the cheeks). Nothing touches the drive at its lowest stop.

## How the rope leaves the drive: two options (your call)

"In line with the drum" could mean either of these. The carriage itself is identical in both; only its X position changes. Set it with `DRIVE_EXIT=...` when you run `carriage.py`.

**A. `cell_sheave_down` (default; I recommend it):** the drive keeps its level-wind and load-cell sheave. The cell sheave is turned 90° so the rope exits straight down at X = −303, Y = −178, and the carriage sits directly under that point.
- The load cell stays where it was, measuring the rope with a fixed 90° wrap. Nothing downstream of it changes with drive height.
- The level-wind keeps the drum's fleet angle in check.
- **Done in the drive model (2026-12-13):** the sheave lies in the XZ plane at X −260. The cell sits 45 mm behind the rope plane, parallel to the resultant. The front plate and fairlead are removed. See `../trainer-drivetrain/README.md`.

**B. `straight_from_drum`:** the level-wind, load-cell sheave and fairlead come off, and the rope drops straight from the drum to the carriage at X = 0. The drive becomes much simpler, and the TR10 screw friction and the MGN12 overload problem disappear. But:
- **Fleet angle:** at the lowest stop the drum is only 369 mm above the carriage sheave, a fleet angle of **7.0°**. The limit for a grooved drum is 5°, with the first sheave at least 12 × half the drum width away, which is 540 mm here ([NSW rigging guide](https://www.nsw.gov.au/employment/dogging-and-rigging/guide/part-1-general-rigging-principles/lifting-equipment/winches-sheaves-and-purchases-flexible-steel-wire-rope/fleet-angles)). The lowest stop would have to rise about 170 mm. The rope also walks ±45 mm across the carriage sheave as it winds.
- **Load cell:** the sheave the cell measured from is gone. The drive would have to hang on the cell: with the rope vertical at the drum, the drive's vertical support force is exactly drive weight + T. That is workable, but the roller guides must not carry vertical load in parallel with the cell. Their rolling friction under the 0.7 kN·m moment (at design load) could take an estimated 1–2% of T.

## Findings that challenge the idea

1. **A fixed sheave only serves pulls in its own plane.** That suits the gravity-style lifts you listed, since they pull close to vertical. A pull more than a few degrees to the side (chops, cross-body rows, lateral raises) drags the rope across the groove flank and against the cheek. That adds friction downstream of the load cell, which the cell can't see, and wears the rope. If you want sideways movements later, the same block could lock into the receiver at a few fixed angles about the rope line (for example 0° and ±45°) without bringing back a swivel, because the incoming rope is on that line.
2. **The carriage sheave is still downstream of the load cell.** Bearing friction costs 0.09–0.13% (with μ = 0.0015 for deep-groove ball bearings, from [JTEKT table 8-1](https://www.jtekt.co.jp/products/bearing/en/support/bearing-knowledge/8-4000.html)), or up to 0.4% if you allow for seal drag. The rope bending around the 80 mm sheave adds a loss on top that hasn't been measured. Calibrate once with a reference load at 90° and 180° wrap.
3. **Raising the drive while using the carriage costs range of motion one for one.** The drum holds 2.64 m of working rope. Use the carriage with the drive at its lowest stop.
4. **The receiver must line up with the rope drop to within about 2 mm.** At the lowest stop the vertical run is only 117 mm, so 2 mm tilts the rope 1°. Locate the receiver from the drive, for example with a plumb line, before you fix it into the platform.
5. **Machine-mounted pulls (flies, rows, face pulls)** use the swivel head in `machine_mount/`. Its hanger lowers the drive's lowest part by 61 mm, so raise the lowest stop by about 45 mm or the hanger will hit this carriage. Pulldowns are still not covered. For pulldowns, the rope leaves the drive downward at a varying angle unless something redirects it there too.

## Files

| File | What it is |
|---|---|
| `carriage_assembly.step` | Receiver slot and carriage |
| `carriage_with_drive_layout.step` | The above, plus the platform, the rack upright, the drive at its lowest stop with the turned load-cell sheave (option A), and the rope |
| `stl/*.stl`, `*.step` | Receiver weldment, carriage base, cheek plate, sheave |
| `renders/*.png` | 7 images: layout, side view, carriage close-up, section, pull range, empty receiver, drive clearance |
| `source/carriage.py` | The model. Edit `P = dict(...)` and run `python3 carriage.py` (CadQuery 2.x). It imports the drive model from `../trainer-drivetrain/source` |
| `source/checks.py`, `checks_output.txt` | Loads and geometry checks |
| `source/interfere.py`, `interference_output.txt` | Interference check |
| `source/render.py` | Renders (VTK offscreen; needs libosmesa6) |
