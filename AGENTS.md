# Fridge Remix
- 使用繁體中文介面；維持奶油白與鼠尾草綠風格。
- FastAPI + SQLite；API 與 UI 分離。不可將 API key 放在前端或提交 Git。
- 食譜生成後驗證 JSON 格式、時間、食材與排除條件，最多三次嘗試；失敗須明確回報。
- 不得宣稱營養、過敏或食材安全已被完整驗證。示範資料須標記。
- 每次修改執行 pytest，新增功能需補測試；不要提交資料庫或 .env。

V3: keep engine validation deterministic and test with injected providers. Never expose provider exceptions or API keys. Do not label demo results as AI. Do not claim allergy or cooking safety from validation alone.

- 圖片辨識不得自動寫入庫存；數量、單位、期限須由使用者確認。無 API 金鑰時明示手動模式。禁止記錄原圖或金鑰。批次新增必須具備交易原子性。

V5: 庫存扣除與料理紀錄必須同一交易，使用 token 防止重複提交。營養資料缺漏不得假裝完整；收藏及購物清單使用 SQLite。保留既有 API 與測試。

V6: 公開部署須使用 HTTPS、強密碼、代理請求大小及速率限制。不得將單人共享資料庫宣稱為多租戶。Docker 與真實 AI 測試須有實際執行紀錄才可標示通過。
