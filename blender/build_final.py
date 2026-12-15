"""build_final.py · Winter majlis · G1-final: the FINAL version of the concept G1 "Festoon" (15 Dec 2026): G1 exactly, with the floor, the
coping, the riser and the skirting in light lead grey #B2B1AD and the grout #A5A4A0 (3d/final_spec.py).

Run headless from the repo root:   blender -b -P blender/build_final.py -- [--samples 64] [--size 1200 900] [--views CAM4_day,...]
It reads blender/build_full2.py (the second round) for the scene, the shared shell and the festoon of G1, and renders FOUR views to
renders/final/G1/<view>.png: CAM4_day and CAM4_night (front, centred on the corner), CAM2_night (from beside tree 1, looking in) and
CAM1_day (inside, looking towards A-B and the TV). The same exposures as the earlier series (day -2.4 EV, night -0.6 EV); night = the sun
off, all the lights on. Cycles uses a GPU if it finds one it supports, otherwise the CPU. renders/final/G1/tones.csv: the tone check.
No existing render is touched. The laptop is kept awake while this runs (released when Blender exits; no power setting is changed).
"""
import bpy
import importlib.util
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

# ---------- the second round's script: the scene, the shell, G1's festoon (its own render loop does not run here) ----------
b = {"__file__": os.path.join(HERE, "build_full2.py"), "__name__": "__final__"}
exec(open(os.path.join(HERE, "build_full2.py"), encoding="utf-8").read(), b)
G, w, opt, scene, CAMS = b["G"], b["w"], b["opt"], b["scene"], b["CAMS"]
shell, build_g1, set_night, restore, clear_concept = b["shell"], b["build_g1"], b["set_night"], b["restore"], b["clear_concept"]
tone_pixels, tone_row, write_tones = b["tone_pixels"], b["tone_row"], b["write_tones"]
_s = importlib.util.spec_from_file_location("final_spec", os.path.join(ROOT, "3d", "final_spec.py"))
FN = importlib.util.module_from_spec(_s)
_s.loader.exec_module(FN)
G.CONCEPTS[FN.KEY] = FN.CONCEPT                             # G1 with the final floor and grout colours
CAMS["CAM1"] = "CAM1_inside_to_AB"                          # the existing inside camera of blender/build_scene.py
if "--views" not in argv:
    opt["views"] = ["CAM4_day", "CAM4_night", "CAM2_night", "CAM1_day"]
if "--out" not in argv:
    opt["out"] = os.path.join(ROOT, "renders", "final", "G1")

if __name__ == "__main__":
    print("Blender %s · Cycles on %s · %d samples · %d x %d · exposure day %+.1f / night %+.1f" % (bpy.app.version_string, w["device"], opt["samples"], *opt["size"], opt["exposure_day"], opt["exposure_night"]))
    print("G1-final: floor %s, grout %s; the rest as G1 (%d festoon bulbs)" % (FN.FLOOR_COL, FN.GROUT_COL, G.N_BEAM_BULBS + G.N_WALL_BULBS))
    times, tones = [], []
    os.makedirs(opt["out"], exist_ok=True)
    moved = shell(FN.KEY)
    build_g1()
    for view in opt["views"]:
        cam, mode = view.split("_")[0], view.split("_")[-1]
        set_night(mode == "night")
        scene.camera = bpy.data.objects[CAMS[cam]]
        scene.render.filepath = os.path.join(opt["out"], view + ".png")
        pix = tone_pixels(scene.camera)
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        dt = time.time() - t0
        times.append((view, dt))
        row = tone_row(FN.KEY, view, scene.render.filepath, pix)
        tones.append(row)
        print("rendered %s in %.1f s | tones: floor %s L %s · walls %s L %s · structure/ceiling %s L %s · %s · distinct: %s" % (view, dt, row["floor_hex"], row["floor_L"], row["walls_hex"], row["walls_L"], row["ceiling_hex"], row["ceiling_L"], row["order"], row["three_distinct_tones"]), flush=True)
        write_tones(tones)
    restore()
    clear_concept(moved)
    print("RENDER TIMES " + " | ".join("%s %.1f s" % t for t in times) + " | " + w["device"])
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)                 # ES_CONTINUOUS alone: the laptop may sleep again
