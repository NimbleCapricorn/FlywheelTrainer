"""Build the drum-direct drive STEP and the part-count comparison.
Run:  python3 dd_build.py  -> ../cad/drive/trainer_machine_drum_direct.step, ../part_count.json
"""
import os, sys, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "trainer-drivetrain", "source")
OUTD = os.path.join(HERE, "..")

COUNT = r'''
import os, sys, json, collections
sys.path.insert(0, sys.argv[1]); os.environ["OUT"] = "/tmp/dd_unused"
import assembly as A
mech = [n for n, s, c, g in A.parts if g in ("drive", "frame", "levelwind", "loadcell")]
grp = collections.Counter(g for n, s, c, g in A.parts if g in ("drive", "frame", "levelwind", "loadcell"))
mass = sum(s.Volume() for n, s, c, g in A.parts if g in ("levelwind", "loadcell") or n.startswith("bottom_plate"))
print(json.dumps(dict(variant=A.ROPE_PATH, mechanical_parts=len(mech), by_group=grp,
                      rope_path_parts=grp.get("levelwind", 0) + grp.get("loadcell", 0),
                      rope_path_and_bottom_plate_volume_cm3=round(mass/1000, 1),
                      lowest_point_below_drum_mm=round(-min(s.BoundingBox().zmin for n, s, c, g in A.parts if g != "rope" and not n.startswith("rack_upright")), 1))))
'''
if __name__ == "__main__":
    res = {}
    for v in ("levelwind", "drum_direct"):
        out = subprocess.run([sys.executable, "-c", COUNT, SRC], env=dict(os.environ, ROPE_PATH=v),
                             capture_output=True, text=True).stdout.strip().splitlines()[-1]
        res[v] = json.loads(out)
    json.dump(res, open(f"{OUTD}/part_count.json", "w"), indent=1)
    print(json.dumps(res, indent=1))
    os.environ["ROPE_PATH"] = "drum_direct"; os.environ["OUT"] = "/tmp/dd_unused"
    sys.path.insert(0, SRC)
    import assembly as A
    os.makedirs(f"{OUTD}/cad/drive", exist_ok=True)
    A.build_assembly().save(f"{OUTD}/cad/drive/trainer_machine_drum_direct.step")
    geo = dict(ratio=(A.P["s1_big"]/A.P["s1_small"])*(A.P["s2_big"]/A.P["s2_small"]), rope_radius_mm=A.rope_r,
               C2_mm=A.C2, intermediate=(A.IY, A.IZ), motor=(A.MY, A.MZ), x_window_centre=A.X_WIN, y_rope=A.Y_ROPE,
               drum_grooved_mm=A.drum_len)
    json.dump(dict(params=A.P, derived=geo), open(f"{OUTD}/cad/drive/parameters_used.json", "w"), indent=1, default=str)
    print(json.dumps(geo, default=str))
