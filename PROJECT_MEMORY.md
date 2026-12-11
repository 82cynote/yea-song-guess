# PROJECT_MEMORY.md — yea-song-guess (抽歌播放器 V4)

## 1. 專案目標與核心規格
- **專案用途**：單機控場型派對猜歌網頁（投影至大螢幕、主持人操作、現場 1–8 組隊伍搶答），從任意公開／不公開 YouTube 播放清單抽歌。
- **運作環境**：純前端單檔網頁（HTML/CSS/JS，可託管於 GitHub Pages 或本機開啟）＋ 現有 Google Apps Script (`API_URL`) 解析 YouTube 播放清單 ＋ YouTube IFrame API 播歌 ＋ Web Audio API 內建音效 ＋ `localStorage` 記憶設定。
- **關鍵限制**：
  - 維持**純 YouTube 歌單**（不串接 Spotify API，避免試聽封鎖、Premium 限制與 YouTube Search API 每日配額耗盡）。
  - 維持單機控場模式（若未來要改手機連線搶答，需另行引入 Firebase / Supabase 即時後端）。

## 2. 已完成進度與檔案清單
- `index.html`（已升級至 **V4 派對版**）：
  - **淺色莫蘭迪質感視覺**（燕麥米白底 `#f3efe9`、暖白卡片 `#fcfaf7`、霧霾藍主色 `#688296`、鼠尾草綠 `#5b8266`、乾燥陶土粉 `#b87667`、暖麥金 `#a67c37`）、旋轉音樂碟片與進度圈、Web Audio API 內建音效（附靜音開關）。
  - 歌單來源雙頁籤：`🔗 匯入自己的歌單`（預設開啟）＋ `🎵 推薦歌單`（移除分類篩選，直接顯示 8 張固定歌單卡片：2000 年代華語經典、2010 年代華語經典、華語流行金曲、動漫神曲、西洋經典金曲、日文金曲、韓文金曲、台語經典；空網址自動顯示 `🚧 籌備中`）。
  - 本局題數提供 `10 / 15 / 20 題`（已移除無限題），參賽隊伍改為 1–8 組橫排按鈕（預設 4 組），下方音訊進度條支援點擊與拖曳自由跳轉片段，「華語流行金曲」加上「超多歌」標籤；完成手機版響應式排版（非固定頂部列、雙欄計分板與操作鈕）。頁面對外不顯示版本號（僅內部文件記錄為 V4）。
  - 雙播放模式：`⏱ 限時片段`（1.5 / 3 / 5 秒自動停播 + 重播片段 + 延長 +3 秒）與 `🎵 自由播放`。
  - 兩段式救場提示（`cleanTitleForHint` 白名單過濾括號內 MV/Official/歌詞等雜訊 → 第 1 段字數遮罩 → 第 2 段隨機揭露 2 字）。
  - 隨機事件開關（25% 機率觸發 `🔥 雙倍分數` 或 `⚡ 極速題`）。
  - 動態整數計分（方案 A）：自由模式 +1；限時模式直猜 +2、用過延長或提示降為 +1；特殊事件 ×2；計分板按鈕動態顯示當題分數。
  - 搶答倒數計時器（不限 / 10 / 15 / 20 秒）與 `⏭ 換一首`（不計題數、防無法內嵌影片卡死）。
  - 本局題數（10 / 15 / 20 / 無限）、滿題「🔥 不服上訴！再來 3 題」加碼機制、局末結算排名與本局歌單回顧（附 YouTube 重聽連結）。
- `gas_backend.gs`：Google Apps Script 後端備份檔（需手動貼回 GAS 編輯器並以「管理部署作業 → 建立新版本」更新）。已加入 6 小時歌單快取（`CacheService`）、每分鐘最多 5 次新歌單抓取限制、超限鎖定 5 分鐘並回傳「系統忙碌中，請稍後再試」，以及單份清單上限 10 頁（500 首）防呆。
- `README.md`：已更新為 V4 完整操作與規則說明。
- `PROJECT_MEMORY.md`：已建立專案交接紀錄。

## 3. 核心規則與踩坑禁忌（交接必讀）
- **保留既有的 GAS API 網址**：`index.html` 內的 `API_URL`（`https://script.google.com/macros/s/AKfycbxse0qp46iAcbUD_xCyecHo4BRI7Rf8zOpYlGz5jVftzVgpz1XnRE1mlVn1q9YsIzrr/exec`）為 Eton 現有後端，**嚴禁更動或刪除**。
- **YouTube 片段停止精度**：因 YouTube 影片載入緩衝時間不固定，限時模式必須以 `setInterval` 比對 `player.getCurrentTime() - clipStartSec >= clipDurationSec` 來暫停，不可單純用 `setTimeout`。
- **隨機起點上限**：隨機播放起點須限制在 `Math.min(dur * 0.8, dur - 20)` 以內，避免起點太靠結尾導致「➕ 多聽 3 秒」時直接播完。
- **標題清洗僅用於提示**：`cleanTitleForHint` 僅用於兩段式提示，公佈答案（`revealAnswer`）與局末歌單回顧務必顯示**完整原始標題**。
- **GAS 防刷規則**：快取命中優先（不扣限流次數、不耗 YouTube API 配額）；未快取清單 60 秒內超過 5 次即設定 `RL_BLOCKED` 鎖定 300 秒（5 分鐘），錯誤訊息固定為「系統忙碌中，請稍後再試」。另外設有站長白名單強制刷新機制（`refresh` 參數核對 `ADMIN_SECRET`）：網頁端按住 `Shift` 點載入（或網址帶 `?admin=1` 顯示強制更新鈕）輸入暗號後，可跳過 6 小時快取與限流立刻抓最新歌單並覆蓋快取（暗號不寫死在前端 `index.html`）。更新 GAS 部署時務必從「管理部署作業 → 編輯 → 建立新版本」，避免產生新網址導致 `index.html` 的 `API_URL` 失效。
- **精選歌單維護方式**：Eton 非工程師背景，未來新增站長精選歌單時，只需修改 `index.html` 最上方的 `PRESET_PLAYLISTS` 陣列即可。

## 4. 目前卡點與下一步待辦
- **目前狀態**：V4（淺色莫蘭迪版）已推送至 GitHub `82cynote/yea-song-guess`（`main` 分支），並自動部署於 GitHub Pages（`https://82cynote.github.io/yea-song-guess/`）。
- **下一步待辦**：
  1. 由 Eton 至 GitHub Pages 實際以真實 YouTube 播放清單測試完整流程（限時片段、延長、提示、上訴再 3 題與結算）。
  2. 待 Eton 整理好各分類的 YouTube 播放清單後，填入 `index.html` 頂端 `PRESET_PLAYLISTS` 的 `url` 欄位啟用「站長精選歌單」。
