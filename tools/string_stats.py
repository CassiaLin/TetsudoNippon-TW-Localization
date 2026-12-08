"""字串統計。用法: python -I string_stats.py strings_raw.jsonl"""
import collections, json, sys
rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
by = collections.defaultdict(dict)
for r in rows:
    by[r["script"]].setdefault(r["ja"], r)
for s, d in by.items():
    print(f"== {s}: {len(d)} unique, {sum(map(len, d))} chars")
a = by["AnnounceCallData"]
print("Announce fields:", sorted({r["field"].split("].")[-1] for r in rows if r["script"] == "AnnounceCallData"}))
print("Announce samples:", list(a)[:60])
ui = [t for s in ("TextMeshProUGUI", "TextMeshPro", "ItemDesc", "OptionItem", "DeviceCheck", "Manager") for t in by.get(s, {})]
print("UI samples:")
for t in ui:
    print("-", t.replace("\n", "\n")[:90])
