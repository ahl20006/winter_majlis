"""build_model.py · Winter majlis · the 3D model of the EXISTING corner seating, existing state v1 (no design yet, NO TV).

Run from anywhere:   python winter_majlis/3d/build_model.py
Reads  ../data/measurements.csv  (the owner's measurements; the same pentagon E-A-B-C-D as studies/existing.typ),
       ../data/furniture.csv     (the real sizes of the owner's set, 10 Dec 2026: model functions only, NOT placed: the arrangement is not part of existing-v1)
       ../data/site_features.csv (the two trees, the electrical as found, the crack: approximate positions)
Writes majlis_existing.js        (window.WINTER_MAJLIS: every solid as a vertical prism = a plan polygon + two heights; the trees as explicit meshes), read by viewer.html.

Model frame (metres): the origin is E, the rear corner, on the paving; X runs along the open front from B to C (the left wall is on the
left when you look from the yard to the corner); Z runs from E towards the front; Y is up (paving 0.00, deck +0.30).
What the measurements do not give is in ASSUMED below, and is listed in the viewer and in README.md.
"""
import csv
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
rows = {r["item"]: r for r in csv.DictReader(open(HERE.parent / "data" / "measurements.csv", encoding="utf-8"))}
m = lambda item: float(rows[item]["value_m"])

# ---------- measured (data/measurements.csv) ----------
EA, ED = m("left_wall_length"), m("right_wall_length")
AB, BC, CD = m("a_b_short_side"), m("platform_front_length"), m("right_column_to_wall")
BE, CE = m("left_column_to_rear_corner"), m("right_column_to_rear_corner")
DECK_H, CEIL_H, WALL_H = m("platform_height"), m("ceiling_height_platform"), m("wall_height_paving")

# ---------- ASSUMED (not measured: to confirm on site) ----------
ASSUMED = [
    ("panel_height", 0.90, "m", "the two dark half-height panels (A-B and C-D): their height above the deck"),
    ("deck_projection", 0.25, "m", "the deck beyond the posts' line on the three open sides (computed from the depth 3.72 and Google Earth; to confirm on site)"),
    ("roof_overhang", 0.20, "m", "the roof beyond the posts' line on the three open sides, and over the two walls (to their outer face)"),
    ("wall_thickness", 0.20, "m", "the two boundary walls (nominal), drawn on the outside of E-A and E-D"),
    ("wall_extension", 2.60, "m", "the boundary walls drawn on past A and D (they continue; the two trees stand against them)"),
    ("post_size", 0.10, "m", "the four steel posts (square)"),
    ("panel_thickness", 0.04, "m", "the half-height panels"),
    ("roof_frame", 0.12, "m", "the roof's steel frame and beams: depth 0.12, beams 0.05 wide every 0.60, square to the front (schematic: direction, spacing and sizes not measured)"),
]
A_ = {k: v for k, v, _, _ in ASSUMED}
PANEL_H, DECK_P, ROOF_O, WALL_T, WALL_X, POST, PANEL_T, ROOF_D = (A_[k] for k in ("panel_height", "deck_projection", "roof_overhang", "wall_thickness", "wall_extension", "post_size", "panel_thickness", "roof_frame"))
BEAM_W, BEAM_S, FRAME_W, SHEET_T = 0.05, 0.60, 0.06, 0.016

# ---------- helpers (plan vectors: (x, z)) ----------
add = lambda p, q: (p[0] + q[0], p[1] + q[1])
sub = lambda p, q: (p[0] - q[0], p[1] - q[1])
mul = lambda p, k: (p[0] * k, p[1] * k)
dot = lambda p, q: p[0] * q[0] + p[1] * q[1]
cross = lambda p, q: p[0] * q[1] - p[1] * q[0]
norm = lambda p: math.hypot(*p)
unit = lambda p: mul(p, 1 / norm(p))
rot = lambda p, t: (p[0] * math.cos(t) - p[1] * math.sin(t), p[0] * math.sin(t) + p[1] * math.cos(t))
ang = lambda a, b, c: math.acos((a * a + b * b - c * c) / (2 * a * b))


def sarea(ps):
    return sum(cross(ps[i], ps[(i + 1) % len(ps)]) for i in range(len(ps))) / 2


def off_poly(ps, ds):
    """every edge ps[i] -> ps[i + 1] moved outwards by ds[i], mitred corners"""
    n, s = len(ps), (1 if sarea(ps) > 0 else -1)
    ls = []
    for i in range(n):
        a, d = ps[i], sub(ps[(i + 1) % n], ps[i])
        ls.append((add(a, mul((d[1], -d[0]), s * ds[i] / norm(d))), d))
    out = []
    for i in range(n):
        (p1, d1), (p2, d2) = ls[i - 1], ls[i]
        out.append(add(p1, mul(d1, cross(sub(p2, p1), d2) / cross(d1, d2))))
    return out


