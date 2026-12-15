"""full2_spec.py · Winter majlis · the SECOND ROUND of complete concepts G1 "Festoon", G2 "Hidden glow", G3 "Hanging globes" (15 Dec 2026):
ONE shared palette from the owner's new references (modern white pergolas, plain light walls, large light-grey porcelain, a natural wood
accent); the three differ in the CEILING and in the WAY OF LIGHTING FROM ABOVE. One source for the numbers.

Run from the repo root:  python 3d/full2_spec.py   → adds the columns G1, G2, G3 to data/concepts_full.csv (the F1-F3 cells come from
                                                      3d/full_spec.py, unchanged) and writes data/concepts_full2_lights.csv (every string,
                                                      bulb, hook, strip run and pendant with its place).
Used by blender/build_full2.py (geometry, colours, lights) and read by studies/full2.typ (one sheet per concept). It reuses 3d/full_spec.py
(the floor, the deck edge, the areas, the beams) and 3d/walls_spec.py (the sealed build-up, the sockets, the drivers).
NOT changed: the structure (posts, roof frame, the beams' positions), the half panels' geometry, the furniture and layout-2, the trees, the
outside paving, the existing renders, the concepts F1-F3.

Shared palette: structure (posts, brackets, fascia, beams) + half panels warm white #F4F2EE (paint only); walls off-white #ECE9E3, PLAIN
smooth exterior plaster; floor, bullnose coping and riser in a large-format light warm-grey porcelain, matte R10, epoxy grout; skirting 0.10
in the floor tile; the accent natural light wood #C8A27A (the furniture's armrests).
Shared rules (owner): NO light on the walls (no sconce, no wall-wash, no grazer); NO low light: the step lights removed from the riser, the
holes filled with the same tile, nothing below 2.0 m; ALL light from ABOVE, warm (2200-2700 K), dimmable; the 3 star lanterns stay; plain
walls on the sealed build-up, the cornice only seals the ceiling-to-wall gap; everything solid and sealed; sockets / switch as the
plain-walls rows of data/walls.csv (P2 / P3 at 2.06 from E).

Frames: the model plan (x along B → C, z from E to the front); 'along' = from corner E along the wall's inner face; heights above the DECK;
x, y in the CSV = the vertex frame of data/measurements.csv (origin E, x along the right wall E → D), as data/concepts_full_lights.csv.
ASSUMED here (not given by the owner, flagged in the CSV): the grout colours, the bonds and the set-out (as F1-F3), the cornice's size
(0.15 x 0.08), where the wood accent goes (the lanterns' frames; G3: the pendants' ceiling cups and lamp holders), the festoon's bulb
(1 W), cable (white) and hooks, the centre string's break at the lanterns' plate, the wall string's fixing, G2's slat module, the frame's
section, the strip (9.6 W/m) and the soffit outside the frame, G3's pendant places, heights, bulb (4 W) and feed, every lumen figure.
"""
import csv
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import full_spec as F                                       # the first round: the floor, the deck edge, the areas, the beams (reused)

S, M = F.S, F.M
add, sub, mul, unit, norm, off_poly, area = F.add, F.sub, F.mul, F.unit, F.norm, F.off_poly, F.area
P5, E, LC = F.P5, F.E, M["LC"]
uA, uD, nA_in, nD_in = F.uA, F.uD, F.nA_in, F.nD_in
BUILD, FACE_H, LEN, BOTH = F.BUILD, F.FACE_H, F.LEN, F.BOTH
SKIRT_H, CORNICE_H, MIN_LIGHT_H = F.SKIRT_H, F.CORNICE_H, F.MIN_LIGHT_H
HALF, BIS = F.HALF, F.BIS
ROOF_O, POST = M["ROOF_O"], M["POST"]
BEAMS_X = F.BEAMS_X
to_vertex = F.to_vertex

# ---------- the shared palette ----------
STRUCT = ("#F4F2EE", "warm white")                          # posts, brackets, fascia, beams, half panels (paint only); G2: the slat ceiling and its frame
WALL = ("#ECE9E3", "off-white")
ACCENT = ("#C8A27A", "natural light wood")
OPAL = "#F4F2EC"                                            # the opal white roof panels (G1, G3): the sheet's colour, as F1 (ASSUMED hex)
PLATE_COL = F.PLATE_COL
CORN_D = 0.08                                               # G1, G3: the cornice 0.15 x 0.08 only seals the ceiling-to-wall gap (no light in it) (ASSUMED size)
BAR_IN = 0.04                                               # the roof bars on the posts' lines are 0.08 wide: their inner face

