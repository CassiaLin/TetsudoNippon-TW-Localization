"""列出指定貼圖的 sprite 區塊（轉成左上原點）與不透明內容的外框。"""
import json, os, sys
from PIL import Image
base = sys.argv[1]
names = sys.argv[2].split(",")
for r in json.load(open(os.path.join(base, "usage.json"), encoding="utf-8")):
    if r["name"] not in names: continue
    im = Image.open(os.path.join(base, r["png"])).convert("RGBA")
    print(f"## {r['name']} {r['w']}x{r['h']} {r['file'][:18]} id{r['path_id']} fmt{r['format']} bbox{im.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()} png={r['png']}")
    for s, x, y, w, h in sorted(r["sprites"], key=lambda s: (-s[2], s[1])):
        print(f"   {s.replace(r['name'], '~')} [{x},{r['h']-y-h},{x+w},{r['h']-y}]")
