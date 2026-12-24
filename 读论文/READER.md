# READER.md — 论文精读全流程操作手册（随时速查）

> **本文件用途**：当你读到一半卡住或忘记“下一步该干什么、该打开哪个文件、该怎么让 AI 配合、做到什么程度才算过关”时，随时打开本手册按图索骥。
> 本手册覆盖一篇论文从 **入库 → L1 速筛 → L2 略读 → L3 精读 → 代码复现 → 三项复利沉淀封板** 的全生命周期。

---

## 一、全局轮廓：我现在在哪一步？应该干什么？

```mermaid
flowchart TD
    S0["Stage 0: 开箱与分屏就位\n(5 min)"] --> S1["Stage 1: L1 速筛与全景定位\n(5–15 min)"]
    S1 -->|"门禁 1: 30 秒闭卷口述\n(无关/低质直接止损归档)"| S2["Stage 2: L2 略读与骨架成型\n(30–60 min)"]
    S2 -->|"门禁 2: 白纸骨架测试\n(仅作背景则入矩阵止步)"| S3A["Stage 3A: 读前反构想\n(15 min，先于细读公式)"]
    S3A --> S3B["Stage 3B: 公式 / Prompt / 算法陪推\n(1–2h)"]
    S3B --> S3C["Stage 3C: 实验公平性审计 & Mock Review\n(1–1.5h)"]
    S3C -->|"门禁 3: Anteroom 组会压测"| S4["Stage 4: 代码/实操复现\n(05_repro, 剥洋葱三阶段)"]
    S3C --> S5["Stage 5: 三项复利沉淀 + 封板复盘\n(30–45 min)"]
    S4 -.-> S5
```

### 六阶段极简速查表

| 阶段 | 建议时间盒 | 你要打开/更新的文件 | AI 配合模式 | 过关门禁（做到什么才进入下一阶段） |
| :--- | :--- | :--- | :--- | :--- |
| **Stage 0** 开箱就位 | 5 min | `00_inbox/` PDF + `01_papers/<citekey>.md` | 元数据核实 & 页码导航 | 摆好三分屏 + 写下 1 句「读前意图」 |
| **Stage 1** L1 速筛 | 5–15 min | `01_papers/<citekey>.md` **Part 1** + `Glossary.md` | `【L1 速筛】` | **30 秒闭卷口述**通过 + 决定止损或升 L2 |
| **Stage 2** L2 略读 | 30–60 min | `01_papers/<citekey>.md` **Part 2** | `【L2 略读】` | **白纸骨架测试**通过 + 决定入矩阵止步或升 L3 |
| **Stage 3** L3 精读 | 2.5–4h（分 2–3 块） | `01_papers/<citekey>.md` **Part 3.1–3.4** | `【L3 精读】`（导师 + Reviewer #2） | **Anteroom Test（脱稿讲清机制+弱点+下一步）**通过 |
| **Stage 4** 实操复现 | 按需（跨 1–3 天） | `05_repro/` + **Part 3.5** | 代码/超参/Reward 对齐陪读 | `跑通 Demo → 对齐 Baseline → 改通 1 个模块` |
| **Stage 5** 复利封板 | 30–45 min | `02_topics/` + `03_concepts/` + `04_ideas_and_writing/` | 检查沉淀遗漏 & 复盘工作流 | 3 项沉淀全部勾满 + YAML 改 `status: done` |

---

## 二、逐阶段详细执行 SOP（含可勾选 Checklist）

### Stage 0：开箱准备与环境就位（5 min）
1. **放好文件**：原始 PDF 放入 `00_inbox/`（绝不提交 Git）；从 `99_system/templates/paper_progressive.md` 新建 `01_papers/{FirstAuthor}{Year}_{ShortTitle}.md`（若是综述论文，改用 `survey_note.md`）。
2. **核实元信息**：确保 YAML 的 `citekey`、`title`、`year`、`arxiv_id`、`purpose`（读前意图标签）真实准确，同步把 BibTeX 记入 `99_system/library.bib`。
3. **摆好 VS Code 黄金三分屏**：
   - **左栏**：原 PDF（看原图、排版、原始表格）
   - **中栏**：`01_papers/<citekey>.md`（填空与思考）
   - **右栏**：AI 对话框
4. **勾选过关**：
   - [ ] 已在笔记顶部写下 1 句话 **「读前意图（Read with Intent）」**（明确为什么读、最高计划读到 L1/L2/L3）。

---

