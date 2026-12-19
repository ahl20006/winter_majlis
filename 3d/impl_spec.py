"""impl_spec.py · Winter majlis · the PURCHASE LIST and the ELECTRICAL SCHEDULE of the approved design G1-final for the contractor
(16-19 Dec 2026).

Run from the repo root:  python 3d/impl_spec.py   → writes data/G1_purchase_list.csv (one row per item to buy: the Arabic name to ask for
                                                     in the Saudi market, the English name, the specification, the colour, the net quantity,
                                                     the waste, the quantity to buy, the unit, the pack, the notes, 'site' = 1 where a site
                                                     measurement is needed), output/G1_purchase_list.xlsx (the same + empty unit price and
                                                     total columns with a SUM), data/G1_electrical.csv (the sub-board, the circuits, every
                                                     point with its place, height and IP rating) and data/g1_final_impl.csv (the numbers the
                                                     drawings of studies/implementation.typ quote).
Read by studies/implementation.typ → output/G1_final_implementation.pdf (Arabic, A4).

Every quantity is computed from the model (3d/build_model.py), the wall build-up (3d/walls_spec.py), the floor (3d/full_spec.py), the
festoon (3d/full2_spec.py) and the final colours (3d/final_spec.py). No brand and no product code is chosen.
WASTE (the owner's rules): tiles 10 %, paint 10 %, boards 10 %, cable 15 %, bulbs + 10 spares; everything else cut, mixed or laid on site
10 % (ASSUMED), 0 % on the counted fittings. Every quantity is rounded UP to a sellable pack (stated in the 'pack' column).
THE OWNER'S RULES (the brief of 19 Dec 2026) make ALL the outdoor lighting 24 V: the festoon strings (L1, L2), the lanterns' bulbs (L3) and
the deck light line (L4) are fed from 24 V drivers in the sub-board's enclosure; S1 dims the drivers of L1-L3 (trailing-edge dimmable
drivers); L4 is on an astronomical timer. The lighting's look (G1-final) is unchanged.
NEW with the brief of 19 Dec 2026 (the owner's problems): the wall flashing in a reglet, the gutter on the front edge falling to B with a
downpipe down post B to tree 1's planter, the opal panels' sealing washers and closures, the fascia downlights removed and their holes closed,
weep holes, the deck light line (24 V neon-flex under the coping's nose) instead of the step lights, the outdoor sub-board.
ASSUMED rates (to confirm from each product's data sheet): tile adhesive 7 kg/m2 (120 x 120, both faces buttered), epoxy grout by the
joint's volume with a 10 mm tile and 1.6 kg/l, slurry 3 kg/m2 for 2 coats, skim 1.6 kg/m2 per mm, PU sealant a joint 8 x 6 mm, paints
10 m2 per litre per coat, neon-flex 10 W/m, 6 sealing screws per m2 of roof sheet. The steel's sections are those of the model (ASSUMED
there: posts 0.10 square, roof frame and beams 0.12 deep, beams 0.05 wide): the paint area is to be confirmed on site; the four
ornamental brackets are not in it.
The cables' lengths are routes INSIDE the majlis (from the sub-board along the top of the cavity, a vertical drop to each point); the feed
from the house's distribution board is NOT included (to measure). Breaker and cable sizes are proposals for the licensed electrician (SBC 401).
"""
import csv
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import final_spec as FN                                     # G1-final: the colours

G = FN.G
F, S, M = G.F, G.F.S, G.F.M
area, norm, sub = F.area, F.norm, F.sub
perimeter = G.perimeter
up = lambda v, step: round(math.ceil(v / step - 1e-9) * step, 3)          # rounded up to the step

# ---------- the floor ----------
TILE = FN.CONCEPT["floor"][1]                               # (1.20, 1.20)
TILE_A = TILE[0] * TILE[1]
SKIRT_AREA = round(F.SKIRT_LEN * F.SKIRT_H, 2)
TILED = round(F.FLOOR_FIELD + F.COPING_AREA + F.RISER_AREA + SKIRT_AREA, 2)        # everything the tile covers
W_TILE, W_PAINT, W_BOARD, W_CABLE, W_OTHER, SPARE_BULBS = 10, 10, 10, 15, 10, 10   # the owner's rules; W_OTHER ASSUMED


def clip_rect(poly, x0, x1, z0, z1):
    """the part of a polygon inside an axis-parallel rectangle (Sutherland-Hodgman)"""
    def cut(ps, inside, cross):
        out = []
        for i in range(len(ps)):
            a, b = ps[i], ps[(i + 1) % len(ps)]
            if inside(a):
                out.append(a)
            if inside(a) != inside(b):
                out.append(cross(a, b))
        return out
    atx = lambda x: lambda a, b: (x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))
    atz = lambda z: lambda a, b: (a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]), z)
    ps = list(poly)
    for inside, cross in ((lambda p: p[0] >= x0, atx(x0)), (lambda p: p[0] <= x1, atx(x1)), (lambda p: p[1] >= z0, atz(z0)), (lambda p: p[1] <= z1, atz(z1))):
        if len(ps) < 3:
            return []
        ps = cut(ps, inside, cross)
    return ps


def setout():
    """the tiles the set-out touches in the field: (whole tiles, cut tiles); joints at the axis of B-C +- 0.60, rows from the coping's inner edge back to E"""
    full = cut = 0
    for r in range(0, 6):
        z1 = F.Z_ROW0 - r * TILE[1]
        for k in range(-6, 7):
            x0 = F.X_JOINT0 + k * TILE[0]
            ps = clip_rect(F.field_poly, x0, x0 + TILE[0], z1 - TILE[1], z1)
            a = area(ps) if len(ps) >= 3 else 0.0
            if a > TILE_A - 1e-6:
                full += 1
            elif a > 1e-4:
                cut += 1
    return full, cut


SET_FULL, SET_CUT = setout()
EDGE_TILES = math.ceil(F.COPING_LEN / (TILE[0] * int(TILE[1] / F.COPING_W + 1e-9)) + F.COPING_LEN / (TILE[0] * int(TILE[1] / F.DECK_H + 1e-9)) + F.SKIRT_LEN / (TILE[0] * int(TILE[1] / F.SKIRT_H + 1e-9)))
TILES_AREA = math.ceil(TILED * (1 + W_TILE / 100) / TILE_A)                 # the tiles the area + 10 % comes to
ADH_RATE, GROUT_DEPTH, GROUT_JOINT, GROUT_DENS = 7.0, 10.0, 2.0, 1.6
GROUT_KG = TILED * (TILE[0] + TILE[1]) * 1000 / (TILE[0] * TILE[1] * 1e6) * GROUT_DEPTH * GROUT_JOINT * GROUT_DENS

