# Drum-direct rope exit, and whether the load cell is needed

As of 2026-12-13. This module answers two questions:

1. Can the rope leave the drum directly, without the level-wind and the load-cell sheave under the drive?
2. Is the load cell needed at all, now that the flywheel is virtual?

It contains a CAD variant of the drive (built from `../trainer-drivetrain/source/assembly.py` with `ROPE_PATH=drum_direct`), an adapted swivel head, the platform carriage layout, a fleet-angle and gearing calculation, and a control simulation of four force-sensing options. It's concept-level work, **not ready for fabrication**, and the simulation is a model, not tested firmware.

## Short answers

- **Drum-direct works if the drum gets shorter and fatter.** Today's drum has 15 working wraps, so the rope walks 75 mm across it. Straight off the drum, that gives a 5.8° fleet angle at the platform carriage and 4.8–5.9° at the swivel head. The requirement (M5) says 2°. The modelled variant uses a **Ø75 mm drum with 7 working wraps** (1.76 m of rope, 35 mm walk) and a **22T:72T** second belt stage. The worst fleet angle is then **2.2° at the swivel head and 2.7° at the platform carriage with the drive at its lowest stop**. Force, speed and felt inertia don't change.
- **Speed alone can't tell the force. Your idea still works, in a slightly different form.** A flywheel's force comes from acceleration (F = m·a), not speed. Computing the force as m·a from the encoder is unstable at heavy settings. What works is to drive the virtual flywheel model with **the motor's own force**, which the ODrive already knows from the current, and let the real drivetrain supply its own ~19 kg. In the simulation this gives the same feel as the load cell within **±3% once calibrated** (−2…+12% uncalibrated).
- **Pairing is the weak spot without a cell.** Two calibrated sensorless machines differ by up to **18–34 N (p95)** at 500–1,000 N. That fails PL3 (2% or 10 N) about 25–30% of the time. Since 230+ kg depends on pairing, that has to be designed for. Options and my recommendation are at the end.

## 1. What changes on the drive

| | Today (PR 3) | Drum-direct (modelled) |
|---|---|---|
| Rope path | drum → level-wind traverse sheave (90°) → load-cell sheave (90°) → down | drum → straight down |
| Rope-path parts | 19 (level-wind 11, load cell 8) | **0** |
| Mechanical parts in the drive model | 53 | **36** (incl. 2 bolt-on bearing blocks) |
| Rope-path parts + bottom plate, volume | 1,705 cm³ | 501 cm³ |
| Lowest point below the drum axis | 364 mm (load-cell sheave rim) | **300 mm** (rack bracket) |
| Drum | Ø51 root, 15 + 3 wraps, 90 mm grooved | **Ø75 root, 7 + 3 wraps, 50 mm grooved** |
| Rope radius / travel | 28 mm / 2.64 m | 40 mm / **1.76 m** |
| Belt stage 2 | 22T:50T, 576-8M-30 | **22T:72T, 680-8M-30** (check that length is stocked) |
| Overall ratio, N/r | 5.56:1, 198/m | 8.0:1, 200/m |
| Rope force at motor peak | 1,317 N | 1,328 N |
| Drum torque at motor peak | 37 Nm | 53 Nm |
| Stage-2 small-pulley torque | 16.2 Nm (rated 24.8) | **16.2 Nm, unchanged**: same belt tension |
| Load cells | 1 S-beam + 2 rod ends + stabiliser | none (see section 4) |

Renders: [`renders/00_compare_iso.png`](renders/00_compare_iso.png) and [`renders/00_compare_below.png`](renders/00_compare_below.png) show today's drive and the drum-direct drive from the same cameras.

**Why the gearing is safe.** Rope force × drum radius / pulley radius gives the same belt effective tension (575 N) as today, because the drum and its pulley grow together. Only the drum-shaft torque goes up, to 53 Nm. That's 34 MPa of shear on the Ø20 shaft. **Check that the 20 × 28 locking assembly is rated for at least 53 Nm with margin.** The size is still marked as assumed.

