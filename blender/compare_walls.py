"""compare_walls.py · Winter majlis · renders/walls/compare.png: a grid of the three wall concepts (rows A, B, C) × the four views, small labels.
Run from the repo root after build_walls.py:   python blender/compare_walls.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "renders", "walls")
VIEWS = ["CAM4_day", "CAM4_night", "CAM2_night", "CAM5_close_night"]
NAMES = {"A": "A · round arch, calm", "B": "B · pointed arch, Najdi / Islamic", "C": "C · full stone + light oak, bold"}
W, H, PAD, TOP = 480, 360, 6, 22
sheet = Image.new("RGB", (4 * (W + PAD) + PAD, 3 * (H + PAD + TOP) + PAD), (250, 248, 242))
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("segoeui.ttf", 14)
except OSError:
    font = ImageFont.load_default()
for r, c in enumerate("ABC"):
    for k, v in enumerate(VIEWS):
        x, y = PAD + k * (W + PAD), PAD + r * (H + PAD + TOP)
        p = os.path.join(OUT, c, v + ".png")
        if os.path.exists(p):
            sheet.paste(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS), (x, y + TOP))
        draw.text((x + 2, y + 3), "%s · %s" % (NAMES[c], v.replace("_", " ")), fill=(60, 60, 60), font=font)
sheet.save(os.path.join(OUT, "compare.png"), optimize=True)
print("wrote", os.path.join(OUT, "compare.png"))
