# 第 49 题：异常处理流转、继承顺序与 raise 校验（第八部分基础题 1）
# 所属部分：八、异常与文件处理；题型：基础训练。
# 参考：《python基础教程（第三版）》第 8 章（异常、raise、多 except 顺序、else/finally）、
# 《Python从入门到精通》第 12 章（异常处理语句）、《Python编程三剑客》第 10 章（try-except-else），自编题。
#
# 先学（本节重点：吃透 try/except/else/finally 四段流转、异常子类顺序与 raise 主动抛错）：
#
# 1. 为什么要用异常机制（对照 C 语言）+ 报错“一层一层往外抛”是怎么发生的：
#    - 在 C 语言里函数出错常靠返回 -1 或 NULL，每一层都要写 `if (ret == -1) return -1;` 一层层手动往回传。
#      Python 省掉了手动层层传错误码：只要某处出事，立刻生成“异常对象”并中断当前函数，自动沿调用链**一层层往外抛**，
#      直到撞上某一层写好的 `try / except` 才停下来处理！
#    - **用 3 层调用例子看懂“一层一层往外抛”的过程（`main -> run_step -> parse_positive_int`）**：
#        def parse_positive_int(text):
#            val = int(text)
#            if val <= 0:
#                raise ValueError("必须大于0")   # ① 最内层出事：原地刹车！下面 return 彻底不跑
#            return val
#
#        def run_step(s):
#            try:
#                n = parse_positive_int(s)       # ② parse 自己没写 try，异常顺着调用栈退回到这一行！
#                return f"OK:{n}"                #    （出事后这一行也跳过不跑）
#            except ValueError as e:             # ③ 这一行正好在 try 里且 except 对上了 -> 在这里接住停下！
#                return f"ERR:{e}"
#
#        # 若连 run_step 也没有匹配 except，异常会继续退回 main；若一路到最外层都没人接，程序就崩溃并打印 Traceback！
#        # -> 好处：底层函数只管专注算、发现非法直接 raise，外层只需在一个 try/except 里集中兜底所有错误。
#
#    - **常见高频异常家族（先认清谁是谁的子类！）**：
#      * `ValueError`：类型对但内容/范围不合法（如 `int("abc")`、手动 `raise ValueError(...)`）
#      * `ZeroDivisionError`：除数或取模右值为 0（如 `10 // 0`）
#      * `IndexError`：序列下标越界（如 `[10][5]`）
#      * `KeyError`：字典查询不存在的键（如 `{'a': 1}['b']`）
#      * `LookupError`：**`IndexError` 和 `KeyError` 共同的直接父类！**
#      * `RuntimeError` / `TypeError` / `FileNotFoundError` / `UnicodeDecodeError`
#      * `Exception`：几乎所有普通运行时异常的总父类（不包含 `KeyboardInterrupt` 等系统退出信号）。
#
# 2. `try / except / else / finally` 完整四段式与 4 条核心铁律：
#    - **完整流转例子（看清：一个 `try` 后面可以连着写多个 `except`，按从上到下顺序匹配第一个对上的执行！）**：
#        def parse_demo(s):
#            try:
#                x = int(s)                          # 1) 放可能出错的多句代码
#                res = 100 // x
#            except ZeroDivisionError:               # 2a) 第 1 个 except（像 if）
#                return -2
#            except (ValueError, TypeError) as e:    # 2b) 第 2 个 except（像 elif，可紧挨着连写多个！元组用逗号不能用 or）
#                print("错误类型:", type(e).__name__, "详情:", e)
#                return -1                           #    ⚠️ 注意：就算这里写 return，下面 finally 依然会先跑！
#            except Exception as e:                  # 2c) 第 3 个 except（兜底，像最后的 else，顺序严格从上到下！）
#                return -9
#            else:
#                print("完全没出错才会执行 else！")  # 3) 只在 try【零异常】顺利走完时才执行
#                return res
#            finally:
#                print("无论成败或 return 前必执行！") # 4) 不管有没有报错、有没有 return，离开前【绝对执行一次】！
#
#    - **四条核心铁律**：
#      1) **一个 `try:` 后面可以连着写多个 `except:`，按从上到下顺序匹配且只进第一个命中的分支**（就像 `if / elif / elif` 一样，
#         完全不需要每个命令分支里各自套一个 `try`！）。
#      2) **多 except 分支必须“先写具体子类、再写宽泛父类”**：
#         例如先写 `except IndexError:` 再写 `except LookupError:`。如果把父类 `LookupError` 写在前面，
#         连带 `IndexError` 也会被上面拦走，下面的 `except IndexError:` 永远进不去！
#      3) **绝对不要写不带任何异常名的裸 `except:`**：
#         裸 `except:` 会连按 Ctrl+C 中断或系统退出信号都吞掉导致死活关不掉程序；最宽的兜底请写 `except Exception as e:`。
#      4) **查错名用 `type(e).__name__`**：
#         比如捕获到 `ValueError` 对象 `e` 时，`type(e).__name__` 返回字符串 `"ValueError"`。
#
# 3. `raise` 的两种用法与 `assert` 断言详解（附对比实例）：
#    - **`raise` 用法 1：主动抛出指定异常 —— 把“语法没错但业务越界”拦截下来**
#      `int("0")` 本身合法不报错，但本题要求范围 `[1, 1000]`；主动 `raise` 后就能让外层 `except` 像接系统错误一样统一接住：
#        def parse_positive_int(text):
#            val = int(text.strip())               # 若写了 "abc"，这里自动抛 ValueError 并往外甩
#            if not (1 <= val <= 1000):
#                raise ValueError("OUT_OF_RANGE")  # 手动抛同一个 ValueError 往外甩给调用方！
#            return val
#
#    - **补充：`raise 异常类型("提示文字")` 括号里面是什么？有什么作用？**
#      * **本质含义**：`ValueError` 是一个异常类（报错模板），`ValueError("OUT_OF_RANGE")` 是在**实例化构造一个异常对象**；
#        括号里的字符串（可写普通文字或 f-string，如 `f"超范围:{val}"`；也可留空不写 `raise ValueError()`）就是**附带在这场报错上的说明文字（错误信息 message）**。
#      * **三大实际作用**：
#        1) **外层可用 `as e` 取出来读错因**：外层 `except ValueError as e:` 捕获后，通过 `str(e)` 或 `print(e)` 拿到的正是括号里的 `"OUT_OF_RANGE"`（示例：同为 `ValueError`，靠它可以区分“范围越界”还是“格式不对”）；
#        2) **程序未捕获而崩溃时直接印在终端红字末行**：崩溃时直接输出 `ValueError: OUT_OF_RANGE`，方便调试定位；
#        3) **代码自注释**：让人一眼看清这行拦截的具体原因。
#      * **重要提醒**：括号里的内容**不会自己主动打印到屏幕**——只有程序崩溃未接住时、或外层 `except ... as e:` 主动用 `e` 打印/拼接时才会显现出来（外层若只取 `type(e).__name__` 或仅回退默认值，括号里的字只作调试与标识，不会输出）。
#
#    - **`raise` 用法 2：在 `except` 里写孤立的 `raise` —— “先记日志/清理，再原样继续往外甩”**
#      有时内层函数只想顺手打一行日志或释放局部资源，**不想把错偷偷吞掉伪装成正常**：
#        def load_item(s):
#            try:
#                return int(s)
#            except ValueError:
#                print("内部日志：遇到坏数据", s)
#                raise        # 不写异常名！把刚抓到的 ValueError 原封不动继续向外层抛！
#
#    - **`assert` 断言：用法、本质与为什么不能用来校验 `input()`**
#      * 语法：`assert 条件, "失败提示"`（提示可省），完全等价于：
#          if not (条件):
#              raise AssertionError("失败提示")
#      * 示例（用来检查程序员自己的逻辑假设，如“算出来的总数不可能为负”）：
#          assert total_cnt >= 0, "内部bug：计数居然小于0"
#      * **核心区分**：`assert` 只用于**开发阶段程序员自检内部 bug**；**绝不能**用来校验用户的 `input()` 输入——
#        第一，它抛的是 `AssertionError` 而非 `ValueError`；第二，用 `python -O` 优化模式启动时所有 `assert` 会被直接忽略跳过！
#        校验外部输入永远用 `if ...: raise ValueError(...)`。
#
# 输入（分三段，勿打印输入提示）：
# 第 1 行：若干个空格分隔整数，作为初始只读数组 `nums`（可能是空行，表示空列表）。
# 第 2 行：若干个空格分隔 `k=v` 变量键值对，作为初始变量字典 `vars_map`（`k` 为无空格字符串，`v` 为整数；可能是空行）。
# 第 3 行起：若干行操作指令，以一个**空行**结束（可能直接为空行），每行属于以下之一：
#   - `GET <idx_str>`：把 `<idx_str>` 转成整数后读取 `nums` 中对应下标的值；
#   - `VAR <key>`：读取 `vars_map` 中键 `key` 对应的值；
#   - `SET <key> <raw>`：校验 `<raw>` 为 `[1, 1000]` 之间的整数后写入/更新 `vars_map[key]`；
#   - `DIV <key> <den_raw>`：读取 `vars_map[key]` 作分子、`<den_raw>` 转整数作分母，计算整数整除 `//` 结果；
#   - 其余任意指令名：视作未知指令。
#
# 输出与约束（须补全下方 2 个指定函数与 `main()`，不得使用裸 `except:`；按 exact 严格匹配，限时 2 秒）：
# 【A. 指定函数契约（函数内不得写 input/print）】
# 1. `parse_positive_int(text: str) -> int`：
#    将文本去首尾空白后转成整数；若不在 `[1, 1000]` 范围内，主动抛出 `ValueError`；合法则返回该整数。
# 2. `run_step(op_line: str, nums: list[int], vars_map: dict[str, int], trace: list[str]) -> str`：
#    在函数内利用完整四段异常结构分别处理当前指令与收尾轨迹：
#    - 解析与执行顺序：先执行指令逻辑（`SET` 须调用 `parse_positive_int`；未知指令须主动抛出 `RuntimeError`）；
#    - 异常捕获优先级与返回文本（按以下 4 级顺序精确分流）：
#      ① 序列下标越界：返回 `"ERR:INDEX"`；
#      ② 其余查找类错误（如字典缺键）：返回 `"ERR:LOOKUP"`；
#      ③ 数值错误或除零错误：合并同一分支处理，返回 `"ERR:VAL_DIV:<异常类名>"`（如 `"ERR:VAL_DIV:ValueError"`）；
#      ④ 其余任意普通异常（如 `RuntimeError` 等）：返回 `"ERR:OTHER:<异常类名>"`。
#    - 无异常成功分支：向轨迹列表 `trace` 追加 `"CLEAN"`，并返回成功结果串（`GET=<val>` / `VAR=<val>` / `SET=<key>:<val>` / `DIV=<quotient>`）；
#    - 无论成败（包括捕获分支提前返回时）均必须经过的收尾分支：向轨迹列表 `trace` 追加 `"FIN"`。
#
# 【B. 主程序调用与输出顺序】
# - 按输入顺序对每条指令调用 `run_step(...)` 并直接打印其返回值（每条 1 行；无指令则不打印指令行）；
# - 最后 1 行根据轨迹列表 `trace` 中 `"FIN"` 与 `"CLEAN"` 计数输出汇总：
#   `SUMMARY TOTAL=<总指令数> OK=<成功数> ERR=<失败数>`
#
# 样例输入：
# 10 20 40
# a=100 b=0
# GET 1
# GET 9
# VAR missing
# SET a 250
# SET a 0
# DIV a 0
# DIV a 3
# PING
#
#
# 样例输出：
# GET=20
# ERR:INDEX
# ERR:LOOKUP
# SET=a:250
# ERR:VAL_DIV:ValueError
# ERR:VAL_DIV:ZeroDivisionError
# DIV=83
# ERR:OTHER:RuntimeError
# SUMMARY TOTAL=8 OK=3 ERR=5
# 说明：GET 9 优先命中具体下标异常而非 LookupError；SET a 0 主动抛 ValueError；DIV a 0 命中除零；
#       PING 主动抛 RuntimeError；所有 8 条指令无论成功还是在 except 中 return，都执行了 finally 记录 FIN。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 如果在 `run_step` 中把 `except LookupError:` 写到 `except IndexError:` 前面，输入 `GET 9` 的输出会变成什么？为什么？
# 2. 在 `except IndexError:` 分支里已经直接写了 `return "ERR:INDEX"`，为什么 `finally:` 里的 `trace.append("FIN")` 依然会被执行？如果把 `trace.append("CLEAN")` 错写进 `try:` 末尾而不是 `else:`，在本题虽然大部分也对但逻辑上和 `else:` 有什么区别？
#
# 评测：10 组测试集中在 评测/题库/49.json（重点自测空指令段、空数组与空字典、SET 1/1000/0/-5/1001 边界、GET 小数、DIV 缺键先于除零及连续出错后状态不污染）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第49题”。
#
# 请在下面写你的代码：