def inside(p, ps, margin=0.0):
    s = 1 if sarea(ps) > 0 else -1
    return all(s * cross(unit(sub(ps[(i + 1) % len(ps)], ps[i])), sub(p, ps[i])) >= margin for i in range(len(ps)))


def member(a, b, w):
    """the plan rectangle of a bar of width w from a to b"""
    n = mul((-(b[1] - a[1]), b[0] - a[0]), w / 2 / norm(sub(b, a)))
    return [add(a, n), add(b, n), sub(b, n), sub(a, n)]


def square(c, u, s):
    """a square of side s centred on c, one side along the unit vector u"""
    v = (-u[1], u[0])
    return [add(c, add(mul(u, i * s / 2), mul(v, j * s / 2))) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


# ---------- the pentagon (as studies/existing.typ: three triangles round E) ----------
aDEC, aCEB, aBEA = ang(ED, CE, CD), ang(CE, BE, BC), ang(BE, EA, AB)
wall_angle = aDEC + aCEB + aBEA
hE = CE * BE * math.sin(aCEB) / BC                       # E to the posts' line B-C, square
E = (0.0, 0.0)
B = (-math.sqrt(BE * BE - hE * hE), hE)
C = (B[0] + BC, hE)
D = max((rot(mul(unit(C), ED), s * aDEC) for s in (1, -1)), key=lambda p: norm(sub(p, B)))   # beyond C, away from B
A = max((rot(mul(unit(B), EA), s * aBEA) for s in (1, -1)), key=lambda p: norm(sub(p, C)))   # beyond B, away from C
P5 = [E, A, B, C, D]                                      # edges: E-A (wall), A-B, B-C, C-D, D-E (wall)
for (p, q), l in zip(((A, B), (C, D), (B, C), (E, A), (E, D)), (AB, CD, BC, EA, ED)):
    assert abs(norm(sub(p, q)) - l) < 1e-9
assert A[0] < B[0] < C[0] < D[0], "left / right: A and B are on the left seen from the yard"
G = mul((sum(p[0] for p in P5), sum(p[1] for p in P5)), 0.2)
area_posts = abs(sarea(P5))


def outward(p, q):
    n = unit((-(q[1] - p[1]), q[0] - p[0]))
    return mul(n, -1) if dot(n, sub(G, p)) > 0 else n


uA, uD, nA, nD = unit(A), unit(D), outward(E, A), outward(E, D)

parts = []


def prism(name, group, mat, poly, y0, y1):
    parts.append({"name": name, "group": group, "mat": mat, "y0": round(y0, 4), "y1": round(y1, 4), "poly": [[round(x, 4), round(z, 4)] for x, z in poly]})


# the paving round the seating (the yard side of the two walls)
Eout = add(E, mul(add(nA, nD), WALL_T / (1 + dot(nA, nD))))
endA, endD = mul(uA, EA + WALL_X), mul(uD, ED + WALL_X)
WL, WR = add(endA, mul(nA, WALL_T)), add(endD, mul(nD, WALL_T))
zf = hE + 4.5
prism("paving", "paving", "paving", [Eout, WL, (WL[0] - 1.0, zf), (WR[0] + 1.0, zf), WR], -0.06, 0.0)
# the deck: to the walls' inner faces, DECK_P beyond the posts' line on the three open sides
deck = off_poly(P5, [0, DECK_P, DECK_P, DECK_P, 0])
prism("deck", "deck", "deck", deck, 0.0, DECK_H)
# the two boundary walls, on the outside of E-A and E-D, WALL_X past A and D
prism("wall_left", "walls", "walls", [E, endA, WL, Eout], 0.0, WALL_H)
prism("wall_right", "walls", "walls", [E, endD, WR, Eout], 0.0, WALL_H)
# the four posts: B and C on the vertices; A and D against the walls' inner faces
top = DECK_H + CEIL_H                                     # the underside of the roof beams (= the walls' top)
pA, pD = sub(A, mul(nA, POST / 2)), sub(D, mul(nD, POST / 2))
for n, c, u in (("A", pA, uA), ("B", B, (1.0, 0.0)), ("C", C, (1.0, 0.0)), ("D", pD, uD)):
    prism("post_" + n, "posts", "steel", square(c, u, POST), DECK_H, top)
# the two dark half-height panels, between the posts of each short side (height ASSUMED)
prism("panel_AB", "panels", "panel", member(pA, B, PANEL_T), DECK_H, DECK_H + PANEL_H)
prism("panel_CD", "panels", "panel", member(C, pD, PANEL_T), DECK_H, DECK_H + PANEL_H)
# the flat roof: a dark steel frame on the outline, bars on the posts' lines, beams square to the front, translucent amber sheets on top
roof = off_poly(P5, [ROOF_O] * 5)
roof_in = off_poly(P5, [ROOF_O - FRAME_W] * 5)
for i in range(5):
    j = (i + 1) % 5
    prism("roof_frame_%d" % i, "roof", "steel", [roof[i], roof[j], roof_in[j], roof_in[i]], top, top + ROOF_D)
for n, (p, q) in (("AB", (pA, B)), ("BC", (B, C)), ("CD", (C, pD))):
    prism("roof_bar_" + n, "roof", "steel", member(p, q, 0.08), top, top + ROOF_D)
xs = [p[0] for p in roof_in]
x0 = (B[0] + C[0]) / 2
k = math.ceil((min(xs) - x0) / BEAM_S)
nb = 0
while x0 + k * BEAM_S < max(xs):
    x = x0 + k * BEAM_S
    zs = []
    for i in range(5):
        p, q = roof_in[i], roof_in[(i + 1) % 5]
        if (p[0] - x) * (q[0] - x) < 0:
            zs.append(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]))
    if len(zs) == 2 and max(zs) - min(zs) > 0.15:
        prism("roof_beam_%d" % nb, "roof", "steel", member((x, min(zs)), (x, max(zs)), BEAM_W), top, top + ROOF_D)
        nb += 1
    k += 1
