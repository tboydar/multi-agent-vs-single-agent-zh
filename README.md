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
- **雙格式內容**：HTML 適合線上閱讀，Markdown 適合離線閱讀與做筆記。

## 核心結論（誠實版）

1. **多代理真正贏的條件很窄**：分支可獨立執行、輸出可低成本匯總、資料量超過單一 context——三者同時成立才有量化收益（如廣度型研究：Anthropic 內部評測 +90.2%）。
2. **控制算力後優勢大幅縮水**：同 token 預算下，單代理在多跳推理追平或勝出；多代理辯論也打不過 self-consistency。
3. **序列依賴任務會變差**：規劃類任務多代理 −39%~−70%，多數 coding 任務單代理基線已高。
4. **共享額度是硬約束**：多代理 token 約為聊天 15×；agent 不會憑空變出算力，只會排隊搶同一條水管。
5. **模型越強，分身的價值越小**，但 context 裝不下的廣度任務會長期存在。

## 安裝與使用方式

本專案是純靜態網站，沒有需要安裝的相依套件，也不需要 build。

- **線上閱讀**：直接開啟 <https://tboydar.github.io/multi-agent-vs-single-agent-zh/>。
- **本地預覽**：直接用瀏覽器開啟 `index.html`；或在 repo 根目錄執行：

  ```bash
  python3 -m http.server --bind 127.0.0.1 8000
  ```

  再到瀏覽器開啟 `http://127.0.0.1:8000/`。

- **Markdown 學習資料**：依序閱讀 `docs/01` 到 `docs/05`，最後查閱 `docs/references.md`。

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
│   └── css/style.css       全站樣式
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

## GitHub Pages

公開網址：<https://tboydar.github.io/multi-agent-vs-single-agent-zh/><br>
（來源：`main` 分支根目錄的靜態檔案，無需 build）

## 授權

MIT License。內容為對公開來源的二手整理與教學改寫，引用請以原始論文為準。