CONCEPTS = {
    "G1": {"name": "Festoon", "sub": "the beams kept, opal panels, festoon strings",
           "floor": ("light warm-grey stone-look porcelain", (1.20, 1.20), "#C9C6C0", "straight joints, a tile centred on the axis of B–C", "#BCB9B3"), "kind": "stone", "offset": 0.0},
    "G2": {"name": "Hidden glow", "sub": "closed white slat ceiling, the frame glows",
           "floor": ("light grey wood-look porcelain planks", (1.20, 0.20), "#CFCBC4", "planks parallel to the front edge B–C, end joints a third offset", "#C2BEB7"), "kind": "wood", "offset": 1.0 / 3.0},
    "G3": {"name": "Hanging globes", "sub": "the beams kept, opal panels, nine glass globes",
           "floor": ("light warm-grey stone-look porcelain", (1.20, 0.60), "#D2CEC7", "straight joints (stack bond), long side parallel to the front edge B–C", "#C5C1BA"), "kind": "stone", "offset": 0.0},
}
lab_L = F.lab_L


def tone_order(c):
    t = sorted((("structure / ceiling", STRUCT[0]), ("walls", WALL[0]), ("floor", CONCEPTS[c]["floor"][2])), key=lambda kv: -lab_L(kv[1]))
    return " > ".join("%s L* %.0f" % (k, lab_L(v)) for k, v in t)


def clip_x(poly, x):
    """the z range of the line x = const inside a convex plan polygon"""
    zs = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        if (p[0] - x) * (q[0] - x) <= 0 and abs(q[0] - p[0]) > 1e-9:
            zs.append(p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]))
    return (min(zs), max(zs)) if len(zs) >= 2 else None


perimeter = lambda ps: sum(norm(sub(ps[(i + 1) % len(ps)], ps[i])) for i in range(len(ps)))
face_poly = off_poly(P5, [-BUILD, -BAR_IN, -BAR_IN, -BAR_IN, -BUILD])                    # inside the new wall faces and the roof bars
CENTRE_BEAM = min(range(len(BEAMS_X)), key=lambda i: abs(BEAMS_X[i] - LC[0]))            # the beam the lanterns' plate sits on

# ---------- G1 "Festoon": strings of amber LED filament G45 bulbs, 2200 K, every 0.35 m ----------
PITCH = 0.35                                                # owner: a bulb every 0.35 m
SAG = 0.10                                                  # owner: each beam string sags 0.10 between its two hooks
BULB_W, BULB_LM = 1.0, 50.0                                 # ASSUMED: LED filament G45, amber glass, 1 W, about 50 lm, E27, dimmable, 230 V
BULB_DIA, BULB_DROP, BULB_BOTTOM = 0.045, 0.075, 0.11       # the bulb's centre / lowest point below the cable (socket 0.045 + a G45 bulb)
HOOK_DROP = 0.02                                            # the cable hangs 0.02 under the beam / the cornice soffit (a stainless eye hook)
HOOK_IN = 0.05                                              # the end hooks: 0.05 from the cornice and from the roof bar
BULB_END = 0.05                                             # no bulb closer than 0.05 to a hook
LANT_CLEAR = 0.30                                           # the centre beam's string stops 0.30 either side of the lanterns' plate (two strings there)
WALL_S0, WALL_END = 0.20, 0.10                              # the wall string: its first bulb 0.20 from E on each wall, the last at least 0.10 from the post
string_poly = off_poly(P5, [-(BUILD + CORN_D), -BAR_IN, -BAR_IN, -BAR_IN, -(BUILD + CORN_D)])   # from the cornice's face to the roof bars' inner faces
SOFFIT = FACE_H - CORNICE_H                                 # 2.37: the cornice's underside


