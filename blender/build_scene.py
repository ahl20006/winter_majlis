"""build_scene.py · Winter majlis · the Blender scene of the EXISTING state (the shell, the layout-2 furniture, the two trees), built from the repo's data.

Run headless from the repo root:   blender -b -P blender/build_scene.py        → writes blender/majlis.blend (git-ignored)
Then render:                       blender -b blender/majlis.blend -P blender/render.py

Geometry: this script RUNS 3d/build_model.py (the same frame and the same solids as the three.js model, from data/measurements.csv,
data/furniture.csv, data/layout_2.csv and data/site_features.csv) and turns every part into a Blender mesh. Nothing measured is changed here.
Replaced for the picture (the three.js model keeps its schematic versions): the two trees (dense Norfolk Island pines built here as mesh strips,
not geometry nodes) and the pendant (three 8-point star lanterns). Added for the picture only: materials, the step lights on the riser,
the lace-cut L brackets at the post tops, the herringbone pavers with the charcoal soldier course at the deck's foot, the bulkhead lights,
the 3.0 m boundary walls continuing to a two-storey house facade across the yard, a round table with four rattan chairs, hills, the clouded
sky, the cameras.
Frames: the model is metres, origin E on the paving, X along the open front B → C, Y up, Z from E towards the front.
Blender is Z-up: a model point (x, y, z) becomes (x, -z, y).
ASSUMED for the picture (not measured): north (the open front is taken to face north, so the west is the A–B side), the sun's height, the
finishes' exact colours, the open frame above the panels' sheets (0.90), the step lights and the bulkhead lights (seen on site, not counted
or measured), the brackets' scroll pattern, the lanterns' size, the house facade, the yard's size, the garden table, the trees' detail.
"""
import bpy
import bmesh
import math
import os
import random
import runpy
import sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
M = runpy.run_path(os.path.join(ROOT, "3d", "build_model.py"), run_name="__blender__")   # the geometry (it also rewrites 3d/majlis_existing.js)
B3 = lambda x, y, z: (x, -z, y)                           # model → Blender
add, sub, mul, unit, norm = M["add"], M["sub"], M["mul"], M["unit"], M["norm"]
P5, deck, DECK_H, top, WALL_H, WALL_T = M["P5"], M["deck"], M["DECK_H"], M["top"], M["WALL_H"], M["WALL_T"]
E, A, B, C, D = P5
hE, cx, POST = M["hE"], M["cx"], M["POST"]
inside = M["inside"]
rnd = random.Random(11)

# ---------- a clean file ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0
col = bpy.data.collections.new("majlis")
scene.collection.children.link(col)
groups = {}


def group(name):
    if name not in groups:
        groups[name] = bpy.data.collections.new(name)
        col.children.link(groups[name])
    return groups[name]


def new_object(name, verts, faces, mat, grp, smooth=False, recalc=True):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate()
    if recalc:
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
    if smooth:
        for f in mesh.polygons:
            f.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    if mat is not None:
        obj.data.materials.append(mat)
    group(grp).objects.link(obj)
    return obj


