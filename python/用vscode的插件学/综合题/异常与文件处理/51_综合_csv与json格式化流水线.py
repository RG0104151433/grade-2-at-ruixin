# 第 51 题：一二维结构化数据、CSV 与 JSON 格式化流水线（第八部分综合题 1）
# 所属部分：八、异常与文件处理；题型：综合训练（跨部分复习异常校验、多维排序、集合去重与函数职责分离）。
# 参考：课程课件 `lec8-dataformat.pdf`（一维/二维/多维数据维度），《python.docx`（csv.reader/writer 与 newline=''），
# 《Python编程三剑客》第 10 章（json.dump/load 与异常恢复）及《23级 pretest.pdf》表格处理题型，自编题。
#
# 先学（本节重点：吃透 1D/2D 数据维度、csv 标准库防换行与引号逗号解析，以及 json 编解码陷阱）：
#
# 1. 数据维度（对齐课件 lec8）：
#    - **一维数据**：由对等关系的单一维度组成（有序用 `list`，无序去重用 `set`），如所有有效部门集合。
#    - **二维数据**：表格形式的数据（外层 `list` 装行，内层 `list` 装列，如 `[["张伟", "qa", 92], ["Li, Hua", "dev", 88]]`），
#      最典型的磁盘存储格式就是 **CSV**。
#
# 2. CSV 格式规范与 `csv` 标准库（`import csv`，彻底搞懂 `newline=""`、`next()` 与 `writer`）：
#    - **为什么不能总靠 `line.split(',')`？**：当某列内容自己带逗号时（如 `"Li, Hua",dev,88`），CSV 会用双引号把
#      `"Li, Hua"` 包起来；手写 `.split(',')` 会错劈成 4 段！而 `csv` 模块能自动识别双引号，精准拆出 `['Li, Hua', 'dev', '88']`。
#    - **`open(..., newline="")` 是什么意思？为什么写/读 CSV 必须加它？**：
#      * `newline` 是 `open()` 的可选参数，平时写 `.txt` 不写它（默认 `None`），Python 在 Windows 下写文本会自动把
#        `"\n"` 替换成 Windows 换行 `"\r\n"`；
#      * 但 `csv` 模块内部自己**已经**按规范在每行结尾写好了 `"\r\n"`！如果不加 `newline=""`，`open()` 会在外面
#        再替它转一次，结果写成 `"\r\r\n"`，导致写出的 CSV **每两行之间多出一个空白行**！
#      * **用法结论**：只要配合 `csv.reader` 或 `csv.writer` 打开文件，一律在 `open(...)` 里带上 `newline=""`
#        （意思是：关闭 `open` 自己的换行符自动替换，把换行全权交给 `csv` 模块处理）。
#    - **读取 CSV —— 看懂 `reader`、`next()` 与 `header` 的关系**：
#        with open(path, "r", encoding="utf-8", newline="") as f:
#            reader = csv.reader(f)          # 返回一个“行迭代器对象”（只往前读不回头，还没真正读内容）
#            header = next(reader, None)     # next(迭代器, 默认值) 从 reader 往前取【第 1 行】表头：
#                                            #   - 文件有内容时：header 拿到普通 list[str] 如 ['name','dept','score']（不是迭代器！），
#                                            #     同时 reader 已经自动跨过第 1 行；
#                                            #   - 文件全空时：不会报 StopIteration 错，而是安全返回第 2 参默认值 None！
#            for row in reader:              # 从第 2 行真实数据开始迭代，每轮 row 是普通 list[str]（如 ['Li, Hua', 'dev', '88']）
#                ...
#    - **写入 CSV —— 不用引入 `writer` 库，`writer` 只是普通变量名！**：
#        with open(path, "w", encoding="utf-8", newline="") as f:
#            writer = csv.writer(f)          # 只引 import csv！csv.writer(f) 把文件 f 包装成写入器对象，起名 writer
#            writer.writerow(["name", "dept", "score"])   # 单数：传入【一维 list】（表格的 1 行），自动拼逗号与换行；返回写入字符数
#            writer.writerows(rows)                       # 复数：传入【二维 list】（整张表格，等价循环调 writerow）；返回 None
#      （注意：当一维列表元素如 `"Li, Hua"` 含逗号时，`writerow` 会自动为其加上双引号写进文件！）
#    - （扩展了解：`csv.DictReader(f)` 按表头把每行读成字典；`csv.DictWriter(f, fieldnames=...)` 按字典写行。）
#
# 3. JSON 序列化与反序列化（`import json` —— 按“参数、操作对象、效果、返回值与报错”逐个拆解）：
#    记忆规律：函数名带 `s`（loads/dumps）操作内存字符串 `str`；不带 `s`（load/dump）直接操作打开的文件句柄 `f`。
#    - **① `json.loads(s)`**：
#      * 参数与操作对象：`s: str`（符合 JSON 语法的字符串，注意 JSON 字符串与键名必须用双引号 `"`）；
#      * 效果与返回值：解析还原成对应的 Python 对象（`dict` / `list` / `int` / `float` / `bool` / `None`）；
#      * 示例：`cfg = json.loads('{"min_score": 70, "ok": true}')` -> `{'min_score': 70, 'ok': True}`（`dict`）；
#      * 报错：语法错误（单引号/少括号/空串）抛 `json.JSONDecodeError`（是 `ValueError` 的子类）。
#    - **② `json.load(fp)`**：
#      * 参数与操作对象：`fp` 是已用 `open(..., "r", encoding="utf-8")` 打开的**只读文件对象 `f`**（不是路径字符串！）；
#      * 效果与返回值：读完整个文件并解析返回 Python 对象（`dict` / `list` 等），等价于 `json.loads(f.read())`；
#      * 示例：`with open(p, "r", encoding="utf-8") as f: cfg = json.load(f)`；
#      * 报错：文件为空或语法错抛 `json.JSONDecodeError`；误传路径字符串抛 `AttributeError`。
#    - **③ `json.dumps(obj, *, ensure_ascii=True, indent=None)`**：
#      * 参数：`obj`（要转换的 Python 字典/列表）；`ensure_ascii=False` 保留中文（默认 `True` 会把 `"张伟"` 变成 `"\\u5f20\\u4f1f"`）；
#        `indent=2` 美化缩进 2 空格（默认 `None` 挤成一行）；
#      * 效果与返回值：把 `obj` 编码成 **JSON 格式字符串 `str`** 返回（不写文件）；
#      * 报错：`obj` 含 **`set`** 会直接报 `TypeError: Object of type set is not JSON serializable`（须先 `sorted(s)` 转 `list`）。
#    - **④ `json.dump(obj, fp, *, ensure_ascii=True, indent=None)`**：
#      * 参数与操作对象：`obj`（Python 字典/列表）、`fp`（用 `open(..., "w", encoding="utf-8")` 打开的**可写文件对象 `f`**），可选参数同上；
#      * 效果与返回值：直接把 `obj` 编成 JSON 文本写入文件 `f`，**返回 `None`**！
#      * 示例：`with open(out_p, "w", encoding="utf-8") as f: json.dump(payload, f, ensure_ascii=False, indent=2)`；
#      * 易错：`obj` 在前、`f` 在后别写反；`tuple` 存入 JSON 会变成数组 `[...]`，再读回时变成 `list`。
#
# 输入（分两段，勿打印输入提示）：
# 第 1 行：一行文本 `cfg_json`（可能是一个表示筛选配置的 JSON 对象，也可能故意语法错误、缺键或类型不对）。
# 第 2 行起：若干行原始 CSV 文本（首行为表头 `name,dept,score`，之后每行是一条员工成绩记录，可能含带双引号的逗号字段或非法记录），
#   以一个**空行**终止读入（可能直接为空行，代表完全空文件）。
#
# 输出与约束（必须在 `tempfile.TemporaryDirectory()` 中完成真实 JSON/CSV 磁盘文件读写，不得用手写 `.split(',')` 解析 CSV 行，
#             按 exact 严格匹配，限时 2 秒）：
# 【A. 指定函数契约（函数内不得写 input/print）】
# 1. `load_filter_cfg(json_path: str) -> tuple[bool, dict]`：
#    从 `json_path` 读取并解析 JSON 配置；若合法且包含字典键 `'min_score'`（数值型），提取 `min_score`（转 `float`）与
#    `dept`（可选字符串，默认或空白串时取 `"ALL"`），返回 `(True, {"min_score": ..., "dept": ...})`；
#    若遇到 JSON 解析异常或结构/类型不合法，统一兜底返回 `(False, {"min_score": 0.0, "dept": "ALL"})`。
# 2. `process_csv(raw_csv_path: str, clean_csv_path: str, min_score: float, target_dept: str) -> dict`：
#    - 用 CSV 解析器读取 `raw_csv_path`（首行视为表头；完全空文件时合法/无效均记 0）：
#    - 对每条数据行校验：恰有 3 列，各列去首尾空白后 `name` 与 `dept` 均非空，且 `score` 可转为 `[0, 100]` 间的整数；
#      有效则计入 `valid` 并收集去重部门 `dept`；若同时满足 `score >= min_score` 且（`target_dept == "ALL"` 或 `dept == target_dept`），保留该行 `[name, dept, score]`；
#      不合法行计入 `bad`；
#    - 保留行按“分数降序、同分按姓名升序”排列后，连同表头 `["name", "dept", "score"]` 一并写入 `clean_csv_path`（确保 Windows 下无多余空行）；
#    - 重新按文本行读取 `clean_csv_path` 统计实际物理行数 `csv_lines`，返回字典：
#      `{"valid": valid, "bad": bad, "depts": 排序后的去重部门列表, "kept": 保留的二维列表, "csv_lines": csv_lines}`。
# 3. `export_json_summary(out_json_path: str, summary: dict, cfg_ok: bool) -> tuple[dict, bool]`：
#    - 将 `{"cfg_ok": cfg_ok, "valid": ..., "bad": ..., "depts": ..., "kept_names": [保留记录姓名列表]}`
#      序列化写入 `out_json_path`（必须保留原始中文、禁止转为 `\uXXXX` 转义）；
#    - 随后读取 `out_json_path` 原文本验证其中不含 `"\\u"` 转义（记布尔值 `no_escape`），并重新反序列化得到字典 `reloaded`，返回 `(reloaded, no_escape)`。
#
# 【B. 主程序调用与 4 行输出顺序】
# 在 `main()` 中将输入的两段原始文本分别写入临时目录下的 `cfg.json` 与 `raw.csv`，依次调用以上 3 个函数（输出文件 `clean.csv` 与 `summary.json` 均落在临时目录内），输出 4 行：
# - 第 1 行：`CFG ok=<cfg_ok> min=<min_score:.1f> dept=<dept>`
# - 第 2 行：`CSV valid=<valid> bad=<bad> kept=<保留行数> lines=<csv_lines>`
# - 第 3 行：`DEPTS=<排序部门逗号无空格拼接，空则印 NONE> | TOP=<第1名姓名:分数，无人保留则印 NONE>`
# - 第 4 行：`JSON_OK reloaded_kept=<回读姓名逗号无空格拼接，空则印 NONE> no_unicode_escape=<no_escape>`
#
# 样例输入：
# {"min_score": 70, "dept": "ALL"}
# name,dept,score
# "Li, Hua",dev,88
# 张伟,qa,92
# Bob,dev,65
# bad_row
# Eve,ops,105
#
#
# 样例输出：
# CFG ok=True min=70.0 dept=ALL
# CSV valid=3 bad=2 kept=2 lines=3
# DEPTS=dev,qa | TOP=张伟:92
# JSON_OK reloaded_kept=张伟,Li, Hua no_unicode_escape=True
# 说明："Li, Hua" 虽含逗号但有双引号包裹故正常计为 1 列；bad_row 与 Eve(105) 无效；Bob(65<70) 未保留；
#       写出的 clean.csv 共 1 行表头 + 2 行数据 = 3 行（若漏写 newline="" 在 Windows 下会变成 6 行）。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 在 Windows 下用 `csv.writer` 写文件时如果忘记传入 `newline=""`，打开 `clean.csv` 统计行数会出什么问题？为什么？
# 2. 如果在构造导出 JSON 的字典时直接放入去重集合 `depts_set` 而不先转成 `list`，`json.dump` 会报什么错？如果写入 `json.dump` 时漏了 `ensure_ascii=False`，遇到中文 `"张伟"` 会发生什么？
#
# 评测：12 组测试集中在 评测/题库/51.json（重点自测畸形 JSON、缺键/非字典 JSON、完全空 CSV、仅表头 CSV、带引号多逗号字段、中文部门与 0/100 边界分）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第51题”。
#
# 请在下面写你的代码：
import csv
import json
import tempfile