prism("roof_sheet", "roof", "amber", roof, top + ROOF_D, top + ROOF_D + SHEET_T)


# ---------- the furniture: the owner's set at its REAL sizes (data/furniture.csv, 10 Dec 2026) as model functions, READY for the layout step: NOT placed ----------
# The arrangement is not part of the frozen existing state (existing-v1): no piece stands in the model. NO TV.
# A later layout step calls place(id, name, x, y, facing_deg) with a position in the vertex frame of measurements.csv
# (origin E, x along the right wall E -> D, y square to it towards the seating; facing_deg = the piece's front, anticlockwise from +x).
FURN = {r["id"]: r for r in csv.DictReader(open(HERE.parent / "data" / "furniture.csv", encoding="utf-8"))}
fv = lambda fid, key: float(FURN[fid][key])
TH = math.atan2(D[1], D[0])                               # the vertex frame turned into the model frame (B -> C along +X): the turn is D's direction here
to_model = lambda p: rot(p, TH)
for n, p in zip("EABCD", P5):                             # the CSV's vertex rows must land on the model's vertices (the same frame)
    xy = rows["vertex_" + n]["notes"].split(";")
    q = to_model((float(xy[0].strip()[1:]), float(xy[1].strip()[1:])))
    assert norm(sub(q, p)) < 0.002, ("vertex " + n, q, p)


def furniture(name, centre, facing_deg, boxes):
    """boxes: (mat, u0, u1, w0, w1, y0, y1) in the piece's own frame: u across, w from back (-) to front (+), y above the deck"""
    t = math.radians(facing_deg)                          # 0 = facing the yard (+Z); positive turns towards +X
    f, r = (math.sin(t), math.cos(t)), (math.cos(t), -math.sin(t))
    for i, (mat, u0, u1, w0, w1, y0, y1) in enumerate(boxes):
        poly = [add(centre, add(mul(r, u), mul(f, w))) for u, w in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))]
        assert all(inside(p, P5, 0.05) for p in poly), (name, "outside the posts' line")
        prism("%s_%d" % (name, i), "furniture", mat, poly, DECK_H + y0, DECK_H + y1)


