# 檔案分析筆記（2026-12-08，Steam build 23042520）

## 基本結構
- Unity 2022.3.62f2、IL2CPP（global-metadata 版本 31）、Addressables。
- `*_Data/StreamingAssets/aa/StandaloneWindows64`：550 個 bundle，約 80 GiB；其中 36 個大檔約 78 GiB。
- 影片：`sharedassets2.resource` 內 3 支，大型 bundle 推定為其餘影片（只開過 3 個確認是 VideoClip）。
- 沒有 TextAsset。

## 文字來源
| 來源 | 內容 | 本機抽取結果 |
|---|---|---|
| MonoBehaviour（TMP、ItemDesc、OptionItem、DeviceCheck、Manager） | 選單、選項說明、對話框 | `workspace/strings_raw.jsonl` |
| MonoBehaviour（RouteParamList） | 站名、假名 | 同上 |
| `il2cpp_data/Metadata/global-metadata.dat` 字串常值 | 提示訊息、模式說明；也含錯誤與除錯訊息 | `workspace/metadata_ja.json`（225 筆） |
| 貼圖 | 提示字幕條、結果畫面、站名牌、操作圖解、選項標籤等 | `workspace/textures/` |
| AnnounceCallData、SoundData | 內部標籤與時間點，非字幕 | 不需翻譯 |

- 解析 MonoBehaviour 要用 TypeTreeGeneratorAPI 的 `AssetStudio` 後端（預設 `AssetsTools` 後端會全部失敗）。
- 仍有少數元件解析失敗（約 28 / 2577），尚未追查。
- 部分貼圖與字串疑似街機版殘留（攤位編號、排行榜、名字登錄、除錯選單），需實機確認是否用到。

## 字型
TMP 字型：`rodin`（含 Fallback）、`kakugo`、`marugo`、`FOT-SkipPro-B`。圖集看起來只收用到的字元，繁中需要重建（Noto Sans TC）。

## 影片字幕
抽查 3 支影片共 30 格（2 支主選單背景、1 支起動片段），沒有燒錄字幕。實際駕駛路段影片尚未逐支檢查。

## 工具
`tools/`：`inventory.py`、`summarize.py`、`export_textures.py`、`dump_strings.py`、`string_stats.py`、`metadata_strings.py`、`probe_video.py`、`video_frames.py`。
環境：`.venv`（UnityPy 1.25.4、TypeTreeGeneratorAPI 0.0.10、imageio-ffmpeg）。
`workspace/` 含遊戲原文與素材，只留本機，不可公開。

## 第一版建置（2026-12-08）
- 流程：`tools/list_text.py` → 本機譯文 `workspace/zh_*.json` → `tools/export_pack.py`、`tools/make_texture_spec.py` → `tools/qa.py` → `twmod.py build/install`。
- 已實機確認：改過的 level 檔可載入。未確認：bundle、貼圖、補字字型、程式字串。
- Addressables 550 筆 CRC 皆為 0。
- TMP 字型多為動態字型；缺字以 `tools/fontpatch.py` 附加到原 CFF 字型尾端。
- 程式字串只翻完整訊息；站名、分類名等可能是內部識別字，未動。
- 第二批（同日）：站名、站名牌、儀表螢幕、標題標誌、選項標籤、除錯選單文字已翻；建置 24 個檔案。
- 未翻：sharedassets1 的街機版貼圖（被 S4_Simulatior 場景資料引用，是否顯示未知）、eea0 bundle 的 soukou_keymap 圖、`end` 結束畫面與「待機画面」圖、語音。
