"""站名、車上儀表螢幕、標誌與選項標籤的重繪規格。"""

# 依 soukou_name_text 圖集由左至右、由上至下的順序（臺灣正體寫法）
STATIONS = """
新宿 南新宿 參宮橋 代代木八幡 代代木上原 東北澤 下北澤
世田谷代田 梅丘 豪德寺 經堂 千歲船橋 祖師谷大藏 成城學園前
喜多見 狛江 和泉多摩川 登戶 向丘遊園 生田 讀賣樂園前
百合丘 新百合丘 柿生 鶴川 玉川學園前 町田 相模大野
小田急相模原 相武台前 座間 海老名 厚木 本厚木 愛甲石田
伊勢原 鶴卷溫泉 東海大學前 秦野 澀澤 新松田 開成
栢山 富水 螢田 足柄 小田原 箱根板橋 風祭
入生田 箱根湯本 東林間 中央林間 南林間 鶴間 大和
櫻丘 高座澀谷 長後 湘南台 六會日大前 善行 藤澤本町
藤澤 本鵠沼 鵠沼海岸 片瀨江之島 五月台 栗平 黑川
春日野 小田急永山 小田急多摩中心 唐木田
""".split()

WHITE, BLACK, DARK, BROWN = [255, 255, 255], [0, 0, 0], [30, 30, 30], [95, 55, 25]
SHADOW = [0, 0, 0, 220]


def op(box, text, size, color=WHITE, **kw):
    return dict(box=box, text=text, size=size, color=color, **kw)


def wipe(box, **kw):
    return dict(box=box, **kw)


def solid(box, text, size, color="auto", **kw):
    """以方框左上角顏色填底。"""
    kw.setdefault("sample", box[:2])
    return op(box, text, size, color, clear="solid", **kw)


