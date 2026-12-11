"""build_scene.py · Winter majlis · the Blender scene of the EXISTING state (the shell, the layout-1 furniture, the two trees), built from the repo's data.

Run headless from the repo root:   blender -b -P blender/build_scene.py        → writes blender/majlis.blend (git-ignored)
Then render:                       blender -b blender/majlis.blend -P blender/render.py

Geometry: this script RUNS 3d/build_model.py (the same frame and the same solids as the three.js model, from data/measurements.csv,
data/furniture.csv, data/layout_1.csv and data/site_features.csv) and turns every part into a Blender mesh. Nothing geometric is changed here;
what is added is only for the picture: materials, the step lights on the riser, the cut-metal brackets on the posts, the herringbone pavers,
the bulkhead lights on the boundary walls, the pendant's bulbs, the sky, the cameras.
Frames: the model is metres, origin E on the paving, X along the open front B → C, Y up, Z from E towards the front.
Blender is Z-up: a model point (x, y, z) becomes (x, -z, y).
ASSUMED for the picture (not measured): north (the open front is taken to face north, so the west is the A–B side), the sun's height,
the finishes' exact colours, the step lights and the bulkhead lights (seen on site, not counted or measured), the brackets' shape.
"""
import bpy
import bmesh
import math
import os
import runpy
import sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
M = runpy.run_path(os.path.join(ROOT, "3d", "build_model.py"), run_name="__blender__")   # the geometry (it also rewrites 3d/majlis_existing.js)
B3 = lambda x, y, z: (x, -z, y)                           # model → Blender
add, sub, mul, unit, norm = M["add"], M["sub"], M["mul"], M["unit"], M["norm"]
P5, deck, DECK_H, top, WALL_H = M["P5"], M["deck"], M["DECK_H"], M["top"], M["WALL_H"]
E, A, B, C, D = P5
hE, cx = M["hE"], M["cx"]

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


def new_object(name, verts, faces, mat, grp, smooth=False):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.validate()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for f in mesh.polygons:
            f.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    group(grp).objects.link(obj)
    return obj