**Bolt-on drum bearing blocks (decision 2026-12-13: sensorless first, cells later).** The side plates now have a plain Ø60 window. Each 6204 sits in a 12 mm, 110 × 110 mm S355 block held by 4 × M8 on the plate's inner face. To add force sensing later, swap a block for one that hangs on a shear-beam cell, with a horizontal guide; the plates don't change. The bearing span drops from 124 to 100 mm. **Bearing loads are recalculated in `source/bearings.py` (`bearings_results.json`, `bearings_output.txt`).** My first estimate, that the belt-side bearing gets worse, was wrong. The belt pulls the drum up toward the intermediate shaft, and the rope pulls it down, so on the belt-side bearing they partly cancel. The worst bearing is the one at the other end, when the rope is near it.

The table assumes a belt pretension per strand of 0.6–1.0 × the belt's effective tension at motor peak, which is assumed, not measured. The bearing is a 6204-2RSH: C 13.5 kN, C0 6.55 kN ([RS 233-7116](https://uk.rs-online.com/web/p/ball-bearings/2337116)).

| Case | Today (124 mm span) | Drum-direct (100 mm span) |
|---|---|---|
| Worst bearing at peak 1,310 N | 1.13–1.23 kN (static SF 5.3–5.8) | 1.05–1.21 kN (SF 5.4–6.2) |
| Worst bearing at L3 3.9 kN, belt torque capped at motor peak | 3.05–3.15 kN (SF 2.1) | 2.60–2.76 kN (**SF 2.4–2.5**) |
| Worst bearing at L3, belt proportional to rope (conservative) | 3.28 kN (SF 2.0) | 3.00 kN (**SF 2.2**) |
| Shaft bending, Ø20, at L3 (conservative) | 186 MPa | 170 MPa |
| Bearing tilt from shaft bending, peak / L3 | 2.7′ / 8.0′ | 1.8′ / 5.2′ |
| L10 at a constant 992 N pull | 1.7–3.5 billion revs, 210–440 million reps | 1.8–4.0 billion revs, 330–710 million reps |

**Every value is the same or better.** The shorter span and the narrower rope window more than offset the larger belt-side overhang. The bearings are sized by the static L3 case, not by life. The 42CrMo4 shaft at 170 MPa is well under yield.

The tilt is within the 2–10 arcmin that deep-groove ball bearings usually tolerate. I'm quoting that range from memory, so check it in the bearing maker's catalogue. One rep is 0.7 m out and back, which is 5.6 drum revolutions on the Ø75 drum.

**Use an aluminium 72T pulley.** The drum-side pulley turns at drum speed, so its inertia appears at the rope as J/r². A steel 72T (Ø183) would add about 10 kg of felt mass. An aluminium one adds about 3 kg, which is less than today's steel 50T (about 6 kg, my estimate). This also matters for Q1, the felt-inertia measurement.

## 2. Fleet angle and travel (`source/fleet.py`, `fleet_results.json`)

The rope walks one groove pitch (5 mm) per drum turn. The first part that fixes it sideways is the swivel head's sheave or the platform carriage's sheave. Worst angle = atan(half the walk / drop), with that sheave centred on the working window.

| Option | Travel | Half-walk | Ratio | Platform, lowest stop (369 mm drop) | Swivel head, 361 / 450 mm drop |
|---|---|---|---|---|---|
| A: today's drum, full travel | 2.64 m | 37.5 mm | 5.56 | 5.8° | 5.9° / 4.8° |
| B: today's drum, rope cut to 9 wraps | 1.58 m | 22.5 mm | 5.56 | 3.5° | 3.6° / 2.9° |
| **C: Ø75 drum, 7 wraps (modelled)** | **1.76 m** | **17.5 mm** | **8.0** | **2.7°** (2.0° if the stop is raised 132 mm) | 2.8° / **2.2°** |
| D: Ø95 drum, 5 wraps | 1.57 m | 12.5 mm | 9.9 | 1.9° | 2.0° / 1.6° |

