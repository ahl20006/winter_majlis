"""render.py · Winter majlis · renders the four cameras of blender/majlis.blend with Cycles.

Run headless from the repo root (after build_scene.py):   blender -b blender/majlis.blend -P blender/render.py
If no .blend is loaded (run as  blender -b -P blender/render.py)  the scene is built first by build_scene.py.
Cycles, GPU when one is found (OptiX / CUDA / HIP / oneAPI / Metal) else CPU, 128 samples, denoised, 1600 × 1200, AgX view, PNG.
Output: renders/existing_v2/CAM1.png … CAM4.png (v2; the v1 pictures stay in renders/existing/). The render time per camera is printed.
Exposure -2.4 EV: the walls read warm beige, not white.
Options:  -- --samples N  --size W H  --cams CAM1,CAM3  --out DIR  --exposure EV
"""
import bpy
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = {"samples": 128, "size": (1600, 1200), "cams": None, "out": os.path.join(ROOT, "renders", "existing_v2"), "exposure": -2.4}
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--samples":
        opt["samples"] = int(argv[i + 1]); i += 2
    elif a == "--size":
        opt["size"] = (int(argv[i + 1]), int(argv[i + 2])); i += 3
    elif a == "--cams":
        opt["cams"] = argv[i + 1].split(","); i += 2
    elif a == "--out":
        opt["out"] = argv[i + 1]; i += 2
    elif a == "--exposure":
        opt["exposure"] = float(argv[i + 1]); i += 2
    else:
        i += 1

if not bpy.data.filepath:                                 # no .blend loaded: build the scene first
    exec(open(os.path.join(HERE, "build_scene.py"), encoding="utf-8").read(), {"__file__": os.path.join(HERE, "build_scene.py"), "__name__": "__build__"})

scene = bpy.context.scene
scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
device = "CPU"
for backend in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
    try:
        prefs.compute_device_type = backend
    except TypeError:
        continue
    try:
        prefs.refresh_devices()
    except AttributeError:
        prefs.get_devices()
    gpus = [d for d in prefs.devices if d.type != "CPU"]
    if gpus:
        for d in prefs.devices:
            d.use = True
        scene.cycles.device = "GPU"
        device = "GPU · " + backend + " · " + ", ".join(d.name for d in gpus)
        break
else:
    prefs.compute_device_type = "NONE"
    scene.cycles.device = "CPU"
scene.cycles.samples = opt["samples"]
scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = True
scene.cycles.max_bounces = 8
scene.cycles.transparent_max_bounces = 8
scene.cycles.caustics_reflective = False
scene.cycles.caustics_refractive = False
scene.render.resolution_x, scene.render.resolution_y = opt["size"]
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"
scene.render.film_transparent = False
try:
    scene.view_settings.view_transform = "AgX"
except TypeError:
    scene.view_settings.view_transform = "Filmic"
scene.view_settings.look = "None"
scene.view_settings.exposure = opt["exposure"]
scene.view_settings.gamma = 1.0

cams = [o for o in bpy.data.objects if o.type == "CAMERA" and (opt["cams"] is None or o.name.split("_")[0] in opt["cams"])]
cams.sort(key=lambda o: o.name)
os.makedirs(opt["out"], exist_ok=True)
print("Blender %s · Cycles on %s · %d samples · %d x %d · exposure %+.1f" % (bpy.app.version_string, device, opt["samples"], *opt["size"], opt["exposure"]))
times = {}
for co in cams:
    scene.camera = co
    short = co.name.split("_")[0]
    scene.render.filepath = os.path.join(opt["out"], short + ".png")
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    times[co.name] = time.time() - t0
    print("rendered %-20s -> %s  in %5.1f s" % (co.name, scene.render.filepath, times[co.name]))
print("RENDER TIMES " + " | ".join("%s %.1f s" % (k, v) for k, v in times.items()) + " | device " + device)
