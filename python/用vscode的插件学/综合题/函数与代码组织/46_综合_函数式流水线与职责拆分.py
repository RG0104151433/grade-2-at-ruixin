# 第 46 题：函数式流水线与高内聚职责拆分（第七部分综合题 1）
# 所属部分：七、函数与代码组织；题型：综合训练（跨部分复习字符串校验、容器排序与异常容错）。
# 参考：课程课件 `lec5-function.pdf`（lambda、filter、map、七段数码管模块化拆分、块内紧耦合与块间松耦合 / 函数是模块化的必要非充分条件），
# 结合《python基础教程（第三版）》6.6 节（lambda/map/filter/reduce）与《Python语言程序设计基础（第3版）》5.3 节，自编题。
#
# 先学（本节重点：彻底掌握 lambda 全部语法与例子、map/filter/reduce 流水线，以及“计算与 I/O 分离”设计原则）：
#
# 1. 匿名函数 lambda 全解（对照 def 写法，一次性看清语法、参数形式与常见用法）：
#    - **它是什么 & 和 def 的一一对照**：
#      `lambda` 就是“**没有函数名、只有一行的迷你版 def**”，专门用来随手塞给 `sorted`/`map`/`filter`/`reduce` 当参数：
#        def add(x, y):            # 普通写法
#            return x + y
#
#        add = lambda x, y: x + y  # 等价 lambda：去掉 def、函数名、参数括号和 return！
#        print(add(3, 5))          # -> 8
#        print((lambda x, y: x + y)(3, 5))   # 也可以不取名字，直接套括号立刻传参调用 -> 8
#
#    - **完整语法与支持的 4 种参数形式（冒号左边的参数写法几乎和 def 完全一样）**：
#      语法格式：`lambda [参数表]: 单个表达式`   -> 返回一个可调用的函数对象，冒号右侧的计算值**自动作为返回值**。
#      1) 无参数：   `ping = lambda: "OK"`                      -> `ping()` 返回 `"OK"`
#      2) 单/多参数：`area = lambda w, h: w * h`                 -> `area(3, 4)` 返回 `12`
#      3) 默认参数： `step = lambda x, d=1: x + d`              -> `step(10)` 返回 `11`，`step(10, 5)` 返回 `15`
#      4) 可变参数： `total = lambda *nums: sum(nums)`          -> `total(1, 2, 3)` 返回 `6`
#
#    - **高频实战写法与 4 条语法红线**：
#      ✅ 写条件判断：只能用三元表达式 `a if 条件 else b`：
#         `tag = lambda score: "PASS" if score >= 60 else "FAIL"`
#      ✅ 返回元组（多值排序键）必须加圆括号（否则逗号会被外层函数误认为参数分隔！）：
#         `sorted([("Bob", 85), ("Alice", 85)], key=lambda item: (-item[1], item[0]))` -> `[("Alice", 85), ("Bob", 85)]`
#      ✅ `lambda` 表达式里**可以直接调用其他 `def` 函数**（把额外固定参数一起传过去！）：
#         例：`map(lambda rec: compute_final(rec, rate), records)` —— `map` 每次只把 1 个 `rec` 喂给 `lambda`，
#             `lambda` 再顺手把外面的 `rate` 一起转交给 `compute_final`！
#      ❌ 红线 1：**绝不能写 `return`**（`lambda x: return x + 1` -> SyntaxError）
#      ❌ 红线 2：**绝不能写赋值语句 `=`**（`lambda x: y = x + 1` -> SyntaxError；做不到临时变量）
#      ❌ 红线 3：**绝不能写 `for`/`while`/`if:` 多行语句块**（复杂多步逻辑必须改用 `def` + 文档字符串）
#      ⚠️ 了解防坑（循环延迟绑定）：若在 `for i in range(3)` 里造 `lambda: i`，因调用时才读取 `i`，结果全变 `2`（需写 `lambda i=i: i`）。 ->这个是关键啊，i = i
#
# 2. 四大内置/标准高阶函数（务必看清：不一定用 lambda、一次性迭代器陷阱与 reduce 滚雪球原理！）：
#    - **map / filter 必须用 lambda 吗？—— 完全不是！**
#      `map` 和 `filter` 的第 1 个参数只要是“不加括号、能收 1 个元素算出结果的函数对象”即可，常见 4 种都能直接传：
#      1) **内置函数**：`list(map(int, ["10", "20"]))` -> `[10, 20]`；`list(map(len, ["hi", "py"]))` -> `[2, 2]`；
#      2) **外部普通 `def` 函数（直接写名字，不加括号！）**：`map(parse_record, lines)`（不用多写 `lambda s: parse_record(s)`）；
#      3) **类型方法**：`list(map(str.strip, [" a ", " b\n"]))` -> `["a", "b"]`；
#      4) **`lambda` 匿名函数**：适合只写一句的简单规则，或当外部 `def` 需要 2 个以上参数时做“转接器”
#         （如 `compute_final(r, rate)` 要收 2 参，用 `lambda r: compute_final(r, rate)` 把外层的 `rate` 一起递过去）。
#    - **map(func, iterable, ...) -> map 迭代器**：
#      把 `func` 依次作用于序列每个元素，延迟生成结果。也可同时传多个可迭代对象做并行映射。
#      示例 1：`list(map(lambda x: x * 2, [1, 2, 3]))` -> `[2, 4, 6]`
#      示例 2（双序列对应相加）：`list(map(lambda a, b: a + b, [1, 2], [10, 20]))` -> `[11, 22]`
#    - **filter(func, iterable) -> filter 迭代器**：
#      保留使 `func(x)` 为真值的元素；**小技巧：当 `func` 传 `None` 时，`filter(None, seq)` 自动剔除所有假值
#      （如 `None`、`""`、`0`、`[]`）**。
#      示例 1：`list(filter(lambda x: x >= 60, [55, 80, 60]))` -> `[80, 60]`
#      示例 2：`list(filter(None, [("Alice", 80, 5), None, ("Bob", 55, 10)]))` -> `[("Alice", 80, 5), ("Bob", 55, 10)]`
#    - **⚠️ 一次性惰性迭代器陷阱**：
#      `map(...)` 与 `filter(...)` 返回的**不是列表**，而是只能从头遍历**一次**的迭代器对象！
#      直接写 `len(it)` 会报 `TypeError`，或遍历统计完一次再排序时变成空的 `[]`。
#      凡需多次读取、求 `len()` 或长期保存的结果，务必先用 `list(...)` 物化！
#    - **sorted(iterable, key=None, reverse=False) -> list**：
#      常配 `lambda` 设多关键字权重，返回排好序的新列表（不改原对象）。
#    - **from functools import reduce; reduce(func, iterable[, initial]) -> 单个汇总值（对照 for 循环滚雪球）**：
#      它做的事和下面 4 行“滚雪球累加循环”完全等价：
#        acc = 0.0                          # 雪球初始值（就是第 3 个参数 initial）
#        for item in passed:                # 依次取列表每一项
#            acc = acc + item[1]            # 旧雪球 acc + 当前项分数 -> 滚成新 acc
#      写成 `reduce` 就是：`total = reduce(lambda acc, item: acc + item[1], passed, 0.0)`
#      以 `[("Alice", 85.0), ("Cara", 85.0)]` 为例：
#        起步 acc=0.0 -> 第1轮 0.0+85.0=85.0 -> 第2轮 85.0+85.0=170.0 -> 返回 170.0！
#      **⚠️ 为什么第 3 个参数 `0.0` 绝不能省？**
#        1) 省略后 `acc` 会拿第 1 项元组 `("Alice", 85.0)` 起步，下一轮“元组+数字”直接报 `TypeError`；
#        2) 若序列为空，省略初值直接报 `TypeError: reduce() of empty iterable with no initial value`，给了 `0.0` 则安全返回 `0.0`。
#
# 3. 计算与 I/O 分离、高内聚低耦合（课件核心思想）：
#    - 课件强调：**使用函数只是实现模块化的必要非充分条件**。如果把读 `input()`、校验、运算和 `print()` 全揉进一个函数里，
#      它就无法被其他模块或单元测试直接复用。
#    - **正确分工**：底层子函数（如记录解析、分值换算、整条流水线）**严禁包含 `input()` 和 `print()`**，只通过参数输入、
#      `return` 返回结果（不合法提前早返回 `None`）；仅由顶层 `main()` 统一负责读取输入、串联调度与格式化打印，
#      并配合 `if __name__ == "__main__": main()` 保护入口。
#
# 4. `__xxx__`（前后双下划线特殊名称）是什么意思？
#    - 这是 Python 官方解释器保留的“特殊内置属性 / 魔术方法”命名格式，自己起变量或函数名不要写成这样。
#    - 目前接触的两类常见场景：
#      1) 自动挂在函数或模块上的元数据：如第 45 题的 `func.__doc__`（自动存文档字符串）；
#         以及本题底部的 `__name__` —— **直接运行本文件时 Python 把 `__name__` 设为 `"__main__"`（执行 `main()`）；
#         若被其他文件 `import` 导入，则 `__name__` 变成模块文件名（跳过 `main()`，只导出纯函数不误触发 `input()`）**。
#      2) 面向对象里的自动回调钩子（第九部分会学）：如 `__init__`（初始化对象）、`__str__`（决定 `print(对象)` 的文本）。
#
# 5. 函数类型标注（`: 类型` 与 `-> 返回类型` 是什么？）：
#    - 像下方 `def compute_final(record: tuple, rate: float) -> tuple:` 这种写法叫**类型标注（Type Hints）**：
#      * 参数后面 `: tuple` / `: float` / `: list[str]`：说明“希望调用时传进来的参数是什么类型”（如元素为 str 的列表）；
#      * 括号后面 `-> tuple` / `-> dict`：说明“这个函数约定返回一个元组 / 字典”。
#    - **和 C 语言的关键区别**：在 C 里 `float fn(int a)` 是编译期硬限制；而 Python 里的 `: 类型` 和 `-> 类型`
#      **只是给人、题目要求和编辑器看的“类型提示便利贴”，Python 运行时完全不强制拦截**（即使你返回别的类型也不会因标注报错）。
#    - **做题时怎么用**：这 3 行 `def` 函数头**原封不动保留**，写函数体时完全当成 `def parse_record(line):` 一样只用参数名
#      `line`、`record`、`rate`、`lines`、`min_score` 即可，冒号后面的类型名不参与运算。
#
# 输入（分两段，勿打印输入提示）：
# 第 1 行：两个空格分隔浮点数 `min_score rate`（最低达标原始分与折算系数）。
# 第 2 行起：若干行逗号分隔文本记录 `<name>,<raw_score>,<bonus>`，直到读到一个**空行**结束（可能直接为空行）。
#   - 合法记录需满足：按 `,` 恰切分成 3 段，各段去首尾空白后：
#     1) `name` 非空；
#     2) `raw_score` 可转换为 `[0.0, 100.0]` 之间的浮点数；
#     3) `bonus` 可转换为 `>= 0` 的整数。
#
# 输出与约束（核心处理函数 `parse_record`、`compute_final`、`run_pipeline` 内不得调用 `input()` 或 `print()`；
#             须使用高阶变换/过滤/排序/归约函数串联 `run_pipeline` 的筛选、算分与求和流程，不得退化为手写多层 `for` 循环；
#             按 exact 严格匹配，限时 2 秒）：
# 1. 请先补全下方 3 个纯计算函数与 `main()`：
#    - `parse_record(line: str)`：校验单行文本；合法返回三元组 `(name, raw_score, bonus)`（类型依次为 `str, float, int`），否则早返回 `None`。
#    - `compute_final(record: tuple, rate: float) -> tuple`：计算单条记录最终分 `final = raw_score * rate + bonus`，返回 `(name, final)` 二元组。
#    - `run_pipeline(lines: list[str], min_score: float, rate: float) -> dict`：
#      对所有输入行依次完成“解析与过滤无效项 -> 筛出 `raw_score >= min_score` 者并换算最终分 ->
#      按最终分降序（同分按姓名升序）排序 -> 汇总达标记录的最终分总和（无达标记录时总和为 `0.0`）”，
#      返回包含字段 `'total'`（总输入行数 int）、`'valid'`（有效记录数 int）、`'invalid'`（无效记录数 int）、
#      `'passed'`（排序后的 `(name, final)` 列表）、`'sum_final'`（最终分总和 float）的字典。
# 2. 主程序按格式输出 2 行：
#    - 第 1 行：`STATS total=<总行数> valid=<有效数> invalid=<无效数> passed=<达标人数>`
#    - 第 2 行：若达标列表为空，输出 `RANK=NONE | SUM=0.00`；
#      否则按排名顺序用逗号无空格拼接每名达标者（分值保留 2 位小数），输出：
#      `RANK=<name1:final1,name2:final2,...> | SUM=<sum_final:.2f>`
#
# 样例输入：
# 60 1.0
# Alice, 80, 5
# Bob, 55, 10
# bad_line
# Cara, 75, 10
# Dan, 101, 0
#
#
# 样例输出：
# STATS total=5 valid=3 invalid=2 passed=2
# RANK=Alice:85.00,Cara:85.00 | SUM=170.00
# 说明：5 行中输入里 bad_line 字段不足、Dan=101 超出范围故 invalid=2；有效 3 人中 Bob(55<60) 未达标；
#       Alice(80*1.0+5=85) 与 Cara(75*1.0+10=85) 同分按姓名字典序排为 Alice 在前，总和 170.00。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 在 `run_pipeline` 中，为什么不能把 `filter` / `map` 返回的迭代器直接拿去先算 `len()` 再传给下一级筛选，而必须转成 `list` 物化？
# 2. 在用 `reduce` 对达标记录累加总分时，如果省略了第 3 个初始值参数 `0.0`，当测试数据中“没有任何人达标”时会发生什么？
#
# 评测：12 组测试集中在 评测/题库/46.json（重点自测空数据段、全部无效、全部未达标、0/100 临界分、小数换算及同分排序）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第46题”。
#
# 请在下面写你的代码：
from functools import reduce