def seat(fid):
    """SOFA2 / CHAIR1: white metal box frame on sled legs, wooden armrest tops at arm_h, light seat pad to seat_h, back pad to height_total"""
    L, Dp, H, HS, HA = (fv(fid, k) for k in ("length_m", "depth_m", "height_total_m", "seat_h_m", "arm_h_m"))
    seats = 2 if fid == "SOFA2" else 1
    W, D2, t, arm, pad = L / 2, Dp / 2, 0.035, 0.06, 0.09
    hf = HS - pad                                                                            # the seat frame's top
    b = [("metal", -W, W, -D2, D2, hf - 0.03, hf)]                                           # the seat frame (box)
    b += [("metal", su * W - (t if su > 0 else 0), su * W + (t if su < 0 else 0), -D2, D2, 0.0, 0.03) for su in (-1, 1)]   # the sled legs: two runners on the floor
    b += [("metal", su * W - (t if su > 0 else 0), su * W + (t if su < 0 else 0), sw * D2 - (t if sw > 0 else 0), sw * D2 + (t if sw < 0 else 0), 0.03, hf - 0.03) for su in (-1, 1) for sw in (-1, 1)]   # 4 uprights
    for su in (-1, 1):                                                                       # the two arms: metal uprights, a wooden top
        u0, u1 = (W - arm, W) if su > 0 else (-W, -W + arm)
        b += [("metal", u0 + (arm - t) / 2, u1 - (arm - t) / 2, sw * D2 - (t if sw > 0 else 0), sw * D2 + (t if sw < 0 else 0), hf, HA - 0.03) for sw in (-1, 1)]
        b += [("wood", u0, u1, -D2, D2, HA - 0.03, HA)]
    b += [("metal", -W + arm, W - arm, -D2, -D2 + t, hf, H)]                                  # the back frame
    inner, gap = L - 2 * arm, 0.02
    cw = (inner - gap * (seats - 1)) / seats
    for i in range(seats):
        u0 = -inner / 2 + i * (cw + gap)
        b += [("pad", u0, u0 + cw, -D2 + 0.14, D2 - 0.01, hf, HS), ("pad", u0, u0 + cw, -D2 + t, -D2 + 0.14, HS, H)]   # seat pad to HS; back pad to H
    return b


def glass_table(fid="TABLE"):
    """TABLE: white metal frame, bronze smoked glass top at height_total"""
    L, Wd, H = (fv(fid, k) for k in ("length_m", "depth_m", "height_total_m"))
    L2, W2, t, g = L / 2, Wd / 2, 0.03, 0.012
    b = [("glass", -L2, L2, -W2, W2, H - g, H)]
    b += [("metal", su * (L2 - 0.03) - t / 2, su * (L2 - 0.03) + t / 2, sw * (W2 - 0.03) - t / 2, sw * (W2 - 0.03) + t / 2, 0.0, H - g) for su in (-1, 1) for sw in (-1, 1)]
    b += [("metal", -L2 + 0.03, L2 - 0.03, sw * (W2 - 0.03) - t / 2, sw * (W2 - 0.03) + t / 2, H - g - 0.03, H - g) for sw in (-1, 1)]
    b += [("metal", su * (L2 - 0.03) - t / 2, su * (L2 - 0.03) + t / 2, -W2 + 0.03, W2 - 0.03, H - g - 0.03, H - g) for su in (-1, 1)]
    return b


def tv_table(fid="TVTABLE"):
    """TVTABLE: the carved gold wooden side table with turned legs. PLACEHOLDER sizes (TBC): 0.60 x 0.45, 0.60 high"""
    L, Dp, H = 0.60, 0.45, 0.60
    L2, W2 = L / 2, Dp / 2
    b = [("gold", -L2, L2, -W2, W2, H - 0.03, H), ("gold", -L2 + 0.03, L2 - 0.03, -W2 + 0.03, W2 - 0.03, H - 0.11, H - 0.03)]   # the carved top and apron
    for su in (-1, 1):
        for sw in (-1, 1):                                                                   # four turned legs (as stepped posts)
            u, w = su * (L2 - 0.05), sw * (W2 - 0.05)
            b += [("gold", u - 0.025, u + 0.025, w - 0.025, w + 0.025, 0.0, 0.08), ("gold", u - 0.018, u + 0.018, w - 0.018, w + 0.018, 0.08, 0.36), ("gold", u - 0.028, u + 0.028, w - 0.028, w + 0.028, 0.36, 0.42), ("gold", u - 0.018, u + 0.018, w - 0.018, w + 0.018, 0.42, H - 0.11)]
    return b


def tv(fid="TV"):
    """TV: the Panasonic flat screen, standing on the TV table. PLACEHOLDER sizes (TBC): 1.10 wide x 0.65 high x 0.05 deep; the screen faces the piece's front"""
    W, H, T, y0 = 1.10, 0.65, 0.05, 0.60
    b = [("black", -W / 2, W / 2, -T / 2, T / 2 - 0.004, y0 + 0.06, y0 + 0.06 + H), ("screen", -W / 2 + 0.012, W / 2 - 0.012, T / 2 - 0.004, T / 2, y0 + 0.072, y0 + 0.06 + H - 0.012)]
    b += [("black", -0.25, 0.25, -0.12, 0.12, y0, y0 + 0.012), ("black", -0.04, 0.04, -0.02, 0.02, y0 + 0.012, y0 + 0.06)]   # the stand
    return b