def load_filter_cfg(json_path: str) -> tuple[bool, dict]:
    """读取并校验 JSON 配置；合法返回 (True, 规范字典)，畸形/缺键/类型不对兜底返回 (False, 默认字典)。"""
    try :
        with open(json_path, "r", encoding = "utf-8") as f :
            data = json.load(f)
        # 1) 确认解析出来确实是字典且含有必填键 'min_score'（不能把列表 [1, 2] 等当配置）
        if not isinstance(data, dict) or "min_score" not in data :
            raise ValueError("INVALID_CFG")
        # 2) 转成 float（若给成文本/布尔等非法值这里会按异常被下面接住；注意 bool 在 Python 是 int 子类也要拦截）
        if isinstance(data["min_score"], bool) :
            raise TypeError("BOOL_NOT_NUM")
        min_s = float(data["min_score"])
        # 3) dept 为可选项：缺省、None 或清理空白后为空串时一律回退 "ALL"
        raw_dept = data.get("dept", "ALL")
        dept = "ALL" if raw_dept is None else (str(raw_dept).strip() or "ALL")
        return True, {"min_score": min_s, "dept": dept}
    except (json.JSONDecodeError, ValueError, TypeError) :
        return False, {"min_score": 0.0, "dept": "ALL"}
    # 基本思想：通过load将文件转化为标准python结构而后正常读取，如需检查error就与try语句结合

