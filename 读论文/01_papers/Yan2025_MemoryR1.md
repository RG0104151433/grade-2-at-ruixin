---
citekey: "Yan2025_MemoryR1"
title: "Memory-R1: Enhancing Large Language Model Agents to Manage and Utilize Memories via Reinforcement Learning"
authors: "Sikuan Yan*, Xiufeng Yang*, Zuchao Huang, Ercong Nie, Zifeng Ding, Zonggen Li, Xiaowen Ma, Jinhe Bi, Kristian Kersting, Jeff Z. Pan, Hinrich Schuetze, Volker Tresp, Yunpu Ma†"
affiliations: "LMU Munich, MCML, TUM, University of Cambridge, HKU, TU Darmstadt, University of Edinburgh"
arxiv_id: "2508.19828"
arxiv_version: "v5 (2026-01-14)"
year: 2025
venue: "arXiv"
paper_type: method
purpose: [baseline, idea-mining]
target_tier: L3
tier: L1
status: reading
decision: promote-L3
topics: [llm-agent, agent-memory, reinforcement-learning]
code_url: ""
pdf_path: "../00_inbox/Memory-R1 (arXiv 2508.19828) - Enhancing LLM Agents to Manage and Utilize Memories via RL.pdf"
parsed_path: "./_parsed/Yan2025_MemoryR1/"
rating: 0
created: 2026-12-23
updated: 2026-12-23
---

# Yan2025_MemoryR1 — Memory-R1: Enhancing Large Language Model Agents to Manage and Utilize Memories via Reinforcement Learning

> **读前意图（Read with Intent）**：[用户填写：这是一篇必须精读的论文，你希望从它身上重点搞懂或拿走什么？（如：RL 如何训练记忆管理 / 复现基线 / 找改进 Idea）]
> **关联资产**：专题矩阵 [[LLM_Agent_Memory_Matrix]] ｜ 复现索引 [05_repro](../05_repro/README.md) ｜ 原始 PDF [Memory-R1.pdf](../00_inbox/Memory-R1%20(arXiv%202508.19828)%20-%20Enhancing%20LLM%20Agents%20to%20Manage%20and%20Utilize%20Memories%20via%20RL.pdf)

---

## Part 1：L1 简单了解（Triage / Glance，5–15 min）

> **阅读区**：标题、摘要（p.1）、Fig. 1（p.2）、Fig. 2（p.4）、Table 1（p.6）、Conclusion & Limitations（p.8–9）。

### 1.1 一句话 TL;DR（用自己的话）
- **[用户填写]**：

### 1.2 5C 快速评估
| 维度 | 评估内容（带原文锚点） |
| :--- | :--- |
| **Category（类别）** | 方法与框架创新（RL 微调的 LLM 外部记忆管理与利用框架，`[Sec 1, p.1–2]`） |
| **Context（承接谁）** | 外部记忆/RAG 智能体（`MemGPT`, `Mem0`, `A-Mem`, `MemoryOS`）+ 结果驱动 LLM RL（`PPO`, `GRPO`, `Search-R1`, `ToolRL`）`[Sec 2, p.3]` |
| **Correctness（大体靠谱吗）** | [用户填写：初看假设与主实验结果是否合理？] |
| **Contributions（核心贡献）** | 1. 双智能体 RL 记忆框架：Memory Manager（`ADD/UPDATE/DELETE/NOOP`）+ Answer Agent（Memory Distillation）`[Sec 1, p.2]`<br>2. 数据高效微调：仅用 152 条训练 QA 对（PPO/GRPO）即可在 LoCoMo 上大幅超越强基线 `Mem0`/`MemoryOS`/`Memory-SFT` `[Sec 1, p.2; Table 1, p.6]`<br>3. 跨规模（3B–14B）与零样本跨数据集泛化（MSC, LongMemEval）及奖励/蒸馏/延迟系统分析 `[Sec 4.3–4.4, p.6–8]` |
| **Clarity（可读性）** | [用户填写：读完摘要与图 1/图 2 后的主观感受] |

### 1.3 全文结构与核心图表导航（已核实页码）
- **Abstract & Sec 1 Introduction**（p.1–2）：无状态痛点、Teaser 对比图 `Fig. 1 (p.2)`
- **Sec 2 Related Work**（p.3）：`2.1` Memory-Augmented Agents、`2.2` LLM & RL
- **Sec 3 Method**（p.3–5）：总览图 `Fig. 2 (p.4)`
  - `Sec 3.1` RL Fine-tuning for Memory Manager（p.3–4）：策略 `Eq.(1)`、PPO `Eq.(2)`、GRPO `Eq.(3)`、EM Reward `Eq.(4)`
  - `Sec 3.2` RL Fine-tuning for Answer Agent（p.4–5）：60 条候选记忆蒸馏、策略 `Eq.(5)`、重要性比率 `Eq.(6)`
