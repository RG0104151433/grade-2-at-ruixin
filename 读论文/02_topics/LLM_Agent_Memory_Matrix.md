---
topic: "LLM Agent Memory & RL-based Memory Management"
status: active
papers_count: 1
created: 2026-12-23
updated: 2026-12-23
---

# LLM Agent Memory — 跨论文对比矩阵与演进树

> **使用规范**：每读完 1 篇该方向的 L2/L3 论文，立刻在下方矩阵中补全该行，并在技术演进树中标出它承接了谁、改了什么。每满 5–10 篇强制复盘一次整体趋势与研究空白。

## 一、跨论文横向对比矩阵（Comparison Matrix）

| 论文（双链） | 年份/会议 | 核心痛点 | 核心方法机制 | 隐含假设 | 核心 Benchmark & 关键指标 | 主要局限 / Vulnerability | 对我的启发 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| [[Yan2025_MemoryR1]] | 2025/2026 (arXiv v5) | *待 L2/L3 精读后填入* | *待填入* | *待填入* | LoCoMo / MSC / LongMemEval (`[Table 1, p.6]`) | *待填入* | *待填入* |

## 二、技术演进树（Evolution Tree）

```mermaid
flowchart LR
    RAG["静态 RAG 记忆\n(LoCoMo RAG)"] --> CRUD["启发式/Prompt 驱动 CRUD 记忆\n(MemGPT / Mem0 / A-Mem / MemoryOS)"]
    CRUD --> RLMem["RL 学习型记忆管理与蒸馏\n(Memory-R1)"]
```

## 三、争议地图与 2×2 空白定位（积累至 3–5 篇同方向论文后启用）

> **说明**：1 篇论文画不出争议地图，先保留轻骨架；读满 3 篇 `Agent Memory` 论文后立刻启动跨文献找冲突与空白。

### 3.1 研究争议地图（Controversy Map）
- **共识区**：*（待积累 3+ 篇后填写）*
- **分歧区（结论打架处与原因）**：
- **空白区（多篇提及但缺系统研究）**：

### 3.2 原文 Limitations / Future Directions 逐字摘录（保留出处与页码）
- `[[Yan2025_MemoryR1]] [Limitations, p.9]`：*（待精读完 L2/L3 后摘录核验）*

### 3.3 2×2 维度空白定位表
| 记忆管理方式 \ 评测场景或挑战 | 多轮纯文本对话（LoCoMo/MSC） | 复杂工具/多模态/长程交互 |
| :--- | :--- | :--- |
| **启发式 / Prompt 规则驱动** | Mem0 / A-Mem / MemoryOS | |
| **RL 学习驱动（单/多智能体）** | [[Yan2025_MemoryR1]]（双 Agent 分开训） | *待填查漏* |

## 四、阶段性横向洞察（每 5–10 篇复盘一次）
- **当前领域共识**：*（待积累至 5 篇后首次复盘）*
- **尚未解决的共性瓶颈（直通 `[[Idea_Backlog]]` 问题库）**：
- **过时/已被取代的旧方法**：
