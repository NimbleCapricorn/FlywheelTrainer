"""Bill of materials for the yo-yo module, generated from yoyo.py (made parts) + the bought-parts list below.
Run:  python3 bom.py  -> ../BOM.md and ../BOM.csv"""
import os, io, contextlib, csv
HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    import yoyo as Y
OUT = os.environ.get("YOYO_OUT", os.path.join(HERE, ".."))
RHO = {"6082": 2.70e-6, "S235JR": 7.85e-6, "S355J2": 7.85e-6, "DC01": 7.85e-6, "42CrMo4+QT": 7.85e-6, "C45": 7.85e-6}
def rho(m):
    for k, v in RHO.items():
        if k in m: return v
    return 7.85e-6
vol = {n: s.Volume() for n, s, c, g in Y.parts}

# (category, item, spec / part number, qty, note)
BOUGHT = [
    ("Bearings", "Flange bearing unit", "UCF205 (NTN, FYH, SKF FY 25 TF class; norelem 24210-25205 at Landefeld), 25 mm, set-screw insert UC205", 2, "C 14 kN, C0 7.85 kN. Grey cast iron housing only (not the plastic 24264-01). Dimensions checked 2026-12-21: A2 16, A0 35.8"),
    ("Slip pack", "Plain bush", "SKF PCM 252815 E (25 x 28 x 15, PTFE composite) or GGB 2515DU", 2, "pressed into the reel bore 28 H7"),
    ("Slip pack", "Disc spring", "DIN 2093 / EN 16983 group 2 series B, 50 x 25.4 x 2.0 (h0 1.4)", 4, "3 used in series + 1 spare"),
    ("Slip pack", "Locknut", "DIN 981 KM 5 (M25 x 1.5, 38 x 7)", 1, "Any DIN 981 / ISO 2982-2 KM 5. DIN 70852 and DIN 1804 nuts do NOT fit: no M25 x 1.5 size"),
    ("Slip pack", "Tab washer", "DIN 5406 MB 5", 2, "single use: 1 + 1 spare. Not DIN 70952 / DIN 462 (they go with the wrong nuts)"),
    ("Slip pack", "Friction lining", "Moulded or woven non-asbestos lining sheet, 3 mm, cut to 2 annuli D84 / D44", 2, "mu 0.35-0.45 typical (supplier value); calibrated anyway"),
    ("Slip pack", "Adhesive", "Structural epoxy rated >= 150 C (or 6 x M3 countersunk rivets per facing)", 1, ""),
    ("Slip pack", "Circlip", "DIN 471 A25 (25 x 1.2), spring steel", 2, "rev B: replaces the shaft shoulder behind the fixed flange; 1 + 1 spare"),
    ("Keys and pins", "Parallel key", "DIN 6885 A 8 x 7 x 10", 1, "fixed flange. Bond the whole flange bore with Loctite 638, not just this key"),
    ("Keys and pins", "Parallel key", "DIN 6885 A 8 x 7 x 16", 1, "pressure plate, sliding. File it to the step on drawing K_pressure_plate_key: a plain key would hit the disc springs"),
    ("Keys and pins", "Parallel key", "DIN 6885 A 8 x 7 x 22", 1, "disc hub. Not 25: the bearing's inner ring reaches 0.8 mm over the end of a 25 mm key"),
    ("Keys and pins", "Dowel pin", "ISO 8734 6 x 32 m6 (hardened)", 1, "strap anchor"),
    ("Keys and pins", "Dowel pin", "ISO 8734 10 x 50 m6 (hardened)", 2, "disc drive pins"),
    ("Quick change", "Indexing plunger", "GN 617.1-8-AK (M16 x 1.5, with rest position)", 1, "shaft lock"),
    ("Quick change", "Ball-lock pin", "GN 113.2 d1 10, grip length 45, with lanyard", 1, "disc retention"),
    ("Fasteners", "Cap screw", "ISO 4762 M10 x 30 10.9 + washer ISO 7089 M10 (D20 x 2)", 1, "hub end bolt, Loctite 243, 50 N m"),
    ("Fasteners", "Hex bolt + nut + 2 washers", "ISO 4017 M10 x 40 8.8, ISO 4032 M10", 8, "UCF205 to the side plates. Head INSIDE the frame: a nut inside would touch the clutch flange"),
    ("Fasteners", "Cap screw", "ISO 4762 M6 x 30 8.8", 8, "through the 20 mm spine: 6 into the side plates, 2 into the bottom plate"),
    ("Fasteners", "Cap screw", "ISO 4762 M6 x 25 8.8", 11 if Y.ARC else 8, "through the 12 mm plates: 6 into the bottom plate, 2 lock bracket" + (", 3 into the top cover edge" if Y.ARC else "")),
    ("Fasteners", "Button screw", "ISO 7380 M6 x 10", 4, "guard ring"),
    ("Fasteners", "Cap screw", "ISO 4762 M8 x 25 8.8", 2, "top tie (x 30 would bottom in the 18 mm hole)"),
    ("Fasteners", "Button screw", "ISO 7380 M5 x 10", 10, "front cover 6, top cover 4") if not Y.ARC else
    ("Fasteners", "Cap screw", "ISO 4762 M5 x 20 8.8", 10, "arc180: 10 mm front strips 6, 10 mm top cover 4"),
    ("Fasteners", "Blind rivet", "4.0 mm steel, grip 3-5", 16, "guard drum seam and tabs"),
    ("Fasteners", "Rivet nut + knob", "M6 steel rivet nut + M6 star knob (GN 5337.1 class)", 3, "guard lid"),
    ("Fasteners", "Rack bolts", "ISO 4762 M10 x 30 8.8 + 2 mm washer", 4, "spine to rack bracket. Into the bracket's tapped holes"),
    ("Fasteners", "Cap screw + washer", "ISO 4762 M8 x 25 8.8", 4, "rack bracket: side plates to the rear bar"),
    ("Fasteners", "Push screw + jam nut", "Ganter GN 632.1-M12-63 (grub screw with 9.4 mm ball point, 6 mm hex) + ISO 4035 M12", 1, "rack bracket: stops rattle. Finger-tight plus about 1/8 turn"),
    ("Fasteners", "Swivel thrust pad", "Ganter GN 631-21-9,4 (POM, D21 x 10, snaps onto the ball) or Halder 22570.0021", 2, "1 + 1 spare. Keeps the screw off the rack paint. Max. 3.5 kN static (Halder). Don't use a bigger pad than 25: it would sit over the rack's holes"),
    ("Rack", "Side liner, self-adhesive", "igus tribo-tape A160-T-005-0100-G (0.5 mm + adhesive, 100 mm wide)", 1, "1 m: two pieces 86 x 328 + spare. Fallback: 3M 5423, 50 mm wide, 0.28-0.30 mm in total, ONE layer; the bracket fits with it too, just with more side play"),
    ("Strap", "Dyneema webbing", "20 mm, 1.1 mm, 1280 daN (extremtextil 20 mm Dyneema)", 3, "metres; sewing below"),
    ("Strap", "Sewing", "drawing S_strap_sewing: anchor loop (6 mm dowel) + handle loop, and one sample with the same loops", 1, "sample pulled to break (>= 7.7 kN), strap proof-loaded to 5.4 kN"),
    ("Strap", "Length chain", "sewn ring chain, every ring 22 kN (Metolius PAS 22 class, 965 mm), NOT a daisy chain", 1, "only for lifts longer than the 1.2 m strap; stays outside the machine"),
    ("Strap", "Quick link", "steel, 8 mm, EN 362 class Q", 1, "strap loop to length chain"),
    ("Strap", "Carabiner", "steel, screw-lock, EN 362, >= 22 kN", 1, "length chain to handle"),
    ("Hub", "Foam ring", "closed-cell EPDM sponge, D68 / D41, 5 mm thick", 1,
     "between the last spacer ring and the cap, squeezed to about 3 mm: stops the discs from tilting and rattling. Measure the real gap first (stack_check.py), sheets vary"),
    ("Strap", "Handle bumper", "rubber ball / buffer D60 with 20 mm slot", 1,
     "stops the handle at the roller" if not Y.ARC else "stops the handle at the roller or, for direct pulls, on the 26 mm exit slot (must stay wider than 50 mm)"),
] + ([
    ("Rack", "Rack pin, option A: 1 in lynch-pin rack pins (magpin style)", "Ø25 or 25.4 rack pin or tractor top-link pin (Kat 2), >= 96 mm from head to clip hole, lynch pin or spring clip", 2,
     "replaces the plain headed pins: positive retention for 0-180 deg pulls"),
    ("Rack", "Rack pin, option B (own 5/8 in magpins)", "2 x rack_pin_sleeve (turned/tube, see drawing) + your 2 x 5/8 in screw-on magpins with their nuts", 2,
     "the sleeve is the load pin; the magpin through it only retains it. A bare 5/8 in pin in the 1 in hole is NOT allowed (9.6 mm play)"),
] if Y.ARC else []) + [
    ("Chemicals", "Threadlocker", "Loctite 243 (screws), Loctite 638 (dowel, fixed-flange bore and key; 10 ml is enough)", 1, ""),
    ("Tools", "Hook spanner", "HN 5 (for KM 5)", 1, ""),
]
FASTEN_NOTE = "The 2 strap rollers (turned, above) reuse the 4 x 6204-2RS bearings and the axles of the carriage and head sheaves they replace."