# ---------- the walls (the build-up of 3d/walls_spec.py) ----------
BOTH, FACE_H = F.BOTH, F.FACE_H
FACE = round(BOTH * FACE_H, 1)                              # the new face, both walls
CORNICE_BOX = round((G.CORNICE_H + G.CORN_D) * BOTH, 1)     # the cornice box: its face and its soffit
BOARD_AREA = round(FACE + CORNICE_BOX, 1)
BOARD = (1.22, 2.44)
N_STUDS = int(BOTH / S.STUD_C) + 2                          # as data/walls.csv (W2)
STUD_LEN, TRACK_LEN = 3.0, 3.0
TRACK_M = round(2 * BOTH, 1)
SLURRY_H = 0.30
SLURRY_AREA = round(BOTH * SLURRY_H, 1)
SLURRY_RATE, SKIM_RATE = 3.0, 1.6
_vj = sum(math.ceil(F.LEN[W] / BOARD[0]) - 1 for W in ("E-A", "E-D"))       # the vertical board joints
TAPE_M = round(_vj * FACE_H + BOTH + FACE_H + 2 * BOTH, 1)   # + the horizontal joint at 2.44 + the corner E + the cornice box's two edges
SEAL_CAVITY = round(2 * BOTH + 4 * FACE_H, 1)               # as data/walls.csv (W4): the cavity's edges
SEAL_M = round(SEAL_CAVITY + 2 * BOTH, 1)                   # + the skirting to the floor + the cornice to the beams and the panels
SEAL_BEAD = (8, 6)                                          # mm
SEAL_M_PER_PACK = 600.0 / (SEAL_BEAD[0] * SEAL_BEAD[1])     # a 600 ml sausage
WALL_PAINT = round(BOTH * (G.SOFFIT - F.SKIRT_H) + CORNICE_BOX, 1)          # the plain field + the cornice
COVER = 10.0                                                # m2 per litre per coat
GALLON, BUCKET = 3.78, 18.0                                 # the paint packs


# ---------- the steel (from the model's solids) ----------
def steel():
    """the paint area by member: (posts, roof frame and bars = the fascia, beams, half panels)"""
    t = {"posts": 0.0, "fascia": 0.0, "beams": 0.0, "panels": 0.0}
    for p in M["parts"]:
        if p["group"] not in ("posts", "panels", "roof") or p["mat"] not in ("steel", "panel"):
            continue
        poly = [tuple(q) for q in p["poly"]]
        lat, a, n = perimeter(poly) * (p["y1"] - p["y0"]), area(poly), p["name"]
        if n.startswith("post_"):
            t["posts"] += lat
        elif n.startswith("roof_beam"):
            t["beams"] += lat + a                           # the two sides, the ends, the underside (the top is under the sheets)
        elif n.startswith("roof_"):
            t["fascia"] += lat + a
        elif n.endswith("sheet"):
            t["panels"] += lat                              # both faces
        else:
            t["panels"] += lat + 2 * a                      # the rails
    return {k: round(v, 1) for k, v in t.items()}


STEEL = steel()
STEEL_AREA = round(sum(STEEL.values()), 1)
ROOF = M["roof"]                                            # the roof's outline (model frame): E', A', B', C', D'
ROOF_PERIM = round(perimeter(ROOF), 1)
_re = [norm(sub(ROOF[(i + 1) % 5], ROOF[i])) for i in range(5)]           # its edges: over E-A, side A-B, the FRONT B-C, side C-D, over E-D
FLASH_EA, FLASH_ED = round(_re[0], 2), round(_re[4], 2)     # the flashing: the roof's edge over each wall (from E to the roof's end)
FLASH_M = round(FLASH_EA + FLASH_ED, 1)
FLASH_LAP = 0.10                                            # the flashing laps 0.10 over the roof sheet; the reglet 0.15 above the sheet
GUTTER_M = round(_re[2], 2)                                 # the gutter: the whole front edge, falling to B (the left, tree 1)
GUTTER_FALL = 5                                             # mm per m (ASSUMED: the usual 1:200)
GUTTER_H = round(M["top"] + M["ROOF_D"] + 0.03, 2)          # the gutter's top above the PAVING: the fascia's top + the sheet
DOWNPIPE_POST_M = round(GUTTER_H - 0.10 - F.DECK_H, 2)      # down post B from under the outlet to the deck
DOWNPIPE_GROUND_M = 1.2                                     # the run from the foot of the riser to tree 1's planter (ASSUMED: to measure)
_t1 = M["TREES"]["TREE1"][0]
TREE1_FROM_B = round(norm(sub(_t1, M["B"])), 2)             # B to the planter's centre
DOWNPIPE_M = round(0.25 + DOWNPIPE_POST_M + F.DECK_H + DOWNPIPE_GROUND_M, 1)             # the offset at the top + the post + the riser + the ground run
N_GUTTER_BRACKETS = math.ceil(GUTTER_M / 0.5) + 1
WASHER_RATE = 6                                             # sealing screws per m2 of sheet (ASSUMED)
N_WASHERS = math.ceil(F.ROOF_AREA * WASHER_RATE)

# ---------- the festoon ----------
N_STRINGS = len(G.FESTOON)
N_BEAM_STRINGS = len(G.BEAM_STRINGS)
N_EYE = sum(len(s["hooks"]) for s in G.BEAM_STRINGS)
N_CLIP = len(G.WALL_STRING["hooks"])
FESTOON_M = round(G.BEAM_FESTOON_M + G.WALL_FESTOON_M, 1)
N_BULBS = G.N_BEAM_BULBS + G.N_WALL_BULBS
W_L1, W_L2, W_L3 = (G.circuits("G1")[k][4] for k in ("L1", "L2", "L3"))

# ---------- the deck light line (L4): 24 V neon-flex under the coping's nose, the three open sides ----------
NEON_M = F.COPING_LEN
NEON_W_PER_M = 10.0                                         # ASSUMED
W_L4 = round(NEON_M * NEON_W_PER_M, 1)
NEON_H = round(F.DECK_H - 0.02, 2)                          # the profile's underside above the PAVING: under the nose
N_NEON_CLIPS = math.ceil(NEON_M / 0.5) + 1
W_TOTAL = round(W_L1 + W_L2 + W_L3 + W_L4, 1)
DRIVER = {"L1": 100, "L2": 36, "L3": 36, "L4": 150}        # W: stock sizes >= 1.25 x the load


# ---------- the electrics ----------
_w = [r for r in csv.DictReader(open(ROOT / "data" / "walls.csv", encoding="utf-8")) if r["concept"] == "P2"]
PT = {r["id"]: (r["wall"], float(r["along_from_E_m"]), float(r["height_above_deck_m"])) for r in _w if r["id"] in ("P1", "P2", "P3", "P4", "P5", "S1")}
FEED = {"E-A": 0.30, "E-D": 2.00}                           # the existing stubs WIRE-L and WIRE-R at the top (data/site_features.csv)
DB = ("E-D", 3.55, 1.45, 1.95, 0.40)                        # the sub-board's enclosure: wall, centre along from E, bottom, top, width (ASSUMED place)
GANGS = len(G.circuits("G1"))
drop = lambda pid: FACE_H - PT[pid][2]
_up = FACE_H - DB[3]                                        # the enclosure's top to the cavity's top
_lc = F.to_vertex(M["LC"])                                  # the lanterns' plate: (along E-D, off the wall E-D)
# 230 V: the sockets P1-P4 from the sub-board along the top of E-D to the corner and on along E-A to P1, a drop to each; the heater P5; S1
SOCK_RUN = _up + DB[1] + PT["P1"][1] + sum(drop(p) for p in ("P1", "P2", "P3", "P4"))
HEAT_RUN = _up + abs(PT["P5"][1] - DB[1]) + drop("P5")
S1_RUN = _up + abs(PT["S1"][1] - DB[1]) + drop("S1")
CABLE_3x25 = round(SOCK_RUN + HEAT_RUN, 1)
CABLE_5x15 = round(S1_RUN, 1)                               # S1 <-> the sub-board: 3 switched lives + N + E
# 24 V: up to the cornice, along both cornices (the strings' connectors, L2), along the centre beam to the lanterns, down to the deck edge at D
LV_RUN = _up + DB[1] + F.LEN["E-A"] + _lc[1] + (DB[2] + F.DECK_H + 0.5)
CABLE_LV = round(LV_RUN, 1)
CONDUIT_M = round(_up + DB[1] + PT["P1"][1] + sum(drop(p) for p in PT) + 2.0, 0)       # the 230 V routes + the drop to the deck edge
N_JB = 4                                                    # at WIRE-L and WIRE-R, one in each cornice (the 24 V bus)
N_GLANDS = 6 + 2 * N_JB + 2 + 2                             # the enclosure, the boxes, the neon's ends, the lanterns
MCB = (("C1", "الإنارة L1 · L2 · L3 (المحولات الثلاثة والمفتاح S1)", 10, W_L1 + W_L2 + W_L3), ("C2", "خط إنارة الدكة L4 (المؤقت والمحول)", 10, W_L4),
       ("C3", "الأفياش P1 – P4", 20, None), ("C4", "فيش الدفاية P5 (خط مستقل)", 16, None))

