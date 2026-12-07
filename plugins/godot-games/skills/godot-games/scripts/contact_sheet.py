"""Combine screenshots into one contact sheet (needs Pillow).
    python contact_sheet.py sheet.png a.png b.png ... [--cols 3] [--scale 0.4]"""
import sys
from PIL import Image, ImageDraw

args = sys.argv[1:]
cols, scale = 3, 0.4
if "--cols" in args:
    i = args.index("--cols"); cols = int(args[i + 1]); del args[i:i + 2]
if "--scale" in args:
    i = args.index("--scale"); scale = float(args[i + 1]); del args[i:i + 2]
out, files = args[0], [f for f in args[1:] if f != args[0]]
ims = [Image.open(f).convert("RGB") for f in files]
w, h = int(ims[0].width * scale), int(ims[0].height * scale)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (w * min(cols, len(ims)), h * rows), "white")
d = ImageDraw.Draw(sheet)
for i, (im, f) in enumerate(zip(ims, files)):
    x, y = (i % cols) * w, (i // cols) * h
    sheet.paste(im.resize((w, h)), (x, y))
    d.text((x + 6, y + h - 16), f.replace("\\", "/").split("/")[-1], fill=(255, 255, 255))
sheet.save(out)
print("sheet", out, len(ims), "images")
