"""鉄道にっぽん！限定特別版 繁體中文化：建置、安裝、還原。

用法:
  python -I twmod.py build   [--game-dir DIR]
  python -I twmod.py install [--game-dir DIR]
  python -I twmod.py restore [--game-dir DIR]
  python -I twmod.py status  [--game-dir DIR]
"""
import argparse
import collections
import hashlib
import json
import os
import re
import shutil
import struct
import sys
import types
import winreg

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "tools"))

import UnityPy  # noqa: E402
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator  # noqa: E402

import fontpatch  # noqa: E402
from redraw import redraw  # noqa: E402

PACK = os.path.join(HERE, "translations")
DIST = os.path.join(HERE, "dist", "full")
BACKUP = "_Backup_TW_Mod"
APP_ID = 4535450
DONOR_FONT = os.path.join(HERE, "assets", "fonts", "NotoSansTC-VF.ttf")
FONT_FILES = ("resources.assets", "sharedassets0.assets")
BUNDLE_DIR = "StreamingAssets/aa/StandaloneWindows64"


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def steam_libraries():
    """從登錄檔找 Steam，再讀 libraryfolders.vdf 取得所有收藏庫。"""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
            steam = winreg.QueryValueEx(key, "SteamPath")[0]
    except OSError:
        steam = r"C:\Program Files (x86)\Steam"
    yield steam
    vdf = os.path.join(steam, "steamapps", "libraryfolders.vdf")
    if os.path.exists(vdf):
        with open(vdf, encoding="utf-8") as f:
            for path in re.findall(r'"path"\s+"([^"]+)"', f.read()):
                yield path.replace("\\\\", "\\")


def find_game():
    for lib in steam_libraries():
        manifest = os.path.join(lib, "steamapps", f"appmanifest_{APP_ID}.acf")
        if os.path.exists(manifest):
            with open(manifest, encoding="utf-8") as f:
                folder = re.search(r'"installdir"\s+"([^"]+)"', f.read()).group(1)
            return os.path.join(lib, "steamapps", "common", folder)
    sys.exit("找不到遊戲，請用 --game-dir 指定")


def short(rel):
    """遊戲資料夾名稱很長；備份與建置目錄改用 Data，避免超過 Windows 260 字元限制。"""
    head, _, tail = rel.partition("/")
    return f"Data/{tail}" if tail and head.endswith("_Data") else rel


def dist_path(rel):
    return os.path.join(DIST, short(rel))


def read_jsonl(name):
    with open(os.path.join(PACK, name), encoding="utf-8") as f:
        return [json.loads(line) for line in f]


class Game:
    def __init__(self, root):
        self.root = root
        self.data = next(f for f in os.listdir(root) if f.endswith("_Data"))
        self.manifest_path = os.path.join(root, BACKUP, "manifest.json")

    def manifest(self):
        if os.path.exists(self.manifest_path):
            with open(self.manifest_path, encoding="utf-8") as f:
                return json.load(f)
        return {"files": {}}

    def backup_path(self, rel):
        legacy = os.path.join(self.root, BACKUP, rel)  # 舊版以完整資料夾名稱備份
        return legacy if os.path.exists(legacy) else os.path.join(self.root, BACKUP, short(rel))

    def source(self, rel):
        """取原版檔：有備份用備份；備份以外的情況確認未被本工具改過。"""
        backup = self.backup_path(rel)
        if os.path.exists(backup):
            record = self.manifest()["files"][rel]
            current = sha_file(os.path.join(self.root, rel))
            if current not in (record["original_sha256"], record["installed_sha256"]):
                sys.exit(f"中止：{rel} 被外部修改（可能是 Steam 更新）")
            assert sha_file(backup) == record["original_sha256"], f"備份損毀: {rel}"
            return backup
        return os.path.join(self.root, rel)


def set_field(tree, field, value):
    parts = re.findall(r"[^.\[\]]+", field)
    node = tree
    for p in parts[:-1]:
        node = node[int(p)] if p.isdigit() else node[p]
    last = int(parts[-1]) if parts[-1].isdigit() else parts[-1]
    old, node[last] = node[last], value
    return old


def packed(text):
    raw = text.encode("utf-8")
    return struct.pack("<i", len(raw)) + raw + b"\0" * (-len(raw) % 4)


def objects_of(env, name):
    return next(o.assets_file for o in env.objects if o.assets_file.name == name)


def apply_text(sf, rows):
    """改字串欄位；回傳被改的 path_id。"""
    per_object = collections.defaultdict(list)
    for r in rows:
        per_object[r["path_id"]].append(r)
    for path_id, items in per_object.items():
        obj = sf.objects[path_id]
        tree = obj.parse_as_dict()
        for r in items:
            old = set_field(tree, r["field"], r["zh"])
            assert sha_text(old) == r["src_sha256"], f"原文不符: {sf.name} {path_id} {r['field']}"
        obj.patch(tree)
    return set(per_object)