# ---------- the rows ----------
FLOOR_C = (FN.FLOOR_COL, "رصاصي فاتح")
GROUT_C = (FN.GROUT_COL, "رمادي")
WALL_C = (FN.WALL_COL, "أوف وايت دافئ")
STEEL_C = (G.STRUCT[0], "أبيض دافئ")
OPAL_C = (G.OPAL, "أبيض حليبي")
WOOD_C = (G.ACCENT[0], "خشبي فاتح")
PLATE_C = (G.PLATE_COL, "عاجي")
NONE_C = ("", "")
GROUPS = ["الأرضية", "الجدران", "السقف والحديد", "الإنارة", "الكهرباء"]
MATCH = "يُطابق اللون على الكود السداسي في محل الدهانات"
SITE = "يُقاس في الموقع"
n2 = lambda v: ("%.2f" % v)
n1 = lambda v: ("%.1f" % v)
cnt = lambda v: "%d" % round(v)


def rows():
    R = []

    def add(group, ar, en, spec, colour, net, waste, unit, pack, note, step=0.1, fmt=n1, buy=None, site=0):
        """net x (1 + waste) rounded UP to the step (the pack's size); 'pack' says how it is sold"""
        if isinstance(net, str):
            b = buy if buy is not None else net
            netv = net
        else:
            b = buy if buy is not None else up(net * (1 + waste / 100.0), step)
            netv = fmt(net)
            b = fmt(b)
        R.append({"no": len(R) + 1, "group": GROUPS[group], "item_ar": ar, "item_en": en, "spec_ar": spec, "hex": colour[0], "colour_ar": colour[1],
                  "net": netv, "waste_pct": waste, "buy": b, "unit_ar": unit, "pack_ar": pack, "note_ar": note, "site": site})

    def packs(net, waste, size):
        return math.ceil(net * (1 + waste / 100.0) / size - 1e-9)

    def paint(net, waste):
        """litres: gallons of 3.78 l up to 4 gallons, else 18 l buckets"""
        g = packs(net, waste, GALLON)
        if g <= 4:
            return g * GALLON, "%d جالون × %s لتر" % (g, n2(GALLON))
        b = packs(net, waste, BUCKET)
        return b * BUCKET, "%d دلو × 18 لتر" % b

    # --- the floor ---
    tile_spec = "%d × %d سم، خارجي، سطح أملس نصف مطفي (Semi-matte)، مانع للانزلاق R10، حواف مستقيمة (Rectified)" % (round(TILE[0] * 100), round(TILE[1] * 100))
    add(0, "بلاط بورسلان 120×120 – أرضية الدكة", "Porcelain tile 120×120 – floor", tile_spec, FLOOR_C, F.FLOOR_FIELD, W_TILE, "م²", "بالبلاطة (1.44 م²)",
        "البنود 1–4 من تشغيلة واحدة: %s م² = %d بلاطة · التنبيه (أ)" % (n1(F.TILE_ORDER), TILES_AREA))
    add(0, "كوبنج حافة الدكة – من نفس البلاط", "Coping pieces (same tile)", "عرض %s م، زاوية 45° عند الركنين الأماميين" % n2(F.COPING_W), FLOOR_C, F.COPING_LEN, W_TILE, "م.ط", "تُقص من بلاط البند 1",
        "= %s م² · بدون أي إنارة في الحافة" % n2(F.COPING_AREA))
    add(0, "قائمة الدكة (الوجه الرأسي) – نفس البلاط", "Riser (same tile)", "ارتفاع %s م، تُقص من البلاط نفسه" % n2(F.DECK_H), FLOOR_C, F.RISER_AREA, W_TILE, "م²", "تُقص من بلاط البند 1",
        "تغطي فتحات إنارة الدرج القديمة بعد سدّها")
    add(0, "نعلة (وزرة) الجدارين – نفس البلاط", "Skirting (same tile)", "ارتفاع %s م، الحرف العلوي مشطوف" % n2(F.SKIRT_H), FLOOR_C, F.SKIRT_LEN, W_TILE, "م.ط", "تُقص من بلاط البند 1",
        "= %s م² · تُحكَم مع الأرضية والجدار" % n2(SKIRT_AREA))
    add(0, "حرف بلنوز للكوبنج (في ورشة القص)", "Bullnose edge profile", "تدوير كامل للحرف (Full bullnose)، يبرز %d مم عن القائمة" % round((F.NOSE - F.RISER_T) * 1000), FLOOR_C, F.COPING_LEN, W_OTHER, "م.ط",
        "أجرة تشغيل بالمتر", "على قطع الكوبنج (البند 2) قبل التركيب · وتحته مجرى لبروفيل الإنارة (البند 45)")
    add(0, "ترويبة إيبوكسي (من مركّبين)", "Epoxy grout, class RG", "فواصل %d مم، مقاومة للماء والبقع، خارجية" % GROUT_JOINT, GROUT_C, GROUT_KG, W_OTHER, "كجم", "عبوة 3 كجم × %d" % packs(GROUT_KG, W_OTHER, 3),
        "لبلاط سماكته %d مم · تُعدَّل بعد اختيار البلاط" % GROUT_DEPTH, step=3, fmt=n1, site=1)
    adh = TILED * ADH_RATE
    add(0, "لاصق بلاط خارجي C2TE للمقاسات الكبيرة", "Tile adhesive C2TE (S1)", "أسمنتي محسَّن؛ يُفرد على الأرضية وظهر البلاطة", NONE_C, adh, W_OTHER, "كجم", "%d أكياس × 25 كجم" % packs(adh, W_OTHER, 25),
        "المعدل المفترض %d كجم/م² على %s م²" % (ADH_RATE, n2(TILED)), step=25, fmt=cnt)
    add(0, "مونة إصلاح أسمنتية", "Cement repair mortar", "لسد فتحات إنارة الدرج القديمة وأي تكسير", NONE_C, 25, 0, "كجم", "كيس 25 كجم × 1", "%d فتحات في المخطط · تُعدّ في الموقع" % F.STEPLIGHTS, step=25, fmt=cnt, site=1)
    # --- the walls ---
    slurry = SLURRY_AREA * SLURRY_RATE
    add(1, "عازل أسمنتي مانع للرطوبة (سلري)", "Damp-proof slurry", "طبقتان على قاعدة الجدارين بارتفاع %s م" % n2(SLURRY_H), NONE_C, slurry, W_OTHER, "كجم", "كيس 25 كجم × %d" % packs(slurry, W_OTHER, 25),
        "%s م² · %d كجم/م² مفترضة · ارتفاع الرطوبة الفعلي %s" % (n1(SLURRY_AREA), SLURRY_RATE, SITE), step=25, fmt=cnt, site=1)
    add(1, "قوائم حديد مجلفن (ستد) 50 مم", "Galvanised C-studs 50 mm", "مقطع C، طول القطعة %d م، تُركَّب كل %s م" % (STUD_LEN, n2(S.STUD_C)), NONE_C, N_STUDS, W_OTHER, "قطعة", "بالقطعة (%d م)" % STUD_LEN,
        "%d قائماً + إضافي عند النقاط · سماكة الصاج تُؤكَّد" % N_STUDS, step=1, fmt=cnt)
    add(1, "مجاري حديد مجلفن (تراك) 50 مم", "Galvanised U-tracks 50 mm", "مقطع U، علوي وسفلي على طول الجدارين", NONE_C, TRACK_M, W_OTHER, "م.ط", "%d قطع × %d م" % (packs(TRACK_M, W_OTHER, TRACK_LEN), TRACK_LEN),
        "", step=TRACK_LEN, fmt=n1)
    add(1, "ألواح أسمنتية 12 مم (سمنت بورد)", "Fibre-cement board 12 mm", "لوح %s × %s م، درجة خارجية" % (n2(BOARD[0]), n2(BOARD[1])), NONE_C, BOARD_AREA, W_BOARD, "م²",
        "%d ألواح × %s م²" % (packs(BOARD_AREA, W_BOARD, BOARD[0] * BOARD[1]), n2(BOARD[0] * BOARD[1])), "الجداران %s م² + الكورنيش %s م²" % (n1(FACE), n1(CORNICE_BOX)), step=BOARD[0] * BOARD[1], fmt=n1)
    add(1, "براغي ألواح + مثبتات للجدار (فيشر)", "Board screws + wall anchors", "براغي مقاومة للصدأ؛ مثبتات للهيكل في الجدار", NONE_C, 1, 0, "طقم", "علبة 500 برغي + 100 مثبت", "تقديري", step=1, fmt=cnt)
    add(1, "شبك فايبر مقاوم للقلويات", "AR fibreglass mesh", "نحو 160 جم/م²، يُغمر في المعجون على كامل الوجه", NONE_C, BOARD_AREA, W_OTHER, "م²", "لفة 50 م² × %d" % packs(BOARD_AREA, W_OTHER, 50),
        "الزيادة لتراكب الشرائح 10 سم", step=50, fmt=n1)
    add(1, "شريط فواصل مقاوم للقلويات (تيب)", "AR joint tape", "عرض 10 سم تقريباً", NONE_C, TAPE_M, W_OTHER, "م.ط", "لفة 50 م × %d" % packs(TAPE_M, W_OTHER, 50),
        "%d فواصل رأسية + الأفقي + الزاوية + حافتا الكورنيش" % _vj, step=50, fmt=n1)
    skim = BOARD_AREA * S.SKIM * 1000 * SKIM_RATE
    add(1, "معجون خارجي بوليمري (أساس وتنعيم)", "Polymer skim / base coat", "سماكة %d مم، سطح أملس بدون نقشة" % round(S.SKIM * 1000), NONE_C, skim, W_OTHER, "كجم", "%d أكياس × 25 كجم" % packs(skim, W_OTHER, 25),
        "%s كجم/م² لكل مم (مفترض)" % n1(SKIM_RATE), step=25, fmt=cnt)
    seal = SEAL_M + 2 * FLASH_M                             # + the reglet and the flashing's lower edge
    add(1, "مادة إحكام بولي يوريثان خارجية", "PU sealant, exterior", "قابلة للدهان؛ لحواف الجدار والنعلة والكورنيش ومجرى الفلاشينج", NONE_C, seal, W_OTHER, "م.ط",
        "%d عبوات 600 مل" % packs(seal, W_OTHER, SEAL_M_PER_PACK), "لفاصل %d×%d مم · منها %s م للفلاشينج" % (SEAL_BEAD[0], SEAL_BEAD[1], n1(2 * FLASH_M)), step=SEAL_M_PER_PACK, fmt=n1)
    add(1, "حبل إسفنجي خلف مادة الإحكام", "Backing rod 10 mm", "قطر 10 مم، بولي إيثيلين", NONE_C, SEAL_CAVITY, W_OTHER, "م.ط", "لفة 50 م × 1", "لحواف فراغ الجدار", step=50, fmt=n1)
    pr = WALL_PAINT / COVER
    b, pk = paint(pr, W_PAINT)
    add(1, "أساس خارجي للجدران (برايمر)", "Wall primer / sealer", "أكريليك مائي مقاوم للقلويات، وجه واحد", NONE_C, pr, W_PAINT, "لتر", pk, "%s م² · التغطية المفترضة %d م²/لتر" % (n1(WALL_PAINT), COVER), buy=b)
    wp = 2 * WALL_PAINT / COVER
    b, pk = paint(wp, W_PAINT)
    add(1, "دهان أكريليك خارجي مطفي للجدران", "Acrylic wall paint, MATT", "مطفي (Matt)، قابل للغسل، وجهان فوق الأساس", WALL_C, wp, W_PAINT, "لتر", pk, MATCH + " · الجدار + الكورنيش", buy=b)
    # --- the roof and the steel ---
    add(2, "محوّل صدأ", "Rust converter", "سائل يُفرش على مواضع الصدأ (حول فتحات اللمبات وتحت الإطار) قبل الأساس", NONE_C, 1, 0, "لتر", "عبوة 1 لتر × 1", "", step=1, fmt=cnt)
    mp = STEEL_AREA / COVER
    b, pk = paint(mp, W_PAINT)
    add(2, "أساس مانع للصدأ للحديد", "Anti-rust metal primer", "وجه واحد بعد الصنفرة وإزالة الصدأ", NONE_C, mp, W_PAINT, "لتر", pk, "%s م² من النموذج · التنبيه (ب)" % n1(STEEL_AREA), buy=b, site=1)
    sp = 2 * STEEL_AREA / COVER
    b, pk = paint(sp, W_PAINT)
    add(2, "دهان حديد خارجي نصف لمعة", "Metal paint, satin", "إينامل ألكيد أو بولي يوريثان، وجهان", STEEL_C, sp, W_PAINT, "لتر", pk, MATCH + " · أعمدة، جسور، زخارف، إطار السقف، البانوهان، ماسورة التصريف", buy=b, site=1)
    add(2, "فلاشينج (ألومنيوم أو مجلفن) فوق خط السقف", "Wall flashing, aluminium / galvanised", "صاج 0.7 مم مثني: لسان %d مم في مجرى (Reglet) مقطوع في الجدار + سقوط فوق اللوح %d مم" % (round(FLASH_LAP * 1000 * 0.25), round(FLASH_LAP * 1000)),
        NONE_C, FLASH_M, W_OTHER, "م.ط", "%d قطع × 3 م" % packs(FLASH_M, W_OTHER, 3.0), "على الجدارين: %s م فوق E–A + %s م فوق E–D · التراكب 10 سم" % (n2(FLASH_EA), n2(FLASH_ED)), step=3.0, fmt=n1, site=1)
    nf = math.ceil(FLASH_M / 0.3) + 2
    add(2, "مثبتات الفلاشينج (مسامير مع جلب)", "Flashing fixings (screws + plugs)", "ستانلس أو مجلفن، كل 0.30 م، مع ردّ المجرى بمادة الإحكام", NONE_C, nf, W_OTHER, "حبة", "علبة 50 × 1", "", step=50, fmt=cnt)
    add(2, "مزراب (مرزام) لحافة السقف الأمامية", "Gutter, front edge", "ألومنيوم أو مجلفن مدهون، نصف دائري أو صندوقي 100–125 مم", STEEL_C, GUTTER_M, W_OTHER, "م.ط", "%d قطع × 3 م" % packs(GUTTER_M, W_OTHER, 3.0),
        "على كامل الحافة B–C بميل %d مم/م نحو B (اليسار، شجرة 1)" % GUTTER_FALL, step=3.0, fmt=n1)
    add(2, "لوازم المزراب: غطاءان طرفيان + مخرج + وصلة", "Gutter end caps + outlet + joiner", "من نفس نظام المزراب، المخرج عند B بقطر ماسورة التصريف", STEEL_C, 1, 0, "طقم", "طقم: 2 غطاء + 1 مخرج + 1 وصلة", "", step=1, fmt=cnt)
    add(2, "حوامل (كلبسات) المزراب", "Gutter brackets", "كل 0.50 م على وجه إطار السقف", STEEL_C, N_GUTTER_BRACKETS, W_OTHER, "حبة", "بالحبة", "", step=1, fmt=cnt)
    add(2, "ماسورة تصريف (نازل) قطر 80 مم", "Downpipe 80 mm", "من نفس نظام المزراب، تُدهن بلون الحديد", STEEL_C, DOWNPIPE_M, W_OTHER, "م.ط", "%d قطع × 3 م" % packs(DOWNPIPE_M, W_OTHER, 3.0),
        "على العمود B: %s م على العمود + القائمة + نحو %s م على الأرض إلى حوض شجرة 1 (%s)" % (n2(DOWNPIPE_POST_M), n1(DOWNPIPE_GROUND_M), SITE), step=3.0, fmt=n1, site=1)
    add(2, "لوازم النازل: 4 أكواع + حذاء + 3 كلبسات", "Downpipe elbows + shoe + clips", "كوعان للإزاحة من المخرج إلى العمود، كوع عند الدكة، كوع عند القائمة، حذاء على الأرض", STEEL_C, 1, 0, "طقم",
        "طقم: 4 أكواع + 1 حذاء + 3 كلبسات", "", step=1, fmt=cnt)
    add(2, "شبك حماية المزراب من أوراق الشجر", "Gutter leaf-guard mesh", "ألومنيوم أو ستانلس، يُثبَّت على كامل طول المزراب", NONE_C, GUTTER_M, W_OTHER, "م.ط", "لفة 6 م × 1", "إبر الصنوبر تسقط فيه", step=6.0, fmt=n1)
    add(2, "حصى مغسول 20–40 مم + حجر رشّ", "Gravel 20–40 mm + splash stone", "في حوض شجرة 1 تحت مخرج النازل", NONE_C, 2, 0, "كيس", "كيس 25 كجم × 2 + حجر مسطح × 1", "", step=1, fmt=cnt)
    add(2, "ألواح بولي كربونيت أوبال للسقف", "Opal polycarbonate roof sheets", "بحماية UV، نفس شكل (بروفيل) وسماكة اللوح الحالي – " + SITE, OPAL_C, F.ROOF_AREA, W_OTHER, "م²", "بالورقة حسب عرض اللوح المتوفر",
        "بدل الألواح الصفراء كلها (%s م²) · الكود تقريبي" % n2(F.ROOF_AREA), step=1, fmt=n1, site=1)
    add(2, "براغي سقف بحلقة إحكام (EPDM)", "Roof screws with sealing washers", "ستانلس أو مجلفن، مع حلقة مطاطية، للألواح على الجسور", NONE_C, N_WASHERS, W_OTHER, "حبة", "علبة 100 × %d" % packs(N_WASHERS, W_OTHER, 100),
        "%d برغي/م² مفترض" % WASHER_RATE, step=100, fmt=cnt, site=1)
    add(2, "أغطية طرفية وشرائط إحكام للألواح", "Sheet end caps / closure strips", "حسب نوع اللوح: شريط إحكام + بروفيل U أو حشوات مطاطية على المحيط", NONE_C, ROOF_PERIM, W_OTHER, "م.ط",
        "%d قطع × 2 م" % packs(ROOF_PERIM, W_OTHER, 2.0), "محيط السقف · النوع بعد قياس اللوح", step=2.0, fmt=n1, site=1)
    add(2, "صفائح لسد فتحات لمبات الواجهة", "Plates / plugs to close the fascia holes", "صفيحة حديد تُلحم أو سدادة محكمة لكل فتحة، ثم معالجة وصبغ", NONE_C, SITE, 0, "حبة", "بالحبة",
        "عدد لمبات الواجهة الحالية يُعدّ في الموقع · لا يُعاد تركيب أي لمبة", site=1)
    add(2, "دهان إطارات الفوانيس الثلاثة", "Lantern frame paint", "دهان حديد نصف لمعة، علبة صغيرة", WOOD_C, 1, 0, "علبة", "عبوة 1 لتر × 1", MATCH + " · الإطارات والقاعدة والحلقة", step=1, fmt=cnt)
    # --- the lighting (all 24 V) ---
    add(3, "سلك إنارة زينة (فيستون) أبيض IP65", "Festoon cable, white, IP65", "دوايات E27 مصبوبة كل %s م؛ يُشغَّل على 24 فولت" % n2(G.PITCH), (G.STRUCT[0], "أبيض"), FESTOON_M, W_OTHER, "م.ط", "بالمتر (أو لفة 50 م)",
        "%d حبلاً: الأطوال في صفحة 7" % N_STRINGS, step=1, fmt=n1)
    add(3, "لمبات ليد فتيلة G45 عنبرية 24 فولت", "G45 amber filament LED, 24 V", "E27، 24 فولت، %d واط، 2200 كلفن، قابلة للتعتيم" % G.BULB_W, (FN.BULB_HEX, "عنبري"), N_BULBS, 0, "حبة", "بالحبة (أو علب 10)",
        "%d تحت الجسور + %d على الجدارين + %d احتياط" % (G.N_BEAM_BULBS, G.N_WALL_BULBS, SPARE_BULBS), buy=N_BULBS + SPARE_BULBS, fmt=cnt)
    add(3, "خطافات ستانلس بعين (هوك)", "Stainless eye hooks", "في أسفل الجسر، خطافان لكل حبل", NONE_C, N_EYE, W_OTHER, "حبة", "بالحبة", "لحبال الجسور", step=1, fmt=cnt)
    add(3, "مشابك كيبل بيضاء (كليبس)", "Cable clips, white", "مشبك عند كل دواية تحت الكورنيش", NONE_C, N_CLIP, W_OTHER, "حبة", "علبة 50 × 1", "لحبل الجدارين", step=50, fmt=cnt)
    add(3, "وصلات محكمة IP67 للحبال", "IP67 connectors", "وصلة لكل حبل عند الكورنيش، قطبان", NONE_C, N_STRINGS, 0, "حبة", "بالحبة", "التغذية 24 فولت داخل الكورنيش", step=1, fmt=cnt)
    add(3, "محولات 24 فولت قابلة للتعتيم (L1 · L2 · L3)", "24 V dimmable LED drivers", "جهد ثابت 24 فولت، تعتيم Trailing-edge من المفتاح S1: %d واط + %d واط + %d واط" % (DRIVER["L1"], DRIVER["L2"], DRIVER["L3"]), NONE_C, 3, 0, "حبة", "بالحبة",
        "الأحمال %d + %d + %d واط · داخل صندوق اللوحة الفرعية" % (W_L1, W_L2, W_L3), step=1, fmt=cnt)
    add(3, "شريط ليد نيون فلكس سيليكون 24 فولت IP67", "LED neon-flex 24 V IP67, 2200 K", "2200 كلفن، نحو %d واط/م، خط واحد متصل تحت أنف الكوبنج على الأضلاع الثلاثة" % NEON_W_PER_M, (FN.BULB_HEX, "عنبري دافئ"), NEON_M, W_OTHER, "م.ط",
        "%d لفات × 5 م" % packs(NEON_M, W_OTHER, 5.0), "بدل إنارة الدرج · يُقص عند علامات القص فقط", step=5.0, fmt=n1)
    add(3, "بروفيل ألومنيوم لشريط النيون", "Aluminium profile for the neon-flex", "مجرى بغطاء مفصلي أو كليبس، يُثبَّت تحت أنف الكوبنج، لون الحديد", STEEL_C, NEON_M, W_OTHER, "م.ط", "%d قطع × 2 م" % packs(NEON_M, W_OTHER, 2.0),
        "تركيب بالكبس: يُستبدل الشريط دون تكسير البلاط", step=2.0, fmt=n1)
    add(3, "أغطية طرفية + كليبسات للبروفيل", "Profile end caps + clips", "غطاءان محكمان بالسيليكون + كليبس كل 0.50 م", NONE_C, N_NEON_CLIPS + 2, W_OTHER, "حبة", "بالحبة", "", step=1, fmt=cnt)
    add(3, "محول 24 فولت لخط الدكة (L4)", "24 V LED driver, deck line", "%d واط، IP67، داخل صندوق اللوحة الفرعية" % DRIVER["L4"], NONE_C, 1, 0, "حبة", "بالحبة", "الحمل %d واط" % W_L4, step=1, fmt=cnt)
    add(3, "مؤقت فلكي رقمي (DIN) أو مؤقت مع حساس ضوئي", "Astronomical timer / photocell", "16 أمبير، يحسب الغروب والشروق؛ يشغّل خط الدكة L4", NONE_C, 1, 0, "حبة", "بالحبة", "داخل اللوحة الفرعية", step=1, fmt=cnt)
    # --- the electrics ---
    pt = lambda p: "جدار %s · %s م من E · ارتفاع %s م" % (PT[p][0].replace("-", "–"), n2(PT[p][1]), n2(PT[p][2]))
    ip = "خارجي IP44 بغطاء قلاب"
    add(4, "صندوق خارجي IP66 للوحة الفرعية والمحولات", "Outdoor enclosure IP66, sub-board + drivers", "نحو 400 × 500 × 200 مم، قضيب DIN 12 وحدة + لوحة تركيب للمحولات، باب مصمت بقفل", NONE_C, 1, 0, "حبة", "بالحبة",
        "جدار E–D · %s م من E · أسفله %s م · التغذية من لوحة المنزل (%s)" % (n2(DB[1]), n2(DB[2]), SITE), step=1, fmt=cnt, site=1)
    add(4, "قاطع تسرب أرضي 30 مللي أمبير", "30 mA RCD, 2-pole 40 A", "قطبان 40 أمبير، نوع A، يحمي كل دوائر الجلسة", NONE_C, 1, 0, "حبة", "بالحبة", "التيار يؤكده الكهربائي", step=1, fmt=cnt)
    add(4, "قواطع (MCB) للدوائر الأربع", "MCBs for the 4 circuits", " · ".join("%s %d أمبير" % (c[0], c[2]) for c in MCB), NONE_C, len(MCB), 0, "حبة", "بالحبة", "صفحة 12", step=1, fmt=cnt)
    add(4, "P1 · فيش مزدوج + لوحة HDMI/بيانات", "P1 · double socket + HDMI", ip + "، خلف التلفزيون", PLATE_C, 1, 0, "حبة", "بالحبة", pt("P1"), step=1, fmt=cnt)
    add(4, "P2 · P3 · فيش مع USB (شحن)", "P2 · P3 · socket + USB-A/C", ip + "، منفذا USB-A و USB-C", PLATE_C, 2, 0, "حبة", "بالحبة", pt("P2") + " · " + pt("P3"), step=1, fmt=cnt)
    add(4, "P4 · فيش مفرد", "P4 · single socket", ip, PLATE_C, 1, 0, "حبة", "بالحبة", pt("P4"), step=1, fmt=cnt)
    add(4, "P5 · فيش الدفاية 16 أمبير (خط مستقل)", "P5 · 16 A heater socket", ip + "؛ نوعه حسب قابس الدفاية", PLATE_C, 1, 0, "حبة", "بالحبة", pt("P5"), step=1, fmt=cnt)
    add(4, "S1 · مفتاح ديمر %d خطوط" % GANGS, "S1 · %d-gang dimmer plate" % GANGS, "ديمر LED نوع Trailing-edge، خط لكل محول (L1 · L2 · L3)", PLATE_C, 1, 0, "حبة", "بالحبة", pt("S1"), step=1, fmt=cnt)
    add(4, "علب تركيب للجدران المجوفة", "Flush back boxes", "علبة لكل نقطة داخل فراغ الجدار", NONE_C, len(PT), 0, "حبة", "بالحبة", "P1–P5 و S1", step=1, fmt=cnt)
    add(4, "مواسير كهرباء PVC قطر 20 مم مع لوازمها", "PVC conduit 20 mm + fittings", "داخل فراغ الجدار والكورنيش فقط؛ لا سلك مكشوف", NONE_C, CONDUIT_M, W_CABLE, "م.ط", "%d مواسير × 3 م" % packs(CONDUIT_M, W_CABLE, 3.0), "", step=3.0, fmt=n1)
    add(4, "كيبل 3×2.5 مم² (أفياش ودفاية)", "Cable 3×2.5 mm²", "نحاس، 3 أرواح، للدوائر C3 و C4", NONE_C, CABLE_3x25, W_CABLE, "م.ط", "بالمتر (أو لفة 100 م)", "داخل الجلسة فقط · لا يشمل التغذية من لوحة المنزل", step=5, fmt=n1)
    add(4, "كيبل 5×1.5 مم² (المفتاح S1)", "Cable 5×1.5 mm²", "نحاس، 5 أرواح: 3 خطوط معتَّمة + محايد + أرضي بين S1 واللوحة", NONE_C, CABLE_5x15, W_CABLE, "م.ط", "بالمتر", "", step=1, fmt=n1)
    add(4, "كيبل 2×1.5 مم² للجهد المنخفض 24 فولت", "Cable 2×1.5 mm², 24 V", "نحاس، مطاطي للخارج، من المحولات إلى الكورنيشين والفوانيس وحافة الدكة", NONE_C, CABLE_LV, W_CABLE, "م.ط", "بالمتر", "فرق الجهد محسوب لـ %d واط على %d م" % (round(W_L1), round(LV_RUN)), step=5, fmt=n1)
    add(4, "كيبل التغذية من لوحة المنزل (مقترح 3×6 مم²)", "Feed cable from the house DB (3×6 mm²)", "نحاس مسلح أو في ماسورة، الطول والمقاس يحددهما الكهربائي", NONE_C, SITE, 0, "م.ط", "بالمتر", "يُفحص الكيبل الحالي (الطرف WIRE-R) قبل الاعتماد عليه", site=1)
    add(4, "علب توزيع محكمة IP66", "IP66 junction boxes", "عند طرفي التغذية الحاليين وداخل كل كورنيش (توزيع 24 فولت)", NONE_C, N_JB, 0, "حبة", "بالحبة", "", step=1, fmt=cnt)
    add(4, "جلب كيبل (غلاند) M20 IP68", "Cable glands M20 IP68", "لكل كيبل يدخل صندوقاً، مع حلقات إحكام", NONE_C, N_GLANDS, W_OTHER, "حبة", "علبة 25 × 1", "", step=25, fmt=cnt)
    return R


