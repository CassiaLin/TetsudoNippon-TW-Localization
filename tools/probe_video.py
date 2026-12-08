"""找出 VideoClip 與大型 bundle 的內容。用法: python -I probe_video.py <data_dir> <inventory.json>"""
import json, os, sys
import UnityPy
data, inv = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8"))
for f, r in inv["assets"].items():
    if r["types"].get("VideoClip"):
        for o in UnityPy.load(os.path.join(data, f)).objects:
            if o.type.name == "VideoClip":
                v = o.parse_as_object()
                print("assets", f, v.m_Name, v.Width, "x", v.Height, v.m_FrameCount, "frames", v.m_ExternalResources.m_Size >> 20, "MB")
sizes = sorted(inv["skipped"].items(), key=lambda kv: kv[1])
print("big bundles MB:", [s >> 20 for _, s in sizes])
bdir = os.path.join(data, "StreamingAssets", "aa", "StandaloneWindows64")
for name, size in sizes[:2]:
    env = UnityPy.load(os.path.join(bdir, name))
    types = {}
    for o in env.objects:
        types[o.type.name] = types.get(o.type.name, 0) + 1
        if o.type.name == "VideoClip":
            v = o.parse_as_object()
            print(name, v.m_Name, v.Width, "x", v.Height, v.m_FrameCount, "frames", v.m_ExternalResources.m_Size >> 20, "MB", v.m_ExternalResources.m_Source)
    print(name, types)