def prism_object(name, poly, y0, y1, mat, grp):
    n = len(poly)
    verts = [B3(x, y0, z) for x, z in poly] + [B3(x, y1, z) for x, z in poly]
    faces = [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return new_object(name, verts, faces, mat, grp)


def prism_verts(poly, y0, y1, verts, faces):
    """append one prism to a shared vertex / face list (many small solids in one object)"""
    n, n0 = len(poly), len(verts)
    verts += [B3(x, y0, z) for x, z in poly] + [B3(x, y1, z) for x, z in poly]
    faces += [[n0 + i for i in range(n)][::-1], [n0 + n + i for i in range(n)]] + [[n0 + i, n0 + (i + 1) % n, n0 + n + (i + 1) % n, n0 + n + i] for i in range(n)]


# ---------- materials (Principled BSDF, procedural) ----------
MATS = {}


def principled(name, color, rough=0.5, metallic=0.0, transmission=0.0, emission=None, strength=1.0, alpha=1.0, ior=1.45, sheen=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["IOR"].default_value = ior
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if sheen and "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = sheen
    if coat and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1)
        bsdf.inputs["Emission Strength"].default_value = strength
    bsdf.inputs["Alpha"].default_value = alpha
    if alpha < 1:
        m.blend_method = "BLEND"
    MATS[name] = m
    return m


def tex_coords(nt, scale=(1, 1, 1), rot_z=0.0):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    mp.inputs["Rotation"].default_value = (0.0, 0.0, rot_z)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp


def math_node(nt, op, a=None, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, v in ((0, a), (1, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n


def ramp(nt, fac, c0, c1, p0=0.0, p1=1.0):
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = p0, (*c0, 1)
    r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = p1, (*c1, 1)
    nt.links.new(fac, r.inputs["Fac"])
    return r


def mix_rgb(nt, a, b, fac, blend="MIX"):
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = blend
    for sock, v in (("A", a), ("B", b), ("Factor", fac)):
        if isinstance(v, (int, float)):
            mx.inputs[sock].default_value = v
        elif isinstance(v, tuple):
            mx.inputs[sock].default_value = (*v, 1)
        else:
            nt.links.new(v, mx.inputs[sock])
    return mx


def wood_planks(name, base, dark, plank=(1.2, 0.2), rough=0.35, grain=18.0, rot_z=0.0, mortar=0.004):
    """wood-look porcelain planks: a brick pattern (long format) with a wave-grain colour inside each plank; rot_z turns the planks in plan"""
    m = principled(name, base, rough=rough, coat=0.15)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    mp = tex_coords(nt, rot_z=rot_z)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = mortar
    brick.inputs["Brick Width"].default_value = plank[0]
    brick.inputs["Row Height"].default_value = plank[1]
    brick.offset = 0.5
    brick.offset_frequency = 2
    brick.inputs["Color1"].default_value = (*base, 1)
    brick.inputs["Color2"].default_value = (*[c * 0.9 for c in base], 1)
    brick.inputs["Mortar"].default_value = (0.08, 0.06, 0.05, 1)
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = grain
    wave.inputs["Distortion"].default_value = 6.0
    wave.inputs["Detail"].default_value = 3.0
    nt.links.new(mp.outputs["Vector"], brick.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    rp = ramp(nt, wave.outputs["Color"], dark, base)
    mx = mix_rgb(nt, brick.outputs["Color"], rp.outputs["Color"], 1.0, "MULTIPLY")
    nt.links.new(mx.outputs["Result"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def wood_grain(name, base, dark, grain=30.0, rough=0.6):
    """the roof beams: dark brown with a slight wood grain along X"""
    m = principled(name, base, rough=rough)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    mp = tex_coords(nt, (1, 6, 6))
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Y"
    wave.inputs["Scale"].default_value = grain
    wave.inputs["Distortion"].default_value = 4.0
    wave.inputs["Detail"].default_value = 2.0
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    rp = ramp(nt, wave.outputs["Color"], dark, base)
    nt.links.new(rp.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    nt.links.new(wave.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def wall_material(name, color, damp_bands=(), rough=0.9):
    """beige / cream plaster: a fine sand bump, subtle mottling, faint vertical drip stains; damp_bands = heights (Blender Z) of floor
    junctions above which a 0.10-0.20 band of damp staining, salt marks and flaking plaster is drawn (ragged top edge)"""
    m = principled(name, color, rough=rough)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    mp = tex_coords(nt)
    sand = nt.nodes.new("ShaderNodeTexNoise")
    sand.inputs["Scale"].default_value = 380.0
    sand.inputs["Detail"].default_value = 2.0
    nt.links.new(mp.outputs["Vector"], sand.inputs["Vector"])
    mott = nt.nodes.new("ShaderNodeTexNoise")
    mott.inputs["Scale"].default_value = 1.1
    mott.inputs["Detail"].default_value = 5.0
    nt.links.new(mp.outputs["Vector"], mott.inputs["Vector"])
    mott_r = ramp(nt, mott.outputs["Fac"], tuple(c * 0.90 for c in color), tuple(min(1, c * 1.05) for c in color), 0.35, 0.65)
    drip_mp = tex_coords(nt, (30.0, 30.0, 0.7))
    drip = nt.nodes.new("ShaderNodeTexNoise")
    drip.inputs["Scale"].default_value = 1.0
    drip.inputs["Detail"].default_value = 4.0
    nt.links.new(drip_mp.outputs["Vector"], drip.inputs["Vector"])
    drip_r = ramp(nt, drip.outputs["Fac"], (1, 1, 1), (0.93, 0.92, 0.90), 0.58, 0.68)
    base = mix_rgb(nt, mott_r.outputs["Color"], drip_r.outputs["Color"], 1.0, "MULTIPLY")
    color_out = base.outputs["Result"]
    height = sand.outputs["Fac"]
    if damp_bands:
        xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(mp.outputs["Vector"], xyz.inputs["Vector"])
        edge = nt.nodes.new("ShaderNodeTexNoise")                                   # the ragged top edge of the band
        edge.inputs["Scale"].default_value = 7.0
        edge.inputs["Detail"].default_value = 3.0
        nt.links.new(mp.outputs["Vector"], edge.inputs["Vector"])
        thr = math_node(nt, "MULTIPLY_ADD", edge.outputs["Fac"], 0.14)
        thr.inputs[2].default_value = 0.06                                           # the band's height: 0.06 + 0.14 * noise (0.10 - 0.20 typically)
        mask = None
        for z0 in damp_bands:
            b = math_node(nt, "SUBTRACT", xyz.outputs["Z"], z0)                      # the height above this floor junction
            above = math_node(nt, "SUBTRACT", thr.outputs["Value"], b.outputs["Value"])
            above = math_node(nt, "MULTIPLY", above.outputs["Value"], 30.0, clamp=True)   # 1 inside the band, soft over ~3 cm at its top
            below = math_node(nt, "ADD", b.outputs["Value"], 0.04)
            below = math_node(nt, "MULTIPLY", below.outputs["Value"], 40.0, clamp=True)  # 0 under the floor junction (the other face's band does not leak)
            mk = math_node(nt, "MULTIPLY", above.outputs["Value"], below.outputs["Value"])
            mask = mk if mask is None else math_node(nt, "MAXIMUM", mask.outputs["Value"], mk.outputs["Value"])
        salt = nt.nodes.new("ShaderNodeTexNoise")
        salt.inputs["Scale"].default_value = 45.0
        salt.inputs["Detail"].default_value = 4.0
        nt.links.new(mp.outputs["Vector"], salt.inputs["Vector"])
        salt_r = ramp(nt, salt.outputs["Fac"], (0.42, 0.36, 0.28), (0.90, 0.88, 0.82), 0.45, 0.68)   # damp grey-brown with white salt mottles
        damp_fac = math_node(nt, "MULTIPLY", mask.outputs["Value"], 0.85)
        damp = mix_rgb(nt, color_out, salt_r.outputs["Color"], damp_fac.outputs["Value"])
        color_out = damp.outputs["Result"]
        flake = nt.nodes.new("ShaderNodeTexVoronoi")                                 # flaking plaster: cells in the band, as a bump
        flake.inputs["Scale"].default_value = 60.0
        nt.links.new(mp.outputs["Vector"], flake.inputs["Vector"])
        fl = math_node(nt, "MULTIPLY", flake.outputs["Distance"], mask.outputs["Value"])
        fl = math_node(nt, "MULTIPLY", fl.outputs["Value"], 2.5)
        height = math_node(nt, "ADD", sand.outputs["Fac"], fl.outputs["Value"]).outputs["Value"]
        rough_n = math_node(nt, "MULTIPLY_ADD", mask.outputs["Value"], -0.25)
        rough_n.inputs[2].default_value = rough
        nt.links.new(rough_n.outputs["Value"], bsdf.inputs["Roughness"])
    nt.links.new(color_out, bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.10
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(height, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def varied(name, color, spread=0.12, rough=0.8, scale=3.0, metallic=0.0):
    """a flat colour with a soft noise variation (pavers, soil, foliage)"""
    m = principled(name, color, rough=rough, metallic=metallic)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    mp = tex_coords(nt, (scale, scale, scale))
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4.0
    noise.inputs["Detail"].default_value = 3.0
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    rp = ramp(nt, noise.outputs["Fac"], tuple(max(0, c * (1 - spread)) for c in color), tuple(min(1, c * (1 + spread)) for c in color))
    nt.links.new(rp.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def weave(name, color, rough=0.85, scale=400.0, strength=0.3, alpha=1.0):
    """a woven texture (textilene sling, rattan): a fine checker bump"""
    m = principled(name, color, rough=rough, alpha=alpha)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    mp = tex_coords(nt)
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = scale
    nt.links.new(mp.outputs["Vector"], ch.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    nt.links.new(ch.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def parchment(name, color):
    """the lanterns' paper: half diffuse, half translucent, so the bulb glows through"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    out = nt.nodes["Material Output"]
    for n in list(nt.nodes):
        if n != out:
            nt.nodes.remove(n)
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    dif.inputs["Color"].default_value = (*color, 1)
    dif.inputs["Roughness"].default_value = 0.8
    tr = nt.nodes.new("ShaderNodeBsdfTranslucent")
    tr.inputs["Color"].default_value = (*color, 1)
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs["Fac"].default_value = 0.55
    nt.links.new(dif.outputs["BSDF"], mx.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    MATS[name] = m
    return m


def edge_rot(p, q):
    """the Mapping rotation that lays a plank texture's long side along the plan edge p -> q"""
    d = sub(q, p)
    return -math.atan2(-d[1], d[0])


edge_names = {1: "AB", 2: "BC", 3: "CD"}
wood_planks("deck", (0.47, 0.29, 0.16), (0.27, 0.15, 0.08), rot_z=math.radians(45.0))        # the deck's field: brown wood-look porcelain planks laid DIAGONALLY
for i, en in edge_names.items():
    wood_planks("deck_border_" + en, (0.44, 0.27, 0.15), (0.25, 0.14, 0.07), rot_z=edge_rot(deck[i], deck[i + 1]))      # the straight border band of planks along each edge
    wood_planks("coping_" + en, (0.78, 0.66, 0.47), (0.58, 0.46, 0.30), plank=(0.6, 0.2), rot_z=edge_rot(deck[i], deck[i + 1]), rough=0.3)   # the light wood-look porcelain coping 0.20
wood_planks("riser", (0.30, 0.17, 0.09), (0.17, 0.09, 0.05), plank=(0.6, 0.3), rough=0.4)   # the riser: DARKER wood-look tile
varied("paving", (0.28, 0.26, 0.24), spread=0.08, rough=0.9)                                # the concrete / sand in the joints
varied("paver", (0.40, 0.36, 0.31), spread=0.16, rough=0.85, scale=1.0)                     # brown-grey concrete pavers (herringbone); also the planters' ring
varied("paver_dark", (0.17, 0.17, 0.18), spread=0.14, rough=0.85, scale=1.0)                # the charcoal soldier course at the deck's foot
wall_material("walls", (0.74, 0.62, 0.45), damp_bands=(DECK_H, 0.0))                        # the two majlis walls: warm beige sand plaster, base damp band inside (the deck) and outside (the paving)
wall_material("cream", (0.86, 0.80, 0.66), damp_bands=(0.0,))                               # the boundary walls and the house: cream plaster
principled("steel", (0.10, 0.10, 0.11), rough=0.45, metallic=0.85)                          # the posts, the roof bars, the frames: dark charcoal steel
principled("fascia", (0.07, 0.07, 0.08), rough=0.65)                                        # the dark fascia round the roof
varied("panel", (0.34, 0.17, 0.10), spread=0.18, rough=0.55, scale=2.0)                     # the half panels: FLAT steel sheet, dark rust-brown
wood_grain("beam", (0.26, 0.15, 0.08), (0.14, 0.08, 0.04))                                  # the roof beams: dark brown, slight wood grain
principled("amber", (0.90, 0.62, 0.20), rough=0.5, transmission=0.6, ior=1.3)               # the roof panels: translucent yellowish polycarbonate
principled("metal", (0.92, 0.92, 0.90), rough=0.4, metallic=0.25)                           # the furniture frames: white powder-coated square tube
principled("wood", (0.62, 0.44, 0.24), rough=0.45, coat=0.2)                                # the wood-look armrest tops
weave("sling", (0.80, 0.73, 0.58), rough=0.85, scale=500.0, strength=0.35)                  # the thin beige textilene seat sling
principled("glass", (0.45, 0.30, 0.16), rough=0.04, transmission=1.0, ior=1.5)              # bronze smoked glass
parchment("parchment", (0.93, 0.85, 0.66))                                                  # the star lanterns
principled("wire", (0.08, 0.08, 0.08), rough=0.7)
principled("socket", (0.95, 0.95, 0.93), rough=0.4)
principled("crack", (0.33, 0.27, 0.22), rough=0.95)                                         # the hairline crack: grey-brown
principled("black", (0.04, 0.04, 0.04), rough=0.35)
principled("screen", (0.01, 0.01, 0.012), rough=0.08, coat=1.0)                             # the TV: glossy black
principled("gold", (0.80, 0.62, 0.22), rough=0.3, metallic=0.9)                             # the carved gold table
varied("bin", (0.38, 0.38, 0.37), spread=0.08, rough=0.5, metallic=0.3)                     # the small grey cylindrical bin
varied("bark", (0.42, 0.36, 0.30), spread=0.18, rough=0.9, scale=6)
for i, c in enumerate(((0.10, 0.27, 0.10), (0.13, 0.31, 0.11), (0.08, 0.22, 0.09))):
    varied("needle%d" % i, c, spread=0.2, rough=0.8, scale=2)                               # three greens: slight colour variation between sprays
for i, c in enumerate(((0.56, 0.31, 0.11), (0.66, 0.42, 0.15))):
    varied("dry%d" % i, c, spread=0.2, rough=0.85, scale=2)                                 # dry brown / orange sprays (TREE2)
varied("soil", (0.30, 0.22, 0.15), spread=0.2, rough=0.95)
varied("groundcover", (0.18, 0.36, 0.16), spread=0.25, rough=0.8, scale=5)
weave("rattan", (0.36, 0.36, 0.36), rough=0.8, scale=120.0, strength=0.5)                   # the garden chairs: grey woven rattan
principled("tabletop", (0.12, 0.12, 0.12), rough=0.1, coat=0.5)                             # the garden table: dark glass
varied("ground", (0.60, 0.52, 0.40), spread=0.12, rough=0.95, scale=0.05)                   # the land beyond the yard
varied("hills", (0.48, 0.43, 0.36), spread=0.2, rough=0.95, scale=0.01)
principled("window", (0.08, 0.10, 0.12), rough=0.05, coat=1.0)                              # the house's windows: dark glass
principled("frame", (0.95, 0.95, 0.93), rough=0.4)
principled("steplight", (0.9, 0.8, 0.6), rough=0.4, emission=(1.0, 0.72, 0.40), strength=25.0)
principled("bulkhead", (0.95, 0.93, 0.88), rough=0.3, emission=(1.0, 0.80, 0.55), strength=12.0)
principled("bulb", (1, 1, 1), rough=0.2, emission=(1.0, 0.62, 0.30), strength=45.0)         # warm Edison bulbs

# ---------- the parts of the three.js model, one object each (the schematic trees and pendant are rebuilt below) ----------
MAT_BY_PART = {"deck": "deck", "paving": "paving"}
for p in M["parts"]:
    nm = p["name"]
    if nm.startswith("LIGHT1_") or (nm.startswith("TREE") and ("_t" in nm[5:7] or nm.endswith("_trunk") or nm.endswith("_leader"))):
        continue
    mat = MATS.get(MAT_BY_PART.get(nm, p["mat"]))
    if nm.startswith("roof_beam"):
        mat = MATS["beam"]
    elif nm.startswith("roof_frame"):
        mat = MATS["fascia"]
    elif nm.startswith("roof_bar"):
        mat = MATS["steel"]
    elif nm.startswith("border_"):
        mat = MATS["deck_border_" + nm[7:]]
    elif nm.startswith("coping_"):
        mat = MATS["coping_" + nm[7:]]
    elif nm.startswith("wall_"):
        mat = MATS["walls"]
    assert mat is not None, (nm, p["mat"])
    if "faces" in p:
        new_object(nm, [B3(*v) for v in p["verts"]], p["faces"], mat, p["group"])
    else:
        prism_object(nm, [tuple(q) for q in p["poly"]], p["y0"], p["y1"], mat, p["group"])
# the deck's riser (its side faces) in the darker riser tiles: a second material slot on the deck object, assigned to the side faces
deck_obj = bpy.data.objects["deck"]
deck_obj.data.materials.append(MATS["riser"])
for f in deck_obj.data.polygons:
    if abs(f.normal.z) < 0.5:
        f.material_index = 1

# ---------- the extras for the picture ----------
# the step lights: small warm rectangles on the riser's three open sides, one every ~1.0 m
k = 0
for i in (1, 2, 3):
    p, q = deck[i], deck[(i + 1) % 5]
    L = norm(sub(q, p))
    d, n_out = unit(sub(q, p)), M["outward"](p, q)
    cnt = max(1, int(L / 1.0))
    for j in range(cnt):
        c = add(p, mul(d, L * (j + 0.5) / cnt))
        poly = [add(add(c, mul(d, su * 0.05)), mul(n_out, dn)) for su, dn in ((-1, 0.0), (1, 0.0), (1, 0.008), (-1, 0.008))]
        prism_object("steplight_%d" % k, poly, 0.10, 0.14, MATS["steplight"], "lights")
        k += 1

# the brackets at the posts' tops: flat 6 mm plates, L-shaped, with a lace-cut scroll pattern (APPROXIMATED as concentric quarter arcs and spokes
# inside an L frame), one plate on each side of the roof bar, in the vertical plane of the bar
T_b = 0.006


def arc_strip(r0, r1, a0, a1, n=12):
    pts = [(r1 * math.cos(t), -r1 * math.sin(t)) for t in [a0 + (a1 - a0) * i / n for i in range(n + 1)]]
    pts += [(r0 * math.cos(t), -r0 * math.sin(t)) for t in [a0 + (a1 - a0) * (n - i) / n for i in range(n + 1)]]
    return pts


def bracket(name, post, towards):
    """an L plate in the vertical plane through the post centre 'post' along the plan direction 'towards' (unit), hanging under the roof"""
    u = towards
    side = (-u[1], u[0])
    pieces = [[(0, 0), (0.34, 0), (0.34, -0.03), (0, -0.03)], [(0, 0), (0.03, 0), (0.03, -0.34), (0, -0.34)]]      # the L frame: along the bar, down the post
    pieces += [arc_strip(r - 0.006, r + 0.006, 0.0, math.pi / 2) for r in (0.11, 0.19, 0.27)]                        # the scroll: three quarter arcs
    for t in (math.pi / 8, math.pi / 4, 3 * math.pi / 8):                                                             # and three spokes
        d_, s_ = (math.cos(t), -math.sin(t)), (math.sin(t), math.cos(t))
        pieces.append([(0.06 * d_[0] + sg * 0.005 * s_[0], 0.06 * d_[1] + sg * 0.005 * s_[1]) for sg in (-1, 1)] + [(0.30 * d_[0] + sg * 0.005 * s_[0], 0.30 * d_[1] + sg * 0.005 * s_[1]) for sg in (1, -1)])
    for sgn, tag in ((-1, "a"), (1, "b")):
        verts, faces = [], []
        for pts in pieces:
            n0, nn = len(verts), len(pts)
            for dz in (-T_b / 2, T_b / 2):
                for (a_, h_) in pts:
                    c = add(add(post, mul(u, a_ + POST / 2)), mul(side, sgn * 0.045 + dz))
                    verts.append(B3(c[0], top + h_, c[1]))
            faces += [[n0 + i for i in range(nn)], [n0 + nn + i for i in range(nn)]] + [[n0 + i, n0 + (i + 1) % nn, n0 + nn + (i + 1) % nn, n0 + nn + i] for i in range(nn)]
        new_object(name + tag, verts, faces, MATS["steel"], "roof")


pA, pD = M["pA"], M["pD"]
for nm, post, mates in (("A", pA, (B,)), ("B", B, (pA, C)), ("C", C, (B, pD)), ("D", pD, (C,))):
    for i, mate in enumerate(mates):
        bracket("bracket_%s%d" % (nm, i), post, unit(sub(mate, post)))

# ---------- the yard: the boundary walls continue (3.0 m, cream) from the ends of the two walls to a two-storey house facade across the front (APPROX) ----------
uA, uD, nA, nD = M["uA"], M["uD"], M["nA"], M["nD"]
endA, endD, WL, WR, Eout, zf = M["endA"], M["endD"], M["WL"], M["WR"], M["Eout"], M["zf"]
zH = zf + 1.8                                             # the house facade's line (model z)
far = lambda p, u: add(p, mul(u, (zH - p[1]) / u[1]))
Lf, Lf_in, Rf, Rf_in = far(WL, uA), far(endA, uA), far(WR, uD), far(endD, uD)
YARD_WALL_H = 3.0
prism_object("yard_wall_left", [endA, Lf_in, Lf, WL], 0.0, YARD_WALL_H, MATS["cream"], "walls")
prism_object("yard_wall_right", [endD, Rf_in, Rf, WR], 0.0, YARD_WALL_H, MATS["cream"], "walls")
yard = [Eout, WL, Lf, Rf, WR]
prism_object("yard_slab", yard, -0.075, -0.062, MATS["paving"], "paving")
# the house: a cream two-storey facade with windows, a dark parapet; it closes the yard across the front
HOUSE_H, HOUSE_D = 6.9, 2.5
hx0, hx1 = Lf[0] - 0.5, Rf[0] + 0.5
prism_object("house", [(hx0, zH), (hx1, zH), (hx1, zH + HOUSE_D), (hx0, zH + HOUSE_D)], -0.1, HOUSE_H, MATS["cream"], "surroundings")
prism_object("house_parapet", [(hx0 - 0.05, zH - 0.05), (hx1 + 0.05, zH - 0.05), (hx1 + 0.05, zH + HOUSE_D), (hx0 - 0.05, zH + HOUSE_D)], HOUSE_H, HOUSE_H + 0.35, MATS["fascia"], "surroundings")
wv, wf = ([], []), ([], [])
for sill in (1.0, 4.3):
    x = hx0 + 1.6
    while x + 1.3 < hx1 - 1.0:
        for (vv, ff), (dx, dy, proud) in (((wf[0], wf[1]), (0.08, 0.08, 0.04)), ((wv[0], wv[1]), (0.0, 0.0, 0.045))):
            prism_verts([(x - dx, zH - proud), (x + 1.3 + dx, zH - proud), (x + 1.3 + dx, zH + 0.01), (x - dx, zH + 0.01)], sill - dy, sill + 1.5 + dy, vv, ff)
        x += 3.1
new_object("house_window_frames", *wf, MATS["frame"], "surroundings")
new_object("house_windows", *wv, MATS["window"], "surroundings")
# the land and the hills round about (so that no camera sees a bare horizon)
R_g = 600.0
new_object("ground", [B3(R_g * math.cos(t), -0.1, R_g * math.sin(t)) for t in [2 * math.pi * i / 48 for i in range(48)]], [list(range(48))], MATS["ground"], "surroundings")
hv, hf = [], []
nh = 64
for ring, (r, hmax) in enumerate(((150.0, 0.0), (230.0, 55.0), (330.0, 90.0), (480.0, 40.0), (560.0, 0.0))):
    for i in range(nh):
        t = 2 * math.pi * i / nh
        h = hmax * (0.55 + 0.45 * math.sin(3 * t + 0.7) * math.cos(5 * t - 1.1)) + (0.0 if hmax == 0 else 8.0 * math.sin(11 * t))
        hv.append(B3(r * math.cos(t), max(-0.1, h), r * math.sin(t)))
for ring in range(4):
    for i in range(nh):
        a, b = ring * nh + i, ring * nh + (i + 1) % nh
        hf.append([a, b, b + nh, a + nh])
new_object("hills", hv, hf, MATS["hills"], "surroundings", smooth=True)

# ---------- the herringbone pavers over the yard (not under the deck, not in the soldier course): brown-grey, 0.20 × 0.10, laid at 45° ----------
# On a lattice of 0.10 squares (i, j): r = (i - j) mod 4; r = 0 starts a paver along u (2 squares), r = 3 starts one along v: that partition is the herringbone.
xs, zs = [q[0] for q in yard], [q[1] for q in yard]
verts, faces = [], []
W_, gap, SOLDIER = 0.10, 0.004, 0.20
u45, v45 = (math.cos(math.pi / 4), math.sin(math.pi / 4)), (-math.sin(math.pi / 4), math.cos(math.pi / 4))
span = int((max(xs) - min(xs) + max(zs) - min(zs)) / W_) + 4
ctr = (0.5 * (min(xs) + max(xs)), 0.5 * (min(zs) + max(zs)))
sunk = 0
for i in range(-span, span):
    for j in range(-span, span):
        r = (i - j) % 4
        if r not in (0, 3):
            continue
        base = add(ctr, add(mul(u45, i * W_), mul(v45, j * W_)))
        if r == 0:
            cc, a_, b_, la, lb = add(base, add(mul(u45, W_), mul(v45, W_ / 2))), u45, v45, W_, W_ / 2
        else:
            cc, a_, b_, la, lb = add(base, add(mul(u45, W_ / 2), mul(v45, W_))), u45, v45, W_ / 2, W_
        if not inside(cc, yard) or inside(cc, deck, -(SOLDIER + 0.02)):
            continue
        y = 0.012
        if inside(cc, deck, -0.7) and rnd.random() < 0.07:   # a few pavers near the deck's edge slightly sunken (existing)
            y -= rnd.uniform(0.008, 0.016)
            sunk += 1
        n0 = len(verts)
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            c = add(add(cc, mul(a_, su * (la - gap))), mul(b_, sv * (lb - gap)))
            verts.append(B3(c[0], y, c[1]))
        faces.append([n0, n0 + 1, n0 + 2, n0 + 3])
new_object("pavers", verts, faces, MATS["paver"], "paving", recalc=False)
# the soldier course: a strip of charcoal pavers 0.20 deep along the foot of the deck's three open edges, laid square to the edge
verts, faces = [], []
for i in (1, 2, 3):
    p, q = deck[i], deck[i + 1]
    L = norm(sub(q, p))
    d, n_out = unit(sub(q, p)), M["outward"](p, q)
    cnt = int(L / (W_ + gap))
    for j in range(cnt + 1):
        c0 = add(p, mul(d, j * (W_ + gap) + gap / 2))
        y = 0.012 - (rnd.uniform(0.008, 0.015) if rnd.random() < 0.08 else 0.0)
        prism_verts([add(add(c0, mul(d, su)), mul(n_out, dn)) for su, dn in ((0, gap / 2), (W_ - gap, gap / 2), (W_ - gap, SOLDIER - gap / 2), (0, SOLDIER - gap / 2))], y - 0.05, y, verts, faces)
new_object("soldier_course", verts, faces, MATS["paver_dark"], "paving")

# the bulkhead lights on the boundary walls' yard faces (oval, warm), at 2.2 m: along the majlis walls past A and D and the yard walls
EA, ED = M["EA"], M["ED"]
for wall, start, along_dir, n_in in (("E-A", EA, uA, M["WALLS"]["E-A"][1]), ("E-D", ED, uD, M["WALLS"]["E-D"][1])):
    for j in range(4):
        along = start + 0.8 + j * 1.6
        if along > norm(Lf_in if wall == "E-A" else Rf_in) - 0.5:
            break
        c = mul(along_dir, along)
        pts = [(0.13 * math.cos(t), 0.075 * math.sin(t)) for t in [2 * math.pi * i / 16 for i in range(16)]]
        verts, faces = [], []
        for layer, dn in ((0, 0.0), (1, 0.06)):
            for (a_, h_) in pts:
                q = add(add(c, mul(along_dir, a_)), mul(n_in, dn))
                verts.append(B3(q[0], 2.2 + h_, q[1]))
        faces = [list(range(16)), list(range(16, 32))] + [[i, (i + 1) % 16, 16 + (i + 1) % 16, 16 + i] for i in range(16)]
        new_object("bulkhead_%s_%d" % (wall, j), verts, faces, MATS["bulkhead"], "lights")
        lamp = bpy.data.lights.new("bulkhead_lamp_%s_%d" % (wall, j), "POINT")
        lamp.energy, lamp.color, lamp.shadow_soft_size = 15.0, (1.0, 0.80, 0.55), 0.08
        lo = bpy.data.objects.new(lamp.name, lamp)
        q = add(c, mul(n_in, 0.12))
        lo.location = B3(q[0], 2.2, q[1])
        group("lights").objects.link(lo)

# small loose cable stubs at the top of both walls (besides WIRE-L / WIRE-R from the data): short dark loops under the roof beams
for wall, alongs in (("E-A", (1.05, 2.4)), ("E-D", (0.7, 2.9))):
    along_dir, n_in = M["WALLS"][wall]
    for j, al in enumerate(alongs):
        c = add(mul(along_dir, al), mul(n_in, 0.02))
        prism_object("cable_stub_%s_%d" % (wall, j), M["ngon"](c, 0.005, 6), top - 0.16, top, MATS["wire"], "electrical")
        c2 = add(mul(along_dir, al + 0.06), mul(n_in, 0.03))
        prism_object("cable_stub_%s_%db" % (wall, j), M["ngon"](c2, 0.005, 6), top - 0.10, top, MATS["wire"], "electrical")

# ---------- the pendant LIGHT1: a round black plate with a decorative ring, three cords, three 8-point star lanterns of beige parchment on a thin
# wire frame at different heights, a warm Edison bulb in each (the three.js model keeps its schematic shades) ----------
LC = M["LC"]
prism_object("LIGHT1_plate", M["ngon"](LC, 0.125, 24), top - 0.02, top, MATS["black"], "electrical")
tv_, tf_ = [], []
R_ring, r_ring = 0.15, 0.008
for i in range(24):                                         # the decorative ring: a torus
    for j in range(8):
        a, b = 2 * math.pi * i / 24, 2 * math.pi * j / 8
        tv_.append(B3(LC[0] + (R_ring + r_ring * math.cos(b)) * math.cos(a), top - 0.03 + r_ring * math.sin(b), LC[1] + (R_ring + r_ring * math.cos(b)) * math.sin(a)))
for i in range(24):
    for j in range(8):
        a, b = i * 8 + j, i * 8 + (j + 1) % 8
        tf_.append([a, b, (b + 8) % 192, (a + 8) % 192])
new_object("LIGHT1_ring", tv_, tf_, MATS["black"], "electrical", smooth=True)


def star_lantern(name, c, yc, R=0.17, a=0.075):
    """an 8-point star (a stellated octahedron) of parchment with its edges as thin black wires, a bulb in the middle"""
    verts, faces = [], []
    edges = set()
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                tri = [(sx * a, 0, 0), (0, sy * a, 0), (0, 0, sz * a)]
                apex = (sx * R / math.sqrt(3), sy * R / math.sqrt(3), sz * R / math.sqrt(3))
                n0 = len(verts)
                verts += tri + [apex]
                faces += [[n0, n0 + 1, n0 + 3], [n0 + 1, n0 + 2, n0 + 3], [n0 + 2, n0, n0 + 3]]
                for t in tri:
                    edges.add(tuple(sorted((t, apex))))
                for t1, t2 in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
                    edges.add(tuple(sorted((t1, t2))))
    new_object(name, [B3(c[0] + x, yc + y, c[1] + z) for x, y, z in verts], faces, MATS["parchment"], "electrical")
    wv, wf = [], []
    for (p, q) in edges:
        d = Vector((q[0] - p[0], q[1] - p[1], q[2] - p[2]))
        o = d.orthogonal().normalized() * 0.002
        o2 = d.normalized().cross(o)
        n0 = len(wv)
        for pt in (p, q):
            for k in range(3):
                ang = 2 * math.pi * k / 3
                v = Vector(pt) + o * math.cos(ang) + o2 * math.sin(ang)
                wv.append(B3(c[0] + v.x, yc + v.y, c[1] + v.z))
        wf += [[n0 + k, n0 + (k + 1) % 3, n0 + 3 + (k + 1) % 3, n0 + 3 + k] for k in range(3)]
    new_object(name + "_wire", wv, wf, MATS["black"], "electrical")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.026)
    me = bpy.data.meshes.new(name + "_bulb")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name + "_bulb", me)
    ob.data.materials.append(MATS["bulb"])
    ob.location = B3(c[0], yc, c[1])
    group("lights").objects.link(ob)
    lamp = bpy.data.lights.new(name + "_lamp", "POINT")
    lamp.energy, lamp.color, lamp.shadow_soft_size = 22.0, (1.0, 0.70, 0.42), 0.03
    lo = bpy.data.objects.new(lamp.name, lamp)
    lo.location = B3(c[0], yc, c[1])
    group("lights").objects.link(lo)


for i, drop in enumerate((0.52, 0.70, 0.88)):
    a = 2 * math.pi * i / 3 + 0.3
    sc = add(LC, (0.17 * math.cos(a), 0.17 * math.sin(a)))
    prism_object("LIGHT1_cord_%d" % i, M["ngon"](sc, 0.003, 6), top - drop + 0.16, top - 0.02, MATS["black"], "electrical")
    star_lantern("LIGHT1_star_%d" % i, sc, top - drop)

# ---------- the two Norfolk Island pines (Araucaria heterophylla): built here as mesh strips (NOT geometry nodes): a straight trunk, whorls of 5
# gently curved branches, each carrying dense pinnate sprays of short needle branchlets on both sides, with small needle strips, tips drooping.
# TREE2: about 35 % of the sprays dry brown / orange. The planters (paver ring, bed, ground plants) come from the three.js model. ----------


def ring3(c3, d, r, n=6):
    """n points round the 3D point c3 (model x, y, z) in the plane square to the horizontal plan direction d"""
    q = (-d[1], 0.0, d[0])
    return [(c3[0] + r * (math.cos(t) * q[0]), c3[1] + r * math.sin(t), c3[2] + r * (math.cos(t) * q[2])) for t in [2 * math.pi * i / n for i in range(n)]]


def tube_along(pts, radii, verts, faces, n=5):
    """a tube along a 3D polyline (model coords), radius per point"""
    n0 = len(verts)
    for k, p in enumerate(pts):
        d = sub((pts[min(k + 1, len(pts) - 1)][0], pts[min(k + 1, len(pts) - 1)][2]), (pts[max(k - 1, 0)][0], pts[max(k - 1, 0)][2]))
        d = unit(d) if norm(d) > 1e-9 else (1.0, 0.0)
        verts += [B3(*v) for v in ring3(p, d, radii[k], n)]
    for k in range(len(pts) - 1):
        for i in range(n):
            a, b = n0 + k * n + i, n0 + k * n + (i + 1) % n
            faces.append([a, b, b + n, a + n])


def strip(p0, d, L, w0, w1, droop, verts, faces, segs=3, rise=0.0, tilt=0.0, roll=0.0):
    """a flat tapered strip from the 3D point p0 along the plan direction d (unit), its tip drooping 'droop' of L (quadratic), with 'rise' first;
    tilt = a vertical angle of the whole strip, roll = its turn about its own axis (so the sprays have volume, not one flat plane)"""
    q = (-d[1] * math.cos(roll), math.sin(roll), d[0] * math.cos(roll))
    n0 = len(verts)
    ct, st = math.cos(tilt), math.sin(tilt)
    for k in range(segs + 1):
        s = k / segs
        c = (p0[0] + d[0] * L * s * ct, p0[1] + L * (rise * s - (droop + rise) * s * s) + L * s * st, p0[2] + d[1] * L * s * ct)
        w = w0 * (1 - s) + w1 * s
        verts += [B3(c[0] - q[0] * w / 2, c[1] - q[1] * w / 2, c[2] - q[2] * w / 2), B3(c[0] + q[0] * w / 2, c[1] + q[1] * w / 2, c[2] + q[2] * w / 2)]
    for k in range(segs):
        a = n0 + 2 * k
        faces.append([a, a + 1, a + 3, a + 2])


def araucaria(fid, c, h, tiers, L0, dry_ratio, seed):
    r = random.Random(seed)
    wood_v, wood_f = [], []
    foliage = {m: ([], []) for m in ("needle0", "needle1", "needle2", "dry0", "dry1")}
    # the trunk: a straight tapered tube
    tube_along([(c[0], 0.06 + (h - 0.06) * k / 10, c[1]) for k in range(11)], [0.075 - (0.075 - 0.02) * k / 10 for k in range(11)], wood_v, wood_f, n=12)
    y0, y1 = 0.22 * h, h - 0.40
    for k in range(tiers):
        y = y0 + (y1 - y0) * k / (tiers - 1)
        L = L0 - (L0 - 0.30) * k / (tiers - 1)
        r_trunk = 0.075 - (0.075 - 0.02) * (y - 0.06) / (h - 0.06)
        dry_prone = r.random() < 0.5
        for i in range(5):
            ang = math.radians(k * 25 + i * 72 + 11 + r.uniform(-6, 6))
            d = (math.cos(ang), math.sin(ang))
            Lb = L * r.uniform(0.88, 1.12)
            # the branch stem: a gentle curve, rising a little then drooping to -0.10 L at the tip
            pts = [(c[0] + d[0] * (r_trunk + Lb * t), y + Lb * (0.12 * t - 0.22 * t * t), c[1] + d[1] * (r_trunk + Lb * t)) for t in [j / 8 for j in range(9)]]
            tube_along(pts, [0.02 * (1 - 0.7 * j / 8) + 0.004 for j in range(9)], wood_v, wood_f, n=4)
            # the pinnate sprays: a branchlet on each side every ~0.028 m, shorter towards the tip; small needle strips on each branchlet
            t = 0.10
            while t <= 1.0:
                base = (c[0] + d[0] * (r_trunk + Lb * t), y + Lb * (0.12 * t - 0.22 * t * t), c[1] + d[1] * (r_trunk + Lb * t))
                for side, tilt in (((-1, 0.35), (1, 0.35), (-1, -0.2), (1, -0.2)) if t < 0.98 else ((0, 0.1),)):   # two sprays a side: one up, one down
                    ba = ang + side * math.radians(62 + r.uniform(-12, 12))
                    bd = (math.cos(ba), math.sin(ba))
                    lb = (0.07 + 0.15 * (1 - 0.6 * t)) * (0.6 + 0.4 * Lb / L0) * r.uniform(0.85, 1.15)
                    p_dry = dry_ratio * (1.7 if dry_prone else 0.45)
                    mat = ("dry%d" % r.randrange(2)) if r.random() < p_dry else ("needle%d" % r.randrange(3))
                    fv, ff = foliage[mat]
                    strip(base, bd, lb, 0.022, 0.008, 0.25, fv, ff, segs=3, rise=0.05, tilt=tilt + r.uniform(-0.15, 0.15), roll=r.uniform(-0.6, 0.6))
                    for m_ in range(8):                   # the needle strips along the branchlet, alternating sides
                        s = 0.12 + 0.8 * m_ / 7
                        sgn = -1 if m_ % 2 else 1
                        nb = (base[0] + bd[0] * lb * s, base[1] + lb * (0.04 * s - 0.24 * s * s), base[2] + bd[1] * lb * s)
                        na = ba + sgn * math.radians(55)
                        strip(nb, (math.cos(na), math.sin(na)), 0.030 * (1.1 - 0.5 * s), 0.007, 0.002, 0.35, fv, ff, segs=1, tilt=tilt + r.uniform(-0.5, 0.5), roll=r.uniform(-1.0, 1.0))
                t += 0.028 / Lb
    # the leader: a short upright tuft
    tube_along([(c[0], h - 0.4, c[1]), (c[0], h + 0.1, c[1])], [0.02, 0.006], wood_v, wood_f, n=5)
    fv, ff = foliage["needle1"]
    for i in range(8):
        a_ = 2 * math.pi * i / 8
        strip((c[0], h - 0.25 + 0.04 * (i % 3), c[1]), (math.cos(a_), math.sin(a_)), 0.22, 0.03, 0.01, -0.5, fv, ff, segs=2, rise=0.0)
    new_object(fid + "_wood", wood_v, wood_f, MATS["bark"], "trees", smooth=True)
    n_strips = 0
    for m, (fv, ff) in foliage.items():
        if ff:
            new_object("%s_%s" % (fid, m), fv, ff, MATS[m], "trees", recalc=False)
            n_strips += len(ff)
    return n_strips


TREE_STRIPS = {}
for fid, (c, h) in M["TREES"].items():
    tiers, L0, dry = M["PINES"][fid]
    TREE_STRIPS[fid] = araucaria(fid, c, h, tiers, L0, dry, seed=len(fid) + ord(fid[-1]))

# ---------- a round garden table with four grey rattan chairs on the paving near the A–B side (APPROX: seen on site, not measured) ----------
t1 = M["TREES"]["TREE1"][0]
gt = add(t1, (-0.9, 2.7))
prism_object("garden_table_top", M["ngon"](gt, 0.45, 32), 0.70, 0.72, MATS["tabletop"], "surroundings")
prism_object("garden_table_rim", M["ngon"](gt, 0.46, 32), 0.66, 0.70, MATS["rattan"], "surroundings")
prism_object("garden_table_leg", M["ngon"](gt, 0.05, 12), 0.0, 0.66, MATS["steel"], "surroundings")
prism_object("garden_table_foot", M["ngon"](gt, 0.30, 24), 0.0, 0.03, MATS["steel"], "surroundings")
for i in range(4):
    a_ = 2 * math.pi * i / 4 + 0.4
    f = (-math.cos(a_), -math.sin(a_))                        # facing the table
    cc = add(gt, (0.95 * math.cos(a_), 0.95 * math.sin(a_)))
    rr = (-f[1], f[0])
    box = lambda u0, u1, w0, w1: [add(add(cc, mul(rr, u)), mul(f, w)) for u, w in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))]
    verts, faces = [], []
    prism_verts(box(-0.27, 0.27, -0.27, 0.25), 0.38, 0.46, verts, faces)                 # the seat
    prism_verts(box(-0.27, 0.27, -0.30, -0.24), 0.46, 0.88, verts, faces)                # the back
    for su in (-1, 1):
        prism_verts(box(min(su * 0.27, su * 0.33), max(su * 0.27, su * 0.33), -0.28, 0.20), 0.30, 0.64, verts, faces)   # the arms / sides
    prism_verts(box(-0.25, 0.25, -0.25, 0.22), 0.0, 0.38, verts, faces)                  # the base (woven skirt)
    new_object("garden_chair_%d" % i, verts, faces, MATS["rattan"], "surroundings")

# ---------- the sky and the sun: Taif, afternoon, light clouds; the sun from the west (ASSUMED: the open front faces north → west = the A–B side = −X) ----------
world = bpy.data.worlds.new("Taif afternoon")
scene.world = world
world.use_nodes = True
nt = world.node_tree
bg = nt.nodes["Background"]
sky = nt.nodes.new("ShaderNodeTexSky")
kinds = sky.bl_rna.properties["sky_type"].enum_items.keys()
sky.sky_type = "NISHITA" if "NISHITA" in kinds else "MULTIPLE_SCATTERING"   # the Nishita physical sky (called "multiple scattering" from Blender 5)
for attr, val in (("sun_elevation", math.radians(26.0)), ("sun_rotation", math.radians(270.0)), ("sun_intensity", 0.9), ("sun_size", math.radians(1.2)),
                  ("altitude", 1700.0), ("air_density", 1.0), ("dust_density", 1.2), ("ozone_density", 1.0), ("sun_disc", True)):
    if hasattr(sky, attr):                                # the sun in the west (rotation 0 = +Y = north here, anticlockwise); a larger, hazier sun: softer shadows
        setattr(sky, attr, val)
# light clouds: a noise over the view direction (projected on the sky dome), mixed with a lit grey-white, only above the horizon
tc = nt.nodes.new("ShaderNodeTexCoord")
xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(tc.outputs["Generated"], xyz.inputs["Vector"])
zc = math_node(nt, "MAXIMUM", xyz.outputs["Z"], 0.08)
ux = math_node(nt, "DIVIDE", xyz.outputs["X"], zc.outputs["Value"])
uy = math_node(nt, "DIVIDE", xyz.outputs["Y"], zc.outputs["Value"])
comb = nt.nodes.new("ShaderNodeCombineXYZ")
nt.links.new(ux.outputs["Value"], comb.inputs["X"])
nt.links.new(uy.outputs["Value"], comb.inputs["Y"])
cl = nt.nodes.new("ShaderNodeTexNoise")
cl.inputs["Scale"].default_value = 0.55
cl.inputs["Detail"].default_value = 7.0
cl.inputs["Roughness"].default_value = 0.62
nt.links.new(comb.outputs["Vector"], cl.inputs["Vector"])
cl_r = ramp(nt, cl.outputs["Fac"], (0, 0, 0), (1, 1, 1), 0.47, 0.62)
horizon = math_node(nt, "MULTIPLY", xyz.outputs["Z"], 5.0, clamp=True)
cfac = math_node(nt, "MULTIPLY", cl_r.outputs["Color"], horizon.outputs["Value"])
cfac = math_node(nt, "MULTIPLY", cfac.outputs["Value"], 0.9)
cloud_col = nt.nodes.new("ShaderNodeRGB")
cloud_col.outputs[0].default_value = (0.88, 0.88, 0.90, 1)
cmix = mix_rgb(nt, sky.outputs["Color"], cloud_col.outputs[0], cfac.outputs["Value"])
nt.links.new(cmix.outputs["Result"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.0

# ---------- the cameras: eye height 1.60, 24 mm ----------
EYE = 1.60


def camera(name, pos_xz, y, target_xz, ty):
    cam = bpy.data.cameras.new(name)
    cam.lens = 24.0
    cam.sensor_width = 36.0
    cam.clip_start, cam.clip_end = 0.05, 1500.0
    co = bpy.data.objects.new(name, cam)
    co.location = Vector(B3(pos_xz[0], y, pos_xz[1]))
    tgt = Vector(B3(target_xz[0], ty, target_xz[1]))
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(co)
    return co


G = M["G"]
mid_AB, mid_CD = mul(add(A, B), 0.5), mul(add(C, D), 0.5)
c1 = add(mid_CD, mul(unit(sub(G, mid_CD)), 0.55))
camera("CAM1_inside_to_AB", c1, DECK_H + EYE, add(mid_AB, mul(unit(sub(G, mid_AB)), 0.3)), DECK_H + 1.05)
t2 = M["TREES"]["TREE2"][0]
c2 = add(t1, (0.9, 1.3))
camera("CAM2_outside_tree1", c2, EYE, add(G, (0.6, -0.3)), DECK_H + 1.1)
c3 = add(t2, (-1.7, 2.3))
camera("CAM3_outside_tree2", c3, EYE, add(mid_CD, mul(unit(sub(G, mid_CD)), 0.5)), DECK_H + 1.0)
c4 = (cx, hE + 3.6)
camera("CAM4_front_to_E", c4, EYE, (E[0], E[1] + 1.2), DECK_H + 1.2)
scene.camera = bpy.data.objects["CAM4_front_to_E"]

out = os.path.join(HERE, "majlis.blend")
bpy.ops.wm.save_as_mainfile(filepath=out)
print("scene built: %d objects (tree strips: %s; %d pavers sunken), saved %s" % (len(bpy.data.objects), TREE_STRIPS, sunk, out))
