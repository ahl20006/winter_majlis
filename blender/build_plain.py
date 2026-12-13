"""build_plain.py · Winter majlis · the PLAIN walls, three variants that differ ONLY in the lighting (13 Dec 2026).

Run headless from the repo root:   blender -b -P blender/build_plain.py -- [--samples 64] [--size 1200 900] [--variants P1,P2,P3] [--views CAM4_day,...]
Walls E-A and E-D completely plain (no stone relief, no pattern, no arch, no fluted wood): the same build-up as the wall concepts, smooth
exterior plaster in warm light off-white #EFE8DC, satin (matte with a very soft sheen), no texture; skirting 0.15 light cream travertine
porcelain; the cornice under the beams; the sockets and the switch of data/walls.csv with P2 / P3 back at 2.06 from E.
  P1 "cornice wash only"   the LED strip in the cornice washes down both walls; nothing else.
  P2 "top + bottom glow"   the cornice wash at 60 % + a FLOATING skirting 0.02 off the face, a hidden strip behind its top edge washing UP.
  P3 "scallops"            no strip: recessed 24 deg grazer downlights in the cornice soffit, 0.15 from the face, every 0.70 m (the cornice
                           0.20 deep in P3 only), + ONE wider soft downlight in the corner E above the corner chair.
It reads blender/build_walls.py for the scene (blender/build_scene.py: the shell, layout-2, the trees, the lanterns, the step lights, the
cameras), the helpers, CAM5, day / night and the Cycles settings; the numbers come from 3d/walls_spec.py (the same as data/walls.csv and the
drawings in studies/plain.typ). Renders CAM4_day, CAM4_night, CAM2_night, CAM5_close_night to renders/plain/<variant>/<view>.png.
Night = the sun off, a dim moonlit sky, all the warm lights on; the same exposures as the wall concepts (day -2.4 EV, night -0.6 EV), so
that the plain walls can be put beside concept A. Nothing of the shell, layout-2, the trees or the existing renders is changed.
APPROXIMATED for the picture: the light levels (see LIGHT LEVELS below), the beams' shapes (Blender spot cones with a smooth edge), the
strips as area lights + a glowing diffuser, the satin paint (roughness 0.55), the fittings' shapes, the night sky. The seats against the
walls are pushed off the old face by the build-up + the floating skirting's 0.02 (0.085) in ALL three variants, in the pictures only.
The cornice and the skirting are MITRED at the corner E (the wall concepts' boxes overlap there: two coincident soffits render as a black patch).
"""
import bpy
import math
import os
import sys
import time
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
VARIANTS = argv[argv.index("--variants") + 1].split(",") if "--variants" in argv else ["P1", "P2", "P3"]

# ---------- the scene, the helpers, CAM5, day / night and Cycles: blender/build_walls.py (its own render loop does not run here) ----------
w = {"__file__": os.path.join(HERE, "build_walls.py"), "__name__": "__plain__"}
exec(open(os.path.join(HERE, "build_walls.py"), encoding="utf-8").read(), w)
S, M, MATS, CMATS, B3, scene, opt = w["S"], w["M"], w["MATS"], w["CMATS"], w["B3"], w["scene"], w["opt"]
box, wp, wplan, clight, aim, to_b, cobj, clear_concept = w["box"], w["wp"], w["wplan"], w["clight"], w["aim"], w["to_b"], w["cobj"], w["clear_concept"]
principled, prism_object, hexc, set_night, FRAMES, CAMS = w["principled"], w["prism_object"], w["hexc"], w["set_night"], w["FRAMES"], w["CAMS"]
mul, add, unit, E, DECK_H = w["mul"], w["add"], w["unit"], w["E"], w["DECK_H"]
BUILD, CORN_H, SK_H, SK_T, FACE_H, LEN = S.BUILDUP, S.CORNICE_H, S.SKIRT_H, S.SKIRT_T, S.FACE_H, S.WALL_LEN
if "--out" not in argv:
    opt["out"] = os.path.join(ROOT, "renders", "plain")

