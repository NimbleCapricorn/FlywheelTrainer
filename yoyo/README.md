# Yo-yo flywheel module, motor-ready (fabrication release, rev B)

This is a physical yo-yo (isoinertial) flywheel trainer that you can build cheaply now and fit a motor to later. It runs alongside the motorized drum-direct drive; it doesn't replace it. **Rev A (2026-12-14) was the fabrication release for online waterjet/laser cutting and CNC turning. Rev B (2026-12-17) cuts the turned parts from 5 kinds to 3 (plus the 2 strap rollers), see "Rev B: cheaper turned parts" below.** Everything you send out is generated from `source/yoyo.py`:

- **`dxf/`**: 21 cut files, 1:1 mm, with material and thickness in the file name.
- **`parts/`**: STEP files for every made part.
- **`drawings/yoyo_drawings.pdf`**: all A3 sheets in one file (assembly views, turned parts, flat parts) with fits, tolerances and the post-op holes. **`drawings/pdf/`** has the same sheets as one PDF per part (T_ = turned, F_ = flat), to send a single part to a shop.
- **`BOM.md` / `BOM.csv`**: bought, laser/waterjet and turned parts, with part numbers.
- **`ASSEMBLY.md`**: the pre-order checks, who gets which files, the assembly order, slip-pack calibration and commissioning.

**This branch adds a 180-degree strap exit (2026-12-19, section 9):** the strap can now leave anywhere from straight down, through straight out toward the user, to straight up. The front and top of the reel housing are open along a 26 mm slot. Rev B as released is still one switch away: `YOYO_EXIT=down python3 yoyo.py`.

**Read section 0 of `ASSEMBLY.md` before ordering.** A few catalogue dimensions need checking against the exact parts you buy.

