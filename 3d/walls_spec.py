"""walls_spec.py · Winter majlis · the THREE wall concepts (A round arch, B pointed arch, C full stone + wood) and the three PLAIN variants
(P1 cornice wash, P2 top + bottom glow, P3 scallops: the same plain wall, the lighting only): one source for the numbers.

Scope: the two walls E-A and E-D only (finishes, arches, stone relief, paint, cornice, skirting, wall lighting, sockets, switches, cabling).
The shell, layout-2, the trees and the existing renders are not touched.
Run from the repo root:  python 3d/walls_spec.py   → writes data/walls.csv (every element × concept, with quantities) and prints the circuits.
Used by blender/build_walls.py (geometry and lights) and read by studies/walls.typ (the execution drawings and the schedules).

Frames: 'along' = the distance from corner E along the wall's inner face (m); 'h' = the height above the DECK (m). (data/site_features.csv gives
the heights of the existing features above the PAVING: deck + 0.30.)
Common build-up in front of the existing wall (which stays; the crack and the damp base flagged "inspect the crack before works"):
base repair 0-0.30, galvanised stud frame 50 mm cavity at 0.40 centres, 12 mm exterior cement board, taped joints, full skim, all screws hidden;
all cavity edges closed and sealed (PU); cables in conduit INSIDE the cavity from the existing stubs at the top; cornice 0.15 × 0.12 with a
down-facing LED channel at its lip; skirting 0.15 travertine-beige porcelain; exterior acrylic paint, relief in pearl / satin, flat areas matte;
"stone relief" = exterior PU / GRC rock-relief panels (not gypsum), joints filled and textured over, then pearl paint.
Owner's update (12 Dec 2026): ALL wall colours LIGHT; the contrast comes from the relief, the pearl sheen and the grazing light.
"""
import csv
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
_rows = {r["item"]: r for r in csv.DictReader(open(ROOT / "data" / "measurements.csv", encoding="utf-8"))}
m = lambda k: float(_rows[k]["value_m"])
EA, ED, DECK_H, CEIL_H, POST = m("left_wall_length"), m("right_wall_length"), m("platform_height"), m("ceiling_height_platform"), 0.10
WALL_LEN = {"E-A": round(EA - POST / 2, 3), "E-D": round(ED - POST / 2, 3)}   # the new face runs from E to the post's near face (the post, 0.10 square, is centred on the wall's end)

# ---------- the common build-up ----------
CAVITY, BOARD, SKIM = 0.050, 0.012, 0.003
BUILDUP = round(CAVITY + BOARD + SKIM, 3)                 # the new wall face, proud of the old face
CORNICE_H, CORNICE_D = 0.15, 0.12                         # under the beams, full length, the LED channel at the front lip facing down
SKIRT_H, SKIRT_T = 0.15, 0.012
STUD_C = 0.40
FACE_H = CEIL_H                                           # the deck to the beams' underside

# ---------- the arches (A and B): one per wall, centred behind each sofa ----------
ARCH_C, ARCH_W, ARCH_TOP, BAND_W, BAND_PROUD, NICHE_BACK = 1.44, 1.50, 2.25, 0.10, 0.06, 0.02
ARCH_S0, ARCH_S1 = ARCH_C - ARCH_W / 2, ARCH_C + ARCH_W / 2                      # 0.69 -> 2.19 from E
ROUND = {"spring": ARCH_TOP - ARCH_W / 2, "R": ARCH_W / 2, "c": 0.0}             # the semicircle: springing 1.50, radius 0.75
_rise = 0.90                                                                      # the pointed arch: springing 1.35, the two arcs' centres 0.165 inside the opposite springing
_c = (_rise ** 2 - (ARCH_W / 2) ** 2) / ARCH_W
POINTED = {"spring": ARCH_TOP - _rise, "R": ARCH_W / 2 + _c, "c": _c}


