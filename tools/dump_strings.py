"""解析 MonoBehaviour，列出所有含日文/漢字的字串（僅供本機分析，含遊戲原文，不可散布）。

用法: python -I dump_strings.py <遊戲根目錄> <inventory.json> <輸出jsonl>
"""
import collections
import json
import os
import re
import sys

import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

CJK = re.compile(r"[぀-ヿ㐀-鿿ｦ-ﾟ]")


def walk(v, path=""):
    if isinstance(v, str):
        if CJK.search(v):
            yield path, v
    elif isinstance(v, dict):
        for k, x in v.items():
            yield from walk(x, f"{path}.{k}" if path else k)
    elif isinstance(v, (list, tuple)):
        for i, x in enumerate(v):
            yield from walk(x, f"{path}[{i}]")


def main():
    root, inv_path, out = sys.argv[1:4]
    data_dir = os.path.join(root, next(f for f in os.listdir(root) if f.endswith("_Data")))
    bdir = os.path.join(data_dir, "StreamingAssets", "aa", "StandaloneWindows64")
    inv = json.load(open(inv_path, encoding="utf-8"))

    version = UnityPy.load(os.path.join(data_dir, "globalgamemanagers")).objects[0].assets_file.unity_version
    print("unity", version)
    gen = TypeTreeGenerator(version, "AssetStudio")
    gen.load_local_game(root)

    stats = collections.Counter()
    errors = collections.Counter()
    with open(out, "w", encoding="utf-8") as f:
        for section, base in (("assets", data_dir), ("bundles", bdir)):
            files = [fn for fn, r in inv[section].items() if r.get("types", {}).get("MonoBehaviour")]
            if not files:
                continue
            # 非 bundle 的資源檔互相參照，一起載入才找得到 MonoScript
            groups = [[os.path.join(base, x) for x in inv[section]]] if section == "assets" else [
                [os.path.join(base, x)] for x in files]
            for paths in groups:
                env = UnityPy.load(*paths)
                env.typetree_generator = gen
                for obj in env.objects:
                    if obj.type.name != "MonoBehaviour":
                        continue
                    stats["mono"] += 1
                    try:
                        tree = obj.parse_as_dict()
                        script = obj.parse_monobehaviour_head().m_Script.deref_parse_as_object().m_ClassName
                    except Exception as e:
                        errors[f"{type(e).__name__}: {str(e)[:100]}"] += 1
                        continue
                    stats["ok"] += 1
                    for field, text in walk(tree):
                        stats["strings"] += 1
                        f.write(json.dumps({
                            "file": obj.assets_file.name, "bundle": os.path.basename(paths[0]) if section == "bundles" else None,
                            "path_id": obj.path_id, "script": script, "name": tree.get("m_Name"),
                            "field": field, "ja": text}, ensure_ascii=False) + "\n")
    print(dict(stats))
    print(errors.most_common(8))


if __name__ == "__main__":
    main()
