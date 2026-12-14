# Yo-yo module rev A: cost estimate for one machine

Estimated 2026-12-14 for one non-motorized yo-yo module, built from the rev A package in this folder (BOM.csv, dxf/, parts/, drawings/). Prices are in EUR and **include VAT**, because shop prices are shown that way. NL VAT is 21 %. Nothing has been quoted or ordered.

## Total

| | Low | **Likely** | High |
|---|---:|---:|---:|
| **Module as in BOM.csv** | **€1,090** | **€1,730** | **€2,580** |

The likely figure is about €1.7k. The range is wide because the two biggest lines are my estimates, not instant quotes (see "How sure").

## Breakdown

| Category | Low | Likely | High | Share | Basis |
|---|---:|---:|---:|---:|---|
| CNC turned parts (shaft, fixed flange, pressure plate, reel, hub, 2 strap rollers) | 520 | 740 | 970 | 43 % | Estimate, see below |
| Bought parts (bearings, slip pack, pins, fasteners, strap, chemicals, spanner) | 218 | 338 | 521 | 20 % | Shop prices where found, else estimate |
| Laser-cut steel (discs A to E, spacer, cap, calibration lever, guard ring/lid/covers) + rolling and folding the guard drum (~38 kg) | 150 | 250 | 400 | 14 % | Estimate |
| Waterjet 6082 aluminium frame (2 side plates, 20 mm spine, bottom plate, lock bracket, top tie; ~14 kg) | 110 | 180 | 300 | 10 % | Estimate |
| Post-op drilling and tapping (~28 edge and face holes) | 20 | 80 | 150 | 5 % | Low = DIY with a set of taps; high = the cutting service does it |
| Powder coat (guards and covers) | 30 | 60 | 100 | 3 % | Estimate |
| Shipping (3 to 5 parcels, ~55 kg including 38 kg of steel) | 40 | 80 | 140 | 5 % | Estimate |
| **Total** | **1,088** | **1,728** | **2,581** | | |

### Bought parts, line by line (likely, incl. VAT)

