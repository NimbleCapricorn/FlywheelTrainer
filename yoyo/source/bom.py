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
    ("Bearings", "Flange bearing unit", "UCF205 (NTN, FYH, SKF FY 25 TF class), 25 mm, set-screw insert UC205", 2, "C 14 kN, C0 7.85 kN. Check L 95 / J 70 / A 27 on the unit you buy"),
    ("Slip pack", "Plain bush", "SKF PCM 252815 E (25 x 28 x 15, PTFE composite) or GGB 2515DU", 2, "pressed into the reel bore 28 H7"),
    ("Slip pack", "Disc spring", "DIN 2093 / EN 16983 group 2 series B, 50 x 25.4 x 2.0 (h0 1.4)", 4, "3 used in series + 1 spare"),
    ("Slip pack", "Locknut", "SKF KM 5 (M25 x 1.5, 38 x 7)", 1, ""),
    ("Slip pack", "Tab washer", "SKF MB 5", 2, "single use: 1 + 1 spare"),
    ("Slip pack", "Friction lining", "Moulded or woven non-asbestos lining sheet, 3 mm, cut to 2 annuli D84 / D44", 2, "mu 0.35-0.45 typical (supplier value); calibrated anyway"),
    ("Slip pack", "Adhesive", "Structural epoxy rated >= 150 C (or 6 x M3 countersunk rivets per facing)", 1, ""),
    ("Slip pack", "Circlip", "DIN 471 A25 (25 x 1.2), spring steel", 2, "rev B: replaces the shaft shoulder behind the fixed flange; 1 + 1 spare"),
    ("Keys and pins", "Parallel key", "DIN 6885 A 8 x 7 x 10", 1, "fixed flange, bonded with Loctite 638 (laser-cut notch)"),
    ("Keys and pins", "Parallel key", "DIN 6885 A 8 x 7 x 20", 1, "pressure plate, sliding: hand-fit to slide freely"),
    ("Keys and pins", "Parallel key", "DIN 6885 A 8 x 7 x 25", 1, "disc hub"),
    ("Keys and pins", "Dowel pin", "ISO 8734 6 x 32 m6 (hardened)", 1, "strap anchor"),
    ("Keys and pins", "Dowel pin", "ISO 8734 10 x 50 m6 (hardened)", 2, "disc drive pins"),
    ("Quick change", "Indexing plunger", "GN 617.1-8-AK (M16 x 1.5, with rest position)", 1, "shaft lock"),
    ("Quick change", "Ball-lock pin", "GN 113.2 d1 10, grip length 45, with lanyard", 1, "disc retention"),
    ("Fasteners", "Cap screw", "ISO 4762 M10 x 30 10.9 + washer D20 x 3", 1, "hub end bolt, Loctite 243, 50 N m"),
    ("Fasteners", "Hex bolt + nut + 2 washers", "ISO 4017 M10 x 45 8.8, ISO 4032 M10", 8, "UCF205 to the side plates"),
    ("Fasteners", "Cap screw", "ISO 4762 M6 x 30 8.8", 14, "frame: 6 side plate -> spine, 6 side plate -> bottom plate, 2 spine -> bottom plate"),
    ("Fasteners", "Cap screw", "ISO 4762 M6 x 25 8.8", 2, "lock bracket"),
    ("Fasteners", "Button screw", "ISO 7380 M6 x 10", 4, "guard ring"),
    ("Fasteners", "Cap screw", "ISO 4762 M8 x 30 8.8", 2, "top tie"),
    ("Fasteners", "Button screw", "ISO 7380 M5 x 10", 10, "front cover 6, top cover 4") if not Y.ARC else
    ("Fasteners", "Cap screw", "ISO 4762 M5 x 20 8.8", 10, "arc180: 10 mm front strips 6, 10 mm top cover 4"),
    ("Fasteners", "Blind rivet", "4.0 mm steel, grip 3-5", 16, "guard drum seam and tabs"),
    ("Fasteners", "Rivet nut + knob", "M6 steel rivet nut + M6 star knob (GN 5337.1 class)", 3, "guard lid"),
    ("Fasteners", "Rack bolts", "as the motor drive: 4 x M10 to the rack bracket", 4, "the rack bracket itself is the drive's part"),
    ("Strap", "Dyneema webbing", "20 mm, 1.1 mm, 1280 daN (extremtextil 20 mm Dyneema)", 4 if Y.ARC else 3,
     "metres; sewing below" + ("; 4 m so the strap reaches the rack pulley (1.3 m dead leg)" if Y.ARC else "")),
    ("Strap", "Sewing", "box-X bar-tacks by a rigger/sailmaker: anchor loop (6 mm dowel), handle loop, daisy chain 10 x 50 mm", 1, "proof-load 5.4 kN, see ASSEMBLY"),
    ("Strap", "Carabiner", "steel, screw-lock, EN 362, >= 22 kN", 1, "daisy chain to handle"),
    ("Strap", "Handle bumper", "rubber ball / buffer D60 with 20 mm slot", 1,
     "stops the handle at the roller" if not Y.ARC else "stops the handle at the roller or, for direct pulls, on the 26 mm exit slot (must stay wider than 50 mm)"),
] + ([
    ("Fasteners", "Cap screw", "ISO 4762 M6 x 20 8.8", 3, "arc180: inboard side plate into the top cover edge"),
    ("Rack", "1 in lynch-pin rack pins (magpin style, with lynch pin)", "Ø25.4 (1 in) rack pin, usable length >= 95 mm, lynch/linch pin retention", 4,
     "2 for the module bracket (or use option B below) + 2 for the pulley attachment. Replaces the plain headed pins"),
    ("Rack", "Module pin, option B (own 5/8 in magpins)", "2 x rack_pin_sleeve (tube 25 x 4.5, see drawing) + your 2 x 5/8 in screw-on magpins with their nuts", 2,
     "the sleeve is the load pin; the magpin through it only retains it. A bare 5/8 in pin in the 1 in hole is NOT allowed (9.6 mm play)"),
    ("Pulley attachment", "Bracket weldment", "S355: 8 mm U bracket + SHS 80 x 80 x 5 arm + 2 x 10 mm cheeks (pulley/parts/pulley_bracket_weldment.step)", 1,
     "fabricator weld (load-bearing): 5.1 kN at the slip cap, see pulley/pulley_output.txt"),
    ("Pulley attachment", "Bearings + axle", "2 x 6204-2RS, Ø20 axle (8.8 / C45) with 2 x M20 nuts, M10 tie rod + Ø16 spacer", 1,
     "the third strap_roller (turned list) runs on these"),
] if Y.ARC else []) + [
    ("Chemicals", "Threadlocker", "Loctite 243 (screws), Loctite 638 (dowel, fixed-flange key)", 1, ""),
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
    md = ["# Yo-yo module: bill of materials (per machine, rev B 2026-12-17)", "",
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
