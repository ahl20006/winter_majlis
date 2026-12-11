"""build_model.py · Winter majlis · the 3D model of the EXISTING corner seating with the owner's furniture (no design yet, NO TV).

Run from anywhere:   python winter_majlis/3d/build_model.py
Reads  ../data/measurements.csv  (the owner's measurements; the same pentagon E-A-B-C-D as studies/existing.typ),
       ../data/furniture.csv     (the real sizes of the owner's set, 10 Dec 2026) and ../data/furniture_layout.csv (a first layout: where each piece stands)
Writes majlis_existing.js        (window.WINTER_MAJLIS: every solid as a vertical prism = a plan polygon + two heights), read by viewer.html.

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
    ("wall_extension", 1.50, "m", "the boundary walls drawn on past A and D"),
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


# ---------- the furniture: the owner's set at its REAL sizes (data/furniture.csv, 10 Dec 2026), placed by data/furniture_layout.csv. NO TV. ----------
# The layout CSV is in the vertex frame of measurements.csv (origin E, x along the right wall E -> D, y square to it towards the seating);
# the model frame is that frame turned so that B -> C runs along +X: the turn is D's direction here. facing_deg = the piece's front, anticlockwise from +x.
FURN = {r["item"]: r for r in csv.DictReader(open(HERE.parent / "data" / "furniture.csv", encoding="utf-8"))}
LAYOUT = list(csv.DictReader(open(HERE.parent / "data" / "furniture_layout.csv", encoding="utf-8")))
fv = lambda item, key: float(FURN[item][key])
TH = math.atan2(D[1], D[0])
to_model = lambda p: rot(p, TH)
for n, p in zip("EABCD", P5):                             # the CSV's vertex rows must land on the model's vertices (the same frame)
    xy = rows["vertex_" + n]["notes"].split(";")
    q = to_model((float(xy[0].strip()[1:]), float(xy[1].strip()[1:])))
    assert norm(sub(q, p)) < 0.002, ("vertex " + n, q, p)
SEAT_GAP, TABLE_GAP, WALK = 0.45, 0.80, 0.80               # the rules: table <-> seat, table <-> table (the aisle), the walkway behind the posts' line B-C


def furniture(name, centre, facing_deg, boxes):
    """boxes: (mat, u0, u1, w0, w1, y0, y1) in the piece's own frame: u across, w from back (-) to front (+), y above the deck"""
    t = math.radians(facing_deg)                          # 0 = facing the yard (+Z); positive turns towards +X
    f, r = (math.sin(t), math.cos(t)), (math.cos(t), -math.sin(t))
    for i, (mat, u0, u1, w0, w1, y0, y1) in enumerate(boxes):
        poly = [add(centre, add(mul(r, u), mul(f, w))) for u, w in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))]
        assert all(inside(p, P5, 0.05) for p in poly), (name, "outside the posts' line")
        prism("%s_%d" % (name, i), "furniture", mat, poly, DECK_H + y0, DECK_H + y1)


def seat(item):
    """a sofa / chair of the owner's set: white metal frame, light wood armrests at arm_height, grey seat cushion to seat_height, grey back cushion to height"""
    L, Dp, H, HS, HA = (fv(item, k) for k in ("length_m", "depth_m", "height_m", "seat_height_m", "arm_height_m"))
    seats = int(re.search(r"(\d)seat", item).group(1))
    W, D2, t, arm, cush = L / 2, Dp / 2, 0.035, 0.06, 0.09
    hf = HS - cush                                                                           # the seat frame's top
    b = [("metal", -W, W, -D2, D2, hf - 0.03, hf)]                                           # the seat frame
    b += [("metal", su * W - (t if su > 0 else 0), su * W + (t if su < 0 else 0), sw * D2 - (t if sw > 0 else 0), sw * D2 + (t if sw < 0 else 0), 0.0, hf - 0.03) for su in (-1, 1) for sw in (-1, 1)]   # 4 legs
    for su in (-1, 1):                                                                       # the two arms: metal uprights, a light wood rest on top
        u0, u1 = (W - arm, W) if su > 0 else (-W, -W + arm)
        b += [("metal", u0 + (arm - t) / 2, u1 - (arm - t) / 2, sw * D2 - (t if sw > 0 else 0), sw * D2 + (t if sw < 0 else 0), hf, HA - 0.03) for sw in (-1, 1)]
        b += [("wood", u0, u1, -D2, D2, HA - 0.03, HA)]
    b += [("metal", -W + arm, W - arm, -D2, -D2 + t, hf, H)]                                  # the back frame
    inner, gap = L - 2 * arm, 0.02
    cw = (inner - gap * (seats - 1)) / seats
    for i in range(seats):
        u0 = -inner / 2 + i * (cw + gap)
        b += [("cushion", u0, u0 + cw, -D2 + 0.14, D2 - 0.01, hf, HS), ("cushion", u0, u0 + cw, -D2 + t, -D2 + 0.14, HS, H)]   # seat cushion to HS; back cushion to H
    return b