- **Sec 4 Experiments**（p.5–8）：
  - `Sec 4.1` 实验设置（p.5）：LoCoMo `152/81/1307` 划分、指标 `F1/B1/J`、5 个 Baseline（含 GPT-5 蒸馏的 `Memory-SFT`）
  - `Sec 4.2` 主实验（p.5–6）：`Table 1 (p.6)`（LLaMA-3.1-8B & Qwen-2.5-7B）
  - `Sec 4.3` 泛化与可扩展性（p.6–7）：`Fig. 3 (p.6)`（Qwen 3B/7B/14B）、`Fig. 4 (p.6)`（LoCoMo/MSC/LongMemEval）
  - `Sec 4.4` 消融与分析（p.7–8）：`Fig. 5 (p.7)` 组件消融、`Fig. 6 (p.8)` 更强 Manager 叠加增益、`Fig. 7 (p.8)` PPO vs GRPO 曲线、`Table 2 (p.8)` J-reward vs EM-reward、`Fig. 8 (p.8)` 蒸馏 vs Reranker 延迟精度权衡
- **Sec 5 Conclusion & Limitations**（p.8–9）：仅评测对话数据、两个 Agent **分开训练**而非端到端 MARL
- **Appendix 索引**（p.11–20）：`A` 真实案例、`B` 数据构造、`C` LLM-as-a-Judge 细节、`D` 训练超参与实现细节、`F` 分题型明细、`G` 额外延迟/重排分析

### 1.4 L1 验收与止损门禁
- [ ] **30 秒闭卷口述测试**：合上原文，能用 1–2 句话说清本文解决什么问题、核心由哪两个模块构成、用什么训练信号。
- **分流结论**：`[x] 晋级 L2 → L3（用户指定必须精读）`

---

## Part 2：L2 略读 / 泛读（Structural Skim，30–60 min）

### 2.1 前人痛点与本文核心假设
- **现有方法的具体痛点**：[用户填写]
- **本文押注的核心假设（Core Hypothesis）**：[用户填写]

### 2.2 方法骨架与输入输出流
> [用户填写：合上原文后，用自己的话完善或重画下方数据流]

```mermaid
flowchart LR
    Turn["新对话轮次"] --> Ext["信息抽取 x"]
    Ext --> RAG1["RAG 检索旧记忆 M_old"]
    RAG1 --> MM["Stage 1: Memory Manager (RL)\n输出 (o, m')"]
    MM --> Bank[("外部记忆库")]
    Q["用户问题 q"] --> RAG2["RAG 检索 Top-60 候选 M_ret"]
    Bank --> RAG2
    RAG2 --> AA["Stage 2: Answer Agent (RL)\nMemory Distillation → 答案 y"]
```

### 2.3 主实验与消融实验核心结果（待核对并补充解读）
- **主表定位**：`[Table 1, p.6]`（LoCoMo Overall 指标，待 L2 阶段结合原文核对并填表）
- **消融实验关键发现**：`[Fig. 5, p.7]`、`[Fig. 6–8, Table 2, p.8]`（[用户填写：哪个组件掉点最严重？为何不用 J-reward 而用 EM-reward？]）

### 2.4 作者承认的 Limitations & 待补前置文献
- **作者自述局限**（`[Limitations, p.9]`）：
  1. 评测局限于多轮对话数据集（向多模态扩展未验证）；
  2. Memory Manager 与 Answer Agent 是**分别独立训练**的（为稀疏奖励下的训练稳定性），尚未实现端到端多智能体联合 RL（MARL）。
- **待补关键前置文献（硬约束：`Depth <= 2`）**：

| 文献 / 概念 | 递归深度 | 为什么需要看 | 拟读深度 |
| :--- | :--- | :--- | :--- |
| Mem0 (Chhikara et al., 2025) | Depth 1 | 本文直接沿用其 `{ADD, UPDATE, DELETE, NOOP}` 算子集与 60 条检索设置，也是核心 Baseline | L1 / 略查 |
| GRPO (Shao et al., 2024, DeepSeekMath) | Depth 1 | 本文效果最好的 RL 优化算法，需彻底搞懂无 Critic 组内相对优势 | 原子概念卡 `03_concepts/` |
| LoCoMo (Maharana et al., 2024) | Depth 1 | 唯一训练集 + 核心主测基准，需了解其数据形态与为何剔除 adversarial 子集 | L1 / 看附录 B |

### 2.5 L2 验收与晋级 L3 门禁
- [ ] **白纸骨架测试**：合上论文，能独立画出 Stage 1 & Stage 2 数据流、说清奖励信号与 3 个消融结论。
- [x] **晋级 L3 确认**：核心必精读论文。

---

## Part 3：L3 精读（Deep Dive & Re-implementation，2–6h+）

