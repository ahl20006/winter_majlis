"""build_walls.py · Winter majlis · the THREE wall concepts (A round arch / B pointed arch / C full stone + wood) rendered on the existing scene.

Run headless from the repo root:   blender -b -P blender/build_walls.py -- [--samples 64] [--size 1200 900] [--concepts A,B,C] [--views CAM4_day,...]
It builds the existing scene (blender/build_scene.py: the shell, layout-2, the trees, the lights, the cameras), then for each concept adds the
new wall build-up in front of walls E-A and E-D from 3d/walls_spec.py (the same numbers as data/walls.csv and the drawings), renders
CAM4_day, CAM4_night, CAM2_night and the new CAM5_close_night (seated eye 1.10 m, 2.0 m from wall E-A, looking at the arch / relief) to
renders/walls/<concept>/<view>.png, and removes the concept again. Night = the sun off, a dim moonlit sky, all the warm lights on.
Nothing of the shell, layout-2, the trees or the existing renders is changed. The seats that stand against the walls are pushed off the old
face by the build-up (0.065) in the concept pictures only (data/layout_2.csv is not changed; see the report).
APPROXIMATED for the picture: the relief surfaces (a procedural "crumpled stone" heightfield, a star-pattern heightfield), the pearl paint,
the LED strips as emissive ribbons + area lights, the light levels, the night sky, the sconces' and plates' shapes.
"""
import bpy
import importlib.util
import math
import os
import random
import sys
import time
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = {"samples": 64, "size": (1200, 900), "concepts": ["A", "B", "C"], "views": ["CAM4_day", "CAM4_night", "CAM2_night", "CAM5_close_night"],
       "out": os.path.join(ROOT, "renders", "walls"), "exposure_day": -2.4, "exposure_night": -0.6}
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--samples":
        opt["samples"] = int(argv[i + 1]); i += 2
    elif a == "--size":
        opt["size"] = (int(argv[i + 1]), int(argv[i + 2])); i += 3
    elif a == "--concepts":
        opt["concepts"] = argv[i + 1].split(","); i += 2
    elif a == "--views":
        opt["views"] = argv[i + 1].split(","); i += 2
    elif a == "--out":
        opt["out"] = argv[i + 1]; i += 2
    elif a == "--exposure-night":
        opt["exposure_night"] = float(argv[i + 1]); i += 2
    elif a == "--exposure-day":
        opt["exposure_day"] = float(argv[i + 1]); i += 2
    else:
        i += 1

# ---------- the existing scene ----------
g = {"__file__": os.path.join(HERE, "build_scene.py"), "__name__": "__walls__"}
exec(open(os.path.join(HERE, "build_scene.py"), encoding="utf-8").read(), g)
M, MATS, B3, scene = g["M"], g["MATS"], g["B3"], g["scene"]
new_object, prism_object, group, camera = g["new_object"], g["prism_object"], g["group"], g["camera"]
principled, varied, mix_rgb, ramp, math_node = g["principled"], g["varied"], g["mix_rgb"], g["ramp"], g["math_node"]
add, sub, mul, unit, norm = g["add"], g["sub"], g["mul"], g["unit"], g["norm"]
DECK_H, top, E = g["DECK_H"], g["top"], g["E"]
_s = importlib.util.spec_from_file_location("walls_spec", os.path.join(ROOT, "3d", "walls_spec.py"))
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)

FRAMES = {"E-A": (M["uA"], M["WALLS"]["E-A"][1]), "E-D": (M["uD"], M["WALLS"]["E-D"][1])}   # along, inward normal


def wplan(W, s, p):
    u, n = FRAMES[W]
    return (E[0] + u[0] * s + n[0] * p, E[1] + u[1] * s + n[1] * p)


def wp(W, s, h, p):
    x, z = wplan(W, s, p)
    return B3(x, DECK_H + h, z)


def wall_angle(W):
    """the wall's direction in Blender's XY (for the tile and grain mappings)"""
    u = FRAMES[W][0]
    return math.atan2(-u[1], u[0])


# ---------- materials for the concepts ----------
CMATS = {}


