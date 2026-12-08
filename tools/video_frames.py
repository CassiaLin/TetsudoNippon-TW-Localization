"""從 VideoClip 均勻抽格並拼圖（僅供本機分析）。用法: python -I video_frames.py <data_dir> <inventory.json> <out_dir>"""
import json, os, subprocess, sys
import imageio_ffmpeg, UnityPy
from PIL import Image, ImageDraw

data, inv, out = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8")), sys.argv[3]
bdir = os.path.join(data, "StreamingAssets", "aa", "StandaloneWindows64")
os.makedirs(out, exist_ok=True)
ff = imageio_ffmpeg.get_ffmpeg_exe()
sizes = sorted(inv["skipped"].items(), key=lambda kv: kv[1])


def sheet(label, clip, source_args, count):
    dur = clip.m_FrameCount / clip.m_FrameRate
    tiles = []
    for i in range(count):
        t = dur * (i + 0.5) / count
        png = os.path.join(out, "_f.png")
        subprocess.run([ff, "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", source_args, "-frames:v", "1",
                        "-vf", "scale=640:-1", png], check=True)
        tiles.append((t, Image.open(png).copy()))
    w, h = tiles[0][1].size
    canvas = Image.new("RGB", (w * 3, h * ((count + 2) // 3)))
    d = ImageDraw.Draw(canvas)
    for i, (t, im) in enumerate(tiles):
        canvas.paste(im, ((i % 3) * w, (i // 3) * h))
        d.text(((i % 3) * w + 4, (i // 3) * h + 4), f"{label} {t:.0f}s", fill=(255, 255, 0))
    canvas.save(os.path.join(out, f"{label}.jpg"), quality=90)
    os.remove(png)
    print(label, f"{dur:.0f}s", clip.Width, clip.Height)


# 非 bundle: 直接用 subfile 協定讀 .resource 內的片段
for o in UnityPy.load(os.path.join(data, "sharedassets2.assets")).objects:
    if o.type.name == "VideoClip":
        c = o.parse_as_object()
        r = c.m_ExternalResources
        path = os.path.join(data, os.path.basename(r.m_Source)).replace("\\", "/")
        if c.m_Name in ("zuiki_start_01_hd", "zuiki_main_over_01_hd"):
            sheet(c.m_Name, c, f"subfile,,start,{r.m_Offset},end,{r.m_Offset + r.m_Size},,:{path}", 9)

# 大 bundle: 列出名稱，抽最小的主線影片
for name, size in sizes[12:13]:
    env = UnityPy.load(os.path.join(bdir, name))
    for o in env.objects:
        if o.type.name == "VideoClip":
            c = o.parse_as_object()
            r = c.m_ExternalResources
            from UnityPy.helpers.ResourceReader import get_resource_data
            tmp = os.path.join(out, "_clip.mp4")
            with open(tmp, "wb") as f:
                f.write(get_resource_data(r.m_Source, o.assets_file, r.m_Offset, r.m_Size))
            sheet(c.m_Name, c, tmp, 12)
            os.remove(tmp)