def parse_record(line: str):
    """校验单行文本；合法返回 (name, raw_score, bonus)，不合法早返回 None。"""
    tmp = line.split(',')
    cur = [x.strip() for x in tmp]
    if len(cur) != 3 :
        return None
    elif not cur[0] :
        return None
    else :
        try :
            raw_score = float(cur[1])
            bonus = int(cur[2])
        except ValueError :
            return None
        # 注意范围校验：原始分必须在 [0.0, 100.0] 且加分必须 >= 0
        if not (0.0 <= raw_score <= 100.0) or bonus < 0 :
            return None
        name = cur[0]
        return name, raw_score, bonus

def compute_final(record: tuple, rate: float) -> tuple:
    """计算单条合法记录的最终得分，返回 (name, final)。"""
    name, raw_score, bonus = record
    final_score = raw_score * rate + bonus
    return name, final_score

def run_pipeline(lines: list[str], min_score: float, rate: float) -> dict:
    """纯函数流水线（不含 input/print）：map解析 -> filter筛选 -> sorted排序 -> reduce求和。"""
    # 1. map 直接传外部单参函数名 parse_record，再用 filter(None, ...) 过滤掉非法行返回的 None；
    #    必须套 list(...) 把一次性迭代器物化，后面才能既求 len(valid_list) 又继续筛选！
    valid_list = list(filter(None, map(parse_record, lines)))

    # 2. 先用 filter + lambda 筛出原始分达标者，再用 map + lambda 把外部的 rate 转接给双参函数 compute_final
    passed_iter = map(
        lambda r: compute_final(r, rate),
        filter(lambda r: r[1] >= min_score, valid_list),
    )

    # 3. sorted 接收迭代器直接排出新列表：按最终分 item[1] 降序，同分按姓名 item[0] 升序
    passed_sorted = sorted(passed_iter, key=lambda item: (-item[1], item[0]))

    # 4. reduce 滚雪球求总分：初值给 0.0，即使 passed_sorted 为空也能安全返回 0.0
    sum_final = reduce(lambda acc, item: acc + item[1], passed_sorted, 0.0)

    return {
        "total": len(lines),
        "valid": len(valid_list),
        "invalid": len(lines) - len(valid_list),
        "passed": passed_sorted,
        "sum_final": sum_final,
    }