### Stage 1：L1 简单了解（Triage / Glance，5–15 min）
* **必读区**：标题、作者/机构/年份、Abstract、Teaser 图（`Fig. 1`）、总框架图（`Fig. 2`）、主结果表（`Table 1`）、Conclusion & Limitations。
* **明确跳过**：正文细节、Related Work、所有公式推导与附录。
* **你要做什么**：
  - [ ] 填完笔记 **Part 1.1**（用自己的话写 1 句 TL;DR，已涵盖论文定位与核心贡献，禁止直接照抄摘要）。
  - [ ] 勾选笔记 **Part 1.3** 的快速体感（可读性 / 前置门槛）；若有顺手冒出的好奇点或陌生点可随手记一行（**选填，没想法直接留空，绝不表演式填空**）。
  - [ ] 遇到陌生术语先记进 `04_ideas_and_writing/Glossary.md`，**绝不停下来查半小时打断心流**。
* **人机分工**：给 AI 发 `【L1 速筛】`，让 AI 提供结构页码导航与单层术语直觉，并向你提出 **2 道 30 秒闭卷口述题**。
* **止损/晋级门禁**：
  - [ ] **30 秒闭卷口述通过**：不看原文，用 1–2 句话说清“在什么领域、解决什么痛点、核心用什么路子”。
  - [ ] 做出分流决定：无关/低质/缺前置 → 贴 `archived` 或 `need-prereq` **果断止损**；方向相关 → YAML `tier` 改为 `L2` 进入 Stage 2。

---

### Stage 2：L2 略读 / 泛读（Structural Skim，30–60 min）
* **必读区**：Introduction 痛点与贡献、Related Work 谱系位置、Method 主骨架与输入输出流（先不抠公式证明）、Experiments 主表与消融实验、Limitations、关键参考文献。
* **明确跳过**：复杂数学证明、边角实现细节与次要附录。
* **你要做什么**：
  - [ ] 填完 **Part 2.1**：承接的前人谱系（Context，读完 `Related Work` 后填）+ 前人具体痛点 + 本文押注的核心假设（标明节号）。
  - [ ] 填完 **Part 2.2**：用文字流或 Mermaid 画出 `Input → 核心模块 → Output` 完整数据流。
  - [ ] 填完 **Part 2.3**：搞清相比最强 Baseline 赢在哪、消融实验证明了哪个模块真正有效。
  - [ ] 填完 **Part 2.4**：列出作者自述局限 + 待补前置文献表（**硬红线：引用递归深度 `Depth <= 2`**，超过 2 层说明应补综述/教材而非套娃）。
* **人机分工**：给 AI 发 `【L2 略读】`，让 AI 协助把主表/消融表数字精准整理成带页码锚点的 Markdown 表格，并对你发起 **「白纸骨架抽查」**。
* **止损/晋级门禁**：
  - [ ] **白纸骨架测试通过**：合上原文，能独立画出方法主流程、说出与前人最本质区别及核心消融结论。
  - [ ] 晋级判断：仅作背景/增量微调 → 立刻写入 `02_topics/` 对比矩阵后归档止步；满足 **「需复现作 Baseline / 范式奠基文 / 与我痛点高度同构」** 三选一 → YAML `tier` 改为 `L3` 进入 Stage 3。

---

### Stage 3：L3 硬核精读（Deep Dive，2.5–4h+，拆成 45–60 min 时间盒）

#### Stage 3A：读前反构想（Pre-reading Design，15 min，**先于细读 Method 执行**）
* **你要做什么**：
  - [ ] 在钻进公式细节和附录之前，先填完 **Part 3.1**：*“如果由我来解本文的问题，架构 / 目标函数 / 训练策略 / 奖励函数我会怎么设计？预计最大的坑在哪？”*
  - [ ] 等 Stage 3B 读完后再回来补写“对比反思：为什么作者没选我的方案，或作者的设计妙在哪？”

#### Stage 3B：核心公式、Prompt 与算法逐行陪推（1–2h）
* **必读区**：Method 全部公式、核心伪代码（Algorithms）、附录中的完整 Prompt / 数据构造 / 实现超参。
* **你要做什么**（填 **Part 3.2**）：
  - [ ] 对每一条关键公式检验 4 件事：① 每个符号的物理意义；② 输入输出维度/格式；③ 隐含成立前提；④ **极端边界条件下是否会失效或退化**。
  - [ ] 遇到双栏公式乱码或细节不清，核对原 PDF 图像或 `01_papers/_parsed/` 源码，**绝不靠猜**。
