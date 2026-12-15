"""build_full2.py · Winter majlis · the SECOND ROUND of complete concepts G1 "Festoon", G2 "Hidden glow", G3 "Hanging globes" (15 Dec 2026):
one shared white / light-grey palette with a natural wood accent; the three differ in the ceiling and in the way of lighting from above.

Run headless from the repo root:   blender -b -P blender/build_full2.py -- [--samples 64] [--size 1200 900] [--concepts G1,G2,G3] [--views CAM4_day,...]
It reads blender/build_full.py (the first round) for the scene, the helpers (the tiled floor, the bullnose coping, the riser, the paints, the
repaint / hide / restore of the existing scene, the tone check), the light scale, day / night and the Cycles settings; the numbers come from
3d/full2_spec.py (the same as the columns G1-G3 of data/concepts_full.csv, data/concepts_full2_lights.csv and studies/full2.typ).
Renders CAM4_day, CAM4_night, CAM2_night, CAM5_close_night to renders/full2/<concept>/<view>.png (night = the sun off, all the lights on; the
same exposures as the earlier series: day -2.4 EV, night -0.6 EV) and writes renders/full2/tones.csv (structure / ceiling, walls, floor: three
distinct light tones?). The concepts F1-F3 and every existing render are not touched.
NOT changed: the structure (posts, roof frame, the beams' positions), the half panels' geometry, the furniture and layout-2, the trees, the
outside paving. In the picture only, as in the first round: a new floor, coping and riser in the concept's tile (the step lights hidden),
the paint on the posts, the brackets, the fascia, the beams, the half panels and the lanterns, the seats pushed off the old wall face by the
build-up (0.065), the beams lifted 1.5 mm and the brackets' pieces set 0.5 mm apart.
The laptop is kept awake while this runs (Windows: SetThreadExecutionState, released when Blender exits; no power setting is changed).
APPROXIMATED for the picture: the light levels (the earlier series' scale; a festoon bulb 50 lm, a globe's bulb 300 lm, the strip 680 lm/m:
ASSUMED), 2200 K as a deeper orange than the 2700 K of the earlier series, every bulb as a point light inside a glowing shape, the festoon
cable as a parabola, the glass globes as thin clear shells, the slat ceiling as raised slats on a closed panel, the fittings' shapes.
"""
import bpy
import bmesh
import importlib.util
import math
import os
import sys
import time
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

# ---------- the first round's script: the scene, the helpers, the light scale (its own render loop does not run here; it keeps the laptop awake) ----------
b = {"__file__": os.path.join(HERE, "build_full.py"), "__name__": "__full2__"}
exec(open(os.path.join(HERE, "build_full.py"), encoding="utf-8").read(), b)
w = b["w"]
S, M, MATS, B3, scene, opt, F = b["S"], b["M"], b["MATS"], b["B3"], b["scene"], b["opt"], b["F"]
box, wplan, clight, aim, to_b, cobj, clear_concept = b["box"], b["wplan"], b["clight"], b["aim"], b["to_b"], b["cobj"], b["clear_concept"]
principled, prism_object, new_object, hexc, set_night, FRAMES, CAMS, group = b["principled"], b["prism_object"], b["new_object"], b["hexc"], b["set_night"], b["FRAMES"], b["CAMS"], w["group"]
paint, tile, mitred, open_ring, coping, repaint, hide, restore, separate_islands, tag, tagged, starts = (b[k] for k in ("paint", "tile", "mitred", "open_ring", "coping", "repaint", "hide", "restore", "separate_islands", "tag", "tagged", "starts"))
tone_pixels, tone_row, write_tones, b_angle = b["tone_pixels"], b["tone_row"], b["write_tones"], b["b_angle"]
K_AREA, K_POINT, GRP, HALF, BIS = b["K_AREA"], b["K_POINT"], b["GRP"], b["HALF"], b["BIS"]
mul, add, sub, unit, norm, E, DECK_H, top = b["mul"], b["add"], b["sub"], b["unit"], b["norm"], b["E"], b["DECK_H"], b["top"]
BUILD, FACE_H, LEN, P5, deck, off_poly, ROOF_W, ROOF_O = b["BUILD"], b["FACE_H"], b["LEN"], b["P5"], b["deck"], b["off_poly"], b["ROOF_W"], b["ROOF_O"]
_s = importlib.util.spec_from_file_location("full2_spec", os.path.join(ROOT, "3d", "full2_spec.py"))
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)
SELECT = opt["concepts"] if "--concepts" in argv else list(G.CONCEPTS)
if "--out" not in argv:
    opt["out"] = os.path.join(ROOT, "renders", "full2")

