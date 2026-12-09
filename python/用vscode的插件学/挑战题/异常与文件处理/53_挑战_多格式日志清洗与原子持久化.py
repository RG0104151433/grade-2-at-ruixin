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
    # [对应要求] A.1：确保目标目录存在，并构造同目录临时文件路径 .tmp
    # [防错提醒]
    # 1) 千万不要像刚才初稿那样直接 open(state_path, "w")！一打开 "w" 会瞬间清空原 state.json，
    #    导致后面万一校验失败旧配置直接被毁；而且 "w" 是只写模式，绝不能在 "w" 里调用 f.read()（第 51 题复现同款坑）！
    # 2) os.makedirs 只传父目录 os.path.dirname(state_path)，绝不能传文件路径 state_path，且必写 exist_ok=True（第 52/53 题坑）。
    parent = os.path.dirname(state_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp_path = state_path + ".tmp"
    updated = False

    # [对应要求] A.1：用完整四段异常结构 try / except / else / finally 实现“校验 + 写 .tmp + 原子替换 + 清理”
    try:
        # [对应要求] A.1：反序列化 raw_new_json，校验必须为 dict 且含必填键 "threshold"
        # [防错提醒] raw_new_json 是内存里的字符串 str（不是文件路径），必须用带 s 的 json.loads(...)；
        #            且 json.loads 读出来不一定是 dict（比如 "[1, 2, 3]" 是 list），必须写 isinstance(data, dict) 拦截！
        data = json.loads(raw_new_json)
        if not isinstance(data, dict) or "threshold" not in data:
            raise ValueError("INVALID_STATE")

        # [对应要求] A.1："threshold" 不能是布尔值，且须可转为 [0.0, 100.0] 内的浮点数
        # [防错提醒] 记住固定顺序：先校验 isinstance(..., bool) 再调用 float(...)！
        #            因为 Python 中 bool 是 int 子类，float(True) 会静默变成 1.0 而不报错（第 51 题重点问过）。
        raw_th = data["threshold"]
        if isinstance(raw_th, bool):
            raise TypeError("BOOL_THRESHOLD")
        threshold = float(raw_th)
        if not (0.0 <= threshold <= 100.0):
            raise ValueError("THRESHOLD_RANGE")

        # [对应要求] A.1：可选键 "dept" 缺省、None 或去空白后为空串时一律规范为 "ALL"
        # [防错提醒] 三层兜底：.get 防缺键；is None 防 JSON 的 null 被 str(None) 变成 "None"；or "ALL" 短路处理 "" / 纯空格。
        raw_dept = data.get("dept", "ALL")
        dept = "ALL" if raw_dept is None else (str(raw_dept).strip() or "ALL")

        # [对应要求] A.1：保留附加字段（如 "note"），仅规范化 "threshold" 和 "dept" 后写入同目录 .tmp（保留原始中文）
        # [防错提醒] json.dump 必须写 ensure_ascii=False（否则中文会变成 \uXXXX），且 obj 在前、文件句柄 f 在后别写反！
        normalized = dict(data)
        normalized["threshold"] = threshold
        normalized["dept"] = dept
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(normalized, f, ensure_ascii=False, indent=2)
    except (json.JSONDecodeError, ValueError, TypeError):
        # [防错提醒]
        # 1) except 后面写异常类名，绝不能加括号（不要写 json.JSONDecodeError()，第 51 题复现坑）！
        # 2) 多异常合捕必须用逗号元组 (A, B, C)，绝不能用 or（第 49 题坑）。
        updated = False
    else:
        # [对应要求] A.1：只有校验与写 .tmp 零异常顺利走完，才执行原子覆盖替换 state_path
        # [防错提醒] 用 os.replace 而不是 os.rename：Windows 下目标 state.json 已存在时 os.rename 会抛 FileExistsError，
        #            而 os.replace 会直接原子覆盖替换（第 52 题末尾思考 2）。
        os.replace(tmp_path, state_path)
        updated = True
    finally:
        # [对应要求] A.1：无论成败，确保 .tmp 临时文件绝不遗留在磁盘上
        # [防错提醒] 即使 try 中写完 .tmp 后出异常，或 else 正常替换完（此时 tmp_path 已不存在），finally 都会安全收尾。
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

    # [对应要求] A.1：重新读取磁盘上的 state_path 反序列化成 final_state（不存在则 {}），并检查 tmp_cleaned
    # [防错提醒] 回读文件一定要用只读模式 "r"，不要手滑写成 "w"！且用 os.path.exists(str) 保持纯 str 路线一致。
    if os.path.exists(state_path):
        with open(state_path, "r", encoding="utf-8") as f:
            final_state = json.load(f)
    else:
        final_state = {}
    tmp_cleaned = not os.path.exists(tmp_path)
    return updated, tmp_cleaned, final_state


def _validate_record(name_raw, dept_raw, score_raw):
    # [对应要求] A.2（三类格式共用的单条记录校验辅助函数）：
    #            name 与 dept 须为非空字符串（去首尾空白），score 须为 [0, 100] 整数（拦截 bool 和带小数的 float）
    # [防错提醒] 拆出内部辅助函数，避免 .csv / .json / .log 三处把同一套校验复制三遍、改漏一处。
    if not isinstance(name_raw, str) or not isinstance(dept_raw, str):
        return None
    name = name_raw.strip()
    dept = dept_raw.strip()
    if not name or not dept:
        return None
    if isinstance(score_raw, bool):
        return None
    try:
        # [防错提醒] JSON 里可能出现 88.5 这种浮点，直接 int(88.5) 会静默截断成 88 放过去，所以要先拦下非整数 float！
        if isinstance(score_raw, float) and not score_raw.is_integer():
            return None
        score = int(score_raw)
    except (ValueError, TypeError):
        return None
    if not (0 <= score <= 100):
        return None
    return [name, dept, score]


def collect_and_clean_records(
    workdir: str, extra_paths: list[str], threshold: float, target_dept: str
) -> dict:
    # [对应要求] A.2 第 1 步：核查 extra_paths 在 workdir 下是否对应真实普通文件，统计缺失/非文件数 missing_probes
    # [防错提醒]
    # 1) 这里只统计“存在性探针”，不要去读取 extra_paths 的内容，否则会和下面遍历 inbox 重复统计！
    # 2) os.path.join 返回的是 str，必须配函数式 os.path.isfile(probe_p)，绝不能写 probe_p.is_file()（第 52 题最高频坑）。
    missing_probes = 0
    for rel_p in extra_paths:
        probe_p = os.path.join(workdir, rel_p)
        if not os.path.isfile(probe_p):
            missing_probes += 1

    bad_files = 0
    ignored_files = 0
    valid_rows = 0
    bad_rows = 0
    depts_set = set()
    kept = []

    # [对应要求] A.2 第 2 步：若 inbox 存在则完整遍历其下所有文件（按完整路径升序处理；inbox 不存在安全视为无文件）
    # [防错提醒] os.walk 每轮的 filenames 是【文件名列表】，必须写两层循环（for dirpath... 再 for fname in filenames:）；
    #            且 dirpath 已经包含 inbox_dir 完整前缀，直接 os.path.join(dirpath, fname)，不要再多拼 workdir（第 52 题坑）！
    inbox_dir = os.path.join(workdir, "inbox")
    all_files = []
    if os.path.isdir(inbox_dir):
        for dirpath, _dirnames, filenames in os.walk(inbox_dir):
            for fname in filenames:
                all_files.append(os.path.join(dirpath, fname))
    all_files.sort()

    for full_p in all_files:
        # [对应要求] A.2：按扩展名分流处理 .csv / .json / .log，其余后缀计入 ignored_files
        # [防错提醒] os.path.splitext(full_p)[1] 拿到的是带前导点的扩展名（如 ".csv"），无后缀时为 ""。
        ext = os.path.splitext(full_p)[1]

        if ext == ".csv":
            # [对应要求] A.2 (.csv)：CSV 解析器读表头+数据行（空文件不报错且记 0）；恰 3 列，校验并过滤
            # [防错提醒]
            # 1) 读 CSV 必须带 newline=""；
            # 2) header = next(reader, None) 跨过表头后，循环对象必须是 reader（不是 header！），
            #    且 row 已经是 csv.reader 拆好的列表，绝不能再手写 row.split(",")（第 51 题复现坑）！
            with open(full_p, "r", encoding="utf-8", newline="") as f:
                reader = csv.reader(f)
                header = next(reader, None)
                if header is not None:
                    for row in reader:
                        if len(row) != 3:
                            bad_rows += 1
                            continue
                        rec = _validate_record(row[0], row[1], row[2].strip())
                        if rec is None:
                            bad_rows += 1
                            continue
                        valid_rows += 1
                        depts_set.add(rec[1])
                        if rec[2] >= threshold and (target_dept == "ALL" or rec[1] == target_dept):
                            kept.append(rec)

        elif ext == ".json":
            # [对应要求] A.2 (.json)：整文件损坏或顶层非 list 计入 bad_files 并跳过；否则逐项校验 dict 记录
            # [防错提醒] JSON 顶层可能是 dict（如 Case 08）或损坏文本（如 Case 05），把整文件读取包进单独 try 隔离，
            #            这样坏掉一个文件不会连累后面其他正常文件！
            try:
                with open(full_p, "r", encoding="utf-8") as f:
                    items = json.load(f)
                if not isinstance(items, list):
                    raise ValueError("NOT_LIST")
            except (json.JSONDecodeError, ValueError):
                bad_files += 1
                continue
            for item in items:
                if not isinstance(item, dict):
                    bad_rows += 1
                    continue
                rec = _validate_record(item.get("name"), item.get("dept"), item.get("score"))
                if rec is None:
                    bad_rows += 1
                    continue
                valid_rows += 1
                depts_set.add(rec[1])
                if rec[2] >= threshold and (target_dept == "ALL" or rec[1] == target_dept):
                    kept.append(rec)

        elif ext == ".log":
            # [对应要求] A.2 (.log)：逐行读文本，忽略纯空行，按 "|" 恰好拆成 3 段校验并过滤
            with open(full_p, "r", encoding="utf-8") as f:
                for line in f:
                    text = line.strip()
                    if not text:
                        continue
                    parts = text.split("|")
                    if len(parts) != 3:
                        bad_rows += 1
                        continue
                    rec = _validate_record(parts[0], parts[1], parts[2].strip())
                    if rec is None:
                        bad_rows += 1
                        continue
                    valid_rows += 1
                    depts_set.add(rec[1])
                    if rec[2] >= threshold and (target_dept == "ALL" or rec[1] == target_dept):
                        kept.append(rec)

        else:
            ignored_files += 1

    # [对应要求] A.2 末尾：kept 按“分数降序、姓名升序、部门升序”排列，返回指定键名构成的统计字典
    # [防错提醒]
    # 1) 别忘了把 depts_set 转成排序列表 sorted(depts_set)（集合不能直接排序也不能进 JSON）；
    # 2) 返回字典的键名必须和契约及 main() 完全一致（特别是 "kept" 别多写 s 成 "kepts"，第 51 题复现坑）。
    kept.sort(key=lambda r: (-r[2], r[0], r[1]))
    return {
        "missing_probes": missing_probes,
        "bad_files": bad_files,
        "ignored_files": ignored_files,
        "valid_rows": valid_rows,
        "bad_rows": bad_rows,
        "depts": sorted(depts_set),
        "kept": kept,
    }


def write_clean_and_verify_wplus(
    report_csv_path: str, log_wplus_path: str, kept_rows: list[list]
) -> tuple[int, int, str, str]:
    # [对应要求] A.3 第 1 步：写出带表头的 report.csv（Windows 下无多余空行），再重读统计物理行数 csv_lines
    # [防错提醒]
    # 1) 写 CSV 必传 newline=""，否则 Windows 会把 \n 转成 \r\r\n 导致行数翻倍！
    # 2) 写完必须退出 with open(..., "w") 让缓冲落盘关闭，再另开只读 "r" 统计行数（别写成 "w" 也别嵌套在里面，第 51 题复现坑）。
    parent_csv = os.path.dirname(report_csv_path)
    if parent_csv:
        os.makedirs(parent_csv, exist_ok=True)
    with open(report_csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["name", "dept", "score"])
        writer.writerows(kept_rows)

    with open(report_csv_path, "r", encoding="utf-8") as f:
        csv_lines = len(f.readlines())

    # [对应要求] A.3 第 2 步：以 'w+' + UTF-8 + 关闭平台换行转译写入 "<name>:<dept>:<score>\n"，
    #            依次完成 tell() 字节统计、seek(0) 回读去换行拼接、seek(1) UTF-8 截断检测
    # [防错提醒]
    # 1) writelines 绝不会自动加换行，必须自己给每项补 "\n"（第 50 题重点）；
    # 2) 这里传 newline="" 关闭 Windows 的 \n -> \r\n 自动转译，才能确保每个 "\n" 严格占 1 字节，跨平台 tell() 一致；
    # 3) 'w+' 写完指针停在文件最末尾，回读前必须先 f.seek(0)！读回后用 .rstrip("\r\n") 清理行尾换行符（勿用 .strip() 误删内容空格）；
    # 4) f.seek(1) 按字节跳转：如果首字符是 3 字节中文（如“张”），seek(1) 切进汉字中间，紧接着 f.read() 会触发 UnicodeDecodeError。
    lines_to_write = [f"{r[0]}:{r[1]}:{r[2]}\n" for r in kept_rows]
    with open(log_wplus_path, "w+", encoding="utf-8", newline="") as f:
        f.writelines(lines_to_write)
        wplus_bytes = f.tell()

        f.seek(0)
        clean_items = [line.rstrip("\r\n") for line in f]
        reread_joined = ",".join(clean_items) if clean_items else "EMPTY"

        f.seek(1)
        try:
            rest = f.read()
            seek1_tag = "ASCII_OK" if rest else "EMPTY"
        except UnicodeDecodeError:
            seek1_tag = "DECODE_ERR"

    return csv_lines, wplus_bytes, reread_joined, seek1_tag


def main():
    # [对应要求] 输入第 1~3 行：旧策略原文、新策略原文、缺失探针路径列表
    # [防错提醒] 前两行直接原样保留为 str，绝不要在 main() 里提前手动拆字典或 json.loads（否则畸形第 2 行直接崩）！
    old_state_json = input().strip()
    new_state_json = input().strip()
    extra_paths = input().strip().split()

    # [对应要求] 输入第 4 行起至 ===END===：按 "FILE <相对路径>" 分块收集待创建的文件行列表
    # [防错提醒] 用循环外书签变量 cur_key 记住当前文件名；str 不可变只是不能改单个字符，cur_key 重新指向新字符串完全合法！
    files_to_create = {}
    # AI给我的输入思路，之前我卡住的原因在于我总是想着用str记录文件当前key会因为str类别不可变而报错
    cur_key = None                          # 1. 循环外面放一个“书签变量”，记住当前正读哪个文件
    while True:
        cur_line = input()                  #    （用 input() 不 strip，保留原行可能的前后空格/空行）
        if cur_line == "===END===":
            break
        if cur_line.startswith("FILE "):    #    建议带一个空格，防止文件内容恰好以 FILE 开头误判
            cur_key = cur_line[5:].strip()  # 2. 遇到新 FILE 时更新书签！
            files_to_create.setdefault(cur_key, [])
        elif cur_key is not None:           # 3. 不是 FILE 也不是 END -> 按书签直接 append 进去
            files_to_create[cur_key].append(cur_line)

    # [对应要求] B：在 TemporaryDirectory 沙盒内先预写 out/state.json 与全部 FILE 文件，再顺序调用 3 个函数
    # [防错提醒]
    # 1) 所有写文件与 3 个函数的调用都必须留在 with tempfile.TemporaryDirectory() 缩进内，退出 with 目录立刻被删（第 51 题复现坑）！
    # 2) os.path.join 一定要把 workdir 放第一个参数；makedirs 只建父目录（不要把 state.json 当文件夹建，第 52/53 题坑）！
    # 3) 每个预写文件的 with open 写完自动退出落盘后，再调后面的读取函数（别把函数调用缩进到写文件的 with open 里面）。
    with tempfile.TemporaryDirectory() as workdir:
        state_path = os.path.join(workdir, "out", "state.json")  # 1. 拼完整文件路径（含 workdir）
        parent_dir = os.path.dirname(state_path)                 # 2. 削掉结尾的 state.json，只拿父目录 .../out
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)               # 3. 只建文件夹 out/，且已存在不报错
        with open(state_path, "w", encoding="utf-8") as f:       # 4. 文件夹备好了，由 open 真正创建 state.json 文件
            f.write(old_state_json)
        for rel_path in files_to_create:
            # [防错提醒] 这里走的是 Path 对象路线（Path(workdir) / rel_path），所以可以放心用 .parent.mkdir(...)
            work_path = Path(workdir) / rel_path
            work_path.parent.mkdir(parents=True, exist_ok=True)
            with open(work_path, "w", encoding="utf-8", newline="") as f:
                f.writelines(f"{line}\n" for line in files_to_create[rel_path])

        updated, tmp_cleaned, final_state = atomic_update_state(state_path, new_state_json)
        clean_dict = collect_and_clean_records(
            workdir, extra_paths, final_state["threshold"], final_state["dept"]
        )
        csv_lines, wplus_bytes, wplus_items, seek1_tag = write_clean_and_verify_wplus(
            os.path.join(workdir, "out", "report.csv"),
            os.path.join(workdir, "out", "wplus.log"),
            clean_dict["kept"],
        )

    # [对应要求] B：严格按 4 行约定格式输出（列表空印 NONE，缺失 note 印 NONE）
    depts = clean_dict["depts"]
    kept = clean_dict["kept"]
    dept_str = ",".join(depts) if depts else "NONE"
    top_str = f"{kept[0][0]}:{kept[0][2]}" if kept else "NONE"
    note_val = final_state.get("note", "NONE")
    print(
        f"STATE updated={updated} tmp_cleaned={tmp_cleaned} "
        f"threshold={final_state['threshold']:.1f} dept={final_state['dept']} note={note_val}"
    )
    print(
        f"SCAN missing={clean_dict['missing_probes']} bad_files={clean_dict['bad_files']} "
        f"ignored={clean_dict['ignored_files']} valid={clean_dict['valid_rows']} bad_rows={clean_dict['bad_rows']}"
    )
    print(f"KEEP depts={dept_str} | count={len(kept)} | top={top_str}")
    print(f"VERIFY csv_lines={csv_lines} wplus_bytes={wplus_bytes} wplus_items={wplus_items} seek1={seek1_tag}")


if __name__ == "__main__":
    main()

# 思考1：如果直接用 "w" 打开原 state.json，文件一打开就会被立刻清空成 0 字节，万一后续解析、校验或序列化抛异常，原本合法的旧配置就彻底毁掉了；而把校验和写 .tmp 放进 try、只在零异常的 else 里执行 os.replace(tmp_path, state_path)，就能保证“要么完整换成新配置，要么旧配置丝毫无损”，再靠 finally 无论成败都清理掉残留的 .tmp 临时文件。
# 思考2：在 Windows 下用 'w+' 写入 "\n" 若漏传 newline=""，Python 会自动把每个 "\n" 转译成 2 字节的 "\r\n"，每写 1 行 wplus_bytes 就会多出 1 字节（如样例 3 行会从 45 字节变成 48 字节）；而 UTF-8 中汉字“张”占 3 字节（字节 0~2），seek(1) 刚好停在汉字内部导致后续解码失败触发 UnicodeDecodeError -> "DECODE_ERR"，而 "Ada:dev:90" 首字母 'A' 只占 1 字节（字节 0），seek(1) 恰好对齐到下一个合法字符 'd' 的起点，因此能正常读出返回 "ASCII_OK"。
