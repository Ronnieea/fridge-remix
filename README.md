# Fridge Remix — AI 智慧食譜推薦與食材管理系統

Fridge Remix 是一個結合 Google Gemini AI 的智慧料理助手，能根據使用者現有的食材及飲食需求推薦食譜，協助管理食材庫存並減少食材浪費。

## 主要功能

- **食材管理**：新增、修改、刪除食材及管理保存期限。
- **AI 圖片辨識**：上傳食材或冰箱照片，自動辨識食材。
- **AI 食譜推薦**：依照現有食材、料理時間、份量及飲食偏好生成食譜。
- **惜食模式**：優先使用即將到期的食材。
- **營養資訊**：提供料理的基礎營養估算。
- **購物清單與食譜收藏**：記錄缺少的食材及喜歡的食譜。
- **料理紀錄**：完成料理後自動更新食材庫存。

## 安裝與執行

### 1. 下載專案

點選 GitHub 頁面上的 `Code` → `Download ZIP`，下載並解壓縮專案。

使用 Terminal 進入專案資料夾。

### 2. 建立虛擬環境

建議使用 Python 3.11，以下以 Conda 為例：

```bash
conda create -n fridge python=3.11 -y
conda activate fridge
```

### 3. 安裝套件

```bash
python -m pip install -r requirements.txt
```

### 4. 申請 Gemini API Key

1. 前往 [Google AI Studio](https://aistudio.google.com/apikey)。
2. 登入 Google 帳號。
3. 點選 `Create API Key`。
4. 複製產生的 API Key。

Gemini 提供免費使用額度，實際限制依 Google 官方規定為準。

### 5. 設定 API Key

**macOS（zsh）**

```bash
read -s 'GEMINI_API_KEY?Enter Gemini API Key: '
export GEMINI_API_KEY
export GEMINI_MODEL=gemini-3.1-flash-lite
```

執行第一行後，貼上自己的 API Key 並按 Enter。輸入時不會顯示字元，屬正常現象。

**Linux（Bash）**

```bash
read -rsp "Enter Gemini API Key: " GEMINI_API_KEY
echo
export GEMINI_API_KEY
export GEMINI_MODEL=gemini-3.1-flash-lite
```

**Windows（PowerShell）**

```powershell
$secret = Read-Host "Enter Gemini API Key" -AsSecureString
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new("", $secret).Password
$env:GEMINI_MODEL = "gemini-3.1-flash-lite"
```

請勿將 API Key 寫入程式碼或上傳至 GitHub。

### 6. 啟動網站

在設定 API Key 的同一個 Terminal 中執行：

```bash
python -m uvicorn main:app --reload
```

開啟瀏覽器，前往：

http://127.0.0.1:8000

即可開始使用。

## 使用方式

### Step 1：建立食材庫

手動新增食材名稱、數量、單位及保存期限，或上傳食材照片，透過 AI 辨識後確認並加入食材庫。

### Step 2：設定料理需求

依照個人需求設定：

- 料理時間
- 料理份量
- 料理風格
- 飲食偏好
- 排除食材
- 是否允許額外購買食材
- 是否開啟惜食模式

### Step 3：生成食譜

點選生成食譜，系統將根據現有食材及料理需求，提供推薦料理、食材用量、料理步驟及營養資訊。

### Step 4：收藏或完成料理

可以將喜歡的食譜加入收藏，或將缺少的食材加入購物清單。

完成料理後，確認使用的食材及數量，系統將自動更新庫存並儲存料理紀錄。

## 注意事項

- 未設定 API Key 時，可透過 Demo Mode 體驗部分功能。
- 關閉 Terminal 後，下次啟動網站需重新設定 API Key。
- 食材及料理紀錄會儲存在本機 SQLite 資料庫中。
- AI 辨識及營養估算結果僅供參考，請自行確認食材與食品安全。
- 若 AI 功能無法使用，請確認 API Key、模型權限及免費使用額度。
- 若要停止網站，請在 Terminal 按下 `Ctrl + C`。