# 鉄道にっぽん！限定特別版 for ズイキマスコンPRO — 台灣繁體中文化

非官方社群中文化。**目前是初版（0.1.0）：作者初步實機遊玩過，尚未完整測試所有畫面，歡迎回報。**

本專案只含中文譯文與安裝工具，**不含任何遊戲原文或遊戲檔案**；
中文化檔案由玩家本機的正版遊戲即時產生。

## 需求
- Windows 11、Steam 版遊戲（build 23042520）。據報導本遊戲自 2026/12/11 起從 Steam 停止發行，屆時僅限已領取的帳號。
- Python 3.10 以上（安裝 Python 時請勾選加入 PATH）
- 字型已隨附（`assets/fonts/`，SIL OFL 1.1），不需另外安裝

## 使用
1. 在本頁按「Code → Download ZIP」下載，解壓縮到路徑簡短的資料夾（例如 `D:\TrainMod`）。
2. 在該資料夾開啟終端機，執行 `python -m pip install -r requirements.txt`。
3. 關閉遊戲後執行 `Install_TW_Mod.bat`，依選單安裝或還原。

原始檔備份在遊戲目錄的 `_Backup_TW_Mod\`。偵測到檔案被外部修改（例如遊戲更新）時會中止。

指令列：`python -I -X utf8 twmod.py build|install|restore|status [--game-dir 路徑]`

> 若啟動遊戲出現錯誤 0x11C7，是 Windows「智慧型應用程式控制」擋下遊戲本身未簽章的執行檔，與本中文化無關。

## 問題回報
請到本倉庫的 Issues 回報漏翻、缺字、版面或安裝問題，附截圖與發生位置即可。請勿上傳遊戲檔案。

## 翻譯範圍
- 已翻：開機設定頁、主選單、選項、駕駛提示、對話框、結果畫面、區間選擇、操作說明圖、站名與站名牌、車上儀表螢幕、標題標誌。
- 未翻：語音（車內廣播、指認呼喚）、結束畫面圖片上的標誌、沿用街機版且疑似不會顯示的圖片、路線影片中的實景文字。

術語見 [glossary/glossary_v1.md](glossary/glossary_v1.md)。

## 授權與聲明
程式碼採 [MIT License](LICENSE)；譯文與第三方權利見 [翻譯資料與第三方權利聲明](docs/TRANSLATION_NOTICE.md)。