COLS = ["no", "group", "item_ar", "item_en", "spec_ar", "hex", "colour_ar", "net", "waste_pct", "buy", "unit_ar", "pack_ar", "note_ar", "site"]
HEAD_AR = {"no": "No.", "group": "المجموعة", "item_ar": "البند", "item_en": "English name", "spec_ar": "المواصفات", "hex": "اللون (كود)", "colour_ar": "اللون", "net": "الكمية الصافية",
           "waste_pct": "الهدر %", "buy": "الكمية للشراء", "unit_ar": "الوحدة", "pack_ar": "العبوة / وحدة البيع", "note_ar": "ملاحظات", "site": "يُقاس في الموقع"}


def electrical():
    """the sub-board, the circuits and every point: id, kind, name_ar, wall, along, height (bottom), height2 (top or ''), ip, circuit, watts, breaker, note_ar"""
    E = []

    def row(id, kind, name, wall, along, h, h2, ip, cir, w, brk, note):
        E.append({"id": id, "kind": kind, "name_ar": name, "wall": wall, "along_m": along, "height_m": h, "height2_m": h2, "ip": ip, "circuit": cir, "watts": w, "breaker": brk, "note_ar": note})

    row("DB1", "board", "اللوحة الفرعية + المحولات الأربعة + المؤقت (صندوق IP66)", DB[0], n2(DB[1]), n2(DB[2]), n2(DB[3]), "IP66", "", "", "RCD 40 A 30 mA",
        "مكان مقترح بجانب العمود D · التغذية من لوحة المنزل عبر الطرف الحالي WIRE-R (%s م من E أعلى الجدار) بعد فحصه" % n2(FEED["E-D"]))
    for c, name, a, w in MCB:
        row(c, "circuit", name, "", "", "", "", "", c, "" if w is None else "%d" % round(w), "MCB %d A" % a, {"C3": "4 أفياش · كيبل 3×2.5 مم²", "C4": "دفاية حتى 2000 واط · كيبل 3×2.5 مم²"}.get(c, "محولات 24 فولت · كيبل 3×1.5 / 5×1.5 مم²"))
    row("L1", "point", "%d حبل فيستون تحت الجسور 1–11 (الجسر 6 حبلان حول الفوانيس)" % N_BEAM_STRINGS, "السقف", "", n2(G.G1_LOWEST), n2(G.SOFFIT), "IP65 · الوصلات IP67", "C1", "%d" % round(W_L1), "محول %d W" % DRIVER["L1"],
        "%d لمبة · الوصلة في الكورنيش عند طرف كل جسر · ديمر S1-1" % G.N_BEAM_BULBS)
    row("L2", "point", "حبل الجدارين تحت الكورنيش، يلف عند E", "E-A + E-D", "", n2(G.SOFFIT - 0.05), "", "IP65", "C1", "%d" % round(W_L2), "محول %d W" % DRIVER["L2"], "%d لمبة · أول لمبة على %s م من E · ديمر S1-2" % (G.N_WALL_BULBS, n2(G.WALL_S0)))
    row("L3", "point", "الفوانيس الثلاثة الحالية (لمبات 24 فولت E27)", "السقف", "%s من E على E–D · %s عن وجهه" % (n2(_lc[0]), n2(_lc[1])), "", "", "تُفحص · الوصلة IP67", "C1", "%d" % round(W_L3), "محول %d W" % DRIVER["L3"], "ديمر S1-3 · الإطارات تُدهن")
    row("L4", "point", "خط إنارة الدكة: نيون فلكس في بروفيل تحت أنف الكوبنج", "A–B + B–C + C–D", "%s م.ط" % n2(NEON_M), "%s عن البلاط الخارجي" % n2(NEON_H), "", "IP67", "C2", "%d" % round(W_L4), "محول %d W + مؤقت" % DRIVER["L4"], "خط واحد متصل · يبدأ عند D")
    row("P1", "point", "فيش مزدوج + HDMI (التلفزيون)", PT["P1"][0], n2(PT["P1"][1]), n2(PT["P1"][2]), "", "IP44", "C3", "", "", "")
    row("P2", "point", "فيش + USB", PT["P2"][0], n2(PT["P2"][1]), n2(PT["P2"][2]), "", "IP44", "C3", "", "", "")
    row("P3", "point", "فيش + USB", PT["P3"][0], n2(PT["P3"][1]), n2(PT["P3"][2]), "", "IP44", "C3", "", "", "")
    row("P4", "point", "فيش مفرد", PT["P4"][0], n2(PT["P4"][1]), n2(PT["P4"][2]), "", "IP44", "C3", "", "", "")
    row("P5", "point", "فيش الدفاية 16 أمبير", PT["P5"][0], n2(PT["P5"][1]), n2(PT["P5"][2]), "", "IP44", "C4", "", "", "خط مستقل")
    row("S1", "point", "مفتاح ديمر 3 خطوط (L1 · L2 · L3)", PT["S1"][0], n2(PT["S1"][1]), n2(PT["S1"][2]), "", "IP44", "C1", "", "", "يعتّم المحولات الثلاثة")
    row("JB1", "point", "علبة توزيع عند الطرف الحالي WIRE-R", "E-D", n2(FEED["E-D"]), "2.52 (داخل الفراغ أعلى الجدار)", "", "IP66", "التغذية", "", "", "")
    row("JB2", "point", "علبة توزيع عند الطرف الحالي WIRE-L", "E-A", n2(FEED["E-A"]), "2.52 (داخل الفراغ أعلى الجدار)", "", "IP66", "التغذية", "", "", "يُفحص الطرف: يُعزل أو يُستعمل")
    row("JB3", "point", "علبة توزيع 24 فولت داخل كورنيش E–A", "E-A", "2.00", n2(G.SOFFIT), n2(FACE_H), "IP66", "C1", "", "", "تغذية حبال الجسور 1–5 و L2")
    row("JB4", "point", "علبة توزيع 24 فولت داخل كورنيش E–D", "E-D", "2.00", n2(G.SOFFIT), n2(FACE_H), "IP66", "C1", "", "", "تغذية حبال الجسور 6–11 والفوانيس")
    return E


