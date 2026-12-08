"""放大檢查指定區域。用法: python -I check_crops.py <textures> <spec.json> <out.png> name:x0,y0,x1,y1 ..."""
import json, os, sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from redraw import redraw
base, spec_path, out = sys.argv[1:4]
idx = json.load(open(os.path.join(base, "usage.json"), encoding="utf-8"))
spec = {e["name"]: e for e in json.load(open(spec_path, encoding="utf-8"))}
def img(file, pid):
    return Image.open(os.path.join(base, next(r for r in idx if r["file"] == file and r["path_id"] == pid)["png"])).convert("RGBA")
tiles = []
for arg in sys.argv[4:]:
    name, box = arg.split(":")
    e = spec[name]
    refs = {n: img(e["file"], p) for n, p in e.get("refs", {}).items()}
    tiles.append(redraw(img(e["file"], e["path_id"]), e["ops"], refs).crop(tuple(map(int, box.split(",")))))
canvas = Image.new("RGB", (max(t.width for t in tiles), sum(t.height + 8 for t in tiles)), (60, 60, 70))
y = 0
for t in tiles:
    canvas.paste(t, (0, y), t)
    y += t.height + 8
canvas.save(out)
