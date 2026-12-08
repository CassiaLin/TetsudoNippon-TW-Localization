"""開發模式：讓譯者從自己的遊戲抽出原文、修改譯文、檢查、預覽並安裝。

用法: Dev_TW_Mod.bat <指令>   （或 python -I -X utf8 devtool.py <指令>）
  extract [--all-textures]   抽出原文對照檔與原始貼圖到 workspace/dev/
  import                     把對照檔中的 zh 併回 translations/
  qa [--any-language]        檢查控制碼、缺字、假名與簡體字
  preview [貼圖名稱 ...]     產生貼圖改前改後對照圖
  build / install / restore / status   同一般模式
共用選項: --game-dir 路徑

workspace/ 內含遊戲原文與素材，僅供本機使用，請勿上傳或散布。
"""
import argparse
import collections
import json
import os
import re
import shutil
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(HERE)
sys.path.append(os.path.join(HERE, "tools"))

import UnityPy  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator  # noqa: E402

import twmod  # noqa: E402
from redraw import FALLBACK, redraw  # noqa: E402

DEV = os.path.join(HERE, "workspace", "dev")
CONTROL = re.compile(r"<[^>]*>|\{[^}]*\}")
CJK = re.compile(r"[぀-ヿ㐀-鿿ｦ-ﾟ]")
KANA = re.compile(r"[ぁ-ゟァ-ヺｦ-ﾟ]")
# 日本新字體與常見簡體字
NOT_ZH_TW = set("転駅発経覧読説検関変実対戻択続総験黒両駆乗拡鉄図戸沢斉竜数称処"
                "车开发驶运转时间设显选择关闭启动准点导号线铁过还这个们为说话请认识读书长门问变实")
SKIP_SCRIPTS = {"AnnounceCallData", "SoundData", "FontAsset", "RouteParamList"}


def ui_key(row):
    return row["file"], row["path_id"], row["field"]


def literal_key(row):
    return row["index"]


def read_lines(path):
    if not os.path.exists(path):
        return []
    rows = []
    with open(path, encoding="utf-8-sig") as f:
        for number, line in enumerate(f, 1):
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as error:
                    sys.exit(f"{path} 第 {number} 行不是有效的 JSON：{error.msg}")
    return rows


