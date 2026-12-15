"""full_spec.py · Winter majlis · the THREE COMPLETE concepts F1 "Cream & stone", F2 "Oak & sand", F3 "Soft white & greige":
FLOOR + DECK EDGE + WALLS + CEILING + LIGHTING + COLOURS together (14 Dec 2026): one source for the numbers.

Run from the repo root:  python 3d/full_spec.py   → writes data/concepts_full.csv (element × F1, F2, F3, with the colours and the quantities)
                                                     and data/concepts_full_lights.csv (every light fitting with its place and its watts).
Used by blender/build_full.py (geometry, colours, lights) and read by studies/full.typ (one sheet per concept).
NOT changed: the structure (posts, roof frame, the beams' positions), the half panels' geometry, the furniture and layout-2, the trees, the
outside paving, the existing renders.

Owner's rules (all concepts): no light on the deck edge / riser and no low light at all (the step lights are removed, the holes filled with
the same tile; nothing below 2.0 m); no wall-mounted fitting; walls PLAIN (the sealed build-up of 3d/walls_spec.py: steel frame + cement
board, every edge sealed, cables inside); everything solid and sealed; floors exterior porcelain, matte, anti-slip R10, epoxy grout; light
2700 K, CRI >= 90, IP65, all recessed, each circuit on its own dimmer; the 3 star lanterns stay; sockets / switch as the plain-walls rows of
data/walls.csv (P2 / P3 at 2.06 from E); colours all LIGHT but layered (ceiling → walls → floor), posts, brackets, fascia and half panels
repainted light (paint only); no dark colour except the TV.

Frames: 'along' = from corner E along the wall's inner face; heights above the DECK; x, y = the vertex frame of data/measurements.csv
(origin E, x along the right wall E → D, y square to it towards the seating).
ASSUMED here (not given by the owner, flagged in the CSV): the grout colours (one tone deeper than the tile), the champagne metal's hex,
the bonds (F1 and F3 straight joints, F2 planks with a third offset), the set-out (a tile centred on the axis of B–C, rows from the coping's
inner edge), the F3 downlights' watts and beam (as F2's), the F3 corner line's strip (4.8 W/m), the fittings' lumens.
"""
import contextlib
import csv
import io
import math
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import walls_spec as S                                      # the plain-wall build-up, the strip, the grazers, the sockets, the drivers

with contextlib.redirect_stdout(io.StringIO()):
    M = runpy.run_path(str(HERE / "build_model.py"), run_name="__blender__")
add, sub, mul, unit, norm, rot, off_poly, sarea = (M[k] for k in ("add", "sub", "mul", "unit", "norm", "rot", "off_poly", "sarea"))
P5, deck, E = M["P5"], M["deck"], M["E"]
DECK_H, DECK_P, ROOF_W, ROOF_O, FRAME_W, ROOF_D = M["DECK_H"], M["DECK_P"], M["ROOF_W"], M["ROOF_O"], M["FRAME_W"], M["ROOF_D"]
COPING_W = M["COPING_W"]
BEAM_W, BEAM_S, CX = M["BEAM_W"], M["BEAM_S"], M["cx"]
TH = M["TH"]
to_model = M["to_model"]
to_vertex = lambda p: rot(p, -TH)                           # the model frame → the vertex frame of measurements.csv
uA, uD = M["uA"], M["uD"]
nA_in, nD_in = M["WALLS"]["E-A"][1], M["WALLS"]["E-D"][1]
area = lambda ps: abs(sarea(ps))

BUILD, FACE_H, LEN = S.BUILDUP, S.FACE_H, S.WALL_LEN
BOTH = round(LEN["E-A"] + LEN["E-D"], 2)
SKIRT_H, SKIRT_T = 0.10, 0.012                              # the skirting: 0.10 high, cut from the floor tile
CORNICE_H = S.CORNICE_H                                     # 0.15 (F1, F2)
NOSE, NOSE_R, RISER_T = 0.020, 0.010, 0.010                 # the bullnose coping: 0.020 past the old deck edge, a full round of 20 mm; the riser tile 10 mm on the old riser
MIN_LIGHT_H = 2.00                                          # the owner's rule: no light below 2.0 m

