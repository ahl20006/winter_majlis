"""compare_full.py · Winter majlis · renders/full/compare.png: the three full concepts (rows F1, F2, F3) x the four views, small labels.
Run from the repo root after build_full.py:   python blender/compare_full.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "renders", "full")
VIEWS = ["CAM4_day", "CAM4_night", "CAM2_night", "CAM5_close_night"]
NAMES = {"F1": "F1 · Cream & stone (daylight kept, scallops)", "F2": "F2 · Oak & sand (oak boards, wall-wash + pinholes)", "F3": "F3 · Soft white & greige (flat closed ceiling, slot)"}
BG, INK = (250, 248, 242), (60, 60, 60)
try:
    font = ImageFont.truetype("segoeui.ttf", 14)
except OSError:
    font = ImageFont.load_default()

W, H, PAD, TOP = 480, 360, 6, 22
sheet = Image.new("RGB", (4 * (W + PAD) + PAD, 3 * (H + PAD + TOP) + PAD), BG)
draw = ImageDraw.Draw(sheet)
for r, c in enumerate(("F1", "F2", "F3")):
    for k, v in enumerate(VIEWS):
        x, y = PAD + k * (W + PAD), PAD + r * (H + PAD + TOP)
        p = os.path.join(OUT, c, v + ".png")
        if os.path.exists(p):
            sheet.paste(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS), (x, y + TOP))
        label = "%s · %s" % (NAMES[c] if k == 0 else c, v.replace("_", " "))
        draw.text((x + 2, y + 3), label, fill=INK, font=font)
sheet.save(os.path.join(OUT, "compare.png"), optimize=True)
print("wrote", os.path.join(OUT, "compare.png"))
