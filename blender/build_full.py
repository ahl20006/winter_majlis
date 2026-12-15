"""build_full.py · Winter majlis · the THREE COMPLETE concepts F1 "Cream & stone", F2 "Oak & sand", F3 "Soft white & greige" (14 Dec 2026):
floor + deck edge + walls + ceiling + lighting + colours together, rendered on the existing scene.

Run headless from the repo root:   blender -b -P blender/build_full.py -- [--samples 64] [--size 1200 900] [--concepts F1,F2,F3] [--views CAM4_day,...]
It reads blender/build_walls.py for the scene (blender/build_scene.py: the shell, layout-2, the trees, the lanterns, the cameras), the helpers,
CAM5, day / night and the Cycles settings; the numbers come from 3d/full_spec.py (the same as data/concepts_full.csv and studies/full.typ).
Renders CAM4_day, CAM4_night, CAM2_night, CAM5_close_night to renders/full/<concept>/<view>.png (night = the sun off, all the lights on; the
same exposures as the wall concepts: day -2.4 EV, night -0.6 EV) and writes renders/full/tones.csv: in every render the floor, the walls and
the ceiling are sampled (the pixels whose first hit is that surface) and compared (three distinct light tones?).
NOT changed: the structure (posts, roof frame, the beams' positions), the half panels' geometry, the furniture and layout-2, the trees, the
outside paving, the existing renders. For each concept, in the picture only: the old deck top, its coping, its border band and the step
lights are hidden and a new floor, bullnose coping and riser are built in the concept's tile; the posts, the brackets, the fascia (roof
frame and bars), the half panels and the lanterns' frames get the concept's paint; the seats against the walls are pushed off the old face
by the build-up (0.065), as in the wall concepts (data/layout_2.csv is not changed).
In the picture only, the beams are lifted 1.5 mm and the brackets' overlapping flat pieces are set 0.5 mm apart (coincident faces, invisible
while the steel was dark, render as black squares under a light paint).
The laptop is kept awake while this runs (Windows: SetThreadExecutionState, released when Blender exits; no power setting is changed).
APPROXIMATED for the picture: the tiles (procedural: joints, a soft tone variation, veins / grain), the paints (satin = roughness 0.55), the
opal panels (half diffuse, half translucent), the light levels (the scale of blender/build_plain.py: the 9.6 W/m strip taken as 680 lm/m),
the beams' shapes (Blender spot cones with a soft edge), the strips as area lights + a glowing diffuser, the fittings' shapes, the night sky.
"""
import bpy
import csv
import importlib.util
import math
import os
import sys
import time
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

# ---------- keep the laptop awake while rendering (released when the process ends) ----------
if sys.platform == "win32":
    import ctypes
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)      # ES_CONTINUOUS | ES_SYSTEM_REQUIRED

# ---------- the scene, the helpers, CAM5, day / night and Cycles: blender/build_walls.py (its own render loop does not run here) ----------
w = {"__file__": os.path.join(HERE, "build_walls.py"), "__name__": "__full__"}
exec(open(os.path.join(HERE, "build_walls.py"), encoding="utf-8").read(), w)
g = w["g"]                                                  # blender/build_scene.py's names
S, M, MATS, B3, scene, opt = w["S"], w["M"], w["MATS"], w["B3"], w["scene"], w["opt"]
box, wp, wplan, clight, aim, to_b, cobj, clear_concept = w["box"], w["wp"], w["wplan"], w["clight"], w["aim"], w["to_b"], w["cobj"], w["clear_concept"]
principled, prism_object, new_object, hexc, set_night, FRAMES, CAMS = w["principled"], w["prism_object"], w["new_object"], w["hexc"], w["set_night"], w["FRAMES"], w["CAMS"]
ramp, mix_rgb, parchment = g["ramp"], g["mix_rgb"], g["parchment"]
mul, add, sub, unit, norm, E, DECK_H, top = w["mul"], w["add"], w["sub"], w["unit"], w["norm"], w["E"], w["DECK_H"], w["top"]
_s = importlib.util.spec_from_file_location("full_spec", os.path.join(ROOT, "3d", "full_spec.py"))
F = importlib.util.module_from_spec(_s)
_s.loader.exec_module(F)
BUILD, FACE_H, LEN = F.BUILD, F.FACE_H, F.LEN
P5, deck, off_poly = M["P5"], M["deck"], M["off_poly"]
DECK_P, ROOF_W, ROOF_O = M["DECK_P"], M["ROOF_W"], M["ROOF_O"]
SELECT = opt["concepts"] if "--concepts" in argv else list(F.CONCEPTS)
if "--out" not in argv:
    opt["out"] = os.path.join(ROOT, "renders", "full")