def glass_table(item):
    """a coffee table of the set: white metal frame, grey glass top at height_m"""
    L, Wd, H = (fv(item, k) for k in ("length_m", "depth_m", "height_m"))
    L2, W2, t, g = L / 2, Wd / 2, 0.03, 0.012
    b = [("glass", -L2, L2, -W2, W2, H - g, H)]
    b += [("metal", su * (L2 - 0.03) - t / 2, su * (L2 - 0.03) + t / 2, sw * (W2 - 0.03) - t / 2, sw * (W2 - 0.03) + t / 2, 0.0, H - g) for su in (-1, 1) for sw in (-1, 1)]
    b += [("metal", -L2 + 0.03, L2 - 0.03, sw * (W2 - 0.03) - t / 2, sw * (W2 - 0.03) + t / 2, H - g - 0.03, H - g) for sw in (-1, 1)]
    b += [("metal", su * (L2 - 0.03) - t / 2, su * (L2 - 0.03) + t / 2, -W2 + 0.03, W2 - 0.03, H - g - 0.03, H - g) for su in (-1, 1)]
    return b


def seg_d(p, a, b):
    d = sub(b, a); t = max(0.0, min(1.0, dot(sub(p, a), d) / dot(d, d)))
    return norm(sub(p, add(a, mul(d, t))))


def rect_d(P, Q):
    """the clear distance between two convex plan rectangles (0 if they overlap)"""
    for R1, R2 in ((P, Q), (Q, P)):
        if any(inside(p, R2) for p in R1):
            return 0.0
    o = lambda a, b, c: cross(sub(b, a), sub(c, a))
    if any(o(P[i], P[(i + 1) % 4], Q[j]) * o(P[i], P[(i + 1) % 4], Q[(j + 1) % 4]) < 0 and o(Q[j], Q[(j + 1) % 4], P[i]) * o(Q[j], Q[(j + 1) % 4], P[(i + 1) % 4]) < 0 for i in range(4) for j in range(4)):
        return 0.0
    return min(min(seg_d(p, Q[i], Q[(i + 1) % 4]) for p in P for i in range(4)), min(seg_d(q, P[i], P[(i + 1) % 4]) for q in Q for i in range(4)))


cx = (B[0] + C[0]) / 2
FURNITURE, foot = [], {}
for r in LAYOUT:
    item, c, a = r["item"], to_model((float(r["x"]), float(r["y"]))), math.radians(float(r["facing_deg"])) + TH
    facing = math.degrees(math.atan2(math.cos(a), math.sin(a)))                              # the model's convention: 0 = +Z, positive towards +X
    L, Dp = fv(item, "length_m"), fv(item, "depth_m")
    t = math.radians(facing); f, rr = (math.sin(t), math.cos(t)), (math.cos(t), -math.sin(t))
    foot[r["piece"]] = [add(c, add(mul(rr, u), mul(f, w))) for u, w in ((-L / 2, -Dp / 2), (L / 2, -Dp / 2), (L / 2, Dp / 2), (-L / 2, Dp / 2))]
    FURNITURE.append((r["piece"] + " · " + item.replace("_", " "), r["piece"], c, facing, glass_table(item) if "table" in item else seat(item)))
for _, name, c, facing, boxes in FURNITURE:
    furniture(name, c, facing, boxes)
for item, r in FURN.items():                              # every piece of the set is placed, no more and no fewer
    assert sum(1 for l in LAYOUT if l["item"] == item) == int(r["count"]), (item, "count")
checks = {"table <-> seat": (SEAT_GAP, 9.0), "table <-> table": (TABLE_GAP, 9.0), "walkway behind B-C": (WALK, min(min(seg_d(p, B, C) for p in P) for P in foot.values()))}
for (k1, P), (k2, Q) in ((a, b) for a in foot.items() for b in foot.items() if a[0] < b[0]):
    t1, t2 = k1.startswith("T"), k2.startswith("T")
    if t1 != t2:
        checks["table <-> seat"] = (SEAT_GAP, min(checks["table <-> seat"][1], rect_d(P, Q)))
    elif t1:
        checks["table <-> table"] = (TABLE_GAP, min(checks["table <-> table"][1], rect_d(P, Q)))
    else:
        assert rect_d(P, Q) > 0.0, (k1, k2, "overlap")
