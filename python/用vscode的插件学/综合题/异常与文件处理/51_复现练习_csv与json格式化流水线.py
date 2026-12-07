# 第 51 题（空白复现版）：一二维结构化数据、CSV 与 JSON 格式化流水线（第八部分综合题 1）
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
# 评测命令（写完复现版可用下方命令直接用 51 号题库评测）：
# py -3 用vscode的插件学/评测/judge.py 51 --solution 用vscode的插件学/综合题/异常与文件处理/51_复现练习_csv与json格式化流水线.py
#
# 请在下面写你的代码：
import csv
import json
import tempfile

def load_filter_cfg(json_path: str) -> tuple[bool, dict]:
    try :
        with open(json_path, "r", encoding = "utf-8") as f : # 只读模式所以应该是r
            data = json.load(f) # 理解：这里load后面要跟着符合json语法的内容，这里也就是我们打开的文件f，load完为data之后data就是一个dict正常处理就行了
        if not isinstance(data, dict) or "min_score" not in data :
            raise ValueError("INVALID_CFG")
        if isinstance(data["min_score"], bool) : # 说实话，这个很难想得起来要拦截，想到了也很难确定到底放哪处理
            raise TypeError("BOOL_NOT_NUM")
        min_score = float(data["min_score"]) # 似乎没有对min_score大小范围的报错处理
        raw_dept = data.get("dept", "ALL") # dict的基本处理方式
        dept = "ALL" if raw_dept is None else (str(raw_dept).strip() or "ALL") # 这里的默认和空白分别是如何处理的？
        return True, {"min_score" : min_score, "dept" : dept}
    except (json.JSONDecodeError, ValueError, TypeError) :
        return False, {"min_score": 0.0, "dept": "ALL"}

def process_csv(raw_csv_path: str, clean_csv_path: str, min_score: float, target_dept: str) -> dict:
    valid, bad = 0, 0
    dept_list = set() # 要求去重，就要用set
    kept = []
    with open(raw_csv_path, "r", encoding = "utf-8", newline = "") as f :
        reader = csv.reader(f)
        header = next(reader, None)
        if header is not None :
            for row in reader :
                if len(row) != 3 :
                    bad += 1
                    continue
                name, dept, score_str = [s.strip() for s in row] # 加深理解：用这种方法初始化本质上就是一种列表，因此使用列表的递推方式是完全合理的
                if not name or not dept :
                    bad += 1
                    continue
                try :
                    score = int(score_str)
                except ValueError :
                    bad += 1
                    continue
                if not 0 <= score <= 100 :
                    bad += 1
                    continue # 如果像有的期末题那样有病的不说明会有哪些错误怎么办？需不需要整理？
                valid += 1
                dept_list.add(dept)
                if score >= min_score and (target_dept == "ALL" or dept == target_dept) :
                    kept.append([name, dept, score])
    kept.sort(key = lambda r : (-r[2], r[0]))
    # 开始根据已有的写入csv了
    with open(clean_csv_path, "w", encoding = "utf-8", newline = "") as f :
        writer = csv.writer(f)
        writer.writerow(["name", "dept", "score"])
        writer.writerows(kept)
    # 最后根据要求开始读取
    with open(clean_csv_path, "r", encoding = "utf-8", newline = "") as f :
        csv_lines = len(f.readlines())
    return {
        "valid" : valid,
        "bad" : bad,
        "depts" : sorted(dept_list), # 注意这里返回list
        "kept" : kept,
        "csv_lines" : csv_lines,
    }

def export_json_summary(out_json_path: str, summary: dict, cfg_ok: bool) -> tuple[dict, bool]:
    payload = {
        "cfg_ok": cfg_ok,
        "valid": summary["valid"],
        "bad": summary["bad"],
        "depts": summary["depts"],
        "kept_names": [r[0] for r in summary["kept"]],
    }
    no_escape = False
    with open(out_json_path, "w", encoding = "utf-8") as f :
        json.dump(payload, f, ensure_ascii = False, indent = 2) # 这里的 * 是不是还是那个什么参数类型的分解？刚才差点忘了
    with open(out_json_path, "r", encoding = "utf-8") as f :
        # lines = json.load(f) 有些错了，到底是为什么呢》有点没分清啊
        raw = f.read()
    reloaded = json.loads(raw)
    no_escape = ("\\u" not in raw)
    return reloaded, no_escape

def main():
    cfg_json = input().strip()
    csv_text = []
    while True :
        cur = input().strip()
        if not cur :
            break
        csv_text.append(cur) # 这里究竟要不要split呢？这指向csv的写入逻辑
    with tempfile.TemporaryDirectory() as workdir :
        cfg_path = f"{workdir}/cfg.json"
        raw_csv_path = f"{workdir}/raw.csv"
        clean_csv_path = f"{workdir}/clean.csv"
        out_json_path = f"{workdir}/out.csv"
    # 不对，似乎没直接提过如何直接初始化并写入json文件
        with open(cfg_path, "w", encoding = "utf-8") as f :
            f.write(cfg_json) # 这里使用write还是别的什么函数呢？这是个记忆问题还是个理解的问题呢？
        with open(raw_csv_path, "w", encoding = "utf-8", newline = "") as f :
            # writer = csv.writer(f)
            # writer.writerows(csv_text)
            # 果然在初始化上开始搞混了
            f.write("\n".join(csv_text) + ("\n" if csv_text else ""))
            # 思考：因为读入的时候是list写入的，但是csv是有换行需要的，所以就要用\n换行拼接。另，由于直接空行可能结束文件，那么需要处理无读入的情况
        # 接下来是三个程序逐一调用
        cfg_valid, cfg = load_filter_cfg(cfg_path)
        summary = process_csv(raw_csv_path, clean_csv_path, cfg["min_score"], cfg["dept"])
        reloaded, no_escape = export_json_summary(out_json_path, summary, cfg_valid)
    # 接下来开始打印
    kept = summary["kept"]
    depts = summary["depts"]
    top_str = f"{kept[0][0]}:{kept[0][2]}" if kept else "NONE"
    kept_names = reloaded["kept_names"]
    print(f"CFG ok={cfg_valid} min={cfg['min_score']:.1f} dept={cfg['dept']}")
    print(f"CSV valid={summary['valid']} bad={summary['bad']} kept={len(kept)} lines={summary['csv_lines']}")
    print(f"DEPTS={','.join(depts) if depts else 'NONE'} | TOP={top_str}")
    print(f"JSON_OK reloaded_kept={','.join(kept_names) if kept_names else 'NONE'} no_unicode_escape={no_escape}")

if __name__ == "__main__":
    main()