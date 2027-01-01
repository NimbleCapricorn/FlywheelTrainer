# Yo-yo flywheel: staged sourcing plan

_Written 2026-12-14 in the project chat, saved 2026-12-15, updated for rev B 2026-12-17, and for the 180-degree strap exit 2026-12-19 (branch claude/project-thread-yhwn44, README section 9). Prices are estimates (see COST.md), not quotes._

## Round one as ordered (December 2026): unchanged by the 180-degree exit

None of these parts touch the frame or the strap exit, so **nothing in round one changes**.

| Item | Supplier | Note |
|---|---|---|
| 2 × UCF205 | ~~RS Hungary~~ Landefeld | RS cancelled (trade only). Order norelem **24210-25205** (cast iron, UC 205 insert); its dimensions match the model. Not 24264-01-25205 (plastic housing) |
| KM 5 locknut + MB 5 tab washers | ~~RS Hungary~~ eBay.de / any DIN 981 + DIN 5406 seller | RS cancelled. Landefeld's DIN 70852 / 70952 and DIN 1804 / 462 have no M25 × 1.5 size, so they can't replace these |
| Indexing plunger | Landefeld | norelem 03089-4308 (M16 × 1.5, Ø8, stroke 8, rest slot) as the GN 617.1 substitute; measure the pin projection (~10 mm) |
| DIN 471 A25 circlips, ball-lock pin | Landefeld | |
| Disc springs DIN 2093 50 × 25.4 × **2** | K&K (stainless 1.4310) | Landefeld has only 2.5 / 3 mm, which are too stiff; least-bad fallback is 3 × 2.5 in series with lever calibration |
| Shaft bar 1.7225 (42CrMo4) +QT, Ø25 h8 | Abrams / Premium Staal | |
| 3 m Dyneema strap, sewn and proof-loaded | as before | **More important now**: with the slot facing the user, a failed termination lets the free tail flail toward them (README section 9, item 4) |

**Round one closed 2026-12-21:** everything is ordered, the finished shaft from PCBWay included (no separate bar).

## Round two = the frame (month 2), status 2026-12-24

Order the 9 aluminium plates, the frame screws and 2 rack pins. **The rack bracket has a drawing (rev C, 2026-12-24: 77 mm inside, with paint protection)** for a 75 mm upright with a 50 mm hole pitch. The rack checks it depends on are done (2026-12-23), so it can be ordered.

- **Rack bracket:** ask for it as one welded part (`drawings/pdf/W_rack_bracket_weldment.pdf`, `parts/rack_bracket_weldment.step`, and the two cut files), plus the rear bar. If the shop doesn't weld, buy the laser-cut plates and take them with the drawing to a local certified welder. It carries your whole load, so it isn't a first welding project.
- **Use the cut files from this revision only.** `source/fastener_checks.py` found holes that ran into each other in the bottom plate and the top tie, screws that bottomed out, and a hub key that touched the bearing. All fixed 2026-12-21; the side plates, spine, bottom plate, top cover and top tie changed.
- **Rack pins:** 25 mm tractor top-link pins (category 2) with a spring or lynch clip do the job of 1" magpins for a few euros each. They need at least 96 mm from head to clip hole; the common 98, 100 and 110 mm sizes fit, 90 mm does not. Prefer 25.4 mm (1") over 25 mm: less play.
- **Paint protection:** igus tribo-tape A160-T-005-0100-G (1 m), one GN 632.1-M12-63 screw and two GN 631-21-9,4 pads.
- **Material:** keep 6082-T651. Online laser shops mostly offer 5754 instead, which has roughly a third of the yield strength.

## Round three = clutch, reel and hub (planned 2026-12-28)

About €400 likely (€235–600), see COST.md. Use the rev C drawings (2026-12-28): the hub, the reel and one key changed. In order of risk:

1. **Small parts, about €130.** They show whether the clutch goes together: 2 × PCM 252815 E bushes, keys 8 × 7 × 10 / 16 / 22, dowels 6 × 32 and 2 × 10 × 50, Loctite 638 (10 ml) and 243, HN 5 spanner, M10 × 30 10.9 with D20 washer, 3 mm friction lining.
2. **Two clutch plates, about €50.** Same steel as the rack bracket (S355J2, 10 and 8 mm), so ask the bracket shop to cut them in the same order. Ream them after the shaft is measured.
3. **Reel and hub, about €220, from one turning shop.** Order last: the hub's bore is made to the measured shaft, and its relief depends on the measured bearing. The hub needs a slotted blind keyway, so ask for that first.

The discs, guard and calibration lever are round four (next section).

## What is frozen and can be ordered early (2027-01-01)

Frozen means: no open check or later stage can change the part. None of the frozen steel parts takes long to make (shops quote days), so ordering them early saves a setup fee and a delivery, not time. The hub and reel set the date.

