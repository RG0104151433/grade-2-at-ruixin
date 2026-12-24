# WORKFLOW_CHANGELOG.md — 论文阅读框架反馈与演进日志

> **设计原则（融合马斯克五步法 & Laura Tan 方法 08）**：
> 1. **纠正记录是最值钱的协作资产**：每次你觉得“这里别扭 / 太重 / 不顺手 / 缺一块”，都是优化本系统的最高价值信号；
> 2. **任何流程改动必须有真实痛点出处（Make requirements less dumb）**，绝不因为“听起来高级”就盲目堆功能；
> 3. **优先做减法（10% 加回法则）**：宁可先砍掉冗余字段，真用不到就不留，等确实痛了再加回来。

---

## 记录模板（每次调整复制新增在最上方）

```markdown
## vX.Y（YYYY-MM-DD）— 简短主题
- **触发来源 / 用户反馈**：（在实际读哪篇论文、哪一步暴露出的摩擦，或引入了什么新方法论）
- **核心判断**：（问题本质是什么）
- **具体变更（删 / 改 / 增）**：
  - 删：...
  - 改：...
  - 增：...
- **受影响文件**：`...`
- **待观察验证**：（跑完下 1 篇后检验什么指标？若不好用如何回滚？）
```

---

## v1.2（2026-12-24 晚）— 吸收 10 篇一线科研方法论笔记：上线问题库、遮罩预测、争议地图与 AI 双阶段隔离
- **触发来源 / 用户反馈**：
  1. 研读 `新建文件夹/`（现归档于 `99_system/references/`）中 10 篇关于 AI 依赖自救、Idea 双阶段构思、NeurIPS 2026 Poster 心得、五步逼问法、Vivek Nair 方法论、蜜柚 AI 科研 4 招、挖顶刊五步、9 年科研训练、Laura Tan AI 8 法、马斯克五步工作法的笔记；
  2. 用户认可 P0+P1+P2 全部调整方向，并要求同步更新 `Yan2025_MemoryR1.md` 与 `READER.md`，同时启用本演进日志持续记录后续阅读中的真实反馈。
- **核心判断**：
  - 现有 v1.1 的防幻觉与漏斗方向完全正确，但在**「品味预测训练」「问题库先于 Idea 库」「争议地图」「AI 双阶段 Idea 隔离」**上可显著增强；同时必须贯彻马斯克五步法**“严防流程膨胀、明确选填与延后”**，防止单篇模板变重。
- **具体变更（删 / 改 / 增）**：
  - **删/减压**：在单篇模板 L3 中明确标注 `3.5 复现`、`3.6 写作偷师` 在冷启动/时间紧时允许留白延后，禁止为了填满格子卡死主线；清理根目录 `新建文件夹/` 归档至 `99_system/references/`。
  - **改（单篇模板 & 当前在读笔记）**：在 `paper_progressive.md` 与 `Yan2025_MemoryR1.md` 的 L2 `2.3` 中加入 1 行 **「遮罩预测」**（先猜结果再对表打脸）与 **「作者关键决策的 Why + 图表主张映射」**；在 `3.7` 改为优先沉淀真问题至 Problem Bank（保留用户已填全部原文）。
  - **改（问题库优先）**：将 `04_ideas_and_writing/Idea_Backlog.md` 升级为「Problem Bank + Idea 孵化池」，内置假设自测句式（`假定 A → 失效 B`）、3 件事快筛门禁与 2 周最小实验（先写死“什么结果算猜错”）。
  - **增（专题矩阵接口）**：在 `topic_matrix.md` 与 `LLM_Agent_Memory_Matrix.md` 增加「争议地图（共识/分歧/空白 + Limitations 原文页码摘录）」与「2×2 空白定位表」（注明读满 3–5 篇后启用）。
  - **增（AI 协作武器库 & 日志）**：在 `AGENTS.md` 与 `READER.md` 补入生产型/成长型分级、按需工具（`Empirical`、`Reframing`、`Attack the Premise`、`Solo 组会`）、外置 `【Idea 双阶段隔离】` 协议与周期闭卷校准；正式启用 `99_system/WORKFLOW_CHANGELOG.md`。
- **受影响文件**：`99_system/WORKFLOW_CHANGELOG.md`、`99_system/references/`、`99_system/templates/paper_progressive.md`、`99_system/templates/topic_matrix.md`、`01_papers/Yan2025_MemoryR1.md`、`02_topics/LLM_Agent_Memory_Matrix.md`、`04_ideas_and_writing/Idea_Backlog.md`、`AGENTS.md`、`READER.md`、`README.md`。
- **待观察验证**：用户在接下来精读 `Yan2025_MemoryR1` 的 Stage 2（遮罩预测 + 决策 Why）与 Stage 3 时，检验新增字段是否“顺手有启发”而非“增加填表负担”；若有冗余随时删减并记录 `v1.3`。

---

## v1.1（2026-12-24 上午）— 拆解 L1 5C 大表，消除新手“表演式填空”摩擦
- **触发来源 / 用户反馈**：
  - 用户在实战精读第一篇论文 `Yan2025_MemoryR1` 填完 `1.1 一句话 TL;DR` 后反馈：① `1.2 5C 评估` 过于靠前，依赖阅读全文才能回答；② 初次接触该领域，第一眼确实看不出什么问题。
- **核心判断**：
  - 原版 Keshav 5C 默认读者是已有领域参照系的熟手；强行让新手在 L1 填 `Correctness` 或硬凑“质疑点”，会导致破坏漏斗或表演式填空，且 `Category/Contributions` 与 `1.1 TL;DR` 重复。
- **具体变更（删 / 改 / 增）**：
  - 删：移除 L1 的 `1.2 5C 快速评估` 整张 5 行表格；
  - 改：L1 瘦身为 `1.1 TL;DR + 1.2 结构页码导航 + 1.3 体感与分流门禁`，其中「好奇点/陌生点」设为**明确选填（允许留空）**；
  - 改：将 `Context（前人谱系）` 后移至 L2 `2.1`；将 `Correctness` 严格归位至 L3 `3.3–3.4`（实验审计与 Mock Review）。
- **受影响文件**：`99_system/templates/paper_progressive.md`、`01_papers/Yan2025_MemoryR1.md`、`READER.md`、`AGENTS.md`。
- **待观察验证**：用户在完成 `Yan2025_MemoryR1` L1→L2 衔接时，是否体感更顺畅、无行政填表压力。

---

## v1.0（2026-12-23）— 初始工作流 MVP 搭建
- **触发来源 / 用户反馈**：
  - 基于第一阶段理论调研（Keshav 三遍法 / Andrew Ng / 李沐 / Zettelkasten / Plain-Text-First + AI 认知护栏），在独立目录 `读论文/` 落地首版体系，并以 `Memory-R1 (arXiv 2508.19828)` 作为首篇实战 L3 精读样本。
- **具体变更**：
  - 增：搭建 `00_inbox` ~ `05_repro` + `99_system` 7 目录骨架、`.gitignore`（排除 PDF 与 `_parsed/`）、`.vscode` 4 插件推荐配置、4 套标准模板、`AGENTS.md`、`README.md`、`READER.md` 及首批复利池文件。
- **待观察验证**：以 `Yan2025_MemoryR1` 跑通一次完整 L1→L3 端到端冒烟测试，收集真实摩擦点并持续迭代。
