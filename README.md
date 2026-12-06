# Fridge Remix
AI 智慧食譜推薦與食材管理系統 — 第一階段 MVP

## 啟動（macOS / Linux）
```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn main:app --reload
```
開啟 http://127.0.0.1:8000 。Windows 啟用環境使用 `.venv\Scripts\activate`。

預設為示範模式，不需 API key。可新增番茄、雞蛋、雞胸肉、洋蔥、白飯測試。
若有 Gemini API key，在啟動前執行 `export GEMINI_API_KEY='你的金鑰'`（PowerShell: `$env:GEMINI_API_KEY='你的金鑰'`）。可用 GEMINI_MODEL 指定模型。API 可能產生費用。

## 測試
`python -m pytest -q`

## 範圍
已實作食材 CRUD、SQLite、期限篩選、示範推薦、選配 LLM 生成與三次驗證嘗試、缺少食材清單。驗證只涵蓋格式、時間、字串排除及食材名稱比對，不保證份量、營養或過敏安全。示範模式不套用飲食偏好。
尚未實作圖片辨識、營養資料庫、收藏、料理後扣庫存、帳號及正式部署。此版本為本機單人使用，不應直接公開部署。

## V2 介面更新
首頁統計、分頁導覽、食材搜尋、保存日期提示、食譜展開、收藏及購物清單。收藏和購物清單暫存於同一瀏覽器 localStorage，尚未同步到 SQLite；標記購買不會自動新增庫存。Demo 模式不套用飲食偏好。日期提示不代表食材安全判定。

## V3 AI 模式

macOS Terminal（先啟用虛擬環境）：

```bash
read -s 'GEMINI_API_KEY?Gemini API key: '
export GEMINI_API_KEY
export GEMINI_MODEL=gemini-3.1-flash-lite
python -m uvicorn main:app --reload
```

上述 read 語法適用 zsh。未設定金鑰時使用示範模式。API 使用可能產生費用；勿將金鑰提交 Git。AI 模式最多嘗試三次，回傳驗證紀錄。檢查 JSON 結構、時間、份量、名稱排除、保存日期、相同單位的庫存數量；不保證飲食偏好、過敏安全、營養或料理步驟正確。不同單位不自動換算。購物清單仍以名稱儲存。測試使用模擬模型，不會呼叫付費 API。

```bash
python -m pytest -q
```

## V4 食材照片辨識
在「我的食材庫」選擇 JPEG、PNG 或 WebP（最多 5 MB、2000 萬像素），預覽後按辨識。設定 GEMINI_API_KEY 後會呼叫視覺模型，可用 GEMINI_MODEL 指定支援圖片的模型。圖片會縮放、重新編碼後傳送至服務，不儲存原圖。無金鑰時提供手動候選輸入，不假裝辨識。確認名稱、數量、單位及日期後批次加入；名稱重複會整批取消，請改用原有編輯功能。僅供本機單人使用，公開部署前需加入認證、請求大小與速率限制。
測試：11 passed（含模擬視覺模型），JavaScript 語法檢查通過；未測真實 API 或瀏覽器端操作。

## V5 進階功能
- 惜食模式：依三天內到期食材排序，AI 同時收到惜食條件。
- AI 食譜營養：內建五種食材的示範每百克數值，只支援重量單位，未涵蓋項目明確標示；非正式營養資料庫。Demo 食譜無用量，不顯示營養。
- 收藏、購物清單與料理紀錄存入 SQLite。舊版 LocalStorage 不自動搬移。購物清單同名同單位採最新需求覆蓋，非多道料理加總。
- 完成料理需確認實際用量，交易式扣庫存與紀錄，重複 token 不重複扣除。
- 本機單人使用；尚未進行真實 AI API 或瀏覽器端完整測試。
- 測試：python -m pytest -q（13 passed）；node --check static/app.js。

## V6 Release candidate

本機執行方式不變。Docker Desktop 啟動後可使用 `docker compose up --build`，網址 http://127.0.0.1:8000。命名 volume 保留 SQLite；不要使用 `docker compose down -v`，除非確定要刪除資料。

公開展示：本版仍是單人共享資料庫。若使用支援 Docker 的主機，設定 `FRIDGE_DB=/data/fridge.db`、掛載持久化磁碟 `/data`（需允許 UID 10001 寫入）、設定強隨機 `FRIDGE_PASSWORD` 與選用的 `GEMINI_API_KEY`。使用 HTTPS 反向代理，帳號為 fridge。代理必須限制請求大小（8 MiB）、速率與並行 AI 呼叫；禁止直接公開容器埠。Basic Auth 不是多使用者帳號系統。未完成這些設定前僅供本機展示。Docker、真實 AI 與瀏覽器驗收仍待執行。

GitHub：建立空白 repository，於專案目錄執行 `git init -b main`、`git add .`、`git commit -m 'Fridge Remix release candidate'`、`git remote add origin <repository URL>`、`git push -u origin main`。GitHub Actions 會執行 pytest 與 JS 語法檢查。GitHub Pages 無法執行 FastAPI。

## Demo 流程
1. 新增番茄與雞蛋，設定數量與保存期限。
2. 進入食譜推薦，選擇 10 分鐘，展示番茄炒蛋（Demo 模式須明示）。
3. 收藏食譜，確認料理實際用量，查看庫存與歷史紀錄。
4. 有 API 金鑰時，另展示圖片辨識、人工確認及 AI Workflow 紀錄。
5. 重新整理頁面，確認資料持久化。

## 驗收紀錄
V6 本機 pytest 15 項通過；Node 語法檢查通過。未執行 Docker build、真實 AI API、完整瀏覽器驗收或公開部署。

## V6.1 Gemini Edition
使用 Google AI Studio 金鑰（https://aistudio.google.com/apikey）。文字與圖片共用 GEMINI_API_KEY 和 GEMINI_MODEL，預設 gemini-3.1-flash-lite；若帳號不支援請指定可用的多模態模型。使用 Gemini REST API，不需 OpenAI SDK。免費額度與模型權限依帳號而異。真實 API 尚未驗證，請勿上傳敏感照片。