def place(fid, name, x, y, facing_deg):
    """put one piece at (x, y) in the vertex frame, facing facing_deg (anticlockwise from +x): used by the layout file"""
    a = math.radians(facing_deg) + TH
    boxes = {"TABLE": glass_table, "TVTABLE": tv_table, "TV": tv}.get(fid, lambda: seat(fid))()
    furniture(name, to_model((x, y)), math.degrees(math.atan2(math.cos(a), math.sin(a))), boxes)


# the layout: data/layout_1.csv (id, item, x, y, facing_deg, note) places the pieces when it exists; without it the model carries no furniture (existing-v1)
LAYOUT = list(csv.DictReader(open(HERE.parent / "data" / "layout_1.csv", encoding="utf-8"))) if (HERE.parent / "data" / "layout_1.csv").exists() else []
for r in LAYOUT:
    place(r["item"], r["id"], float(r["x"]), float(r["y"]), float(r["facing_deg"]))

# ---------- the fixed site features as found (data/site_features.csv): the two trees, the electrical, the crack. Positions APPROXIMATE. ----------
FEAT = {r["id"]: r for r in csv.DictReader(open(HERE.parent / "data" / "site_features.csv", encoding="utf-8"))}


def kv(text):
    """'x -1.14; y 5.00 (…)' -> {'x': -1.14, 'y': 5.0}; 'planter dia 1.0; height 5.5' -> {'dia': 1.0, 'height': 5.5}"""
    out = {}
    for part in text.split("(")[0].split(";"):
        m_ = re.search(r"([a-z]+)\s+(-?\d+(?:\.\d+)?)", part.strip())
        if m_:
            out[m_.group(1)] = float(m_.group(2))
    return out


def ngon(c, r, n=12):
    return [add(c, (r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n))) for i in range(n)]


def mesh(name, group, mat, verts, faces):
    """an explicit mesh (the trees): vertices [x, y, z] in the model frame and triangles as index triples; drawn by the viewer's mesh case"""
    parts.append({"name": name, "group": group, "mat": mat, "verts": [[round(v, 4) for v in vv] for vv in verts], "faces": faces})


def tube(name, group, mat, c, y0, r0, y1, r1, n=8, cap=True):
    """a tapered tube round the vertical axis through the plan point c: radius r0 at the height y0, r1 at y1"""
    ring = lambda y, r: [[c[0] + r * math.cos(2 * math.pi * i / n), y, c[1] + r * math.sin(2 * math.pi * i / n)] for i in range(n)]
    verts = ring(y0, r0) + ring(y1, r1)
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces += [[i, n + i, n + j], [i, n + j, j]]
    if cap:
        verts.append([c[0], y1, c[1]])
        faces += [[n + i, 2 * n, n + (i + 1) % n] for i in range(n)]
    mesh(name, group, mat, verts, faces)


def blade(name, mat, base, y, ang, L, w0=0.14, w1=0.03, t=0.012, droop_deg=12.0):
    """one branch: a thin flat tapered blade from the trunk's surface at (base, y) outwards along ang (plan, radians), its tip drooping droop_deg"""
    d, q = (math.cos(ang), math.sin(ang)), (-math.sin(ang), math.cos(ang))
    tip = add(base, mul(d, L)); yt = y - L * math.sin(math.radians(droop_deg))
    V = []
    for (cp, yy, w) in ((base, y, w0), (tip, yt, w1)):
        for su in (-1, 1):
            for sy in (-1, 1):
                V.append([cp[0] + q[0] * su * w / 2, yy + sy * t / 2, cp[1] + q[1] * su * w / 2])
    # vertex order: base(-w,-t) base(-w,+t) base(+w,-t) base(+w,+t) tip(-w,-t) tip(-w,+t) tip(+w,-t) tip(+w,+t)
    F = [[1, 3, 7], [1, 7, 5], [0, 6, 2], [0, 4, 6], [0, 1, 5], [0, 5, 4], [2, 7, 3], [2, 6, 7], [0, 2, 3], [0, 3, 1], [4, 5, 7], [4, 7, 6]]
    mesh(name, "trees", mat, V, F)


PINES = {"TREE1": (8, 1.10, 0.0), "TREE2": (6, 0.90, 0.35)}   # tiers, the lowest tier's branch length, dry_ratio (owner, 11 Dec 2026)