def write():
    rows = []
    for (cat, item, spec, q, note) in BOUGHT:
        rows.append(("Bought", cat, item, spec, q, "", note))
    for nm, d in Y.FLAT.items():
        m = vol.get(nm, 0)*rho(d["material"])
        cut = f"dxf/{nm}_t{d['t']:g}_{Y.matcode(d['material'])}.dxf"
        post = len(d["edge_holes"]) + sum(1 for h in d["holes"] if "tapped" in h[3])
        rows.append(("Laser/waterjet", "", nm, f"{d['material']}, t {d['t']:g}; {cut}" + (f"; {post} post-op holes" if post else ""),
                     d["qty"], f"{m:.2f}" if m else "", d["notes"]))
    for nm, d in Y.TURNED.items():
        m = vol.get(nm, 0)*rho(d["material"])
        rows.append(("CNC turned", "", nm, f"{d['material']}; parts/{nm}.step + drawing", d["qty"], f"{m:.2f}" if m else "", d["features"][0]))
    with open(os.path.join(OUT, "BOM.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["route", "category", "item", "spec / file", "qty per machine", "mass kg", "note"]); w.writerows(rows)
    md = ["# Yo-yo module: bill of materials (per machine, rev B 2026-12-17, frame screws checked 2026-12-21)", "",
          "Generated by `source/bom.py` from the part definitions in `source/yoyo.py`. Quantities are for ONE machine; double them for the pair.", ""]
    for route in ("Bought", "Laser/waterjet", "CNC turned"):
        md += [f"## {route}", "", "| Item | Spec / file | Qty | Mass kg | Note |", "|---|---|---|---|---|"]
        for r in rows:
            if r[0] == route:
                md.append(f"| {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} |")
        md.append("")
    md.append(FASTEN_NOTE)
    tot = sum(float(r[5]) for r in rows if r[5])
    md += ["", f"Made-part mass (incl. discs): {tot:.1f} kg."]
    open(os.path.join(OUT, "BOM.md"), "w").write("\n".join(md) + "\n")
    print("wrote BOM.md / BOM.csv,", len(rows), "lines, made-part mass", round(tot, 1), "kg")

if __name__ == "__main__":
    write()