def apply_fonts(sf, chars):
    changed = set()
    for path_id, obj in sf.objects.items():
        if obj.type.name != "Font":
            continue
        font = obj.parse_as_object()
        if font.m_Name == "PerfectDOSVGA437":
            continue
        data = bytes(font.m_FontData)
        new, added = fontpatch.patch(data, chars, DONOR_FONT)
        if not added:
            continue
        tree = obj.parse_as_dict()
        kind = type(tree["m_FontData"])
        tree["m_FontData"] = list(new) if kind is list else kind(new)
        obj.patch(tree)
        changed.add(path_id)
        print(f"  字型 {font.m_Name} 補字：{added}")
    return changed


def apply_textures(sf, entries):
    """重繪貼圖文字；回傳 {path_id: 預期影像}。以 RGBA32 無壓縮寫回。"""
    expected = {}
    for entry in entries:
        obj = sf.objects[entry["path_id"]]
        tex = obj.parse_as_object()
        assert tex.m_Name == entry["name"] and [tex.m_Width, tex.m_Height] == entry["size"], f"貼圖不符: {entry['name']}"
        refs = {n: sf.objects[p].parse_as_object().image for n, p in entry.get("refs", {}).items()}
        image = redraw(tex.image, entry["ops"], refs)
        tex.set_image(image, target_format=4, mipmap_count=tex.m_MipCount)
        tex.save()
        expected[entry["path_id"]] = image
    return expected


def write(game, rel, data):
    dst = dist_path(rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "wb") as f:
        f.write(data)
    return dst


def build_serialized(game, name, rows, textures, chars, gen):
    rel = f"{game.data}/{name}"
    data_dir = os.path.join(game.root, game.data)
    deps = [os.path.join(data_dir, f) for f in os.listdir(data_dir)
            if (f.endswith(".assets") or f == "globalgamemanagers") and f != name]
    env = UnityPy.load(game.source(rel), *deps)
    env.typetree_generator = gen
    sf = objects_of(env, name)
    before = {pid: o.get_raw_data() for pid, o in sf.objects.items()}
    changed = apply_text(sf, rows)
    images = apply_textures(sf, textures)
    changed |= set(images)
    if name in FONT_FILES:
        changed |= apply_fonts(sf, chars)
    if not changed:
        return None
    dst = write(game, rel, sf.save())

    env2 = UnityPy.load(dst, *deps)
    env2.typetree_generator = gen
    after = objects_of(env2, name).objects
    assert after.keys() == before.keys()
    for pid, obj in after.items():
        if pid not in changed:
            assert obj.get_raw_data() == before[pid], f"非目標物件被改動: {name} {pid}"
    for r in rows:
        tree = after[r["path_id"]].parse_as_dict()
        assert set_field(tree, r["field"], None) == r["zh"]
    for path_id, image in images.items():
        result = after[path_id].parse_as_object().image.convert("RGBA")
        assert result.tobytes() == image.tobytes(), f"貼圖寫回後不一致: {name} {path_id}"
    return rel


def build_bundle(game, name, rows, chars, gen):
    rel = f"{game.data}/{BUNDLE_DIR}/{name}"
    env = UnityPy.load(game.source(rel))
    env.typetree_generator = gen
    by_id = {o.path_id: o for o in env.objects}
    per_object = collections.defaultdict(list)
    for r in rows:
        per_object[r["path_id"]].append(r)
    for path_id, items in per_object.items():
        tree = by_id[path_id].parse_as_dict()
        for r in items:
            assert sha_text(set_field(tree, r["field"], r["zh"])) == r["src_sha256"]
        by_id[path_id].patch(tree)
    apply_fonts(types.SimpleNamespace(objects=by_id), chars)
    dst = write(game, rel, env.file.save(packer="original"))

    check = {o.path_id: o for o in UnityPy.load(dst).objects}
    assert check.keys() == by_id.keys()
    for r in rows:
        assert set_field(check[r["path_id"]].parse_as_dict(), r["field"], None) == r["zh"]
    return rel