# ---------- LIGHT LEVELS (the first round's scale: Blender watts per lumen) ----------
BULB_BW = G.BULB_LM * K_POINT                               # a festoon bulb: a point light, the same in every direction
GLOBE_BW = G.GLOBE_LM * K_POINT                             # a globe's filament bulb
STRIP_BW_M = G.STRIP_LM_M * K_AREA                          # the hidden strip, per metre (an area light facing up)
WARM22 = (1.0, 0.60, 0.28)                                  # 2200 K: a deeper orange than the 2700 K (1.0, 0.72, 0.45) of the earlier series


# ---------- materials ----------
def glow(name, col, strength):
    """a lit shape that is SEEN (the camera, a mirror, through clear glass) but adds no light of its own: the light comes from the lamp inside it"""
    m = principled(name, col, rough=0.3, emission=col, strength=strength)
    nt = m.node_tree
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nt.links.new(lp.outputs["Is Singular Ray"], mx.inputs[1])
    mu = nt.nodes.new("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    mu.inputs[1].default_value = strength
    nt.links.new(mx.outputs[0], mu.inputs[0])
    nt.links.new(mu.outputs[0], nt.nodes["Principled BSDF"].inputs["Emission Strength"])
    m.cycles.emission_sampling = "NONE"
    return m


struct_p = paint("struct_G", G.STRUCT[0], rough=0.45)       # posts, brackets, fascia, beams, half panels; G2: the slats and the frame
wall_p = paint("wall_G", G.WALL[0])
accent_p = principled("accent_G", hexc(G.ACCENT[0]), rough=0.5)
cord_p = paint("cord_G", G.STRUCT[0], rough=0.5)
amber_m = glow("amber_bulb", (1.0, 0.55, 0.20), 40.0)
filament_m = glow("filament", (1.0, 0.58, 0.24), 300.0)
cover_m = glow("cover_glow", (1.0, 0.74, 0.46), 20.0)
glass_m = principled("globe_glass", (1.0, 1.0, 1.0), rough=0.0, transmission=1.0, ior=1.45)


# ---------- builders ----------
V3 = lambda p, h: Vector(B3(p[0], DECK_H + h, p[1]))        # a model plan point at a height above the deck


def link(o):
    group(GRP).objects.link(o)
    return cobj(o)


def tube(name, pts, r, mat, n=6):
    """a thin round cable through the points"""
    verts, faces = [], []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.cross(Vector((1.0, 0.0, 0.0)))
        a = (a if a.length > 1e-3 else d.cross(Vector((0.0, 1.0, 0.0)))).normalized()
        c = d.cross(a)
        verts += [tuple(p + (a * math.cos(t) + c * math.sin(t)) * r) for t in [2 * math.pi * k / n for k in range(n)]]
    for i in range(len(pts) - 1):
        faces += [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for k in range(n)]
    return cobj(new_object(name, verts, faces, mat, GRP))


def blobs(name, items, mat, smooth=False, shadow=True):
    """many small solids in ONE mesh: ('sphere', centre, r) · ('cyl', centre, r, depth) · ('shell', centre, r, wall thickness)"""
    bm = bmesh.new()
    for it in items:
        mat4 = Matrix.Translation(it[1])
        if it[0] == "cyl":
            bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=it[2], radius2=it[2], depth=it[3], matrix=mat4)
            continue
        seg = (28, 18) if it[0] == "shell" else (14, 10)
        bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=it[2], matrix=mat4)
        if it[0] == "shell":                                # the inner face of the glass, its normals turned inwards
            inner = bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=it[2] - it[3], matrix=mat4)
            bmesh.ops.reverse_faces(bm, faces=list({f for v in inner["verts"] for f in v.link_faces}))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(mat)
    o.visible_shadow = shadow                               # a bulb's own glass does not shade the lamp inside it
    return link(o)


