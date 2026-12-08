"""M4: 譯文包檢查（假名、日式字形、常見簡體字、台灣標點）。用法: python -I qa.py <translations目錄>"""
import json
import os
import re
import sys

KANA = re.compile(r"[ぁ-ゟァ-ヺｦ-ﾟ]")
# 日本新字體與常見簡體字
BAD = set("転駅発経覧読説検関変実対戻択続総験黒両駆乗拡鉄図戸沢斉竜数称処"
          "车开发驶运转时间设显选择关闭启动准点导号线铁过还这个们为说话请认识读书长门问变实")
BAD_PUNCT = re.compile(r"[“”‘’]")


def strings(root):
    for name in ("ui_zh_tw.jsonl", "literals_zh_tw.jsonl"):
        with open(os.path.join(root, name), encoding="utf-8") as f:
            for line in f:
                yield name, json.loads(line)["zh"]
    with open(os.path.join(root, "textures_zh_tw.json"), encoding="utf-8") as f:
        for entry in json.load(f):
            for op in entry["ops"]:
                for text in [op.get("text")] + [s[0] for s in op.get("spans", [])]:
                    if text:
                        yield entry["name"], text


def main():
    problems, count = [], 0
    for where, text in strings(sys.argv[1]):
        count += 1
        found = KANA.findall(text) + sorted(BAD & set(text)) + BAD_PUNCT.findall(text)
        if found:
            problems.append((where, "".join(found), text))
    for p in problems:
        print(p)
    print(f"檢查 {count} 筆，問題 {len(problems)} 筆")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