# ---------- the beams (the same rule as 3d/build_model.py: 0.05 wide every 0.60 from the axis of B–C, square to the front) ----------
BEAMS_X = [round((p["poly"][0][0] + p["poly"][2][0]) / 2, 4) for p in M["parts"] if p["name"].startswith("roof_beam")]
beam_clear = lambda p: min(abs(p[0] - x) for x in BEAMS_X)  # a ceiling point's distance to the nearest beam's axis

# ---------- the three concepts ----------
CONCEPTS = {
    "F1": {"name": "Cream & stone", "sub": "daylight kept",
           "floor": ("cream travertine-look porcelain", (1.20, 0.60), "#E3D5BE", "straight joints (stack bond), long side parallel to the front edge B–C", "#D6C7AD"),
           "wall": ("#EFE8DC", "ivory"), "ceiling": ("#F6F1E8", "warm white"), "metal": ("#CFC4B4", "soft greige"),
           "accent": ("champagne metal: the lantern frames, the plate and its ring", "#D9C7A3"),
           "lantern": "#D9C7A3", "cornice_d": 0.22},
    "F2": {"name": "Oak & sand", "sub": "the bays closed with oak boards",
           "floor": ("light natural-oak wood-look porcelain planks", (1.20, 0.20), "#D6BC96", "planks parallel to the front edge B–C, end joints a third offset", "#C9AE88"),
           "wall": ("#E9DFCF", "sand"), "ceiling": ("#DCC6A4", "light oak"), "metal": ("#C2B39F", "warm taupe-beige"),
           "accent": ("light oak: the ceiling boards and the beams", "#DCC6A4"),
           "lantern": "#C2B39F", "cornice_d": S.CORNICE_D},
    "F3": {"name": "Soft white & greige", "sub": "flat closed ceiling, the beams hidden",
           "floor": ("light warm-grey stone-look porcelain", (1.20, 1.20), "#D8D2C8", "straight joints, a tile centred on the axis of B–C", "#CBC5BA"),
           "wall": ("#F1EBE1", "warm white"), "ceiling": ("#F8F5EF", "soft white"), "metal": ("#C9C1B5", "light greige"),
           "accent": ("ONE recessed vertical light line in the corner E, 2.00 → the ceiling (light, not paint)", ""),
           "lantern": "#C9C1B5", "cornice_d": 0.0},
}
PLATE_COL = "#E6E3D7"                                       # the sockets' and the switch's plates: ivory (as the wall concepts)


