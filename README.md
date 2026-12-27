# 多代理 vs 單代理：哪些工作真的比單代理好？

> 繁體中文深度研究 + 學習資料 + 靜態網站<br>
> 議題來源：[X 貼文 #2110116906581848217](https://x.com/i/web/status/2110116906581848217)（Martin @cantcomputer，2026-10-13）

**🌐 線上網站**：https://tboydar.github.io/multi-agent-vs-single-agent-zh/

## 專案簡介

原作者公開徵求「agent swarm 做得到、單一 agent 做不到」的案例，並嘲諷「200 個平行 agent 擠在同一份訂閱額度」的展示文化。這是**討論題，不是已證實的結論**。

本專案把討論題整理成一套可學習、可查證的材料：先釐清討論性質，再盤點正反證據、拆解協調成本，最後用評分表與範本把判準落到實務決策。內容同時提供根目錄的靜態網站與 `docs/` 的 Markdown 版本。

## 功能亮點

- **證據盤點**：正反兩方的實證研究（哪些贏、贏多少、控制變因後還剩多少）；
- **協調成本解剖**：token、rate limit、上下文割裂、同步瓶頸四種成本的算法；
- **互動式決策框架**：五問評分表 + 一票否決，直接回答「Discord 任務分派要不要開代理群」（答案：不需要，評分 3/10）；
- **可複製範本**：單代理、主管–工人、扇出閘門的 prompt 與判定程式碼；
- **雙格式內容**：HTML 適合線上閱讀，Markdown 適合離線閱讀與做筆記；
- **分享卡與網站圖示**：每頁都有 canonical、Open Graph／Twitter Card 中繼資料與 1200×630 分享卡，並提供 SVG／PNG favicon、Apple Touch Icon 與 Web App Manifest；
- **深色模式與列印樣式**：預設跟隨系統偏好，可手動切換並記住選擇；列印時自動展開動畫、隱藏導覽與頁尾，並在外部連結後附上網址；
- **離線站點檢查**：`scripts/check_site.py` 驗證中繼資料、本地連結與錨點、圖示尺寸、sitemap、manifest 與主題樣式，CI 在每次 push 與 PR 自動執行。

## 核心結論（誠實版）

1. **多代理真正贏的條件很窄**：分支可獨立執行、輸出可低成本匯總、資料量超過單一 context——三者同時成立才有量化收益（如廣度型研究：Anthropic 內部評測 +90.2%）。
2. **控制算力後優勢大幅縮水**：同 token 預算下，單代理在多跳推理追平或勝出；多代理辯論也打不過 self-consistency。
3. **序列依賴任務會變差**：規劃類任務多代理 −39%~−70%，多數 coding 任務單代理基線已高。
4. **共享額度是硬約束**：多代理 token 約為聊天 15×；agent 不會憑空變出算力，只會排隊搶同一條水管。
5. **模型越強，分身的價值越小**，但 context 裝不下的廣度任務會長期存在。

## 先算一次等待時間，再決定要不要拆工

假設要從三份獨立報告找出可追溯的數據。以下時間為假設值。兩種做法都必須交付相同欄位與頁碼，並接受最後一次核對。

| 作法 | 等待時間怎麼算 | 合計 |
| --- | --- | ---: |
| 單代理依序讀 | 4 + 6 + 8 分鐘，最後核對 2 分鐘 | 20 分鐘 |
| 三個代理同時讀 | 分派 2 分鐘，等最慢的 8 分鐘，合併核對 5 分鐘 | 15 分鐘 |
| 同時讀但有一份需重查 | 前一列再加 6 分鐘 | 21 分鐘 |

在這組條件下，平行處理只省下 5 分鐘。額外重查一旦超過 5 分鐘，原有優勢就消失。計算費用時仍要加總所有分支用量。

[Anthropic 的研究系統紀錄](https://www.anthropic.com/engineering/built-multi-agent-research-system) 描述了平行探索不同來源的作法。試用[任務分派範本](docs/05-範本-任務分派.md)時，可要求每個分支同時交付頁碼、單位與觀察期間，再比對漏項數和重查時間。

## 安裝與使用方式

本專案是純靜態網站，沒有需要安裝的相依套件，也不需要 build。

- **線上閱讀**：直接開啟 <https://tboydar.github.io/multi-agent-vs-single-agent-zh/>。
- **本地預覽**：直接用瀏覽器開啟 `index.html`；或在 repo 根目錄執行：

  ```bash
  python3 -m http.server --bind 127.0.0.1 8000
  ```

  再到瀏覽器開啟 `http://127.0.0.1:8000/`。

- **Markdown 學習資料**：依序閱讀 `docs/01` 到 `docs/05`，最後查閱 `docs/references.md`。

### 驗證網站

需要 Python 3.10+（僅使用標準函式庫，不需安裝套件）；`node` 語法檢查為選用。

```bash
python3 scripts/check_site.py
node --check assets/js/theme.js
```

`check_site.py` 會檢查六頁的 title／description／canonical、Open Graph 與 Twitter Card、favicon 與 manifest、所有本地 `href`／`src` 目標與頁內錨點、PNG 尺寸、`sitemap.xml`／`robots.txt`，以及 CSS 的深色模式、列印樣式與自訂變數。修改網站後請先在本機執行，CI 也會跑相同檢查。

## 文件地圖（docs/）

| 檔案 | 內容 |
|---|---|
| [01-議題背景](docs/01-議題背景.md) | 原文全文與翻譯、討論性質聲明、三方立場速寫 |
| [02-證據盤點](docs/02-證據盤點.md) | 正反證據 9 項，標註證據等級 A/B/C |
| [03-協調成本解剖](docs/03-協調成本解剖.md) | 四種成本 + 平行收益成立的五個條件 |
| [04-決策框架](docs/04-決策框架.md) | 五問評分表、兩條一票否決、兩個計算範例 |
| [05-範本-任務分派](docs/05-範本-任務分派.md) | 三種架構的 prompt 與 Python 判定程式碼 |
| [references](docs/references.md) | 全部來源與證據等級 |

## 專案結構

```
.
├── index.html              首頁：原文卡片、關鍵數字、章節導覽
├── evidence.html           證據盤點（正反對照表）
├── coordination-cost.html  協調成本解剖（四種成本）
├── decision-framework.html 五問評分表（互動式計分）
├── templates.html          範本：三種架構 + prompt 程式碼
├── references.html         參考資料
├── assets/
│   ├── css/style.css       全站樣式（含深色模式與列印樣式）
│   ├── js/theme.js         深色模式切換、無障礙狀態與 localStorage 記憶
│   └── img/                1200×630 分享卡、PNG 與 Apple Touch 圖示
├── scripts/
│   └── check_site.py       零第三方相依的站點檢查
├── .github/workflows/
│   └── ci.yml              push／PR 站點檢查（不部署 Pages）
├── favicon.svg             SVG 網站圖示
├── site.webmanifest        Web App Manifest
├── sitemap.xml             六頁 sitemap
├── robots.txt              爬蟲指引與 sitemap 位置
├── docs/                   Markdown 學習資料
│   ├── 01-議題背景.md
│   ├── 02-證據盤點.md
│   ├── 03-協調成本解剖.md
│   ├── 04-決策框架.md
│   ├── 05-範本-任務分派.md
│   └── references.md
├── LICENSE                 MIT License
└── .nojekyll               讓 GitHub Pages 停用 Jekyll 處理
```

## GitHub Pages 與 CI

公開網址：<https://tboydar.github.io/multi-agent-vs-single-agent-zh/><br>
（來源：`main` 分支根目錄的靜態檔案，無需 build；push 到 `main` 後由 GitHub Pages 既有流程自動部署）

`.github/workflows/ci.yml` 只在 push 到 `main` 與 PR 時驗證主題腳本語法與站點檢查，不執行部署，避免與既有的分支部署來源衝突。網站全部使用相對路徑，因此可在 repo 子路徑或本機直接開啟。

## 授權

MIT License。內容為對公開來源的二手整理與教學改寫，引用請以原始論文為準。
