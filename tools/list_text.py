"""M1: 彙整待翻字串（本機工作檔，含原文）。用法: python -I list_text.py <workspace目錄>"""
import collections, json, os, sys
ws = sys.argv[1]
skip = {"AnnounceCallData", "SoundData", "FontAsset"}
uniq = collections.OrderedDict()
for l in open(os.path.join(ws, "strings_raw.jsonl"), encoding="utf-8"):
    r = json.loads(l)
    if r["script"] in skip:
        continue
    u = uniq.setdefault(r["ja"], {"ja": r["ja"], "scripts": set(), "where": []})
    u["scripts"].add(r["script"])
    u["where"].append([r["bundle"] or r["file"], r["path_id"], r["field"]])
route = [u for u in uniq.values() if u["scripts"] == {"RouteParamList"}]
ui = [u for u in uniq.values() if u["scripts"] != {"RouteParamList"}]
for i, u in enumerate(ui):
    u["id"] = i
    u["scripts"] = sorted(u["scripts"])
json.dump(ui, open(os.path.join(ws, "ui_source.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("ui", len(ui), "route", len(route))
print("route:", " ".join(u["ja"] for u in route))
for u in ui:
    files = sorted({w[0][:8] for w in u["where"]})
    print(f"[{u['id']}]{','.join(files)}| " + u["ja"].replace("\r", "\r").replace("\n", "\n"))