def parse_positive_int(text: str) -> int:
    val = int(text.strip())
    if not (1 <= val <= 1000) :
        raise ValueError("OUT_OF_RANGE")
    return val


def run_step(op_line: str, nums: list[int], vars_map: dict[str, int], trace: list[str]) -> str:
    # 只需把全部操作放进“外层唯一一个 try”，就不需要在每个分支里嵌套多层 try！
    # 优先级由下面 except 从上到下的顺序自动决定（具体子类 IndexError 在父类 LookupError 前面）：
    try :
        parts = op_line.split()
        cmd = parts[0]
        if cmd == "GET" :
            idx = int(parts[1])
            msg = f"GET={nums[idx]}"
        elif cmd == "VAR" :
            msg = f"VAR={vars_map[parts[1]]}"
        elif cmd == "SET" :
            # SET 允许新增或覆盖变量，所以不能提前查 vars_map[key]
            key = parts[1]
            val = parse_positive_int(parts[2])
            vars_map[key] = val
            msg = f"SET={key}:{val}"
        elif cmd == "DIV" :
            # 若 key 不存在先抛 KeyError(进 LookupError)；若除数转 int 失败或为 0 则进 (ValueError, ZeroDivisionError)
            num = vars_map[parts[1]]
            den = int(parts[2])
            msg = f"DIV={num // den}"
        else :
            raise RuntimeError("UNKNOWN_CMD")
    except IndexError :
        return "ERR:INDEX"
    except LookupError :
        return "ERR:LOOKUP"
    except (ValueError, ZeroDivisionError) as e :
        # 注意多异常必须用逗号元组 (A, B)，绝不能写成 (A or B)——否则只剩左边的 A！
        return f"ERR:VAL_DIV:{type(e).__name__}"
    except Exception as e :
        return f"ERR:OTHER:{type(e).__name__}"
    else :
        trace.append("CLEAN")
        return msg
    finally :
        # 即使上面 except 或 else 里已经执行了 return，离开函数前依然会先跑 finally！
        trace.append("FIN")

