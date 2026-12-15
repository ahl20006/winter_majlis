"""sheet_final.py · Winter majlis · renders/final/G1/sheet.png: the four renders of G1-final in a 2 x 2 grid, labelled.
Run from the repo root after build_final.py:   python blender/sheet_final.py
"""
import importlib.util
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "renders", "final", "G1")
_s = importlib.util.spec_from_file_location("final_spec", os.path.join(ROOT, "3d", "final_spec.py"))
FN = importlib.util.module_from_spec(_s)
_s.loader.exec_module(FN)
CELLS = [("CAM4_day", "1 · CAM4 day · from the front, centred on the corner E"), ("CAM4_night", "2 · CAM4 night · the same view, all the lights on"),
         ("CAM2_night", "3 · CAM2 night · from beside tree 1, looking in"), ("CAM1_day", "4 · CAM1 day · inside, looking towards A–B and the TV")]
BG, INK = (250, 248, 242), (60, 60, 60)
try:
    font = ImageFont.truetype("segoeui.ttf", 20)
    font_b = ImageFont.truetype("segoeuib.ttf", 26)
except OSError:
    font = font_b = ImageFont.load_default()

W, H, PAD, TOP, HEAD = 1200, 900, 10, 34, 50
sheet = Image.new("RGB", (2 * (W + PAD) + PAD, HEAD + 2 * (H + PAD + TOP) + PAD), BG)
draw = ImageDraw.Draw(sheet)
draw.text((PAD + 2, 10), "Winter majlis · G1 FINAL · Festoon · floor light lead grey %s, grout %s · the rest as G1" % (FN.FLOOR_COL, FN.GROUT_COL), fill=INK, font=font_b)
for k, (v, label) in enumerate(CELLS):
    x, y = PAD + (k % 2) * (W + PAD), HEAD + PAD + (k // 2) * (H + PAD + TOP)
    sheet.paste(Image.open(os.path.join(OUT, v + ".png")).convert("RGB").resize((W, H), Image.LANCZOS), (x, y + TOP))
    draw.text((x + 2, y + 3), label, fill=INK, font=font)
sheet.save(os.path.join(OUT, "sheet.png"), optimize=True)
print("wrote", os.path.join(OUT, "sheet.png"), sheet.size)
