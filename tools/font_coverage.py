"""檢查遊戲內附字型缺哪些譯文用字。用法: python -I font_coverage.py <data_dir> <譯文json>..."""
import io, json, os, sys
import UnityPy
from fontTools.ttLib import TTFont
data = sys.argv[1]
chars = {c for p in sys.argv[2:] for v in json.load(open(p, encoding="utf-8")).values() for c in v if ord(c) > 0x7f}
print("distinct non-ascii chars", len(chars))
for fn in ("resources.assets", "sharedassets0.assets"):
    for o in UnityPy.load(os.path.join(data, fn)).objects:
        if o.type.name == "Font":
            f = o.parse_as_object()
            cmap = TTFont(io.BytesIO(bytes(f.m_FontData)), fontNumber=0).getBestCmap()
            miss = sorted(c for c in chars if ord(c) not in cmap)
            print(f.m_Name, "missing", len(miss), "".join(miss))
