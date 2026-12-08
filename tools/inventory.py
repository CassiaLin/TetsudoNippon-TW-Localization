"""唯讀盤點 Unity 資源檔與 bundle 內的物件類型。

用法: python -I inventory.py <遊戲_Data目錄> <輸出json> [--max-mb N]
超過 --max-mb 的 bundle 只讀檔頭資訊，不載入。
"""
import collections
import json
import os
import sys

import UnityPy

NAMED = {"TextAsset", "Font", "Texture2D", "Sprite", "VideoClip", "AudioClip", "MonoScript"}


def scan(path):
    env = UnityPy.load(path)
    types = collections.Counter()
    names = collections.defaultdict(list)
    for obj in env.objects:
        t = obj.type.name
        types[t] += 1
        if t in NAMED or t == "MonoBehaviour":
            try:
                n = obj.peek_name()
            except Exception:
                n = None
            if n:
                names[t].append(n)
    return {"types": dict(types), "names": {k: v for k, v in names.items()}}


def main():
    data_dir, out = sys.argv[1], sys.argv[2]
    max_mb = int(sys.argv[sys.argv.index("--max-mb") + 1]) if "--max-mb" in sys.argv else 64
    result = {"assets": {}, "bundles": {}, "skipped": {}}

    for name in sorted(os.listdir(data_dir)):
        p = os.path.join(data_dir, name)
        if os.path.isfile(p) and (
            name.endswith(".assets") or name == "globalgamemanagers"
            or (name.startswith("level") and "." not in name)
        ):
            result["assets"][name] = scan(p)

    bdir = os.path.join(data_dir, "StreamingAssets", "aa", "StandaloneWindows64")
    for name in sorted(os.listdir(bdir)):
        p = os.path.join(bdir, name)
        size = os.path.getsize(p)
        if size > max_mb * 1024 * 1024:
            result["skipped"][name] = size
            continue
        try:
            result["bundles"][name] = scan(p)
        except Exception as e:
            result["bundles"][name] = {"error": repr(e)}

    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)

    for section in ("assets", "bundles"):
        total = collections.Counter()
        for r in result[section].values():
            total.update(r.get("types", {}))
        print(section, len(result[section]), dict(total.most_common(25)))
    print("skipped", len(result["skipped"]), round(sum(result["skipped"].values()) / 2**30, 1), "GiB")
    print("errors", sum("error" in r for r in result["bundles"].values()))


if __name__ == "__main__":
    main()