def festoon():
    """G1: every string: id, kind, on, hooks [(plan point, h)], bulbs [(plan point, h of the bulb's centre)], cable length, sag"""
    out = []
    hook_h = FACE_H - HOOK_DROP
    for i, x in enumerate(BEAMS_X):
        z0, z1 = clip_x(string_poly, x)
        spans = [(z0 + HOOK_IN, z1 - HOOK_IN)]
        if i == CENTRE_BEAM:                                # the lanterns' plate and cords are on this beam: the string breaks there
            spans = [(z0 + HOOK_IN, LC[1] - LANT_CLEAR), (LC[1] + LANT_CLEAR, z1 - HOOK_IN)]
        for k, (a, b) in enumerate(spans):
            Lh = b - a
            sag = SAG if Lh >= 1.0 else round(SAG * Lh, 3)  # a short string sags less (the same slope)
            n = int((Lh - 2 * BULB_END) / PITCH) + 1
            s0 = (Lh - (n - 1) * PITCH) / 2.0
            bulbs = []
            for j in range(n):
                s = s0 + j * PITCH
                t = s / Lh
                bulbs.append(((x, a + s), hook_h - 4 * sag * t * (1 - t) - BULB_DROP))
            cable = Lh * (1 + 8.0 / 3.0 * (sag / Lh) ** 2)
            sid = "B%d%s" % (i + 1, ("ab"[k] if len(spans) > 1 else ""))
            out.append({"id": sid, "kind": "beam", "on": "beam %d" % (i + 1), "hooks": [((x, a), FACE_H), ((x, b), FACE_H)], "bulbs": bulbs, "cable": cable, "sag": sag, "span": Lh})
    p = BUILD + CORN_D / 2.0                                # the wall string: under the middle of the cornice, round the corner E
    wall_h = SOFFIT - HOOK_DROP / 2.0
    bulbs, hooks, cable = [], [], 0.0
    for W, u, n_in in (("E-A", uA, nA_in), ("E-D", uD, nD_in)):
        sc = p / math.tan(HALF)                             # where the two runs meet on the corner's bisector
        n = int((LEN[W] - WALL_END - WALL_S0) / PITCH) + 1
        for j in range(n):
            s = WALL_S0 + j * PITCH
            q = add(add(E, mul(u, s)), mul(n_in, p))
            (bulbs.insert(0, (q, wall_h - BULB_DROP, W, s)) if W == "E-A" else bulbs.append((q, wall_h - BULB_DROP, W, s)))
            hooks.append((q, SOFFIT))                       # a clip at every socket: the string does not sag along the wall
        cable += LEN[W] - sc
    out.append({"id": "W", "kind": "wall", "on": "cornice soffit, both walls", "hooks": hooks, "bulbs": bulbs, "cable": cable, "sag": 0.0, "span": cable,
                "ends": [add(add(E, mul(uA, LEN["E-A"])), mul(nA_in, p)), add(E, mul(BIS, p / math.sin(HALF))), add(add(E, mul(uD, LEN["E-D"])), mul(nD_in, p))]})
    return out


FESTOON = festoon()
BEAM_STRINGS = [s for s in FESTOON if s["kind"] == "beam"]
WALL_STRING = FESTOON[-1]
N_BEAM_BULBS = sum(len(s["bulbs"]) for s in BEAM_STRINGS)
N_WALL_BULBS = len(WALL_STRING["bulbs"])
BEAM_FESTOON_M = round(sum(s["cable"] for s in BEAM_STRINGS), 1)
WALL_FESTOON_M = round(WALL_STRING["cable"], 1)
N_HOOKS = sum(len(s["hooks"]) for s in FESTOON)
G1_LOWEST = min(h for s in FESTOON for _, h, *rest in s["bulbs"]) - (BULB_BOTTOM - BULB_DROP)       # the lowest bulb's bottom
assert G1_LOWEST >= MIN_LIGHT_H, G1_LOWEST

# ---------- G2 "Hidden glow": a closed white slat ceiling under the beams inside a perimeter frame 0.15 deep; the strip in the frame faces UP ----------
SLAT_W, SLAT_GAP, SLAT_T = 0.085, 0.015, 0.02               # ASSUMED: a 0.10 module, the 0.015 grooves closed (a solid panel with a slat face), parallel to B–C
PANEL_T = 0.03                                              # the panels under the beams: 0.03 deep, their face 2.49 above the deck
CEIL_H2 = round(FACE_H - PANEL_T, 2)                        # 2.49
FRAME_D = 0.15                                              # owner: the perimeter frame / bulkhead 0.15 deep (below the slat face)
FRAME_H0 = round(CEIL_H2 - FRAME_D, 2)                      # 2.34: the frame's underside
FRAME_BACK, FRAME_TROUGH, FRAME_LIP = 0.06, 0.07, 0.02      # the section, from the wall inwards: a closed back box, the trough, the lip (ASSUMED) = 0.15 wide
FRAME_W = round(FRAME_BACK + FRAME_TROUGH + FRAME_LIP, 2)
LIP_H = 0.08                                                # the lip hides the strip: 0.08 high; the trough is closed flush with its top by an opal cover
COVER_H = round(FRAME_H0 + LIP_H, 2)                        # 2.42: the opal cover (the lit surface); 0.07 open above it to the slats
STRIP_W_M, STRIP_LM_M = S.STRIP_W_PER_M, 680.0              # ASSUMED: the same 9.6 W/m strip as the first round, 2700 K


def ring(t):
    """G2: the line t inside the frame's outer face: on the walls the new face, on the open sides the roof bars' inner side (0.05 inside the posts' lines)"""
    return off_poly(P5, [-BUILD - t, -POST / 2 - t, -POST / 2 - t, -POST / 2 - t, -BUILD - t])


