# Yo-yo module: cost estimate for one machine (rev A, updated for rev B)

Estimated 2026-12-14 for one non-motorized yo-yo module, built from the rev A package in this folder (BOM.csv, dxf/, parts/, drawings/). Prices are in EUR and **include VAT**, because shop prices are shown that way. NL VAT is 21 %. Nothing has been quoted or ordered.

## Total

| | Low | **Likely** | High |
|---|---:|---:|---:|
| **Module as in BOM.csv** | **€1,090** | **€1,730** | **€2,580** |

The likely figure is about €1.7k. The range is wide because the two biggest lines are my estimates, not instant quotes (see "How sure").

## Rev B update (2026-12-17): cheaper turned parts

Rev B makes three parts more cheaply:
- **Shaft:** plain 42CrMo4+QT Ø25 h9 bar, with a circlip in place of the shoulder and no pulley keyway.
- **Fixed flange and pressure plate:** laser-cut plates, reamed, instead of turned parts.

The reel and hub stay turned (README, "Rev B"). The tables further down are rev A, kept for the record. Rev B changes them like this:

| Line | Rev A likely | Rev B low / **likely** / high | Basis |
|---|---:|---|---|
| Shaft | 180 | 60 / **90** / 140 | Bar about €30 (42CrMo4 bright Ø25 h9 [€29.82 ex VAT](https://partao.com/kramp-sm2542crmo4k-kramp-bright-steel-42-crmo-4k-o-25h9-sm2542crmo4k.html)) plus about 1 h of saw, thread, groove and keyways. My estimate |
| Fixed flange + pressure plate | 150 | 30 / **50** / 90 | 2 small laser parts in the steel order, plus reaming, and skimming if needed. My estimate |
| Reel, hub, 2 rollers | 410 | unchanged | |
| **Turned parts total** | **740** | **390 / 550 / 720** | |
| Bought parts | 338 | +2 (2 × DIN 471 A25, [€1.18 each](https://www.kugellager-express.de/Retaining-ring-a25-for-shaft-25-mm-according-to-din471-made-of-spring-steel)) | Shop price |

| Route (all incl. VAT) | Rev A likely | **Rev B low / likely / high** |
|---|---:|---|
| A. NL / Western EU online services | 1,730 | **960 / 1,540 / 2,330** |
| B. Eastern European job shops | 1,240 | **660 / 1,120 / 1,750** |
| C. All made parts from China | 1,500 | **870 / 1,410 / 2,250** |
| D. China CNC + Eastern EU cutting | 1,260 | **680 / 1,170 / 1,870** |

How the rev B routes were scaled:
- In B–D the turned-part line was scaled by the same rev B/rev A ratio as A (about 0.74).
- In D the two plates move from the China CNC order to the EU laser order.
- The cheapest routes are still B and D, now about €1.1–1.2k.
- The optional welded hub (README) would save about €60 more. It isn't included.


## What is left to pay after round two (2026-12-28, Budapest)

Rounds one and two (shaft, bearings, springs, strap webbing, frame, bracket) are left out. EUR incl. VAT; 1 EUR = [365.65 Ft](https://www.globalhir.hu/2026/12/28/euro-arfolyam-ma-36565-forint-mnb-arfolyamok-december-28-hetfo-dollar-34227-ft-2026-12-28-11-56/). "Likely" for made parts lies between the Western and Eastern European estimates on this page.

| | Low | Likely | High | Basis |
|---|---:|---:|---:|---|
| **Round three: clutch, reel, hub** | **235** | **400** | **600** | |
| Hub and reel, turned | 115 | 220 | 325 | Estimate |
| 2 clutch plates, cut and reamed | 30 | 50 | 90 | Estimate |
| Small parts and delivery | 90 | 130 | 185 | About €45 is shop prices, the rest estimates |
| **Strap: sewing, sample test, length chain** | **80** | **130** | **230** | Loops [€9.75 each](https://www.slackshop.cz/en/webbing-sewing/), chain [€53.96](https://www.bergfreunde.de/metolius-pas-22-standschlinge/), the rest estimates |
| **Round four: discs, guard, lever** | **110** | **280** | **575** | |
| Discs, guard and lever, cut and rolled | 65 | 180 | 380 | Estimate |
| Paint or powder coat | 20 | 45 | 100 | Estimate |
| Carabiner, bumper, rivets, knobs, delivery | 25 | 55 | 95 | Estimate |
| **Total until you can train** | **425** | **810** | **1,405** | |

Not included: platform, carriage, swivel head and their strap rollers, and the later motor stage. Four ODrive items for that cost €566 without VAT, about €720 with 27 % VAT, on the [EU shop](https://eu.odriverobotics.com) (ODrive Pro 229, M8325s 149, regen clamp with 48 V supply from 149, encoder 39). Belt, pulleys, motor bracket and the e-stop parts come on top and aren't priced.

## 180-degree strap exit (2026-12-19)

The 180-degree exit (README section 9) changes the frame order only. The bought parts and turned parts are unchanged, so the Breakdown table below still holds, with these adjustments:
- **+€25–50** waterjet: two 10 mm 6082 front strips and a 10 mm 6082 top cover (1.25 kg) replace the 1.5 mm steel covers.
- **−€10–20** laser steel and powder coat: the two 1.5 mm covers drop out.
- **+€3** fasteners.
- **+€10–30** rack pins with positive retention (clevis pins + cotters, or sleeves for the 5/8" magpins you already own). No rack anchoring: the rack is wall-mounted.

Net: about **+€30–65**. All of these are my estimates.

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

---

# Scenarios: Eastern European or Chinese manufacturing (added 2026-12-14)

The question: is it cheaper to have the made parts produced in Eastern Europe (e.g. Poland, Czechia) or China and shipped to the Netherlands?

In every scenario the bought parts (bearings, slip pack, pins, fasteners, strap, chemicals, spanner) stay with EU shops at **€218 / €338 / €521**, as above. Shipping them from China saves little, and genuine SKF, GN and Dyneema parts are easy to source here. All figures are EUR, landed in NL, VAT included.

## Summary

| Scenario | Low | **Likely** | High | Lead time | Main risk |
|---|---:|---:|---:|---|---|
| A. Netherlands / Western EU online services (above) | 1,090 | **1,730** | 2,580 | 1–2 weeks | Price |
| B. Eastern European job shops (all made parts) | 740 | **1,240** | 1,930 | 2–4 weeks | Finding a shop that takes one-offs and answers in English; quotes are by email, not instant |
| C. All made parts from China | 940 | **1,500** | 2,390 | 2–3 weeks by air, 6–9 by sea | Shipping ~50 kg; steel discs may count as flat-rolled steel (safeguard duty); tolerances; certificates |
| D. Mixed: China CNC + Eastern EU cutting + EU bought parts | 750 | **1,260** | 2,010 | 2–3 weeks | CNC tolerances and certificates, from China only |

**B and D tie within the uncertainty, at about €1.25k.** Both are roughly €450–500 below A. C is the worst of the three alternatives, because it ships ~38 kg of steel discs and ~14 kg of aluminium plate from China.

The cheapest real-world route is probably **D or B, decided by two quotes**: a JLCCNC or PCBWay instant quote on `parts/*.step` + the PDF drawings, and one email quote from a Polish or Czech shop for the CNC parts.

## Rules that apply (checked 2026-12-14)

- **The EU €150 duty exemption ended on 1 July 2026.** Below €150 a flat €3 per declaration line applies to B2C parcels until 1 July 2028 ([EU Access2Markets](https://trade.ec.europa.eu/access-to-markets/en/news/eu-applies-eu3-customs-duty-item-low-value-e-commerce-consignments)). This order is far above €150, so normal tariff duty and **21 % import VAT** apply on goods + freight + duty.
- **Who pays the duty and VAT.**
  - JLCCNC offers DDP, where it collects VAT, duty and the carrier's disbursement fee at checkout.
  - Without DDP, the courier charges you on delivery, plus a disbursement fee ([JLCCNC EU customs FAQ](https://jlccnc.com/help/article/eu-customs-reform-faq)).
  - DHL NL charges a percentage with a minimum but doesn't publish the amount in its customs brochure ([DHL NL](https://www.dhlexpress.nl/sites/default/files/content/2025%20Customs%20Brochure%20-%20EN.pdf)). I assumed €15–50 per shipment.
- **Duty rate on machined parts** (heading 8483 shafts and bearing parts, or 8487): I couldn't confirm the exact EU rate in TARIC today, so I **assumed 3 %**. It adds only ~€10–45, so the total barely moves if it is 0–4.5 %.
- **Steel discs from China are risky.** Plain profile-cut discs may be classified as flat-rolled steel (chapter 72) rather than as articles.
  - Out-of-quota steel imports have faced a **50 % safeguard duty since 1 July 2026** ([EU Access2Markets](https://trade.ec.europa.eu/access-to-markets/en/news/new-eu-safeguards-steel-imports-third-countries)).
  - Chinese hot-rolled flat steel also has anti-dumping duties.
  - I didn't price that case. **Don't import the discs**; cut them in the EU.
- **Eastern Europe is inside the EU**, so there is no customs. A small shop charges its own VAT to a private buyer (Poland 23 %, Czechia 21 %).

## Rates used

| Rate | Value | Source / status |
|---|---|---|
| EU CNC turning, NL/DE | €75–125/h, setup ~€120 per part at qty 1 | [Makerverse 2026](https://www.makerverse.com/resources/cnc-manufacturing-costs-calculation/) (published guide) |
| China CNC turning | $18–50/h; savings quoted at 40–60 % | [Haizol](https://www.haizol.com/blog/cnc-machining-cost-china), a Chinese sourcing platform's blog, so treat it as optimistic |
| China laser shop rate | $15–35/h loaded vs $70–110 in France | [STYLECNC](https://www.stylecnc.com/blog/sheet-metal-fabrication-cost-europe-vs-china.html), a Chinese machine seller's blog |
| Poland laser cutting, black steel | ~4.40–9 zł/m net at 5 mm (published averages; 10 mm costs more) | [kb.pl price list](https://kb.pl/ceny/uslugi-specjalistyczne/cennik-ciecia-laserem-sprawdz-ceny-w-twoim-miescie/) |
| Poland/Czechia CNC turning | ~€35–60/h | **My estimate.** I found wage data only, not shop rates |
| Air freight China→NL, ~55 kg | €250–700 | **My estimate** (economy line to express) |
| Air freight China→NL, ~7 kg (CNC parts only) | €40–120 | **My estimate** |
| Parcels PL/CZ→NL, ~55 kg in 2–3 boxes | €40–120 | **My estimate** |

## Scenario breakdowns (low / likely / high, €)

**B. Eastern Europe, all made parts**

| Line | Low | Likely | High |
|---|---:|---:|---:|
| CNC parts (7 pcs, incl. 23 % VAT) | 300 | 480 | 700 |
| Laser steel + guard drum rolling | 80 | 140 | 220 |
| Waterjet aluminium frame | 70 | 120 | 200 |
| Post-ops, powder coat | 35 | 90 | 170 |
| Shipping to NL | 40 | 70 | 120 |
| Bought parts (EU) | 218 | 338 | 521 |
| **Total** | **743** | **1,238** | **1,931** |

**C. All made parts from China, bought parts from the EU**

| Line | Low | Likely | High |
|---|---:|---:|---:|
| CNC parts (goods value) | 200 | 320 | 480 |
| Laser steel + aluminium + coat (goods value) | 120 | 190 | 280 |
| Air freight ~55 kg | 250 | 400 | 700 |
| Duty, assumed 3 % (excludes a possible steel safeguard) | 17 | 27 | 44 |
| Import VAT 21 % | 123 | 197 | 316 |
| Carrier disbursement fee | 15 | 25 | 50 |
| Bought parts (EU) | 218 | 338 | 521 |
| **Total** | **943** | **1,497** | **2,391** |

**D. Mixed: China CNC, Eastern EU cutting, EU bought parts**

| Line | Low | Likely | High |
|---|---:|---:|---:|
| China CNC goods | 200 | 320 | 480 |
| Air freight ~7 kg | 40 | 70 | 120 |
| Duty 3 % + VAT 21 % + disbursement fee | 69 | 116 | 178 |
| Eastern EU laser + waterjet + post-ops + coat + shipping | 225 | 420 | 710 |
| Bought parts (EU) | 218 | 338 | 521 |
| **Total** | **752** | **1,264** | **2,009** |

## Quality and communication risks, and how to limit them

1. **The fits must be on the drawing, or you get ±0.1 mm.** Online Chinese CNC platforms default to a general tolerance unless the PDF calls out fits, and tight fits cost extra. The parts that matter:

   | Feature | Fit |
   |---|---|
   | Bores | 25 H7 (+0/+0.021) |
   | Pressure plate bore | 25 F7 (sliding) |
   | Reel bore | 28 H7 (bush press fit) |
   | Shaft seats | k6 / h6 / h7 |
   | Keyways | 8 JS9 / D10 |

   Upload `drawings/yoyo_drawings.pdf` with the STEP files. Tick "tolerances per drawing" and ask for a **measured report** on the bores and seats.
2. **Get the hub, flange, pressure plate and shaft from one shop**, so the mating fits are cut and checked together. A wrong H7 bore on the hub means remaking a €100+ part plus another shipment.
3. **Shaft material.**
   - The Chinese equivalent of 42CrMo4+QT is GB 42CrMo, quenched and tempered (Rm 900–1100). Ask for it by name, and ask for an **EN 10204 3.1 certificate**.
   - Some platforms don't supply that certificate for one-offs. Without it you have no proof of the QT condition. A Rockwell check (about 28–34 HRC) is a cheap way to verify at home or at a local shop.
   - The reel in C45 is GB 45#.
4. **Keyways in bores need broaching or slotting.** Some instant-quote platforms can't do internal keyways and reject the part, or quote it manually. Expect 1–3 days of email back and forth.
5. **Eastern European shops** usually quote from DXF/STEP + PDF by email in English, but response times vary. Ask 2–3 shops. Laser cutters there commonly cut 10 mm S235 and waterjet 20 mm aluminium.
6. **Rework distance.** A part that is wrong from China costs another 2–3 weeks. From Poland or Czechia it is a few days, and you can drive there.

## Bottom line

- Expect about **€1.25k** for one module via Eastern Europe or a China-CNC mix. That compares with ~€1.73k via NL/Western EU online services.
- Don't import the steel discs from China.
- The CNC quote is still the number that moves the total most. Get a real one before choosing.
