"""把缺少的字補進 CID-keyed CFF 字型（附加在尾端，不改動既有字形編號）。"""
import io

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

_donors = {}


def donor(path, weight):
    """OFL 的 Noto Sans TC 可變字型，依原字型粗細取實例。"""
    if (path, weight) not in _donors:
        f = TTFont(path)
        if "fvar" in f:
            f = instantiateVariableFont(f, {"wght": weight})
        _donors[(path, weight)] = f
    return _donors[(path, weight)]


def patch(data, chars, donor_path):
    """回傳 (新字型位元組, 實際補上的字)。沒有缺字時原樣回傳。"""
    font = TTFont(io.BytesIO(data), recalcBBoxes=False, recalcTimestamp=False)
    cmap = font.getBestCmap()
    missing = sorted(c for c in set(chars) if ord(c) > 0x7F and ord(c) not in cmap)
    if not missing:
        return data, ""
    font.ensureDecompiled()
    src = donor(donor_path, min(900, max(100, font["OS/2"].usWeightClass)))
    src_cmap, src_glyphs = src.getBestCmap(), src.getGlyphSet()

    td = font["CFF "].cff.topDictIndex[0]
    strings = td.CharStrings
    ref = cmap[ord("一")]
    fd_index = td.FDSelect[font.getGlyphID(ref)]
    private = td.FDArray[fd_index].Private
    order = list(font.getGlyphOrder())
    next_cid = max(int(n[3:]) for n in order if n.startswith("cid")) + 1

    for ch in missing:
        sname = src_cmap[ord(ch)]  # 缺字時直接 KeyError，不默默略過
        width = src["hmtx"][sname][0]
        enc_width = None if width == private.defaultWidthX else width - private.nominalWidthX
        pen = T2CharStringPen(enc_width, src_glyphs)
        src_glyphs[sname].draw(pen)
        bounds = BoundsPen(src_glyphs)
        src_glyphs[sname].draw(bounds)
        xmin, _, _, ymax = bounds.bounds

        name = f"cid{next_cid:05d}"
        next_cid += 1
        cs = pen.getCharString(private=private, globalSubrs=td.GlobalSubrs)
        strings.charStringsIndex.append(cs)
        strings.charStrings[name] = len(strings.charStringsIndex) - 1
        order.append(name)
        if td.charset is not font.glyphOrder:
            td.charset.append(name)
        td.FDSelect.gidArray.append(fd_index)
        font["hmtx"].metrics[name] = (width, int(xmin))
        font["vmtx"].metrics[name] = (font["head"].unitsPerEm, max(0, int(880 - ymax)))
        for table in font["cmap"].tables:
            if table.isUnicode() and table.format in (4, 12):
                table.cmap[ord(ch)] = name

    font.setGlyphOrder(order)
    font._reverseGlyphOrderDict = {n: i for i, n in enumerate(order)}
    td.charset = order
    td.CIDCount = max(td.CIDCount, next_cid)
    font["maxp"].numGlyphs = len(order)
    out = io.BytesIO()
    font.save(out, reorderTables=False)
    result = out.getvalue()

    check = TTFont(io.BytesIO(result))
    new_cmap = check.getBestCmap()
    assert all(ord(c) in new_cmap for c in missing)
    assert check.getGlyphOrder()[: len(order) - len(missing)] == order[: len(order) - len(missing)]
    assert all(new_cmap[k] == v for k, v in cmap.items())
    return result, "".join(missing)