def lamp(name, at, energy, color, r):
    return clight(name, "POINT", at, energy, color=color, shadow_soft_size=r)


def shell(c):
    """the part that the three concepts share: the floor, the coping and the riser in the concept's tile, the plain walls, the skirting, the
    sockets, the paint on the structure and the half panels, the lanterns in the wood accent, the seats off the old wall face"""
    C = G.CONCEPTS[c]
    _, fsize, fcol, _, grout = C["floor"]
    kind, off = C["kind"], C["offset"]
    hide(lambda n: n == "deck" or n.startswith(("coping_", "border_", "steplight_")))
    floor_m = tile("floor_" + c, fcol, grout, fsize, kind, 0.0, (F.X_JOINT0, -F.Z_ROW0, 0.0), offset=off)
    tag(cobj(prism_object("floor_" + c, deck, 0.0, DECK_H, floor_m, GRP)), "floor")
    d0, d1 = open_ring(0.0), open_ring(F.RISER_T)
    cop_m = []
    for j, en in enumerate(("AB", "BC", "CD")):
        p, q = d0[j], d0[j + 1]
        ang = b_angle(sub(q, p))
        ref = (F.X_JOINT0, q[1]) if en == "BC" else (q if en == "AB" else p)
        acr = (-math.sin(ang), math.cos(ang))
        cop_m.append(tile("coping_%s_%s" % (c, en), fcol, grout, (fsize[0], 2.0), kind, ang, (ref[0] - 1.0 * acr[0], -ref[1] - 1.0 * acr[1], 0.0)))
        plank = kind == "wood"                              # a full plank over a 0.10 cut one
        ris_m = tile("riser_%s_%s" % (c, en), fcol, grout, (fsize[0], 0.20 if plank else 0.30), kind, ang, (ref[0], -ref[1], 0.10 if plank else 0.0), vertical=True)
        cobj(prism_object("riser_%s_%s" % (c, en), [d0[j], d0[j + 1], d1[j + 1], d1[j]], 0.0, DECK_H + 0.002 - 2 * F.NOSE_R + 0.001, ris_m, GRP))
    tag(coping("coping_" + c, cop_m), "floor")
    face_top = G.CEIL_H2 if c == "G2" else G.SOFFIT + 0.01
    for W in ("E-A", "E-D"):
        L = LEN[W]
        tag(cobj(box("face_%s_%s" % (c, W), W, 0.0, L, F.SKIRT_H - 0.01, face_top, 0.0, BUILD, wall_p, GRP)), "wall")
        sk_m = tile("skirt_%s_%s" % (c, W), fcol, grout, (fsize[0], 2.0), kind, b_angle(FRAMES[W][0]), (0.0, 0.0, DECK_H - 1.0), vertical=True)
        mitred("skirting_%s_%s" % (c, W), W, BUILD, BUILD + F.SKIRT_T, 0.0, F.SKIRT_H, sk_m)
        if c != "G2":                                       # the cornice only seals the ceiling-to-wall gap: no light in it; it runs up between the beams
            mitred("cornice_%s_%s" % (c, W), W, 0.0, BUILD + G.CORN_D, G.SOFFIT, FACE_H, wall_p)
            mitred("cornice_up_%s_%s" % (c, W), W, 0.0, BUILD + G.CORN_D, FACE_H, FACE_H + M["ROOF_D"] - 0.001, struct_p)
        for pid, wall, along, h, what, note in S.POINTS:    # the power points and the switch (P2 / P3 at 2.06 from E)
            if wall != W:
                continue
            if pid in ("P2", "P3"):
                along = S.PLAIN_P23
            pw = 0.146 if pid == "S1" else 0.086
            cobj(box("plate_%s_%s" % (c, pid), W, along - pw / 2, along + pw / 2, h - 0.043, h + 0.043, BUILD, BUILD + 0.012, MATS["ivory"], GRP))
    # the paint: structure and half panels warm white; the lanterns' frames, plate and ring in the wood accent, their cords white
    repaint(starts("post_", "bracket_", "roof_frame_", "roof_bar_", "panel_"), struct_p)
    for o in bpy.data.objects:
        if o.name.startswith("bracket_"):
            separate_islands(o)
    repaint(lambda n: n.startswith(("LIGHT1_plate", "LIGHT1_ring")) or (n.startswith("LIGHT1_star_") and n.endswith("_wire")), accent_p)
    repaint(starts("LIGHT1_cord_"), cord_p)
    moved = []
    for o in bpy.data.objects:                              # the beams 1.5 mm up, in the picture only (coincident undersides)
        if o.name.startswith("roof_beam"):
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


