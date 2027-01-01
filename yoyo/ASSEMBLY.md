# Yo-yo module: ordering, assembly and commissioning (rev B, 2026-12-17)

The quantities are per machine. The part names match `BOM.md`, the DXF files in `dxf/`, the STEP files in `parts/` and the sheets in `drawings/yoyo_drawings.pdf`.

## 0. Before you order (check these first)

| Check | Why it matters | What to do |
|---|---|---|
| **UCF205 dimensions of the brand you buy** | Checked 2026-12-21 for NTN, FYH and norelem 24210-25205: 95 mm square, 70 mm bolt square, 12 mm holes, 27 mm housing, raceway centre 16 mm from the mounting face (A2), inner ring end 35.8 mm from it (A0). norelem's flange is 14 mm, not 13: M10 × 40 with the head inside still takes a full nut. The inner ring stands 8.8 mm proud of the housing, so the hub has a Ø40 × 5 relief | On arrival, measure mounting face to the set-screw end of the inner ring: expect 35.8 (±0.5). If it is more than 37.5, tell the thread before the hub is made |
| **MB 5 tab slot** | Checked 2026-12-21 (DIN 5406: tab 5 wide, f = 23): the tab reaches 2 mm into the 8 × 4 keyway, 2 mm clear of its floor, with 3 mm of side play | No change. At assembly, turn the washer in the nut's loosening direction until the tab touches the keyway wall, then bend the outer tab (removes the play) |
| **GN 617.1-8 pin projection** | The bracket assumes the pin reaches about 11 mm below the bracket. The datasheet's l2 = 7 may be the projection | If the pin is short, shim the bracket down, up to 4 mm (the hub flange clears it by 2 mm) |
| **Rack bracket** | The module uses the drive's bracket and its 4 × M10 pattern (x ±28, z 10 / −165) | **Rev C, 2026-12-24** (77 mm inside, for the side liner), for a 75 mm upright (over paint) with a 50 mm hole pitch: `drawings/pdf/W_rack_bracket_weldment.pdf`. The rack has holes on all four faces, so the push screw sits midway between two rear holes. Hole pitch confirmed 2026-12-23: 200 mm from the 1st to the 5th hole centre. Ready to order. Try it on the rack with both pins before hanging the module |
| **Shaft bar (rev B)** | The shaft is plain Ø25 h9 bar: the bearings' set-screw inserts and the circlip seat on it as-is | Order 42CrMo4+QT bright bar with a 3.1 certificate (28–34 HRC). Not C45 or mild steel (sizing 11). Check that your UCF205 maker accepts h9 |
| **Plate material at the service** | Waterjet cuts 12–20 mm 6082 cleanly. Laser cutting is fine for the steel parts | Order the aluminium plates by waterjet and the steel parts by laser |

## 1. What to send to whom

- **Waterjet / laser service:** every file in `dxf/` (1:1, mm, datum at the lower-left corner). The material and thickness are in each file name. Ask the service to **tap the face holes marked "M6 tapped"** if they offer it. The edge holes (E-numbers on the sheets) are post-ops; most services don't do them.
- **Laser service (rev B additions):** `fixed_friction_flange_t10_S355J2.dxf` and `pressure_plate_t8_S355J2.dxf` go with the other steel parts. The bore and key notch are one contour.
- **Lathe/mill (CNC service or a local turner):** `parts/shaft.step`, `strap_reel.step`, `disc_hub.step` and `strap_roller.step` (qty 2), plus the matching sheets of `drawings/yoyo_drawings.pdf`.
  - **Shaft:** send the shop the bar, or have it buy 42CrMo4+QT Ø25 h9. It only saws, threads, grooves and mills 3 keyways.
  - **Hub:** ask for the bore to be **turned to suit your shaft bar** (send the bar or a measured diameter).
  - **Same shop, two quick extra jobs:**
    - Ream the two laser-cut plates: fixed flange 25 H7, pressure plate 25 F7.
    - Skim their friction faces if they aren't flat to 0.05.
  - Tolerances and fits are on the sheets. Everything else is ISO 2768-mK.
- **Webbing sewing shop:** send `drawings/pdf/S_strap_sewing.pdf`. It asks for two plain sewn loops, one **sample pulled to break** (at least 7.7 kN) and a **proof load of 5.4 kN** on the finished strap (1.5 × the slip cap).
  - Fix the length L only after the module hangs on your rack: run a plain cord along the strap's path to the handle at the top of your **shortest** lift. Expect about 1.2 m. The strap clips straight to the handle for that lift.
  - No daisy chain: its pockets can be weaker than the slip cap. For longer lifts, add a bought ring chain between the strap and the handle (README section 5). No strap shortener or buckle either: they slip on bare Dyneema.