def process_csv(raw_csv_path: str, clean_csv_path: str, min_score: float, target_dept: str) -> dict:
    """用 csv.reader 读取校验并过滤排序，再用 csv.writer(newline='') 写出结果并核查物理行数。"""
    valid_cnt = 0
    bad_cnt = 0
    depts_set = set()
    kept_rows = []

    # 读 CSV：配合 newline="" 交给 csv.reader 统一处理行尾和引号逗号
    with open(raw_csv_path, "r", encoding = "utf-8", newline = "") as f :
        reader = csv.reader(f)
        header = next(reader, None)          # 先取出并跳过第 1 行表头；空文件时安全拿到 None
        if header is not None : # 搞清楚header的含义：header一句使得header得到csv中的第一行内容，而后reader从第二行开始
            for row in reader :
                if len(row) != 3 :
                    bad_cnt += 1
                    continue
                name, dept, score_s = [col.strip() for col in row]
                if not name or not dept :
                    bad_cnt += 1
                    continue
                try :
                    score = int(score_s)
                except ValueError :
                    bad_cnt += 1
                    continue
                if not (0 <= score <= 100) :
                    bad_cnt += 1
                    continue
                # 以上是根据错误类别选择合适的方式处理错误
                valid_cnt += 1
                depts_set.add(dept)
                if score >= min_score and (target_dept == "ALL" or dept == target_dept) :
                    kept_rows.append([name, dept, score])

    # 按分数降序、同分按姓名升序排好二维表
    kept_rows.sort(key = lambda r: (-r[2], r[0]))

    # 写 CSV：Windows 下必须传 newline=""，否则每写 1 行都会额外夹一行空行！
    with open(clean_csv_path, "w", encoding = "utf-8", newline = "") as f :
        writer = csv.writer(f)
        writer.writerow(["name", "dept", "score"])
        writer.writerows(kept_rows)

    # 回读核对物理行数（应当刚好等于 1 行表头 + 保留行数）
    with open(clean_csv_path, "r", encoding = "utf-8") as f :
        csv_lines = len(f.readlines())

    return {
        "valid": valid_cnt,
        "bad": bad_cnt,
        "depts": sorted(depts_set),          # 提前转 sorted 列表，方便后续直接放进 JSON
        "kept": kept_rows,
        "csv_lines": csv_lines,
    }