GRP = "concept"

# ---------- LIGHT LEVELS: the scale of blender/build_plain.py (the cornice strip 9.6 W/m = 70 "Blender watts" per wall = 680 lm/m assumed) ----------
WASH_BW, STRIP_LM_M = 70.0, 680.0
K_AREA = WASH_BW / (4.10 * STRIP_LM_M)                      # Blender watts per lumen, area lights
K_POINT = K_AREA * math.pi / 4.0                            # the same flux scale for point / spot lights
SPOT_FWHM = 0.705                                           # a Blender spot with blend 1.0 falls to half at 0.705 x its cone


def spot_bw(lumens, beam_deg):
    th = math.radians(beam_deg / 2.0)
    return 4.0 * math.pi * (lumens / (math.pi * th * th / math.log(2.0))) * K_POINT


GRAZER_LM, CORNER_LM, PIN_LM, LINE_LM_M = 210.0, 450.0, 560.0, 340.0          # ASSUMED: 3 W, 6 W and 7 W downlights (70-80 lm/W delivered); the 4.8 W/m strip
GRAZER_BW, CORNER_BW, PIN_BW = spot_bw(GRAZER_LM, F.GRAZER_BEAM), spot_bw(CORNER_LM, F.CORNER_BEAM), spot_bw(PIN_LM, F.PIN_BEAM)
LINE_DIM = 0.40                                             # the corner line is seen directly: shown dimmed to 40 %

# ---------- materials ----------
principled("spot_lens", (1, 1, 1), rough=0.3, emission=(1.0, 0.74, 0.46), strength=60.0)
principled("trim_white", (0.85, 0.83, 0.78), rough=0.4)
principled("led30", (1, 1, 1), rough=0.5, emission=(1.0, 0.74, 0.46), strength=28.0 * F.WASH_DIM_F1)
_line_strength = LINE_DIM * (LINE_LM_M * F.LINE_LEN * K_AREA) / (4.0 * F.LINE_LEN * F.LINE_W)      # a mesh emission S equals an area light of 4 x S x area
principled("line_glow", (1, 1, 1), rough=0.5, emission=(1.0, 0.74, 0.46), strength=_line_strength)
parchment("opal", (0.90, 0.89, 0.86))                                                          # F1: opal white translucent roof panels


def paint(name, hx, rough=0.55):
    return principled(name, hexc(hx), rough=rough)


def _mapping(nt, angle, origin, vertical=False, scale=(1, 1, 1)):
    """Object coordinates → a frame with X along the Blender-XY direction 'angle' from the point 'origin'; Y = across (horizontal) or up (vertical)"""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    m1 = nt.nodes.new("ShaderNodeMapping")
    ca, sa = math.cos(-angle), math.sin(-angle)
    ox, oy = origin[0] * ca - origin[1] * sa, origin[0] * sa + origin[1] * ca
    m1.inputs["Rotation"].default_value = (0.0, 0.0, -angle)
    m1.inputs["Location"].default_value = (-ox, -oy, -origin[2])
    nt.links.new(tc.outputs["Object"], m1.inputs["Vector"])
    last = m1
    if vertical:
        m2 = nt.nodes.new("ShaderNodeMapping")
        m2.inputs["Rotation"].default_value = (-math.pi / 2, 0.0, 0.0)
        nt.links.new(m1.outputs["Vector"], m2.inputs["Vector"])
        last = m2
    if scale != (1, 1, 1):
        m3 = nt.nodes.new("ShaderNodeMapping")
        m3.inputs["Scale"].default_value = scale
        nt.links.new(last.outputs["Vector"], m3.inputs["Vector"])
        return last, m3
    return last, last