STRIP_RING = ring(FRAME_BACK + FRAME_TROUGH / 2.0)
SIDES = ("wall E-A", "side A-B", "front B-C", "side C-D", "wall E-D")
STRIP_RUNS = [(SIDES[i], STRIP_RING[i], STRIP_RING[(i + 1) % 5], round(norm(sub(STRIP_RING[(i + 1) % 5], STRIP_RING[i])), 2)) for i in range(5)]
STRIP_M = round(sum(r[3] for r in STRIP_RUNS), 2)
FRAME_M = round(perimeter(ring(FRAME_W / 2.0)), 2)
CEIL_SLATS = round(area(ring(0.0)), 2)                      # the slat ceiling inside the frame's outer face
CEIL_G2 = round(area(off_poly(P5, [-BUILD, ROOF_O, ROOF_O, ROOF_O, -BUILD])), 2)        # the whole closed ceiling, to the fascia
SOFFIT_G2 = round(CEIL_G2 - CEIL_SLATS, 2)                  # outside the frame, under the roof's overhang: a plain white soffit (ASSUMED, as F3)
HATCH_G2 = (LEN["E-D"] - 0.55, LEN["E-D"] - 0.15, 0.30, 0.60)                           # the driver's hatch in the slat ceiling near D: along E-D, off the old face

# ---------- G3 "Hanging globes": 9 clear glass globe pendants on white cords, hung from the beams ----------
GLOBE_DIA = 0.15
GLOBE_W, GLOBE_LM = 4.0, 300.0                              # ASSUMED: LED filament bulb 4 W 2200 K, about 300 lm, E27, dimmable, 230 V
HOLDER_H, CUP_H = 0.06, 0.03                                # the lamp holder above the globe, the ceiling cup under the beam (both in the wood accent: ASSUMED)
NEAR, FAR, CENTRE = 0.50, 1.20, 0.90                        # ASSUMED: one pendant per beam on the 9 middle beams, alternately 0.50 and 1.20 in front of the wall face; the centre one 0.90
BOTTOMS = (2.15, 2.25, 2.05, 2.20, 2.10, 2.25, 2.05, 2.20, 2.15)                        # owner: the globes' bottoms varied between 2.05 and 2.25 above the deck
WALKWAY = 0.80                                              # no pendant within 0.80 of the posts' line B–C (1.0 m from the deck's front edge)


def pendants():
    """G3: (id, beam number, plan point = the hook on the beam's axis, the globe's bottom above the deck, the cord's length, in front of the wall face)"""
    out = []
    mids = list(range(CENTRE_BEAM - 4, CENTRE_BEAM + 5))
    for n, i in enumerate(mids):
        x = BEAMS_X[i]
        z0 = clip_x(face_poly, x)[0]
        dz = CENTRE if i == CENTRE_BEAM else (NEAR if n % 2 == 0 else FAR)
        p = (x, z0 + dz)
        bottom = BOTTOMS[n]
        assert MIN_LIGHT_H < 2.05 <= bottom <= 2.25
        assert p[1] <= M["hE"] - WALKWAY, p
        assert norm(sub(p, LC)) >= 0.60, (p, norm(sub(p, LC)))
        out.append(("P%d" % (n + 1), i + 1, p, bottom, round(FACE_H - CUP_H - (bottom + GLOBE_DIA + HOLDER_H), 2), dz))
    return out


PENDANTS = pendants()

# ---------- the circuits ----------
LANT_W = round(3 * S.LANTERN_W, 1)