def open_beams():
    """G1, G3: the beams kept and painted warm white, the yellow roof panels replaced by opal white ones"""
    repaint(lambda n: n == "roof_sheet", MATS["opal"])
    repaint(starts("roof_beam"), struct_p)
    for o in bpy.data.objects:
        if o.name == "roof_sheet" or o.name.startswith("roof_beam"):
            tagged.append(tag(o, "ceiling"))


def build_g1():
    """festoon strings: one under each beam (sag 0.10) + one along the top of both walls under the cornice; a bulb every 0.35"""
    open_beams()
    bulbs, sockets, hooks = [], [], []
    cable_h = lambda h: h + G.BULB_DROP                     # the cable above a bulb's centre
    for s in G.BEAM_STRINGS:
        (p0, _), (p1, _) = s["hooks"]
        hh = FACE_H - G.HOOK_DROP
        pts = [V3((p0[0], p0[1] + (p1[1] - p0[1]) * t), hh - 4 * s["sag"] * t * (1 - t)) for t in [k / 24.0 for k in range(25)]]
        tube("festoon_" + s["id"], pts, 0.005, cord_p)
        hooks += [("cyl", V3(p, FACE_H - G.HOOK_DROP / 2), 0.004, G.HOOK_DROP) for p, _ in s["hooks"]]
        for k, (p, h) in enumerate(s["bulbs"]):
            bulbs.append(("sphere", V3(p, h), G.BULB_DIA / 2))
            sockets.append(("cyl", V3(p, cable_h(h) - 0.024), 0.013, 0.048))
            lamp("bulb_%s_%d" % (s["id"], k), V3(p, h), BULB_BW, WARM22, 0.02)
    ws = G.WALL_STRING
    wh = G.SOFFIT - G.HOOK_DROP / 2.0
    tube("festoon_W", [V3(p, wh) for p in ws["ends"]], 0.005, cord_p)
    for k, (p, h, W, s) in enumerate(ws["bulbs"]):
        bulbs.append(("sphere", V3(p, h), G.BULB_DIA / 2))
        sockets.append(("cyl", V3(p, cable_h(h) - 0.024), 0.013, 0.048))
        lamp("bulb_W_%d" % k, V3(p, h), BULB_BW, WARM22, 0.02)
    blobs("festoon_bulbs", bulbs, amber_m, smooth=True, shadow=False)
    blobs("festoon_sockets", sockets, cord_p)
    blobs("festoon_hooks", hooks, cord_p)


def clip_band(poly, z0, z1):
    """a convex plan polygon cut to the band z0 <= z <= z1"""
    def cut(ps, zc, keep_above):
        out = []
        for i in range(len(ps)):
            p, q = ps[i], ps[(i + 1) % len(ps)]
            pin, qin = (p[1] >= zc) == keep_above or p[1] == zc, (q[1] >= zc) == keep_above or q[1] == zc
            if pin:
                out.append(p)
            if pin != qin:
                t = (zc - p[1]) / (q[1] - p[1])
                out.append((p[0] + (q[0] - p[0]) * t, zc))
        return out
    ps = cut(list(poly), z0, True)
    return cut(ps, z1, False) if len(ps) >= 3 else []


