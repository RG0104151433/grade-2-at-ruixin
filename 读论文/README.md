# 论文阅读工作流看板（Paper Reading Workspace）

本目录是一个**本地纯文本优先（Plain-Text-First）+ AI 护栏辅助**的 VS Code 科研论文阅读知识库，融合了 **Keshav 三遍法 / Andrew Ng / 李沐漏斗体系** 与 **Zettelkasten（卡片盒）原子复利体系**。

---

## 一、目录地图

| 目录 / 文件 | 职责 | Git 追踪 |
| :--- | :--- | :--- |
| `00_inbox/` | 原始 PDF 收件箱（待分流） | 否（`*.pdf` 已忽略） |
| `01_papers/` | 单篇文献笔记（`{FirstAuthor}{Year}_{ShortTitle}.md`，L1→L2→L3 原地升档） | 是 |
| `01_papers/_parsed/` | arXiv TeX 源码或高保真 PDF→MD 解析缓存（供 AI 精确读取） | 否（已忽略） |
| `01_papers/attachments/` | 手动截取的关键架构图/结果图 | 是 |
| `02_topics/` | 专题横向对比矩阵（Comparison Matrix）与技术演进树 | 是 |
| `03_concepts/` | 原子永久概念卡（一卡一概念，跨论文复用） | 是 |
| `04_ideas_and_writing/` | 全局产出池：`Idea_Backlog.md`（问题库优先 + Idea 孵化）、`Glossary.md`、`Writing_&_Figure_Bank.md` | 是 |
| `05_repro/` | L3 论文复现笔记、实验记录与外部代码仓索引 | 仅追踪文本/脚本 |
| `99_system/` | 4 套模板（`templates/`）、演进日志（`WORKFLOW_CHANGELOG.md`）、方法论参考库（`references/`）、`library.bib` | 是 |
| `READER.md` | **论文精读全流程操作手册**（Stage 0–5 速查 Checklist + AI 口令 + 专页地图） | 是 |
| `AGENTS.md` | AI 协作宪章（防理解幻觉、强制原文锚点、三档触发协议） | 是 |

---

## 二、标准阅读漏斗 SOP

```text
新 PDF 放入 00_inbox/
  └─▶ 复制 99_system/templates/paper_progressive.md → 01_papers/{Citekey}.md
       └─▶ 【L1 速筛】(5–15 min) ──(无关/低质/缺前置)──▶ 标 archived/need-prereq 止损
             │ (方向相关)
             ▼
           【L2 略读】(30–60 min) ──(仅作背景/引用)──▶ 入 02_topics/ 矩阵归档
             │ (基线复现 / 范式奠基 / 痛点同构)
             ▼
           【L3 精读】(2–6h+) ──▶ 读前反构想 → 公式/实验审计 → Mock Review → 复现 → 三项复利沉淀
```

---

## 三、VS Code 推荐阅读姿态

1. 安装 `.vscode/extensions.json` 推荐的 4 个极简插件（VS Code 右下角会提示一键安装）。
2. 打开**黄金三分屏**：
   - **左栏**：原 PDF（核对排版、原图、原始表格）
   - **中栏**：`01_papers/<citekey>.md`（结构化填空笔记）
   - **右栏**：AI 对话（输入 `【L1 速筛】` / `【L2 略读】` / `【L3 精读】` 触发对应模式）
3. 记住 **三项读后复利沉淀**（每读完 1 篇 L2/L3）：
   - 入矩阵：`02_topics/`
   - 抽概念：`03_concepts/`
   - 攒灵感：`04_ideas_and_writing/Idea_Backlog.md`

---

## 四、当前在读队列（Active Queue）

| Citekey | 论文简称 | 目标深度 | 当前状态 | 专题矩阵 |
| :--- | :--- | :--- | :--- | :--- |
| [[Yan2025_MemoryR1]] | Memory-R1 (arXiv 2508.19828) | **L3 精读** | `reading (L1→L3)` | [[LLM_Agent_Memory_Matrix]] |