# ---------- LIGHT LEVELS (a guess at real products, tied to ONE scale so that the three variants can be compared) ----------
# The wall concepts gave the cornice strip (9.6 W/m) 70 "Blender watts" as an area light per wall: taken here as 680 lm per metre behind the
# diffuser. In Cycles an area light of P gives a flux of pi/4 x P and a point / spot light of P the intensity P / (4 pi): the same scale.
WASH_BW = 70.0
STRIP_LM_M, GLOW_LM_M = 680.0, 340.0                        # ASSUMED: the 9.6 W/m strip behind a frosted diffuser; the 4.8 W/m strip half of it
K_AREA = WASH_BW / (4.10 * STRIP_LM_M)                      # Blender watts per lumen, area lights
K_POINT = K_AREA * math.pi / 4.0                            # the same flux scale for point / spot lights


def spot_bw(lumens, beam_deg):
    """a spot's Blender watts from its lumens and its beam angle (full width at half maximum, a Gaussian beam)"""
    th = math.radians(beam_deg / 2.0)
    candela = lumens / (math.pi * th * th / math.log(2.0))
    return 4.0 * math.pi * candela * K_POINT


GRAZER_LM, CORNER_LM = 210.0, 450.0                         # ASSUMED: a 3 W mini downlight, a 6 W downlight (about 70-75 lm/W delivered)
GRAZER_BW, CORNER_BW = spot_bw(GRAZER_LM, S.GRAZER_BEAM), spot_bw(CORNER_LM, S.CORNER_BEAM)
SPOT_FWHM = 0.705                                           # a Blender spot with blend 1.0 falls to half at 0.705 x its cone: the cone = the beam angle / 0.705

# ---------- materials ----------
principled("plain_satin", hexc(S.PLAIN_COL), rough=0.55)                                    # smooth plaster, satin: NO texture, no bump
principled("led60", (1, 1, 1), rough=0.5, emission=(1.0, 0.74, 0.46), strength=28.0 * S.WASH_DIM_P2)
principled("glow_lip", (1, 1, 1), rough=0.5, emission=(1.0, 0.74, 0.46), strength=12.0)     # the opal diffuser in the floating skirting's top lip
principled("spot_lens", (1, 1, 1), rough=0.3, emission=(1.0, 0.74, 0.46), strength=60.0)
principled("trim_white", (0.85, 0.83, 0.78), rough=0.4)
SATIN = bpy.data.materials["plain_satin"]


def strip_light(name, W, h, p, direction, energy, width=0.03):
    """an area light as long as wall W at height h, proud p, shining along direction (a Blender vector), its long side along the wall"""
    L = LEN[W]
    c = wplan(W, L / 2, p)
    lo = clight(name, "AREA", B3(c[0], DECK_H + h, c[1]), energy, shape="RECTANGLE", size=L - 0.1, size_y=width)
    aim(lo, direction)
    q = lo.rotation_euler.to_quaternion()
    xaxis, zaxis = q @ Vector((1, 0, 0)), q @ Vector((0, 0, 1))
    wall_dir = to_b(FRAMES[W][0], 0.0).normalized()
    lo.rotation_euler.rotate_axis("Z", math.atan2(xaxis.cross(wall_dir).dot(zaxis), xaxis.dot(wall_dir)))
    return lo


def downlight(name, plan_xz, trim_r, lens_r, energy, beam_deg, soft):
    """a recessed downlight in the cornice soffit: a white trim, a glowing lens, a spot shining straight down"""
    y = DECK_H + FACE_H - CORN_H
    cobj(prism_object(name + "_trim", M["ngon"](plan_xz, trim_r, 20), y - 0.002, y + 0.001, MATS["trim_white"], "concept"))
    cobj(prism_object(name + "_lens", M["ngon"](plan_xz, lens_r, 16), y - 0.003, y - 0.002, MATS["spot_lens"], "concept"))
    sp = clight(name, "SPOT", B3(plan_xz[0], y - 0.006, plan_xz[1]), energy, spot_size=math.radians(beam_deg / SPOT_FWHM), spot_blend=1.0, shadow_soft_size=soft)
    aim(sp, Vector((0.0, 0.0, -1.0)))
    return sp


