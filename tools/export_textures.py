"""匯出貼圖到本機工作區並拼成縮圖總覽（僅供本機分析，不可散布）。

用法: python -I export_textures.py <遊戲_Data目錄> <inventory.json> <輸出目錄>
"""
import json
import os
import re
import sys

import UnityPy
from PIL import Image, ImageDraw

SKIP = re.compile(r"^(ren(4k)?_|LDR_|AreaTex|SearchTex|BayerMatrix)")


def main():
    data_dir, inv_path, out = sys.argv[1:4]
    inv = json.load(open(inv_path, encoding="utf-8"))
    bdir = os.path.join(data_dir, "StreamingAssets", "aa", "StandaloneWindows64")
    os.makedirs(os.path.join(out, "png"), exist_ok=True)
    seen, index = set(), []
    for section, base in (("assets", data_dir), ("bundles", bdir)):
        for fn, r in inv[section].items():
            if not r.get("types", {}).get("Texture2D"):
                continue
            for obj in UnityPy.load(os.path.join(base, fn)).objects:
                if obj.type.name != "Texture2D":
                    continue
                name = obj.peek_name() or ""
                if SKIP.match(name):
                    continue
                try:
                    tex = obj.parse_as_object()
                    img = tex.image
                except Exception as e:
                    print("fail", fn, name, repr(e))
                    continue
                key = (name, img.size, hash(img.tobytes()))
                if key in seen:
                    continue
                seen.add(key)
                safe = re.sub(r"[^\w\-]", "_", name)[:60]
                path = f"png/{len(index):04d}_{safe}.png"
                img.save(os.path.join(out, path))
                index.append({"png": path, "name": name, "file": fn, "path_id": obj.path_id,
                              "w": img.width, "h": img.height, "format": int(tex.m_TextureFormat)})
    index.sort(key=lambda e: e["name"].lower())
    with open(os.path.join(out, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1)

    cols, rows, cw, ch = 5, 6, 360, 260
    big = [e for e in index if e["w"] >= 100 and e["h"] >= 30]
    for page in range((len(big) + cols * rows - 1) // (cols * rows)):
        sheet = Image.new("RGB", (cols * cw, rows * ch), (90, 90, 100))
        draw = ImageDraw.Draw(sheet)
        for i, e in enumerate(big[page * cols * rows:(page + 1) * cols * rows]):
            x, y = (i % cols) * cw, (i // cols) * ch
            im = Image.open(os.path.join(out, e["png"])).convert("RGBA")
            im.thumbnail((cw - 8, ch - 24))
            sheet.paste(im, (x + 4, y + 20), im)
            draw.rectangle((x, y, x + cw - 1, y + ch - 1), outline=(0, 0, 0))
            draw.text((x + 4, y + 4), f"{e['name']} {e['w']}x{e['h']}"[:55], fill=(255, 255, 0))
        sheet.save(os.path.join(out, f"sheet_{page:02d}.png"))
    print("exported", len(index), "sheets", (len(big) + cols * rows - 1) // (cols * rows))


if __name__ == "__main__":
    main()