def pine(fid, c, h, tiers, L0, dry_ratio, dia, seed=7):
    """a Norfolk Island pine (Araucaria): a straight thin tapered trunk, flat horizontal well-separated tiers of 5 blades each,
    the lower trunk bare, the tiers shrinking towards the top, a short upright leader; dry_ratio of the middle and upper blades dry brown"""
    import random
    rnd = random.Random(seed)
    R = dia / 2
    # the planter: a round bed edged with a ring of grey pavers, low dark-green ground plants inside
    prism(fid + "_bed", "trees", "soil", ngon(c, R - 0.12, 24), 0.0, 0.06)
    npav = max(10, int(round(2 * math.pi * R / 0.25)))
    for i in range(npav):
        a0, a1 = 2 * math.pi * i / npav + 0.02, 2 * math.pi * (i + 1) / npav - 0.02
        prism("%s_paver_%d" % (fid, i), "trees", "paver", [add(c, (rr * math.cos(a), rr * math.sin(a))) for rr, a in ((R - 0.12, a0), (R, a0), (R, a1), (R - 0.12, a1))], 0.0, 0.12)
    for i in range(7):
        a, rr = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.2, R - 0.3)
        pc = add(c, (rr * math.cos(a), rr * math.sin(a)))
        prism("%s_plant_%d" % (fid, i), "trees", "groundcover", ngon(pc, rnd.uniform(0.1, 0.18), 8), 0.06, rnd.uniform(0.18, 0.3))
    # the trunk: dia 0.12 at the base -> 0.03 at the top, the full height
    tube(fid + "_trunk", "trees", "bark", c, 0.06, 0.06, h, 0.015, n=8)
    # the tiers (whorls) of branches: from 0.25 h up to just under the leader, evenly spaced, 5 blades each, each tier turned ~30 deg against the one below
    y0, y1 = 0.25 * h, h - 0.45
    for k in range(tiers):
        y = y0 + (y1 - y0) * k / (tiers - 1)
        L = L0 - (L0 - 0.25) * k / (tiers - 1)
        r_trunk = 0.06 - (0.06 - 0.015) * (y - 0.06) / (h - 0.06)
        for i in range(5):
            ang = math.radians(k * 30 + i * 72 + 11)
            dry = k >= tiers // 3 and rnd.random() < dry_ratio
            blade("%s_t%d_b%d" % (fid, k, i), "dry" if dry else "needle", add(c, (r_trunk * math.cos(ang), r_trunk * math.sin(ang))), y, ang, L, w0=0.10 + 0.05 * L / L0, w1=0.03)
    # the leader: a short upright tuft at the very top
    tube(fid + "_leader", "trees", "needle", c, h - 0.35, 0.045, h + 0.12, 0.008, n=6)
    return c, h


def tree(fid):
    pos, sz = kv(FEAT[fid]["approx_position"]), kv(FEAT[fid]["size"])
    c, dia, h = to_model((pos["x"], pos["y"])), sz["dia"], sz["height"]
    assert not inside(c, deck), (fid, "on the deck")
    tiers, L0, dry = PINES[fid]
    return pine(fid, c, h, tiers, L0, dry, dia, seed=len(fid) + ord(fid[-1]))


TREES = {fid: tree(fid) for fid in ("TREE1", "TREE2")}
# the pendant LIGHT1: a round plate on the ceiling, three cords, three shades
lp = kv(FEAT["LIGHT1"]["approx_position"])
LC = to_model((lp["x"], lp["y"]))
prism("LIGHT1_plate", "electrical", "socket", ngon(LC, 0.125), top - 0.02, top)
for i in range(3):
    a = 2 * math.pi * i / 3 + 0.3
    sc = add(LC, (0.16 * math.cos(a), 0.16 * math.sin(a)))
    prism("LIGHT1_cord_%d" % i, "electrical", "wire", ngon(sc, 0.006, 6), top - 0.55, top - 0.02)
    prism("LIGHT1_shade_%d" % i, "electrical", "shade", ngon(sc, 0.10, 8), top - 0.78, top - 0.55)
# the wall items: on the inner face of a wall, 'along' from E, at height h above the paving
WALLS = {"E-A": (uA, mul(nA, -1)), "E-D": (uD, mul(nD, -1))}   # the direction along the wall and the inward normal


def on_wall(wall, along, proud):
    u, n_in = WALLS[wall]
    return add(mul(u, along), mul(n_in, proud))


for fid, wall in (("WIRE-L", "E-A"), ("WIRE-R", "E-D")):   # the loose cable stubs: a short dark stub hanging under the beam
    q = kv(FEAT[fid]["approx_position"])
    prism(fid, "electrical", "wire", ngon(on_wall(wall, q["along"], 0.015), 0.008, 6), q["h"] - 0.18, q["h"] + 0.04)