def tex_wall(nt, W, scale=(1, 1, 1)):
    """Object coordinates turned so that X runs along the wall and Y up (two chained Mapping nodes)"""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    m1 = nt.nodes.new("ShaderNodeMapping")
    m1.inputs["Rotation"].default_value = (0.0, 0.0, -wall_angle(W))
    m2 = nt.nodes.new("ShaderNodeMapping")
    m2.inputs["Rotation"].default_value = (-math.pi / 2, 0.0, 0.0)
    m2.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], m1.inputs["Vector"])
    nt.links.new(m1.outputs["Vector"], m2.inputs["Vector"])
    return m2


def hexc(h):
    h = h.lstrip("#")
    return tuple(((int(h[i:i + 2], 16) / 255.0) ** 2.2) for i in (0, 2, 4))     # sRGB hex -> linear


def matte(name, col):
    m = g["wall_material"](name, hexc(col))
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    CMATS[name] = m
    return m


def pearl(name, col):
    """pearl / satin paint on the relief: a clear coat, low roughness, a fine sparkle in the normal"""
    m = principled(name, hexc(col), rough=0.32, coat=1.0, sheen=0.35)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    if "Coat Roughness" in bsdf.inputs:
        bsdf.inputs["Coat Roughness"].default_value = 0.12
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 900.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    CMATS[name] = m
    return m


