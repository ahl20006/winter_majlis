"""compare_plain.py · Winter majlis · renders/plain/compare.png: the three plain-wall variants (rows P1, P2, P3) x the four views, small labels;
and renders/plain/vs_A.png: P2 CAM4_night beside the wall concept A CAM4_night, labelled.
Run from the repo root after build_plain.py:   python blender/compare_plain.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "renders", "plain")
VIEWS = ["CAM4_day", "CAM4_night", "CAM2_night", "CAM5_close_night"]
NAMES = {"P1": "P1 · cornice wash only", "P2": "P2 · top + bottom glow (cornice 60 % + floating skirting)", "P3": "P3 · scallops (grazers every 0.70 + corner)"}
BG, INK = (250, 248, 242), (60, 60, 60)
try:
    font = ImageFont.truetype("segoeui.ttf", 14)
    font_b = ImageFont.truetype("segoeuib.ttf", 20)
except OSError:
    font = font_b = ImageFont.load_default()

# ---------- the grid ----------
W, H, PAD, TOP = 480, 360, 6, 22
sheet = Image.new("RGB", (4 * (W + PAD) + PAD, 3 * (H + PAD + TOP) + PAD), BG)
draw = ImageDraw.Draw(sheet)
for r, c in enumerate(("P1", "P2", "P3")):
    for k, v in enumerate(VIEWS):
        x, y = PAD + k * (W + PAD), PAD + r * (H + PAD + TOP)
        p = os.path.join(OUT, c, v + ".png")
        if os.path.exists(p):
            sheet.paste(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS), (x, y + TOP))
        label = "%s · %s" % (NAMES[c] if k == 0 else c, v.replace("_", " "))
        draw.text((x + 2, y + 3), label, fill=INK, font=font)
sheet.save(os.path.join(OUT, "compare.png"), optimize=True)
print("wrote", os.path.join(OUT, "compare.png"))

# ---------- P2 beside concept A, the same camera, the same night, the same exposure ----------
pair = [("PLAIN P2 · top + bottom glow · CAM4 night", os.path.join(OUT, "P2", "CAM4_night.png")),
        ("WALLS A · round arch, stone relief · CAM4 night", os.path.join(ROOT, "renders", "walls", "A", "CAM4_night.png"))]
W2, H2, PAD2, TOP2 = 1200, 900, 10, 36
vs = Image.new("RGB", (2 * (W2 + PAD2) + PAD2, H2 + TOP2 + 2 * PAD2), BG)
draw = ImageDraw.Draw(vs)
for k, (label, p) in enumerate(pair):
    x = PAD2 + k * (W2 + PAD2)
    if os.path.exists(p):
        vs.paste(Image.open(p).convert("RGB").resize((W2, H2), Image.LANCZOS), (x, PAD2 + TOP2))
    draw.text((x + 4, PAD2 + 4), label, fill=INK, font=font_b)
vs.save(os.path.join(OUT, "vs_A.png"), optimize=True)
print("wrote", os.path.join(OUT, "vs_A.png"))