The module hangs on the **same rack bracket** (the drive's 4 × M10 spine pattern). Its strap drops on the **same line** as the motorized drive's rope (X −303, Y −178). Its bottom plate carries the **same hanger bolt pattern**. So the platform receiver, the platform carriage and the swivel head all work with either module. The only change to them is a strap roller in place of the rope sheave (same axle, same bearings).

Frame: the drive frame. X runs along the shaft, −Y points toward the user, +Z is up, and X = Y = 0 is the upright's centre. Z = 0 is the yo-yo shaft axis. All dimensions are in mm.

![iso](renders/01_iso_user_side.png)

## How it works

The user pulls a strap that is wound on a reel. This spins the shaft and the discs (the **concentric** phase). At full extension the strap is fully unwound. The discs keep turning and wind the strap back on **the other way round**, pulling the user back in (the **eccentric** phase). The user brakes the discs to a stop at the bottom, and the next rep starts. Nothing is lifted, and nothing retracts the strap on its own.

| Part | What it is |
|---|---|
| Frame | Bolted 6082-T651, **no welding**: a 20 mm spine plate to the rack bracket, two 12 mm side plates, a 12 mm bottom plate between them (strap slot and hanger holes), a 20 × 20 top tie, and 1.5 mm steel front and top covers. The plates join with M6 screws into tapped edge holes |
| Bearings | 2 × **UCF205** 4-bolt flange units (95 mm square, 70 mm bolt square, M10), bolted on the outer faces of the side plates. They are bolt-on, so bearing-block load cells can go in later (as on drum-direct) |
| Shaft | **Plain Ø25 h9 42CrMo4+QT bright bar** (rev B): no turned-down diameters. A DIN 471 circlip takes the place of the old Ø30 shoulder. It has an M25 × 1.5 thread for a KM5 nut, 3 keyways, a disc hub at the outboard end and a **plain pulley seat** at the inboard end (the later pulley goes on a taper-lock bush) |
| Strap | 20 × 1.1 mm Dyneema webbing, 12.8 kN break, €4.90/m ([extremtextil](https://www.extremtextil.de/en/dyneema-webbing-100-dyneema-20mm.html)). The end is a sewn loop around a Ø6 dowel set into the reel core |
| Strap reel | Ø34 core with Ø84 flanges. It holds 1.3 m of strap, and its outer layer reaches r 27.6 mm. It **rides on 2 × PCM 252815 E bushes**: it is not keyed to the shaft |
| Slip pack | The reel is clamped between a keyed fixed flange and a keyed pressure plate, both **laser-cut plates** in rev B (bore cut undersize and reamed, key notch cut by the laser). The fixed flange bears on the circlip. There is a 3 mm friction facing on each side. **3 × DIN 2093 50 × 25.4 × 2 springs in series** and a KM 5 nut set the clamp. This is a friction torque limiter, set to **63 N·m** and calibrated with a lever and a 21.4 kg weight |
| Disc hub | A 28 mm flange with a Ø40 spigot and 2 × Ø10 drive pins on PCD 80. The discs slide on, then one spacer ring for each disc that is left off, a foam ring and a 10 mm cap, held by a **ball-lock pin** on a lanyard. The rings keep the stack the same length, so the discs can't tilt or slide off the drive pins (`stack_check_output.txt`, 2027-01-01) |
| Discs | Five laser-cut steel discs, 28 kg in total (see the ladder below). DXF files are in `dxf/` |
| Shaft lock | A GN 617.1-8 plunger in a waterjet-cut bracket over the hub flange. It drops into one of 4 radial holes so the shaft can't turn while you change discs |
| Guards | A Ø450 guard (2 mm ring on the outboard plate, a rolled 1.5 mm perforated drum, and a lid on 3 knobs) around the discs. The reel is enclosed by the spine, the side plates, the bottom plate, and the front and top covers, except for the **26 mm strap slot that runs from under the reel, over the front, to the top** (section 9). Rev B had a 32 × 72 slot in the bottom plate only |
| Motor-ready | The plain pulley seat (taper-lock pulley) and 4 × Ø9 holes (M8) in the tall inboard side plate for a future motor bracket. The 22T:72T HTD 8M stage, bracket and M8325s are drawn **ghosted** |

![open](renders/02_iso_open.png)
![section](renders/03_section.png)

## Decisions, with the numbers (`sizing_output.txt`, from `source/sizing.py`)

### 1. Strap, not rope

- **A rope can't use a small shaft radius.** A 5 mm rope on a ~Ø20 shaft gives a D/d of about 5. A commonly quoted minimum for HMPE rope is D/d ≈ 8–10, with life improving well beyond that (typical maker guidance; I haven't checked a specific datasheet). So a rope pushes you back to a drum like the motor drive's (r 28 mm).
- **A rope at r 28 needs about twice the disc mass** for the same feel: 58 kg against 29 kg of Ø400 steel for 1,500 kg of felt mass (section 2). A rope drum also needs twice the drum length for the two wrap directions, and a level-wind that can reverse.
- **Commercial yo-yo devices use straps.** The YoYo Squat's strap winds on itself around a 10 mm shaft ([Muñoz-López et al. 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8884883/)), and the kBox and NASA's Orion flywheel are strap devices too ([NTRS 20250000276](https://ntrs.nasa.gov/citations/20250000276)).

### 2. Ø34 core, not the YoYo's ~Ø20. This challenges the "r ≈ 10 mm" assumption

A strap winds **on itself**, so the working radius grows with every turn. Muñoz-López 2022 notes this for the YoYo too. Felt mass is I/r², so it changes through the stroke:

| Core | Strap radius over a 0.5 m pull | Felt-mass swing over the stroke | Ø400 disc mass for 1,500 kg felt | Later motor force at r_max |
|---|---|---|---|---|
| Ø20 (YoYo-like) | 10.6 → 16.9 mm | × 2.57 | 15 kg | 900 N |
| **Ø34 (chosen)** | **17.6 → 22.0 mm** | **× 1.57** | **29 kg** | **1,150 N** |
| Ø50 | 25.6 → 28.8 mm | × 1.27 | 55 kg | 1,280 N |
| Rope drum, r 28 | 28 mm | × 1.00 | 58 kg | 1,440 N |

- **I chose Ø34 as the middle ground.** The disc set stays under 30 kg on a cantilevered, rack-mounted shaft. Feel varies about 1.6× through a squat instead of 2.6×, which is gentler than a conical shaft ([Muñoz-López 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8884883/) compares the two shapes). A motor fits later without a second belt stage.
- **The swing doesn't remove the eccentric overload.** With no losses, the energy you put in on the way out is the energy you must take back out. So if you brake over the last third of the range, the braking force is about 3 × the mean concentric force, **whatever the inertia or radius** (section 4). Literature agrees that overload comes from **delaying braking** to the final third ([MDPI Sports narrative review](https://www.mdpi.com/2075-4663/14/12/555)).
- **With a motor, the radius is known exactly:** r(φ) = r₀ + t·φ/2π, counting shaft turns from the reversal point. Strap compaction still needs a one-off calibration.

### 3. Slip pack: a new safety element the earlier plan didn't have

If you let go, or the handle jams against the carriage, the strap stops a spinning flywheel. Dyneema is stiff (~3 % stretch at break, assumed), so with no slip pack the peak strap force is **6.5 kN at 50 J, 13 kN at 200 J and 23 kN at 600 J**. That is more than the strap, the carriage or the rack bracket can take.

The reel is therefore the clamped member of a friction torque limiter:
- At 63 N·m, strap force is capped at **3.6 kN on the bare core** and **2.3 kN at a full reel**, inside the project's 3.9 kN design load. A jam or a too-hard brake now just slips the discs.
- Only the reel (I ≈ 0.0004 kg·m²) sits below the clutch. A jam at 2.3 m/s stores 3.4 J, which gives about 1.7 kN.
- The cap also limits the **eccentric peak**. A late, hard brake in a heavy set could ask for about 4 kN (section 4). The slip pack then slips, and you feel the cap instead of a spike. **This is the price of the protection.** For lighter users, set it lower.
- Set it by torquing the KM5 nut, then **calibrate**: hang a known weight from a lever on the locked shaft. The friction coefficient of organic facings varies by about ±25 %, so the nut-torque number alone is a guess.
- Strap check: 12.8 kN break; with sewn ends at an assumed 60 % that's 7.7 kN, so SF 2.1 on the 3.6 kN cap and 5.9 on 1.31 kN working. **Proof-load every sewn termination before use.**

### 4. Disc set: from accessories to heavy squats

| Disc | Size | Mass | I (kg·m²) |
|---|---|---|---|
| A | Ø250 × 3 | 1.1 kg | 0.009 |
| B | Ø300 × 5 | 2.7 kg | 0.031 |
| C | Ø400 × 5 | 4.9 kg | 0.099 |
| D, E | Ø400 × 10 | 9.8 kg each | 0.197 each |

Felt mass is quoted at mid-stroke of a 0.5 m pull (r 19.9 mm). The 23 combinations run from **8 kg (hub only)**, then 33, 89, 112, 259 … 1,008 (D+E), up to **1,360 kg (all five, 28 kg of steel)**. Steps stay between about 1.05× and 2.3×. The full ladder is in `sizing_output.txt`.

**What that equals on a YoYo Squat** (section 8): all five discs ≈ **0.26 kg·m²** on a YoYo, between its medium (0.22) and large (0.33) settings in the published work. The **optional sixth disc F** (Ø400 × 10) takes it to 1,860 kg ≈ 0.35. The spigot already has room for it: it replaces a 10 mm spacer ring. The two drive pins must then be 10 × 60 instead of 10 × 50. Inertia ranges in the literature (0.010–0.025 for speed and power, ≥ 0.05 for eccentric overload) are quoted **without shaft radius**, so they don't transfer between devices. Compare by felt mass, or by measured speed.

**How to choose discs: by speed, not by "kg."** The rep model in section 4 uses a linear force-velocity user, F = F₀ (1 − v/v₀). It suggests, for a mean concentric speed of 0.3–0.8 m/s:
- curls: **B or A+B**
- rows: **C to D**
- squats and deadlifts: **B+D up to all five**

**Treat these speeds as upper bounds.** Calibrated to the YoYo's measured 0.32 m/s at 0.11 kg·m², the model needs only about 350 N of net strap force, far less than the F₀ values I assumed. Real users will move slower, so they will want lighter settings than the model suggests.

Speeds and energy: the shaft peaks at **≈ 1,330 rpm** (hub only, fast pull) and 500–750 rpm with discs. Stored energy is ≤ 660 J. At 1,330 rpm a Ø400 disc sees about 2.5 MPa of hoop stress, so **bursting isn't a credible failure**. The guard is there for hands, the strap and a disc coming loose.

### 5. Range of motion: the strap must run out exactly at full extension

On a yo-yo, the strap must be fully unwound at the end of the concentric. If it is too long, the slack snatches when the reel reverses. If it is too short, you're stopped early. So:
- **Coarse setting:** a bought ring chain (every ring rated 22 kN, Metolius PAS 22 class) between the strap and the handle, clipped with a locking carabiner. It is for the longer lifts only: the strap (about 1.2 m) fits the shortest lift and then clips straight to the handle. Not a sewn daisy chain: its pockets typically hold only [2–5 kN](https://eu.blackdiamondequipment.com/blogs/stories/qc-lab-personal-anchor-systems-explained), and the slip clutch lets up to 3.6 kN through.
- **Fine setting:** the drive's height on the rack roller. Raising the module 1 mm shortens the free strap 1 mm, continuously.
- The reel holds 1.3 m, which covers flies (~1.0 m) with margin. Squats, deadlifts and curls use 0.45–0.6 m.

### 6. How it fits the platform carriage and the swivel head

- **Strap roller** (`parts/strap_roller.step`): Ø78.9 crowned face with 1 mm lips, 22 mm wide, a Ø47 bore for the same 2 × 6204-2RS, and the same Ø20 axle. The strap centreline sits on the old 40 mm rope pitch radius, so neither carriage changes.
- **Tangent swing:** the strap leaves the reel at Y −178 ± r, and that flips side when the strap reverses at the bottom. At the swivel head (~400 mm down) the strap is about 4.5 mm off-axis inside the Ø40 bore. At ±10 mm half-width that's 11 mm from the axis, so it clears.
- **Twist through the swivel:** a 90° fly twists the strap over ~0.45 m. Edge strain is about 0.1 %, which is negligible.
- **Platform at the lowest stop:** the guard bottom sits 200 mm off the floor and the bottom plate is 62 mm above the carriage cheeks ([render 05](renders/05_platform_lowest_stop.png)).
- **Same open issue as the motorized drive:** the swivel-head hanger hangs about 200 mm below this module. Take it off for platform work, or raise the lowest stop.

![platform](renders/05_platform_lowest_stop.png)
![head](renders/04_machine_head_row.png)

### 7. Fitting a motor later

- **Stage:** HTD 8M 30 mm, **22T:72T** (ratio 3.27), the same pulleys as drum-direct stage 2. Belt 8M-800 (assumed length, centre distance 202 mm). The motor sits above the shaft on a bracket bolted to the 4 × M8 holes.
- **The discs stay on the reel shaft.** So the belt carries only motor torque, at most 21.6 N·m on the 72T. User force never crosses the belt.
- **Force and speed vary with the strap radius:**

| Strap stored | r | Max motor force | No-load strap speed |
|---|---|---|---|
| 0 | 17.6 mm | 1,231 N | 2.7 m/s |
| 0.5 m | 22.0 mm | 983 N | 3.4 m/s |
| 1.3 m | 27.6 mm | 782 N | 4.2 m/s |

- **The "~23 N·m for 2.3 kN at r ≈ 10 mm" estimate doesn't hold.** At the real 17.6–27.6 mm radius, 2.3 kN needs 40–63 N·m at the shaft. This stage gives a motorized yo-yo **0.8–1.2 kN**, the same class as the 1.3 kN drive. 230+ kg still comes from pairing drum-direct machines. A motorized yo-yo is a poor pairing partner, because force matching depends on a strap radius that drifts.
- **Two modes once a motor is fitted:**
  - **Virtual flywheel: take the discs off.** The module's own felt mass is then about 8 kg (hub) + 11 kg (rotor, **rotor inertia assumed**), well under the 150 kg minimum the virtual-flywheel sim renders.
  - **Hybrid "eccentric boost": leave the discs on.** The motor adds up to 0.8–1.2 kN of braking on the way back in. It can't make the discs feel *lighter*.
- **Electronics:** the ODrive Pro still needs an encoder. The e-stop and contactor chain from PR 4 apply unchanged. Sensorless force (motor current) works as on drum-direct, with r(φ) computed from turn count.

![retrofit](renders/06_retrofit.png)

### 8. Eccentric boost: how the motor knows the phase (`motor_boost_output.txt`, from `source/motor_boost.py`)

The person's choice (2026-12-15) is **one yo-yo plus a motor drive later**, not two yo-yos. This section is the control law for the motor once it is fitted to this module. It is a **model**: it uses the same uncalibrated user model as section 4, an assumed rotor inertia, and an assumed sensor noise.

**The shaft never reverses inside a rep.**
- At full payout the strap passes its anchor on the core, and the same rotation winds it back the other way. So the strap torque on the shaft flips sign, while the speed doesn't.
- The next rep pulls the strap off the other way, so the spin direction alternates from rep to rep. It never changes within one rep.

**The controller sees the phase from the motor's own signals, with no extra sensor:**

  τ_user = I · α − τ_motor

Here α comes from the encoder, τ_motor from the measured current, and I from a spin-up test at session start (±5 % is assumed). The user's torque along the spin is positive in the concentric and negative in the eccentric.

| Step | What the controller does | Simulated result (encoder 14 bit, 0.5 A current noise) |
|---|---|---|
| First rep after power-up | Detects the turnaround when the estimated user torque flips sign. It learns the **anchor angle** by re-filtering the last 400 ms zero-phase and finding the middle of the torque step | Flip detected 59–63 ms after the true turnaround; anchor learned to **1.1–1.3 mm of strap** (40 noisy runs, none missed) |
| Every later rep, either spin direction | The anchor is a fixed angle on the shaft (the reel is clamped to it), so the turnaround is **predicted from the encoder count** | Detected within 2 ms. Strap payout and radius r(φ) are now known all through the eccentric |
| Cross-check | The measured flip must land within 30 mm of strap of the predicted anchor. If it doesn't, the clutch slipped: no boost that rep, and the anchor is re-learned | A 50 mm slip raised the fault; 0 J was added |

**Boost law (energy target):**
- After the turnaround, and **only once the user is braking the strap with more than 120 N**, the motor pushes the shaft along its spin.
- It keeps pushing until it has added (k − 1) × the user's measured concentric work. k is the eccentric/concentric energy target set in the app.
- Limits:
  - motor torque (21.6 N·m at the shaft)
  - 1 kW power (under the 1.2 kW PSU burst)
  - 900 N of added strap force
  - nothing in the last 25 % of the stroke

| Lift (model) | Discs | k asked | Eccentric work ÷ concentric work | Motor energy | Limited by |
|---|---|---|---|---|---|
| Row, F0 800 N | C | 1.2 / 1.4 / 1.6 | 1.22 / 1.43 / 1.64 | 62–181 J | none |
| Split squat, F0 1,100 N | B+C | 1.2 / 1.4 / 1.6 | 1.22 / 1.44 / 1.49 | 69–154 J | power, at 1.6 |
| Squat, F0 1,800 N | B+D | 1.2 / 1.4 / 1.6 | 1.22 / 1.31 / 1.31 | 122–172 J | 1 kW power cap and the boost window |
| Squat, all discs | A–E | 1.2 / 1.4 / 1.6 | 1.21 / 1.28 / 1.28 | 143–183 J | same |

**What this buys, and its limits:**
- A passive flywheel can only return the energy you put in. Whether users actually reach eccentric overload on one depends on technique: one study of flywheel squats in young soccer players found it mostly wasn't achieved ([Raya-González et al. 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7277616/)). The boost makes eccentric work exceed concentric work by design.
- With this motor stage and a 1 kW cap, heavy lower-body lifts get about **1.2–1.3×**. Rows and split squats get up to about 1.5–1.6×.
- In the model the user's braking force hits their assumed eccentric strength cap (1.4 × F0). In heavy squats that is about 2.5 kN of strap force: roughly 88 % of the slip-clutch torque at the top of a 0.5 m stroke (r 22 mm, 55 of 63 N·m). The boost doesn't raise the clutch load directly. The motor acts on the shaft side, and the clutch only carries what the user pulls. It just makes the user pull harder to stop the flywheel.

**Let-go (model, squat B+D, k 1.4):**

| Case | Flywheel energy when the handle reaches the top |
|---|---|
| Let go at the turnaround, passive or boosted | 560 J (no boost starts, because the user never braked) |
| Let go mid-braking, passive | 297 J |
| Let go mid-braking, boosted, no let-go response | 348 J |
| Let go mid-braking, boosted, **motor brakes on detection** (strap torque below 60 N for 40 ms) | **252 J**, less than passive |

- The motor kept pushing for about 55 ms after the let-go before the detector fired.
- Whatever energy is left is what the slip clutch and the handle bumper absorb, as in a passive rep.

**Open:**
- Calibrate the user model and the current noise on the real machine.
- Confirm the M8325s rotor inertia.
- Check that the ODrive keeps its multi-turn count through an idle (on power-up the anchor is re-learned on the first rep anyway).
- Decide whether the app shows k or a target eccentric force.

![rep 2](plots/motor_boost_rep2.png)

## 9. 180-degree strap exit (2026-12-19, `exit_arc_output.txt`, from `source/exit_arc.py`)

**What "180 degrees" means here.** The strap can leave the machine anywhere in a half-circle: from straight down (0°), through straight out toward the user (90°), to straight up (180°). That half-circle lies in the reel's own plane (X −303, the plane the strap already runs in). Sideways pulls, along the shaft, are not part of it (see "What it doesn't do" below).

![fan](renders/07_exit_fan_side.png)
![open](renders/08_exit_open_iso.png)

### Why the reel needs no new moving parts

- A strap wound on itself just leaves the pack at a tangent. Changing the exit direction only changes where on the pack it leaves. **Nothing has to follow the strap**: no level-wind, no fairlead, no swivel.
- This is different from the motor drive's rope drum. There the rope must reach the drum at a small fleet angle to lay in its grooves, so its exit direction is tied to the level-wind or the drum position (see `drum-direct/`).
- CAD sweep: 0–180° in 10° steps, both winding directions, empty and full reel. **The strap touches nothing**: frame, covers, guard, shaft lock, hub, discs, or the later motor stage.

### What changed in the frame (all generated from `source/yoyo.py`, `P["strap_exit"] = "arc180"`)

| Part | Rev B | 180-degree exit |
|---|---|---|
| Bottom plate | 32 × 72 slot | **Fork**: a 26 mm slot from behind the reel (Y −142) out through the front edge. Slot edges R3 |
| Front cover | one 1.5 mm DC01 sheet | **Two 10 mm 6082 strips** with the 26 mm slot between them. They are now the handle stop after a let-go (below) |
| Top cover | 1.5 mm DC01 sheet | **10 mm 6082 fork**, the slot continues over the top. 3 × M6 from the tall inboard plate into its edge, because the handle can land on it |
| Top tie | in front of the reel, Y −252..−272 | **Moved behind the reel**, Y −120..−140: the upward strap passes 10 mm in front of it |
| Hanger holes (swivel head) | X −325 / −290 | **X −329 / −270**, on the centres of the fork's two prongs. The old front pair would sit in the new slot. The swivel-head hanger is rebuilt with `HANGER_PATTERN=yoyo_arc` (wider plates, `parts/hanger_arc180.step`); the drive's default hanger is unchanged |

Slot width: 26 mm for a 20 mm strap. That leaves 3 mm of clearance each side in a straight pull. The reel's 23 mm gap lets the strap float only ±1.5 mm, so the slot edges also keep the strap between the reel flanges.

### Does it need additional components?

- **Yes, a few, all static:**
  - the re-cut parts in the table above
  - 3 × M6 screws for the top cover
  - **rack anchoring** (below)
- **The handle bumper becomes structural.** For direct pulls, after a let-go the bumper stops on the slot mouth, not on a carriage roller. The slip clutch then holds it there with up to 3.6 kN. That is why the front strips and the top cover are now 10 mm aluminium: 1.5 mm steel would fold (about 2,400–2,800 MPa by hand calculation, against 55–63 MPa for 10 mm 6082). The bumper must stay wider than the slot; Ø60 leaves 17 mm of bearing each side.
- **The swivel head is still needed for flies** (below). Its hanger must be re-drilled or rebuilt to the new hole pattern.

### Is it a safety hazard? What changes

1. **The rack can tip or lift. This is the big one.** A horizontal pull at height h tips the rack about its front feet with F × h. An upward pull lifts it with F. With an assumed 80 kg rack and 0.6 m from the front feet to its centre of mass:
   - At the working 1.31 kN, a horizontal pull at 1 m is **2.8 ×** the rack's restoring moment.
   - An upward pull **lifts** an 80 kg rack (1,310 N against 785 N).
   - At the 3.6 kN slip cap, even a horizontal pull at 0.3 m tips it.
   
   **The rack must be bolted to the platform the user stands on, to the floor, or to a wall before any 90–180° pull.** *Your rack is already wall-mounted (2026-12-19), so no anchoring hardware is bought. Check that the wall anchors can take the pull-out: a horizontal pull now levers the rack away from the wall.* Today's downward pulls through the platform carriage close the force loop inside rack + platform. The swivel-head rows already had this problem, so it isn't new, but it now applies to every direct pull. (Rack mass and base are assumptions; put the real numbers into `exit_arc.py`.)
2. **More of the reel is reachable.** The slot is 26 mm wide and now runs over the front and top. ISO 13857 (table 4, age 14+) asks for **≥ 850 mm** from a 20–30 mm slot to the danger point, or 200 mm if the slot is 65 mm long or less ([summary table](https://www.troax.com/app/uploads/Brochure-Safety-Guide_EN.pdf)). The pack is 79–154 mm behind the mouth, so **the slot does not meet that distance, and rev B's 32 mm bottom slot didn't either**. ISO 13857 is a machinery standard, not a fitness-equipment one. Still, it means fingers can reach the in-running nip where the strap winds onto a pack turning at up to 1,300 rpm. With the exit facing the user at chest or face height, loose clothing, hair or a finger near the mouth during a rep is now more likely. Rules:
   - hands only on the handle
   - tie back long hair
   - shaft lock in before touching the strap near the machine
   
   A narrower slot isn't possible with a 20 mm strap.
3. **Let-go.** The handle now flies straight back at the machine, horizontally or downward, instead of into a carriage near the floor. Nobody should stand between the user and the module. The flywheel energy left at that point (about 250–560 J, section 8) is dissipated by the slip clutch, as before.
4. **Strap break.** Dyneema stores little elastic energy: about 2 J per metre at 1.31 kN, and 15 J at the 3.6 kN cap (assuming ~3 % strain at break). So snap-back of the strap itself is mild. The real hazards are:
   - the user falling backward when the load vanishes in a row or face pull (the same as any cable machine)
   - the free strap tail flailing on the spinning reel, now with the slot facing the user
   
   The proof-load test of every sewn termination (5.4 kN, ASSEMBLY) becomes more important, not less.
5. **Off-plane pulls rub.** A pull more than about **2–3° out of the strap plane** presses the strap on a slot edge. At 1.31 kN, 10° off-plane is about 230 N on the edge, roughly 140 W of friction heat at 2 m/s. UHMWPE should not run hot: the advice is to avoid long use above ~90 °C, and it starts to melt at ~130–150 °C ([UHMWPE](https://en.wikipedia.org/wiki/Ultra-high-molecular-weight_polyethylene)). Edges are R3 (ISO 20957-1 asks r ≥ 2.5 mm on accessible edges, [draft clause 5.3.2](https://cdn.standards.iteh.ai/samples/81908/b8b56fece3e2476fa099c53f6a12e7dc/ISO-FDIS-20957-1.pdf)). But **direct pulls must be made standing in line with the strap**: 303 mm outboard of the upright centre.

### What it doesn't do

- **No sideways exit.** A flat strap cannot bend sideways (in its own width). A sideways pull would make it climb the reel flanges and saw on the slot edges. **Flies and other off-plane pulls still go through the swivel head**, which twists the strap instead of bending it.
- **Rack pins need positive retention.** The bracket hangs on two pins through the upright's 1" (25.5 mm) holes, and the model shows plain headed pins. With pulls from 0° to 180°, use one of these:
  - **Option A:** 1" lynch-pin style rack pins (in the BOM; you don't have these yet).
  - **Option B:** your own 5/8" screw-on magpins through a **`rack_pin_sleeve`** (25 × 4.5 tube, ID 16, Ø38 head, `parts/rack_pin_sleeve.step` and its drawing). The sleeve fills the 1" hole and carries the load; the magpin and its own nut only stop it sliding out.

  A bare 5/8" pin in a 1" hole is strong enough (37 MPa shear, `exit_arc_output.txt`), but it has 9.6 mm of play. The bracket would drop and knock, and the hole edge would take the load on a line. A separate 5/8" hole isn't possible without drilling the upright.
- **The rack bracket sees new load directions.** At 90° the 1.09 kN·m sideways moment becomes torsion about the upright. The bracket was redrawn and checked for 0–180° on 2026-12-22 (`source/bracket_check.py`, 3.9 kN strap force plus an estimated 60 kg module). The worst case is 90°: 129 MPa in the S355 plates (yield safety 2.8), 325 MPa on the rim of the upper M10 threads (1.1, very local), 12.6 kN on the worst bolt and 14.3 kN on the worst pin bore. That pin load is about twice the earlier hand figure of 7 kN, which left out the weight and the second moment. It presses on the upright's wall at 191 MPa if the wall is 3 mm and 286 MPa if it is 2 mm, against roughly 350 MPa allowed for S235. It is a linear check of the bracket only: the upright itself and the wall anchors aren't covered. (Numbers for rev C, 2026-12-24.)
- **Rev C of the bracket protects the rack paint (2026-12-24).** It is 77 mm wide inside, for a 0.5 mm self-adhesive liner on both inner side faces. The push screw has a swivel plastic pad, and the rear bar moved 14 mm back to make room for it. The front plate stays bare steel by choice.
- **The front plate does press on the upright** (`source/bracket_contact.py`, `bracket_contact_output.txt`). The strap pulls 178 mm in front of the pins and 303 mm to the side, so the bracket tips and twists. A straight-down pull at 1.31 kN presses the lower edge with 1.4–2.3 kN (3.2–4.3 kN at the 3.59 kN slip cap). A horizontal pull presses the plate along one corner of the upright with 3.7–5.4 kN (10–13 kN at the cap). The ranges come from the pin play, the screw's preload and the upright's stiffness, which are estimates. These are spread over a long strip, so they should mark the paint at most. A 2–3 mm radius on the plate's inner top and bottom edges would soften the down and up cases; it is not on the drawing.
- **The pad can get close to its limit** on horizontal pulls: up to 3.3 kN against 3.5 kN. With 25 mm pins there is 0.75 mm of play before the pins take over. 25.4 mm (1") pins halve the pad load.
- **Not applied to the motor drive.** Its rope needs a fleet-angle-controlled path (level-wind, or drum-direct's socket ring), so a 180° exit there is a different job.

## Rev C: keys and strap anchor (2026-12-28)

The keys were in the BOM but not in the 3D model, so the clash check never saw them. Modelling them before the round three order showed four problems. All four are in parts that weren't ordered yet; the shaft (already made) doesn't change. `source/clutch_checks.py` now checks them.

| Problem | Fix |
|---|---|
| The pressure plate's 20 mm key ran 10 mm into the disc springs and reached the MB 5 washer | 16 mm key, filed to a step (`K_pressure_plate_key`) |
| The hub's keyway stopped 2 mm short of its key, and a blind keyway can't be broached | Keyway along the whole bore, with a Ø32.5 × 4 run-out groove for slotting |
| The end bolt's Ø20 washer didn't fit the hub's Ø18 counterbore | Ø21 counterbore |
| The strap's loop had no room under the anchor dowel, and the dowel hole touched the bush bore | Dowel moved from r 17 to r 20, with a Ø9 groove around it |

The fixed flange's key carries torque on only 2 mm (485 MPa at slip, above the steel's yield). So its whole bore is bonded with Loctite 638, which holds about 2.4 times the slip torque by hand calculation.

The dowel now stands about 7 mm above the core. On the last bit of strap the pull radius is therefore a little larger, which lowers the peak strap force slightly. The sizing still uses the smaller radius.

## Rev B: cheaper turned parts (2026-12-17)

The turned parts were 43 % of the cost. Rev B keeps the slip clutch and the yo-yo function as they were, and changes only how 3 parts are made:

| Part | Rev A | Rev B | Likely cost (NL online, my estimate) |
|---|---|---|---|
| Shaft | Turned from Ø35 42CrMo4 bar: 5 diameters, a Ø30 shoulder, 4 keyways | **Ø25 h9 42CrMo4+QT bright bar**, sawn to 255.5. Lathe: 1 thread, 1 DIN 471 groove. Mill: 3 keyways. No pulley keyway | €180 → ~€90 |
| Fixed flange | Turned, broached keyway | **Laser-cut 10 mm S355J2**: Ø24 bore + key notch as one contour, reamed 25 H7, face skimmed only if not flat; key bonded with Loctite 638 | €70 → ~€25 |
| Pressure plate | Turned, broached keyway | **Laser-cut 8 mm S355J2**: same, reamed 25 F7, notch 8.2 wide so it slides | €80 → ~€25 |
| Strap reel | Turned | unchanged (precision bush bore, 2 friction faces) | €100 |
| Disc hub | Turned, bore 25 H7 | unchanged, but the bore is now **turned to suit the measured bar** (0.005–0.020 clearance) | €170 |

**Saving:** about €200 on the turned parts at Dutch online rates, about €120 at Eastern European rates (COST.md). Bought parts gain 2 circlips (about €2).

**What it costs in engineering terms:**
- **The alloy steel stays.** Replacing the Ø30 shoulder with a circlip groove adds a sharp notch in rotating bending. With 42CrMo4+QT it keeps a fatigue SF of 2.3 at the boosted eccentric load. With C45 it would sit at 1.0 at the slip cap (sizing 11). So the saving comes from not turning the bar, not from cheaper steel.
- **Looser keys.** A laser notch is less accurate than a broached JS9 keyway. The fixed flange's key is glued in. The pressure plate's key is meant to slide anyway.
- **Flatness.** Laser-cut plate is only as flat as the sheet. The friction faces need 0.05 mm; skim them if a straightedge shows more. The slip torque is calibrated with the lever either way.
- **h9 instead of k6/h6 seats.** The bearings' set-screw inserts and the bushes run on commercial bar. The hub is bored to match the bar, so the 28 kg discs don't sit on a loose fit.

### Note: a welded hub instead of the turned hub (not adopted)

A bought **taper-lock weld-on hub** for a 1610 bush ([£28](https://uk.rubix.com/en/hub/p-G1526015709)) plus a 25 mm bush ([€14.57](https://befr.rs-online.com/web/p/taper-lock-bushes/2383535)) could replace the turned hub. A laser-cut flange carrying the drive pins would be welded to it, and the Ø40 spigot would be cut from bright bar and bolted on. That would also drop the hub keyway. My estimate is ~€110 instead of ~€170.

**Why it isn't in rev B:**
- **It's a welded joint on a spinning part that carries 28 kg of discs.** A first-time weld can look fine and still have lack of fusion or porosity inside, and you can't inspect that at home. Weld shrinkage also pulls the flange out of square, so it needs a facing cut on a lathe after welding. That puts a machining step back in.
- **The shaft-lock holes need redesigning** for a flat flange, and the taper bush's torque rating needs checking against about 85 N·m (63 slip + 22 motor). I didn't find the rating on the shop page.
- **The saving is about €60**, smaller than for the shaft or plates.

**If you want to try it later:**
- Practise on scrap first.
- Tack in 4 places, then weld short opposite segments and let it cool between them.
- Have the result faced true on a lathe.
- Spin it up empty and check runout before you load discs.
- The safer route for the same saving is to have a local fabricator do the weld (typically a small job). Use your own new equipment on the guard and the platform, where a bad weld isn't dangerous.

## Checks

| Check | Value |
|---|---|
| Shaft Ø25 at the 3.6 kN cap (reel 67.5/79.9 mm from the bearings) | Bending 86 MPa, torsion 21 MPa: fine for 42CrMo4 QT. **Marginal in fatigue for C45**, so don't substitute it |
| Rev B shaft notches (sizing 11) | The circlip groove, the keyway end and the thread root all see fully reversed bending. 42CrMo4+QT keeps fatigue SF 2.3–3.0 at a 2.5 kN boosted eccentric and 1.6–2.1 at the slip cap. C45 would fall to 1.0 at the groove at the cap. Groove axial capacity is about 15 kN against the 3.5 kN clutch clamp |
| UC205 insert (C 14 kN, C0 7.85 kN, [NTN](https://bearingfinder.ntnamericas.com/item/four-bolt-flange-unit-square-style/quare-flanged-unit-cast-housing-set-screw-ucf-type/ucf205)) | Static SF **4.0** at the cap. L10 ≈ 1.2 billion reps at 1.2 kN |
| Disc overhang | Stack centre 57 mm outboard of the bearing: 28 kg gives 16 N·m |
| Slip pack (sizing 9) | 63 N·m needs 2.2–3.3 kN of clamp for μ 0.45–0.30. The springs give 2.9 kN at 1.1 nut turns past contact and 3.5 kN at 1.4. Facing wear of 0.5 mm costs about 20 %, so re-check monthly |
| Frame (sizing 10) | Side-plate back-edge M6 screws: 0.6 kN tension + 0.65 kN shear each. A 20 mm spine twists 0.27° at the cap (0.10° at 1.31 kN); a 12 mm spine would twist 1.23°, so it was thickened. Sideways moment at the rack bracket: 1.09 kN·m, the same as the drive's own open check |
| Disc balance | At 700 rpm, G6.3 allows 86 µm eccentricity. The 0.5 mm bore clearance allows up to 250 µm, so the discs don't meet G6.3: about 43 N of shake with 28 kg at 750 rpm. That is small next to the 1.31 kN strap load. Laser cutting is fine; deburr the bore |
| `interference_output.txt` | Only cosmetic overlaps: the anchor dowel under the first strap wrap, the strap tangent, and the end bolt in its thread, and the plunger in the bracket's thread |

## Safety (what the guards and the slip pack don't cover)

1. **Nothing retracts the strap.** The first rep is a spin-up pull. Teach "start with 2–3 sub-maximal reps."
2. **Reversal:** a heavy flywheel pulls you back in at the bottom with the energy you gave it. Footing on the platform matters, and harness and belt choice matter for squats (see the review's spine-loading notes).
3. **Letting go:** the handle flies back to the carriage roller (or, for direct pulls with the 180-degree exit, to the slot mouth, see section 9). Fit a Ø60 rubber bumper on the handle end, so it stops against the cheeks rather than being drawn in. The slip pack then caps the stop force.
4. **Disc changes:** only with the shaft locked (plunger in) and the strap slack. The ball-lock pin is on a lanyard.
5. **Rack anchoring (180-degree exit):** bolt the rack to the platform or floor before any pull from 90° to 180°. Section 9, item 1.
6. **Spin-down:** at 600 J, the flywheel coasts for a long time between sets. A bicycle disc-brake caliper on the hub flange is a cheap optional addition. It isn't modelled.

## Open items (not verified)

- **Before ordering:** the GN 617.1 pin projection. See ASSEMBLY section 0. The UCF205 dimensions (A2) and the MB 5 tab slot were checked on 2026-12-21. That check found that the UC205 inner ring stands 2.8 mm into the hub, so the hub now has a Ø40 × 5 relief. KM 5 / MB 5 must be DIN 981 / DIN 5406: DIN 70852 + 70952 and DIN 1804 + 462 have no M25 × 1.5 size.
- **Facing μ** is unknown until it is calibrated. The lever test sets it on the built unit.
- **Strap terminations:** 60 % efficiency is assumed. Proof-load a sewn sample to 5.4 kN.
- **The user force model is uncalibrated** (see section 4). Measuring a few reps with a phone encoder app would pin it down.
- **Frame:** hand checks pass (sizing 10). The rack bracket passes its FEA (section 9). Still open: the rack's wall thickness and steel grade, and its wall anchors.
- **M8325s rotor inertia** is still unknown (Q1).
- **Rev B shaft on h9 bar:** check that the UCF205 maker accepts an h9 shaft for its set-screw insert (most commercial shafting is h9, but confirm), and that the circlip maker's ring rating covers 3.5 kN with margin. The hub bore is turned to suit the measured bar.

## Files

| File | What it is |
|---|---|
| `yoyo_module.step` | The module: frame, bearings, shaft, slip pack, reel, strap stub, hub, discs, guards |
| `yoyo_with_rack_and_later_motor.step` | The above, plus the rack bracket and the later motor stage |
| `parts/*.step` | Every made part |
| `dxf/*.dxf` | Waterjet/laser cut files (1:1 mm, datum at the lower-left). Material and thickness are in the file name |
| `drawings/yoyo_drawings.pdf` (+ PNG per sheet, + `drawings/pdf/` one PDF per part) | Assembly views, turned-part sheets (T_), flat-part sheets (F_) |
| `BOM.md`, `BOM.csv` | Bill of materials |
| `ASSEMBLY.md` | Ordering, assembly, calibration, commissioning |
| `sizing_output.txt`, `sizing_results.json` | All the numbers above |
| `motor_boost_output.txt`, `motor_boost.json`, `plots/motor_boost_*.png` | Section 8: phase detection, boost and let-go simulation (`source/motor_boost.py`) |
| `bracket_contact_output.txt` | Where the bracket presses on the upright, and how hard (`source/bracket_contact.py`) |
| `bracket_check_output.txt`, `drawings/pdf/W_rack_bracket_weldment.pdf`, `parts/rack_bracket_*.step` | Rack bracket: strength check, weld drawing, models |
| `interference_output.txt`, `parameters_used.json` | Overlap check, parameters and derived geometry |
| `renders/` | 8 images (07–08: the 180-degree exit) |
| `exit_arc_output.txt`, `exit_arc_results.json`, `parts/hanger_arc180.step` | Section 9: clearance sweep, bracket loads vs angle, rack stability, let-go stop, strap rubbing (`source/exit_arc.py`); the re-drilled swivel-head hanger |
| `source/yoyo.py` (single source), `sizing.py`, `render.py`, `interfere.py`, `drawings.py`, `drawings_shift.py`, `bom.py` | CadQuery 2.x; renders need libosmesa6. Run from `source/`: `python3 sizing.py && python3 yoyo.py && python3 interfere.py && python3 exit_arc.py && python3 render.py && python3 drawings.py && python3 bom.py` (`YOYO_EXIT=down` for rev B's bottom-only exit) |

## Sources

- Muñoz-López A, et al. (2022). [The flywheel device shaft shape determines force and velocity profiles in the half squat exercise](https://pmc.ncbi.nlm.nih.gov/articles/PMC8884883/). J Hum Kinet 81:15–25. YoYo shaft r 0.01 m, strap radius grows as it winds, inertias 0.11/0.22/0.33 kg·m², mean concentric 0.32 m/s at 0.11.
- [Toward an evidence-informed framework for load prescription … in flywheel resistance training (MDPI Sports 14(12))](https://www.mdpi.com/2075-4663/14/12/555): inertia bands; delayed braking for overload; cylindrical vs conical shafts.
- [Exxentric flywheels](https://exxentric.com/flywheels): kBox discs 0.005–0.070 kg·m² (shaft radius not published, so not comparable directly).
- [NASA NTRS 20250000276](https://ntrs.nasa.gov/citations/20250000276): Orion flywheel vs kBox Pro, both strap devices.
- Catalogue parts: [NTN UCF205](https://bearingfinder.ntnamericas.com/item/four-bolt-flange-unit-square-style/quare-flanged-unit-cast-housing-set-screw-ucf-type/ucf205), [SKF KM 5 25 × 38 × 7](https://www.klium.be/en/skf-km-5-locknut-25-x-38-x-7-mm-m25x15-79750), [DIN 2093 table](https://aspenfasteners.com/content/pdf/Metric_DIN_2093_spec.pdf) (also used to check the Almen–László calculation: 12.0 kN for 50 × 25.4 × 3), [SKF PCM 252815 E](https://ph.rs-online.com/web/p/plain-bearings/2372257), [GN 617.1](https://www.ganternorm.com/en/products/3.1-Indexing-locking-blocking-with-pins-and-ball-shaped-elements/Indexing-plungers/GN-617.1-Indexing-Plungers-Steel-with-Rest-Position).
- [extremtextil 20 mm Dyneema webbing](https://www.extremtextil.de/en/dyneema-webbing-100-dyneema-20mm.html): 1,280 daN, 1.1 mm.
