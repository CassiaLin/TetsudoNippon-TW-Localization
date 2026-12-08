"""查貼圖是否被場景或元件引用。用法: python -I references.py <遊戲根目錄> <inventory.json> <textures/usage.json>"""
import collections
import json
import os
import sys

import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

root, inv_path, usage_path = sys.argv[1:4]
data = os.path.join(root, next(f for f in os.listdir(root) if f.endswith("_Data")))
inv = json.load(open(inv_path, encoding="utf-8"))
usage = json.load(open(usage_path, encoding="utf-8"))
gen = TypeTreeGenerator("2022.3.62f2", "AssetStudio")
gen.load_local_game(root)
env = UnityPy.load(*[os.path.join(data, f) for f in inv["assets"]])
env.typetree_generator = gen


def pointers(v):
    if isinstance(v, dict):
        if "m_PathID" in v and "m_FileID" in v:
            if v["m_PathID"]:
                yield v["m_FileID"], v["m_PathID"]
        else:
            for x in v.values():
                yield from pointers(x)
    elif isinstance(v, (list, tuple)):
        for x in v:
            yield from pointers(x)


referrers = collections.defaultdict(set)
kinds = {}
for obj in env.objects:
    sf = obj.assets_file
    key = (sf.name, obj.path_id)
    kinds[key] = obj.type.name
    # PreloadData 只是載入清單，AssetBundle 同理，不算使用
    if obj.type.name in ("PreloadData", "ResourceManager", "AudioClip", "Texture2D", "Shader", "MonoScript"):
        continue
    try:
        tree = obj.parse_as_dict()
    except Exception:
        continue
    for file_id, path_id in pointers(tree):
        if file_id < 0 or file_id > len(sf.externals):
            continue
        name = sf.name if file_id == 0 else os.path.basename(sf.externals[file_id - 1].path)
        referrers[(name.lower(), path_id)].add(key)


def who(key):
    return referrers.get((key[0].lower(), key[1]), set())


def used(key):
    direct = who(key)
    for r in direct:
        if kinds[r] not in ("Sprite", "SpriteAtlas"):
            return True
        if any(kinds[x] != "SpriteAtlas" for x in who(r)):
            return True
    return False


result = collections.defaultdict(list)
for r in usage:
    if r["file"].endswith((".assets",)):
        result[(r["file"], used((r["file"], r["path_id"])))].append(r["name"])
for (fn, flag), names in sorted(result.items()):
    print(fn, "USED" if flag else "unused", len(names), " ".join(sorted(names)))

print("=== scenes")
for obj in env.objects:
    if obj.type.name == "BuildSettings":
        print(list(enumerate(obj.parse_as_dict().get("scenes", []))))
print("=== sharedassets1 貼圖的實際引用來源（檔案: 貼圖數）")
count = collections.Counter()
for r in usage:
    if r["file"] == "sharedassets1.assets":
        files = set()
        for s in who((r["file"], r["path_id"])):
            files.add(s[0] if kinds[s] != "Sprite" else None)
            files |= {x[0] for x in who(s)}
        count.update(f for f in files if f)
print(count.most_common())
