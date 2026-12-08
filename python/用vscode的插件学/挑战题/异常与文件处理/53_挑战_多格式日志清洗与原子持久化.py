# 第 53 题：多格式日志清洗、异常容错与原子持久化（第八部分挑战题）
# 所属部分：八、异常与文件处理；题型：挑战训练（第八部分压轴收官：综合第 49~52 题全部文件/异常/目录工具 + 第 5~7 部分数据结构与排序）。
# 参考：课程课件 `lec7-files.pdf`、`lec8-dataformat.pdf`、`lec9-os-oop.pdf`、《Python编程三剑客》第 10 章及工程持久化模式，自编挑战题。
#
# 先学（挑战题减少步骤提示，仅补全最后 1 个新工具 `os.replace` 与“原子安全写入”机制）：
#
# 1. `os.replace(src, dst)` —— 跨平台“原子覆盖替换”：
# - 参数含义：
#   * src：刚写好的临时文件完整路径（str 或 Path）；
#   * dst：要替换的正式目标文件路径（str 或 Path，要求 dst 所在父目录已存在）。
# - 达到效果：把 src 移动到 dst；与 `os.rename` 在 Windows 下遇到 dst 已存在会报 `FileExistsError` 不同，
#   `os.replace` 无论目标文件是否已存在，在 Windows 和 Linux 上都会直接覆盖替换（同一磁盘下几乎是不可分割的原子操作）。
# - 返回值：`None`。
# - 常见报错：`src` 不存在或 `dst` 父目录不存在抛 `FileNotFoundError`；`dst` 是非空目录或权限受阻抛 `OSError`。
# - 为什么真实工程不直接 `open(target_path, "w")` 写配置，而要“先写 .tmp 再 os.replace”？
#   * 因为 `"w"` 一打开就会立刻把原有 `target_path` 截断清零！如果在后续校验、JSON 序列化过程中突然出错，
#     旧配置也被毁得一干二净；
#   * 正确原子套路：先在 `try` 里校验并写完 `tmp_path = target_path + ".tmp"`，只有确定无异常（`else:`）
#     才调用 `os.replace(tmp_path, target_path)`，并在 `finally:` 里清理掉可能残留的 `tmp_path`。
#     这样哪怕中途失败，磁盘上的旧配置文件依然完好无损！
#
# 2. 跨题易错提示速记（详见 学习资料/08_第八部分_异常与文件处理汇总.md）：
# - `os.path.join` / `os.path.relpath` 返回 `str`（配合 `os.path.isfile`/`isdir`/`dirname`/`splitext`）；
#   `Path(workdir) / rel` 返回 `Path` 对象（配合 `.parent`/`.mkdir(...)`），两条路线别混调；
# - 写/读 CSV 与写入纯 `\n` 测字节偏移的 `'w+'` 文件时，在 Windows 下注意传入 `newline=""` 关闭 `\r\n` 自动转译；
# - `json` 中的 `bool` 是 `int` 子类，`isinstance(x, bool)` 必须在转数字之前单独拦截。
#
# 输入（分四部分，勿打印输入提示）：
# 第 1 行：`old_state_json`（沙盒启动时预先存在于 `out/state.json` 的旧策略 JSON 字符串，保证合法）。
# 第 2 行：`new_state_json`（尝试通过原子写入更新到 `out/state.json` 的新策略 JSON 字符串，可能故意损坏或字段非法）。
# 第 3 行：`extra_paths`（若干个空格分隔的相对路径字符串，可能是空行，用于检验含缺失文件在内的路径探针）。
# 第 4 行起：若干组文件创建块，最后以单独一行 `===END===` 结束：
#   - 每遇到一行 `FILE <相对路径>`，开启一个新文件（路径相对工作目录 `workdir`）；
#   - 之后紧跟的每一行均属于该文件的内容（不含 `FILE ` 和 `===END===`），直至遇到下一个 `FILE ...` 或 `===END===`（0 行内容即空文件）。
#
# 输出与约束（须在 `tempfile.TemporaryDirectory()` 沙盒中完成真实文件/目录操作，按 exact 严格匹配，限时 2 秒）：
# 【A. 指定函数契约（函数内不得写 input/print）】
# 1. `atomic_update_state(state_path: str, raw_new_json: str) -> tuple[bool, bool, dict]`：
#    - 解析与校验 `raw_new_json`：须能反序列化为字典且包含必填键 `"threshold"`，
#      其值不能是布尔类型且能转成闭区间 `[0.0, 100.0]` 内的浮点数；可选键 `"dept"` 缺省、`None` 或去空白后为空串时一律规范为 `"ALL"`。
#    - 利用完整四段异常结构执行“先校验并写同目录 `.tmp` 临时文件（保留原始中文、不转 Unicode 转义），
#      零异常时再原子覆盖替换 `state_path`；失败则放弃替换并确保清理残留临时文件”。
#      （注意：若新配置有除 `"threshold"`/`"dept"` 外的附加字段如 `"note"`，写入时保留原键值，仅规范化 `"threshold"` 与 `"dept"`。）
#    - 重新读取磁盘上的 `state_path` 反序列化成字典 `final_state`（若文件不存在则为 `{}`），
#      检查临时文件确实已不在磁盘（记 `tmp_cleaned`），返回三元组 `(updated, tmp_cleaned, final_state)`。
#
# 2. `collect_and_clean_records(workdir: str, extra_paths: list[str], threshold: float, target_dept: str) -> dict`：
#    - 先核查 `extra_paths` 中每条相对路径在 `workdir` 下是否对应真实存在的普通文件，统计不存在或非普通文件的个数 `missing_probes`。
#    - 若 `workdir` 下存在 `inbox` 子目录，完整遍历其目录下所有文件（按完整路径升序依次处理；`inbox` 不存在时安全视为无文件）：
#      按扩展名分类处理（不匹配的扩展名或无后缀文件计入 `ignored_files` 后跳过）：
#      * `.csv`：用 CSV 解析器按表头加数据行读取（空文件不报错且有效/无效行均记 0）；每条数据行恰含 3 列，
#        各列去首尾空白后 `name` 与 `dept` 非空，`score` 可转为 `[0, 100]` 整数；非法行计入 `bad_rows`。
#      * `.json`：若整文件反序列化失败或最外层不是列表，记入 `bad_files` 并跳过该文件；
#        否则逐项校验元素为字典，含非空字符串 `name`、`dept`，且 `score` 为 `[0, 100]` 整数（不得是布尔值或带小数的浮点数），不合规项计入 `bad_rows`。
#      * `.log`：逐行读取文本（忽略纯空行），按竖线 `|` 恰好拆成 3 段，规则同上，非法行计入 `bad_rows`。
#    - 所有合法行累计 `valid_rows` 并去重收集 `dept`；筛选满足 `score >= threshold` 且
#      （`target_dept == "ALL"` 或 `dept == target_dept`）的记录为 `[name, dept, score]`，
#      按“分数降序、同分按姓名升序、再按部门升序”排列得到 `kept`。
#    - 返回字典：`{"missing_probes": ..., "bad_files": ..., "ignored_files": ..., "valid_rows": ..., "bad_rows": ..., "depts": 排序后的去重部门列表, "kept": kept}`。
#
# 3. `write_clean_and_verify_wplus(report_csv_path: str, log_wplus_path: str, kept_rows: list[list]) -> tuple[int, int, str, str]`：
#    - 将表头 `["name", "dept", "score"]` 与 `kept_rows` 用 CSV 写入器写入 `report_csv_path`（确保 Windows 下不产生额外空行），
#      并重读统计实际物理行数 `csv_lines`。
#    - 将 `kept_rows` 格式化为 `"<name>:<dept>:<score>\n"` 的行序列，以 `'w+'` 模式、UTF-8 编码且关闭平台换行符转译写入 `log_wplus_path`：
#      1) 记录写完后指针当前字节偏移量 `wplus_bytes`；
#      2) 将指针拨回文件开头读回全部行，清理每行末尾换行符后用 `","` 无空格拼接（空则记为 `"EMPTY"`）得 `reread_joined`；
#      3) 将指针移动到字节偏移量 `1` 后尝试文本读取剩余内容：若触发解码异常记 `"DECODE_ERR"`，若读得空串记 `"EMPTY"`，否则记 `"ASCII_OK"`。
#    - 返回四元组 `(csv_lines, wplus_bytes, reread_joined, seek1_tag)`。
#
# 【B. 主程序调用与 4 行输出顺序】
# 在 `main()` 中读入全部输入并在 `tempfile.TemporaryDirectory()` 中先预写 `out/state.json` 及全部 `FILE` 文件，
# 依次调用以上 3 个函数（输出文件为 `out/report.csv` 与 `out/wplus.log`），严格按以下 4 行格式输出：
# - 第 1 行：`STATE updated=<updated> tmp_cleaned=<tmp_cleaned> threshold=<final['threshold']:.1f> dept=<final['dept']> note=<final.get('note', 'NONE')>`
# - 第 2 行：`SCAN missing=<missing_probes> bad_files=<bad_files> ignored=<ignored_files> valid=<valid_rows> bad_rows=<bad_rows>`
# - 第 3 行：`KEEP depts=<排序部门逗号无空格拼接，空则 NONE> | count=<保留条数> | top=<第1名姓名:分数，空则 NONE>`
# - 第 4 行：`VERIFY csv_lines=<csv_lines> wplus_bytes=<wplus_bytes> wplus_items=<reread_joined> seek1=<seek1_tag>`
#
# 样例输入：
# {"threshold": 60, "dept": "ALL", "note": "旧配置"}
# {"threshold": 80, "dept": " ", "note": "新策略"}
# inbox/missing.csv inbox/a.csv
# FILE inbox/a.csv
# name,dept,score
# "Li, Hua",dev,88
# bad_row
# FILE inbox/sub/b.json
# [{"name": "张伟", "dept": "qa", "score": 95}, {"name": "Bob", "dept": "dev", "score": 75}, {"name": "Fake", "dept": "qa", "score": true}]
# FILE inbox/c.log
# 王芳|研发|85
# Alice|dev|105
# FILE inbox/readme.bak
# ignore me
# ===END===
#
# 样例输出：
# STATE updated=True tmp_cleaned=True threshold=80.0 dept=ALL note=新策略
# SCAN missing=1 bad_files=0 ignored=1 valid=4 bad_rows=3
# KEEP depts=dev,qa,研发 | count=3 | top=张伟:95
# VERIFY csv_lines=4 wplus_bytes=45 wplus_items=张伟:qa:95,Li, Hua:dev:88,王芳:研发:85 seek1=DECODE_ERR
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 在 `atomic_update_state` 中，为什么要把替换目标文件的步骤放在 `else:` 分支里、把清理 `.tmp` 放在 `finally:` 里，而不是直接打开原 `state.json` 写？
# 2. 在 `write_clean_and_verify_wplus` 中，如果在 Windows 下用 `'w+'` 打开文件写入 `\n` 时漏传关闭平台换行符转译的参数，`wplus_bytes` 会发生什么变化？为什么样例第一名 `"张伟:qa:95"` 在 `seek(1)` 后一定会触发 `"DECODE_ERR"`，而 `"Ada:dev:90"` 则是 `"ASCII_OK"`？
#
# 评测：12 组测试集中在 评测/题库/53.json（重点自测畸形/越界/布尔 threshold 原子回滚、缺失探针、损坏 JSON 文件、空 CSV/空 log、三关键字排序、w+ 字节对齐与 UTF-8 截断）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第53题”。
#
# 请在下面写你的代码：
import csv
import json
import os
from pathlib import Path
import tempfile


def atomic_update_state(state_path: str, raw_new_json: str) -> tuple[bool, bool, dict]:
    pass


def collect_and_clean_records(
    workdir: str, extra_paths: list[str], threshold: float, target_dept: str
) -> dict:
    pass


def write_clean_and_verify_wplus(
    report_csv_path: str, log_wplus_path: str, kept_rows: list[list]
) -> tuple[int, int, str, str]:
    pass


def main():
    pass


if __name__ == "__main__":
    main()