def travertine(name, W):
    m = principled(name, (0.86, 0.80, 0.68), rough=0.72)                                 # light cream travertine
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    mp = tex_wall(nt, W)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.002
    brick.inputs["Brick Width"].default_value = 1.20
    brick.inputs["Row Height"].default_value = 0.60
    brick.offset = 0.5
    brick.offset_frequency = 2
    brick.inputs["Color1"].default_value = (0.86, 0.80, 0.68, 1)
    brick.inputs["Color2"].default_value = (0.83, 0.77, 0.65, 1)
    brick.inputs["Mortar"].default_value = (0.66, 0.61, 0.52, 1)
    nt.links.new(mp.outputs["Vector"], brick.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 9.0
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    rp = ramp(nt, noise.outputs["Fac"], (0.92, 0.88, 0.78), (0.78, 0.71, 0.58), 0.3, 0.7)
    mx = mix_rgb(nt, brick.outputs["Color"], rp.outputs["Color"], 0.6, "MULTIPLY")
    nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    CMATS[name] = m
    return m


def oak(name, W):
    """light oak / natural ash WPC: pale warm, a soft vertical grain"""
    m = principled(name, (0.70, 0.58, 0.42), rough=0.5, coat=0.2)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    mp = tex_wall(nt, W, (8, 1, 8))
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = 14.0
    wave.inputs["Distortion"].default_value = 3.0
    wave.inputs["Detail"].default_value = 2.0
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    rp = ramp(nt, wave.outputs["Color"], (0.58, 0.46, 0.32), (0.76, 0.65, 0.49))
    nt.links.new(rp.outputs["Color"], bsdf.inputs["Base Color"])
    CMATS[name] = m
    return m


principled("ivory", (0.90, 0.88, 0.80), rough=0.35)
principled("bronze", (0.72, 0.60, 0.42), rough=0.35, metallic=0.9)                  # light bronze (the sconces)
principled("channel", (0.30, 0.30, 0.30), rough=0.5, metallic=0.8)
principled("led", (1, 1, 1), rough=0.5, emission=(1.0, 0.74, 0.46), strength=28.0)
travertine("skirt_E-A", "E-A")
travertine("skirt_E-D", "E-D")

# ---------- wall-plane mesh builders ----------


def slab(name, W, loops, p0, p1, mat, grp):
    """a solid in the wall plane: loops of (s, h) (the first outer, the others holes), from proud p0 to p1"""
    tris = tessellate_polygon([[Vector((s, h, 0.0)) for s, h in loop] for loop in loops])
    flat = [q for loop in loops for q in loop]
    n = len(flat)
    verts = [wp(W, s, h, p0) for s, h in flat] + [wp(W, s, h, p1) for s, h in flat]
    faces = [list(t) for t in tris] + [[i + n for i in t] for t in tris]
    o = 0
    for loop in loops:
        L = len(loop)
        faces += [[o + i, o + (i + 1) % L, n + o + (i + 1) % L, n + o + i] for i in range(L)]
        o += L
    return new_object(name, verts, faces, mat, grp)


def box(name, W, s0, s1, h0, h1, p0, p1, mat, grp):
    return slab(name, W, [[(s0, h0), (s1, h0), (s1, h1), (s0, h1)]], p0, p1, mat, grp)


def heightfield(name, W, s0, s1, h0, h1, base, fn, mat, grp, step=0.012):
    ns, nh = int((s1 - s0) / step) + 2, int((h1 - h0) / step) + 2
    verts, faces = [], []
    for j in range(nh):
        h = h0 + (h1 - h0) * j / (nh - 1)
        for i in range(ns):
            s = s0 + (s1 - s0) * i / (ns - 1)
            verts.append(wp(W, s, h, base + fn(s, h)))
    for j in range(nh - 1):
        for i in range(ns - 1):
            a = j * ns + i
            faces.append([a, a + 1, a + ns + 1, a + ns])
    return new_object(name, verts, faces, mat, grp, smooth=True, recalc=False)


def ribbon(name, W, pts, p0, p1, mat, grp):
    """an emissive ribbon along a polyline (s, h) in the wall plane, spanning proud p0 -> p1 (its face looks along the wall plane)"""
    verts, faces = [], []
    for s, h in pts:
        verts += [wp(W, s, h, p0), wp(W, s, h, p1)]
    for k in range(len(pts) - 1):
        faces.append([2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2])
    return new_object(name, verts, faces, mat, grp, recalc=False)


# ---------- the relief heightfields ----------
_perm = list(range(256))
random.Random(5).shuffle(_perm)
_perm += _perm


def _hash(x, y, seed):
    return _perm[(_perm[(x + seed) & 255] + y) & 255] / 255.0


def vnoise(x, y, seed=0):
    xi, yi = math.floor(x), math.floor(y)
    fx, fy = x - xi, y - yi
    sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    a, b, c, d = _hash(xi, yi, seed), _hash(xi + 1, yi, seed), _hash(xi, yi + 1, seed), _hash(xi + 1, yi + 1, seed)
    return (a + (b - a) * sx) * (1 - sy) + (c + (d - c) * sx) * sy


def crumpled(amp, scale=7.0, seed=1):
    """heavy crumpled 'stone' relief: ridged fractal noise (sharp creases and peaks), 0 .. amp"""
    def fn(s, h):
        v, a, f = 0.0, 1.0, scale
        for o in range(5):
            n = 1.0 - abs(2.0 * vnoise(s * f + 3.1 * o, h * f + 1.7 * o, seed + o) - 1.0)
            v += a * n * n
            a *= 0.5
            f *= 2.1
        return amp * v / 1.9
    return fn


def star_pattern(amp=0.018, cell=0.30, bevel=0.012):
    """a SOLID 8-point star tiling (two squares, one turned 45°) raised amp with a soft bevel: Islamic geometric relief, no perforation"""
    r1 = cell * 0.36
    def fn(s, h):
        u, v = (s % cell) - cell / 2, (h % cell) - cell / 2
        d_sq = r1 - max(abs(u), abs(v))
        d_rot = (r1 * math.sqrt(2) - (abs(u) + abs(v))) / math.sqrt(2)
        d = max(d_sq, d_rot)
        return amp * max(0.0, min(1.0, d / bevel + 0.5))
    return fn


# ---------- the concept ----------
BUILD, CORN_H, CORN_D, SK_H, SK_T, FACE_H = S.BUILDUP, S.CORNICE_H, S.CORNICE_D, S.SKIRT_H, S.SKIRT_T, S.FACE_H
LEN = S.WALL_LEN
concept_objs = []


def cobj(o):
    concept_objs.append(o)
    return o


def clight(name, kind, loc, energy, color=(1.0, 0.72, 0.45), **kw):
    lamp = bpy.data.lights.new(name, kind)
    lamp.energy, lamp.color = energy, color
    for k, v in kw.items():
        setattr(lamp, k, v)
    lo = bpy.data.objects.new(name, lamp)
    lo.location = loc
    group("concept").objects.link(lo)
    concept_objs.append(lo)
    return lo


def aim(obj, direction):
    obj.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()


def to_b(vec_plan, dy):
    """a model plan direction (+ a vertical part) as a Blender vector"""
    return Vector((vec_plan[0], -vec_plan[1], dy))


def build_concept(c):
    C = S.CONCEPTS[c]
    kind = C["arch"]
    grp = "concept"
    field_col = C["field"][1] if C["field"] else None
    for W in ("E-A", "E-D"):
        L = LEN[W]
        u, n_in = FRAMES[W]
        # the new face between the skirting and the cornice, with the arch opening cut out (A, B)
        outer = [(0.0, SK_H - 0.01), (L, SK_H - 0.01), (L, FACE_H - CORN_H + 0.01), (0.0, FACE_H - CORN_H + 0.01)]
        loops = [outer] + ([S.arch_outline(kind)] if kind else [])
        if c == "C":
            face_mat = pearl("pearl_C", C["relief"][1].split()[0]) if W == "E-A" else oak("oak_C", W)
        else:
            face_mat = matte("matte_%s" % c, field_col.split()[0])
        cobj(slab("face_%s_%s" % (c, W), W, loops, 0.0, BUILD, face_mat, grp))
        # the cornice (a box under the beams) with the LED channel at its front lip, and the wash light
        corn_mat = matte("matte_%s" % c, field_col.split()[0]) if field_col else MATS["cream"]
        cobj(box("cornice_%s_%s" % (c, W), W, 0.0, L, FACE_H - CORN_H, FACE_H, 0.0, BUILD + CORN_D, corn_mat, grp))
        cobj(box("cornice_channel_%s_%s" % (c, W), W, 0.02, L - 0.02, FACE_H - CORN_H - 0.002, FACE_H - CORN_H + 0.001, BUILD + CORN_D - 0.03, BUILD + CORN_D - 0.012, MATS["led"], grp))
        if W == "E-D":                                           # the driver box's access hatch on the cornice's underside near D
            cobj(box("driver_hatch_%s" % c, W, L - 0.55, L - 0.15, FACE_H - CORN_H - 0.003, FACE_H - CORN_H + 0.001, BUILD + 0.01, BUILD + CORN_D - 0.04, corn_mat, grp))
        lc = wplan(W, L / 2, BUILD + CORN_D - 0.02)
        lo = clight("wash_%s_%s" % (c, W), "AREA", B3(lc[0], DECK_H + FACE_H - CORN_H - 0.01, lc[1]), 70.0, shape="RECTANGLE", size=L - 0.1, size_y=0.03)
        aim(lo, to_b(mul(n_in, -0.45), -1.0))
        lo.rotation_euler.rotate_axis("Z", 0.0)
        # the area light's long side along the wall: rotate about its own Z until its X axis follows the wall
        q = lo.rotation_euler.to_quaternion()
        xaxis = q @ Vector((1, 0, 0))
        wall_dir = to_b(u, 0.0).normalized()
        ang = math.atan2(xaxis.cross(wall_dir).dot(q @ Vector((0, 0, 1))), xaxis.dot(wall_dir))
        lo.rotation_euler = (q @ Vector((0, 0, 1))).to_track_quat("Z", "Y").to_euler() if False else lo.rotation_euler
        lo.rotation_euler.rotate_axis("Z", ang)
        # the skirting
        cobj(box("skirting_%s_%s" % (c, W), W, 0.0, L, 0.0, SK_H, BUILD, BUILD + SK_T, CMATS["skirt_" + W], grp))
        # the arch (A, B): the band, the relief in the niche, the strip, the downlight
        if kind:
            inner, outerb = S.arch_outline(kind), S.arch_outline(kind, S.BAND_W)
            cobj(slab("band_%s_%s" % (c, W), W, [outerb, inner], BUILD - S.NICHE_BACK, BUILD + S.BAND_PROUD, matte("matte_%s" % c, field_col.split()[0]), grp))
            fn = crumpled(0.03, seed=3 if W == "E-A" else 9) if c == "A" else star_pattern()
            rel_mat = pearl("pearl_%s" % c, C["relief"][1].split()[0])
            cobj(heightfield("relief_%s_%s" % (c, W), W, S.ARCH_S0 - 0.05, S.ARCH_S1 + 0.05, SK_H - 0.02, S.ARCH_TOP + 0.05, BUILD - S.NICHE_BACK, fn, rel_mat, grp))
            # the strip: a ribbon just inside the band's inner edge, in the reveal, facing across the niche (A: a halo; B: grazing)
            edge = S.arch_outline(kind, -0.006)
            cobj(ribbon("strip_%s_%s" % (c, W), W, edge, BUILD + 0.012, BUILD + 0.024, MATS["led"], grp))
            if c == "A":
                sp = clight("down_%s_%s" % (c, W), "SPOT", wp(W, S.ARCH_C, S.ARCH_TOP - 0.04, BUILD + 0.03), 30.0, spot_size=math.radians(24.0), spot_blend=0.4, shadow_soft_size=0.01)
                aim(sp, to_b(mul(n_in, 0.08), -1.0))
        # the wainscot (B)
        if C["wainscot"]:
            hole = [(S.ARCH_S0 - S.BAND_W - 0.002, SK_H - 0.02), (S.ARCH_S1 + S.BAND_W + 0.002, SK_H - 0.02), (S.ARCH_S1 + S.BAND_W + 0.002, 1.10 + 0.02), (S.ARCH_S0 - S.BAND_W - 0.002, 1.10 + 0.02)]
            wl = [[(0.0, SK_H), (L, SK_H), (L, 1.10), (0.0, 1.10)], hole]
            cobj(slab("wainscot_%s_%s" % (c, W), W, wl, BUILD, BUILD + 0.010, travertine("trav_%s" % W, W), grp))
        # the full stone relief on E-A and the fluted WPC on E-D (C)
        if c == "C" and W == "E-A":
            cobj(heightfield("relief_C_E-A", W, 0.0, L, SK_H, FACE_H - CORN_H, BUILD - 0.01, crumpled(0.035, scale=4.0, seed=21), pearl("pearl_C", C["relief"][1].split()[0]), grp, step=0.015))
        if c == "C" and W == "E-D":
            s = 0.0225
            k = 0
            while s + 0.03 <= L:
                cobj(box("flute_%d" % k, W, s, s + 0.03, SK_H, FACE_H - CORN_H, BUILD, BUILD + 0.012, CMATS["oak_C"], grp))
                s += 0.045
                k += 1
            for sc in S.SCONCES:
                pc = wplan(W, sc, BUILD + 0.06)
                cobj(prism_object("sconce_%d" % int(sc * 100), M["ngon"](pc, 0.05, 16), DECK_H + 1.70, DECK_H + 1.90, MATS["bronze"], grp))
                for dy, hh in ((1.0, 1.91), (-1.0, 1.69)):
                    sp = clight("sconce_%d_%s" % (int(sc * 100), "up" if dy > 0 else "dn"), "SPOT", B3(pc[0], DECK_H + hh, pc[1]), 14.0, spot_size=math.radians(70.0), spot_blend=0.6, shadow_soft_size=0.03)
                    aim(sp, to_b(mul(n_in, -0.15), dy))
        # the power points and the switch
        for pid, wall, along, h, what, note in S.POINTS:
            if wall != W:
                continue
            if pid in ("P2", "P3"):
                along = S.P23_ALONG[c]
            w = 0.146 if pid == "S1" else 0.086
            cobj(box("plate_%s_%s" % (c, pid), W, along - w / 2, along + w / 2, h - 0.043, h + 0.043, BUILD, BUILD + 0.012, MATS["ivory"], grp))
    # the seats against the walls move off the old face by the build-up (the pictures only)
    moved = []
    for fid, W in (("S1", "E-D"), ("C1", "E-D"), ("C2", "E-D"), ("S2", "E-A"), ("C3", "E-A")):
        n_in = FRAMES[W][1]
        for o in bpy.data.objects:
            if o.name.startswith(fid + "_") and o.name[len(fid) + 1:].isdigit():
                o.location += to_b(mul(n_in, BUILD), 0.0)
                moved.append((o, to_b(mul(n_in, BUILD), 0.0)))
    bis = unit(add(FRAMES["E-A"][1], FRAMES["E-D"][1]))
    d0 = BUILD / math.sin(math.radians(54.5))
    for o in bpy.data.objects:
        if o.name.startswith("C0_") and o.name[3:].isdigit():
            o.location += to_b(mul(bis, d0), 0.0)
            moved.append((o, to_b(mul(bis, d0), 0.0)))
    return moved


def clear_concept(moved):
    for o in concept_objs:
        data = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if isinstance(data, bpy.types.Mesh) and data.users == 0:
            bpy.data.meshes.remove(data)
        elif isinstance(data, bpy.types.Light) and data.users == 0:
            bpy.data.lights.remove(data)
    concept_objs.clear()
    for o, d in moved:
        o.location -= d


# ---------- the existing high socket SKT1 goes; CAM5 ----------
bpy.data.objects["SKT1"].hide_render = True
c5 = wplan("E-A", S.ARCH_C, BUILD + 2.0)
camera("CAM5_close", c5, DECK_H + 1.10, wplan("E-A", S.ARCH_C + 0.1, BUILD), DECK_H + 1.45)
CAMS = {"CAM4": "CAM4_front_to_E", "CAM2": "CAM2_outside_tree1", "CAM5": "CAM5_close"}

# ---------- day / night ----------
world = scene.world
sky = next(n for n in world.node_tree.nodes if n.bl_idname == "ShaderNodeTexSky")
bg = world.node_tree.nodes["Background"]
moon = bpy.data.lights.new("moon", "SUN")
moon.energy, moon.color, moon.angle = 0.06, (0.72, 0.80, 1.0), math.radians(1.0)
moon_o = bpy.data.objects.new("moon", moon)
scene.collection.objects.link(moon_o)
moon_o.rotation_euler = Vector((0.6, -0.5, -1.0)).to_track_quat("-Z", "Y").to_euler()
DAY = {"elev": sky.sun_elevation, "inten": sky.sun_intensity, "strength": bg.inputs["Strength"].default_value}


def set_night(night):
    sky.sun_intensity = 0.0 if night else DAY["inten"]
    sky.sun_elevation = math.radians(-12.0) if night else DAY["elev"]
    bg.inputs["Strength"].default_value = 0.25 if night else DAY["strength"]
    moon_o.hide_render = not night
    scene.view_settings.exposure = opt["exposure_night"] if night else opt["exposure_day"]


# ---------- Cycles ----------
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
        device = "GPU · " + backend
        break
else:
    prefs.compute_device_type = "NONE"
    scene.cycles.device = "CPU"
scene.cycles.samples = opt["samples"]
scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = True
scene.cycles.max_bounces = 8
scene.cycles.caustics_reflective = False
scene.cycles.caustics_refractive = False
scene.render.resolution_x, scene.render.resolution_y = opt["size"]
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
try:
    scene.view_settings.view_transform = "AgX"
except TypeError:
    scene.view_settings.view_transform = "Filmic"
scene.view_settings.look = "None"

times = []
if __name__ == "__main__":                                   # blender/build_plain.py reads this file for its helpers and renders its own variants
    for c in opt["concepts"]:
        moved = build_concept(c)
        os.makedirs(os.path.join(opt["out"], c), exist_ok=True)
        for view in opt["views"]:
            cam, mode = view.split("_")[0], view.split("_")[-1]
            set_night(mode == "night")
            scene.camera = bpy.data.objects[CAMS[cam]]
            scene.render.filepath = os.path.join(opt["out"], c, view + ".png")
            t0 = time.time()
            bpy.ops.render.render(write_still=True)
            dt = time.time() - t0
            times.append((c, view, dt))
            print("rendered %s %s in %.1f s" % (c, view, dt), flush=True)
        clear_concept(moved)
    print("RENDER TIMES " + " | ".join("%s/%s %.1f s" % t for t in times) + " | " + device)