def build_metadata(game, rows):
    rel = f"{game.data}/il2cpp_data/Metadata/global-metadata.dat"
    with open(game.source(rel), "rb") as f:
        b = bytearray(f.read())
    assert struct.unpack_from("<Ii", b, 0) == (0xFAB11BAF, 31), "global-metadata 版本不符"
    lit_off, lit_size, data_off = struct.unpack_from("<iIi", b, 8)
    for r in rows:
        entry = lit_off + r["index"] * 8
        assert 0 <= r["index"] < lit_size // 8
        length, index = struct.unpack_from("<Ii", b, entry)
        old = b[data_off + index:data_off + index + length].decode("utf-8")
        assert sha_text(old) == r["src_sha256"], f"程式字串原文不符: {r['index']}"
        # 新字串附加在檔尾，只改該筆索引，不移動其他資料
        while len(b) % 4:
            b.append(0)
        raw = r["zh"].encode("utf-8")
        struct.pack_into("<Ii", b, entry, len(raw), len(b) - data_off)
        b += raw
    write(game, rel, b)
    return rel


def build(game):
    shutil.rmtree(DIST, ignore_errors=True)
    ui, literals = read_jsonl("ui_zh_tw.jsonl"), read_jsonl("literals_zh_tw.jsonl")
    chars = {c for r in ui + literals for c in r["zh"]}
    by_file = collections.defaultdict(list)
    for r in ui:
        by_file[r["file"]].append(r)
    with open(os.path.join(PACK, "textures_zh_tw.json"), encoding="utf-8") as f:
        textures = collections.defaultdict(list)
        for entry in json.load(f):
            textures[entry["file"]].append(entry)
    for name in (*FONT_FILES, *textures):
        by_file.setdefault(name, [])

    gen = TypeTreeGenerator("2022.3.62f2", "AssetStudio")
    gen.load_local_game(game.root)
    built = []
    for name, rows in sorted(by_file.items()):
        print(f"建置 {name}（文字 {len(rows)}、貼圖 {len(textures[name])}）")
        if name.endswith(".bundle"):
            built.append(build_bundle(game, name, rows, chars, gen))
        else:
            built.append(build_serialized(game, name, rows, textures[name], chars, gen))
    built.append(build_metadata(game, literals))
    built = [b for b in built if b]
    with open(os.path.join(DIST, "build.json"), "w", encoding="utf-8") as f:
        json.dump({rel: sha_file(dist_path(rel)) for rel in built}, f, ensure_ascii=False, indent=1)
    print(f"完成：{len(built)} 個檔案，程式字串 {len(literals)} 筆")


def install(game):
    with open(os.path.join(DIST, "build.json"), encoding="utf-8") as f:
        built = json.load(f)
    man = game.manifest()
    # 全部檢查通過才開始寫入
    for rel, digest in built.items():
        assert sha_file(dist_path(rel)) == digest, f"建置檔損毀: {rel}"
        game.source(rel)
    stale = [rel for rel in man["files"] if rel not in built]
    if stale:
        sys.exit(f"先前安裝的檔案不在本次建置中，請先 restore：{stale}")
    for rel, digest in built.items():
        target, backup = os.path.join(game.root, rel), game.backup_path(rel)
        if rel not in man["files"]:
            os.makedirs(os.path.dirname(backup), exist_ok=True)
            shutil.copy2(target, backup)
            original = sha_file(backup)
            assert original == sha_file(target)
            man["files"][rel] = {"original_sha256": original, "installed_sha256": original}
        man["files"][rel]["previous_sha256"] = man["files"][rel]["installed_sha256"]
        man["files"][rel]["installed_sha256"] = digest
        os.makedirs(os.path.dirname(game.manifest_path), exist_ok=True)
        with open(game.manifest_path, "w", encoding="utf-8") as f:
            json.dump(man, f, ensure_ascii=False, indent=1)
        temp = os.path.join(game.root, BACKUP, "install.tmp")
        shutil.copyfile(dist_path(rel), temp)
        os.replace(temp, target)
    status(game)


def restore(game):
    man = game.manifest()
    if not man["files"]:
        sys.exit("沒有備份紀錄")
    for rel in man["files"]:
        backup = game.source(rel)
        target = os.path.join(game.root, rel)
        if backup != target and sha_file(target) != man["files"][rel]["original_sha256"]:
            shutil.copyfile(backup, target)
    status(game)


def status(game):
    man = game.manifest()
    if not man["files"]:
        print("未安裝")
        return
    count = collections.Counter()
    for rel, record in man["files"].items():
        current = sha_file(os.path.join(game.root, rel))
        state = ("原版" if current == record["original_sha256"]
                 else "已套用" if current == record["installed_sha256"] else "外部修改")
        count[state] += 1
        if state == "外部修改":
            print("外部修改:", rel)
    print(dict(count))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("build", "install", "restore", "status"))
    parser.add_argument("--game-dir")
    args = parser.parse_args()
    game = Game(args.game_dir or find_game())
    {"build": build, "install": install, "restore": restore, "status": status}[args.command](game)


if __name__ == "__main__":
    main()