Limits for comparison: requirement M5 and [Ingersoll Rand](https://liftingsolutions.ingersollrand.com/en-us/winch-selection-support/fleet-angle-calculations) say 2° for a grooved drum. The [NSW rigging guide](https://www.nsw.gov.au/employment/dogging-and-rigging/guide/part-1-general-rigging-principles/lifting-equipment/winches-sheaves-and-purchases-flexible-steel-wire-rope/fleet-angles) allows up to 5°. Both are for **wire** rope. I found no published limit for HMPE rope on a grooved drum, so treat 2–3° as the working target and inspect for groove-flank wear.

- **Option B is the cheapest change**: no new gears, just a shorter rope. But 3.5° is well above 2°.
- **Option D** puts the small belt pulley at 29 Nm against its 24.8 Nm rating, or needs a third stage.
- **C is the compromise I modelled.** Raising the platform-lift stop by 132 mm brings the platform to 2.0°. That costs 132 mm of rope travel if the stop ball stays at a fixed point on the rope.

**Travel drops from 2.64 m to 1.76 m.** The virtual-flywheel spec keeps a hard limit 0.3 m before the last working wrap, so 1.46 m is usable. L5 (2.5 m) was always marked "assumed" (Q5). My estimates of the rope payout for your exercise list are about 0.5–0.7 m for squats, deadlifts and curls, and up to about 0.9 m for flies. Those are guesses, not measured. Measure your longest movement (a standing fly) before committing. If you need more than about 1.2 m plus overrun, use 9 wraps on the Ø75 drum (2.26 m, 2.9° at the head).

**Rope wear, honestly weighed.** Drum-direct removes two bends from every rep: the traverse sheave (D/d ≈ 10) and the load-cell sheave (D/d ≈ 16). Each rep runs the rope over them twice. In exchange it adds a fleet angle of up to 2.2–2.7°, where today's is near zero. Bending over small sheaves is a main wear mechanism for fibre rope, so I expect drum-direct to wear the rope no faster and probably slower. I can't put a number on it without the rope maker's data (Q2 is still open).

## 3. Swivel head and platform carriage on the drum-direct drive

**Swivel head** (`source/dd_head.py`, `cad/head/`). The swivel axis now sits under the centre of the drum's working window (X 7.5, Y −190).

- The **socket ring bolts straight under the new short bottom plate**, with 6 × M10. There are no hanger side plates.
- The cartridge is longer: the bearings are 180 mm apart instead of about 40. It drops the head sheave to 450 mm below the drum, which is the drop that gives 2.2°.
- The rope passes through the Ø60 hole in the plate and the Ø40 hollow shaft with 7–10 mm to spare at the worst wrap.
- **The open hanger problem is gone.** With the cartridge removed, the ring ends 232 mm below the drum, above the rack bracket (300 mm). Nothing hangs below the drive any more, so it clears the platform carriage at the lowest stop.
- The horizontal-pull exit is now **490 mm** below the drum, 92 mm higher than before. A row at about 1.0 m puts the drum at about 1.5 m.
- The only overlaps in the interference check are the intended joints (`cad/head/interference_output.txt`).

**Platform carriage** (`../carriage/source/carriage.py` with `DRIVE_EXIT=straight_from_drum`, `cad/platform/`). The carriage is unchanged and sits at X 7.5 under the drum. At the lowest stop, the drive's lowest part clears the carriage cheeks by 19 mm, as before.

**The bottom plate's large bending moment (1.57 kN·m) becomes smaller.** The socket now sits close under the drum, with no 190 mm-tall hanger, and the head is shorter overall. The plate still needs the FEA flagged earlier.

## 4. Is the load cell needed? (`source/sensing_sim.py`, `sensing_results.json`, `plots/sensing_*.png`)

The model builds on `../virtual-flywheel/source/sim.py`, using the same user model, scenarios and drive constants. It adds what that model left out:

- belt and bearing friction (15 N + 4% of the load, opposing motion, so η ≈ 0.96 for two synchronous stages; DOE quotes 98% per stage, see [DOE tip sheet](https://www1.eere.energy.gov/manufacturing/tech_assistance/pdfs/replace_vbelts_motor_systemts5.pdf))
- torque-constant error
- a 14-bit encoder with ±0.3° interpolation error
- 0.3 A of current noise

The options compared:

| Option | How the virtual flywheel gets its force |
|---|---|
| Load cell (today) | S-beam cell on the fixed sheave, 2 N noise, 100 Hz |
| Bearing-block cells | Cells under the drum bearings, after calibration. I assumed 1.5% gain and 5 N offset residual (pessimistic) |
| Observer feed-forward | Motor force + m̂·â, fed forward like the cell signal |
| **Motor force only** | The model is driven by the motor's own force (current) + a friction model. The model mass is set to m_v − m̂_drive, because the real drivetrain supplies its own inertia |
| Pure impedance ("speed tells the load") | F = (m_v − m_drive) × encoder acceleration |

### Results

Calibration ranges, Monte Carlo with 25 draws per scenario:

- **Uncalibrated:** Kt −8.8…+4% (±4% part tolerance, assumed, plus 0–40 K of magnet heating at −0.12%/K for sintered NdFeB, [A3](https://www.automate.org/industry-insights/what-you-need-to-know-about-magnets-to-specify-the-right-motor)); drivetrain inertia ±20%; no friction model.
- **Calibrated** (reference-mass test + motor thermistor): Kt ±1.5%, inertia ±5%, friction ±25%.

| Option | Felt mass vs load cell | App: peak force | App: mean power | Stable |
|---|---|---|---|---|
| Bearing-block cells | −2.4…+0.3% | +1.4…+2.3% | +1.9…+3.3% | yes |
| Observer feed-forward | **−48…+50%** (oscillates) | — | — | rejected |
| **Motor force only, calibrated** | **−3.2…+2.1%** | **−2.8…+1.7%** | **−3.9…+1.9%** | yes, all draws |
| Motor force only, uncalibrated | −3.0…+12% | −10.8…+2.9% | −12.3…+1.0% | yes, all draws |

The "App" columns are the force and power the phone would show. They're computed after the rep from the logged motor force and encoder, with zero-phase filtering. That's why they can include the inertia term that the real-time loop can't. The table covers the three normal scenarios. In the strong-user case (motor saturated) the felt mass isn't defined; the app numbers stay within ±3% calibrated.

**Pure impedance (your literal idea), stability check.** Loop gain at −180° must stay below 1. Shown with only a handle and hand on the rope (21 kg, the worst case), and a 1.5 ms delay:

| Felt mass | 3 Hz accel filter | 10 Hz | 30 Hz | Encoder-error ripple at 1 m/s (3 Hz / 10 Hz) |
|---|---|---|---|---|
| 150 kg | 0.11 | 0.36 | 1.0 | 15 / 47 N |
| 500 kg | 0.41 | **1.3** | **3.7** | 49 / 157 N |
| 1,000 kg | 0.83 | **2.7** | **7.5** | 98 / 314 N |

At heavy settings, the acceleration filter would have to be so slow (≤ 3 Hz) that the flywheel responds 50+ ms late, and it still ripples by about 100 N. This matches the known limit of impedance control for rendering heavy inertia ([Keemink et al. 2018](https://research.utwente.nl/en/publications/admittance-control-for-physical-human-robot-interaction/)). The "motor force" scheme avoids the problem, because it never multiplies an acceleration by a big mass in real time.

**The observer variant oscillated** in this model. It feeds an encoder-derived acceleration back with lag. Reaction-force observers do work in the literature, but their robustness depends on how well the plant is identified ([Sariyildiz & Ohnishi 2014](https://ro.uow.edu.au/eispapers/6761)). I don't recommend it for real-time control here; use it only after the rep, for analytics.

### Paired machines (230+ kg on one bar)

Weight mode, steady pull, two machines with independent calibration errors, 4,000 draws:

| Calibration | Set force | Mismatch p50 / p95 | PL3 limit | Meets PL3 |
|---|---|---|---|---|
| Calibrated | 200 N | 4 / 10 N | 10 N | 94% |
| Calibrated | 500 N | 7 / 18 N | 10 N | 70% |
| Calibrated | 1,000 N | 12 / 34 N | 20 N | 75% |
| Uncalibrated | 1,000 N | 39 / 103 N | 20 N | 27% |

So sensorless pairing holds about **±3.5% (p95)** after calibration, against PL3's 2%. A reasonable question is whether 2% is the right target:

- In virtual-flywheel paired mode, both machines already follow one shared speed reference (PL4 keeps the bar level).
- 34 N per side at a 2 kN total is a 1.7% left-right difference.
- A person's own left-right strength asymmetry is usually larger than that.

That last point is a judgement, not a measured fact. Q8 (bench-test matching with a bar) is still the real test.

### What a load cell would still give you

- **Independent force for pairing.** A calibrated cell gets to well under 1%, so PL3 is met with margin.
- **Drift immunity.** Kt changes with motor temperature, and belt friction changes with tension and wear. Tonal's patent notes that cell + motor estimate together correct "for drift from temperature and age and for friction" ([US12179055](https://patents.google.com/patent/US12179055)).
- **A cross-check channel.** The current spec faults if cell and motor disagree by more than 15%. Without a cell, the remaining checks are the encoder and current: tracking watchdog, rope-slack and handle-release detection. Force can't exceed what the motor's current limit allows, so a missing cell can't cause over-force.

### Not needed any more without the level-wind

The TR10 level-wind screw cost about 106 N of rope-equivalent friction (41 N with a ball screw), and that friction changes sign with direction. A sensorless estimate on today's drive would be much worse. **Drum-direct and sensorless go together.**

## 5. Recommendation

1. **Build the prototype drum-direct (option C) and sensorless.** Use the motor-force scheme for the virtual flywheel, and weight mode from the motor model. Calibrate once by lifting and lowering a known mass (for example 20 kg and 50 kg) at a steady speed. Up and down give Kt·η and Coulomb friction. Read the motor thermistor for Kt drift. This is free, and the single prototype doesn't need pairing yet.
2. **Done (you chose this): the drum bearings are now bolt-on housings rather than line-bored plates**, so that cells can be added under them later without a redesign. Add them only if the pairing bench test (Q8) shows the sensorless mismatch is too large. With a horizontal-ish belt this is a cheap retrofit. The stage-2 belt pulls at 80° here, so its hub load (about 0.035 × T vertical after calibration) needs calibrating out.
3. **Decide whether PL3 stays at 2%.** If yes, plan on bearing-block cells for the paired build. If about 4% / 20 N is acceptable, no cell is needed at all.

## Files

| File | What it is |
|---|---|
| `source/fleet.py` → `fleet_results.json` | Fleet angle, travel, gearing for drum options A–D |
| `source/bearings.py` → `bearings_results.json`, `bearings_output.txt` | Drum bearing loads, static SF, L10, shaft bending and tilt, today vs drum-direct |
| `source/sensing_sim.py` → `sensing_results.json`, `sensing_output.txt`, `plots/sensing_01..04.png` | Force-sensing simulation, Monte Carlo, pairing, impedance stability |
| `source/dd_build.py` → `cad/drive/trainer_machine_drum_direct.step`, `part_count.json` | Drum-direct drive (the source of truth is `../trainer-drivetrain/source/assembly.py`, `ROPE_PATH=drum_direct`) |
| `source/dd_head.py`, `dd_head_interfere.py` → `cad/head/` | Swivel head adapted to the drum-direct drive |
| `cad/platform/` | Platform carriage layout, built by `../carriage/source/carriage.py` with `DRIVE_EXIT=straight_from_drum` |
| `source/dd_render.py` → `renders/` | Comparison and layout renders (needs libosmesa6 for off-screen VTK) |

Rebuild: from `drum-direct/source`, run `python3 fleet.py`, `python3 sensing_sim.py`, `python3 dd_build.py`, `python3 dd_head.py` and `python3 dd_render.py`. For the platform layout, run `DRIVE_EXIT=straight_from_drum CARRIAGE_OUT=../cad/platform python3 ../../carriage/source/carriage.py`. The default drive (`ROPE_PATH` unset) is unchanged: same 110 parts, same volume.

## Open items

- Measure the longest rope payout in your exercise list (Q5). This sets the wrap count.
- Get the rope maker's groove and fleet guidance for HMPE (Q2).
- Locking-assembly torque rating at 53 Nm; 680-8M-30 belt availability; aluminium 72T pulley.
- Bench: Kt and friction calibration repeatability over a warm-up. That spread is what decides pairing (section 4).
- The virtual-flywheel spec (`../virtual-flywheel/README.md`) still describes load-cell admittance. Update it if you choose sensorless.
