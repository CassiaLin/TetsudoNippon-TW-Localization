"""把指定貼圖以固定倍率排版並標尺，供量座標。用法: montage.py <textures> <out.png> name[:scale] ..."""
import json, os, sys
from PIL import Image, ImageDraw
base, out = sys.argv[1], sys.argv[2]
idx = json.load(open(os.path.join(base, "usage.json"), encoding="utf-8"))
tiles = []
for arg in sys.argv[3:]:
    name, _, sc = arg.partition(":")
    sc = float(sc or 1)
    r = next(r for r in idx if r["name"] == name and r["file"].startswith("shared"))
    im = Image.open(os.path.join(base, r["png"])).convert("RGBA")
    im = im.resize((int(im.width * sc), int(im.height * sc)))
    t = Image.new("RGB", (im.width + 40, im.height + 40), (110, 110, 120))
    t.paste(im, (30, 30), im)
    d = ImageDraw.Draw(t)
    d.text((2, 2), f"{name} x{sc}", fill=(255, 255, 0))
    step = 50 if max(r["w"], r["h"]) <= 700 else 100
    for x in range(0, r["w"] + 1, step):
        d.line((30 + x * sc, 22, 30 + x * sc, 30), fill=(255, 255, 255)); d.text((30 + x * sc - 6, 12), str(x), fill=(255, 255, 255))
    for y in range(0, r["h"] + 1, step):
        d.line((22, 30 + y * sc, 30, 30 + y * sc), fill=(255, 255, 255)); d.text((1, 30 + y * sc - 5), str(y), fill=(255, 255, 255))
    tiles.append(t)
W = 1600; x = y = rowh = 0; pos = []
for t in tiles:
    if x + t.width > W and x: x, y, rowh = 0, y + rowh, 0
    pos.append((x, y)); x += t.width; rowh = max(rowh, t.height)
canvas = Image.new("RGB", (max(W, max(t.width for t in tiles)), y + rowh), (60, 60, 70))
for t, p in zip(tiles, pos): canvas.paste(t, p)
canvas.save(out)