def main():
    nums = [int(x) for x in input().split()]
    vars_map = {k: int(v) for k, v in (s.split('=') for s in input().split())}
    trace = []
    while True :
        cur = input().strip()
        if not cur :
            break
        result = run_step(op_line = cur, nums = nums, vars_map = vars_map, trace = trace)
        print(result)
    total, ok = trace.count("FIN"), trace.count("CLEAN")
    print(f"SUMMARY TOTAL={total} OK={ok} ERR={total - ok}")

if __name__ == "__main__":
    main()

# 思考1：如果把 except LookupError: 写到 except IndexError: 前面，输入 GET 9 时会输出 ERR:LOOKUP；因为 IndexError 是 LookupError 的子类，Python 按从上到下匹配，先撞上父类 LookupError 就直接接走了，下面的 IndexError 分支永远无法到达。
# 思考2：即使 except IndexError: 执行了 return "ERR:INDEX"，Python 的 finally 机制也保证在函数真正把结果交回给调用方之前必然先跑完 finally 块，所以 "FIN" 仍会被追加；如果把 trace.append("CLEAN") 错写进 try 末尾，虽然只有零异常能走到那一行，但无法体现“仅无异常时与收尾分离”的语义，且若 try 中间提前 return 或结构复杂时更容易漏算或误算。