def facts():
    """the numbers the drawings quote"""
    return [("tiles_area_count", TILES_AREA), ("setout_full", SET_FULL), ("setout_cut", SET_CUT), ("edge_tiles", EDGE_TILES), ("tiled_area", TILED), ("tile_order", F.TILE_ORDER),
            ("n_studs", N_STUDS), ("board_area", BOARD_AREA), ("wall_paint_area", WALL_PAINT), ("steel_area", STEEL_AREA), ("roof_perimeter", ROOF_PERIM), ("roof_area", F.ROOF_AREA),
            ("festoon_m", FESTOON_M), ("n_bulbs", N_BULBS), ("n_strings", N_STRINGS), ("n_eye_hooks", N_EYE), ("n_clips", N_CLIP), ("steplights", F.STEPLIGHTS),
            ("steel_posts", STEEL["posts"]), ("steel_fascia", STEEL["fascia"]), ("steel_beams", STEEL["beams"]), ("steel_panels", STEEL["panels"]), ("tape_joints", _vj),
            ("cable_3x25", CABLE_3x25), ("cable_5x15", CABLE_5x15), ("cable_lv", CABLE_LV), ("conduit", CONDUIT_M), ("lantern_along_ED", round(_lc[0], 2)), ("lantern_off_ED", round(_lc[1], 2)),
            ("hook_in", G.HOOK_IN), ("pitch", G.PITCH), ("sag", G.SAG), ("wall_first_bulb", G.WALL_S0),
            ("lowest_bulb", round(G.G1_LOWEST, 2)), ("nose", round(F.NOSE - F.RISER_T, 3)), ("coping_w", F.COPING_W), ("deck_p", round(F.DECK_P, 3)), ("cornice_h", G.CORNICE_H), ("cornice_d", G.CORN_D),
            ("soffit", G.SOFFIT), ("skirt_h", F.SKIRT_H), ("buildup", S.BUILDUP), ("cavity", S.CAVITY), ("stud_c", S.STUD_C), ("w_l1", W_L1), ("w_l2", W_L2), ("w_l3", W_L3), ("w_l4", W_L4), ("w_total", W_TOTAL),
            ("flash_ea", FLASH_EA), ("flash_ed", FLASH_ED), ("flash_m", FLASH_M), ("gutter_m", GUTTER_M), ("gutter_fall", GUTTER_FALL), ("gutter_h", GUTTER_H), ("downpipe_post", DOWNPIPE_POST_M),
            ("downpipe_ground", DOWNPIPE_GROUND_M), ("downpipe_m", DOWNPIPE_M), ("tree1_from_B", TREE1_FROM_B), ("tree1_x", round(F.to_vertex(_t1)[0], 2)), ("tree1_y", round(F.to_vertex(_t1)[1], 2)),
            ("neon_m", NEON_M), ("neon_h", NEON_H), ("db_along", DB[1]), ("db_bottom", DB[2]), ("db_top", DB[3]), ("db_w", DB[4]), ("n_items", len(rows())),
            ("drv_l1", DRIVER["L1"]), ("drv_l2", DRIVER["L2"]), ("drv_l3", DRIVER["L3"]), ("drv_l4", DRIVER["L4"]), ("n_washers", N_WASHERS)]