| Part | Frozen? | When |
|---|---|---|
| 2 clutch plates (cut, not reamed) | Yes. Cut files unchanged by rev C | With the rack bracket: same steel, same thicknesses |
| Friction lining Ø84 / Ø44 × 3, bushes, keys, dowels | Yes | February |
| Discs A to E, calibration lever | Yes. Unchanged since rev A. Open: whether you need disc E | With the spacer rings, about a month after the hub order |
| Spacer rings and cap | Only since 2027-01-01: 3 × 10, 2 × 5, 1 × 3 mm, cap 10 mm. The earlier single ring and 6 mm cap let disc A slide off the drive pins (`stack_check_output.txt`) | With the discs |
| Guard ring, lid, drum | Nearly. The ring bolts to the outboard side plate, so it is fixed once the frame is ordered. The drum's tabs depend on who rolls it | With or before the discs, never after |
| Reel | Nearly. It doesn't depend on the shaft, but wait until the strap sample shows that the sewn loop fits its groove | With the hub, March |
| Hub | No. The bore and the recess wait for the measured shaft and bearing. The outside (spigot Ø40, pins Ø10 on PCD 80) is fixed, because the discs are cut to it | March; ask for quotes now |
| ODrive Pro | The choice is fixed. The only part with a proven long wait: out of stock in the EU from April to at least the end of August 2026 | Once the yo-yo runs, about 4 months before the motor stage. Check stock every month |

## What the 180-degree exit adds or changes, and when

| Change | Goes into | Cost (my estimate) |
|---|---|---|
| Front cover becomes **2 strips of 10 mm 6082**, top cover becomes a **10 mm 6082 fork** (1.25 kg in total) | **Month 2 waterjet aluminium order**, with the other frame plates. Thicker than 8 mm, so waterjet or saw, not laser | +€25–50 |
| The 1.5 mm DC01 front and top covers drop out | Month 5 steel order (and powder coat) gets smaller | −€10–20 |
| Bottom plate, side plates, top cover and top tie have new cut files and hole positions | Month 2 order: just send the files on this branch, not the rev B ones | €0 |
| Fasteners: 10 × M5 × 20 cap screws instead of M5 × 10 buttons, plus 3 × M6 × 25 | **With the frame** (month 2): the frame can't be assembled without its screws | +€3 |
| ~~Rack anchoring~~ | Not needed: your rack is wall-mounted. Check that the wall anchors take a horizontal pull | €0 |
| **Rack pins with positive retention**: either option A, 2 × 1" lynch-pin rack pins (magpin style); or option B, 2 × `rack_pin_sleeve` for your 5/8" screw-on magpins (they already have nuts) (25 × 4.5 tube, Ø38 head) | **Month 2**, with the rack bracket | A: €15–30; B: €10–25 (tube + washer, or turned) |
| Swivel-head hanger with the new hole pattern (X −329 / −270, `parts/hanger_arc180.step`) | "Later" step with the strap rollers. Nothing is built yet, so just order this version | €0 |
| Handle bumper must stay wider than 50 mm (Ø60 is fine) | Month 5, unchanged | €0 |

**Net: roughly +€30–65**, mostly the thicker aluminium and the rack pins.



Monthly chunks work well for this machine. The rule that makes it work: **order by risk, not by assembly order.** Buy the cheap parts that can prove the drawings wrong first, and the expensive turned parts only after those checks pass.

## Start with quotes (free)

Upload the cut files to one laser service and send the turned parts to JLCCNC and one Polish shop. Quotes commit you to nothing, and they turn the ±40 % estimate into real numbers.

## Suggested sequence, at €200–300 a month

1. **Month 1, about €200: parts that de-risk the rest.** Buy the 2 UCF205 bearings, the KM5 locknut with its tab washers, the disc springs, the plunger, the ball-lock pin, and 3 m of Dyneema strap. Have the strap sewn and proof-loaded. This settles the open pre-order checks (bearing dimensions, tab slot, plunger pin length), and the strap is the main safety unknown. If anything doesn't match, only the drawings change, not metal you've already paid for.
2. **Month 2, about €200–250: the frame.** Get the rack bracket and the aluminium plates. Bolt it to your rack and mount the bearings. That's the first "lego" milestone.
3. **Months 3–4, about €500–550: the turned core and the small parts.** The shaft and hub come first, then the reel (about €360 at rev B prices). The two clutch plates are laser-cut now, so put them in the month 2 laser order or the month 5 steel order and have them reamed with the shaft. Add the remaining small bought parts the clutch needs, at about €130–150: the PCM bushes, friction lining and epoxy, keys and dowels, fasteners, Loctite and the HN 5 spanner. Assemble the slip clutch. You can't calibrate it yet, because the calibration lever is a steel part in the month 5 order.
4. **Month 5, about €250–300: the steel parts in one order.** That's all the discs, the guard, and the calibration lever. Add the carabiner and handle bumper. Calibrate the slip clutch with the lever, and then you can start training.
5. **Later: the strap rollers** for the carriage and swivel head.

So you'd be training around month 5, at about €1,250–1,400 (rev B). That assumes the cheaper Eastern European or China-CNC routes in COST.md, plus the rack bracket, which COST.md doesn't price. With Dutch online services it would be nearer €1,550–1,650.

## Caveats

- **Splitting costs money.** Every separate order adds shipping, plus a cutting setup fee of about €15–25 per material. Six small orders instead of three cost perhaps €150–250 more, roughly 10–15 %. Group orders by supplier type, and keep all the steel in one laser order.
- **Don't spin discs without the guard.** If the budget forces you to split month 5, buy the guard with the first discs, not after them.
- **"Two machines" needs a decision.** Two yo-yos can't share one bar the way the paired motor machines do, because nothing keeps them in sync. One yo-yo with all five discs already covers heavy squats, at about 1,360 kg of felt mass. Its later motor gives only about 0.8–1.2 kN, which makes it a poor pairing partner. So the second machine is probably the drum-direct motor drive, which shares the rack bracket and the carriage. Months 1–2 aren't wasted either way.

## Decided (2026-12-15)

One yo-yo plus a motor drive later, not two yo-yos.
