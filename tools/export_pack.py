"""M3: 把本機工作譯文轉成可公開的譯文包（只含位置、原文雜湊、中文）。

用法: python -I export_pack.py <workspace目錄> <translations目錄>
"""
import hashlib
import json
import os
import re
import sys

# 程式字串中，值為單一詞、需與選單選項一致的項目
EXTRA_LITERALS = {10786: "鮮豔", 10787: "清晰", 10794: "淡雅", 10945: "不顯示", 10956: "一般駕駛"}
TAG = re.compile(r"<[^>]*>|\{[^}]*\}")


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def check(ja, zh):
    """控制碼必須與原文種類、數量一致。"""
    assert sorted(TAG.findall(ja)) == sorted(TAG.findall(zh)), (ja, zh)


def main():
    ws, out = sys.argv[1:3]
    load = lambda n: json.load(open(os.path.join(ws, n), encoding="utf-8"))
    os.makedirs(out, exist_ok=True)

    source = {u["id"]: u for u in load("ui_source.json")}
    ui = []
    for key, zh in load("zh_ui.json").items():
        u = source[int(key)]
        check(u["ja"], zh)
        for where, path_id, field in u["where"]:
            ui.append({"file": where, "path_id": path_id, "field": field, "src_sha256": sha(u["ja"]), "zh": zh})
    ui.sort(key=lambda r: (r["file"], r["path_id"], r["field"]))

    meta = {m["index"]: m["ja"] for m in load("metadata_ja.json")}
    lit_zh = {int(k): v for k, v in load("zh_literals.json").items()}
    lit_zh.update(EXTRA_LITERALS)
    literals = []
    for index, zh in sorted(lit_zh.items()):
        check(meta[index], zh)
        if meta[index] != zh:
            literals.append({"index": index, "src_sha256": sha(meta[index]), "zh": zh})

    for name, rows in (("ui_zh_tw.jsonl", ui), ("literals_zh_tw.jsonl", literals)):
        with open(os.path.join(out, name), "w", encoding="utf-8", newline="\n") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
        print(name, len(rows))


if __name__ == "__main__":
    main()