def write_xlsx(R, out):
    """the purchase list as a spreadsheet: the same columns + empty unit price and total columns with a SUM"""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    wb = Workbook()
    ws = wb.active
    ws.title = "G1 purchase list"
    ws.sheet_view.rightToLeft = True
    heads = [HEAD_AR[c] for c in COLS] + ["سعر الوحدة (ر.س)", "الإجمالي (ر.س)"]
    ws.append(heads)
    thin = Side(style="thin", color="BBBBBB")
    for c in range(1, len(heads) + 1):
        cell = ws.cell(row=1, column=c)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="2F6B4F")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = Border(top=thin, bottom=thin, left=thin, right=thin)
    numeric = {"no", "waste_pct", "site"}
    for r in R:
        vals = []
        for c in COLS:
            v = r[c]
            if c in numeric:
                v = int(v)
            elif c in ("net", "buy"):
                try:
                    v = float(v)
                except ValueError:
                    pass
            vals.append(v)
        ws.append(vals + [None, None])
        i = ws.max_row
        buy_col = get_column_letter(COLS.index("buy") + 1)
        price_col = get_column_letter(len(COLS) + 1)
        ws.cell(row=i, column=len(COLS) + 2, value='=IF(AND(ISNUMBER(%s%d),ISNUMBER(%s%d)),%s%d*%s%d,"")' % (buy_col, i, price_col, i, buy_col, i, price_col, i))
        for c in range(1, len(heads) + 1):
            cell = ws.cell(row=i, column=c)
            cell.alignment = Alignment(vertical="top", wrap_text=True, horizontal="center" if c - 1 in (0, 7, 8, 9, 10, 13) else "right")
            cell.border = Border(top=thin, bottom=thin, left=thin, right=thin)
        if r["site"]:
            ws.cell(row=i, column=COLS.index("site") + 1).fill = PatternFill("solid", fgColor="FBF3DF")
    last = ws.max_row
    ws.cell(row=last + 1, column=len(COLS) + 1, value="المجموع").font = Font(bold=True)
    tot = ws.cell(row=last + 1, column=len(COLS) + 2, value="=SUM(%s2:%s%d)" % (get_column_letter(len(COLS) + 2), get_column_letter(len(COLS) + 2), last))
    tot.font = Font(bold=True)
    tot.number_format = "#,##0.00"
    for i in range(2, last + 1):
        ws.cell(row=i, column=len(COLS) + 2).number_format = "#,##0.00"
    widths = {"no": 5, "group": 12, "item_ar": 38, "item_en": 30, "spec_ar": 48, "hex": 10, "colour_ar": 12, "net": 10, "waste_pct": 7, "buy": 10, "unit_ar": 7, "pack_ar": 22, "note_ar": 48, "site": 8}
    for k, c in enumerate(COLS, 1):
        ws.column_dimensions[get_column_letter(k)].width = widths[c]
    ws.column_dimensions[get_column_letter(len(COLS) + 1)].width = 12
    ws.column_dimensions[get_column_letter(len(COLS) + 2)].width = 14
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = "A1:%s%d" % (get_column_letter(len(heads)), last)
    wb.save(out)