_uA, _uD = FRAMES["E-A"][0], FRAMES["E-D"][0]
HALF = math.acos(max(-1.0, min(1.0, _uA[0] * _uD[0] + _uA[1] * _uD[1]))) / 2.0      # half the angle between the two walls at E (about 54.5 deg)


def mitred(name, W, p0, p1, h0, h1, mat):
    """a band along wall W from proud p0 to p1, heights h0-h1 above the deck, cut on the corner's bisector at E (no overlap with the other wall's band)"""
    L = LEN[W]
    poly = [wplan(W, p0 / math.tan(HALF), p0), wplan(W, L, p0), wplan(W, L, p1), wplan(W, p1 / math.tan(HALF), p1)]
    return cobj(prism_object(name, poly, DECK_H + h0, DECK_H + h1, mat, "concept"))


def build_plain(v):
    grp = "concept"
    corn_d = S.CORNICE_D_P3 if v == "P3" else S.CORNICE_D
    hatch0, hatch1 = S.HATCH[v]
    count = 0
    for W in ("E-A", "E-D"):
        L = LEN[W]
        u, n_in = FRAMES[W]
        # the plain face between the skirting and the cornice; the cornice
        cobj(box("face_%s_%s" % (v, W), W, 0.0, L, SK_H - 0.01, FACE_H - CORN_H + 0.01, 0.0, BUILD, SATIN, grp))
        mitred("cornice_%s_%s" % (v, W), W, 0.0, BUILD + corn_d, FACE_H - CORN_H, FACE_H, SATIN)
        if W == "E-D":                                           # the driver box's access hatch on the cornice's underside near D
            cobj(box("driver_hatch_%s" % v, W, L - hatch0, L - hatch1, FACE_H - CORN_H - 0.003, FACE_H - CORN_H + 0.001, BUILD + 0.01, BUILD + S.CORNICE_D - 0.04, SATIN, grp))
        # P1, P2: the LED channel at the cornice's lip and the wash (the same light as the wall concepts'; P2 at 60 %)
        if v in ("P1", "P2"):
            k = S.WASH_DIM_P2 if v == "P2" else 1.0
            cobj(box("cornice_channel_%s_%s" % (v, W), W, 0.02, L - 0.02, FACE_H - CORN_H - 0.002, FACE_H - CORN_H + 0.001, BUILD + corn_d - 0.03, BUILD + corn_d - 0.012, MATS["led60" if v == "P2" else "led"], grp))
            strip_light("wash_%s_%s" % (v, W), W, FACE_H - CORN_H - 0.01, BUILD + corn_d - 0.02, to_b(mul(n_in, -0.45), -1.0), WASH_BW * k)
        # the skirting: on the face (P1, P3) or FLOATING 0.02 off it with the strip behind its top edge (P2)
        gap = S.FLOAT_GAP if v == "P2" else 0.0
        mitred("skirting_%s_%s" % (v, W), W, BUILD + gap, BUILD + gap + SK_T, 0.0, SK_H, CMATS["skirt_" + W])
        if v == "P2":
            mitred("skirting_carrier_%s" % W, W, BUILD, BUILD + gap, 0.0, SK_H - 0.012, MATS["channel"])                             # the aluminium carrier (closed at both ends)
            mitred("skirting_lip_%s" % W, W, BUILD + 0.001, BUILD + gap - 0.001, SK_H - 0.012, SK_H - 0.004, MATS["glow_lip"])       # the opal diffuser, flush in the top lip: the slot is closed
            strip_light("glow_%s" % W, W, SK_H + 0.004, BUILD + gap / 2, Vector((0.0, 0.0, 1.0)), GLOW_LM_M * L * K_AREA, width=0.015)
        # P3: the grazers in the cornice soffit, 0.15 from the face, every 0.70 m
        if v == "P3":
            for s in S.grazers(W):
                downlight("grazer_%s_%d" % (W, int(round(s * 100))), wplan(W, s, BUILD + S.GRAZER_OFF), S.GRAZER_DIA / 2, 0.011, GRAZER_BW, S.GRAZER_BEAM, 0.012)
                count += 1
        # the power points and the switch (P2 / P3 back at 2.06 from E)
        for pid, wall, along, h, what, note in S.POINTS:
            if wall != W:
                continue
            if pid in ("P2", "P3"):
                along = S.PLAIN_P23
            pw = 0.146 if pid == "S1" else 0.086
            cobj(box("plate_%s_%s" % (v, pid), W, along - pw / 2, along + pw / 2, h - 0.043, h + 0.043, BUILD, BUILD + 0.012, MATS["ivory"], grp))
    bis = unit(add(FRAMES["E-A"][1], FRAMES["E-D"][1]))
    sin_half = math.sin(HALF)
    if v == "P3":                                                # the ONE soft downlight in the corner E, 0.15 from BOTH faces, above the corner chair
        c = add(E, mul(bis, (BUILD + S.GRAZER_OFF) / sin_half))
        downlight("corner_E", c, S.CORNER_DIA / 2, 0.02, CORNER_BW, S.CORNER_BEAM, 0.03)
    # the seats against the walls move off the old face (the pictures only): the same in the three variants
    moved, off = [], BUILD + S.FLOAT_GAP
    for fid, W in (("S1", "E-D"), ("C1", "E-D"), ("C2", "E-D"), ("S2", "E-A"), ("C3", "E-A")):
        d = to_b(mul(FRAMES[W][1], off), 0.0)
        for o in bpy.data.objects:
            if o.name.startswith(fid + "_") and o.name[len(fid) + 1:].isdigit():
                o.location += d
                moved.append((o, d))
    d = to_b(mul(bis, off / sin_half), 0.0)
    for o in bpy.data.objects:
        if o.name.startswith("C0_") and o.name[3:].isdigit():
            o.location += d
            moved.append((o, d))
    return moved, count