def write_lines(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def pack(name):
    return os.path.join(twmod.PACK, name)


def texture_spec():
    with open(pack("textures_zh_tw.json"), encoding="utf-8-sig") as f:
        return json.load(f)


# ---------------------------------------------------------------- extract

def serialized_names(game):
    data = os.path.join(game.root, game.data)
    return sorted(f for f in os.listdir(data)
                  if f.endswith(".assets") or f == "globalgamemanagers" or re.fullmatch(r"level\d+", f))


def read_literals(game):
    rel = f"{game.data}/il2cpp_data/Metadata/global-metadata.dat"
    with open(game.source(rel), "rb") as f:
        b = f.read()
    assert struct.unpack_from("<Ii", b, 0) == (0xFAB11BAF, 31), "global-metadata 版本不符"
    offset, size, data = struct.unpack_from("<iIi", b, 8)
    literals = []
    for i in range(size // 8):
        length, index = struct.unpack_from("<Ii", b, offset + i * 8)
        literals.append(b[data + index:data + index + length].decode("utf-8", "replace"))
    return literals


def strings_in(value, path=""):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from strings_in(v, f"{path}.{k}" if path else k)
    elif isinstance(value, (list, tuple)):
        for i, v in enumerate(value):
            yield from strings_in(v, f"{path}[{i}]")


def field_value(tree, field):
    return dict(strings_in(tree))[field]


def extract(game, all_textures):
    if os.path.exists(os.path.join(DEV, "ui.jsonl")):
        saved = f"{DEV}_{time.strftime('%Y%m%d-%H%M%S')}"
        os.rename(DEV, saved)
        print(f"先前的對照檔已保留在 {saved}")
    gen = TypeTreeGenerator("2022.3.62f2", "AssetStudio")
    gen.load_local_game(game.root)
    names = serialized_names(game)
    # 原版檔可能來自備份資料夾；貼圖資料在遊戲目錄的 .resS，需一併載入
    data = os.path.join(game.root, game.data)
    resources = [os.path.join(data, f) for f in os.listdir(data) if f.endswith(".resS")]
    env = UnityPy.load(*[game.source(f"{game.data}/{n}") for n in names], *resources)
    env.typetree_generator = gen
    files = {o.assets_file.name: o.assets_file for o in env.objects}

    ui_pack = twmod.read_jsonl("ui_zh_tw.jsonl")
    bundles = {}
    for name in {r["file"] for r in ui_pack if r["file"].endswith(".bundle")}:
        bundle = UnityPy.load(game.source(f"{game.data}/{twmod.BUNDLE_DIR}/{name}"))
        bundle.typetree_generator = gen
        bundles[name] = {o.path_id: o for o in bundle.objects}

    print("抽出已翻譯條目...")
    trees, rows = {}, []
    for r in ui_pack:
        key = r["file"], r["path_id"]
        if key not in trees:
            objects = bundles[r["file"]] if r["file"] in bundles else files[r["file"]].objects
            trees[key] = objects[r["path_id"]].parse_as_dict()
        ja = field_value(trees[key], r["field"])
        assert twmod.sha_text(ja) == r["src_sha256"], f"遊戲版本與譯文包不符: {ui_key(r)}"
        rows.append({"file": r["file"], "path_id": r["path_id"], "field": r["field"], "ja": ja, "zh": r["zh"]})
    write_lines(os.path.join(DEV, "ui.jsonl"), rows)

    literals = read_literals(game)
    translated = {r["index"]: r["zh"] for r in twmod.read_jsonl("literals_zh_tw.jsonl")}
    write_lines(os.path.join(DEV, "literals.jsonl"),
                [{"index": i, "ja": literals[i], "zh": zh} for i, zh in sorted(translated.items())])

    print("掃描尚未翻譯的字串...")
    known = {ui_key(r) for r in ui_pack}
    extra = []
    for name in names:
        if name not in files:
            continue
        for path_id, obj in files[name].objects.items():
            if obj.type.name != "MonoBehaviour":
                continue
            try:
                script = obj.parse_monobehaviour_head().m_Script.deref_parse_as_object().m_ClassName
                if script in SKIP_SCRIPTS:
                    continue
                tree = obj.parse_as_dict()
            except Exception:
                continue
            for field, text in strings_in(tree):
                if field != "m_Name" and CJK.search(text) and (name, path_id, field) not in known:
                    extra.append({"file": name, "path_id": path_id, "field": field, "ja": text, "zh": ""})
    write_lines(os.path.join(DEV, "untranslated_ui.jsonl"), extra)
    # 略過字元範圍表之類的非文字常值
    other_script = re.compile(r"[Ͱ-῿가-힣]")
    extra_literals = [{"index": i, "ja": s, "zh": ""} for i, s in enumerate(literals)
                      if i not in translated and CJK.search(s) and not other_script.search(s)]
    write_lines(os.path.join(DEV, "untranslated_literals.jsonl"), extra_literals)

    print("匯出貼圖...")
    export_textures(env, files, all_textures)
    print(f"完成。譯文 ui {len(rows)} 筆、程式字串 {len(translated)} 筆；"
          f"未翻 ui {len(extra)} 筆、程式字串 {len(extra_literals)} 筆\n位置: {DEV}")


def export_textures(env, files, all_textures):
    sprites = collections.defaultdict(list)
    for obj in env.objects:
        if obj.type.name == "Sprite":
            try:
                sprite = obj.parse_as_object()
                texture = sprite.m_RD.texture.deref()
                rect = sprite.m_RD.textureRect
                sprites[(texture.assets_file.name, texture.path_id)].append(
                    [round(rect.x), round(rect.y), round(rect.width), round(rect.height)])
            except Exception:
                continue
    wanted = set()
    for entry in texture_spec():
        wanted.add((entry["file"], entry["path_id"]))
        wanted.update((entry["file"], p) for p in entry.get("refs", {}).values())
    folder = os.path.join(DEV, "textures")
    os.makedirs(folder, exist_ok=True)
    index, failed = [], []
    for name, sf in sorted(files.items()):
        for path_id, obj in sf.objects.items():
            if obj.type.name != "Texture2D":
                continue
            tex = obj.parse_as_object()
            entry = {"file": name, "path_id": path_id, "name": tex.m_Name, "size": [tex.m_Width, tex.m_Height],
                     # 方框一律為左上原點 [x0, y0, x1, y1]
                     "sprites": [[x, tex.m_Height - y - h, x + w, tex.m_Height - y]
                                 for x, y, w, h in sprites.get((name, path_id), [])]}
            if all_textures or (name, path_id) in wanted:
                try:
                    image = tex.image
                except Exception as error:
                    image = None
                    if (name, path_id) in wanted:
                        failed.append(f"{tex.m_Name}: {error}")
                if image is not None:
                    safe = re.sub(r"[^\w\-]", "_", tex.m_Name)[:60]
                    entry["png"] = f"{safe}__{name.split('.')[0]}_{path_id}.png"
                    image.save(os.path.join(folder, entry["png"]))
            index.append(entry)
    with open(os.path.join(folder, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1)
    if failed:
        print(*failed, sep="\n")
        sys.exit("譯文用到的貼圖匯出失敗")


# ---------------------------------------------------------------- import / qa

def control_mismatch(ja, zh):
    return sorted(CONTROL.findall(ja)) != sorted(CONTROL.findall(zh))


def import_translations():
    if not os.path.exists(os.path.join(DEV, "ui.jsonl")):
        sys.exit("找不到對照檔，請先執行 extract")
    plans, errors = [], []
    for pack_name, files, key, fields in (
        ("ui_zh_tw.jsonl", ("ui.jsonl", "untranslated_ui.jsonl"), ui_key, ("file", "path_id", "field")),
        ("literals_zh_tw.jsonl", ("literals.jsonl", "untranslated_literals.jsonl"), literal_key, ("index",)),
    ):
        merged = {key(r): r for r in twmod.read_jsonl(pack_name)}
        before = dict(merged)
        for name in files:
            for row in read_lines(os.path.join(DEV, name)):
                zh = row.get("zh", "")
                if not zh:
                    merged.pop(key(row), None)  # 空白代表不翻，保留遊戲原文
                    continue
                if zh == row["ja"] and key(row) not in before:
                    continue  # 未翻清單中照抄原文的列不收
                if control_mismatch(row["ja"], zh):
                    errors.append(f"{name} {key(row)}: 控制碼與原文不一致\n  原文 {row['ja']!r}\n  譯文 {zh!r}")
                merged[key(row)] = dict({f: row[f] for f in fields}, src_sha256=twmod.sha_text(row["ja"]), zh=zh)
        changed = sum(before.get(k) != v for k, v in merged.items())
        removed = len(before.keys() - merged.keys())
        plans.append((pack_name, [merged[k] for k in sorted(merged)], changed, removed))
    if errors:
        print("\n".join(errors))
        sys.exit(f"共 {len(errors)} 個錯誤，譯文包沒有任何變更")
    backup = os.path.join(DEV, "pack_backup", time.strftime("%Y%m%d-%H%M%S"))
    os.makedirs(backup, exist_ok=True)
    for pack_name, rows, changed, removed in plans:
        shutil.copy2(pack(pack_name), backup)
        if changed or removed:
            write_lines(pack(pack_name), rows)
        print(f"{pack_name}: 修改或新增 {changed}、移除 {removed}、合計 {len(rows)}")
    print(f"匯入前的譯文包備份在 {backup}")


def qa(any_language):
    originals = {}
    for name, key in (("ui.jsonl", ui_key), ("untranslated_ui.jsonl", ui_key),
                      ("literals.jsonl", literal_key), ("untranslated_literals.jsonl", literal_key)):
        for row in read_lines(os.path.join(DEV, name)):
            originals[(key(row), twmod.sha_text(row["ja"]))] = row["ja"]
    donor = set(TTFont(twmod.DONOR_FONT).getBestCmap())
    image_fonts = donor | set(TTFont(FALLBACK).getBestCmap())

    entries = []  # (位置, 文字, 可用字集, 原文或 None)
    for pack_name, key in (("ui_zh_tw.jsonl", ui_key), ("literals_zh_tw.jsonl", literal_key)):
        for row in read_lines(pack(pack_name)):
            entries.append((f"{pack_name} {key(row)}", row["zh"], donor,
                            originals.get((key(row), row["src_sha256"]))))
    for entry in texture_spec():
        for op in entry["ops"]:
            for text in [op.get("text")] + [s[0] for s in op.get("spans", [])]:
                if text:
                    entries.append((f"textures_zh_tw.json {entry['name']}", text, image_fonts, None))

    errors = []
    unchecked = 0
    for where, text, glyphs, ja in entries:
        missing = "".join(sorted({c for c in text if c.strip() and ord(c) > 0x7F and ord(c) not in glyphs}))
        if missing:
            errors.append(f"{where}: 隨附字型沒有這些字「{missing}」")
        if not any_language:
            bad = "".join(KANA.findall(text) + sorted(NOT_ZH_TW & set(text)) + re.findall(r"[“”‘’]", text))
            if bad:
                errors.append(f"{where}: 假名、日式或簡體字形、西式引號「{bad}」 {text!r}")
        if ja is not None and control_mismatch(ja, text):
            errors.append(f"{where}: 控制碼與原文不一致 {text!r}")
        if ja is None and not where.startswith("textures"):
            unchecked += 1
    for line in errors:
        print(line)
    if unchecked:
        print(f"注意：{unchecked} 筆沒有原文可比對控制碼（先執行 extract 可完整檢查）")
    print(f"檢查 {len(entries)} 筆，問題 {len(errors)} 筆")
    if errors:
        sys.exit(1)


# ---------------------------------------------------------------- preview

def preview(names):
    folder = os.path.join(DEV, "textures")
    index_path = os.path.join(folder, "index.json")
    if not os.path.exists(index_path):
        sys.exit("找不到原始貼圖，請先執行 extract")
    with open(index_path, encoding="utf-8") as f:
        pngs = {(e["file"], e["path_id"]): e["png"] for e in json.load(f) if "png" in e}

    def load(file, path_id):
        if (file, path_id) not in pngs:
            sys.exit(f"缺少原圖 {file} {path_id}，請執行 extract --all-textures")
        return Image.open(os.path.join(folder, pngs[(file, path_id)])).convert("RGBA")

    out = os.path.join(DEV, "preview")
    os.makedirs(out, exist_ok=True)
    count = 0
    for entry in texture_spec():
        if names and entry["name"] not in names:
            continue
        old = load(entry["file"], entry["path_id"])
        new = redraw(old, entry["ops"], {n: load(entry["file"], p) for n, p in entry.get("refs", {}).items()})
        canvas = Image.new("RGB", (old.width * 2 + 12, old.height), (75, 80, 95))
        canvas.paste(old, (0, 0), old)
        canvas.paste(new, (old.width + 12, 0), new)
        ImageDraw.Draw(canvas).line((old.width + 5, 0, old.width + 5, old.height), fill=(255, 255, 0), width=2)
        canvas.save(os.path.join(out, f"{entry['name']}.png"))
        count += 1
    print(f"產生 {count} 張對照圖（左原圖、右中文）: {out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", nargs="?",
                        choices=("extract", "import", "qa", "preview", "build", "install", "restore", "status"))
    parser.add_argument("names", nargs="*", help="preview 的貼圖名稱")
    parser.add_argument("--game-dir")
    parser.add_argument("--all-textures", action="store_true")
    parser.add_argument("--any-language", action="store_true")
    args = parser.parse_args()
    if not args.command:
        print(__doc__)
    elif args.command == "import":
        import_translations()
    elif args.command == "qa":
        qa(args.any_language)
    elif args.command == "preview":
        preview(set(args.names))
    else:
        game = twmod.Game(args.game_dir or twmod.find_game())
        if args.command == "extract":
            extract(game, args.all_textures)
        else:
            {"build": twmod.build, "install": twmod.install,
             "restore": twmod.restore, "status": twmod.status}[args.command](game)


if __name__ == "__main__":
    main()
