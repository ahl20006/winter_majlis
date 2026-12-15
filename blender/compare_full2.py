"""compare_full2.py · Winter majlis · renders/full2/compare.png: the second round (rows G1, G2, G3) x the four views, small labels;
and renders/full2/best_F_vs_G.png: CAM4_night of F1, F2, F3 (top row) and G1, G2, G3 (bottom row), labelled.
Run from the repo root after build_full2.py:   python blender/compare_full2.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "renders", "full2")
VIEWS = ["CAM4_day", "CAM4_night", "CAM2_night", "CAM5_close_night"]
NAMES = {"G1": "G1 · Festoon (strings under the beams + along the walls)", "G2": "G2 · Hidden glow (closed slat ceiling, the frame's strip faces up)", "G3": "G3 · Hanging globes (opal panels, 9 glass globes)"}
BG, INK = (250, 248, 242), (60, 60, 60)
try:
    font = ImageFont.truetype("segoeui.ttf", 14)
    font_b = ImageFont.truetype("segoeuib.ttf", 18)
except OSError:
    font = font_b = ImageFont.load_default()

# ---------- the grid ----------
W, H, PAD, TOP = 480, 360, 6, 22
sheet = Image.new("RGB", (4 * (W + PAD) + PAD, 3 * (H + PAD + TOP) + PAD), BG)
draw = ImageDraw.Draw(sheet)
for r, c in enumerate(("G1", "G2", "G3")):
    for k, v in enumerate(VIEWS):
        x, y = PAD + k * (W + PAD), PAD + r * (H + PAD + TOP)
        p = os.path.join(OUT, c, v + ".png")
        if os.path.exists(p):
            sheet.paste(Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS), (x, y + TOP))
        label = "%s · %s" % (NAMES[c] if k == 0 else c, v.replace("_", " "))
        draw.text((x + 2, y + 3), label, fill=INK, font=font)
sheet.save(os.path.join(OUT, "compare.png"), optimize=True)
print("wrote", os.path.join(OUT, "compare.png"))

# ---------- the first round beside the second: the same camera, the same night, the same exposure ----------
CELLS = [("F1 · Cream & stone · scallops + 30 % wash", "full", "F1"), ("F2 · Oak & sand · cornice wash + 4 pinholes", "full", "F2"), ("F3 · Soft white & greige · slot wash + 4 downlights", "full", "F3"),
         ("G1 · Festoon · 81 amber bulbs on strings", "full2", "G1"), ("G2 · Hidden glow · the ceiling's edge glows", "full2", "G2"), ("G3 · Hanging globes · 9 glass pendants", "full2", "G3")]
W2, H2, PAD2, TOP2 = 800, 600, 8, 30
vs = Image.new("RGB", (3 * (W2 + PAD2) + PAD2, 2 * (H2 + PAD2 + TOP2) + PAD2), BG)
draw = ImageDraw.Draw(vs)
for k, (label, folder, c) in enumerate(CELLS):
    x, y = PAD2 + (k % 3) * (W2 + PAD2), PAD2 + (k // 3) * (H2 + PAD2 + TOP2)
    p = os.path.join(ROOT, "renders", folder, c, "CAM4_night.png")
    if os.path.exists(p):
        vs.paste(Image.open(p).convert("RGB").resize((W2, H2), Image.LANCZOS), (x, y + TOP2))
    draw.text((x + 4, y + 4), label + " · CAM4 night", fill=INK, font=font_b)
vs.save(os.path.join(OUT, "best_F_vs_G.png"), optimize=True)
print("wrote", os.path.join(OUT, "best_F_vs_G.png"))