print("Blender %s · Cycles on %s · %d samples · %d x %d · exposure day %+.1f / night %+.1f" % (bpy.app.version_string, w["device"], opt["samples"], *opt["size"], opt["exposure_day"], opt["exposure_night"]))
print("LIGHT LEVELS (Blender watts): wash %.1f per wall (P2 %.1f) | skirting glow %.1f / %.1f | grazer %.0f each | corner %.0f" % (WASH_BW, WASH_BW * S.WASH_DIM_P2, GLOW_LM_M * LEN["E-A"] * K_AREA, GLOW_LM_M * LEN["E-D"] * K_AREA, GRAZER_BW, CORNER_BW))
times = []
for v in VARIANTS:
    moved, count = build_plain(v)
    if v == "P3":
        print("P3: %d grazers built (E-A %s, E-D %s) + 1 corner downlight" % (count, S.grazers("E-A"), S.grazers("E-D")))
    os.makedirs(os.path.join(opt["out"], v), exist_ok=True)
    for view in opt["views"]:
        cam, mode = view.split("_")[0], view.split("_")[-1]
        set_night(mode == "night")
        scene.camera = bpy.data.objects[CAMS[cam]]
        scene.render.filepath = os.path.join(opt["out"], v, view + ".png")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        dt = time.time() - t0
        times.append((v, view, dt))
        print("rendered %s %s in %.1f s" % (v, view, dt), flush=True)
    clear_concept(moved)
print("RENDER TIMES " + " | ".join("%s/%s %.1f s" % t for t in times) + " | " + w["device"])