def export_json_summary(out_json_path: str, summary: dict, cfg_ok: bool) -> tuple[dict, bool]:
    """序列化摘要写入 JSON（保留中文，不用 set），再回读原文本校验无 \\u 转义并反序列化。"""
    payload = {
        "cfg_ok": cfg_ok,
        "valid": summary["valid"],
        "bad": summary["bad"],
        "depts": summary["depts"],
        "kept_names": [r[0] for r in summary["kept"]],
    }
    with open(out_json_path, "w", encoding = "utf-8") as f :
        json.dump(payload, f, ensure_ascii = False, indent = 2)

    with open(out_json_path, "r", encoding = "utf-8") as f :
        raw_text = f.read()
    reloaded = json.loads(raw_text)
    no_escape = ("\\u" not in raw_text)
    return reloaded, no_escape


def main():
    cfg_json = input().strip()
    csv_lines_in = []
    while True :
        cur = input().strip()
        if not cur :
            break
        csv_lines_in.append(cur) # csv必须以writerow(s)的形式写入，则需要通过list的形式规范写入

    with tempfile.TemporaryDirectory() as workdir:
        cfg_path = f"{workdir}/cfg.json"
        raw_csv_path = f"{workdir}/raw.csv"
        clean_csv_path = f"{workdir}/clean.csv"
        out_json_path = f"{workdir}/summary.json" # 阅读题目要求，将需要写入的文件一次性写完

        # 先把两段输入写进临时目录的两个文件（各自用独立 with 块写完保存关闭，再传给下面函数读取）
        with open(cfg_path, "w", encoding = "utf-8") as f :
            f.write(cfg_json)
        with open(raw_csv_path, "w", encoding = "utf-8", newline = "") as f : # 写csv记得加上newline一句
            f.write("\n".join(csv_lines_in) + ("\n" if csv_lines_in else ""))

        cfg_ok, cfg = load_filter_cfg(cfg_path)
        summary = process_csv(raw_csv_path, clean_csv_path, cfg["min_score"], cfg["dept"])
        reloaded, no_escape = export_json_summary(out_json_path, summary, cfg_ok)

    kept = summary["kept"]
    depts = summary["depts"]
    top_str = f"{kept[0][0]}:{kept[0][2]}" if kept else "NONE"
    kept_names = reloaded["kept_names"]

    print(f"CFG ok={cfg_ok} min={cfg['min_score']:.1f} dept={cfg['dept']}")
    print(f"CSV valid={summary['valid']} bad={summary['bad']} kept={len(kept)} lines={summary['csv_lines']}")
    print(f"DEPTS={','.join(depts) if depts else 'NONE'} | TOP={top_str}")
    print(f"JSON_OK reloaded_kept={','.join(kept_names) if kept_names else 'NONE'} no_unicode_escape={no_escape}")


if __name__ == "__main__":
    main()

# 思考1：在 Windows 下用 csv.writer 写文件若漏传 newline=""，csv.writer 本身写入的 \r\n 会被文本模式二次替换成 \r\r\n，导致写出的每两行之间多出一个空白行，物理行数翻倍（如原本 3 行变成 6 行）。
# 思考2：如果直接把集合 depts_set 放进字典调用 json.dump，会因为 JSON 不支持 set 类型直接抛出 TypeError: Object of type set is not JSON serializable；如果漏写 ensure_ascii=False，中文 "张伟" 会被转义写成 "\\u5f20\\u4f1f" 而不是直接可见的汉字。