def tile(name, hx, grout_hx, size, kind, angle=0.0, origin=(0.0, 0.0, 0.0), vertical=False, offset=0.0, joint=0.002, rough=0.8):
    """matte porcelain: a joint pattern (size = (length, width); offset = the end joints' shift in every other row) over a soft tone
    variation: 'travertine' = linear veins along the tile, 'wood' = a grain along the plank, 'stone' = a soft mottling"""
    base = hexc(hx)
    m = principled(name, base, rough=rough)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    stretch = {"travertine": (1.2, 16.0, 1.0), "wood": (0.5, 30.0, 1.0), "stone": (2.5, 2.5, 2.5)}[kind]
    mp, mp_s = _mapping(nt, angle, origin, vertical, stretch)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = joint
    brick.inputs["Mortar Smooth"].default_value = 0.0
    brick.inputs["Bias"].default_value = 0.0
    brick.inputs["Brick Width"].default_value = size[0]
    brick.inputs["Row Height"].default_value = size[1]
    brick.offset = offset
    brick.offset_frequency = 2
    spread = 0.07 if kind == "wood" else 0.035
    brick.inputs["Color1"].default_value = (*[min(1.0, c * (1 + spread)) for c in base], 1)
    brick.inputs["Color2"].default_value = (*[c * (1 - spread) for c in base], 1)
    brick.inputs["Mortar"].default_value = (*hexc(grout_hx), 1)
    nt.links.new(mp.outputs["Vector"], brick.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.6
    nt.links.new(mp_s.outputs["Vector"], noise.inputs["Vector"])
    lo, hi = {"travertine": (0.93, 1.05), "wood": (0.90, 1.07), "stone": (0.95, 1.04)}[kind]
    rp = ramp(nt, noise.outputs["Fac"], (lo, lo, lo), (hi, hi, hi), 0.30, 0.70)
    mx = mix_rgb(nt, brick.outputs["Color"], rp.outputs["Color"], 1.0, "MULTIPLY")
    nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def wood_paint(name, hx, angle):
    """a light oak finish on the beams: a soft grain along the Blender-XY direction 'angle'"""
    base = hexc(hx)
    m = principled(name, base, rough=0.6)
    nt = m.node_tree
    _, mp = _mapping(nt, angle, (0.0, 0.0, 0.0), False, (0.5, 30.0, 30.0))
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    noise.inputs["Detail"].default_value = 5.0
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    rp = ramp(nt, noise.outputs["Fac"], tuple(c * 0.90 for c in base), tuple(min(1.0, c * 1.07) for c in base), 0.30, 0.70)
    nt.links.new(rp.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


# ---------- builders ----------
HALF = F.HALF
BIS = F.BIS
b_angle = lambda d: math.atan2(-d[1], d[0])                 # a model plan direction's angle in Blender's XY
b_pt = lambda p, z=0.0: (p[0], -p[1], z)                     # a model plan point in Blender's XY


def tag(o, tone):
    o["tone"] = tone
    return o


def mitred(name, W, p0, p1, h0, h1, mat):
    """a band along wall W from proud p0 to p1, heights h0-h1 above the deck, cut on the corner's bisector at E"""
    L = LEN[W]
    poly = [wplan(W, p0 / math.tan(HALF), p0), wplan(W, L, p0), wplan(W, L, p1), wplan(W, p1 / math.tan(HALF), p1)]
    return cobj(prism_object(name, poly, DECK_H + h0, DECK_H + h1, mat, GRP))


def strip_light(name, W, h, p, direction, energy, width=0.03):
    """an area light as long as wall W at height h, proud p, shining along direction, its long side along the wall"""
    L = LEN[W]
    c = wplan(W, L / 2, p)
    lo = clight(name, "AREA", B3(c[0], DECK_H + h, c[1]), energy, shape="RECTANGLE", size=L - 0.1, size_y=width)
    aim(lo, direction)
    q = lo.rotation_euler.to_quaternion()
    xaxis, zaxis = q @ Vector((1, 0, 0)), q @ Vector((0, 0, 1))
    wall_dir = to_b(FRAMES[W][0], 0.0).normalized()
    lo.rotation_euler.rotate_axis("Z", math.atan2(xaxis.cross(wall_dir).dot(zaxis), xaxis.dot(wall_dir)))
    return lo


def downlight(name, plan_xz, h, trim_r, lens_r, energy, beam_deg, soft):
    """a recessed downlight in a soffit at height h above the deck: a white trim, a glowing lens, a spot shining straight down"""
    y = DECK_H + h
    cobj(prism_object(name + "_trim", M["ngon"](plan_xz, trim_r, 20), y - 0.002, y + 0.001, MATS["trim_white"], GRP))
    cobj(prism_object(name + "_lens", M["ngon"](plan_xz, lens_r, 16), y - 0.003, y - 0.002, MATS["spot_lens"], GRP))
    sp = clight(name, "SPOT", B3(plan_xz[0], y - 0.006, plan_xz[1]), energy, spot_size=math.radians(beam_deg / SPOT_FWHM), spot_blend=1.0, shadow_soft_size=soft)
    aim(sp, Vector((0.0, 0.0, -1.0)))
    return sp


def open_ring(d):
    """the deck's three open edges moved d beyond the old deck edge: the points on wall E-A, the two front corners, on wall E-D"""
    q = off_poly(P5, [0, DECK_P + d, DECK_P + d, DECK_P + d, 0])
    return q[1:5]


def coping(name, mats):
    """the bullnose coping along the three open edges: one swept solid, mitred at the two front corners, a material per edge"""
    H, r = DECK_H + 0.002, F.NOSE_R
    prof = [(-F.COPING_W, H), (F.NOSE - r, H)]
    prof += [(F.NOSE - r + r * math.sin(t), H - r + r * math.cos(t)) for t in [math.pi * k / 10 for k in range(1, 10)]]
    prof += [(F.NOSE - r, H - 2 * r), (-0.004, H - 2 * r), (-0.004, DECK_H - 0.003), (-F.COPING_W, DECK_H - 0.003)]
    rings = [open_ring(d) for d, _ in prof]
    n = len(prof)
    verts = [B3(rings[k][j][0], prof[k][1], rings[k][j][1]) for k in range(n) for j in range(4)]
    faces, idx = [], []
    for j in range(3):
        for k in range(n):
            k2 = (k + 1) % n
            faces.append([k * 4 + j, k2 * 4 + j, k2 * 4 + j + 1, k * 4 + j + 1])
            idx.append(j)
    o = new_object(name, verts, faces, mats[0], GRP)
    for m in mats[1:]:
        o.data.materials.append(m)
    for f, j in zip(o.data.polygons, idx):
        f.material_index = j
    return cobj(o)


# ---------- the state that a concept changes on the existing scene (put back after its renders) ----------
restore_mats, hidden, tagged, restore_co = [], [], [], []


def separate_islands(o, step=0.0005):
    """the brackets, in the picture only: each plate is built of flat pieces that overlap in ONE plane (coincident faces render black once the
    paint is light): every piece is moved a different fraction of a millimetre along the plate's normal"""
    me = o.data
    restore_co.append((me, [v.co.copy() for v in me.vertices]))
    nrm = me.polygons[0].normal.copy()
    link = {i: set() for i in range(len(me.vertices))}
    for e in me.edges:
        a, b = e.vertices
        link[a].add(b); link[b].add(a)
    seen, islands = set(), []
    for i in link:
        if i in seen:
            continue
        stack, isl = [i], []
        seen.add(i)
        while stack:
            k = stack.pop()
            isl.append(k)
            for j in link[k]:
                if j not in seen:
                    seen.add(j); stack.append(j)
        islands.append(isl)
    for n, isl in enumerate(islands):
        d = nrm * ((n - (len(islands) - 1) / 2.0) * step)
        for k in isl:
            me.vertices[k].co += d
    me.update()


def repaint(match, mat):
    for o in bpy.data.objects:
        if o.type == "MESH" and match(o.name):
            for i, m in enumerate(o.data.materials):
                restore_mats.append((o, i, m))
                o.data.materials[i] = mat


def hide(match):
    for o in bpy.data.objects:
        if match(o.name) and not o.hide_render:
            o.hide_render = o.hide_viewport = True
            hidden.append(o)


def restore():
    for o, i, m in restore_mats:
        o.data.materials[i] = m
    for o in hidden:
        o.hide_render = o.hide_viewport = False
    for o in tagged:
        del o["tone"]
    for me, cos in restore_co:
        for v, co in zip(me.vertices, cos):
            v.co = co
        me.update()
    restore_mats.clear(); hidden.clear(); tagged.clear(); restore_co.clear()


starts = lambda *pre: (lambda n: n.startswith(pre))


def build_full(c):
    C = F.CONCEPTS[c]
    ftile, fsize, fcol, _, grout = C["floor"]
    kind = {"F1": "travertine", "F2": "wood", "F3": "stone"}[c]
    off = 1.0 / 3.0 if c == "F2" else 0.0
    wall_p = paint("wall_" + c, C["wall"][0])
    ceil_p = paint("ceiling_" + c, C["ceiling"][0], rough=0.6)
    metal_p = paint("metal_" + c, C["metal"][0], rough=0.45)
    lant_p = principled("lantern_" + c, hexc(C["lantern"]), rough=0.35, metallic=0.6 if c == "F1" else 0.0)
    # ---- the floor, the coping, the riser: the old deck top, coping, border band and step lights go ----
    hide(lambda n: n == "deck" or n.startswith(("coping_", "border_", "steplight_")))
    floor_m = tile("floor_" + c, fcol, grout, fsize, kind, 0.0, (F.X_JOINT0, -F.Z_ROW0, 0.0), offset=off)
    tag(cobj(prism_object("floor_" + c, deck, 0.0, DECK_H, floor_m, GRP)), "floor")
    d0, d1 = open_ring(0.0), open_ring(F.RISER_T)
    cop_m, k = [], 0
    for j, en in enumerate(("AB", "BC", "CD")):
        p, q = d0[j], d0[j + 1]
        ang = b_angle(sub(q, p))
        ref = (F.X_JOINT0, q[1]) if en == "BC" else (q if en == "AB" else p)                 # the joints start at the two front corners; on B–C they follow the floor's
        acr = (-math.sin(ang), math.cos(ang))
        o_h = (ref[0] - 1.0 * acr[0], -ref[1] - 1.0 * acr[1], 0.0)                           # one 2.0 "row" centred on the edge: only the cross joints show
        cop_m.append(tile("coping_%s_%s" % (c, en), fcol, grout, (fsize[0], 2.0), kind, ang, o_h))
        rz = 0.10 if c == "F2" else 0.0                                                      # F2: a full plank over a 0.10 cut one
        ris_m = tile("riser_%s_%s" % (c, en), fcol, grout, (fsize[0], 0.20 if c == "F2" else 0.30), kind, ang, (ref[0], -ref[1], rz), vertical=True)
        cobj(prism_object("riser_%s_%s" % (c, en), [d0[j], d0[j + 1], d1[j + 1], d1[j]], 0.0, DECK_H + 0.002 - 2 * F.NOSE_R + 0.001, ris_m, GRP))
    tag(coping("coping_" + c, cop_m), "floor")
    # ---- the walls: the plain sealed build-up, the skirting 0.10 in the floor tile, the cornice (F1, F2) ----
    cd = C["cornice_d"]
    soffit = FACE_H - F.CORNICE_H
    face_top = FACE_H - 0.001 if c == "F3" else soffit + 0.01
    for W in ("E-A", "E-D"):
        L = LEN[W]
        u, n_in = FRAMES[W]
        tag(cobj(box("face_%s_%s" % (c, W), W, 0.0, L, F.SKIRT_H - 0.01, face_top, 0.0, BUILD, wall_p, GRP)), "wall")
        sk_m = tile("skirt_%s_%s" % (c, W), fcol, grout, (fsize[0], 2.0), kind, b_angle(u), (0.0, 0.0, DECK_H - 1.0), vertical=True)
        mitred("skirting_%s_%s" % (c, W), W, BUILD, BUILD + F.SKIRT_T, 0.0, F.SKIRT_H, sk_m)
        if cd:
            mitred("cornice_%s_%s" % (c, W), W, 0.0, BUILD + cd, soffit, FACE_H, wall_p)
            mitred("cornice_up_%s_%s" % (c, W), W, 0.0, BUILD + cd, FACE_H, FACE_H + (M["ROOF_D"] - 0.001 if c == "F1" else F.BOARD_UP + 0.005), ceil_p)   # the beam-to-wall line closed: the box runs up between the beams
            if W == "E-D":
                h0, h1 = (0.50, 0.10) if c == "F1" else (0.55, 0.15)                         # the driver box's hatch (F1: clear of the grazer at 3.50)
                cobj(box("driver_hatch_%s" % c, W, L - h0, L - h1, soffit - 0.003, soffit + 0.001, BUILD + 0.01, BUILD + 0.08, wall_p, GRP))
        if c == "F1":
            cobj(box("cornice_channel_%s_%s" % (c, W), W, 0.24, L - 0.02, soffit - 0.002, soffit + 0.001, BUILD + cd - 0.035, BUILD + cd - 0.015, MATS["led30"], GRP))
            strip_light("wash_%s_%s" % (c, W), W, soffit - 0.01, BUILD + cd - 0.025, to_b(mul(n_in, -0.45), -1.0), WASH_BW * F.WASH_DIM_F1)
            for s in S.grazers(W):
                downlight("grazer_%s_%d" % (W, int(round(s * 100))), wplan(W, s, BUILD + F.GRAZER_OFF), soffit, S.GRAZER_DIA / 2, 0.011, GRAZER_BW, F.GRAZER_BEAM, 0.012)
        if c == "F2":
            cobj(box("cornice_channel_%s_%s" % (c, W), W, 0.14, L - 0.02, soffit - 0.002, soffit + 0.001, BUILD + cd - 0.03, BUILD + cd - 0.012, MATS["led"], GRP))
            strip_light("wash_%s_%s" % (c, W), W, soffit - 0.01, BUILD + cd - 0.02, to_b(mul(n_in, -0.45), -1.0), WASH_BW)
        if c == "F3":                                            # the light slot: the strip's sealed profile closes its top, the diffuser faces down
            mitred("slot_profile_%s" % W, W, BUILD, BUILD + F.SLOT_W, F.CEIL_H3 + 0.047, FACE_H - 0.0005, MATS["trim_white"])
            mitred("slot_diffuser_%s" % W, W, BUILD + 0.012, BUILD + F.SLOT_W - 0.012, F.CEIL_H3 + 0.045, F.CEIL_H3 + 0.0475, MATS["led"])
            strip_light("slot_%s" % W, W, F.CEIL_H3 + 0.040, BUILD + F.SLOT_W / 2, Vector((0.0, 0.0, -1.0)), WASH_BW, width=0.02)
        for pid, wall, along, h, what, note in S.POINTS:          # the power points and the switch (P2 / P3 at 2.06 from E)
            if wall != W:
                continue
            if pid in ("P2", "P3"):
                along = S.PLAIN_P23
            pw = 0.146 if pid == "S1" else 0.086
            cobj(box("plate_%s_%s" % (c, pid), W, along - pw / 2, along + pw / 2, h - 0.043, h + 0.043, BUILD, BUILD + 0.012, MATS["ivory"], GRP))
    # ---- the ceiling ----
    mid = off_poly(P5, [ROOF_W - 0.03, ROOF_O - 0.03, ROOF_O - 0.03, ROOF_O - 0.03, ROOF_W - 0.03])      # a line inside the roof frame's width
    if c == "F1":
        repaint(lambda n: n == "roof_sheet", MATS["opal"])
        repaint(starts("roof_beam"), ceil_p)
        downlight("corner_E", F.CORNER_PT, soffit, S.CORNER_DIA / 2, 0.02, CORNER_BW, F.CORNER_BEAM, 0.03)
        for o in bpy.data.objects:
            if o.name == "roof_sheet" or o.name.startswith("roof_beam"):
                tagged.append(tag(o, "ceiling"))
    if c == "F2":
        board_m = tile("boards_" + c, C["ceiling"][0], "#A8946F", (M["BEAM_S"], F.BOARD_W), "wood", 0.0, (M["cx"], 0.0, 0.0), joint=0.004, rough=0.6)
        tag(cobj(prism_object("ceiling_boards", mid, top + F.BOARD_UP, top + F.BOARD_UP + F.BOARD_T, board_m, GRP)), "ceiling")
        repaint(starts("roof_beam"), wood_paint("beam_oak", C["ceiling"][0], math.pi / 2))
        for o in bpy.data.objects:
            if o.name.startswith("roof_beam"):
                tagged.append(tag(o, "ceiling"))
        for pid, p in F.pinholes():
            downlight("pin_" + pid, p, FACE_H + F.BOARD_UP, F.PIN_DIA / 2, 0.015, PIN_BW, F.PIN_BEAM, 0.015)
    if c == "F3":
        h3 = F.CEIL_H3
        c0 = add(E, mul(BIS, (BUILD + F.SLOT_W) / math.sin(HALF)))
        poly = [c0, wplan("E-A", LEN["E-A"], BUILD + F.SLOT_W), wplan("E-A", LEN["E-A"], -0.10), mid[1], mid[2], mid[3], mid[4], wplan("E-D", LEN["E-D"], -0.10), wplan("E-D", LEN["E-D"], BUILD + F.SLOT_W)]
        tag(cobj(prism_object("ceiling_slab", poly, DECK_H + h3, top - 0.001, ceil_p, GRP)), "ceiling")
        outer = off_poly(P5, [ROOF_W + 0.004, ROOF_O + 0.004, ROOF_O + 0.004, ROOF_O + 0.004, ROOF_W + 0.004])
        for i in (1, 2, 3):                                      # the edge trim on the three open sides: it closes the ceiling's edge under the fascia
            cobj(prism_object("ceiling_trim_%d" % i, [outer[i], outer[i + 1], mid[i + 1], mid[i]], DECK_H + h3 - 0.003, top + 0.010, metal_p, GRP))
        for pid, p in F.grid4():
            downlight("down_" + pid, p, h3, F.PIN_DIA / 2, 0.02, PIN_BW, F.PIN_BEAM, 0.02)
        s0, s1, p0, p1 = F.HATCH_F3                              # the drivers' hatch in the ceiling near D
        cobj(prism_object("driver_hatch_F3", [wplan("E-D", s0, p0), wplan("E-D", s1, p0), wplan("E-D", s1, p1), wplan("E-D", s0, p1)], DECK_H + h3 - 0.002, DECK_H + h3 + 0.001, ceil_p, GRP))
        # the corner light line: a diffuser 0.02 wide across the corner of the two new faces, 2.00 → the ceiling
        sc, t = BUILD / math.tan(HALF), (F.LINE_W / 2) / math.sin(HALF)
        qa, qd = wplan("E-A", sc + t, BUILD + 0.0006), wplan("E-D", sc + t, BUILD + 0.0006)
        v = [B3(qa[0], DECK_H + F.LINE_H0, qa[1]), B3(qd[0], DECK_H + F.LINE_H0, qd[1]), B3(qd[0], DECK_H + h3, qd[1]), B3(qa[0], DECK_H + h3, qa[1])]
        cobj(new_object("corner_line", v, [[0, 1, 2, 3]], MATS["line_glow"], GRP, recalc=False))
        for nm in ("LIGHT1_plate", "LIGHT1_ring"):               # the lanterns' plate on the new ceiling (the lanterns stay where they hang)
            o = bpy.data.objects[nm].copy()
            o.data = o.data.copy()
            o.name = nm + "_F3"
            o.location.z -= FACE_H - h3
            bpy.data.collections[GRP].objects.link(o)
            cobj(o)
    # ---- the paint: posts, brackets, fascia (roof frame and bars), half panels; the lanterns' frames ----
    repaint(starts("post_", "bracket_", "roof_frame_", "roof_bar_", "panel_"), metal_p)
    for o in bpy.data.objects:
        if o.name.startswith("bracket_"):
            separate_islands(o)
    repaint(lambda n: n.startswith(("LIGHT1_plate", "LIGHT1_ring", "LIGHT1_cord_")) or (n.startswith("LIGHT1_star_") and n.endswith("_wire")), lant_p)
    # ---- the seats against the walls move off the old face by the build-up (the pictures only) ----
    moved = []
    for o in bpy.data.objects:                                   # the beams 1.5 mm up, in the picture only: their undersides are coplanar with the roof bars'
        if o.name.startswith("roof_beam"):                       # and the frame's, which renders as black squares at every crossing once the paint is light
            o.location.z += 0.0015
            moved.append((o, Vector((0.0, 0.0, 0.0015))))
    for fid, W in (("S1", "E-D"), ("C1", "E-D"), ("C2", "E-D"), ("S2", "E-A"), ("C3", "E-A")):
        d = to_b(mul(FRAMES[W][1], BUILD), 0.0)
        for o in bpy.data.objects:
            if o.name.startswith(fid + "_") and o.name[len(fid) + 1:].isdigit():
                o.location += d
                moved.append((o, d))
    d = to_b(mul(BIS, BUILD / math.sin(HALF)), 0.0)
    for o in bpy.data.objects:
        if o.name.startswith("C0_") and o.name[3:].isdigit():
            o.location += d
            moved.append((o, d))
    return moved


# ---------- the tone check: in a render, which pixels show the floor, the walls, the ceiling; their median colour ----------
def tone_pixels(cam, step=6):
    """pixel → the surface it shows first ('floor' / 'wall' / 'ceiling'), by casting a ray through every step-th pixel"""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    tr, br, bl, tl = cam.data.view_frame(scene=scene)
    rot_q, org = cam.matrix_world.to_quaternion(), cam.matrix_world.translation
    Wp, Hp = opt["size"]
    out = {"floor": [], "wall": [], "ceiling": []}
    for py in range(step // 2, Hp, step):
        for px in range(step // 2, Wp, step):
            u, v = (px + 0.5) / Wp, 1.0 - (py + 0.5) / Hp
            d = (rot_q @ (bl + (br - bl) * u + (tl - bl) * v)).normalized()
            hit, loc, nrm, _, obj, _ = scene.ray_cast(dg, org, d)
            if not hit or "tone" not in obj:
                continue
            t = obj["tone"]
            if (t == "floor" and nrm.z > 0.9) or (t == "ceiling" and nrm.z < -0.9) or (t == "wall" and abs(nrm.z) < 0.1):
                out[t].append((px, py))
    return out


def srgb_lab(rgb):
    lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
    X = (0.4124 * lin[0] + 0.3576 * lin[1] + 0.1805 * lin[2]) / 0.95047
    Y = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    Z = (0.0193 * lin[0] + 0.1192 * lin[1] + 0.9505 * lin[2]) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return (116 * f(Y) - 16, 500 * (f(X) - f(Y)), 200 * (f(Y) - f(Z)))


TONE_COLS = ["concept", "view", "floor_hex", "floor_L", "walls_hex", "walls_L", "ceiling_hex", "ceiling_L", "dE_floor_walls", "dE_walls_ceiling", "dE_floor_ceiling", "order", "three_distinct_tones"]
DE_MIN = 4.0                                                # two patches read as distinct tones from a CIE76 difference of about 4


def tone_row(c, view, path, pix):
    img = bpy.data.images.load(path)
    Wp, Hp = img.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(Hp, Wp, 4)[::-1]     # row 0 = the top
    bpy.data.images.remove(img)
    row, lab = {"concept": c, "view": view}, {}
    for key, name in (("floor", "floor"), ("wall", "walls"), ("ceiling", "ceiling")):
        pts = pix[key]
        if len(pts) < 40:
            row[name + "_hex"], row[name + "_L"] = "not in view", ""
            continue
        med = np.median(np.array([a[py, px, :3] for px, py in pts]), axis=0)
        lab[name] = srgb_lab([float(v) for v in med])
        row[name + "_hex"] = "#%02X%02X%02X" % tuple(int(round(float(v) * 255)) for v in med)
        row[name + "_L"] = "%.0f" % lab[name][0]
    dE = lambda p, q: math.dist(lab[p], lab[q]) if p in lab and q in lab else None
    ds = {"dE_floor_walls": dE("floor", "walls"), "dE_walls_ceiling": dE("walls", "ceiling"), "dE_floor_ceiling": dE("floor", "ceiling")}
    for k, v in ds.items():
        row[k] = "" if v is None else "%.1f" % v
    row["order"] = " > ".join(k for k, _ in sorted(lab.items(), key=lambda kv: -kv[1][0]))
    seen = [v for v in ds.values() if v is not None]
    row["three_distinct_tones"] = ("yes" if min(seen) >= DE_MIN else "NO") if len(lab) == 3 else ("%d of 3 in view: %s" % (len(lab), ("distinct" if seen and min(seen) >= DE_MIN else "NOT distinct") if seen else "-"))
    return row


def write_tones(rows_new):
    path = os.path.join(opt["out"], "tones.csv")
    rows = []
    if os.path.exists(path):
        rows = [r for r in csv.DictReader(open(path, encoding="utf-8")) if (r["concept"], r["view"]) not in {(n["concept"], n["view"]) for n in rows_new}]
    rows = sorted(rows + rows_new, key=lambda r: (r["concept"], opt["views"].index(r["view"]) if r["view"] in opt["views"] else 99))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        wr = csv.DictWriter(f, fieldnames=TONE_COLS, lineterminator="\n")
        wr.writeheader()
        wr.writerows(rows)


if __name__ == "__main__":                                   # blender/build_full2.py reads this file for its helpers and renders its own concepts
    print("Blender %s · Cycles on %s · %d samples · %d x %d · exposure day %+.1f / night %+.1f" % (bpy.app.version_string, w["device"], opt["samples"], *opt["size"], opt["exposure_day"], opt["exposure_night"]))
    print("LIGHT LEVELS (Blender watts): wash %.1f per wall (F1 %.1f) | grazer %.0f | corner %.0f | pinhole / downlight %.0f | corner line emission %.1f" % (WASH_BW, WASH_BW * F.WASH_DIM_F1, GRAZER_BW, CORNER_BW, PIN_BW, _line_strength))
    times, tones = [], []
    os.makedirs(opt["out"], exist_ok=True)
    for c in SELECT:
        moved = build_full(c)
        os.makedirs(os.path.join(opt["out"], c), exist_ok=True)
        for view in opt["views"]:
            cam, mode = view.split("_")[0], view.split("_")[-1]
            set_night(mode == "night")
            scene.camera = bpy.data.objects[CAMS[cam]]
            scene.render.filepath = os.path.join(opt["out"], c, view + ".png")
            pix = tone_pixels(scene.camera)
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            dt = time.time() - t0
            times.append((c, view, dt))
            row = tone_row(c, view, scene.render.filepath, pix)
            tones.append(row)
            print("rendered %s %s in %.1f s | tones: floor %s L %s · walls %s L %s · ceiling %s L %s · %s · distinct: %s" % (c, view, dt, row["floor_hex"], row["floor_L"], row["walls_hex"], row["walls_L"], row["ceiling_hex"], row["ceiling_L"], row["order"], row["three_distinct_tones"]), flush=True)
            write_tones(tones)
        restore()                                                # first: the F3 copies of the lanterns' plate are repainted too
        clear_concept(moved)
    print("RENDER TIMES " + " | ".join("%s/%s %.1f s" % t for t in times) + " | " + w["device"])
    if sys.platform == "win32":
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)                   # ES_CONTINUOUS alone: the laptop may sleep again
