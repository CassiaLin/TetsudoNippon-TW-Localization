"""列出 IL2CPP global-metadata.dat 字串常值中的日文。用法: python -I metadata_strings.py <global-metadata.dat> <輸出json>"""
import json, re, struct, sys
b = open(sys.argv[1], "rb").read()
magic, version, lit_off, lit_size, data_off, data_size = struct.unpack_from("<IiiIiI", b, 0)
assert magic == 0xFAB11BAF
jp = re.compile(r"[぀-ヿ㐀-鿿]")
out = []
for i in range(lit_size // 8):
    length, index = struct.unpack_from("<Ii", b, lit_off + i * 8)
    s = b[data_off + index:data_off + index + length].decode("utf-8", "replace")
    if jp.search(s):
        out.append({"index": i, "ja": s})
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("metadata version", version, "japanese literals", len(out), "chars", sum(len(o["ja"]) for o in out))
print([o["ja"].replace("\n", "\n")[:30] for o in out[:60]])