def lab_L(hx):
    """CIE L* of an sRGB hex (how light a colour is, 0-100)"""
    c = [int(hx.lstrip("#")[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    y = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    return 116 * (y ** (1 / 3) if y > 0.008856 else 7.787 * y + 16 / 116) - 16


def tone_order(c):
    C = CONCEPTS[c]
    t = sorted((("ceiling", C["ceiling"][0]), ("walls", C["wall"][0]), ("floor", C["floor"][2])), key=lambda kv: -lab_L(kv[1]))
    return " > ".join("%s L* %.0f" % (k, lab_L(v)) for k, v in t)


# ---------- the floor and the deck edge ----------
# The tiled floor: the deck's top from the new wall faces to the coping's inner edge; the coping 0.20 along the three open edges (bullnose
# pieces of the same tile); the riser 0.30 in the same tile; the 7 step lights' holes filled with the same tile.
field_poly = off_poly(P5, [-BUILD, DECK_P - COPING_W, DECK_P - COPING_W, DECK_P - COPING_W, -BUILD])
FLOOR_FIELD = round(area(field_poly), 2)
OPEN_EDGES = [round(norm(sub(deck[i + 1], deck[i])), 2) for i in (1, 2, 3)]           # A–B, B–C, C–D sides of the deck
COPING_LEN = round(sum(OPEN_EDGES), 2)
COPING_AREA = round(area(deck) - area(off_poly(P5, [0, DECK_P - COPING_W, DECK_P - COPING_W, DECK_P - COPING_W, 0])), 2)
RISER_AREA = round(COPING_LEN * DECK_H, 2)
SKIRT_LEN = BOTH
TILE_ORDER = round((FLOOR_FIELD + COPING_AREA + RISER_AREA + SKIRT_LEN * SKIRT_H) * 1.10, 1)    # + 10 % cuts and spare
STEPLIGHTS = S.STEPLIGHTS
Z_ROW0 = M["hE"] + DECK_P - COPING_W                        # the first row starts at the coping's inner edge (model z), rows run back towards E
X_JOINT0 = CX - 0.60                                        # a 1.20 tile centred on the axis of B–C: joints at the axis ± 0.60 (model x)

# ---------- the ceiling ----------
roof = M["roof"]
CEIL_INSIDE = round(area(off_poly(P5, [-BUILD, ROOF_O - FRAME_W, ROOF_O - FRAME_W, ROOF_O - FRAME_W, -BUILD])), 2)   # under the roof, from the new wall faces to the fascia's inner face
ROOF_AREA = round(area(roof), 2)                            # the roof sheets (F1: all replaced by opal panels)
_beams = [p for p in M["parts"] if p["name"].startswith("roof_beam")]
BEAM_LEN = round(sum(max(q[1] for q in p["poly"]) - min(q[1] for q in p["poly"]) for p in _beams), 1)
BOARD_UP = 0.03                                             # F2: the boards' underside 0.03 above the beams' underside (the beams still read)
BOARD_W, BOARD_T = 0.14, 0.025                              # F2: tongue-and-groove WPC boards 0.14 face width, spanning beam to beam (parallel to B–C)
CEIL_H3 = 2.45                                              # F3: the flat ceiling's underside above the deck (0.07 under the beams)
SLOT_W = 0.05                                               # F3: the perimeter light slot along both walls
CEIL_F3 = round(area(off_poly(P5, [-BUILD - SLOT_W, ROOF_O, ROOF_O, ROOF_O, -BUILD - SLOT_W])), 2)
LINE_H0, LINE_W = MIN_LIGHT_H, 0.02                         # F3: the corner light line from 2.00 up to the ceiling, 0.02 wide
LINE_LEN = round(CEIL_H3 - LINE_H0, 2)

# ---------- the lighting ----------
STRIP_W_M, LINE_W_M = S.STRIP_W_PER_M, S.GLOW_W_PER_M       # 9.6 W/m (the wall-wash strips); 4.8 W/m (F3's corner line: ASSUMED)
GRAZER_W, GRAZER_BEAM, GRAZER_OFF = S.GRAZER_W, S.GRAZER_BEAM, S.GRAZER_OFF
CORNER_W, CORNER_BEAM = S.CORNER_W, S.CORNER_BEAM
PIN_W, PIN_BEAM, PIN_DIA = 7.0, 36, 0.085                   # F2: pinhole downlights 7 W, 36 deg (owner); F3's grid: the same fitting (ASSUMED)
WASH_DIM_F1 = 0.30                                          # F1: the cornice wash set to 30 %
PIN_OFF = 0.31                                              # F2: the two pinholes on each table's long axis, 0.31 either side of its centre
GRID_DX, GRID_DZ = 1.80, 1.20                               # F3: the 2 x 2 grid, 1.80 along B–C x 1.20, centred on the axis of B–C and on the lanterns' plate
HALF = math.acos(max(-1.0, min(1.0, uA[0] * uD[0] + uA[1] * uD[1]))) / 2.0            # half the angle between the walls at E
BIS = unit(add(nA_in, nD_in))
CORNER_PT = add(E, mul(BIS, (BUILD + GRAZER_OFF) / math.sin(HALF)))                   # F1: the corner downlight, 0.15 from BOTH new faces
LAYOUT = {r["id"]: r for r in csv.DictReader(open(ROOT / "data" / "layout_2.csv", encoding="utf-8"))}


def table_axis(tid):
    """a coffee table's centre and its long axis (unit) in the model frame, from data/layout_2.csv"""
    r = LAYOUT[tid]
    c = to_model((float(r["x"]), float(r["y"])))
    a = math.radians(float(r["facing_deg"]) - 90.0) + TH
    return c, (math.cos(a), math.sin(a))


def pinholes():
    """F2: 2 pinholes over each coffee table (4): on the table's long axis, PIN_OFF either side of its centre; each must fall in a bay between beams"""
    out = []
    for tid in ("T1", "T2"):
        c, ax = table_axis(tid)
        for k, sgn in enumerate((-1, 1)):
            p = add(c, mul(ax, sgn * PIN_OFF))
            assert beam_clear(p) >= BEAM_W / 2 + PIN_DIA / 2 + 0.02, (tid, p, beam_clear(p))
            out.append(("%s-%d" % (tid, k + 1), p))
    return out


def grid4():
    """F3: 4 downlights in a 2 x 2 grid over the seating, each in the middle of a bay between beams"""
    zc = M["LC"][1]
    out = []
    for k, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        p = (CX + sx * GRID_DX / 2, zc + sz * GRID_DZ / 2)
        assert beam_clear(p) >= BEAM_W / 2 + PIN_DIA / 2 + 0.02, (p, beam_clear(p))
        out.append(("G%d" % (k + 1), p))
    return out


HATCH_F3 = (LEN["E-D"] - 0.55, LEN["E-D"] - 0.15, 0.20, 0.50)     # F3: the drivers' hatch in the ceiling near D: along E-D from → to, off the wall from → to
N_GRAZ = S.N_GRAZERS


def off_walls(p):
    """a plan point's distance to the old faces of walls E-A and E-D"""
    return (p[0] * nA_in[0] + p[1] * nA_in[1], p[0] * nD_in[0] + p[1] * nD_in[1])


def circuits(c):
    """the dimmer circuits of a concept: id → (what, fitting, qty, unit, W installed, W in use, note)"""
    wash_w = round(BOTH * STRIP_W_M, 1)
    lant = ("the existing 3 star lanterns, re-wired to S1", "LED filament bulbs 4 W 2700 K, 230 V, trailing-edge dimmer", 3, "pcs", round(3 * S.LANTERN_W, 1), round(3 * S.LANTERN_W, 1), "kept (owner)")
    strip = "LED strip 24 V 2700 K CRI>=90 IP65, %.1f W/m, sealed aluminium channel, opal diffuser" % STRIP_W_M
    if c == "F1":
        return {
            "L1": ("wall grazers in the cornice soffit, %.2f from the wall face, every %.2f m (scallops)" % (GRAZER_OFF, S.GRAZER_PITCH), "LED mini downlight 3 W 24 V 2700 K CRI>=90, %d°, IP65, recessed, dia %.3f" % (GRAZER_BEAM, S.GRAZER_DIA), N_GRAZ, "pcs", round(N_GRAZ * GRAZER_W, 1), round(N_GRAZ * GRAZER_W, 1), "%d on E-A + %d on E-D" % (len(S.grazers("E-A")), len(S.grazers("E-D")))),
            "L2": ("soft cornice wall-wash at the cornice lip, set to %d %% (the wall between the scallops is not dark)" % (WASH_DIM_F1 * 100), strip, BOTH, "m", wash_w, round(wash_w * WASH_DIM_F1, 1), "%.2f + %.2f" % (LEN["E-A"], LEN["E-D"])),
            "L3": lant,
            "L4": ("ONE downlight above the corner chair, in the cornice at the corner E", "LED downlight 6 W 24 V 2700 K CRI>=90, %d°, soft-edge lens, IP65, recessed, dia %.2f" % (CORNER_BEAM, S.CORNER_DIA), 1, "pc", CORNER_W, CORNER_W, "on the corner's bisector, %.2f from both faces" % GRAZER_OFF),
        }
    if c == "F2":
        return {
            "L1": ("continuous cornice wall-wash on both walls (as P1)", strip, BOTH, "m", wash_w, wash_w, "%.2f + %.2f" % (LEN["E-A"], LEN["E-D"])),
            "L2": ("2 recessed pinhole downlights over each coffee table", "LED pinhole downlight %.0f W 24 V 2700 K CRI>=90, %d°, IP65, recessed in the ceiling boards, dia %.3f" % (PIN_W, PIN_BEAM, PIN_DIA), 4, "pcs", 4 * PIN_W, 4 * PIN_W, "on each table's long axis, %.2f either side of its centre, between the beams" % PIN_OFF),
            "L3": lant,
        }
    line_w = round(LINE_LEN * LINE_W_M, 1)
    return {
        "L1": ("perimeter light slot %.2f wide along both walls (wall-wash)" % SLOT_W, strip, BOTH, "m", wash_w, wash_w, "the strip at the top of the slot, facing down; the slot closed at its top and its ends"),
        "L2": ("4 recessed downlights in a %.2f × %.2f grid over the seating" % (GRID_DX, GRID_DZ), "LED downlight %.0f W 24 V 2700 K CRI>=90, %d°, IP65, recessed in the ceiling, dia %.3f (watts and beam ASSUMED: as F2's)" % (PIN_W, PIN_BEAM, PIN_DIA), 4, "pcs", 4 * PIN_W, 4 * PIN_W, "each in the middle of a bay between two hidden beams"),
        "L3": lant,
        "L4": ("ONE recessed vertical light line in the corner E, %.2f → %.2f" % (LINE_H0, CEIL_H3), "LED strip 24 V 2700 K CRI>=90 IP65, %.1f W/m (ASSUMED), sealed aluminium corner profile, opal diffuser, %.2f wide" % (LINE_W_M, LINE_W), LINE_LEN, "m", line_w, line_w, "from 2.00 up to the ceiling only"),
    }


def lights(c):
    """every fitting: (circuit, id, type, wall, along, model point, h above the deck, W, beam, note)"""
    R = []
    soffit = FACE_H - CORNICE_H
    cd = CONCEPTS[c]["cornice_d"]
    if c == "F1":
        for W in ("E-A", "E-D"):
            u, n = (uA, nA_in) if W == "E-A" else (uD, nD_in)
            for s in S.grazers(W):
                R.append(("L1", "GZ-%s-%.2f" % (W[-1], s), "grazer downlight", W, s, add(mul(u, s), mul(n, BUILD + GRAZER_OFF)), soffit, GRAZER_W, GRAZER_BEAM, "in the cornice soffit"))
            R.append(("L2", "WASH-" + W[-1], "cornice wall-wash strip", W, "0 to %.2f" % LEN[W], None, soffit, round(LEN[W] * STRIP_W_M, 1), "", "at the cornice lip, %.3f from the face; set to %d %%" % (cd - 0.025, WASH_DIM_F1 * 100)))
        R.append(("L4", "CORNER", "corner downlight", "corner E", round(S.CORNER_ALONG, 2), CORNER_PT, soffit, CORNER_W, CORNER_BEAM, "above the corner chair"))
    elif c == "F2":
        for W in ("E-A", "E-D"):
            R.append(("L1", "WASH-" + W[-1], "cornice wall-wash strip", W, "0 to %.2f" % LEN[W], None, soffit, round(LEN[W] * STRIP_W_M, 1), "", "at the cornice lip, %.3f from the face" % (cd - 0.02)))
        for pid, p in pinholes():
            R.append(("L2", "PIN-" + pid, "pinhole downlight", "ceiling", "", p, FACE_H + BOARD_UP, PIN_W, PIN_BEAM, "over the coffee table %s; %.2f from the nearest beam's axis" % (pid[:2], beam_clear(p))))
    else:
        for W in ("E-A", "E-D"):
            R.append(("L1", "SLOT-" + W[-1], "perimeter slot wall-wash strip", W, "0 to %.2f" % LEN[W], None, CEIL_H3 + 0.045, round(LEN[W] * STRIP_W_M, 1), "", "in the %.2f slot, the diffuser %.3f above the ceiling" % (SLOT_W, 0.045)))
        for pid, p in grid4():
            R.append(("L2", "DL-" + pid, "downlight", "ceiling", "", p, CEIL_H3, PIN_W, PIN_BEAM, "%.2f off wall E-A, %.2f off wall E-D (old faces)" % off_walls(p)))
        R.append(("L4", "LINE-E", "corner light line", "corner E", 0.0, None, "%.2f to %.2f" % (LINE_H0, CEIL_H3), round(LINE_LEN * LINE_W_M, 1), "", "recessed in the corner between the two new faces"))
    c0 = M["LC"]
    R.append(("L3", "LANTERNS", "the existing 3 star lanterns", "ceiling", "", c0, "existing", round(3 * S.LANTERN_W, 1), "", "kept; the plate on the %s" % ("new ceiling (the cords 0.07 shorter)" if c == "F3" else "ceiling as now")))
    return R


def totals(c):
    cir = circuits(c)
    return round(sum(v[4] for v in cir.values()), 1), round(sum(v[5] for v in cir.values()), 1)


# ---------- data/concepts_full.csv: element × F1, F2, F3 ----------
def table():
    R = []

    def row(group, rid, element, unit, cells, note=""):
        """cells: per concept (text or number, colour)"""
        d = {"group": group, "id": rid, "element": element, "unit": unit, "note": note}
        for c, (val, col) in zip(CONCEPTS, cells):
            d[c] = ("%.2f" % val if isinstance(val, float) else str(val))
            d[c + "_colour"] = col
        R.append(d)

    C = CONCEPTS
    each = lambda f: [f(c) for c in C]
    same = lambda val, col="": [(val, col)] * 3
    row("concept", "NAME", "the concept", "", each(lambda c: ("%s (%s)" % (C[c]["name"], C[c]["sub"]), "")))
    # the floor and the deck edge
    row("floor", "FL1", "floor tile: exterior porcelain, MATTE, anti-slip R10", "", each(lambda c: ("%s %d × %d" % (C[c]["floor"][0], round(C[c]["floor"][1][1] * 100), round(C[c]["floor"][1][0] * 100)), C[c]["floor"][2])))
    row("floor", "FL2", "laying", "", each(lambda c: (C[c]["floor"][3], "")), "set-out ASSUMED: a tile centred on the axis of B–C, the first row from the coping's inner edge back towards E")
    row("floor", "FL3", "joints: 2 mm, EPOXY grout", "", each(lambda c: ("epoxy grout, one tone deeper than the tile (ASSUMED colour)", C[c]["floor"][4])))
    row("floor", "FL4", "coping along the three open edges: BULLNOSE pieces of the SAME tile, no lights", "", each(lambda c: ("%.2f wide, the nose %.3f past the riser, full round" % (COPING_W, NOSE - RISER_T), C[c]["floor"][2])), "the existing 0.20 coping's width kept; mitred at the two front corners")
    row("floor", "FL5", "riser 0.30 in the SAME tile, NO lights: the %d step lights removed, the holes filled, the same tile over" % STEPLIGHTS, "", each(lambda c: ("the same tile, cut to the riser" if c != "F2" else "the same plank, lengthwise: a full plank over a cut one", C[c]["floor"][2])), "the step lights were seen on site, not counted: %d in the model, to count on the next visit; their feed made dead in the driver box" % STEPLIGHTS)
    row("floor", "FL6", "skirting along both walls, sealed to the floor and to the wall", "", each(lambda c: ("%.2f high, cut from the floor %s" % (SKIRT_H, "plank" if c == "F2" else "tile"), C[c]["floor"][2])))
    # the walls
    row("walls", "WA1", "walls E-A and E-D: PLAIN smooth exterior plaster, satin, no relief, no arch, no pattern, no wood", "", each(lambda c: ("exterior acrylic, %s" % C[c]["wall"][1], C[c]["wall"][0])), "the sealed build-up of the wall concepts: steel stud frame + 12 mm cement board, every edge sealed, cables inside (data/walls.csv rows W0–W5)")
    row("walls", "WA2", "cornice under the beams along both walls", "", [("0.15 × 0.22 (grazers 0.15 from the face + the wash channel at the lip); runs up between the beams to the roof panels", C["F1"]["wall"][0]), ("0.15 × 0.12 with the wash channel at the lip (as P1); runs up to the ceiling boards", C["F2"]["wall"][0]), ("none: the wall face runs up into the ceiling's light slot", "")], "F1: 0.22 deep, not 0.12: the grazers 0.15 from the face and the wash channel do not fit a 0.12 cornice")
    row("walls", "WA3", "sockets and switch: as the plain-walls rows of data/walls.csv (P2 / P3 at 2.06 from E), ivory IP44 plates", "", each(lambda c: ("P1–P5 + S1 %d-gang dimmer plate (%s)" % (len(circuits(c)), ", ".join(circuits(c))), PLATE_COL)))
    # the ceiling
    row("ceiling", "CE1", "the ceiling", "", [("the beams kept; the yellow translucent roof panels replaced by OPAL white translucent panels (soft daylight)", "#F4F2EC"), ("the bays between the beams closed with light oak WPC tongue-and-groove boards %.2f wide, solid, sealed edges, %.2f above the beams' underside" % (BOARD_W, BOARD_UP), C["F2"]["ceiling"][0]), ("FULLY CLOSED flat ceiling under the beams: exterior cement board on a frame, sealed, underside %.2f above the deck; the beams hidden" % CEIL_H3, C["F3"]["ceiling"][0])], "F1's opal panels: the colour is the sheet's (ASSUMED hex)")
    row("ceiling", "CE2", "the beams", "", [("painted %s" % C["F1"]["ceiling"][1], C["F1"]["ceiling"][0]), ("light oak (the same as the boards)", C["F2"]["ceiling"][0]), ("hidden above the ceiling (not painted)", "")])
    row("ceiling", "CE3", "sealing", "", [("the panels' edges sealed; the beam-to-wall line closed by the cornice box between the beams", ""), ("the boards' edges and ends sealed to the beams, the cornice and the roof frame", ""), ("the board joints taped and filled; the edge to the fascia closed by a trim; the posts and the brackets scribed and sealed", "")])
    row("ceiling", "CE4", "daylight through the roof", "", [("KEPT (soft, through the opal panels)", ""), ("LOST: the solid boards close the bays (the roof panels stay above as the rain skin)", ""), ("LOST (owner's note): the roof panels stay above as the rain skin", "")])
    # the metalwork and the accent
    row("colours", "CO1", "posts, brackets, fascia (roof frame and bars), half panels A-B / C-D: REPAINTED, paint only", "", each(lambda c: ("exterior enamel, satin, %s" % C[c]["metal"][1], C[c]["metal"][0])), "no structural change; the half panels' geometry unchanged")
    row("colours", "CO2", "the one accent", "", each(lambda c: C[c]["accent"]), "F1's champagne hex ASSUMED")
    row("colours", "CO3", "the lanterns' frames, plate and cords (black now: no dark colour stays)", "", each(lambda c: ("champagne metal" if c == "F1" else "as the posts", C[c]["lantern"])), "F2 / F3: ASSUMED (the owner named a lantern colour for F1 only)")
    row("colours", "CO4", "the three tones from the lightest (CIE L* of the given colours)", "", each(lambda c: (tone_order(c), "")), "F2: by the owner's colours the oak ceiling is DEEPER than the sand walls (rule 8 asks the ceiling lightest)")
    # the lighting: the circuits
    for k in ("L1", "L2", "L3", "L4"):
        cells = []
        for c in C:
            v = circuits(c).get(k)
            if v is None:
                cells.append(("none", ""))
            else:
                what, fit, qty, unit, w, wuse, note = v
                d = "230 V" if k == "L3" else "driver %d W" % S.driver(w)
                q = ("%.2f m" % qty) if unit == "m" else ("%d %s" % (qty, unit))
                cells.append(("%s · %s · %s · %.1f W%s · %s · own dimmer" % (what, fit, q, w, (" installed, %.1f W in use" % wuse) if abs(w - wuse) > 0.05 else "", d), ""))
        row("lighting", k, "circuit %s (2700 K, CRI >= 90, IP65, recessed, on its own dimmer)" % k, "", cells)
    row("lighting", "LX", "the drivers: ONE sealed, accessible box", "", [("inside the cornice near D, hatch on its underside", ""), ("inside the cornice near D, hatch on its underside", ""), ("above the ceiling near D, a sealed hatch 0.40 × 0.30 in the ceiling", "")])
    # the quantities (numbers)
    num = lambda group, rid, element, unit, f, note="": row(group, rid, element, unit, each(lambda c: (float(f(c)), "")), note)
    num("quantities", "Q_FLOOR", "floor tile: the field (new wall faces → the coping)", "m2", lambda c: FLOOR_FIELD)
    num("quantities", "Q_COPING", "bullnose coping, three open edges (%s)" % " + ".join("%.2f" % v for v in OPEN_EDGES), "m", lambda c: COPING_LEN)
    num("quantities", "Q_RISER", "riser tile, three open edges × 0.30", "m2", lambda c: RISER_AREA)
    num("quantities", "Q_SKIRT", "skirting 0.10", "m", lambda c: SKIRT_LEN)
    num("quantities", "Q_TILE", "floor tile to order: field + coping + riser + skirting + 10 %", "m2", lambda c: TILE_ORDER)
    num("quantities", "Q_WALL", "wall finish: the plain field, both walls (skirting → cornice / ceiling)", "m2", lambda c: round(BOTH * ((CEIL_H3 if c == "F3" else FACE_H - CORNICE_H) - SKIRT_H), 1))
    num("quantities", "Q_CORNICE", "cornice", "m", lambda c: 0.0 if c == "F3" else BOTH)
    num("quantities", "Q_CEIL", "ceiling: F1 opal roof panels (the whole roof) / F2 oak boards / F3 closed ceiling", "m2", lambda c: {"F1": ROOF_AREA, "F2": CEIL_INSIDE, "F3": CEIL_F3}[c], "F2: the boards between the beams, from the new wall faces to the fascia; F3: to the fascia's outer face, less the slot")
    num("quantities", "Q_BEAMS", "beams to finish (F1 paint, F2 oak): 11 beams, total length", "m", lambda c: 0.0 if c == "F3" else BEAM_LEN)
    num("quantities", "Q_STRIP", "LED strip 9.6 W/m (wall-wash)", "m", lambda c: BOTH)
    num("quantities", "Q_LINE", "LED strip 4.8 W/m (the corner line)", "m", lambda c: LINE_LEN if c == "F3" else 0.0)
    num("quantities", "Q_GRAZERS", "grazer downlights 3 W 24°", "pcs", lambda c: float(N_GRAZ) if c == "F1" else 0.0)
    num("quantities", "Q_DOWN", "downlights (F1: the corner 6 W 40°; F2: pinholes 7 W 36°; F3: 7 W 36°)", "pcs", lambda c: {"F1": 1.0, "F2": 4.0, "F3": 4.0}[c])
    for k in ("L1", "L2", "L3", "L4"):
        num("quantities", "W_" + k, "watts installed, circuit %s" % k, "W", lambda c, k=k: circuits(c)[k][4] if k in circuits(c) else 0.0)
    num("quantities", "W_TOTAL", "watts installed, all circuits", "W", lambda c: totals(c)[0])
    num("quantities", "W_USE", "watts in use (F1: the wash at 30 %)", "W", lambda c: totals(c)[1])
    return R


def write_csv():
    out = ROOT / "data" / "concepts_full.csv"
    cols = ["group", "id", "element", "unit", "F1", "F1_colour", "F2", "F2_colour", "F3", "F3_colour", "note"]
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in table():
            w.writerow(r)
    out2 = ROOT / "data" / "concepts_full_lights.csv"
    with open(out2, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["concept", "circuit", "id", "type", "wall", "along_from_E_m", "x", "y", "height_above_deck_m", "watts", "beam_deg", "note"])
        for c in CONCEPTS:
            for cir, lid, typ, wall, along, p, h, watts, beam, note in lights(c):
                xy = to_vertex(p) if p is not None else None
                w.writerow([c, cir, lid, typ, wall, ("%.2f" % along) if isinstance(along, float) else along, "%.3f" % xy[0] if xy else "", "%.3f" % xy[1] if xy else "",
                            ("%.2f" % h) if isinstance(h, float) else h, "%.1f" % watts, beam, note])
    return out, out2


if __name__ == "__main__":
    for o in write_csv():
        print("wrote %s" % o)
    print("floor field %.2f m2 | coping %.2f m (%.2f m2) | riser %.2f m2 | skirting %.2f m | tile to order %.1f m2 | %d step lights removed" % (FLOOR_FIELD, COPING_LEN, COPING_AREA, RISER_AREA, SKIRT_LEN, TILE_ORDER, STEPLIGHTS))
    print("ceiling: roof %.2f m2 | inside the fascia %.2f m2 | F3 closed ceiling %.2f m2 | beams %.1f m" % (ROOF_AREA, CEIL_INSIDE, CEIL_F3, BEAM_LEN))
    for c in CONCEPTS:
        cir = circuits(c)
        print("%s %s: " % (c, CONCEPTS[c]["name"]) + " | ".join("%s %.1f W%s (%s)" % (k, v[4], (" [%.1f in use]" % v[5]) if abs(v[4] - v[5]) > 0.05 else "", "230 V" if k == "L3" else "driver %d" % S.driver(v[4])) for k, v in cir.items()) + " | total %.1f W installed, %.1f W in use" % totals(c))
        print("   tones: " + tone_order(c))
    print("F2 pinholes (model x, z): " + "; ".join("%s (%.3f, %.3f) clear of a beam's axis %.2f" % (i, p[0], p[1], beam_clear(p)) for i, p in pinholes()))
    print("F3 grid (model x, z): " + "; ".join("%s (%.3f, %.3f) off the walls %.2f / %.2f" % ((i, p[0], p[1]) + off_walls(p)) for i, p in grid4()))
    if (HERE / "full2_spec.py").exists():                    # the second round (G1-G3) keeps its columns in data/concepts_full.csv
        import full2_spec
        print("wrote %s (with the columns G1-G3 of 3d/full2_spec.py)" % full2_spec.write_csv()[0])
