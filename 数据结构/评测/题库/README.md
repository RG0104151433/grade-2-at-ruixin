# 题库配置区

每道接入 `judge.py` 的题目对应一份 `<题号>.json`（如 `01.json`），字段约定：
- `title`: 题目名称
- `mode`: `"stdio"` 或 `"harness"`
- `solution`: 相对本题库目录的学生作答文件路径
- `harness`: 当 `mode` 为 `"harness"` 时，相对本题库目录的驱动文件路径
- `comparison`: `"tokens"` 或 `"exact"`
- `timeout_seconds`: 单测试点超时秒数
- `cases`: 测试点列表，每项含 `name`、`input`、`expected`
