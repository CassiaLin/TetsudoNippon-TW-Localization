"""依規格在原貼圖上重繪文字。只改指定方框內的像素。

op 欄位:
  box   [x0,y0,x1,y1] 左上原點
  clear transparent | hfill（左右邊界內插）| solid（取 sample 座標顏色）| vcopy（取 sample_y 列）
        | darkest（與 refs 同版面貼圖逐像素取最暗值，去除白色浮水印）
        | vfill（上下邊界內插）| erode（最小值濾波加模糊，清掉殘留亮點）
  color "auto" = 取原方框內與底色差異最大的顏色
  text, color（單色或 [上色, 下色] 漸層）, size, weight, align(center|left)
  stroke [寬, 顏色], glow [半徑, 顏色], shadow [dx, dy, 顏色], slant
  spans  [[文字, 顏色], ...] 同一行多色
"""
import os

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fonts")
FONT = os.path.join(FONTS, "NotoSansTC-VF.ttf")
FALLBACK = os.path.join(FONTS, "NotoSansJP-VF.ttf")
_cmap = None


def font(size, weight, text=""):
    """Noto Sans TC 缺字時（例如「狛」）整段改用 Noto Sans JP。"""
    global _cmap
    if _cmap is None:
        _cmap = set(TTFont(FONT).getBestCmap())
    missing = any(ord(c) not in _cmap for c in text if c.strip())
    f = ImageFont.truetype(FALLBACK if missing else FONT, size)
    f.set_variation_by_axes([weight])
    return f


def clear(img, op, refs=None):
    x0, y0, x1, y1 = op["box"]
    mode = op.get("clear", "transparent")
    px = img.load()
    if mode == "transparent":
        img.paste((0, 0, 0, 0), (x0, y0, x1, y1))
    elif mode == "solid":
        img.paste(img.getpixel(tuple(op["sample"])), (x0, y0, x1, y1))
    elif mode == "hfill":
        for y in range(y0, y1):
            a, b = px[x0 - 1, y], px[x1, y]
            for x in range(x0, x1):
                t = (x - x0 + 1) / (x1 - x0 + 1)
                px[x, y] = tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(4))
    elif mode == "vcopy":
        row = img.crop((x0, op["sample_y"], x1, op["sample_y"] + 1))
        for y in range(y0, y1):
            if y >= op.get("top", y0):
                img.paste(row, (x0, y))
            else:
                img.paste((0, 0, 0, 0), (x0, y, x1, y + 1))
    elif mode == "vfill":
        for x in range(x0, x1):
            a, b = px[x, y0 - 1], px[x, y1]
            for y in range(y0, y1):
                t = (y - y0 + 1) / (y1 - y0 + 1)
                px[x, y] = tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(4))
    elif mode == "erode":
        region = img.crop((x0, y0, x1, y1))
        img.paste(region.filter(ImageFilter.MinFilter(21)).filter(ImageFilter.GaussianBlur(6)), (x0, y0))
    elif mode == "darkest":
        crops = [refs[n].convert("RGBA").crop((x0, y0, x1, y1)).tobytes() for n in op["refs"]]
        crops.append(img.crop((x0, y0, x1, y1)).tobytes())
        mid = bytes(map(min, zip(*crops)))
        img.paste(Image.frombytes("RGBA", (x1 - x0, y1 - y0), mid), (x0, y0))
    else:
        raise ValueError(mode)


def auto_color(original, op):
    x0, y0, x1, y1 = op["box"]
    bg = original.getpixel(tuple(op.get("sample", (x0, y0))))
    pixels = list(original.crop((x0, y0, x1, y1)).getdata())
    pixels.sort(key=lambda p: sum((p[i] - bg[i]) ** 2 for i in range(3)), reverse=True)
    # 略過最極端的少數雜點
    return list(pixels[len(pixels) // 50][:3])


def solid_layer(size, mask, color):
    layer = Image.new("RGBA", size, tuple(color[:3]) + (0,))
    alpha = color[3] if len(color) > 3 else 255
    layer.putalpha(mask.point(lambda v: v * alpha // 255))
    return layer


def draw_text(img, op):
    x0, y0, x1, y1 = op["box"]
    w, h = x1 - x0, y1 - y0
    spans = op.get("spans") or [[op["text"], op["color"]]]
    text = "".join(s[0] for s in spans)
    stroke_w = op.get("stroke", [0, None])[0]
    slant = op.get("slant", 0)
    size = op["size"]
    # 超出方框時自動縮小，避免裁切
    while True:
        f = font(size, op.get("weight", 700), text)
        left, top, right, bottom = f.getbbox(text, stroke_width=stroke_w)
        if (right - left + slant * (bottom - top) <= w - 2 and bottom - top <= h) or size <= 8:
            break
        size -= 1
    tw, th = right - left, bottom - top
    ox = (w - tw) // 2 if op.get("align", "center") == "center" else 1 + stroke_w
    ox, oy = ox - left, (h - th) // 2 - top

    def mask_of(piece, offset, stroke=0):
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).text((ox + offset, oy), piece, font=f, fill=255, stroke_width=stroke, stroke_fill=255)
        if slant:
            m = m.transform(m.size, Image.AFFINE, (1, slant, -slant * h / 2, 0, 1, 0), Image.BICUBIC)
        return m

    full = mask_of(text, 0, stroke_w)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if "shadow" in op:
        dx, dy, color = op["shadow"]
        shifted = Image.new("L", (w, h), 0)
        shifted.paste(full, (dx, dy))
        layer.alpha_composite(solid_layer((w, h), shifted.filter(ImageFilter.GaussianBlur(1)), color))
    if "glow" in op:
        radius, color = op["glow"]
        glow = full.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(radius))
        layer.alpha_composite(solid_layer((w, h), glow.point(lambda v: min(255, v * 2)), color))
    if stroke_w:
        layer.alpha_composite(solid_layer((w, h), full, op["stroke"][1]))
    offset = 0
    for piece, color in spans:
        mask = mask_of(piece, offset)
        if isinstance(color[0], list):  # 垂直漸層
            a, b = color
            grad = Image.new("RGBA", (w, h))
            gd = ImageDraw.Draw(grad)
            for y in range(h):
                t = min(1, max(0, (y - h * 0.25) / (h * 0.6)))
                gd.line((0, y, w, y), fill=tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,))
            grad.putalpha(mask)
            layer.alpha_composite(grad)
        else:
            layer.alpha_composite(solid_layer((w, h), mask, color))
        offset += f.getlength(piece)
    img.alpha_composite(layer, (x0, y0))


def redraw(original, ops, refs=None):
    original = original.convert("RGBA")
    img = original.copy()
    ops = [dict(op, color=auto_color(original, op)) if op.get("color") == "auto" else op for op in ops]
    # 先全部清除再繪字，避免後清除蓋掉前面的字
    for op in ops:
        clear(img, op, refs)
    for op in ops:
        if op.get("text") or op.get("spans"):
            draw_text(img, op)
    return img
