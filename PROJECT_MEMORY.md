# PROJECT_MEMORY.md — yea-song-guess (抽歌播放器 V4 雙引擎版)

## 1. 專案目標與核心規格
- **專案用途**：單機控場型派對猜歌網頁（投影至大螢幕或手機使用、1–8 組隊伍搶答），支援「推薦歌單（30 秒零廣告）」與「自訂 YouTube 播放清單（完整版）」雙模式自由切換。
- **運作環境**：Cloudflare Pages 靜態託管（正式分享網址 `https://party-song-guess.pages.dev`，已啟用 Cloudflare Web Analytics 訪客統計，亦同步部署於 GitHub Pages `https://82cynote.github.io/yea-song-guess/`）＋ 原生 HTML5 `<audio>`（讀取 `playlists.json` 的 Apple Music / iTunes 永久 30 秒試聽音檔）＋ YouTube IFrame API ＋ Google Apps Script (`API_URL`) 解析自訂 YouTube 清單 ＋ Web Audio API 內建音效 ＋ `localStorage` 記憶設定。
- **關鍵限制**：
  - 維持單機控場模式（若未來改手機連線搶答，需另行引入 Firebase / Supabase 即時後端）。
  - 公開 Repo 不可推送含 `ADMIN_SECRET` 的 `gas_backend.gs`。

## 2. 已完成進度與檔案清單
- `index.html`（V4 雙引擎淺色莫蘭迪正式版，對外不顯示版本號）：
  - **淺色莫蘭迪質感視覺**：燕麥米白底 `#f3efe9`、暖白卡片 `#fcfaf7`、霧霾藍主色 `#688296`、鼠尾草綠 `#5b8266`、乾燥陶土粉 `#b87667`、暖麥金 `#a67c37`，含手機版響應式排版（雙欄計分板與操作鈕、非固定頂部列）。
  - **雙引擎歌單頁籤（設計 A）**：
    - `🎵 推薦歌單（30 秒零廣告）`（預設開啟）：讀取 `playlists.json` 直接顯示 8 張歌單卡片（無分類篩選），原生 `<audio>` 秒播零廣告。
    - `🔗 匯入 YouTube 歌單（完整版）`：透過 GAS API 載入任意 `list=PL...` 清單（網址輸入框**不記憶／不預填**上次網址），並內嵌廣告提醒與 uBlock Origin Lite 建議；支援 `Shift` 點擊或 `?admin=1` 觸發站長強制刷新。抽歌時直接將隨機起點帶入 `loadVideoById({ videoId, startSeconds })` 以避免 YouTube 二次緩衝變慢。
  - **完整玩法機制**：限時片段（1.5 / 3 / 5 秒＋重播＋多聽 3 秒）與自由播放、可點擊／拖曳進度滑桿、兩段式救場提示（僅「推薦歌單」顯示，YouTube 模式自動隱藏避免標題雜訊誤導）、隨機事件（雙倍分數／極速題）、方案 A 動態整數計分、1–8 組橫排隊伍按鈕（預設 4 組）、10/15/20 題與「🔥 不服上訴！再來 3 題」、局末結算排名與歌單回顧。
- `playlists.json`：8 份零廣告推薦歌單（共 **416 首**永久 Apple Music 30 秒試聽連結）：2000 年代華語經典 (38)、2010 年代華語經典 (54)、華語流行金曲 (215，含「超多歌」標籤)、動漫神曲 (22)、西洋經典金曲 (22)、日文金曲 (22)、韓文金曲 (22)、台語經典 (21)。
- `scripts/build_playlists.py`：可重複執行的推薦歌單轉換腳本（支援從 YouTube 清單與自訂歌單透過 Apple iTunes Search API 配對永久 `.m4a` 試聽連結，含 429 限流自動退避）。
- `gas_backend.gs`（**僅留本機備份，嚴禁推上公開 GitHub**）：GAS 後端程式，含 6 小時 `CacheService` 快取、每分鐘 5 次未快取新歌單限流＋5 分鐘鎖定（「系統忙碌中，請稍後再試」）、單份清單上限 10 頁（500 首）、站長白名單暗號強制刷新。
- `README.md`：已更新為雙引擎正式版說明。

## 3. 核心規則與踩坑禁忌（交接必讀）
- **保留既有的 GAS API 網址**：`index.html` 內的 `API_URL`（`https://script.google.com/macros/s/AKfycbxse0qp46iAcbUD_xCyecHo4BRI7Rf8zOpYlGz5jVftzVgpz1XnRE1mlVn1q9YsIzrr/exec`）不可更動。
- **嚴禁推送 `gas_backend.gs` 至公開 Repo**：內含站長強制刷新暗號 `ADMIN_SECRET`。更新 GAS 部署務必走「管理部署作業 → 編輯 → 建立新版本」，避免洗掉網址。
- **推薦歌單音源選用 Apple Music / iTunes 而非 Deezer**：Apple `audio-ssl.itunes.apple.com` 試聽連結為永久有效（不會過期），Deezer 試聽連結含過期簽章不適合靜態寫入 `playlists.json`。
- **iTunes API 限流注意**：執行 `scripts/build_playlists.py` 時必須維持每首約 `1.8s` 間隔與 `403/429` 退避，避免被 Apple 限流。
- **如何替 Eton 更新 `playlists.json`**：直接修改 `scripts/build_playlists.py` 內的 `YT_SOURCE_PLAYLISTS` 或 `CURATED_PLAYLISTS`（或直接編輯 `playlists.json` 刪歌），執行 `python3 scripts/build_playlists.py` 後 commit & push 至 `main` 即可。

## 4. 目前卡點與下一步待辦
- **目前狀態**：雙引擎正式版（含 8 份共 219 首零廣告推薦歌單）已驗證並推送至 GitHub `main`（自動部署至 `https://82cynote.github.io/yea-song-guess/`）。
- **下一步待辦**：
  1. 由 Eton 在手機與電腦開啟 `https://82cynote.github.io/yea-song-guess/` 實際試玩「推薦歌單（30 秒零廣告）」與「匯入 YouTube 歌單」。
  2. 視需求隨時調整 8 份推薦歌單曲目，或準備社群分享文案與實機截圖。
