"""摘要 inventory.json: 字型、貼圖名稱、腳本類別。用法: python -I summarize.py inventory.json"""
import collections
import json
import sys

d = json.load(open(sys.argv[1], encoding="utf-8"))
names = collections.defaultdict(collections.Counter)
where = collections.defaultdict(set)
for section in ("assets", "bundles"):
    for fn, r in d[section].items():
        for t, ns in r.get("names", {}).items():
            for n in ns:
                names[t][n] += 1
                where[(t, n)].add(fn)

print("=== Font")
for n in names["Font"]:
    print(n, sorted(where[("Font", n)])[:3])
print("=== MonoBehaviour names mentioning font/SDF/text/lang/data")
keys = ("sdf", "font", "text", "lang", "message", "local", "data", "master", "station")
print([n for n in names["MonoBehaviour"] if any(k in n.lower() for k in keys)][:80])
print("=== Texture2D", len(names["Texture2D"]), "unique")
print(sorted(names["Texture2D"])[:500])
print("=== MonoScript (non-engine sample)")
print(sorted(names["MonoScript"])[:0])
print(len(names["MonoScript"]))