def build_g2():
    """a closed white slat ceiling under the beams inside a perimeter frame 0.15 deep; a hidden strip in the frame's trough faces UP"""
    h2, h0 = G.CEIL_H2, G.FRAME_H0
    mid = off_poly(P5, [ROOF_W - 0.03, ROOF_O - 0.03, ROOF_O - 0.03, ROOF_O - 0.03, ROOF_W - 0.03])      # a line inside the roof frame's width
    c0 = add(E, mul(BIS, BUILD / math.sin(HALF)))
    base = [c0, wplan("E-A", LEN["E-A"], BUILD), wplan("E-A", LEN["E-A"], -0.10), mid[1], mid[2], mid[3], mid[4], wplan("E-D", LEN["E-D"], -0.10), wplan("E-D", LEN["E-D"], BUILD)]
    tag(cobj(prism_object("ceiling_panel", base, DECK_H + h2 + G.SLAT_T, top - 0.001, struct_p, GRP)), "ceiling")      # the closed panel (the grooves' bottom; outside the frame: the plain soffit)
    r0 = G.ring(0.0)
    zf = max(p[1] for p in r0)
    k = 0
    while True:                                             # the slats: parallel to B–C, from the front back towards E
        z1 = zf - k * (G.SLAT_W + G.SLAT_GAP)
        ps = clip_band(r0, z1 - G.SLAT_W, z1)
        if len(ps) < 3:
            break
        tag(cobj(prism_object("slat_%02d" % k, ps, DECK_H + h2, DECK_H + h2 + G.SLAT_T, struct_p, GRP)), "ceiling")
        k += 1
    outer = off_poly(P5, [ROOF_W + 0.004, ROOF_O + 0.004, ROOF_O + 0.004, ROOF_O + 0.004, ROOF_W + 0.004])
    for i in (1, 2, 3):                                     # the edge trim on the three open sides closes the soffit's edge under the fascia
        cobj(prism_object("soffit_trim_%d" % i, [outer[i], outer[i + 1], mid[i + 1], mid[i]], DECK_H + h2 + G.SLAT_T - 0.003, top + 0.010, struct_p, GRP))
    # the perimeter frame: a closed back box, the trough's bottom, the lip; the trough closed flush by the opal cover; the strip under it faces up
    r1, r2, r3 = G.ring(G.FRAME_BACK), G.ring(G.FRAME_BACK + G.FRAME_TROUGH), G.ring(G.FRAME_W)
    quad = lambda ra, rb, i: [ra[i], ra[(i + 1) % 5], rb[(i + 1) % 5], rb[i]]
    for i in range(5):
        cobj(prism_object("frame_back_%d" % i, quad(r0, r1, i), DECK_H + h0, DECK_H + h2 + 0.001, struct_p, GRP))
        cobj(prism_object("frame_bottom_%d" % i, quad(r1, r2, i), DECK_H + h0, DECK_H + h0 + 0.02, struct_p, GRP))
        cobj(prism_object("frame_lip_%d" % i, quad(r2, r3, i), DECK_H + h0, DECK_H + G.COVER_H, struct_p, GRP))
        cobj(prism_object("frame_cover_%d" % i, quad(r1, r2, i), DECK_H + G.COVER_H - 0.004, DECK_H + G.COVER_H - 0.0005, cover_m, GRP))
        _, p, q, L = G.STRIP_RUNS[i]
        lo = clight("strip_%d" % i, "AREA", V3(mul(add(p, q), 0.5), G.COVER_H + 0.003), STRIP_BW_M * L, shape="RECTANGLE", size=L - 0.06, size_y=0.05)
        aim(lo, Vector((0.0, 0.0, 1.0)))
        qn = lo.rotation_euler.to_quaternion()
        xaxis, zaxis = qn @ Vector((1, 0, 0)), qn @ Vector((0, 0, 1))
        run = to_b(sub(q, p), 0.0).normalized()
        lo.rotation_euler.rotate_axis("Z", math.atan2(xaxis.cross(run).dot(zaxis), xaxis.dot(run)))
    s0, s1, p0, p1 = G.HATCH_G2                             # the driver's hatch in the slat ceiling near D
    cobj(prism_object("driver_hatch_G2", [wplan("E-D", s0, p0), wplan("E-D", s1, p0), wplan("E-D", s1, p1), wplan("E-D", s0, p1)], DECK_H + h2 - 0.003, DECK_H + h2 + 0.001, struct_p, GRP))
    hide(lambda n: n in ("LIGHT1_plate", "LIGHT1_ring"))    # the lanterns' plate moves onto the new ceiling (the lanterns stay where they hang)
    for nm in ("LIGHT1_plate", "LIGHT1_ring"):
        o = bpy.data.objects[nm].copy()
        o.data = o.data.copy()
        o.name = nm + "_G2"
        o.location.z -= G.PANEL_T
        o.hide_render = o.hide_viewport = False
        for i in range(len(o.data.materials)):
            o.data.materials[i] = accent_p
        link(o)


