# compose cam/images/flat_sheet.png from the _tmp_flat*_{iso,top}.png stills written by shot_knee_setups.py
import os
from PIL import Image, ImageChops, ImageDraw
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cam", "images", "")
names = {1: "top flange (seat face) up", 2: "web (front) up", 3: "bottom flange up"}
ims = {}
for s in (1, 2, 3):
    for n in ("iso", "top"):
        f = D + "_tmp_flat%d_%s.png" % (s, n); im = Image.open(f).convert("RGB"); bb = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
        if bb: im = im.crop((max(0, bb[0] - 25), max(0, bb[1] - 25), min(im.width, bb[2] + 25), min(im.height, bb[3] + 25)))
        ims[(s, n)] = im; os.remove(f)
W, H = 1500, 760; sh = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(sh)
for (s, n), im in ims.items():
    im = im.copy(); im.thumbnail((480, 340)); x = (s - 1) * 500 + 10; y = (0 if n == "iso" else 380) + 20
    sh.paste(im, (x, y)); d.text((x, y - 16), "setup %d - %s - %s" % (s, names[s], n), fill=(0, 0, 0))
sh.save(D + "flat_sheet.png")
