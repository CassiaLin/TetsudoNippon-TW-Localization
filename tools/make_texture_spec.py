"""產生貼圖譯文規格 translations/textures_zh_tw.json（只含座標、樣式、中文）。

用法: python -I make_texture_spec.py <textures/usage.json> <輸出json>
"""
import json
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from spec_extra import extra_spec  # noqa: E402

WHITE = [255, 255, 255]
BLACK = [0, 0, 0, 200]
YELLOW = [255, 236, 100]
OUTLINE = {"stroke": [2, [30, 30, 30, 220]]}


def op(box, text, size, color=WHITE, **kw):
    return dict(box=box, text=text, size=size, color=color, **kw)


def build_spec():
    spec = {}

    # 結果畫面
    big = dict(weight=800, slant=0.2, shadow=[3, 4, [60, 40, 50, 200]])
    pink, cyan = [[255, 255, 255], [255, 140, 140]], [[255, 255, 255], [185, 240, 255]]
    spec["result_01"] = [
        op([112, 109, 997, 236], "駕駛中止⋯⋯", 112, pink, **big),
        op([116, 313, 997, 432], "衝過停車位置⋯⋯", 104, pink, **big),
        op([251, 509, 845, 636], "區間完駛！", 112, cyan, **big),
    ]
    label = dict(weight=500, shadow=[1, 1, [0, 0, 0, 160]])
    spec["result_02"] = [
        op([19, 9, 129, 39], "到站時刻", 26, **label),
        op([19, 57, 130, 87], "停車位置", 26, **label),
        op([19, 103, 130, 135], "駕駛精度", 26, **label),
        op([7, 148, 141, 188], "完美！", 28, [255, 225, 0], weight=800, glow=[3, [200, 140, 0, 220]]),
    ]
    cells = lambda w, h, dx, dy, x, y, size, items: [
        op([x + c * dx, y + r * dy, x + c * dx + w, y + r * dy + h], t, size, clear="hfill", weight=600)
        for c, r, t in items]
    changed = [(0, 0, "準點"), (1, 0, "早到"), (2, 0, "晚點"), (1, 1, "未到"), (1, 2, "適當")]
    spec["result_03"] = cells(59, 28, 88, 48, 15, 10, 22, changed)
    spec["station_03"] = cells(37, 18, 64, 40, 15, 11, 16, changed)

    # 區間選擇
    spec["station_none"] = [op([2, 3, 190, 73], "未行駛", 56, [[235, 235, 235], [165, 165, 165]],
                               weight=800, shadow=[2, 2, BLACK])]
    spec["station_info"] = [
        op([48, 39, 142, 63], "到站時刻", 19, clear="hfill", align="left", weight=500),
        op([48, 83, 142, 107], "停車位置", 19, clear="hfill", align="left", weight=500),
    ]
    spec["station_start"] = [op([283, 15, 422, 54], "開始駕駛", 29, clear="hfill",
                                glow=[3, [0, 90, 220, 230]])]
    spec["station_title"] = [op([100, 0, 520, 74], "選擇行駛區間", 54, shadow=[2, 2, BLACK])]
    spec["station_train"] = [
        op([28, 427, 476, 470], "浪漫特快 GSE 70000型", 33, shadow=[2, 2, BLACK]),
        op([100, 477, 400, 518], "特急「箱根號」", 30, shadow=[2, 2, BLACK]),
        op([40, 531, 476, 570], "起點站：新宿　　終點站：箱根湯本", 23, weight=500, shadow=[1, 1, BLACK]),
    ]

    # 駕駛畫面
    spec["soukou_start_04"] = [
        op([15, 11, 73, 41], "開車", 27, clear="hfill"),
        op([103, 11, 161, 41], "到站", 27, clear="hfill"),
    ]
    spec["soukou_04"] = [
        op([5, 112, 118, 150], "目前時刻", 24, YELLOW, **OUTLINE),
        op([125, 112, 240, 150], "到站時刻", 24, **OUTLINE),
        op([248, 111, 405, 150], "超過停車位置", 23, **OUTLINE),
        op([5, 164, 162, 203], "距停車位置", 25, YELLOW, **OUTLINE),
    ]
    red_title = dict(weight=900, stroke=[2, [255, 255, 255, 60]], shadow=[2, 2, BLACK])
    spec["soukou_gameover_01"] = [
        op([106, 116, 268, 151], "異常駕駛！！", 26, [235, 0, 0], align="left", **red_title),
        op([60, 154, 270, 184], "請提高速度", 19, weight=500, **OUTLINE),
        op([79, 215, 292, 251], "超過速限！！", 28, [235, 0, 0], align="left", **red_title),
        op([41, 255, 292, 284], "啟動緊急煞車", 19, weight=500, **OUTLINE),
    ]
    warn = dict(weight=600, stroke=[2, [150, 0, 0, 220]])
    spec["soukou_gameover_03_1"] = [
        op([80, 118, 350, 151], "請重置警醒裝置", 20, **warn),
        op([80, 151, 350, 184], "或操作任一機器！", 20, **warn),
    ]
    spec["soukou_gameover_worn"] = [
        op([48, 4, 497, 36], "下次「異常駕駛・超過速限」即中止駕駛！", 20, clear="hfill",
           weight=600, shadow=[1, 1, BLACK])]
    spec["soukou_name_base"] = [
        op([37, 7, 80, 52], "下站", 19, clear="hfill", **OUTLINE)]
    spec["soukou_passingstation"] = [
        op([12, 8, 179, 72], "通過站", 52, clear="hfill", weight=800)]
    spec["soukou_stopstation"] = [
        op([8, 9, 232, 95], "停車站", 66, clear="hfill", weight=800)]
    spec["soukou_waiting"] = [
        op([73, 3, 278, 43], "等待開車中", 31, clear="hfill", shadow=[1, 1, [0, 60, 100, 200]])]
    spec["soukou_time_01"] = [
        op([270, 70, 432, 165], "剩餘", 68, clear="hfill", weight=500, shadow=[2, 2, BLACK])]
    spec["teisokuGSE"] = [
        op([8, 9, 122, 41], "定速運轉", 26, [0, 160, 240], clear="hfill"),
        op([8, 56, 122, 88], "定速運轉", 26, [60, 40, 34], clear="hfill"),
    ]
    spec["soukou_sign_05"] = [
        op([325, 0, 395, 21], "預告・呼喚", 13, clear="vcopy", sample_y=30, top=9,
           stroke=[2, [20, 20, 20, 255]])]
    spec["BrakeNotchUI_common_Caption"] = [
        op([18, 6, 94, 34], "煞車", 20, [255, 95, 20], weight=500),
        op([138, 3, 192, 28], "加速", 20, [255, 95, 20], weight=500),
    ]
    spec["BrakeNotchUI_70000_Mascon"] = [
        op([27, 9, 83, 28], "緊急", 17, [225, 150, 150], clear="hfill", weight=800),
        op([135, 9, 195, 28], "緊急", 17, clear="hfill", weight=800),
    ]
    dark, green = [45, 42, 40], [0, 135, 60]
    spec["drivingcurve_guide"] = [
        dict(box=[55, 46, 566, 122], clear="solid", sample=[50, 120], size=58, weight=800,
             spans=[["配合", dark], ["綠色的線", green]]),
        op([55, 122, 566, 196], "行駛吧！", 60, dark, clear="solid", sample=[50, 120], weight=800),
    ]

    # 操作說明圖（座標以裁切區左上 (255,295) 為基準）
    def key(box, text, size, desc=False):
        x0, y0, x1, y1 = box
        style = dict(weight=500, color=[225, 225, 230]) if desc else dict(weight=800, glow=[2, [0, 110, 255, 255]])
        return dict(box=[x0 + 255, y0 + 295, x1 + 255, y1 + 295], text=text, size=size, align="left",
                    color=style.pop("color", WHITE), **style)

    spec["soukou_keymap"] = [
        key([868, 0, 990, 36], "暫停", 24),
        key([1116, 89, 1380, 124], "坡道起步按鈕", 24),
        key([1116, 128, 1440, 154], "開車時按住此鈕並推入加速段，", 17, True),
        key([1116, 154, 1440, 181], "可減少倒溜的影響。", 17, True),
        key([1154, 198, 1330, 234], "到站信號", 24),
        key([1154, 240, 1456, 266], "停在停車範圍±10m以內，", 17, True),
        key([1154, 266, 1456, 292], "送出到站信號即完成到站。", 17, True),
        key([1116, 311, 1330, 345], "警醒裝置重置", 24),
        key([1116, 353, 1300, 386], "電笛・氣笛", 24),
        key([1116, 387, 1450, 414], "鳴放電笛（長按則電笛與氣笛齊鳴）。", 17, True),
        key([184, 464, 400, 501], "輕踩：電笛", 24),
        key([184, 506, 400, 543], "重踩：氣笛", 24),
        key([530, 433, 735, 468], "上：煞車", 24),
        key([530, 475, 735, 512], "下：加速（力行）", 24),
        key([806, 433, 1060, 469], "切換景觀影像色調", 24),
        key([806, 493, 1060, 529], "切換距離單位", 24),
        key([806, 553, 1060, 588], "音樂喇叭", 24),
        key([806, 589, 1300, 610], "按下鳴放一輪。鳴放中再按一次即停止。", 16, True),
    ]
    return spec


def main():
    usage, out = sys.argv[1:3]
    index = json.load(open(usage, encoding="utf-8"))
    def find(name):
        matches = [r for r in index if r["name"] == name and r["file"].endswith(".assets")]
        assert len(matches) == 1, (name, len(matches))
        return matches[0]

    def sprites(name):
        r = find(name)
        return [[x, r["h"] - y - h, x + w, r["h"] - y] for _, x, y, w, h in r["sprites"]]

    spec = build_spec()
    spec.update(extra_spec(sprites))
    result = []
    for name, ops in spec.items():
        r = find(name)
        entry = {"file": r["file"], "path_id": r["path_id"], "name": name, "size": [r["w"], r["h"]], "ops": ops}
        refs = {n: find(n)["path_id"] for op in ops for n in op.get("refs", [])}
        if refs:
            entry["refs"] = refs
        result.append(entry)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    print("textures", len(result), "ops", sum(len(r["ops"]) for r in result))


if __name__ == "__main__":
    main()