* **人机分工**：给 AI 发 `【L3 精读】`，让 AI 逐项陪推并附 `[Sec / Eq / Appendix]` 精确锚点；前置概念坚持“单层最小够用解释”。

#### Stage 3C：实验公平性审计 + 模拟审稿（Mock Review）+ 组会压测（1–1.5h）
* **必读区**：Experiments 全部主表/子表/消融图、Appendix 中的案例（Case Study）、分题型明细、裁判 Prompt、算力与延迟分析。
* **你要做什么**：
  - [ ] 填完 **Part 3.3（实验公平性审计表）**：像侦探一样核查 5 项——① Baseline 是否公平/有无异常掉点；② 训练集与测试集切分有无泄漏、**正文与附录数字/设定是否前后一致**；③ 评估指标（含 LLM-as-a-Judge）有无偏置；④ 算力/显存/推理延迟开销；⑤ Failure Cases 死在哪类样本上。
  - [ ] 独立填完 **Part 3.4（Mock Review — Reviewer #2 视角）**：写出 `Summary`、`Strengths`、`Weaknesses & Overclaims`、`Questions for Authors`。
* **人机分工**：等你独立写出审计与批判后，让 AI 切换为 **Reviewer #2**，对你发起 3–5 轮 **Anteroom Test（组会压测追问）**，指出你可能漏掉的隐含假设与漏洞。
* **过关门禁**：
  - [ ] **Anteroom Test 通过**：脱离笔记与 AI，能向组会完整讲清本文动机、核心机制、最弱假设及自己的下一步想法。

---

### Stage 4：代码与实操复现闭环（按需推进，落盘 `05_repro/`）
* **“剥洋葱”三阶段执行法**（在 `05_repro/` 建日志并同步链接到笔记 **Part 3.5**）：
  - [ ] **第 1 层（跑通 Demo）**：核实官方/社区代码库与论文附录超参是否一致，配通最小环境跑通单条样例（算力不足时优先跑通推理/Prompt 链路）。
  - [ ] **第 2 层（对齐 Baseline）**：在固定种子与评测脚本下对齐主表的一个子集指标。
  - [ ] **第 3 层（动手魔改/消融）**：替换或关闭一个核心模块（如 Reward、过滤策略、算子），验证你自己在 Stage 3C 产生的假设。

---

### Stage 5：三项复利沉淀 + 读研同源 + 封板复盘（30–45 min，**封板必做**）

> 不做这一步，读得再细半年后也会退化成“只记得读过”；做完这一步，每篇精读论文都会成为长期可复用的科研资产。

1. **沉淀 1 — 横向入专题矩阵（`02_topics/`）**：
   - [ ] 在对应专题矩阵补全本篇完整一行（痛点 / 机制 / 假设 / 指标 / 局限 / 启发），并更新技术演进树（每积累 5–10 篇做一次横向总复盘）。
2. **沉淀 2 — 抽离原子永久概念卡（`03_concepts/`）**：
   - [ ] 使用 `99_system/templates/concept_atomic.md`，将本篇学到的通用可复用机制（一卡一概念）抽离到 `03_concepts/`，并用 `[[双链]]` 挂回本篇笔记。
3. **沉淀 3 — 科研产出与读研同源（`04_ideas_and_writing/`）**：
   - [ ] **Idea 孵化**：将发现的假设漏洞、未测场景或迁移改造思路记入 `04_ideas_and_writing/Idea_Backlog.md`（至少 1 条可执行 Next-step Idea）。
   - [ ] **读研同源**：花 10 分钟剥离技术内容看表达形式，把高分句式与神图设计拆解收入 `04_ideas_and_writing/Writing_&_Figure_Bank.md`。
   - [ ] **术语清空**：批量消化本轮记入 `04_ideas_and_writing/Glossary.md` 的生词。
4. **封板与工作流微调**：
   - [ ] 更新 `01_papers/<citekey>.md` 的 YAML：`tier: L3`、`status: done`、`decision: mastered`、补全 `rating` 与 `updated`。
   - [ ] 同步更新 `README.md` 的在读队列。
   - [ ] （学术严谨红线）凡准备写入 PPT/报告/自己论文的数字，最后回原 PDF 对应页码人工复核一遍。
   - [ ] 若本轮发现模板字段多余或 AI 追问节奏不顺手，花 5 分钟顺手微调模板或 `AGENTS.md`。

---

## 三、给 AI 发指令速查表（直接复制使用）

