# Prompt Optimizer（个人提示词归档与迭代优化系统）

本目录用于收集、整理并系统性复盘本人在 **Antigravity** 与 **Codex** 中亲自输入的提示词，支持持续的量化分析与提示词能力迭代。

## 目录结构

```text
prompt-optimizer/
├── README.md                    # 本说明文档
├── ANALYSIS_PLAN.md             # 提示词分析方案（所需补充信息 + 四阶段分析方法论）
├── scripts/
│   └── collect_prompts.py       # 只读采集脚本（Python 3.14 标准库，零外部依赖）
└── archive/                     # 自动生成的归档资料（重复运行脚本可安全增量刷新）
    ├── INDEX.md                 # 总览索引（按项目统计 + Top 10 高频迭代对话）
    ├── prompts.jsonl            # 标准化结构化数据（每行一条本人提示词 + 轻量行为指标）
    ├── conversations.json       # 对话级元数据汇总
    └── by_project/              # 按项目 → 对话分类的纯 Markdown 阅读版
        └── <项目名>/
            ├── _project_summary.md
            └── <日期>_<工具>_<标题>_<短ID>.md
```

## 采集规则与数据边界

- **严格只读**：以 SQLite 只读模式 (`mode=ro`) 读取本地历史库，绝不修改 Antigravity 或 Codex 原数据。
- **仅保留本人手写提示词**：
  - **Codex**：自动过滤所有 `guardian` 与 `thread_spawn` 子 Agent 会话；自动剥离 `# Context from my IDE setup:`、`# Files mentioned by the user:` 等 IDE 自动注入包装头，仅保留 `## My request:` 之后的本人正文（附带文件与截图状态保留在 JSON 元数据中）。
  - **Antigravity**：自动过滤 `nesting_depth > 0` 或存在 `parent_conversation_id` 的子 Agent 会话；仅提取 `USER_INPUT (USER_EXPLICIT)` 中 `<USER_REQUEST>` 内的本人正文；对于 `transcript.jsonl` 中被截断的长提示词，自动回查 `transcript_full.jsonl` 恢复 100% 原文。

## 如何刷新资料库

随时在 PowerShell 中运行以下命令即可重新采集最新对话并刷新 `archive/`：

```powershell
& "C:\Users\EasonG\AppData\Local\Python\bin\python.exe" "c:\Users\EasonG\Desktop\Repository\grade-2-at-ruixin\prompt-optimizer\scripts\collect_prompts.py"
```

## 隐私与 Git 提交边界

根目录 `.gitignore` 已明确配置忽略所有原始与抽样提示词文件（`prompt-optimizer/archive/`、`prompt-optimizer/raw/`、`prompt-optimizer/samples/`、`prompt-optimizer/**/*.jsonl`）：

- **不会提交**：具体历史提示词原文、含原始对话标题/片段的索引与抽样语料包。
- **会提交**：采集与分析脚本（`scripts/`）、分析方法论（`ANALYSIS_PLAN.md`）、脱敏后的分析结论与可复用提示词优化模板（`analysis/`）。