- **Post-ops** (yours, or a local shop's): tap the edge holes in the plates (M6 × 18: tap drill 5.0; M5 × 12: 4.2) and in the top tie (M8 × 18 at both ends, M5 × 14 on top). Do the lock bracket's 3 holes (M16 × 1.5 and 2 × Ø6.6). Bond the friction facings.

## 2. Sub-assemblies

1. **Friction faces:** degrease. Bond one D84/D44 lining annulus to the **inboard** face of the fixed flange and one to the **outboard** face of the pressure plate. Clamp them flat while the adhesive cures. Keep adhesive out of the bore and the keyway.
2. **Reel:** press the two PCM 252815 E bushes flush, one from each side. Lay the strap's anchor loop in the core groove and press the Ø6 × 32 dowel through flange, loop and flange (Loctite 638 on the two flange holes only). The loop must turn freely around the dowel, with webbing on both sides of it. Wind the strap on by hand so it leaves the **user side** (−Y) when the reel is fitted.
3. **Hub:** press the two Ø10 × 50 drive pins into the flange holes until 36 mm protrudes on the spigot side.
4. **Disc stack:** paint the discs, but keep paint out of the three holes. Put all five discs, one 10 mm ring and the cap on the spigot, fit the ball-lock pin, and measure the gap in front of the cap: about 3 mm, and 2 to 4 mm is normal because sheet thickness varies. Cut the foam ring (Ø68 / Ø41) about 2 mm thicker than the gap and bond it to the cap. **Changing discs:** the thickest disc goes on first. For every disc you leave off, put on its ring (10, 5 or 3 mm), after the discs. Never run without the rings: disc A alone could slide off the drive pins.

## 3. Shaft and slip pack (on the bench)

From the inboard end of the shaft:

1. Snap the **DIN 471 A25 circlip** into its groove from the outboard end (circlip pliers, sharp edge facing the fixed flange). Degrease the shaft, the flange bore and the 8 × 7 × 10 key. Coat **the whole bore and the key with Loctite 638** (the key alone is too short for the torque, `clutch_checks_output.txt`). Keep it off the friction face. Slide the fixed flange on from the inboard end, **friction face toward the inboard end**, until it sits against the circlip. Let it cure for 72 hours before you load it. It only comes off again with about 250 °C of heat, so do a dry trial fit first.
2. Slide the reel on (on its bushes).
3. File the 8 × 7 × 16 key to the step on `drawings/pdf/K_pressure_plate_key.pdf` and fit it, **high end toward the reel**, at the outboard end of the long keyway. A plain key would hit the disc springs. Slide the pressure plate on, facing the reel. It must slide freely on the key.
4. Fit 3 disc springs **in series**, alternating the cone direction: )( then ). The first spring's outer edge sits on the pressure plate.
5. Fit the MB 5 with its tab in the keyway, then thread the KM 5 on finger-tight.

## 4. Frame and bearings

1. Bolt the **outboard side plate**, **spine** and **bottom plate** together loosely. The bottom plate sits **between** the side plates, screwed through them into its ends. Use M6 × 30 through the 20 mm spine and M6 × 25 through the 12 mm side plates (a 30 would bottom in the hole).
2. Push the shaft's outboard end through the outboard plate's Ø60 hole, with the slip pack between the plates. Then fit the **inboard side plate**. Fit the top tie (2 × M8 × 25). Square the frame and tighten all the M6 screws.
3. Slide a UCF205 onto each shaft end and bolt it to the plate's outer face (M10 × 40, **heads inside the frame**, nuts outside: a nut inside would touch the clutch flange). Shift the shaft axially until the **strap sits centred over the 26 mm slot** (strap centre at X −303). Tighten the insert set screws to the bearing maker's torque, with Loctite 243.
4. **Hub:** fit the 8 × 7 × 22 key flush with the shaft's outboard end of the keyway, slide the hub on (its Ø40 relief faces the bearing and clears the inner ring end), and fit the M10 × 30 10.9 end bolt with its D20 × 2 washer (Loctite 243, 50 N·m). Turn the shaft by hand. Nothing may rub, and the reel must stay still when you hold the strap.

## 5. Setting and calibrating the slip pack

**Start:** tighten the KM 5 until the stack goes solid by hand, which is first contact. Then add **1.1 turns**: about 0.56 mm per spring, 2.9 kN of clamp, and about 65 N·m at μ 0.35 (`sizing_output.txt`, section 9).

