"""final_spec.py · Winter majlis · G1-final: the FINAL version of the concept G1 "Festoon" (15 Dec 2026).
The owner approved G1 as on page 22 of the PDF with ONE change: the floor colour.
  floor, coping, riser and skirting tile: light lead grey #B2B1AD (was #C9C6C0), the same 120 x 120 matte R10
  grout: #A5A4A0, 2 mm epoxy
Update of 16 Dec 2026 (no re-render): the wall paint one shade darker, #E3DFD8 (was #ECE9E3), MATTE; the renders keep #ECE9E3.
Everything else is exactly G1 (3d/full2_spec.py): structure #F4F2EE, opal panels, the festoon strings under the beams, the
wall string on its own dimmer, the star lanterns, the furniture, layout-2.

Run from the repo root:  python 3d/final_spec.py   → adds the column G1-final to data/concepts_full.csv (the columns F1-F3 and G1-G3 are
                                                      written by 3d/full_spec.py and 3d/full2_spec.py, unchanged) and writes
                                                      data/g1_final_materials.csv (the colour and material schedule).
Used by blender/build_final.py (the four renders) and read by studies/final.typ (the sheet "G1 FINAL") and studies/full2.typ (page 22 now
shows the final floor colour).
The MARKET NAMES in the schedule are the generic trade names to ask a supplier for: no brand and no product code is chosen here; each
colour is matched to its hex (or to a sample) by the supplier.
"""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import full2_spec as G                                      # the second round: G1 (reused unchanged)

F = G.F
KEY = "G1-final"
FLOOR_COL, FLOOR_NAME, FLOOR_WAS = "#B2B1AD", "light lead grey", G.CONCEPTS["G1"]["floor"][2]
GROUT_COL = "#A5A4A0"
WALL_COL, WALL_NAME, WALL_WAS = "#E3DFD8", "warm off-white, one shade darker than the renders", G.WALL[0]      # owner, 16 Dec 2026: matte; not re-rendered
BULB_HEX = "#FFC27B"                                        # the lit amber glass as the renders draw it (blender/build_full2.py: emission 1.0, 0.55, 0.20 linear)
_g1 = G.CONCEPTS["G1"]
CONCEPT = dict(_g1, name="Festoon · FINAL", sub="approved: G1 with the floor in light lead grey",
               floor=("light lead grey stone-look porcelain", _g1["floor"][1], FLOOR_COL, _g1["floor"][3], GROUT_COL))


def tone_order():
    t = sorted((("structure / ceiling", G.STRUCT[0]), ("walls", WALL_COL), ("floor", FLOOR_COL)), key=lambda kv: -G.lab_L(kv[1]))
    return " > ".join("%s L* %.0f" % (k, G.lab_L(v)) for k, v in t)


def add_columns():
    """data/concepts_full.csv: the column G1-final = the column G1 with the floor's cells changed"""
    path = ROOT / "data" / "concepts_full.csv"
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    cols = [c for c in rows[0].keys() if c not in (KEY, KEY + "_colour", "note")] + [KEY, KEY + "_colour", "note"]
    tile = "%s %d × %d" % (CONCEPT["floor"][0], round(CONCEPT["floor"][1][1] * 100), round(CONCEPT["floor"][1][0] * 100))
    change = {
        "NAME": ("%s (%s)" % (CONCEPT["name"], CONCEPT["sub"]), ""),
        "FL1": (tile, FLOOR_COL),
        "FL3": ("epoxy grout, 2 mm (the owner's colour)", GROUT_COL),
        "WA1": ("exterior acrylic, MATTE, %s (%s in the renders)" % (WALL_NAME, WALL_WAS), WALL_COL),
        "CO4": (tone_order(), ""),
    }
    for r in rows:
        r[KEY], r[KEY + "_colour"] = r["G1"], r["G1_colour"]
        if r["id"] in change:
            r[KEY], r[KEY + "_colour"] = change[r["id"]]
        elif r["id"] in ("FL4", "FL5", "FL6"):              # coping, riser, skirting: the same tile
            r[KEY + "_colour"] = FLOOR_COL
        elif r["id"] == "WA2":                              # the cornice: the wall paint
            r[KEY + "_colour"] = WALL_COL
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return path