| Item | Qty | Likely € | Source / basis |
|---|---:|---:|---|
| UCF205 flange unit | 2 | 54 | €20.52 each RS PRO ([RS](https://ie.rs-online.com/web/p/bearing-units/7508772)) to €26.85 SKF ([Memi](https://memi.ee/product/pukklaager-d-25mm-ucf-205-h-skf/)). Check that the A2 dimension matches the brand you buy |
| SKF KM 5 + 2 x MB 5 | 1+2 | 15 | KM 5 is €10.49 ([Klium](https://www.klium.be/en/skf-km-5-locknut-25-x-38-x-7-mm-m25x15-79750)); MB 5 estimated at €2 each |
| PCM 252815 E bush | 2 | 12 | Estimate |
| DIN 2093 B 50 x 25.4 x 2 | 4 | 8 | Estimate. Some dealers sell only packs of 100 ([ehorst](https://www.ehorst.de/en/Tellerfedern-DIN-2093-50x25-4x3-0-mm-1057592.html)), so buy from a retail seller |
| Friction lining sheet + 150 °C epoxy | | 35 | Estimate |
| Keys and dowels | 6 | 12 | Estimate |
| GN 617.1-8-AK plunger | 1 | 22 | £11.75 incl. VAT at [Cromwell](https://www.cromwell.co.uk/shop/materials-maintenance-and-standard-parts/indexing-plungers/gn617-1-8-ak-steel-indexing-plungers/p/GAN4255754E) (UK). EU dealers usually charge more |
| GN 113.2 ball-lock pin d10 | 1 | 30 | Estimate (€20 to €45) |
| Fasteners, rivets, rivet nuts, knobs | ~65 | 25 | Estimate |
| Dyneema webbing 20 mm, 3 m | 3 m | 21 | €4.90/m ([extremtextil](https://www.extremtextil.de/en/dyneema-webbing-100-dyneema-20mm.html)) + shipping |
| Sewing by a rigger or sailmaker + proof load | 1 | 50 | Estimate. Proof loading at a lift-gear test shop can add €50 to €100 |
| Carabiner EN 362, bumper | | 17 | Estimate |
| Loctite 243 + 638, HN 5 spanner | | 37 | Estimate. These are tools you keep |

### Basis for the CNC estimate

- Rates: European CNC turning is billed at about €75 to €125 an hour. Setup is 15 to 45 min per part, charged once, so at quantity 1 setup alone is about €120 a part. A simple one-off aluminium bracket costs about €80 ([Makerverse cost breakdown, 2026](https://www.makerverse.com/resources/cnc-manufacturing-costs-calculation/)).
- Per part (likely):

  | Part | Likely € |
  |---|---:|
  | Shaft (42CrMo4+QT, 3 milled keyways, k6/h6 seats) | 180 |
  | Hub (D125 bar, broached keyway, cross holes) | 170 |
  | Reel | 100 |
  | Pressure plate (broached keyway) | 80 |
  | Fixed flange | 70 |
  | 2 strap rollers | 140 |

- The shaft's k6 and h6 seats may push it to grinding, which is the high end.

### Basis for the cutting estimates

- One-off laser and waterjet parts are priced mostly by handling and machine time, not by material. For example, [Laserlokaal](https://laserlokaal.nl/en/pages/how-much-does-it-cost-to-have-my-design-produced) charges a €15 to €25 setup fee per material.
- Aluminium thicker than 8 mm is sawn or waterjet cut, not laser cut, at most sheet suppliers ([Aluminium op Maat brochure](https://www.aluminiumopmaat.nl/media/brochures/AOM_Brochure_2026.pdf)).

## How sure

- **Shop prices:** UCF205, KM 5, plunger and strap are from shop pages read today. The links are above.
- **Estimates:** the CNC, laser, waterjet, powder coat and shipping lines are mine, based on the rates above.
  - The real numbers come from uploading the files. Upload `dxf/` to an instant-quote cutter (e.g. 247TailorSteel, Laserboost) and `parts/*.step` with the PDF drawings to a CNC service (e.g. Xometry, Hubs, Fractory).
  - That takes about 15 minutes and needs an account, so I did not do it.
  - Expect the CNC quote to move the total most.

## Not included

| Item | Why |
|---|---|
| Rack bracket and its 4 x M10 bolts | It is the motor drive's part. If the yo-yo is built first, you need one anyway. It isn't priced here because it lives in trainer-drivetrain/ |
| Platform carriage and swivel head bodies (and the swivel head's 2 x 32010 X bearings) | They are separate assemblies. The 2 strap rollers that go in them **are** included above (CNC, ~€140) |
| 6204-2RS bearings for the strap rollers (4) | About €15 to €25 total; add them if you build the rollers now |
| Platform, handle, optional disc F | Not in the rev A BOM |
| Motor, belt stage, electronics | Not part of the non-motorized build |
| Your own tools beyond the HN 5 spanner; your labour | |

## Biggest drivers and cheaper swaps

1. **CNC turning is 43 % of the total.** These are the main ways to cut it:
   - Ask a local turner or a hobby machinist to make them from the PDF drawings. One-offs are often cheaper there than on instant-quote platforms.
   - Use an Asian online service (JLCCNC, PCBWay). This is often about 40–50 % less, but takes 2 to 4 weeks and adds import VAT and handling.
   - Leave the 2 strap rollers out of this order until you build the carriage or head. That saves about €140.
2. **Steel discs, about 38 kg.** Cutting is cheap, but shipping is heavy. A Dutch cutter with pickup saves most of the shipping.
3. **Aluminium frame.** The cheapest change is to make the frame from laser-cut S235 steel instead of waterjet-cut aluminium.
   - It would save about €60–100, and it would add about 25 kg.
   - It needs a model change (plate thicknesses and the tapped edge holes), so it is not a drop-in swap.
4. **Post-ops and powder coat.** Drilling and tapping the edge holes yourself, and painting instead of powder coating, saves about €100–150.

Doing all of these points 1, 2 and 4 together brings the likely total to roughly **€1,250–1,400**.