q = kv(FEAT["SKT1"]["approx_position"])                   # the socket: a small box on the wall's face
u, n_in = WALLS["E-D"]
sk = on_wall("E-D", q["along"], 0.0)
prism("SKT1", "electrical", "socket", [add(add(sk, mul(u, du)), mul(n_in, dn)) for du, dn in ((-0.043, 0), (0.043, 0), (0.043, 0.03), (-0.043, 0.03))], q["h"] - 0.043, q["h"] + 0.043)
# the crack CRACK1 on wall E-A: a stepped path down the block joints (SCHEMATIC: start, end and direction from the owner's description; the steps are invented)
CRACK_PATH = [(0.30, 2.70), (0.55, 2.70), (0.55, 2.30), (0.85, 2.30), (0.85, 1.90), (1.15, 1.90), (1.15, 1.45), (1.45, 1.45), (1.45, 1.00), (1.75, 1.00), (1.75, 0.40)]
u, n_in = WALLS["E-A"]
for i, ((t0, h0), (t1, h1)) in enumerate(zip(CRACK_PATH, CRACK_PATH[1:])):
    if abs(h1 - h0) < 1e-9:                               # a horizontal run along a bed joint
        lo, hi = min(t0, t1), max(t0, t1)
        prism("CRACK1_%d" % i, "defects", "crack", [add(mul(u, tt), mul(n_in, dn)) for tt, dn in ((lo, 0.0), (hi, 0.0), (hi, 0.012), (lo, 0.012))], h0 - 0.01, h0 + 0.01)
    else:                                                 # a vertical run down a perpend
        prism("CRACK1_%d" % i, "defects", "crack", [add(mul(u, tt), mul(n_in, dn)) for tt, dn in ((t0 - 0.01, 0.0), (t0 + 0.01, 0.0), (t0 + 0.01, 0.012), (t0 - 0.01, 0.012))], min(h0, h1), max(h0, h1))
cx = (B[0] + C[0]) / 2