SHORT = [k for k, (need, got) in checks.items() if got < need - 1e-9]   # the rules not met by this first layout (reported in the viewer and by the study)
foot_area = sum(abs(sarea(P)) for P in foot.values())

r3 = lambda p: [round(p[0], 3), round(p[1], 3)]
data = {
    "title": "Winter majlis · the existing corner seating",
    "state": "EXISTING state (owner's measurements, 5 and 8 Dec 2026) · the owner's furniture at its real sizes (10 Dec 2026) in a first layout · no design yet · no TV",
    "frame": "metres · origin E (the rear corner) on the paving · X along the open front B to C · Z from E towards the front · Y up",
    "measured": {"E-A (left wall)": EA, "E-D (right wall)": ED, "A-B": AB, "B-C (open front)": BC, "C-D": CD, "E-B (diagonal)": BE, "E-C (diagonal)": CE,
                 "deck height": DECK_H, "deck to the roof beams' underside": CEIL_H, "walls' height from the paving": WALL_H},
    "wall_angle_deg": round(math.degrees(wall_angle), 1),
    "vertices": {n: r3(p) for n, p in zip("EABCD", P5)},
    "areas_m2": {"inside the posts": round(area_posts, 2), "deck": round(abs(sarea(deck)), 2), "roof": round(abs(sarea(roof)), 2), "furniture footprint": round(foot_area, 2), "free inside the posts": round(area_posts - foot_area, 2)},
    "furniture_checks": {k: {"rule": need, "min": round(got, 2), "ok": got >= need - 1e-9} for k, (need, got) in checks.items()},
    "assumed": [{"key": k, "value": v, "unit": u, "note": n} for k, v, u, n in ASSUMED]
               + [{"key": "furniture", "value": None, "unit": "", "note": "the furniture: REAL sizes (data/furniture.csv, owner 10 Dec 2026); its places are a FIRST LAYOUT (data/furniture_layout.csv), not where the pieces stand today. Rules: tables ≥ 0.45 from the seats, the aisle between the tables and the walkway behind B-C ≥ 0.80 · " + ("all met" if not SHORT else "NOT met: " + "; ".join("%s %.2f (rule %.2f)" % (k, checks[k][1], checks[k][0]) for k in SHORT))},
                  {"key": "colours", "value": None, "unit": "", "note": "all colours approximate (no photo in photos/ yet); north not known: the light is not the sun"}],
    "heights": {"deck": DECK_H, "panel_top": round(DECK_H + PANEL_H, 3), "roof_underside": round(top, 3)},
    "materials": {
        "paving": {"color": "#93938f"}, "deck": {"color": "#8a5a3c"}, "walls": {"color": "#efece4"},
        "steel": {"color": "#2c2d2f"}, "panel": {"color": "#3b2f27"},
        "amber": {"color": "#e0a030", "opacity": 0.55},
        "metal": {"color": "#f5f5f2"}, "wood": {"color": "#d8b98c"}, "cushion": {"color": "#8e8f8d"}, "glass": {"color": "#6f7478", "opacity": 0.55},
    },
    "finishes": {
        "deck": [{"id": "brown", "label": "current brown", "color": "#8a5a3c"}, {"id": "sandy-grey", "label": "sandy grey", "color": "#b9b1a0"}, {"id": "beige", "label": "light beige", "color": "#e3d5bb"}],
        "walls": [{"id": "off-white", "label": "off-white", "color": "#efece4"}, {"id": "beige", "label": "beige", "color": "#dccdb0"}, {"id": "warm-grey", "label": "warm grey", "color": "#b8b0a6"}],
    },
    "labels": [{"text": n, "at": [p[0], DECK_H + 0.05, p[1]]} for n, p in zip("EABCD", P5)]
              + [{"text": "half-height panel · %.2f above the deck · ASSUMED" % PANEL_H, "at": [(p[0] + q[0]) / 2, DECK_H + PANEL_H + 0.12, (p[1] + q[1]) / 2], "cls": "assumed"} for p, q in ((A, B), (C, D))],
    "furniture": [n for n, *_ in FURNITURE],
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
print("furniture: %d pieces, footprint %.2f m2, free inside the posts %.2f m2 | " % (len(LAYOUT), foot_area, area_posts - foot_area) + " | ".join("%s %.2f (rule %.2f) %s" % (k, got, need, "ok" if got >= need - 1e-9 else "SHORT") for k, (need, got) in checks.items()))
for (k1, P), (k2, Q) in ((a, b) for a in foot.items() for b in foot.items() if a[0] < b[0]):
    if rect_d(P, Q) < 0.6: print("  %s-%s %.2f" % (k1, k2, rect_d(P, Q)))
print("vertices:", {n: r3(p) for n, p in zip("EABCD", P5)})