### 3.1 读前反构想（Pre-reading Design — 看 Sec 3 细节与附录前先写！）
- **[用户填写] 如果由你来用 RL 训练 LLM 管理并利用长期记忆：**
  1. 你会如何定义状态、动作空间与奖励函数？
  2. 当一个记忆操作（如第 5 轮的 `UPDATE`）直到第 50 轮才影响某个 QA 答案时，训练上会遇到什么棘手问题（如信用分配 / 奖励稀疏 / 数据构造）？你会怎么解？
- **读完 Sec 3 & Appendix B/D 后对照反思**：[用户填写]

### 3.2 核心公式、算法与边界条件逐项拆解
- **机制 1：Memory Manager 策略与 PPO/GRPO 目标**（`[Sec 3.1, Eq.(1)–(3), p.4]`）
  - 重点检验：`(o, m')` 是联合生成的文本序列吗？GRPO 的 $A_i = \frac{r_i - \text{mean}(r)}{\text{std}(r)}$ 在整组奖励全为 0 或全为 1（$\text{std}(r)=0$）时怎么处理？
  - [用户填写/陪推笔记]：
- **机制 2：Outcome-driven EM Reward & 冻结 Answer Agent 机制**（`[Sec 3.1, Eq.(4), p.4; Sec 4.4, Table 2, p.8]`）
  - 重点检验：EM（Exact Match）对长答案或同义表达有多苛刻？为什么用冻结的 Answer Agent 给 Memory Manager 打分不会导致分布偏移？训练数据（152 条 QA）具体怎么构造成 Manager 的单步训练样本（核查 `Appendix B.2`）？
  - [用户填写/陪推笔记]：
- **机制 3：Answer Agent 的 Memory Distillation Policy**（`[Sec 3.2, Eq.(5)–(6), p.5]`）
  - 重点检验：60 条候选记忆的上下文长度是多少？所谓“Memory Distillation”是显式结构化输出 `<selected_memories>` 再推理，还是隐式在 CoT 里筛选（核查 `Appendix A.2` 与 Prompt 模板）？
  - [用户填写/陪推笔记]：

### 3.3 实验公平性与可信度审计（Audit）
| 审计项 | 核查结果（带原文/附录锚点） | 潜在疑点 / 风险 |
| :--- | :--- | :--- |
| **Baseline 公平性** | 待核查 `Sec 4.1`、`Table 1`（例如：为什么 Qwen-2.5-7B 上 GRPO 在 Multi-Hop 从 PPO 的 53.01 掉到 40.96？） | |
| **训练数据与防泄漏** | 待核查 `Appendix B`（152 条训练 QA 与 1307 测试 QA 是按对话切分还是按 QA 切分？有没有共享同一段对话历史？） | |
| **评估指标可靠性** | 待核查 `Appendix C`（LLM-as-a-Judge 用的什么模型与 Prompt？EM 奖励对不同题型是否偏心？） | |
| **超参敏感度与成本** | 待核查 `Appendix D`（训练用了什么框架——参考文献列了 HybridFlow/veRL、几张卡、训练多久、rollout 成本？） | |
| **Failure Cases** | 待核查 `Appendix A` 与 `Appendix G` | |

### 3.4 模拟顶会审稿（Mock Review — Reviewer #2 视角）
- **Summary（3 句话客观概括）**：[用户填写]
- **Strengths（硬亮点）**：[用户填写]
- **Weaknesses & Overclaims（最脆弱的假设、论证漏洞或过度宣称）**：[用户填写]
- **Questions for Authors（Rebuttal 最想追问的 3 个问题）**：[用户填写]

### 3.5 代码复现与实操记录
- **官方代码 / 关键超参位置**：待核查附录 D / 外部检索开源仓库
- **复现阶段**：`[ ] 跑通 Demo` → `[ ] 复现主 Baseline` → `[ ] 消融/替换一个模块`

### 3.6 读研同源：写作与作图偷师
- **叙事与句式**：[用户填写，同步至 [[Writing_&_Figure_Bank]]]
- **图表设计**：[用户填写，重点看 `Fig. 1`、`Fig. 2`、`Fig. 5`、`Fig. 8`]

### 3.7 科研产出与三项复利沉淀（封板前必检）
- **对我的启发 / 可执行 Next-step Idea（至少 1 条）**：[用户填写]
- [ ] **沉淀 1（横向入表）**：已补全 [[LLM_Agent_Memory_Matrix]] 中 `Yan2025_MemoryR1` 一行
- [ ] **沉淀 2（原子概念）**：已将核心概念（如 `GRPO`、`Outcome-driven RL for Agent Memory`、`Memory Distillation`）至少抽离 1 张至 `03_concepts/`
- [ ] **沉淀 3（产出孵化）**：已将 Gap/Idea 记入 [[Idea_Backlog]]，生词记入 [[Glossary]]
- [ ] **终极验收（Anteroom Test）**：脱离笔记与 AI，能完整向组会讲清本文动机、机制、最弱假设以及自己的下一步计划。