# ---------- the colour and material schedule ----------
def materials():
    """(id, element, market name, finish / size, hex, quantity, unit, note)"""
    n_bulbs = G.N_BEAM_BULBS + G.N_WALL_BULBS
    fest = round(G.BEAM_FESTOON_M + G.WALL_FESTOON_M, 1)
    return [
        ("M1", "floor tile (the field)", "rectified porcelain stoneware tile (gres porcellanato), outdoor grade, stone / cement look, colour \"lead grey\"", "120 × 120, MATTE, anti-slip R10, straight joints", FLOOR_COL, F.FLOOR_FIELD, "m2",
         "to order with the coping, the riser and the skirting + 10 %%: %.1f m2 of ONE batch (one shade, one calibre)" % F.TILE_ORDER),
        ("M2", "coping along the three open edges", "bullnose (round-edge) step pieces cut from the SAME tile", "%.2f wide, the nose rounded" % F.COPING_W, FLOOR_COL, F.COPING_LEN, "m", "mitred at the two front corners; NO lights"),
        ("M3", "riser 0.30", "the SAME tile, cut to the riser", "0.30 high", FLOOR_COL, F.RISER_AREA, "m2", "the %d step lights removed, the holes filled, the same tile over" % F.STEPLIGHTS),
        ("M4", "skirting along both walls", "the SAME tile, cut", "%.2f high" % F.SKIRT_H, FLOOR_COL, F.SKIRT_LEN, "m", "sealed to the floor and to the wall"),
        ("M5", "grout", "two-part EPOXY tile grout (reaction-resin grout, class RG)", "2 mm joints", GROUT_COL, "", "", "the owner's colour; quantity by the tiler (joint 2 mm, tile 120 × 120)"),
        ("M6", "walls E-A and E-D, the cornice", "exterior acrylic emulsion paint on a smooth exterior skim (fibre-cement board build-up)", "MATTE, PLAIN: no relief, no pattern", WALL_COL, round(G.BOTH * (G.SOFFIT - G.SKIRT_H), 1), "m2",
         "+ the cornice %.2f × %.2f, %.2f m, the same paint; one shade darker than the renders (%s there)" % (G.CORNICE_H, G.CORN_D, G.BOTH, WALL_WAS)),
        ("M7", "all steel: posts, beams, brackets, fascia (roof frame and bars), half panels A-B / C-D", "exterior enamel paint for metal (alkyd or polyurethane), over the maker's primer", "satin, paint only", G.STRUCT[0], F.BEAM_LEN, "m of beams",
         "+ 4 posts, 4 brackets, the fascia and the two half panels: areas to measure on the next visit"),
        ("M8", "ceiling: roof panels", "OPAL (milky white) translucent polycarbonate roofing sheet, UV-protected, in the existing sheets' profile", "translucent: soft daylight; edges sealed", G.OPAL, F.ROOF_AREA, "m2",
         "replaces the yellow panels; the existing sheets' profile and thickness to measure on the next visit; the hex is the sheet's look (ASSUMED)"),
        ("M9", "lantern frames, plate and ring (the 3 star lanterns, kept)", "exterior enamel paint for metal, a natural light wood tone", "satin, paint only", G.ACCENT[0], 3, "pcs", "the accent; where it goes was ASSUMED in G1 (the owner gave the colour); the cords white"),
        ("M10", "festoon cable", "festoon belt (string-light cable), outdoor IP65, WHITE rubber, moulded E27 lamp holders every %.2f m, 230 V" % G.PITCH, "%d strings under the beams + 1 along the walls" % len(G.BEAM_STRINGS), G.STRUCT[0], fest, "m",
         "under the beams %.1f m + along the walls %.1f m; white ASSUMED in G1; a %.2f spacing may be made to order; the feed tails not counted" % (G.BEAM_FESTOON_M, G.WALL_FESTOON_M, G.PITCH)),
        ("M11", "festoon bulbs", "LED filament \"golf ball\" bulb G45, AMBER glass, E27, %.0f W, 2200 K, dimmable" % G.BULB_W, "dia 45 mm", BULB_HEX, n_bulbs, "pcs",
         "%d under the beams (L1) + %d along the walls (L2, own dimmer); + spares; the hex is the lit amber glass as drawn in the renders, not a paint colour" % (G.N_BEAM_BULBS, G.N_WALL_BULBS)),
        ("M12", "socket and switch plates", "IP44 flush plates with flip covers, ivory; S1: 3-gang trailing-edge dimmer plate", "0.086 × 0.086; S1 0.146 × 0.086", G.PLATE_COL, 6, "pcs", "P1–P5 + S1, as the plain-walls rows of data/walls.csv (P2 / P3 at 2.06 from E)"),
    ]


MAT_COLS = ["id", "element", "market_name", "finish_size", "hex", "quantity", "unit", "note"]


def write_csv():
    out = G.write_csv()[0]                                  # F1-F3 and G1-G3, then the column G1-final (3d/full2_spec.py calls add_columns)
    out2 = ROOT / "data" / "g1_final_materials.csv"
    with open(out2, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(MAT_COLS)
        for r in materials():
            w.writerow([("%.2f" % v) if isinstance(v, float) else v for v in r])
    return out, out2


if __name__ == "__main__":
    for o in write_csv():
        print("wrote %s" % o)
    print("G1-final: floor %s %s (was %s), grout %s | tones: %s" % (FLOOR_NAME, FLOOR_COL, FLOOR_WAS, GROUT_COL, tone_order()))
    print("lighting as G1: " + " | ".join("%s %.1f W" % (k, v[4]) for k, v in G.circuits("G1").items()) + " | total %.1f W" % G.totals("G1"))