r3 = lambda p: [round(p[0], 3), round(p[1], 3)]
data = {
    "title": "Winter majlis · the existing corner seating",
    "state": "EXISTING state (owner's measurements 5 and 8 Dec 2026; furniture sizes, trees, electrical and crack 10 Dec 2026)" + (" · the furniture in layout-1 (data/layout_1.csv)" if LAYOUT else " · the furniture recorded, not placed") + " · no design yet",
    "frame": "metres · origin E (the rear corner) on the paving · X along the open front B to C · Z from E towards the front · Y up",
    "measured": {"E-A (left wall)": EA, "E-D (right wall)": ED, "A-B": AB, "B-C (open front)": BC, "C-D": CD, "E-B (diagonal)": BE, "E-C (diagonal)": CE,
                 "deck height": DECK_H, "deck to the roof beams' underside": CEIL_H, "walls' height from the paving": WALL_H},
    "wall_angle_deg": round(math.degrees(wall_angle), 1),
    "vertices": {n: r3(p) for n, p in zip("EABCD", P5)},
    "areas_m2": {"inside the posts": round(area_posts, 2), "deck": round(abs(sarea(deck)), 2), "roof": round(abs(sarea(roof)), 2)},
    "assumed": [{"key": k, "value": v, "unit": u, "note": n} for k, v, u, n in ASSUMED]
               + [{"key": "furniture", "value": None, "unit": "", "note": "the furniture: real sizes in data/furniture.csv (owner, 10 Dec 2026), built as model functions but NOT placed: the arrangement is not part of existing-v1. The TV table and the TV: sizes TBC"},
                  {"key": "features", "value": None, "unit": "", "note": "the trees, the pendant, the socket, the cable stubs and the crack (data/site_features.csv): positions APPROXIMATE. ASSUMPTION: the crack and WIRE-L are on wall E-A, the socket and WIRE-R on wall E-D; the owner will confirm"},
                  {"key": "colours", "value": None, "unit": "", "note": "all colours approximate (no photo in photos/ yet); north not known: the light is not the sun"}],
    "heights": {"deck": DECK_H, "panel_top": round(DECK_H + PANEL_H, 3), "roof_underside": round(top, 3)},
    "materials": {
        "paving": {"color": "#93938f"}, "deck": {"color": "#8a5a3c"}, "walls": {"color": "#efece4"},
        "steel": {"color": "#2c2d2f"}, "panel": {"color": "#3b2f27"},
        "amber": {"color": "#e0a030", "opacity": 0.55},
        "metal": {"color": "#f5f5f2"}, "wood": {"color": "#d8b98c"}, "pad": {"color": "#e6e0d2"}, "glass": {"color": "#6b4a2a", "opacity": 0.55},
        "black": {"color": "#141414"}, "screen": {"color": "#0a0a0c"}, "gold": {"color": "#c9a227"}, "bark": {"color": "#7d6e60"}, "needle": {"color": "#2f5a2c"}, "dry": {"color": "#b56a2a"}, "paver": {"color": "#9b9a95"}, "soil": {"color": "#5a4632"}, "groundcover": {"color": "#3b6d36"}, "shade": {"color": "#ead9b8"}, "wire": {"color": "#1e1e1e"}, "socket": {"color": "#f6f6f2"}, "crack": {"color": "#3a2b22"},
    },
    "finishes": {
        "deck": [{"id": "brown", "label": "current brown", "color": "#8a5a3c"}, {"id": "sandy-grey", "label": "sandy grey", "color": "#b9b1a0"}, {"id": "beige", "label": "light beige", "color": "#e3d5bb"}],
        "walls": [{"id": "off-white", "label": "off-white", "color": "#efece4"}, {"id": "beige", "label": "beige", "color": "#dccdb0"}, {"id": "warm-grey", "label": "warm grey", "color": "#b8b0a6"}],
    },
    "labels": [{"text": n, "at": [p[0], DECK_H + 0.05, p[1]]} for n, p in zip("EABCD", P5)]
              + [{"text": "half-height panel · %.2f above the deck · ASSUMED" % PANEL_H, "at": [(p[0] + q[0]) / 2, DECK_H + PANEL_H + 0.12, (p[1] + q[1]) / 2], "cls": "assumed"} for p, q in ((A, B), (C, D))]
              + [{"text": "%s · Norfolk pine · approx. position" % fid, "at": [c[0], h + 0.3, c[1]]} for fid, (c, h) in TREES.items()]
              + [{"text": "LIGHT1 · pendant · approx.", "at": [LC[0], top - 0.9, LC[1]]},
                 {"text": "SKT1 · socket · on E-D: ASSUMED", "at": [sk[0], q["h"] + 0.15, sk[1]], "cls": "assumed"},
                 {"text": "WIRE-R · cable stub · on E-D: ASSUMED", "at": [on_wall("E-D", kv(FEAT["WIRE-R"]["approx_position"])["along"], 0.0)[0], 2.55, on_wall("E-D", kv(FEAT["WIRE-R"]["approx_position"])["along"], 0.0)[1]], "cls": "assumed"},
                 {"text": "WIRE-L · cable stub · on E-A: ASSUMED", "at": [on_wall("E-A", 0.30, 0.0)[0], 2.55, on_wall("E-A", 0.30, 0.0)[1]], "cls": "assumed"},
                 {"text": "CRACK1 · stepped crack · on E-A: ASSUMED · inspect before chasing", "at": [on_wall("E-A", 1.1, 0.0)[0], 1.55, on_wall("E-A", 1.1, 0.0)[1]], "cls": "assumed"}],
    "furniture": [r["id"] + " · " + r["item"] for r in LAYOUT],
    "views": {"reset": {"pos": [round(cx + 2.6, 2), 4.6, round(hE + 8.0, 2)], "target": [round(cx, 2), 1.15, 2.0]},
              "top": {"pos": [round(cx, 2), 20.0, 2.7], "target": [round(cx, 2), 0.0, 2.7], "half_height": 4.6}},
    "parts": parts,
}
for lab in data["labels"]:
    lab["at"] = [round(v, 3) for v in lab["at"]]
head = "// majlis_existing.js · Winter majlis · the EXISTING seating as prisms (plan polygon [x, z] + y0, y1) · WRITTEN BY build_model.py from data/measurements.csv: do not edit by hand\n"
def lines(v):                                             # one list item per line, so that the file diffs well
    if isinstance(v, list) and v and isinstance(v[0], dict):
        return "[\n" + ",\n".join("  " + json.dumps(i, ensure_ascii=False) for i in v) + "\n ]"
    return json.dumps(v, ensure_ascii=False)


body = "{\n" + ",\n".join(" %s: %s" % (json.dumps(k), lines(v)) for k, v in data.items()) + "\n}"
(HERE / "majlis_existing.js").write_text(head + "window.WINTER_MAJLIS = " + body + ";\n", encoding="utf-8", newline="\n")
print("wall angle %.1f deg | inside the posts %.2f m2 | deck %.2f m2 | roof %.2f m2 | %d prisms | %d roof beams" % (math.degrees(wall_angle), area_posts, abs(sarea(deck)), abs(sarea(roof)), len(parts), nb))
print("furniture: %d kinds in data/furniture.csv, %d pieces placed from data/layout_1.csv | features: %s" % (len(FURN), len(LAYOUT), ", ".join(FEAT)))
print("vertices:", {n: r3(p) for n, p in zip("EABCD", P5)})