def build_g3():
    """9 clear glass globe pendants on white cords, hung from the beams at varied heights over the seating"""
    open_beams()
    shells, bulbs, cups, holders, cords = [], [], [], [], []
    for pid, beam, p, bottom, cord, _ in G.PENDANTS:
        zc = bottom + G.GLOBE_DIA / 2.0
        ztop = bottom + G.GLOBE_DIA
        shells.append(("shell", V3(p, zc), G.GLOBE_DIA / 2.0, 0.003))
        bulbs.append(("sphere", V3(p, zc), 0.016))
        cups.append(("cyl", V3(p, FACE_H - G.CUP_H / 2.0), 0.04, G.CUP_H))
        holders.append(("cyl", V3(p, ztop - 0.005 + G.HOLDER_H / 2.0), 0.02, G.HOLDER_H))
        cords.append(("cyl", V3(p, (ztop + G.HOLDER_H + FACE_H - G.CUP_H) / 2.0), 0.003, max(0.004, FACE_H - G.CUP_H - ztop - G.HOLDER_H)))
        lamp("globe_" + pid, V3(p, zc), GLOBE_BW, WARM22, 0.016)
    blobs("globe_glass", shells, glass_m, smooth=True, shadow=False)
    blobs("globe_filaments", bulbs, filament_m, smooth=True, shadow=False)
    blobs("globe_cups", cups + holders, accent_p)
    blobs("globe_cords", cords, cord_p)


def build(c):
    moved = shell(c)
    {"G1": build_g1, "G2": build_g2, "G3": build_g3}[c]()
    return moved


if __name__ == "__main__":
    print("Blender %s · Cycles on %s · %d samples · %d x %d · exposure day %+.1f / night %+.1f" % (bpy.app.version_string, w["device"], opt["samples"], *opt["size"], opt["exposure_day"], opt["exposure_night"]))
    print("LIGHT LEVELS (Blender watts): festoon bulb %.2f x %d | globe %.2f x %d | hidden strip %.1f per m x %.2f m | the lanterns as before" % (BULB_BW, G.N_BEAM_BULBS + G.N_WALL_BULBS, GLOBE_BW, len(G.PENDANTS), STRIP_BW_M, G.STRIP_M))
    times, tones = [], []
    os.makedirs(opt["out"], exist_ok=True)
    for c in SELECT:
        moved = build(c)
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
            print("rendered %s %s in %.1f s | tones: floor %s L %s · walls %s L %s · structure/ceiling %s L %s · %s · distinct: %s" % (c, view, dt, row["floor_hex"], row["floor_L"], row["walls_hex"], row["walls_L"], row["ceiling_hex"], row["ceiling_L"], row["order"], row["three_distinct_tones"]), flush=True)
            write_tones(tones)
        restore()                                           # first: G2's copies of the lanterns' plate are in the concept's list
        clear_concept(moved)
    print("RENDER TIMES " + " | ".join("%s/%s %.1f s" % t for t in times) + " | " + w["device"])
    if sys.platform == "win32":
        import ctypes
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)                 # ES_CONTINUOUS alone: the laptop may sleep again