def prism_object(name, poly, y0, y1, mat, grp):
    n = len(poly)
    verts = [B3(x, y0, z) for x, z in poly] + [B3(x, y1, z) for x, z in poly]
    faces = [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return new_object(name, verts, faces, mat, grp)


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


def tex_coords(nt, scale=(1, 1, 1)):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp


def wood_planks(name, base, dark, plank=(1.2, 0.2), rough=0.35, grain=18.0):
    """wood-look porcelain planks: a brick pattern (long format) with a wave-grain colour inside each plank"""
    m = principled(name, base, rough=rough, coat=0.15)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    mp = tex_coords(nt)
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Mortar Size"].default_value = 0.004
    brick.inputs["Brick Width"].default_value = plank[0]
    brick.inputs["Row Height"].default_value = plank[1]
    brick.offset = 0.5
    brick.offset_frequency = 2
    brick.inputs["Color1"].default_value = (*base, 1)
    brick.inputs["Color2"].default_value = (*base, 1)
    brick.inputs["Mortar"].default_value = (0.08, 0.06, 0.05, 1)
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = grain
    wave.inputs["Distortion"].default_value = 6.0
    wave.inputs["Detail"].default_value = 3.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*dark, 1)
    ramp.color_ramp.elements[1].color = (*base, 1)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(mp.outputs["Vector"], brick.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Color"], ramp.inputs["Fac"])
    nt.links.new(brick.outputs["Color"], mix.inputs["A"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    nt.links.new(brick.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def plaster(name, color, rough=0.9, bumpiness=0.12):
    m = principled(name, color, rough=rough)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    mp = tex_coords(nt, (2, 2, 2))
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 14.0
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.6
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = bumpiness
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[c * 0.92 for c in color], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, c * 1.04) for c in color], 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def varied(name, color, spread=0.12, rough=0.8, scale=3.0):
    """a flat colour with a soft noise variation (pavers, soil, foliage)"""
    m = principled(name, color, rough=rough)
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    mp = tex_coords(nt, (scale, scale, scale))
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4.0
    noise.inputs["Detail"].default_value = 3.0
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[max(0, c * (1 - spread)) for c in color], 1)
    ramp.color_ramp.elements[1].color = (*[min(1, c * (1 + spread)) for c in color], 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return m


wood_planks("deck", (0.45, 0.27, 0.15), (0.26, 0.14, 0.07))                       # the deck: brown wood-look porcelain planks, long format, light sheen
wood_planks("riser", (0.43, 0.26, 0.14), (0.25, 0.13, 0.07), plank=(0.6, 0.2))     # the riser: the same tiles
varied("paving", (0.40, 0.40, 0.39), spread=0.08, rough=0.85)                      # the concrete under the pavers (the joints)
varied("paver", (0.46, 0.46, 0.44), spread=0.14, rough=0.8, scale=1.0)             # the herringbone pavers; also the planters' ring
plaster("walls", (0.80, 0.70, 0.54))                                               # warm beige plaster, matte, slightly uneven; the boundary walls' cream outside is the same render
principled("steel", (0.10, 0.10, 0.11), rough=0.45, metallic=0.85)                 # the posts, the roof frame: dark charcoal steel
principled("panel", (0.22, 0.22, 0.23), rough=0.6)                                 # the half panels: dark grey
principled("beam", (0.24, 0.14, 0.08), rough=0.6)                                  # the roof beams: dark brown timber-look
principled("amber", (0.92, 0.62, 0.18), rough=0.45, transmission=0.55, ior=1.3)    # the roof panels: translucent yellowish (saturated: the light through them is warm)
principled("metal", (0.92, 0.92, 0.90), rough=0.4, metallic=0.25)                  # the furniture frames: white powder-coated metal
principled("wood", (0.62, 0.44, 0.24), rough=0.45, coat=0.2)                       # the wooden armrest tops
principled("pad", (0.86, 0.80, 0.68), rough=0.95, sheen=0.4)                       # light beige seat pads
principled("glass", (0.45, 0.30, 0.16), rough=0.04, transmission=1.0, ior=1.5)     # bronze smoked glass
principled("shade", (0.93, 0.86, 0.70), rough=0.6, alpha=0.9)                      # the pendant's shades
principled("wire", (0.08, 0.08, 0.08), rough=0.7)
principled("socket", (0.95, 0.95, 0.93), rough=0.4)
principled("crack", (0.12, 0.08, 0.06), rough=0.9)
principled("black", (0.04, 0.04, 0.04), rough=0.35)
principled("screen", (0.01, 0.01, 0.012), rough=0.08, coat=1.0)                    # the TV: glossy black
principled("gold", (0.80, 0.62, 0.22), rough=0.3, metallic=0.9)                    # the carved gold table
varied("bark", (0.46, 0.40, 0.34), spread=0.15, rough=0.9, scale=4)
varied("needle", (0.09, 0.24, 0.09), spread=0.2, rough=0.8, scale=2)
varied("dry", (0.62, 0.36, 0.14), spread=0.2, rough=0.85, scale=2)
varied("soil", (0.30, 0.22, 0.15), spread=0.2, rough=0.95)
varied("groundcover", (0.20, 0.40, 0.18), spread=0.25, rough=0.8, scale=5)
principled("steplight", (0.9, 0.8, 0.6), rough=0.4, emission=(1.0, 0.72, 0.40), strength=25.0)
principled("bulkhead", (0.95, 0.93, 0.88), rough=0.3, emission=(1.0, 0.80, 0.55), strength=12.0)
principled("bulb", (1, 1, 1), rough=0.2, emission=(1.0, 0.75, 0.45), strength=40.0)

# ---------- the parts of the three.js model, one object each ----------
MAT_BY_PART = {"deck": "deck", "paving": "paving"}
for p in M["parts"]:
    mat = MATS[MAT_BY_PART.get(p["name"], p["mat"])]
    if p["name"].startswith("roof_beam") or p["name"].startswith("roof_bar") or p["name"].startswith("roof_frame"):
        mat = MATS["beam"] if p["name"].startswith("roof_beam") else MATS["steel"]
    if "faces" in p:
        new_object(p["name"], [B3(*v) for v in p["verts"]], p["faces"], mat, p["group"], smooth=p["name"].endswith("_trunk") or p["name"].endswith("_leader"))
    else:
        prism_object(p["name"], [tuple(q) for q in p["poly"]], p["y0"], p["y1"], mat, p["group"])
# the deck's riser (its side faces) in the riser tiles: a second material slot on the deck object, assigned to the side faces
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

# the cut-metal brackets at the posts' tops: a flat quarter-ring scroll plate in the corner between the post and the roof bar, on each side of the bar
R_o, R_i, T_b = 0.30, 0.20, 0.006


def bracket(name, post, towards):
    """a plate in the vertical plane through the post centre 'post' along the plan direction 'towards' (unit), under the roof"""
    u = towards
    pts = [(R_o * math.cos(t), -R_o * math.sin(t)) for t in [math.pi / 2 * i / 10 for i in range(11)]]        # the outer arc: from the bar out to the post down
    pts += [(R_i * math.cos(t), -R_i * math.sin(t)) for t in [math.pi / 2 * (10 - i) / 10 for i in range(11)]]  # back along the inner arc
    side = (-u[1], u[0])
    for s_, tag in ((-1, "a"), (1, "b")):
        verts, faces = [], []
        for layer, dz in ((0, -T_b / 2), (1, T_b / 2)):
            for (a_, h_) in pts:
                c = add(add(post, mul(u, a_ + M["POST"] / 2)), mul(side, s_ * 0.045 + dz))
                verts.append(B3(c[0], top + h_, c[1]))
        nn = len(pts)
        faces = [list(range(nn)), list(range(nn, 2 * nn))] + [[i, (i + 1) % nn, nn + (i + 1) % nn, nn + i] for i in range(nn)]
        new_object(name + tag, verts, faces, MATS["steel"], "roof")


pA, pD = M["pA"], M["pD"]
for nm, post, mates in (("A", pA, (B,)), ("B", B, (pA, C)), ("C", C, (B, pD)), ("D", pD, (C,))):
    for i, mate in enumerate(mates):
        bracket("bracket_%s%d" % (nm, i), post, unit(sub(mate, post)))

# the herringbone pavers over the paving polygon (not under the deck): 0.20 × 0.10, laid at 45°.
# On a lattice of 0.10 squares (i, j): r = (i - j) mod 4; r = 0 starts a paver along u (2 squares), r = 3 starts one along v: that partition is the herringbone.
pav = next(p for p in M["parts"] if p["name"] == "paving")["poly"]
inside = M["inside"]
xs, zs = [q[0] for q in pav], [q[1] for q in pav]
verts, faces = [], []
W_, gap = 0.10, 0.004
u45, v45 = (math.cos(math.pi / 4), math.sin(math.pi / 4)), (-math.sin(math.pi / 4), math.cos(math.pi / 4))
span = int((max(xs) - min(xs) + max(zs) - min(zs)) / W_) + 4
ctr = (0.5 * (min(xs) + max(xs)), 0.5 * (min(zs) + max(zs)))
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
        if not inside(cc, pav) or inside(cc, deck, -0.02):
            continue
        n0 = len(verts)
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            c = add(add(cc, mul(a_, su * (la - gap))), mul(b_, sv * (lb - gap)))
            verts.append(B3(c[0], 0.012, c[1]))
        faces.append([n0, n0 + 1, n0 + 2, n0 + 3])
new_object("pavers", verts, faces, MATS["paver"], "paving")

# the bulkhead lights on the boundary walls' yard faces beyond A and D (oval, warm), at 2.2 m
for wall, start, along_dir in (("E-A", M["EA"], M["uA"]), ("E-D", M["ED"], M["uD"])):
    n_in = M["WALLS"][wall][1]
    for j in range(2):
        along = start + 0.8 + j * 1.2
        c = add(mul(along_dir, along), mul(n_in, 0.0))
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

# the pendant's bulbs: a warm point light in each shade
LC = M["LC"]
for i in range(3):
    a = 2 * math.pi * i / 3 + 0.3
    sc = add(LC, (0.16 * math.cos(a), 0.16 * math.sin(a)))
    lamp = bpy.data.lights.new("pendant_bulb_%d" % i, "POINT")
    lamp.energy, lamp.color, lamp.shadow_soft_size = 30.0, (1.0, 0.76, 0.48), 0.03
    lo = bpy.data.objects.new(lamp.name, lamp)
    lo.location = B3(sc[0], top - 0.66, sc[1])
    group("lights").objects.link(lo)
    prism_object("bulb_%d" % i, M["ngon"](sc, 0.03, 8), top - 0.70, top - 0.62, MATS["bulb"], "lights")

# ---------- the sky and the sun: Taif, afternoon, clear; the sun low from the west (ASSUMED: the open front faces north → west = the A–B side = −X) ----------
world = bpy.data.worlds.new("Taif afternoon")
scene.world = world
world.use_nodes = True
nt = world.node_tree
bg = nt.nodes["Background"]
sky = nt.nodes.new("ShaderNodeTexSky")
kinds = sky.bl_rna.properties["sky_type"].enum_items.keys()
sky.sky_type = "NISHITA" if "NISHITA" in kinds else "MULTIPLE_SCATTERING"   # the Nishita physical sky (called "multiple scattering" from Blender 5)
for attr, val in (("sun_elevation", math.radians(22.0)), ("sun_rotation", math.radians(270.0)), ("sun_intensity", 1.0), ("sun_size", math.radians(0.6)),
                  ("altitude", 1700.0), ("air_density", 1.0), ("dust_density", 0.6), ("ozone_density", 1.0), ("sun_disc", True)):
    if hasattr(sky, attr):                                # the sun in the west (rotation 0 = +Y = north here, anticlockwise); Taif's altitude: a clearer, deeper sky
        setattr(sky, attr, val)
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.0

# ---------- the cameras: eye height 1.60, 24 mm ----------
EYE = 1.60


def camera(name, pos_xz, y, target_xz, ty):
    cam = bpy.data.cameras.new(name)
    cam.lens = 24.0
    cam.sensor_width = 36.0
    cam.clip_start, cam.clip_end = 0.05, 200.0
    co = bpy.data.objects.new(name, cam)
    co.location = Vector(B3(pos_xz[0], y, pos_xz[1]))
    tgt = Vector(B3(target_xz[0], ty, target_xz[1]))
    co.rotation_euler = (tgt - co.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(co)
    return co


G = M["G"]
mid_AB, mid_CD = mul(add(A, B), 0.5), mul(add(C, D), 0.5)
in_CD = mul(M["nD"], -1)                                  # from the C–D side into the deck: roughly the inward normal of E–D turned… use the deck's centre instead
c1 = add(mid_CD, mul(unit(sub(G, mid_CD)), 0.55))
camera("CAM1_inside_to_AB", c1, DECK_H + EYE, add(mid_AB, mul(unit(sub(G, mid_AB)), 0.3)), DECK_H + 1.05)
t1, t2 = M["TREES"]["TREE1"][0], M["TREES"]["TREE2"][0]
c2 = add(t1, (0.9, 1.3))
camera("CAM2_outside_tree1", c2, EYE, add(G, (0.6, -0.3)), DECK_H + 1.1)
c3 = add(t2, (-1.7, 2.3))
camera("CAM3_outside_tree2", c3, EYE, add(mid_CD, mul(unit(sub(G, mid_CD)), 0.5)), DECK_H + 1.0)
c4 = (cx, hE + 3.6)
camera("CAM4_front_to_E", c4, EYE, (E[0], E[1] + 1.2), DECK_H + 1.2)
scene.camera = bpy.data.objects["CAM4_front_to_E"]

out = os.path.join(HERE, "majlis.blend")
bpy.ops.wm.save_as_mainfile(filepath=out)
print("scene built: %d objects, saved %s" % (len(bpy.data.objects), out))
