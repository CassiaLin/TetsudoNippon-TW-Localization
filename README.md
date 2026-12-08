# 鉄道にっぽん！限定特別版 for ズイキマスコンPRO — 台灣繁體中文化

非官方社群中文化。**目前是初版（0.1.0）：作者初步實機遊玩過，尚未完整測試所有畫面，歡迎回報。**

本專案只含中文譯文與安裝工具，**不含任何遊戲原文或遊戲檔案**；
中文化檔案由玩家本機的正版遊戲即時產生。

## 需求
- Windows 11、Steam 版遊戲（build 23042520）。據報導本遊戲自 2026/12/11 起從 Steam 停止發行，屆時僅限已領取的帳號。
- **不需要自行安裝 Python**。首次執行需連網，下載約 40 MB。

## 使用
1. 在本頁按「Code → Download ZIP」下載，解壓縮到路徑簡短的資料夾（例如 `D:\TrainMod`）。
2. 關閉遊戲，雙擊 `Install_TW_Mod.bat`。
3. 首次執行會自動準備環境，完成後輸入 `1` 安裝。要移除中文化時輸入 `3`。

> Windows 可能對下載的批次檔顯示安全性警告。確認來源是本倉庫後，按「其他資訊 → 仍要執行」。

首次執行時，腳本 [setup/prepare_runtime.ps1](setup/prepare_runtime.ps1) 會從 python.org 與 PyPI 下載固定版本的
可攜版 Python 和套件，核對 SHA-256 後放在本資料夾的 `runtime\`（約 110 MB）。不安裝到系統，刪除資料夾即清除。

原始檔備份在遊戲目錄的 `_Backup_TW_Mod\`。偵測到檔案被外部修改（例如遊戲更新）時會中止。

開發者指令列（需自備 Python 3.10 以上並 `pip install -r requirements.txt`）：
`python -I -X utf8 twmod.py build|install|restore|status [--game-dir 路徑]`

> 若啟動遊戲出現錯誤 0x11C7，是 Windows「智慧型應用程式控制」擋下遊戲本身未簽章的執行檔，與本中文化無關。

## 問題回報
請到本倉庫的 Issues 回報漏翻、缺字、版面或安裝問題，附截圖與發生位置即可。請勿上傳遊戲檔案。

## 翻譯範圍
- 已翻：開機設定頁、主選單、選項、駕駛提示、對話框、結果畫面、區間選擇、操作說明圖、站名與站名牌、車上儀表螢幕、標題標誌。
- 未翻：語音（車內廣播、指認呼喚）、結束畫面圖片上的標誌、沿用街機版且疑似不會顯示的圖片、路線影片中的實景文字。

術語見 [glossary/glossary_v1.md](glossary/glossary_v1.md)。

## 授權與聲明
程式碼採 [MIT License](LICENSE)；譯文與第三方權利見 [翻譯資料與第三方權利聲明](docs/TRANSLATION_NOTICE.md)。