| 你想让 AI 做什么 | 直接发送的口令 |
| :--- | :--- |
| 开始速筛一篇新论文 | `【L1 速筛】请核实 00_inbox/xxx.pdf 元数据，初始化笔记并给我结构导航和 30 秒口述检验题。` |
| 推进到 L2 略读 | `【L2 略读】我读完了骨架，请帮我核对主表和消融实验关键数字，然后对我做白纸骨架抽查。` |
| 进入 L3 读前反构想 | `【L3 精读】我要开始精读 <citekey> 的 Method 了，先别剧透细节，先给我出 1–2 个读前反构想设计题。` |
| 逐行陪推公式或算法 | `【L3 精读】请陪我逐项拆解 [Sec X.X, Eq.(Y)] 的符号物理意义、维度与极端边界条件（附原文锚点）。` |
| 问一个陌生前置概念 | `请按单层解释护栏（1 句直觉 + 最小公式 + 在本文里的作用）解释 <术语>，别展开成教科书。` |
| 开启审稿人压测 | `【L3 精读】我写完了实验审计和 Mock Review（在笔记 Part 3.3–3.4），请你切换为 Reviewer #2 挑刺并对我做 Anteroom 压测。` |
| 收尾复利沉淀 | `本篇 L3 已读完，请对照 Stage 5 帮我检查矩阵、原子概念卡、Idea 池、写作库和 Glossary 的沉淀清单。` |

---

## 四、当前实战专页地图：`Yan2025_MemoryR1`（Memory-R1，20 页）

对应笔记：[01_papers/Yan2025_MemoryR1.md](01_papers/Yan2025_MemoryR1.md) ｜ 原 PDF：`00_inbox/Memory-R1 (arXiv 2508.19828)...pdf`

| 阶段 | 本篇精准阅读锚点（页码 / 图表 / 附录） | 本篇重点攻克的问题 |
| :--- | :--- | :--- |
| **Stage 1 (L1)** | Abstract (p.1)、`Fig. 1` (p.2)、`Fig. 2` (p.4)、`Table 1` (p.6)、Conclusion & Limitations (p.8–9) | 搞清双 Agent 分工、152 条 QA 训练的数据效率、与 Vanilla/Mem0 的直观区别 |
| **Stage 2 (L2)** | `Sec 1–2` (p.1–3)、`Sec 3` 骨架 (p.3–5)、`Sec 4.1–4.4` (p.5–8：`Table 1`, `Fig. 3–8`, `Table 2`) | 顺通 Stage 1 & Stage 2 数据流；看懂 4 组消融结论；标出 `Depth <= 2` 前置（`Mem0`、`GRPO`、`LoCoMo`） |
| **Stage 3A (反构想)** | *暂不翻附录*，先填 `Part 3.1` | 自己先设计：无操作标签、长程稀疏奖励下，RL 记忆管理该怎么训？ |
| **Stage 3B (陪推)** | `Sec 3.1–3.2` (`Eq. 1–6`, p.3–5)、`App B.2` (`Alg. 1`, p.13)、`App C` (`Fig. 9–12`, p.13–17)、`App D` (`veRL`/H100/超参, p.15)、`App E` (`Alg. 2–5`, p.15–19) | 吃透 PPO vs GRPO 差异、EM 奖励与冻结机制、两阶段解耦训练、Prompt 中的隐性约束 |
| **Stage 3C (审计)** | `Sec 4` 全节 + `App A` (正反案例, p.11–12) + `App B/C` (数据与裁判, p.12–17) + `App F` (`Table 3–5`, p.17–18) + `App G` (`Fig. 13–14` 延迟, p.17–20) | 核查 Qwen-7B Multi-Hop 异常掉点、正文与附录数值/设置一致性、`LLM-as-a-Judge` 宽松度与长度博弈；完成 Mock Review 与压测 |
| **Stage 4 (复现)** | `App C/D/E` + `05_repro/README.md` | 核实官方/社区 `veRL` 代码；至少跑通 Stage 1 CRUD JSON + Stage 2 Distillation 推理 Demo |
| **Stage 5 (沉淀)** | `LLM_Agent_Memory_Matrix.md`、`03_concepts/`、`Idea_Backlog.md`、`Writing_&_Figure_Bank.md`、`Glossary.md` | 必沉淀概念卡候选：`GRPO`、`Memory Distillation`、`EM vs LLM-Judge 奖励权衡`；拆解 `Fig. 1/2/8` 画法；产至少 1–2 条 Idea 并微调工作流 v1.1 |