**Calibrate.** μ varies by ±25 %, so the nut angle alone is only a starting point.

1. Take the discs off. Put the **calibration lever** on the spigot and drive pins, and secure it with the cap and ball-lock pin. The shaft lock must be **out**.
2. Tie the strap's handle end to a fixed floor anchor, with the strap fully unwound. The reel now can't turn in the winding direction.
3. Hang a weight in the D13 hole, on the side that would **wind the strap in**. Add weight until the shaft creeps.
   - **21.4 kg at 300 mm = 63 N·m.** If it slips earlier, tighten 1/6 turn and repeat. If it holds well past that, back off.
4. Bend the MB 5 tab into a KM 5 slot. Write the final nut angle on the top cover.
5. **Re-check every few months.** 0.5 mm of facing wear costs about 20 % of the torque.

## 6. Guards and covers

1. Guard ring onto the outboard plate face (4 × M6 × 10 into the tapped holes). The UCF housing sits in its Ø170 hole.
2. Lock bracket onto the plate (2 × M6 × 25), then screw the GN 617.1 into it. With the plunger released, the pin must drop into a hub hole by at least 5 mm when the shaft is turned. Shim the bracket if it doesn't.
3. Roll the drum strip (or have the service roll it). Rivet it to the ring tabs and close the seam. Fit 3 rivet nuts on the front tabs.
4. Fit the front cover (6 × M5) and the top cover (4 × M5).

## 7. On the rack

Prepare the bracket first (rev C):

- **Liner:** cut two pieces 86 × 328 mm from the 100 mm wide tape and round their corners. Degrease the inner side faces. Stick each piece from just off the front weld to just before the rear bar, 1 mm short of the top and bottom edges. Rub it down hard and leave it overnight. Cut the pin holes out about 2 mm larger all round, so the pins don't lift the edge. **Don't wrap the tape round the rear edge**: that is the edge that would catch and peel.
- **Sliding it on:** the first 28 mm at the rear of the side plates is bare steel, chamfered. Keep the bracket square to the upright and put masking tape on the upright's two front corners while you do it.
- **Push screw:** bolt the rear bar on behind the upright, screw the M12 in from behind, and snap the pad onto its ball in the gap. Tighten it finger-tight plus about 1/8 turn, then lock the jam nut. More preload loads the plastic pad for nothing.
- **Pins:** at least 96 mm from head to clip hole (the bracket is 93–93.5 mm wide outside). 1" (25.4 mm) pins leave less play than 25 mm ones.

1. Bolt the spine to the rack bracket (4 × M10 × 30 with 2 mm washers, into the bracket's tapped holes, 35 N·m, medium threadlocker). Don't use longer screws: they would press on the upright. The preload matters, because a loose bolt here would see the full strap swing on every rep.
2. **Platform work:** swap the platform carriage's rope sheave for a **strap roller** (same axle, same 6204s). Route the strap down through the bottom-plate slot and over the roller.
3. **Rows, flies and face pulls:** bolt the swivel-head hanger under the bottom plate (180-degree exit: the hanger must have the prong pattern X −329 / −270, `parts/hanger_arc180.step`) and swap its sheave for the second strap roller. Take the hanger off for platform work: it hangs about 200 mm below the module.
4. **Direct pulls with the 180-degree exit (README section 9):** take the hanger off. **The rack must be bolted to the platform or the floor first.** Stand in line with the strap (303 mm outboard of the upright centre). Check that the handle bumper is wider than 50 mm.

## 8. Commissioning

1. **No discs:** pull slowly by hand. The strap must track centred, leave the reel cleanly in both directions (it reverses at the bottom) and clear the slot edges.
2. **Disc A, then B:** do 10 easy reps. Listen for rubbing at the guard, bracket and covers.
3. **Strap length:** with the handle at full extension, the strap must be **fully unwound**. For longer lifts, add the ring chain and pick the ring that comes closest, then fine-tune with the module's height on the rack.
4. **Slip test** (2 people): with disc D on, spin up gently and brake hard with the hands on the strap. The discs should slip audibly instead of jerking the strap.
5. **Then the heavy settings.** Start every set with 2–3 sub-maximal spin-up reps.

## Inspection

- **Each session:** strap edges and sewing, the ball-lock pin seated, the lid knobs.
- **Monthly:** the slip torque (lever test), the UCF set screws, and the frame screws.
- **Replace the strap** at the first cut fibres or glazing, or every 12 months.