def extra_spec(sprites):
    """sprites(name) 回傳該貼圖 sprite 的左上原點方框清單。"""
    spec = {}

    # 駕駛畫面站名圖集（移除假名）
    boxes = sorted(sprites("soukou_name_text"), key=lambda b: (b[1], b[0]))
    assert len(boxes) == len(STATIONS), (len(boxes), len(STATIONS))
    spec["soukou_name_text"] = [
        op(b, name, 27, weight=700, stroke=[2, [20, 20, 20, 200]]) for b, name in zip(boxes, STATIONS)]

    # 開車畫面站名（漢字與假名版本都改成中文）
    starts = ["新　宿", "新百合丘", "相模大野", "本厚木", "秦　野", "小田原", "箱根湯本"]
    for i, name in enumerate(starts, 1):
        color = BROWN if i == 7 else [35, 35, 35]
        for suffix in ("", "_02"):
            spec[f"soukou_start_name_{i:02d}{suffix}"] = [op([0, 0, 390, 80], name, 44, color)]

    # 站名牌
    signs = {
        "oh01": ("新宿", [([101, 223, 232, 250], "代代木上原", "left")], None),
        "oh23": ("新百合丘", [([604, 223, 697, 250], "百合丘", "center")], [243, 72, 528, 128]),
        "oh28": ("相模大野", [], None),
        "oh34": ("本厚木", [], None),
        "oh39": ("秦野", [([101, 223, 175, 250], "澀澤", "left"), ([585, 223, 697, 250], "東海大學前", "center")], None),
        "oh47": ("小田原", [], None),
    }
    for key, (name, neighbours, big) in signs.items():
        ops = [op([272, 223, 492, 265], name, 31, DARK, clear="hfill")]
        if key in ("oh01", "oh39"):
            ops.append(wipe([98, 223, 105, 250], clear="vfill"))
        for box, text, align in neighbours:
            ops.append(op(box, text, 20, DARK, clear="vfill", align=align, weight=600))
        if big:
            ops.append(op(big, name, 52, DARK, clear="hfill", weight=800))
        spec[f"station_sign_{key}"] = ops
    spec["station_sign_oh51"] = [
        op([72, 204, 168, 232], "塔之澤", 22, BROWN, clear="hfill"),
        wipe([72, 232, 168, 247], clear="hfill"),
        op([262, 203, 500, 238], "箱根湯本", 31, BROWN, clear="hfill"),
        wipe([598, 232, 686, 247], clear="hfill"),
    ]

    # 暫停畫面與區間選擇的站名
    pause = dict(weight=800, glow=[3, SHADOW], align="left")
    spec["pause_01"] = [
        op([262, 5, 488, 66], "新百合丘", 40, **pause),
        op([14, 77, 242, 138], "新百合丘", 40, **pause),
    ]
    spec["station_name_01"] = [op([285, 28, 478, 76], "新百合丘", 33, BLACK, weight=800)]
    spec["station_name_02"] = [op([48, 28, 242, 76], "新百合丘", 33, BLACK, weight=800)]
    # 先與其他區間背景取最暗值去浮水印，再抹掉殘點，最後寫上新字
    others = [f"station_back_{i:02d}" for i in (1, 3, 4, 5, 6)]
    spec["station_back_02"] = [
        dict(box=[1000, 780, 1890, 1015], clear="darkest", refs=others,
             text="新百合丘", size=140, color=[255, 255, 255, 90], weight=800),
        wipe([1580, 810, 1850, 975], clear="erode"),
    ]

    # 選項標籤圖
    labels = ["指認呼喚語音", "資訊畫面的理想速度", "駕駛中畫面資訊位置", "駕駛中的景色色調", "顯示車門動畫",
              "警醒裝置(EB)", "停用直接退段", "行駛與車輛環境音", "車內廣播", "指認呼喚", "遊戲效果音",
              "BGM", "螢幕模式", "解析度"]
    spec["option_select_02"] = [
        op([18, max(0, 1 + 68 * i), 414, min(952, 61 + 68 * i)], t, 33, align="left", weight=400, glow=[3, SHADOW])
        for i, t in enumerate(labels)]

    # 標題標誌
    spec["title_logo"] = [
        wipe([0, 0, 800, 70]), wipe([0, 140, 345, 215]), wipe([455, 140, 800, 215]),
        op([0, 16, 800, 64], "群眾募資・延伸目標贈品軟體", 34, [255, 235, 0], weight=800, shadow=[3, 3, SHADOW]),
        op([0, 68, 800, 155], "鐵道日本！限定特別版", 70, weight=900, shadow=[4, 4, SHADOW]),
        op([0, 212, 800, 338], "列車駕駛控制器", 108, weight=900, shadow=[5, 5, SHADOW]),
    ]

    # 儀表盤燈號
    lamp = lambda box, text, size=44: solid(box, text, size, weight=400)
    on_off = lambda box, text, color, size=40: op(box, text, size, color, weight=500)
    spec["tex_90_gse"] = [
        lamp([660, 153, 872, 212], "緊急運轉", 45),
        lamp([243, 281, 458, 336], "平交道防護", 42),
        lamp([250, 424, 450, 480], "P 未 設", 46),
        lamp([250, 496, 450, 552], "無 號 誌", 46),
        lamp([250, 569, 450, 625], "站 防 護", 46),
        lamp([248, 640, 452, 695], "P地上感應子", 40),
        lamp([213, 712, 485, 767], "TASC運轉"),
        lamp([190, 784, 508, 840], "TASC控制中"),
        lamp([168, 855, 533, 912], "TASC煞車"),
        on_off([201, 1313, 493, 1366], "速限曲線接近", [28, 28, 28]),
        on_off([201, 1381, 493, 1434], "速限曲線接近", [255, 130, 0]),
        on_off([249, 1450, 444, 1502], "定速運轉", [28, 28, 28]),
        on_off([249, 1518, 444, 1570], "定速運轉", [0, 160, 255]),
        on_off([249, 1586, 441, 1637], "直列弱磁", [28, 28, 28]),
        on_off([249, 1654, 441, 1705], "直列弱磁", [0, 160, 255]),
        solid([536, 1042, 642, 1098], "緊急", 44, WHITE),
        on_off([664, 1045, 756, 1093], "緊急", [28, 28, 28]),
    ]

    # 車上螢幕：運轉資訊
    screen = lambda box, text, size, **kw: solid(box, text, size, weight=500, **kw)
    spec["tex_91_gse"] = [
        screen([32, 90, 130, 121], "里程", 28, align="left"),
        screen([1514, 36, 1596, 106], "", 28),
        screen([1514, 38, 1596, 72], "畫面", 29),
        screen([1514, 72, 1596, 106], "選擇", 29),
        screen([173, 147, 420, 182], "運轉資訊", 34, sample=[150, 165]),
        screen([222, 364, 290, 400], "車門", 28),
        screen([182, 606, 440, 642], "馬達電流（A）", 28),
        screen([36, 874, 186, 910], "司機員", 29),
        screen([36, 910, 186, 944], "選單", 29),
        screen([228, 874, 380, 910], "列車長", 29),
        screen([228, 910, 380, 944], "資訊畫面", 29),
        screen([422, 890, 575, 930], "車次設定", 29),
        screen([32, 1047, 150, 1075], "關", 27),
        screen([278, 1093, 404, 1122], "抑速運轉", 27),
        screen([28, 1446, 363, 1476], "防溜煞車作動中", 28),
        screen([718, 1037, 1134, 1084], "新百合丘", 40),
        screen([1160, 1037, 1576, 1084], "新百合丘", 40),
    ]

    # 車上螢幕：開關設定
    left = lambda box, text: screen(box, text, 30, align="left")
    spec["tex_92_gse"] = [
        screen([178, 64, 550, 108], "開 關 設 定", 36),
        screen([1514, 38, 1596, 72], "畫面", 29),
        screen([1514, 72, 1596, 106], "選擇", 29),
        left([52, 186, 245, 224], "呼叫列車長"),
        left([52, 296, 245, 334], "再生煞車"),
        left([52, 406, 245, 444], "抑壓煞車"),
        left([52, 516, 245, 554], "直列弱磁"),
        left([52, 626, 212, 664], "防霧玻璃"),
        left([790, 184, 1000, 222], "單元開放"),
        left([790, 294, 1075, 332], "煞車不緩解開放"),
        left([790, 404, 960, 442], "緊急高加速"),
        left([790, 514, 1105, 552], "防溜煞車解除"),
        screen([422, 295, 498, 333], "再生", 30),
        screen([405, 761, 518, 800], "7號車", 31),
        screen([568, 761, 674, 800], "1號車", 31),
        left([52, 764, 366, 802], "駕駛室　空調開關"),
        left([52, 864, 320, 900], "駕駛室　室溫（℃）"),
        left([50, 912, 320, 948], "冷氣基準溫度（℃）"),
        left([498, 912, 690, 948], "冷氣補正溫度"),
        screen([1183, 874, 1352, 908], "基準溫度", 29),
        screen([1183, 908, 1352, 940], "補正設定", 29),
    ]
    return spec