def write_all():
    R = rows()
    out = ROOT / "data" / "G1_purchase_list.csv"
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(R)
    out_x = ROOT / "output" / "G1_purchase_list.xlsx"
    write_xlsx(R, out_x)
    out_e = ROOT / "data" / "G1_electrical.csv"
    E = electrical()
    with open(out_e, "w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=list(E[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(E)
    out2 = ROOT / "data" / "g1_final_impl.csv"
    with open(out2, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["key", "value"])
        w.writerows(facts())
    return out, out_x, out_e, out2


if __name__ == "__main__":
    for o in write_all():
        print("wrote %s" % o)
    R = rows()
    print("%d items | tiles: %.2f m2 tiled, order %.1f m2 = %d tiles by area + 10 %%; the set-out touches %d + %d cut in the field, the edges need about %d"
          % (len(R), TILED, F.TILE_ORDER, TILES_AREA, SET_FULL, SET_CUT, EDGE_TILES))
    print("walls: face %.1f m2, boards %.1f m2, %d studs, tape %.1f m, sealant %.1f m, paint area %.1f m2 | steel %s = %.1f m2 | roof %.2f m2, perimeter %.1f m"
          % (FACE, BOARD_AREA, N_STUDS, TAPE_M, SEAL_M, WALL_PAINT, STEEL, STEEL_AREA, F.ROOF_AREA, ROOF_PERIM))
    print("flashing %.2f + %.2f = %.1f m | gutter %.2f m, top %.2f above the paving, fall %d mm/m to B | downpipe %.2f on the post + %.1f on the ground = %.1f m (tree 1 %.2f from B)"
          % (FLASH_EA, FLASH_ED, FLASH_M, GUTTER_M, GUTTER_H, GUTTER_FALL, DOWNPIPE_POST_M, DOWNPIPE_GROUND_M, DOWNPIPE_M, TREE1_FROM_B))
    print("festoon %.1f m, %d bulbs, %d eye hooks, %d clips | neon %.2f m, %.0f W | 24 V: L1 %.0f, L2 %.0f, L3 %.0f, L4 %.0f = %.0f W | conduit %.0f m, 3x2.5 %.1f m, 5x1.5 %.1f m, 24 V %.1f m"
          % (FESTOON_M, N_BULBS, N_EYE, N_CLIP, NEON_M, W_L4, W_L1, W_L2, W_L3, W_L4, W_TOTAL, CONDUIT_M, CABLE_3x25, CABLE_5x15, CABLE_LV))
    for r in R:
        print("%2d  %-46s net %8s  +%2d%%  buy %8s %-5s %s%s" % (r["no"], r["item_en"][:46], r["net"], r["waste_pct"], r["buy"], r["unit_ar"], r["pack_ar"], "  [SITE]" if r["site"] else ""))
