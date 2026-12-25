# Trainer drive module: parametric CAD (one machine)

Concept-level CAD of one machine: M8325s motor, two-stage belt reduction, Ø51 mm drum on a Ø20 mm shaft, rope path with a level-wind and a load-cell sheave, a rope exit straight down to the platform carriage (no output arm, no fairlead), the rack bracket, the electronics tray with printable brackets, a fused, switched C14 mains inlet in an earthed box, and a hardwired e-stop chain (contactor, link port, pendant). It is built from the requirements doc ([Motorized Flywheel Trainer: Requirements & Sizing](https://claude.ai/artifact/YNdUnUiY661h64oEfWomXs)) and catalogue dimensions. It is ready for layout and design review, **not for fabrication**: shafts, plates and the rack interface still need detailing and FEA.

As of 2026-12-13 (e-stop chain added). All dimensions are in mm.

## Files

| File | What it is |
|---|---|
| `trainer_machine_assembly.step` | Full assembly, 110 named parts, named and coloured. Opens in Fusion 360, FreeCAD, Onshape and SolidWorks |
| `stl_printed/*.stl`, `*.step` | 5 printable brackets (below) |
| `renders/*.png` | 14 preview images (08 and 09 mains entry; 10 to 14 e-stop chain, 13 and 14 are the wiring diagrams, also as `.svg`) |
| `estop_parts.step` | Off-drive e-stop parts: pendant, link cable with crossover junction, solo shorting plug |
| `source/assembly.py` | The model. Edit the `P = dict(...)` block at the top, then run `python3 assembly.py` (CadQuery 2.x) |
| `source/printed.py`, `parts.py` | Printed-bracket and catalogue-part generators |
| `source/checks.py`, `checks_output.txt` | Hand calculations behind the numbers below |
| `source/mains_checks.py`, `mains_checks_output.txt` | Mains-entry sizing (inlet, fuse, touch current) and clearances from the inlet to moving parts and the rope |
| `source/estop.py`, `wiring.py`, `estop_checks.py`, `estop_checks_output.txt` | E-stop parts, wiring diagrams, loop and precharge budget, clearances |
| `source/interfere.py` | Pairwise interference check. The only overlaps left are intended joints: pins in eyes, rail and carriage, rope in grooves |
| `parameters_used.json` | Parameters and derived geometry (centre distances, ratio, bearing span) |

Axes: X runs along the drum shaft (parallel to the rack face), −Y points toward the user, +Z is up. The upright's centre is at X = Y = 0.

## What is in the assembly

**Drive train (gear side, +X)**
- M8325s motor, Ø92 × 46.5 mm. The stator bolts with M4 on PCD 40 to the 12 mm motor plate (O). The 18T pulley bolts to the rotor's M3 PCD 31 face. A Ø10 stub on that pulley runs in a 6000-2RS in the outboard bridge plate (B), so belt pull isn't carried only by the motor's own bearings.
- Stage 1: HTD 5M, 25 mm, 18T → 44T, belt 375-5M-25 (C ≈ 108 mm).
- Stage 2: HTD 8M, 30 mm, 22T → 50T, belt 576-8M-30 (C ≈ 139 mm).
- Total **5.56:1**. The intermediate shaft is Ø20 on 6004-2RS bearings in plates R and B.
- Drum shaft: Ø20, 42CrMo4 QT, on 6204-2RS bearings line-bored into side plates L and R. Bearing span is 124 mm.
- Drum: Ø51 root, 90 mm grooved (15 working + 3 dead wraps at 5 mm pitch), 5 mm UHMWPE rope. Held by a keyless locking assembly, about 20 × 28 mm (size assumed).

**Rope path**: drum → level-wind traverse sheave (Ø51 tread, on an MGN12H carriage, driven by a TR10×2 screw at 2.5 rev per drum rev through a 3M 40T:16T belt) → fixed load-cell sheave (Ø81 tread, 90° wrap, 500 kg S-beam cell on M12 rod ends plus a two-force stabiliser link) → straight down to the platform carriage (`../carriage/`) → handle.

**Rope exit (changed 2026-12-13 at your request): straight down to the carriage.** The load-cell sheave now lies in the XZ plane, with its axle along Y and its centre at X −260 (moved from −200). The rope arrives along −X over the top, wraps 90° and leaves **vertically downward** at X = −303, Y = −178, 316 mm below the drum, to the fixed sheave block on the platform. The front plate, the 4-roller fairlead, the bump stop and the handle are gone; the stop ball now lands on the carriage. The wrap is still 90°, so the cell still sees T × √2 along its axis.

- **Cell placement.** The cell reacts the resultant along (+1, 0, +1). In the rope plane, that line runs straight into the incoming rope, so the cell sits 45 mm behind the plane (+Y), parallel to the resultant. A link along the force direction carries the whole force component in that direction when every other link is perpendicular to it, so the reading doesn't change. The offset creates a small moment, which goes into the stabiliser link and the yoke guides. Those guides are still to be detailed (concept only).
- **Why the sheave moved 60 mm to −X.** At X −200, the cell's anchor bracket on the bottom plate would have hit the level-wind screw support at X −112.

**Rack** (redrawn 2026-12-22 for the measured rack, rev C 2026-12-24 with paint protection: 75 mm over the paint, 50 mm hole pitch): welded S355 bracket, 10 mm front plate and two 8 mm sides, wrapping three sides of the upright. Two Ø25 pins sit 4 hole pitches (200 mm) apart. A bolted rear bar with an M12 push screw and a swivel plastic pad stops rattle (R1, R2). The inner side faces carry a 0.5 mm self-adhesive liner. The geometry is in `source/rack_bracket.py`, shared with the yo-yo; the cut files, weld drawing and strength check are in `../yoyo/`.

**Electronics tray** (4 mm aluminium, −X side, on standoffs 82 mm out from plate L):

| Part | Dimensions used | Source |
|---|---|---|
| Mean Well LRS-600N2-48 | 225 × 124 × 41, 0.95 kg, own fan; bolts to the tray through its 4 bottom M4 holes | [Mean Well spec](https://www.meanwell.com/Upload/PDF/LRS-600N2/LRS-600N2-SPEC.PDF) |
| ODrive Pro + heat spreader | 64 × 51 × 17.5 board; spreader M4 on 60 × 60 (68 × 68 plate assumed) | [ODrive Pro datasheet](https://docs.odriverobotics.com/v/latest/hardware/pro-datasheet.html) |
| ODrive Regen Clamp + spreader | 66 × 50 × 15.3 board; spreader M4 on 70 × 70 | [Regen Clamp datasheet](https://docs.odriverobotics.com/v/latest/hardware/regen-clamp-datasheet.html) |
| Arcol HS300 2 Ω resistor | Body 127.7 × 41.8 × 45.5, fixing centres 104 × 59. Mounted on the **outer face of plate L**, which acts as its heatsink | [Rapid listing](https://rapidonline.com/300w-arcol-power-resistor-aluminium-clad-hs-series-517876) |
| Teensy 4.1 + 24-bit ADC | 61 × 18; ADC board 50 × 40 placeholder | Teensy: PJRC; ADC: assumed |
| 40 mm fan (ODrive), 80 mm fan (motor), 48→12 V DC-DC, DIN rail with fuse and terminals | Generic | Placeholders |
| Schurter DD11.0121.1111 C14 inlet, 2-pole switch, 2-pole fuse (T10AH) | Cut-out 28.1 × 47.1, 10 A / 250 VAC, in a 1.5 mm Al box 82 × 100 × 50 | [Schurter DD11](https://www.schurter.com/datasheet/DD11); see "Mains inlet" below |

**Printable brackets** (`stl_printed/`, PETG or ASA; none of them carries mains any more):

| Bracket | Holds | Mounting |
|---|---|---|
| `odrive_fan_shroud` | 40 mm fan over the ODrive Pro, with side exhaust slots | M4 feet on 90 × 56 |
| `regen_clamp_cover` | Finger guard and air guide over the clamp's 48 V terminals | M4 feet on 100 × 100 |
| `mcu_adc_carrier` | Teensy cradle (it has no mounting holes), 4 × M3 ADC standoffs (40 × 30 assumed), cable-tie slots | M4 on 98 × 52 |
| `motor_fan_duct` | 80 mm fan (M4 on 71.5) aimed at the motor can | M5 tab to plate O |
| `lv_connector_panel` | L-bracket facing the rack (SELV only): M12 12-pin link port, M12 8-pin pendant port, M8 carriage-sensor port, 8 mm status LED. 48 × 72 face, 4 mm; replaced the GX16 version on 2026-12-13 | 2 × M4 to the tray |

## Mains inlet (added 2026-12-12)

**What's in the model:** a **Schurter DD11.0121.1111** power-entry module in an earthed, folded 1.5 mm aluminium box on the tray. The module is an IEC 60320 C14 inlet (the "PC power socket") with a 2-pole rocker switch and a 2-pole 5 × 20 mm fuse holder. The inlet faces **+Y, toward the rack**. An M16 cable gland on top takes the mains cable to the PSU, an M4 PE stud bonds the box to the tray, and the low-voltage connectors moved to their own bracket (`lv_connector_panel`) below the box.

**Why the old `iec_panel` was replaced, not reused:** it sat flat on the tray's outer face with its "rear shroud" pointing outward. A plug had nowhere to go, the inlet terminals faced away from the shroud, and the panel was printed plastic carrying mains next to SELV connectors. A metal box that is bonded to PE, closed with a tool-removable lid and holds only mains fixes all four problems.

| Choice | Evidence | Result |
|---|---|---|
| Inlet rating | LRS-600N2-48 draws **7.5 A typ at 230 VAC** (12 A at 115 VAC), with **60 A cold-start inrush** ([Mean Well spec](https://www.meanwell.com/Upload/PDF/LRS-600N2/LRS-600N2-SPEC.PDF)). DD11 is rated 10 A / 250 VAC ([Schurter DD11](https://www.schurter.com/datasheet/DD11)). | 75 % of the inlet rating, so a C14 is enough and a 16 A C20 isn't needed. The margin is real but not huge: 7.5 A × 230 V = 1.7 kVA against about 650 W of real input, which implies a power factor near 0.4, so the PSU appears to have no active PFC. |
| Fuse | Schurter SPT 5 × 20, T10A H, 0001.2514: 70 mV typ / 100 mV max drop, pre-arc ≥ 10 ms at 10 × In, 1,000 A breaking at 250 VAC ([datasheet](https://www.farnell.com/datasheets/1832501.pdf)). | **T10AH in both poles.** At 7.5 A each fuse dissipates about 0.4–0.6 W, against 1.6 W per pole allowed in the DD11 holder. Inrush is 6 × In, inside the time-lag curve. A T8A would run at 94 % of rating continuously; T10A also matches the 10 A inlet and cord. The fuse drawer is ordered separately. |
| 2-pole switch and 2-pole fuse | A Schuko plug can go in either way round, so "line" can arrive on either pin. | The switch disconnects both conductors, and whichever conductor is live is fused. Cost difference is nil within the DD11 range. |
| No EMI filter | The PSU already has <2 mA leakage. IEC 62368-1 caps protective-conductor current at 3.5 mA for plug-connected (type A) equipment (quoted from memory, not from a fetched copy of the standard), which leaves 1.5 mA for a filter's Y capacitors. I couldn't confirm the LRS-600N2's conducted-emission class from the datasheet page I could read. | **Unfiltered by default.** If the finished machine fails a conducted-emission check, Schurter's KD series is the filtered option in a similar envelope. A filter adds leakage and isn't a safety part. |
| Cut-out | 28.1 × 47.1 mm ([DigiKey listing](https://www.digikey.com/en/products/detail/schurter-inc/DD11-0121-1111/1646868)), matching the toleranced 47.1 in Schurter's drawing. Screw-on front mount, panel up to 8 mm. | Modelled. The **65 mm screw pitch** is my reading of the drawing's toleranced dimension. **Check it against the PDF drawing before cutting metal.** |

**Placement and clearances** (from `mains_checks.py`): the inlet box is at X −154…−204, Y −142…−60, Z −45…55. The nearest moving part is the drum shaft, **78 mm** away through side plate L. The rope is 168 mm away. The vertical rope drop proposed by the carriage concept (X −243, Y −178, below Z −273) is **234 mm** away, so turning the load-cell sheave later won't clash with the inlet. Nothing overlaps; the only contact is the PE stud passing through the tray, which is intended. The plug enters from the rack side, so the cord runs back to the upright and can be tied to the rack bracket. **Leave a service loop**, because the drive moves up and down on its roller.

**Mains safety basics that the model only partly covers:**
1. **Protective earth.** Run green/yellow from the inlet's PE tab to the M4 PE stud, then from the stud to the PSU's FG terminal and to side plate L. Use ring terminals and serrated washers, with nothing else clamped on the PE stud. Bare-metal contact matters, because **anodised aluminium is an insulator**, so mask or scrape the anodising at every bond. The whole frame (plates, motor, tray) must be bonded, not just the box. Measure frame-to-PE-pin resistance at 0.1 Ω or less with a low-ohm meter. That's the IEC 60335-1 limit for appliances; I'm quoting it from memory, so check your local standard.
2. **Wiring.** Use 1.0 mm² H05V-K (or 18 AWG UL1015) with fully insulated 4.8 mm receptacles on the inlet tabs. Fit a 10 A C13 cord set (H05VV-F 3 × 1.0 mm²).
3. **The PSU has a 115/230 V selector switch** (same spec sheet). Set it to 230 V **before** first power-up and label it; on 115 V the PSU will be destroyed at 230 V.
4. **The PSU's AC terminals and the rest of the tray are still open.** Belt guards and a cover are already listed as not modelled. For mains, the electronics cover is mandatory, not optional: nothing live may be reachable without a tool. The cover is the next piece to model.
5. The DD11 pins are rated to 70 °C. The box sits beside the regen-clamp cover and below the PSU, not in the resistor's heat path (that's on plate L's other face). Still, check the box temperature after a long heavy session.

## E-stop chain (added 2026-12-13)

Settings and mode selection live in the phone app. The only extra hardware is a **hardwired emergency stop that works without the phone, the app or the Teensy**. When two machines are paired, both stop if either button is pressed. Wiring diagrams: `renders/13_estop_loops.png` (both machines) and `renders/14_power_and_control.png` (one machine).

**Why a contactor and not the ODrive's ENABLE pin.** ENABLE is a firmware input. ODrive's documentation says it "is not intended as an E-Stop" ([ODrive docs](https://docs.odriverobotics.com/v/latest/manual/error-enable.html)), and the [Pro datasheet](https://docs.odriverobotics.com/v/latest/hardware/pro-datasheet.html) lists no STO input. So the e-stop removes power. Contacts on the motor phases are not recommended, because breaking motor current causes inductive kickback ([ODrive forum](https://discourse.odriverobotics.com/t/e-stops-and-odrive/12963)). The cut is therefore a **DC contactor in the 48 V feed**, with precharge.

**What a stop does** (IEC 60204-1, stop category 0)
- Every button has **two 2-NC contact blocks**: OWN for its own machine's loop, P for the partner's loop.
- Each machine powers **only its own** dual-channel loop, and that loop runs through **both** buttons. Pressing either button therefore opens both machines' loops. A machine that is switched off can't keep its partner running, because its contacts are passive and it supplies no loop current.
- **ch1** goes to K1, a force-guided relay. K1 drops, and its NO contact removes the coil power of **KM1**, the DC contactor. This happens whatever the Teensy does. A diode + zener suppressor gives 8–20 ms drop-out; a bare diode gives about 50 ms (Albright SW80 data).
- **ch2** goes to an opto input on the Teensy, which sets the ODrive to IDLE at once and logs the stop.
- Torque is removed and the rope goes slack. A cable trainer has no real stored mass to brake (a virtual flywheel is only software), so category 0 is the right stop.

**Restart.** Releasing the button never restarts the machine; you reset it in the app. The sequence is:
1. Both loops are closed, K1 is pulled in and K1's NC mirror is open.
2. KM1's aux contact must read **open**. If it reads closed, the contactor has welded and the Teensy refuses to start.
3. Precharge runs through K2 and 22 Ω until the ODrive reports Vbus ≥ 90 %.
4. KM1 closes, its aux confirms it, and K2 opens.
5. The carriage is locked, so ENABLE goes high.

The Teensy can only *remove* KM1's coil power (Q1 is in series after K1). It can never bypass the loop.

**The Regen Clamp is on the ODrive side of KM1.** If the user is still pulling the rope when KM1 opens, the motor can generate above the bus voltage. At 48 V a 100 KV motor reaches that at about 4,800 rpm, which is about 2.5 m/s of rope through the 5.56:1 drive at r = 28 mm. That's within the 2.9 m/s overrun seen in the virtual-flywheel sim. The clamp keeps absorbing this energy instead of letting it pump the ODrive's capacitors.

**Connectors** (all on the `lv_connector_panel`, facing the rack):

| Port | Type | Pins |
|---|---|---|
| Link | M12 A-coded **12-pin**, PG9 front-mount, female | 1/2 own ch1 out/return · 3/4 own ch2 out/return · 5/6 partner ch1 through this machine's P block · 7/8 partner ch2 · 9 CAN_H · 10 CAN_L · 11 CAN_GND (0 V) · 12 LINK_SENSE |
| Pendant | M12 A-coded **8-pin**, PG9 front-mount, female | 1-2 OWN ch1 · 3-4 OWN ch2 · 5-6 P ch1 · 7-8 P ch2 |
| Carriage sensor | M8 3-pin | PNP inductive sensor under the carriage-lock plunger |
| LED | 8 mm | green = armed, red = stopped, flashing = reset needed |

The 8-pin and 12-pin A-coded inserts have different pin layouts, so the pendant can't be plugged into the link port. Check this on the parts you buy.

**The link cable carries the pairing too.** It is the Teensy's CAN2 bus (the Teensy 4.1 has [3 CAN ports](https://www.pjrc.com/store/teensy41.html); CAN1 stays on its own ODrive). So the two machines can only be paired when their e-stops are also linked. The cable is **male–male with a crossover**: A1–4 ↔ B5–8 and A5–8 ↔ B1–4; 9, 10 and 11 run straight through and 12 is not connected. Make it from two moulded 12-pin male cordsets joined in an IP67 inline junction where the pairs cross, or use field-wireable 12-pin plugs. Terminate CAN with 120 Ω on each Teensy.

**Running solo:** fit the yellow **shorting plug** in the link port. It bridges 1–2 and 3–4, so the own loop skips the partner, and 11–12, so LINK_SENSE reads low ("solo"). The port takes either the cable or the plug, never both. With nothing in the port the loop is open and the machine won't start. The app allows pairing only when LINK_SENSE reads high **and** the partner is seen on CAN2.

**Pendant:** an Eaton RMQ-Titan M22-class surface enclosure, 72 × 80 × 100 ([M22-PV/KC02/IY](https://res.cloudinary.com/sonepar-fr/raw/upload/s--88nzTSGb--/v1/documents/5584/Eaton-187798-M22-PV-CKC02-IY-en_GB.pdf), 2 NC). It has a 38 mm red-on-yellow pull-release mushroom ([ISO 13850 colours](https://www.pilz.com/en-GB/support/faq/standards/articles/180023)) and **a second 2-NC element added**. **Check that your enclosure takes two contact elements**; if not, use the two-hole M22-IY2. It connects through an M20 gland to a 5 m M12 8-pin cordset. Mount it on a post at the platform edge, at hand height and out of the rope's path, so you can reach it without letting go mid-rep or stepping across the rope.

**KM1 and precharge** sit on the **inner face of the tray**, in the 82 mm gap to plate L. They're wired through grommeted holes. KM1 clears plate L by 18 mm, the nearest moving part (drum bearing) by 55 mm and the load-cell anchor by 36 mm (`estop_checks_output.txt`). K1 (22.5 mm DIN) sits on the rail between the DC-DC and the terminal blocks, which were shortened by 20 mm.

| Part | Used | Source / status |
|---|---|---|
| KM1 | Albright **SW80C** class: 100 A interrupted / 125 A thermal, **600 A break at 48 V DC**, aux contact 2 A at 48 V, M8 studs, 12 V coil 7–13 W | [SW80 data](https://intellaparts.com/mm5/graphics/pdf/SW80.pdf), [SW80P data](https://cdn.shopify.com/s/files/1/0612/8493/files/SW80P-Data-Sheet.pdf). The sealed **SW80P has no aux contact option**, so use SW80A/C. Envelope 62 × 62 × 100 is **assumed**: check the drawing |
| K1 | Force-guided relay, 1 NO + 1 NC mirror (EN 61810-3), 12 V coil, 22.5 mm DIN | Coil about 60 mA **assumed** |
| K2 + R | 12 V ISO-mini relay; 22 Ω 25 W aluminium-clad resistor | Peak 2.2 A / 105 W for about 0.1 s (assumed 2 mF bus) |
| Connectors | M12 12-pin and 8-pin A-coded PG9 front-mount, M8 3-pin | Envelopes |

**Electrical budget** (`estop_checks.py`): KM1's coil current (0.6–1.1 A at 12 V) flows only through K1's contact and Q1, **never through the loops or the M12 pins**. The loops carry only K1's coil (about 60 mA) and the opto (10 mA). Over the worst-case 30 m loop (two 5 m pendants and the 5 m link, out and back) on 0.5 mm² wire, the drop is 0.07 V. Precharge: 22 Ω × the assumed 2 mF gives τ ≈ 44 ms and 90 % in about 0.1 s, which is 2.3 J into the resistor. **The ODrive Pro's bus capacitance isn't in the datasheet I read.** Measure the Vbus rise, or ask ODrive, before trusting the 1 s precharge timeout.

**Carriage interlock:** the sensor's PNP output drives an opto whose output is **in series with** the Teensy's ENABLE line. An unlocked carriage holds ENABLE low even if the firmware asks for closed loop. It is a permissive, not part of the e-stop. Note that the ODrive's ENABLE can't abort calibration states, per the docs above.

**Required firmware rules (because the phone can crash or lock mid-set):** auto-unload when the rope goes below the calibrated range of motion, on a long pause at the bottom, and on inactivity, as Vitruvian and Voltra do ([Vitruvian modes](https://knowledge.vitruvianform.com/support/the-training-modes-explained), [Voltra safety](https://help.beyond-power.com/en/articles/14247143-basic-controls-navigation-and-safety)). If the app link drops, keep the current load but block any increase.

**This is not a certified safety function.** Weld detection through KM1's aux and K1's mirror covers the main failure a safety relay catches. If anyone else will use the machines, replace K1 with a certified dual-channel safety relay (Pilz PNOZ class) monitoring both channels.

## Design findings that change or challenge the requirements doc

1. **The 5:1 ratio gives about 9% less force than the doc says.** Rope tension acts at the rope centreline, r = 25.5 + 2.5 = 28 mm, not the 25.5 mm root radius the doc used. At 5:1, 5 Nm gives 893 N, not 980 N. **I used 5.56:1.** That gives 992 N continuous and 1,310 N peak, about 2.5 m/s no-load, and N/r = 198/m, the same as the doc's 196/m, so the felt-inertia estimate doesn't change.
2. **HTD 5M at 15 mm is too weak for stage 1.** It's rated about 4.8 Nm on a 16T pulley at low speed, below the motor's 6.6 Nm peak. 25 mm on 18T is rated 9.8 Nm (×1.5 at peak, ×2.0 continuous). Stage 2 sees 16 Nm, so it needs **HTD 8M, 30 mm** (22T rated 24.8 Nm, ×1.5). Source: [ContiTech HTD ratings](https://docs.rs-online.com/6f9c/0900766b803c5d9d.pdf), tables 36–40, at 100 rpm. Margins of ×1.5 at peak are acceptable only because L2 limits peak force to 3 s or less.
3. **The fleet angle (M5) is badly violated without a level-wind.** A fixed first sheave 200 mm from the drum gives a 12° fleet angle. The [NSW rigging guide](https://www.nsw.gov.au/employment/dogging-and-rigging/guide/part-1-general-rigging-principles/lifting-equipment/winches-sheaves-and-purchases-flexible-steel-wire-rope/fleet-angles) allows 5° on a grooved drum, with the first sheave at least 12 × half the drum width away, which is about 510 mm here. **I modelled a screw-driven level-wind.** This answers Q4 in principle, but it brings new problems:
   - The rope leaves the traverse sheave along the screw axis, so the screw carries the full rope tension (1.3 kN).
   - With a trapezoidal TR10×2 at about 35% efficiency, that friction costs about 3 Nm at the drum, roughly 106 N of rope force. A ball screw (lead 4, 20T:16T) cuts that to about 41 N. The load-cell loop hides it from the user, but it still costs motor torque and heat. **I recommend the ball screw.**
   - The screw sits 19 mm below the rope, so the MGN12H sees a 25 Nm pitch moment at L2 against its 37.5 Nm rating. At L3 that becomes 74 Nm, which exceeds it. **Upsize to MGN15 or HGH15 class, or use two rails.** Ratings: [MGN12H](https://www.lily-bearing.com/products/mgn12h1r95z0c/).
4. **The bearing span is 124 mm, not 120 (M1).** The extra 8 mm lets the traverse yoke and the drum flanges fit between the plates. Shaft at L3: von Mises stress 195 MPa. Safety factor to yield is 3.3 for 42CrMo4 QT, 1.7 for C45, and 1.2 for S235. **Keep 42CrMo4.**
5. **6204-2RS bearings instead of UCF204 flange units (M3).** Line-bored side plates keep the span at 124 mm. With UCF units mounted outside the plates, the span would be about 140 mm. The trade-off is that the two plates must be bored together, and the bearings aren't self-aligning. The R bearing sees about 3.4 kN at L3 including belt pull, against a static rating C0 of 6.55 kN (×1.95). Ratings: [6204-2RSH](https://uk.rs-online.com/web/p/ball-bearings/2337116), [6004-2RSH](https://ph.rs-online.com/web/p/ball-bearings/4420010).
6. **A Ø47 locking bush won't fit inside a Ø51 drum.** It would leave 2 mm of wall under the groove. I assumed a compact 20 × 28 locking assembly. Confirm a real part, or move the bush into a hub outside the grooved length.
7. **The ODrive Pro's current datasheet rates it 20 A in free air, 80 A continuous with active cooling, and 100 A peak for 3 s.** The doc says 70 A / 120 A. A fan on the ODrive is therefore **mandatory**, not optional; 60 A continuous and 80 A peak still fit within the new ratings. The Regen Clamp's 2 Ω resistor draws about 26 A at 52 V, which is above the clamp's 20 A free-air brake rating, so the clamp must be **mounted by its heat spreader to metal** (40 A rating).
8. **The HS300 resistor's 300 W rating assumes a 5,780 cm² heatsink** ([Rapid listing](https://rapidonline.com/300w-arcol-power-resistor-aluminium-clad-hs-series-517876)). I bolted it to plate L, which is 3 kg of aluminium. One 25 kJ heavy set warms the plate only about 9 K. My assumption for the average is about 140 W over a long heavy session; natural convection would let the plate approach +100 K, with a time constant of about 35 minutes. **Plan a fan or a finned heatsink for the resistor**, and keep the PT1000 derating from E5.
9. **Rack-mount moments with the downward exit (updated 2026-12-13).** The rope now always pulls straight down, at X −303, Y −178, relative to the upright's centre. At L3 (3.9 kN) that gives about 0.69 kN·m about the pin axis (178 mm lever), against 1.5 kN·m for a vertical pull at the old fairlead. That is about 3.5 kN per pin over the 200 mm spacing, from this moment alone. It also gives about 1.18 kN·m of sideways bending, because the drop line sits 303 mm to the side of the upright. With both moments and the module's weight, the bracket FEA (2026-12-22, `../yoyo/bracket_check_output.txt`) gives 9.5 kN on the most loaded pin bore for the straight-down pull, and a yield safety of 2.7 or more in the plates for any pull from 0° to 180°. The bottom plate and the new roller mount still need FEA. The roller mount's height lock must hold the full rope tension downward.
10. **Pull angles.** The fairlead is gone. Everything downstream of the cell is now the carriage sheave, which adds roughly 0.1–0.4% bearing loss plus an unmeasured rope-bending loss (see `../carriage/README.md`).

## Assumed or placeholder dimensions (check before you build)

- Rack hole pitch 50 mm and width 75 mm over the paint: measured 2026-12-22 (Q3). Still assumed: 3 mm wall, and holes on the side faces, so the pins run side to side.
- M8325s hole count: 4 assumed (the page gives only thread size and PCD). The motor has no shaft; the pulley bolts to the rotor face. Rotor inertia is still unknown (Q1).
- The ODrive Pro needs an encoder. The model shows a placeholder board inside plate O, behind the motor's magnet. Check which encoder the ODrive Pro supports with the M8325s magnet.
- Load cell: LC103B-500 class, about 61 × 51 × 20. The 90° wrap is preserved, but cell force now equals rope tension × 1.414 × (lever geometry). Calibrate with K2.
- Locking assembly 20 × 28, HS300 flange width (about 72 mm), DD11 screw pitch (65 mm read from the drawing) and body depth, ADC hole pattern, and the 672-3M level-wind belt (nearest standard length; it may need an idler).
- The turned load-cell mount is concept only: the yoke guides that take the offset moment, and the stabiliser geometry, need detailing.
- Belt guards and a full cover are not modelled. Both are needed before anyone else uses the machine.

## Sources

- [ODrive M8325s shop page](https://odriverobotics.com/shop/m8325s): Ø92, 46.5 mm height, M4 PCD 40, M3 PCD 31, 840 g
- [ODrive motors](https://docs.odriverobotics.com/v/latest/hardware/odrive-motors.html) and [forum](https://discourse.odriverobotics.com/t/m8325s-specifications/11435): Kt 0.083 Nm/A; 40 / 60 / 80 A
- [ODrive Pro datasheet](https://docs.odriverobotics.com/v/latest/hardware/pro-datasheet.html), [Regen Clamp datasheet](https://docs.odriverobotics.com/v/latest/hardware/regen-clamp-datasheet.html)
- [Mean Well LRS-600N2 spec](https://www.meanwell.com/Upload/PDF/LRS-600N2/LRS-600N2-SPEC.PDF)
- [Schurter DD11 datasheet](https://www.schurter.com/datasheet/DD11), [DD11.0121.1111 at DigiKey](https://www.digikey.com/en/products/detail/schurter-inc/DD11-0121-1111/1646868), [Schurter SPT 5×20 fuses](https://www.farnell.com/datasheets/1832501.pdf)
- [ContiTech HTD power ratings](https://docs.rs-online.com/6f9c/0900766b803c5d9d.pdf)
- [NSW fleet-angle guidance](https://www.nsw.gov.au/employment/dogging-and-rigging/guide/part-1-general-rigging-principles/lifting-equipment/winches-sheaves-and-purchases-flexible-steel-wire-rope/fleet-angles)
- [SKF 6204-2RSH](https://uk.rs-online.com/web/p/ball-bearings/2337116), [SKF 6004-2RSH](https://ph.rs-online.com/web/p/ball-bearings/4420010), [NTN UCF204](https://bearingfinder.ntnamericas.com/el/item/four-bolt-flange-unit-square-style/quare-flanged-unit-cast-housing-set-screw-ucf-type/ucf204)
- [MGN12H ratings](https://www.lily-bearing.com/products/mgn12h1r95z0c/), [Omega LC103B-500](https://www.dwyeromega.com/en-us/high-accuracy-stainless-steel-s-beam-load-cells/LC103B/p/LC103B-500), [Arcol HS300](https://rapidonline.com/300w-arcol-power-resistor-aluminium-clad-hs-series-517876)
