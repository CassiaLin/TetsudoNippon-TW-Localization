# 開發模式（譯者指南）

想改用詞、補翻漏掉的地方，或做成其他語言，都可以用開發模式。不需要自行安裝 Python。

> `workspace/` 資料夾裡有遊戲原文與原始圖片，**只能自己使用，請勿上傳或散布**。

## 快速開始
在本資料夾開啟「命令提示字元」，或直接雙擊 `Dev_TW_Mod.bat`。

```bat
Dev_TW_Mod.bat extract          :: 1. 抽出原文對照檔與原始貼圖
:: 2. 用文字編輯器修改 workspace\dev\*.jsonl 的 zh 欄位
Dev_TW_Mod.bat import           :: 3. 併回 translations\
Dev_TW_Mod.bat qa               :: 4. 檢查
Dev_TW_Mod.bat preview          :: 5. 看圖片改前改後（改圖片時）
Dev_TW_Mod.bat build            :: 6. 建置
Dev_TW_Mod.bat install          :: 7. 安裝（請先關閉遊戲）
```

找不到遊戲時，在指令後加 `--game-dir "遊戲資料夾"`。要退回原版用 `Dev_TW_Mod.bat restore`。

## 文字：`workspace\dev\`
| 檔案 | 內容 |
|---|---|
| `ui.jsonl` | 已翻的介面文字（選單、選項說明、對話框） |
| `literals.jsonl` | 已翻的程式訊息（駕駛提示等） |
| `untranslated_ui.jsonl` | 尚未翻的介面字串 |
| `untranslated_literals.jsonl` | 尚未翻的程式字串 |

每行一筆 JSON，`ja` 是原文，**只改 `zh`**：

```json
{"file": "level4", "path_id": 104, "field": "m_text", "ja": "（原文）", "zh": "選項"}
```

- `zh` 留空＝不翻，顯示遊戲原文。刪掉整行則保留譯文包現有內容。
- `<color=...>`、`<sprite name=...>`、`{0}` 等控制碼的種類與數量必須和原文一致，換行寫成 `\n`。
- **`untranslated_literals.jsonl` 要小心**：裡面很多是程式內部的識別字與錯誤訊息（例如站名、分類名）。
  翻了內部識別字可能讓遊戲出錯，只翻確定會顯示給玩家看的完整句子。
- `extract` 再次執行時，舊的 `workspace\dev` 會改名保留，不會被蓋掉。
- `import` 前的譯文包會備份在 `workspace\dev\pack_backup\`。

## 圖片：`translations\textures_zh_tw.json`
直接修改這個檔案。每張貼圖有一串 `ops`，只會改動 `box` 內的像素。座標是左上原點 `[x0, y0, x1, y1]`。

| 欄位 | 說明 |
|---|---|
| `box` | 要清除並寫字的範圍 |
| `clear` | `transparent`（預設）、`hfill` 左右內插、`vfill` 上下內插、`solid` 取 `sample` 座標顏色、`vcopy` 複製 `sample_y` 那一列、`darkest` 與 `refs` 貼圖取最暗值、`erode` 抹除亮點 |
| `text`／`size`／`weight` | 文字、字級（放不下會自動縮小）、粗細 100–900 |
| `color` | `[R,G,B]`、`[R,G,B,A]`、上下漸層 `[[上],[下]]`，或 `"auto"` |
| `align`／`slant` | `center`（預設）或 `left`；斜體傾斜量 |
| `stroke`／`glow`／`shadow` | `[寬, 顏色]`／`[半徑, 顏色]`／`[x位移, y位移, 顏色]` |
| `spans` | 一行多色：`[["文字", 顏色], ...]` |

要新增一張貼圖：先 `extract --all-textures`，到 `workspace\dev\textures\index.json` 查
`file`、`path_id`、`size`、`sprites`（文字區塊參考框），仿照現有條目加入。

## 檢查（qa）
檢查控制碼、字型缺字、假名、日式與簡體字形、西式引號。做其他語言時加 `--any-language` 略過字形與假名檢查。

字型只隨附 Noto Sans TC（圖片另有 Noto Sans JP 備援）。韓文、泰文等沒有字形的語言需要自行更換字型。

## 分享你的修改
只分享 `translations\` 內的檔案（不含原文）。歡迎用 Pull Request 或 Issue 回饋。

術語見 [glossary_v1.md](../glossary/glossary_v1.md)，交給 AI 翻譯時請附上 [AI_AGENT_TEMPLATE.md](AI_AGENT_TEMPLATE.md)。