def arch_outline(kind, off=0.0, n=40):
    """the arch edge in the wall plane, (along, h) from the left springing up over the top and down to the right springing;
    off > 0 = the outline moved outwards by off (the band's outer edge); the jambs run down to the skirting"""
    sp = ROUND if kind == "round" else POINTED
    s0, s1, R = ARCH_S0 - off, ARCH_S1 + off, sp["R"] + off
    pts = [(s0, SKIRT_H), (s0, sp["spring"])]
    if kind == "round":
        for i in range(1, n):
            t = math.pi * i / n
            pts.append((ARCH_C - R * math.cos(t), sp["spring"] + R * math.sin(t)))
    else:
        cl, cr = ARCH_C + sp["c"], ARCH_C - sp["c"]                               # the left arc's centre lies right of the middle, and vice versa
        a_top = math.atan2(ARCH_TOP - sp["spring"], sp["c"])                      # the apex angle seen from each centre
        for i in range(1, n // 2 + 1):
            t = math.pi - (math.pi - a_top) * i / (n // 2)                        # the left arc: from 180° at the left springing up to the apex
            pts.append((cl + R * math.cos(t), sp["spring"] + R * math.sin(t)))
        for i in range(1, n // 2 + 1):
            t = a_top - a_top * i / (n // 2)                                      # the right arc: from the apex down to 0° at the right springing
            pts.append((cr + R * math.cos(t), sp["spring"] + R * math.sin(t)))
    pts += [(s1, sp["spring"]), (s1, SKIRT_H)]
    return pts


def polyline_len(pts):
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def poly_area(pts):
    return abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))) / 2


ARCH_EDGE = {k: round(polyline_len(arch_outline(k)), 2) for k in ("round", "pointed")}     # the inner edge: skirting -> jamb -> arch -> jamb -> skirting
ARCH_AREA = {k: round(poly_area(arch_outline(k)), 2) for k in ("round", "pointed")}        # the relief inside one arch (above the skirting)
BAND_AREA = {k: round(poly_area(arch_outline(k, BAND_W)) - poly_area(arch_outline(k)), 2) for k in ("round", "pointed")}

# ---------- the lighting ----------
STRIP_W_PER_M = 9.6                                       # 24 V, 2700 K, CRI >= 90, IP65, 120 LED/m, in an aluminium channel with a frosted diffuser
DOWNLIGHT_W, SCONCE_W, LANTERN_W, STEPLIGHT_W = 3.0, 6.0, 4.0, 1.5   # the mini downlight 24°; the up/down sconce 2 × 3 W; the lanterns' LED filament bulbs; the step lights
CORNICE_STRIP = round(WALL_LEN["E-A"] + WALL_LEN["E-D"], 2)
# the step lights as drawn in the Blender scene: one every ~1.0 m on the deck's three open edges (the same rule as build_scene.py)
sys.path.insert(0, str(HERE))
try:
    import runpy, io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        _M = runpy.run_path(str(HERE / "build_model.py"), run_name="__blender__")
    _deck = _M["deck"]
    STEPLIGHTS = sum(max(1, int(math.hypot(_deck[i + 1][0] - _deck[i][0], _deck[i + 1][1] - _deck[i][1]) / 1.0)) for i in (1, 2, 3))
except Exception:
    STEPLIGHTS = 7

# ---------- the power points (all concepts), IP44 with flip covers, on the new wall face ----------
# P2 / P3 asked at 2.06 from E (the 0.05 gap between the sofa and the chair): in A and B that falls INSIDE the arch (clear 0.69-2.19, band to 2.29),
# so they move the minimum to 2.35 from E, just past the band's outer edge, still beside the chair (2.09-2.74). In C they stay at 2.06.
POINTS = [
    # id, wall, along, h, what, moved note
    ("P1", "E-A", round(EA - 0.30, 2), 0.40, "double socket + HDMI/data plate (TV)", ""),
    ("P2", "E-D", None, 0.30, "socket with USB-A + USB-C (charging, beside the chair)", ""),
    ("P3", "E-A", None, 0.30, "socket with USB-A + USB-C (charging, beside the chair)", ""),
    ("P4", "E-D", 0.20, 0.30, "single socket (speaker / floor lamp)", ""),
    ("P5", "E-D", 3.70, 0.40, "dedicated 16 A socket (heater), own circuit", "the bin (existing, loose) stands at 3.72 from E: move it"),
    ("S1", "E-D", 3.85, 1.20, "4-gang dimmer plate L1-L4 (trailing-edge for L3; 24 V PWM dimmers for L1, L2, L4)", ""),
]
P23_ALONG = {"A": 2.35, "B": 2.35, "C": 2.06}
P23_NOTE = {"A": "moved from 2.06 (inside the arch) to 2.35, past the band's outer edge 2.29", "B": "moved from 2.06 (inside the arch) to 2.35, past the band's outer edge 2.29", "C": "as asked: 2.06, in the gap line between the sofa and the chair"}

CONCEPTS = {
    "A": {"name": "round arch, calm", "arch": "round",
          "relief": ("crumpled stone relief (PU / GRC rock-relief panels)", "#E6D9C3 light sand, PEARL"),
          "field": ("smooth skim, matte", "#EFE8DC light warm off-white, matte"), "band": ("cement-board box 0.10 wide, 0.06 proud", "#EFE8DC light warm off-white, matte"),
          "wainscot": None, "wpc": None},
    "B": {"name": "pointed arch, Najdi / Islamic", "arch": "pointed",
          "relief": ("SOLID raised Islamic geometric relief, 8-point star pattern, 15-20 mm (GRC panels)", "#F3EEE5 warm white, PEARL"),
          "field": ("smooth skim above the wainscot, matte", "#ECE4D6 light beige, matte"), "band": ("cement-board box 0.10 wide, 0.06 proud", "#ECE4D6 light beige, matte"),
          "wainscot": ("travertine-look porcelain 60 × 120, matte, epoxy grout, 0 -> 1.10 (outside the arches)", "#E9DFCC LIGHT travertine / cream"), "wpc": None},
    "C": {"name": "full stone + wood, bold", "arch": None,
          "relief": ("full-height, full-length crumpled stone relief on wall E-A (PU / GRC panels), grazed from the cornice", "#EDE3D0 light champagne / ivory, PEARL"),
          "field": None, "band": None, "wainscot": None,
          "wpc": ("LIGHT oak / natural ash fluted WPC panels, full height on wall E-D, sealed edges, 0.16 wide, flutes 0.03 at 0.045", "#D9C3A0 light oak / ash, pale warm")},
}
SCONCES = [0.90, 2.10, 3.30]                              # concept C, wall E-D, at 1.80 high


def circuits(c):
    """the four dimmer circuits: strips (m), watts"""
    k = CONCEPTS[c]["arch"]
    L1 = {"strip_m": CORNICE_STRIP, "W": round(CORNICE_STRIP * STRIP_W_PER_M, 1), "what": "cornice wall-wash: one strip the full length of both walls (%.2f + %.2f)" % (WALL_LEN["E-A"], WALL_LEN["E-D"])}
    if c == "A":
        L2 = {"strip_m": round(2 * ARCH_EDGE["round"], 2), "W": round(2 * ARCH_EDGE["round"] * STRIP_W_PER_M + 2 * DOWNLIGHT_W, 1),
              "what": "arch halo: a strip behind each band's inner edge (%.2f per arch × 2) + one 3 W mini downlight (24°) at each apex" % ARCH_EDGE["round"]}
    elif c == "B":
        L2 = {"strip_m": round(2 * ARCH_EDGE["pointed"], 2), "W": round(2 * ARCH_EDGE["pointed"] * STRIP_W_PER_M, 1),
              "what": "arch grazing: a strip in a channel along each arch's inner edge (%.2f per arch × 2)" % ARCH_EDGE["pointed"]}
    else:
        L2 = {"strip_m": 0.0, "W": round(3 * SCONCE_W, 1), "what": "3 up/down wall sconces (2 × 3 W, IP54) on wall E-D at 1.80 high"}
    L3 = {"strip_m": 0.0, "W": round(3 * LANTERN_W, 1), "what": "the existing 3 star lanterns (LED filament bulbs 4 W, 230 V, trailing-edge dimmer)"}
    L4 = {"strip_m": 0.0, "W": round(STEPLIGHTS * STEPLIGHT_W, 1), "what": "the existing %d step lights (24 V, re-fed from the driver box)" % STEPLIGHTS}
    return {"L1": L1, "L2": L2, "L3": L3, "L4": L4}


def driver(W):
    """the 24 V driver size (W) for a circuit load (≥ 1.25 × the load)"""
    for d in (30, 60, 100, 150, 200):
        if W * 1.25 <= d:
            return d
    return 240


def rows(c):
    """data/walls.csv rows for concept c (the common build-up rows are repeated for A, B and C so that each concept is complete)"""
    C = CONCEPTS[c]
    L = WALL_LEN
    both = round(L["E-A"] + L["E-D"], 2)
    face = round(both * FACE_H, 1)
    R = []
    add = lambda *a: R.append(dict(zip(("id", "element", "wall", "material", "colour", "size", "along_from_E_m", "height_above_deck_m", "light_spec", "qty", "unit", "note"), (*a,))))
    # the build-up
    add("W0", "existing wall: inspect the crack (CRACK1) and the damp base before works", "both", "existing blockwork / plaster", "", "", "", "", "", 1, "item", "the wall stays; the crack and the damp band stay behind the new face")
    add("W1", "base repair: remove the flaking plaster 0-0.30, waterproofing slurry on the wall base", "both", "cementitious waterproofing slurry, 2 coats", "", "0.30 high", "0 to %.2f" % both, "0 - 0.30", "", round(both * 0.30, 1), "m2", "")
    add("W2", "galvanised steel stud frame fixed to the wall, 50 mm cavity", "both", "galvanised C-studs 50 mm at 0.40 centres, top and bottom tracks", "", "cavity %.0f mm" % (CAVITY * 1000), "", "", "", face, "m2", "%d studs" % (int(both / STUD_C) + 2))
    add("W3", "12 mm exterior cement board, joints taped (alkali-resistant mesh), full skim", "both", "fibre-cement board 12 mm, exterior grade; polymer skim 3 mm", "", "new face %.3f proud of the old" % BUILDUP, "", "", "", face, "m2", "screws countersunk and filled: none visible")
    add("W4", "cavity closed and sealed on every edge: top under the cornice, bottom on the skirting, both ends at the posts", "both", "exterior PU sealant on backing rod", "", "", "", "", "", round(2 * both + 4 * FACE_H, 1), "m", "no open gap anywhere (geckos / insects)")
    add("W5", "cables in conduit INSIDE the cavity, fed from the existing stubs WIRE-L (0.30 from E on E-A) and WIRE-R (2.00 from E on E-D) at the top", "both", "20 mm PVC conduit, flush boxes", "", "", "", "", "", round(2 * both + 6, 0), "m", "no chasing of the old cracked wall")
    add("W6", "cornice under the beams, full length, with a recessed aluminium LED channel facing DOWN at its front lip (wall-wash)", "both", "cement-board box; aluminium channel + frosted diffuser", C["field"][1] if C["field"] else "#EFE8DC light warm off-white, matte", "%.2f high × %.2f deep" % (CORNICE_H, CORNICE_D), "0 to %.2f" % both, "%.2f - %.2f" % (FACE_H - CORNICE_H, FACE_H), "L1 strip %.2f m" % CORNICE_STRIP, both, "m", "")
    add("W7", "skirting, sealed joint to the deck", "both", "light cream travertine-look porcelain, matte, 12 mm", "#E9DFCC light cream travertine", "%.2f high" % SKIRT_H, "0 to %.2f" % both, "0 - %.2f" % SKIRT_H, "", both, "m", "exterior PU sealant at the deck")
    add("W8", "driver box: ONE sealed, accessible box inside the cornice near D, with an access hatch", "E-D", "IP65 box with the 24 V drivers and the PWM dimmer receivers", "", "0.40 × 0.12 × 0.13 (hatch 0.40 on the cornice's underside)", "%.2f to %.2f" % (L["E-D"] - 0.55, L["E-D"] - 0.15), "%.2f - %.2f" % (FACE_H - CORNICE_H, FACE_H), "drivers: see the circuits", 1, "pc", "")
    # the finishes
    if C["arch"]:
        k = C["arch"]
        sp = ROUND if k == "round" else POINTED
        add("F1", "arch band (%s top)" % ("semicircular" if k == "round" else "pointed"), "both", C["band"][0], C["band"][1], "clear %.2f wide (%.2f -> %.2f), top %.2f, springing %.2f; band %.2f wide, %.2f proud" % (ARCH_W, ARCH_S0, ARCH_S1, ARCH_TOP, sp["spring"], BAND_W, BAND_PROUD), "%.2f (centre) on each wall" % ARCH_C, "%.2f - %.2f" % (SKIRT_H, ARCH_TOP + BAND_W), "", 2, "pcs", "one per wall, centred behind each sofa")
        add("F2", "relief inside the arch, set back %.2f behind the wall face (a shallow niche)" % NICHE_BACK, "both", C["relief"][0], C["relief"][1], "%.2f m2 per arch" % ARCH_AREA[k], "%.2f -> %.2f" % (ARCH_S0, ARCH_S1), "%.2f - %.2f" % (SKIRT_H, ARCH_TOP), "", round(2 * ARCH_AREA[k], 2), "m2", "panel joints filled and textured over: no panel lines; exterior pearl / satin acrylic")
        field_area = round(face - 2 * (ARCH_AREA[k] + BAND_AREA[k]) - both * (CORNICE_H + SKIRT_H), 1)
        if C["wainscot"]:
            wains = round(both * (1.10 - SKIRT_H) - 2 * (1.10 - SKIRT_H) * (ARCH_W + 2 * BAND_W), 2)
            add("F3", "wainscot 0 -> 1.10 outside the arches", "both", C["wainscot"][0], C["wainscot"][1], "60 × 120 tiles, matte", "outside %.2f -> %.2f" % (ARCH_S0 - BAND_W, ARCH_S1 + BAND_W), "%.2f - 1.10" % SKIRT_H, "", wains, "m2", "epoxy grout; a sealed joint to the skirting")
            add("F4", "wall field above the wainscot and outside the arches", "both", C["field"][0], C["field"][1], "", "", "1.10 - %.2f" % (FACE_H - CORNICE_H), "", round(field_area - wains, 1), "m2", "exterior acrylic, matte")
        else:
            add("F3", "wall field outside the arches", "both", C["field"][0], C["field"][1], "", "", "%.2f - %.2f" % (SKIRT_H, FACE_H - CORNICE_H), "", field_area, "m2", "exterior acrylic, matte")
    else:
        hA = FACE_H - CORNICE_H - SKIRT_H
        add("F1", "full-height, full-length stone relief on wall E-A", "E-A", C["relief"][0], C["relief"][1], "%.2f × %.2f" % (L["E-A"], hA), "0 -> %.2f" % L["E-A"], "%.2f - %.2f" % (SKIRT_H, FACE_H - CORNICE_H), "grazed by L1 from the cornice", round(L["E-A"] * hA, 1), "m2", "joints filled and textured over; exterior pearl / satin acrylic")
        add("F2", "LIGHT oak / natural ash fluted WPC panels, full height on wall E-D", "E-D", C["wpc"][0], C["wpc"][1], "%.2f × %.2f; panels 0.16 wide" % (L["E-D"], hA), "0 -> %.2f" % L["E-D"], "%.2f - %.2f" % (SKIRT_H, FACE_H - CORNICE_H), "", round(L["E-D"] * hA, 1), "m2", "%d panels; all edges sealed (closed profiles, no open backs)" % int(math.ceil(L["E-D"] / 0.16)))
    # the lights
    cir = circuits(c)
    add("L1", "cornice wall-wash strip, facing down at the cornice lip", "both", "LED strip 24 V 2700 K CRI>=90 IP65, 9.6 W/m, aluminium channel, frosted diffuser", "", "%.2f m" % cir["L1"]["strip_m"], "0 to %.2f" % both, "%.2f (the cornice lip)" % (FACE_H - CORNICE_H), "%.1f W; driver %d W; dimmer D1" % (cir["L1"]["W"], driver(cir["L1"]["W"])), cir["L1"]["strip_m"], "m", cir["L1"]["what"])
    if c == "A":
        add("L2a", "arch halo strip in a hidden channel behind the band's inner edge, facing the relief", "both", "LED strip 24 V 2700 K CRI>=90 IP65, 9.6 W/m, channel + diffuser", "", "%.2f m per arch" % ARCH_EDGE["round"], "along the arch edge %.2f -> %.2f" % (ARCH_S0, ARCH_S1), "%.2f - %.2f" % (SKIRT_H, ARCH_TOP), "%.1f W" % (2 * ARCH_EDGE["round"] * STRIP_W_PER_M), cir["L2"]["strip_m"], "m", "dimmer D2")
        add("L2b", "mini downlight at the arch apex, shining down the relief", "both", "LED mini spot 3 W 24 V 2700 K, 24°, IP65, recessed in the band", "", "dia 0.035", "%.2f" % ARCH_C, "%.2f" % (ARCH_TOP - 0.03), "%.0f W each" % DOWNLIGHT_W, 2, "pcs", "dimmer D2 (with L2a)")
    elif c == "B":
        add("L2", "arch grazing strip in a channel along the arch's inner edge", "both", "LED strip 24 V 2700 K CRI>=90 IP65, 9.6 W/m, channel + diffuser", "", "%.2f m per arch" % ARCH_EDGE["pointed"], "along the arch edge %.2f -> %.2f" % (ARCH_S0, ARCH_S1), "%.2f - %.2f" % (SKIRT_H, ARCH_TOP), "%.1f W; driver %d W; dimmer D2" % (cir["L2"]["W"], driver(cir["L2"]["W"])), cir["L2"]["strip_m"], "m", "")
    else:
        add("L2", "up/down wall sconces", "E-D", "LED up/down sconce 2 × 3 W 2700 K, IP54, 24 V, light bronze / white finish", "", "dia 0.10, 0.20 high", "%.2f / %.2f / %.2f" % tuple(SCONCES), "1.80", "%.1f W; driver %d W; dimmer D2" % (cir["L2"]["W"], driver(cir["L2"]["W"])), 3, "pcs", "")
    add("L3", "the existing 3 star lanterns (LIGHT1) on their own dimmer", "ceiling", "LED filament bulbs 4 W 2700 K, 230 V", "", "", "", "", "%.1f W; trailing-edge dimmer D3" % cir["L3"]["W"], 3, "pcs", "existing; re-wired to S1")
    add("L4", "the existing step lights on their own dimmer", "deck riser", "LED 1.5 W 24 V 2700 K, IP65", "", "", "", "", "%.1f W; driver %d W; dimmer D4" % (cir["L4"]["W"], driver(cir["L4"]["W"])), STEPLIGHTS, "pcs", "existing; re-fed from the driver box")
    # the power
    add("E0", "remove the existing high socket SKT1 (wall E-D, 1.20 from E, 2.12 above the deck)", "E-D", "", "", "", "1.20", "2.12", "", 1, "item", "its feed re-used in the cavity")
    for pid, wall, along, h, what, note in POINTS:
        if pid in ("P2", "P3"):
            along, note = P23_ALONG[c], P23_NOTE[c]
        add(pid, what, wall, "IP44 flush plate with flip cover, ivory" if pid != "S1" else "4-gang dimmer plate, ivory", "", "0.086 × 0.086" if pid != "S1" else "0.146 × 0.086", "%.2f" % along, "%.2f" % h, "", 1, "pc", note)
    add("E1", "circuits: lighting (L1-L4) / sockets (P1-P4) / heater (P5, 16 A) each on its own MCB, all on a 30 mA RCD", "both", "", "", "", "", "", "", 1, "item", "the lighting circuit feeds the driver box and S1")
    for r in R:
        r["concept"] = c
    return R


# ---------- the PLAIN walls (13 Dec 2026): P1, P2, P3 · the same plain wall three times, differing ONLY in the lighting ----------
# Walls E-A and E-D completely plain: no stone relief, no pattern, no arch, no fluted wood. The same build-up as A / B / C; smooth exterior
# plaster in warm light off-white, matte with a very soft sheen (satin), no texture; the same skirting and cornice; the sockets as above with
# P2 / P3 back at 2.06 from E (no arch in the way). All light 2700 K, CRI >= 90, IP65, warm only.
PLAIN = {
    "P1": "cornice wash only",
    "P2": "top + bottom glow",
    "P3": "scallops",
}
PLAIN_COL = "#EFE8DC"                                       # warm light off-white, satin
PLAIN_P23 = 2.06
WASH_DIM_P2 = 0.60                                          # P2: the cornice wash set to 60 % on its dimmer
FLOAT_GAP = 0.02                                            # P2: the skirting stands 0.02 off the wall face, the LED strip behind its top edge washing UP
GLOW_W_PER_M = 4.8                                          # P2: the skirting strip, 24 V, 60 LED/m (ASSUMED: half the cornice strip's output for a base glow)
GRAZER_PITCH, GRAZER_OFF, GRAZER_BEAM = 0.70, 0.15, 24      # P3: recessed wall-grazer downlights in the cornice soffit: every 0.70 m, 0.15 from the wall face, 24 deg
GRAZER_W = DOWNLIGHT_W                                      # the same 3 W mini downlight as concept A's
GRAZER_DIA = 0.035
CORNICE_D_P3 = 0.20                                         # P3 ONLY: a downlight 0.15 from the face does not fit a 0.12 cornice (0.15 + 0.0175 + an edge): 0.20 deep
CORNER_W, CORNER_BEAM, CORNER_DIA = 6.0, 40, 0.06           # P3: ONE wider, soft downlight in the corner E above the corner chair (the tall soft scallop)
WALL_ANGLE_E = 109.0                                        # the angle between the two walls at E (README: ~109 deg)
CORNER_ALONG = round(GRAZER_OFF / math.tan(math.radians(WALL_ANGLE_E / 2)), 2)   # on the bisector, 0.15 from BOTH faces: this far from E along either wall


def grazers(W):
    """P3: the grazers' positions along wall W (m from E): the first one pitch from E, then every pitch, none nearer the post than half a pitch"""
    out, s = [], GRAZER_PITCH
    while s <= WALL_LEN[W] - GRAZER_PITCH / 2 + 1e-9:
        out.append(round(s, 2))
        s += GRAZER_PITCH
    return out


N_GRAZERS = len(grazers("E-A")) + len(grazers("E-D"))
HATCH = {"P1": (0.55, 0.15), "P2": (0.55, 0.15), "P3": (0.50, 0.10)}   # the driver box's hatch: from the post D back (P3: 0.05 nearer D, clear of the grazer at 3.50)


def plain_circuits(v):
    """the dimmer circuits of a plain variant: strips (m), watts (installed)"""
    L3 = {"strip_m": 0.0, "W": round(3 * LANTERN_W, 1), "what": "the existing 3 star lanterns (LED filament bulbs 4 W, 230 V, trailing-edge dimmer)"}
    L4 = {"strip_m": 0.0, "W": round(STEPLIGHTS * STEPLIGHT_W, 1), "what": "the existing %d step lights (24 V, re-fed from the driver box)" % STEPLIGHTS}
    wash = {"strip_m": CORNICE_STRIP, "W": round(CORNICE_STRIP * STRIP_W_PER_M, 1), "what": "cornice wall-wash: one strip the full length of both walls (%.2f + %.2f)" % (WALL_LEN["E-A"], WALL_LEN["E-D"])}
    if v == "P1":
        return {"L1": wash, "L3": L3, "L4": L4}
    if v == "P2":
        wash = dict(wash, what=wash["what"] + "; set to %d %% (%.1f W)" % (WASH_DIM_P2 * 100, wash["W"] * WASH_DIM_P2))
        glow = {"strip_m": CORNICE_STRIP, "W": round(CORNICE_STRIP * GLOW_W_PER_M, 1), "what": "floating-skirting glow: one strip behind the skirting's top edge, facing UP, the full length of both walls"}
        return {"L1": wash, "L2": glow, "L3": L3, "L4": L4}
    graz = {"strip_m": 0.0, "W": round(N_GRAZERS * GRAZER_W, 1), "what": "%d recessed wall-grazer downlights (3 W, %d deg) in the cornice soffit: %d on E-A + %d on E-D" % (N_GRAZERS, GRAZER_BEAM, len(grazers("E-A")), len(grazers("E-D")))}
    corner = {"strip_m": 0.0, "W": CORNER_W, "what": "one soft downlight (6 W, %d deg) in the cornice at the corner E, above the corner chair" % CORNER_BEAM}
    return {"L1": graz, "L2": corner, "L3": L3, "L4": L4}


def plain_rows(v):
    """data/walls.csv rows for the plain variant v (the build-up rows repeated so that each variant is complete)"""
    L = WALL_LEN
    both = round(L["E-A"] + L["E-D"], 2)
    face = round(both * FACE_H, 1)
    cd = CORNICE_D_P3 if v == "P3" else CORNICE_D
    col = "%s warm light off-white, satin (matte with a very soft sheen)" % PLAIN_COL
    R = []
    add = lambda *a: R.append(dict(zip(("id", "element", "wall", "material", "colour", "size", "along_from_E_m", "height_above_deck_m", "light_spec", "qty", "unit", "note"), (*a,))))
    add("W0", "existing wall: inspect the crack (CRACK1) and the damp base before works", "both", "existing blockwork / plaster", "", "", "", "", "", 1, "item", "the wall stays; the crack and the damp band stay behind the new face")
    add("W1", "base repair: remove the flaking plaster 0-0.30, waterproofing slurry on the wall base", "both", "cementitious waterproofing slurry, 2 coats", "", "0.30 high", "0 to %.2f" % both, "0 - 0.30", "", round(both * 0.30, 1), "m2", "")
    add("W2", "galvanised steel stud frame fixed to the wall, 50 mm cavity", "both", "galvanised C-studs 50 mm at 0.40 centres, top and bottom tracks", "", "cavity %.0f mm" % (CAVITY * 1000), "", "", "", face, "m2", "%d studs" % (int(both / STUD_C) + 2))
    add("W3", "12 mm exterior cement board, joints taped (alkali-resistant mesh), full skim", "both", "fibre-cement board 12 mm, exterior grade; polymer skim 3 mm", "", "new face %.3f proud of the old" % BUILDUP, "", "", "", face, "m2", "screws countersunk and filled: none visible")
    add("W4", "cavity closed and sealed on every edge: top under the cornice, bottom on the skirting, both ends at the posts", "both", "exterior PU sealant on backing rod", "", "", "", "", "", round(2 * both + 4 * FACE_H, 1), "m", "no open gap anywhere (geckos / insects)")
    add("W5", "cables in conduit INSIDE the cavity, fed from the existing stubs WIRE-L (0.30 from E on E-A) and WIRE-R (2.00 from E on E-D) at the top", "both", "20 mm PVC conduit, flush boxes", "", "", "", "", "", round(2 * both + 6, 0), "m", "no chasing of the old cracked wall")
    if v == "P3":
        add("W6", "cornice under the beams, full length, NO strip: the grazer downlights recessed in its soffit", "both", "cement-board box; sealed cut-outs for the downlights", col, "%.2f high × %.2f deep" % (CORNICE_H, cd), "0 to %.2f" % both, "%.2f - %.2f" % (FACE_H - CORNICE_H, FACE_H), "L1 %d grazers + L2 the corner downlight" % N_GRAZERS, both, "m", "0.20 deep in P3 only (0.12 in P1 / P2): a downlight 0.15 from the face needs it")
    else:
        add("W6", "cornice under the beams, full length, with a recessed aluminium LED channel facing DOWN at its front lip (wall-wash)", "both", "cement-board box; aluminium channel + frosted diffuser", col, "%.2f high × %.2f deep" % (CORNICE_H, cd), "0 to %.2f" % both, "%.2f - %.2f" % (FACE_H - CORNICE_H, FACE_H), "L1 strip %.2f m" % CORNICE_STRIP, both, "m", "the same as concepts A / B / C")
    if v == "P2":
        add("W7", "FLOATING skirting: stands %.2f off the wall face on a continuous aluminium carrier; sealed joint to the deck" % FLOAT_GAP, "both", "light cream travertine-look porcelain, matte, 12 mm, on an aluminium carrier profile", "#E9DFCC light cream travertine", "%.2f high, %.2f off the face" % (SKIRT_H, FLOAT_GAP), "0 to %.2f" % both, "0 - %.2f" % SKIRT_H, "L2 strip behind the top edge", both, "m", "exterior PU sealant at the deck")
        add("W9", "the skirting's slot closed: an opal diffuser flush in the top lip, sealed both sides; end caps at the posts A and D, the corner E mitred and sealed", "both", "opal polycarbonate diffuser %.0f mm; aluminium end caps; clear exterior silicone / PU" % (FLOAT_GAP * 1000), "", "slot %.2f wide" % FLOAT_GAP, "0 to %.2f" % both, "%.2f (the skirting's top)" % SKIRT_H, "", both, "m", "no gap left open (geckos / insects); the diffuser lifts out for the strip")
    else:
        add("W7", "skirting, sealed joint to the deck", "both", "light cream travertine-look porcelain, matte, 12 mm", "#E9DFCC light cream travertine", "%.2f high" % SKIRT_H, "0 to %.2f" % both, "0 - %.2f" % SKIRT_H, "", both, "m", "exterior PU sealant at the deck")
    h0, h1 = HATCH[v]
    add("W8", "driver box: ONE sealed, accessible box inside the cornice near D, with an access hatch", "E-D", "IP65 box with the 24 V drivers and the PWM dimmer receivers", "", "0.40 × 0.12 × 0.13 (hatch 0.40 on the cornice's underside)", "%.2f to %.2f" % (L["E-D"] - h0, L["E-D"] - h1), "%.2f - %.2f" % (FACE_H - CORNICE_H, FACE_H), "drivers: see the circuits", 1, "pc", "0.05 nearer D than in P1 / P2: clear of the grazer at 3.50" if v == "P3" else "")
    add("F1", "PLAIN wall field, both walls: no relief, no pattern, no arch, no wood", "both", "smooth exterior plaster (the skim), exterior acrylic, no texture", col, "", "0 to %.2f" % both, "%.2f - %.2f" % (SKIRT_H, FACE_H - CORNICE_H), "", round(both * (FACE_H - CORNICE_H - SKIRT_H), 1), "m2", "a smooth plain wall under grazing light shows every wave: level 5 skim, checked with a raking lamp before paint")
    cir = plain_circuits(v)
    if v in ("P1", "P2"):
        w = cir["L1"]
        add("L1", "cornice wall-wash strip, facing down at the cornice lip", "both", "LED strip 24 V 2700 K CRI>=90 IP65, 9.6 W/m, aluminium channel, frosted diffuser", "", "%.2f m" % w["strip_m"], "0 to %.2f" % both, "%.2f (the cornice lip)" % (FACE_H - CORNICE_H),
            "%.1f W; driver %d W; dimmer D1%s" % (w["W"], driver(w["W"]), " at %d %% = %.1f W" % (WASH_DIM_P2 * 100, w["W"] * WASH_DIM_P2) if v == "P2" else ""), w["strip_m"], "m", w["what"])
    if v == "P2":
        w = cir["L2"]
        add("L2", "floating-skirting glow strip behind the skirting's top edge, facing UP the wall base", "both", "LED strip 24 V 2700 K CRI>=90 IP65, %.1f W/m, in the carrier's channel under the opal diffuser" % GLOW_W_PER_M, "", "%.2f m" % w["strip_m"], "0 to %.2f" % both, "%.2f (behind the skirting's top edge)" % SKIRT_H, "%.1f W; driver %d W; dimmer D2" % (w["W"], driver(w["W"])), w["strip_m"], "m", w["what"])
    if v == "P3":
        w = cir["L1"]
        add("L1", "recessed wall-grazer downlights in the cornice soffit, %.2f from the wall face, every %.2f m" % (GRAZER_OFF, GRAZER_PITCH), "both", "LED mini downlight 3 W 24 V 2700 K CRI>=90, %d°, IP65, recessed, dia %.3f" % (GRAZER_BEAM, GRAZER_DIA), "", "dia %.3f" % GRAZER_DIA,
            "E-A: %s; E-D: %s" % (" / ".join("%.2f" % s for s in grazers("E-A")), " / ".join("%.2f" % s for s in grazers("E-D"))), "%.2f (the cornice soffit)" % (FACE_H - CORNICE_H), "%.1f W; driver %d W; dimmer D1" % (w["W"], driver(w["W"])), N_GRAZERS, "pcs", w["what"])
        w = cir["L2"]
        add("L2", "corner downlight: ONE tall soft scallop centred in the corner E above the corner chair", "corner E", "LED downlight 6 W 24 V 2700 K CRI>=90, %d°, soft-edge lens, IP65, recessed, dia %.2f" % (CORNER_BEAM, CORNER_DIA), "", "dia %.2f" % CORNER_DIA,
            "%.2f (on the bisector, %.2f from both faces)" % (CORNER_ALONG, GRAZER_OFF), "%.2f (the cornice soffit)" % (FACE_H - CORNICE_H), "%.1f W; driver %d W; dimmer D2" % (w["W"], driver(w["W"])), 1, "pc", w["what"])
    add("L3", "the existing 3 star lanterns (LIGHT1) on their own dimmer", "ceiling", "LED filament bulbs 4 W 2700 K, 230 V", "", "", "", "", "%.1f W; trailing-edge dimmer D3" % cir["L3"]["W"], 3, "pcs", "existing; re-wired to S1")
    add("L4", "the existing step lights on their own dimmer", "deck riser", "LED 1.5 W 24 V 2700 K, IP65", "", "", "", "", "%.1f W; driver %d W; dimmer D4" % (cir["L4"]["W"], driver(cir["L4"]["W"])), STEPLIGHTS, "pcs", "existing; re-fed from the driver box")
    add("E0", "remove the existing high socket SKT1 (wall E-D, 1.20 from E, 2.12 above the deck)", "E-D", "", "", "", "1.20", "2.12", "", 1, "item", "its feed re-used in the cavity")
    gang = "3-gang dimmer plate L1, L3, L4 (trailing-edge for L3; 24 V PWM dimmers for L1, L4)" if v == "P1" else "4-gang dimmer plate L1-L4 (trailing-edge for L3; 24 V PWM dimmers for L1, L2, L4)"
    for pid, wall, along, h, what, note in POINTS:
        if pid in ("P2", "P3"):
            along, note = PLAIN_P23, "back at 2.06 (no arch), in the gap line between the sofa and the chair"
        if pid == "S1":
            what = gang
        add(pid, what, wall, "IP44 flush plate with flip cover, ivory" if pid != "S1" else "%s dimmer plate, ivory" % gang.split()[0], "", "0.086 × 0.086" if pid != "S1" else "0.146 × 0.086", "%.2f" % along, "%.2f" % h, "", 1, "pc", note)
    add("E1", "circuits: lighting (%s) / sockets (P1-P4) / heater (P5, 16 A) each on its own MCB, all on a 30 mA RCD" % ", ".join(cir), "both", "", "", "", "", "", "", 1, "item", "the lighting circuit feeds the driver box and S1")
    for r in R:
        r["concept"] = v
    return R


def write_csv():
    out = ROOT / "data" / "walls.csv"
    cols = ["concept", "id", "element", "wall", "material", "colour", "size", "along_from_E_m", "height_above_deck_m", "light_spec", "qty", "unit", "note"]
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for c in "ABC":
            for r in rows(c):
                w.writerow(r)
        for v in PLAIN:
            for r in plain_rows(v):
                w.writerow(r)
    return out


if __name__ == "__main__":
    out = write_csv()
    print("wrote %s" % out)
    print("walls to the posts: E-A %.2f, E-D %.2f; the new face %.3f proud; arch edge round %.2f / pointed %.2f m; relief per arch %.2f / %.2f m2" % (WALL_LEN["E-A"], WALL_LEN["E-D"], BUILDUP, ARCH_EDGE["round"], ARCH_EDGE["pointed"], ARCH_AREA["round"], ARCH_AREA["pointed"]))
    for c in "ABC":
        cir = circuits(c)
        print("concept %s: " % c + " | ".join("%s %.2f m %.1f W (driver %s)" % (k, v["strip_m"], v["W"], driver(v["W"]) if k != "L3" else "230 V") for k, v in cir.items()))
    for p in PLAIN:
        cir = plain_circuits(p)
        print("plain %s (%s): " % (p, PLAIN[p]) + " | ".join("%s %.2f m %.1f W (driver %s)" % (k, v["strip_m"], v["W"], driver(v["W"]) if k != "L3" else "230 V") for k, v in cir.items()) + " | total %.1f W" % sum(v["W"] for v in cir.values()))
    print("P3: %d grazers (E-A %s; E-D %s) + 1 corner downlight %.2f from E on the bisector" % (N_GRAZERS, grazers("E-A"), grazers("E-D"), CORNER_ALONG))