def circuits(c):
    """id → (what, fitting, qty, unit, W installed, supply, note)"""
    lant = ("the existing 3 star lanterns in the middle, re-wired to S1", "LED filament bulbs 4 W, warm (2200–2700 K), 230 V", 3, "pcs", LANT_W, "230 V, trailing-edge dimmer", "kept (owner)")
    if c == "G1":
        fit = "festoon string, IP65, WHITE rubber cable with moulded E27 sockets every %.2f m; amber LED filament G45 bulbs %.0f W 2200 K" % (PITCH, BULB_W)
        return {
            "L1": ("festoon strings under the %d beams, each sagging %.2f between two hooks" % (len(BEAMS_X), SAG), fit, N_BEAM_BULBS, "bulbs", round(N_BEAM_BULBS * BULB_W, 1), "230 V, trailing-edge dimmer",
                   "%d strings (the centre beam's in two parts, either side of the lanterns' plate), %.1f m of string" % (len(BEAM_STRINGS), BEAM_FESTOON_M)),
            "L2": ("ONE festoon string along the top of both walls, under the cornice", fit, N_WALL_BULBS, "bulbs", round(N_WALL_BULBS * BULB_W, 1), "230 V, trailing-edge dimmer",
                   "%.1f m of string, clipped at every socket (no sag); on its own dimmer: it is the only light close to the walls" % WALL_FESTOON_M),
            "L3": lant,
        }
    if c == "G2":
        w = round(STRIP_M * STRIP_W_M, 1)
        return {
            "L1": ("a continuous hidden LED strip INSIDE the perimeter frame, facing UP onto the ceiling slats (the ceiling's edge glows)", "LED strip 24 V 2700 K CRI>=90 IP65, %.1f W/m, in a sealed aluminium profile in the frame's trough, the trough closed by an opal cover" % STRIP_W_M,
                   STRIP_M, "m", w, "24 V: driver %d W (or 2 × %d W), fed at 4 points (no run over 5 m), PWM dimmer" % (S.driver(w), S.driver(w) // 2), " + ".join("%.2f" % r[3] for r in STRIP_RUNS) + " (E-A, A-B, B-C, C-D, E-D)"),
            "L2": lant,
        }
    return {
        "L1": ("%d clear glass globe pendants on white cords, hung from the beams over the seating" % len(PENDANTS), "clear glass globe dia %.2f, IP44, warm LED filament bulb %.0f W 2200 K, white cord, ceiling cup and lamp holder in light wood" % (GLOBE_DIA, GLOBE_W),
               len(PENDANTS), "pcs", round(len(PENDANTS) * GLOBE_W, 1), "230 V, trailing-edge dimmer", "bottoms %.2f–%.2f above the deck; none within %.2f of the posts' line B–C" % (min(BOTTOMS), max(BOTTOMS), WALKWAY)),
        "L2": lant,
    }


def totals(c):
    return round(sum(v[4] for v in circuits(c).values()), 1)


def lumens(c):
    """the new fittings' light, on the assumed figures (the lanterns apart)"""
    return {"G1": (N_BEAM_BULBS + N_WALL_BULBS) * BULB_LM, "G2": STRIP_M * STRIP_LM_M, "G3": len(PENDANTS) * GLOBE_LM}[c]


# ---------- data/concepts_full2_lights.csv ----------
LIGHT_COLS = ["concept", "circuit", "id", "type", "on", "x", "y", "x2", "y2", "length_m", "count", "height_above_deck_m", "watts", "note"]


def light_rows():
    R = []

    def row(c, cir, lid, typ, on, p=None, p2=None, length="", count="", h="", watts="", note=""):
        v, v2 = (to_vertex(p) if p else None), (to_vertex(p2) if p2 else None)
        R.append({"concept": c, "circuit": cir, "id": lid, "type": typ, "on": on, "x": "%.3f" % v[0] if v else "", "y": "%.3f" % v[1] if v else "", "x2": "%.3f" % v2[0] if v2 else "", "y2": "%.3f" % v2[1] if v2 else "",
                  "length_m": ("%.2f" % length) if isinstance(length, float) else length, "count": count, "height_above_deck_m": ("%.2f" % h) if isinstance(h, float) else h,
                  "watts": ("%.1f" % watts) if isinstance(watts, float) else watts, "note": note})

    for s in BEAM_STRINGS:
        (p0, _), (p1, _) = s["hooks"]
        lo = min(h for _, h in s["bulbs"]) - (BULB_BOTTOM - BULB_DROP)
        row("G1", "L1", s["id"], "festoon string", s["on"], p0, p1, float(s["cable"]), len(s["bulbs"]), "bulbs' bottoms from %.2f" % lo, len(s["bulbs"]) * BULB_W, "hook to hook %.2f, sag %.2f" % (s["span"], s["sag"]))
        for k, (p, h) in enumerate(s["hooks"]):
            row("G1", "L1", "%s-H%d" % (s["id"], k + 1), "festoon hook", s["on"], p, h=float(h), note="stainless eye hook in the beam's underside")
        for k, (p, h) in enumerate(s["bulbs"]):
            row("G1", "L1", "%s-%02d" % (s["id"], k + 1), "festoon bulb", s["on"], p, h=float(h), watts=BULB_W)
    w = WALL_STRING
    for k in (0, 1):
        row("G1", "L2", "W-" + "AD"[k], "festoon string", "cornice soffit, wall E-" + "AD"[k], w["ends"][1], w["ends"][2 * k], float(norm(sub(w["ends"][2 * k], w["ends"][1]))), sum(1 for b in w["bulbs"] if b[2] == "E-" + "AD"[k]),
            "bulbs' bottoms %.2f" % (w["bulbs"][0][1] - (BULB_BOTTOM - BULB_DROP)), sum(1 for b in w["bulbs"] if b[2] == "E-" + "AD"[k]) * BULB_W, "one string round the corner E; %.3f from the wall face; a clip at every socket" % (CORN_D / 2.0))
    for k, (p, h, W, s) in enumerate(w["bulbs"]):
        row("G1", "L2", "W-%02d" % (k + 1), "festoon bulb", W, p, length=float(s), h=float(h), watts=BULB_W, note="length_m = along from E")
    row("G1", "L3", "LANTERNS", "the existing 3 star lanterns", "ceiling", LC, h="existing", watts=LANT_W, note="kept; the plate on the beam as now")
    for i, (side, p, q, L) in enumerate(STRIP_RUNS):
        row("G2", "L1", "STRIP-%d" % (i + 1), "perimeter strip", side, p, q, float(L), h=float(COVER_H), watts=round(L * STRIP_W_M, 1), note="in the frame's trough, facing UP; the opal cover %.2f under the slats" % (CEIL_H2 - COVER_H))
    row("G2", "L2", "LANTERNS", "the existing 3 star lanterns", "ceiling", LC, h="existing", watts=LANT_W, note="kept; the plate on the new slat ceiling (the cords %.2f shorter)" % PANEL_T)
    for pid, beam, p, bottom, cord, dz in PENDANTS:
        row("G3", "L1", pid, "globe pendant", "beam %d" % beam, p, length=float(cord), h=float(bottom), watts=GLOBE_W, note="hook on the beam's axis, %.2f in front of the new wall face (along the beam); length_m = the cord; height = the globe's bottom" % dz)
    row("G3", "L2", "LANTERNS", "the existing 3 star lanterns", "ceiling", LC, h="existing", watts=LANT_W, note="kept; the plate on the beam as now")
    return R


# ---------- data/concepts_full.csv: the cells of G1, G2, G3 (the same ids as the first round where the element is the same) ----------
GS = list(CONCEPTS)


def table():
    R = []
    C = CONCEPTS

    def row(group, rid, element, unit, cells, note=""):
        d = {"group": group, "id": rid, "element": element, "unit": unit, "note": note}
        for c, (val, col) in zip(GS, cells):
            d[c] = ("%.2f" % val if isinstance(val, float) else str(val))
            d[c + "_colour"] = col
        R.append(d)

    each = lambda f: [f(c) for c in GS]
    same = lambda val, col="": [(val, col)] * 3
    plank = lambda c: "plank" if c == "G2" else "tile"
    row("concept", "NAME", "the concept", "", each(lambda c: ("%s (%s)" % (C[c]["name"], C[c]["sub"]), "")))
    row("floor", "FL1", "", "", each(lambda c: ("%s %d × %d" % (C[c]["floor"][0], round(C[c]["floor"][1][1] * 100), round(C[c]["floor"][1][0] * 100)), C[c]["floor"][2])))
    row("floor", "FL2", "", "", each(lambda c: (C[c]["floor"][3], "")))
    row("floor", "FL3", "", "", each(lambda c: ("epoxy grout, one tone deeper than the tile (ASSUMED colour)", C[c]["floor"][4])))
    row("floor", "FL4", "", "", each(lambda c: ("%.2f wide, the nose %.3f past the riser, full round" % (F.COPING_W, F.NOSE - F.RISER_T), C[c]["floor"][2])))
    row("floor", "FL5", "", "", each(lambda c: ("the same tile, cut to the riser" if c != "G2" else "the same plank, lengthwise: a full plank over a cut one", C[c]["floor"][2])))
    row("floor", "FL6", "", "", each(lambda c: ("%.2f high, cut from the floor %s" % (SKIRT_H, plank(c)), C[c]["floor"][2])))
    row("walls", "WA1", "", "", same("exterior acrylic, %s" % WALL[1], WALL[0]))
    corn = ("%.2f × %.2f, NO light in it: it only seals the ceiling-to-wall gap; runs up between the beams to the roof panels" % (CORNICE_H, CORN_D), WALL[0])
    row("walls", "WA2", "", "", [corn, ("none: the ceiling's perimeter frame (%.2f deep, %.2f wide) closes the ceiling-to-wall gap" % (FRAME_D, FRAME_W), STRUCT[0]), corn], "G1 / G3: the cornice's size ASSUMED (no light in it)")
    row("walls", "WA3", "", "", each(lambda c: ("P1–P5 + S1 %d-gang dimmer plate (%s)" % (len(circuits(c)), ", ".join(circuits(c))), PLATE_COL)))
    opal = ("the beams kept; the yellow translucent roof panels replaced by OPAL white translucent panels (soft daylight)", OPAL)
    row("ceiling", "CE1", "", "", [opal, ("CLOSED white aluminium linear-slat ceiling fixed under the beams: solid panels with a slat face (%.3f slats, %.3f closed grooves, parallel to B–C), face %.2f above the deck, inside a white perimeter frame %.2f deep" % (SLAT_W, SLAT_GAP, CEIL_H2, FRAME_D), STRUCT[0]), opal],
        "G2: the slat module and the frame's section ASSUMED; outside the frame, under the roof's overhang, a plain white soffit to the fascia (ASSUMED, as F3)")
    row("ceiling", "CE2", "", "", [("painted %s" % STRUCT[1], STRUCT[0]), ("hidden above the slat ceiling (not painted)", ""), ("painted %s" % STRUCT[1], STRUCT[0])])
    seal = ("the panels' edges sealed; the beam-to-wall line closed by the cornice box between the beams", "")
    row("ceiling", "CE3", "", "", [seal, ("the panels' joints and ends sealed; the frame sealed to the walls, the posts and the roof bars; its trough closed flush by the opal cover (no cavity); the overhang closed by the soffit and a trim", ""), seal])
    row("ceiling", "CE4", "", "", [("KEPT (soft, through the opal panels)", ""), ("LOST: the closed ceiling (the roof panels stay above as the rain skin)", ""), ("KEPT (soft, through the opal panels)", "")])
    row("colours", "CO1", "", "", same("exterior enamel, satin, %s" % STRUCT[1], STRUCT[0]))
    row("colours", "CO2", "", "", [("natural light wood, as the furniture's armrests: the lanterns' frames, plate and ring (paint)", ACCENT[0]), ("natural light wood, as the furniture's armrests: the lanterns' frames, plate and ring (paint)", ACCENT[0]),
                                   ("natural light wood, as the furniture's armrests: the lanterns' frames, plate and ring (paint); the pendants' ceiling cups and lamp holders", ACCENT[0])], "G1-G3: WHERE the wood accent goes is ASSUMED (the owner gave the colour only)")
    row("colours", "CO3", "", "", same("natural light wood tone (the accent); the cords white", ACCENT[0]), "G1-G3: ASSUMED")
    row("colours", "CO4", "", "", each(lambda c: (tone_order(c), "")), "G1-G3: structure / ceiling and walls are close by the given colours (CIE76 difference about 3.5)")
    row("lighting", "LX", "", "", [("none: 230 V festoon on trailing-edge dimmers; the strings plug into sealed connectors at the cornice, the feed inside the cornice", ""),
                                   ("above the slat ceiling near D, a sealed hatch 0.40 × 0.30 in the ceiling", ""),
                                   ("none: 230 V pendants on a trailing-edge dimmer; each feed in a sealed white conduit on its beam's top to the cornice", "")])
    for k in ("L1", "L2", "L3"):
        cells = []
        for c in GS:
            v = circuits(c).get(k)
            if v is None:
                cells.append(("none", ""))
            else:
                what, fit, qty, unit, w, supply, note = v
                q = ("%.2f m" % qty) if unit == "m" else ("%d %s" % (qty, unit))
                cells.append(("%s · %s · %s · %.1f W · %s · own dimmer" % (what, fit, q, w, supply), ""))
        row("lighting", "G" + k, "circuit %s, second round (all light from ABOVE, warm 2200–2700 K, dimmable, on its own dimmer)" % k, "", cells)
    num = lambda rid, element, unit, f, note="": row("quantities", rid, element, unit, each(lambda c: (float(f(c)), "")), note)
    num("Q_FLOOR", "", "m2", lambda c: F.FLOOR_FIELD)
    num("Q_COPING", "", "m", lambda c: F.COPING_LEN)
    num("Q_RISER", "", "m2", lambda c: F.RISER_AREA)
    num("Q_SKIRT", "", "m", lambda c: F.SKIRT_LEN)
    num("Q_TILE", "", "m2", lambda c: F.TILE_ORDER)
    num("Q_WALL", "", "m2", lambda c: round(BOTH * ((FRAME_H0 if c == "G2" else SOFFIT) - SKIRT_H), 1))
    num("Q_CORNICE", "", "m", lambda c: 0.0 if c == "G2" else BOTH)
    num("GQ_CEIL", "ceiling: G1 / G3 opal roof panels (the whole roof) / G2 closed ceiling (slat panels inside the frame + the plain soffit to the fascia)", "m2", lambda c: CEIL_G2 if c == "G2" else F.ROOF_AREA,
        "G2: %.2f m2 of slat panels inside the frame + %.2f m2 of plain soffit under the overhang" % (CEIL_SLATS, SOFFIT_G2))
    num("GQ_BEAMS", "beams to paint warm white (G1, G3): 11 beams, total length", "m", lambda c: 0.0 if c == "G2" else F.BEAM_LEN)
    num("GQ_FRAME", "G2: the perimeter frame %.2f deep × %.2f wide (on its centre line)" % (FRAME_D, FRAME_W), "m", lambda c: FRAME_M if c == "G2" else 0.0)
    num("GQ_STRIP", "G2: hidden LED strip %.1f W/m, facing up in the frame" % STRIP_W_M, "m", lambda c: STRIP_M if c == "G2" else 0.0)
    num("GQ_FESTOON", "G1: festoon string, sockets every %.2f (under the beams %.1f + along the walls %.1f)" % (PITCH, BEAM_FESTOON_M, WALL_FESTOON_M), "m", lambda c: round(BEAM_FESTOON_M + WALL_FESTOON_M, 1) if c == "G1" else 0.0, "the feed tails are not counted")
    num("GQ_STRINGS", "G1: strings (%d under the beams + 1 along the walls)" % len(BEAM_STRINGS), "pcs", lambda c: float(len(FESTOON)) if c == "G1" else 0.0)
    num("GQ_BULBS", "G1: amber LED filament G45 bulbs %.0f W 2200 K (%d under the beams + %d along the walls)" % (BULB_W, N_BEAM_BULBS, N_WALL_BULBS), "pcs", lambda c: float(N_BEAM_BULBS + N_WALL_BULBS) if c == "G1" else 0.0)
    num("GQ_HOOKS", "hook points (G1: 2 per beam string + a clip per socket on the walls; G3: 1 per pendant)", "pcs", lambda c: {"G1": float(N_HOOKS), "G2": 0.0, "G3": float(len(PENDANTS))}[c])
    num("GQ_PENDANTS", "G3: clear glass globe pendants dia %.2f, %.0f W 2200 K, white cords" % (GLOBE_DIA, GLOBE_W), "pcs", lambda c: float(len(PENDANTS)) if c == "G3" else 0.0)
    for k in ("L1", "L2", "L3"):
        num("GW_" + k, "watts installed, circuit %s" % k, "W", lambda c, k=k: circuits(c)[k][4] if k in circuits(c) else 0.0)
    num("GW_TOTAL", "watts installed, all circuits", "W", lambda c: totals(c))
    return R


def write_csv():
    """data/concepts_full.csv = the first round's table (3d/full_spec.py) + the columns G1, G2, G3; data/concepts_full2_lights.csv"""
    cols = ["group", "id", "element", "unit"] + [k for c in list(F.CONCEPTS) + GS for k in (c, c + "_colour")] + ["note"]
    rows = [dict(r) for r in F.table()]
    byid = {r["id"]: r for r in rows}
    for g in table():
        r = byid.get(g["id"])
        if r is None:                                       # an element of the second round only: the F cells stay empty
            rows.append(g)
            continue
        for c in GS:
            r[c], r[c + "_colour"] = g[c], g[c + "_colour"]
        if g["note"]:
            r["note"] = (r["note"] + " · " if r["note"] else "") + g["note"]
    out = ROOT / "data" / "concepts_full.csv"
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=cols, restval="", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    out2 = ROOT / "data" / "concepts_full2_lights.csv"
    with open(out2, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=LIGHT_COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(light_rows())
    if (HERE / "final_spec.py").exists():                   # G1-final keeps its column in data/concepts_full.csv
        import final_spec
        final_spec.add_columns()
    return out, out2


if __name__ == "__main__":
    for o in write_csv():
        print("wrote %s" % o)
    print("G1 Festoon: %d beam strings %.1f m, %d bulbs | wall string %.1f m, %d bulbs | %d hooks / clips | lowest bulb bottom %.2f above the deck" % (len(BEAM_STRINGS), BEAM_FESTOON_M, N_BEAM_BULBS, WALL_FESTOON_M, N_WALL_BULBS, N_HOOKS, G1_LOWEST))
    print("   strings: " + " | ".join("%s %.2f m, %d bulbs, sag %.2f" % (s["id"], s["cable"], len(s["bulbs"]), s["sag"]) for s in FESTOON))
    print("G2 Hidden glow: slat face %.2f, frame %.2f deep × %.2f wide (underside %.2f), frame %.2f m, strip %.2f m (%s) | ceiling %.2f m2 = slats %.2f + soffit %.2f" % (CEIL_H2, FRAME_D, FRAME_W, FRAME_H0, FRAME_M, STRIP_M, " + ".join("%.2f" % r[3] for r in STRIP_RUNS), CEIL_G2, CEIL_SLATS, SOFFIT_G2))
    print("G3 Hanging globes: " + " | ".join("%s beam %d (%.2f, %.2f) bottom %.2f cord %.2f" % (pid, b, p[0], p[1], bot, cord) for pid, b, p, bot, cord, dz in PENDANTS))
    for c in GS:
        print("%s %s: " % (c, CONCEPTS[c]["name"]) + " | ".join("%s %.1f W (%s)" % (k, v[4], v[5]) for k, v in circuits(c).items()) + " | total %.1f W | new fittings about %.0f lm | tones: %s" % (totals(c), lumens(c), tone_order(c)))
