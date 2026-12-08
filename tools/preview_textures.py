"""套用規格到本機匯出的原圖，拼成前後對照圖。

用法: python -I preview_textures.py <textures目錄> <spec.json> <輸出前綴>
"""
import json
import os
import sys

from PIL import Image, ImageDraw

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from redraw import redraw  # noqa: E402

base, spec_path, prefix = sys.argv[1:4]
index = json.load(open(os.path.join(base, "usage.json"), encoding="utf-8"))
tiles = []
for entry in json.load(open(spec_path, encoding="utf-8")):
    r = next(r for r in index if r["file"] == entry["file"] and r["path_id"] == entry["path_id"])
    old = Image.open(os.path.join(base, r["png"])).convert("RGBA")
    refs = {n: Image.open(os.path.join(base, next(x for x in index if x["file"] == entry["file"] and x["path_id"] == p)["png"]))
            for n, p in entry.get("refs", {}).items()}
    new = redraw(old, entry["ops"], refs)
    if entry["name"] == "soukou_keymap":
        old, new = (i.crop((255, 295, 1715, 905)) for i in (old, new))
    scale = min(2.0, max(0.6, 520 / old.width)) if old.width < 1000 else 0.5
    pair = []
    for im in (old, new):
        im = im.resize((int(im.width * scale), int(im.height * scale)))
        tile = Image.new("RGB", im.size, (75, 80, 95))
        tile.paste(im, (0, 0), im)
        pair.append(tile)
    row = Image.new("RGB", (1500, pair[0].height + 18), (20, 20, 25))
    ImageDraw.Draw(row).text((2, 2), entry["name"], fill=(255, 255, 0))
    row.paste(pair[0], (0, 18))
    row.paste(pair[1], (750, 18))
    tiles.append(row)

page, height, pages = [], 0, []
for t in tiles:
    if height + t.height > 1500 and page:
        pages.append(page)
        page, height = [], 0
    page.append(t)
    height += t.height + 6
pages.append(page)
for n, page in enumerate(pages):
    canvas = Image.new("RGB", (1500, sum(t.height + 6 for t in page)), (0, 0, 0))
    y = 0
    for t in page:
        canvas.paste(t, (0, y))
        y += t.height + 6
    canvas.save(f"{prefix}{n}.png")
print("pages", len(pages))