def main():
    Min_score, Rate = input().split()
    min_score, rate = float(Min_score), float(Rate)
    lines = []
    while True :
        cur = input().strip()
        if not cur :
            break
        lines.append(cur)

    # main 只负责读输入、传给纯函数流水线并接收汇总字典，再按要求格式化打印两行
    res = run_pipeline(lines=lines, min_score=min_score, rate=rate)
    print(f"STATS total={res['total']} valid={res['valid']} invalid={res['invalid']} passed={len(res['passed'])}")
    if not res["passed"] :
        print("RANK=NONE | SUM=0.00")
    else :
        rank_str = ",".join(f"{name}:{score:.2f}" for name, score in res["passed"])
        print(f"RANK={rank_str} | SUM={res['sum_final']:.2f}")


if __name__ == "__main__":
    main()

# 思考1：因为 map(...) 与 filter(...) 返回的都是一次性惰性迭代器，只能从头遍历一次且本身不支持 len()（直接 len() 会报 TypeError）；如果先遍历计数就会把迭代器耗干，下一步再筛选/排序时里面已经空了，所以必须用 list(...) 转成列表存下来复用。
# 思考2：如果没有给 reduce 传第 3 个初始值参数 0.0，当没有任何人达标（passed_sorted 为 []）时，reduce 找不到第 1 项作为初始累计值，会直接触发 TypeError: reduce() of empty iterable with no initial value；给了 0.0 就能保证空列表安全返回 0.0，同时非空时也确保 acc 始终是浮点数不会和元组相加报错。