"""列出貼圖在哪些檔案，以及引用它的 Sprite 區塊。用法: python -I texture_usage.py <data_dir> <textures/index.json> <out.json>"""
import json, os, sys, collections
import UnityPy
data, index, out = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8")), sys.argv[3]
files = [os.path.join(data, f) for f in os.listdir(data) if f.endswith(".assets") or f == "globalgamemanagers" or (f.startswith("level") and "." not in f)]
env = UnityPy.load(*files)
sprites = collections.defaultdict(list)
for o in env.objects:
    if o.type.name == "Sprite":
        try:
            s = o.parse_as_object()
            t = s.m_RD.texture.deref()
            r = s.m_RD.textureRect
            sprites[(t.assets_file.name, t.path_id)].append([s.m_Name, round(r.x), round(r.y), round(r.width), round(r.height)])
        except Exception:
            pass
res = []
for e in index:
    k = (e["file"], e["path_id"])
    res.append(dict(e, sprites=sprites.get(k, [])))
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("with sprites", sum(bool(r["sprites"]) for r in res), "of", len(res))
for r in res:
    if r["name"] in ("04_hinttxt_re", "04_hinttxt04", "04_sub_R_info", "soukou_name_text", "result_02", "option_select_02", "soukou_keymap", "04L_guidance"):
        print(r["name"], r["file"][:20], r["w"], r["h"], "fmt", r["format"], "sprites", len(r["sprites"]), r["sprites"][:4])
