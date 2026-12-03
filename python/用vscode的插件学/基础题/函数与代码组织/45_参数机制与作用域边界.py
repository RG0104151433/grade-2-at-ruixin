# 第 45 题：参数传递机制、可变默认陷阱与作用域边界（第七部分基础题 1）
# 所属部分：七、函数与代码组织；题型：基础训练。
# 参考：课程课件 `lec5-function.pdf`（参数分类、默认值、*args、多返回值、__doc__），
# 结合《python基础教程（第三版）》6.4～6.5 节（收集/分配参数、作用域与 nonlocal 闭包）、
# 《Python编程三剑客》第 8 章（副本防修改）与往年真题 `cmul(*args)`，自编题。
#
# 先学（本节重点：从 C 语言指针/作用域直觉出发，用具体例子彻底看懂 Python 参数传递、buf=None 传参、*/** 与作用域）：
#
# 1. 函数定义规范、文档字符串（__doc__）与返回值边界：
#    - **先定义后调用**：Python 像 C 语言没有提前函数声明一样，必须先执行 def 定义再调用，否则报 NameError；
#      暂不写函数体时写 `pass` 占位。
#    - **文档字符串（docstring）**：紧跟 def 第一行的 """...""" 字符串，可通过 `函数名.__doc__` 读取
#      （返回 str；未写则得 None）。
#    - **return 返回值规则**：
#      * 不写 return 或写裸 `return` 时，函数自动返回 **None**（打印为 None），类似 C 的 void 但有空对象返回值；
#      * `return a, b, c` 实际上打包返回**一个元组 `(a, b, c)`**，调用时可用 `x, y, z = fn(...)` 直接拆开接收。
#
# 2. 参数传递本质（先看 C 语言对比！）、buf=None 传参方式与 */** 打包解包：
#    - **【核心规律】用 C 语言指针理解 Python 传参**：
#      在 C 里，函数参数分“传值 `void f(int x)`（拷贝整数，函数里改 x 不影响外面）”和“传指针 `void g(int arr[])`（拿着地址，
#      改 `arr[0] = 99` 外面真数组会跟着变；但把局部指针重新指向别处 `arr = other` 不影响外面）”。
#      **Python 的全部变量其实都相当于“存对象地址的指针”！调用函数时一律“传指针的拷贝”**：
#      * 情况 A（传入不可变对象：`int` / `float` / `str` / `tuple`）：
#          def f(x): x = x + 1     # 让局部指针 x 改指向新对象，外面的实参不会变！
#          a = 5; f(a)             # 执行后 a 仍然是 5（效果像 C 传值）
#      * 情况 B（传入可变对象：`list` / `dict` / `set`）：
#          def g(arr): arr.append(99)   # 顺着指针修改“堆里那个列表本身”（类似 C 改 `arr[i]`）！
#          nums = [1, 2]; g(nums)       # 执行后外面的 nums 真变成了 [1, 2, 99]！
#          def h(arr): arr = [0]        # 但如果只写 `=` 重新指向新列表，外面 nums 不变（类似 C 改局部指针本身）
#        -> 所以本题 `with_tag_copy(tags, extra_tag)` 想**不修改外部传入的 tags**，就必须在函数内先复制一份
#           新列表（如 `res = tags[:]` 或 `tags.copy()`，相当于 C 先 `malloc + memcpy` 一份新数组），再 append 返回！
#
#    - **参数排列顺序与 `buf=None` 怎么传参？**：
#      * 顺序约束：一旦某参数写了 `=` 默认值，它**右边**所有参数都必须带默认值（或用 `*`），否则 `SyntaxError`。
#        例：`def f(a, b=1, c):` ❌ 报错；`def f(a, b=1, c=2):` ✅ 合法。调用时位置实参也必须写在关键字实参前面。
#      * **⚠️ 为什么不能写 `def append_bad(item, buf=[]):`？**：
#        Python 里默认值 `[]` 只在程序读到 `def` 那一行时**创建一次**（像 C 函数里藏了一个 `static` 全局数组！）。
#          append_bad("alpha")  # 往那个共享列表里塞了 "alpha" -> 返回 ["alpha"]
#          append_bad("beta")   # 又往**同一个**共享列表塞了 "beta" -> 居然返回 ["alpha", "beta"]！！
#      * **正确写法（`buf=None` 哨兵）及调用时的 3 种传参方式**：
#          def append_safe(item, buf=None):
#              """安全追加元素。"""
#              if buf is None:
#                  buf = []             # 每次调用单独 new 一个新列表！
#              buf.append(item)
#              return buf
#        调用示例（看清 `buf` 什么时候传、什么时候不传）：
#          1) **不传第 2 个参数（最常用，走默认新建）**：`b1 = append_safe("alpha")`
#             此时 `buf` 自动取默认值 `None` -> 进入 `if` 新建空列表 -> 返回 `["alpha"]`；
#             再调一次 `b2 = append_safe("beta")` -> 又新建空列表 -> 返回 `["beta"]`（互不串线！）。
#          2) **显式传 None**：`append_safe("alpha", None)` 或 `append_safe("alpha", buf=None)` -> 效果同 1)。
#          3) **真的想往某已有列表里追加时，传那个列表**：`box = ["old"]; append_safe("new", box)`
#             此时 `buf` 是 `box`（不是 `None`），跳过 `if` 直接往 `box` 末尾加 `"new"`！
#
#    - **`*args` / `**kwargs` 打包 vs 调用解包（直接看实例）**：
#        def calc(unit, *qtys, discount=1.0, **fees):
#            print(unit, qtys, discount, fees)
#        # 1) 直接手写传多个实参（定义端的 * 和 ** 自动帮你打包）：
#        calc(10, 2, 3, 5, discount=0.8, pack=4, ship=6.5)
#        # 函数内部拿到：unit=10, qtys=(2, 3, 5)[元组], discount=0.8, fees={'pack': 4, 'ship': 6.5}[字典]
#        # （注：discount 夹在 *qtys 和 **fees 中间，调用时必须写名字 `discount=...` 才能传给它）
#        # 2) 如果手头已有现成列表和字典，调用时前面加 `*` 和 `**` 自动拆包成独立实参：
#        my_q = [2, 3, 5]; my_f = {'pack': 4, 'ship': 6.5}
#        calc(10, *my_q, discount=0.8, **my_f)   # 效果与上面手写一模一样！
#        # ⚠️ 常见错误：若漏写星号写成 calc(10, my_q)，qtys 会变成 ([2, 3, 5],) —— 元组里套列表，sum() 直接崩溃！
#
# 3. 作用域（global 与 nonlocal 闭包 —— 从 C 全局/局部对比看）：
#    - **为什么修改全局变量不写 `global` 会报错（UnboundLocalError）？**：
#      在 C 里有 `int x = 0;` 这种类型声明，一眼能分清“声明新局部变量”还是“改全局 x”。
#      Python 没有 `int` 声明，全靠猜：**只要函数体里出现给某个名字赋值（`x = ...` 或 `x += 1`），Python 就把 `x` 当成局部变量！**
#      看下面两组对比：
#        total = 0
#        def show(): print(total)            # ✅ 只读不写 -> 成功读出全局 total = 0
#        def bad():  total += 1              # ❌ 等价 total = total + 1；右边的 total 被当成“还没赋值的局部变量”，直接报 UnboundLocalError！
#        def good():
#            global total                    # ✅ 告诉 Python：这里的 total 指外面的全局变量，别新建局部的！
#            total += 1
#    - **嵌套函数（闭包）与 `nonlocal`（看完整例子就懂）**：
#      Python 允许在函数里面再 def 一个小函数，并返回这个小函数（就像“函数工厂”，每个造出的计数器各带一个专属记忆格子，类似 C 多个互不干扰的 `static` 变量）：
#        def make_stepper(start, step=1):
#            cur = start                     # 外层函数里的局部变量（计数器专属状态）
#            def next_val(times=1):          # 内层函数：定义在这里，暂时不跑
#                nonlocal cur                # 声明要改的是“外层 make_stepper 的 cur”（不是全局，也不是 next_val 自己新建的）
#                cur += step * times
#                return cur
#            return next_val                 # 注意不写括号！把内层函数对象交出去
#
#        s1 = make_stepper(10, 3)            # 造出计数器 s1：自己记住 cur=10, step=3
#        s2 = make_stepper(0, 5)             # 造出计数器 s2：自己记住 cur=0, step=5（两人完全独立）
#        print(s1())                         # 13（没传 times 默认为 1：10 + 3*1）
#        print(s1(2))                        # 19（在上次 13 基础上再加 3*2）
#        print(s2())                         # 5 （s2 自己的 cur 独立变成 5）
#      （扩展了解：内置函数 `globals()` / `locals()` 可返回当前全局/局部所有变量组成的字典。）
#
# 输入（共 6 行，可能含空行，勿打印输入提示）：
# 第 1 行：四个空格分隔数值 `unit_price discount start step`（前两个为浮点数，后两个为整数）。
# 第 2 行：两个空格分隔非空字符串 `item1 item2`。
# 第 3 行：空格分隔的初始标签 `orig_tags`（可能是空行，表示空列表）。
# 第 4 行：一个非空无空格字符串 `new_tag`。
# 第 5 行：若干个空格分隔整数 `qtys`（可能是空行，表示 0 个数量）。
# 第 6 行：若干个空格分隔 `key=val` 费用项（`key` 为合法标识符串、`val` 为数字；可能是空行，表示无附加费）。
#
# 输出与约束（请先在底部完成 5 个指定函数，再按“主程序流程”依次调用它们并打印 5 行；按 exact 严格匹配，限时 2 秒）：
# 【A. 五个函数各自的输入、处理与返回要求（函数内部不要写 input/print）】
# 1. `log_call()`：无参数；令模块级全局变量 `call_cnt` 加 1；不写返回值（隐式返回 None）。
# 2. `append_safe(item, buf=None)`：须写非空文档字符串；收元素 `item` 与可选列表 `buf`；
#    未传 `buf`（或其为 None）时新建独立空列表，把 `item` 追加进去并返回该列表。
# 3. `make_stepper(start, step=1)`：收起始整数 `start` 与默认步长 `step`；内部建一个闭包函数 `stepper(times=1)`，
#    在其中维护并更新外层计数（每次增量为 `step * times`，禁用全局变量）并返回新计数；外层函数返回 `stepper`。
# 4. `calc_bill(unit_price, *qtys, discount=1.0, **fees)`：收单价、不定数量位置实参、关键词折扣与不定附加费；
#    算出 `total_q`（数量和）、`fee_sum`（附加费和）与 `final_amt`（`total_q * unit_price * discount + fee_sum`），
#    打包为三元组 `(total_q, fee_sum, final_amt)` 返回。
# 5. `with_tag_copy(tags, extra_tag)`：收标签列表 `tags` 与新标签 `extra_tag`；**不修改原列表 `tags`**，
#    返回末尾多出 `extra_tag` 的新列表。
#
# 【B. 主程序调用与 5 行输出逻辑（先定义完以上 5 个函数，再读入 6 行数据并按顺序调函数输出）】
# - 第 1 行：连续调 `log_call()` 两次，用变量 `ret` 接第 2 次返回值，判断 `append_safe` 是否有非空文档字符串，输出：
#   `CALLS=<call_cnt> LOG_RET=<ret> HAS_DOC=<True/False>`
# - 第 2 行：分别仅传 1 个实参调用 `append_safe(item1)` 得 `b1`、`append_safe(item2)` 得 `b2`，逗号无空格拼串输出：
#   `BUF1=<b1拼串> BUF2=<b2拼串>`
# - 第 3 行：用 `start, step` 调 `make_stepper` 得步进函数 `stepper`，再依次调无参 `stepper()` 得 `v1`、`stepper(2)` 得 `v2`，输出：
#   `STEP=<v1>,<v2>`
# - 第 4 行：把读入的数量列表与费用字典**分别用星号与双星号拆包**传入 `calc_bill`，并用 3 个变量拆接返回值，输出（保留 2 位小数）：
#   `BILL qty=<total_q> fee=<fee_sum:.2f> total=<final_amt:.2f>`
# - 第 5 行：调 `with_tag_copy(orig_tags, new_tag)` 得 `new_tags`，检查两列表是否为同一内存对象（`is`），输出（原列表为空则 `ORIG=NONE`）：
#   `ORIG=<orig_tags拼串或NONE> NEW=<new_tags拼串> SAME_OBJ=<True/False>`
#
# 样例输入：
# 12.5 0.8 10 3
# alpha beta
# py git
# ai
# 2 3 5
# pack=4 ship=6.5
#
# 样例输出：
# CALLS=2 LOG_RET=None HAS_DOC=True
# BUF1=alpha BUF2=beta
# STEP=13,19
# BILL qty=10 fee=10.50 total=110.50
# ORIG=py,git NEW=py,git,ai SAME_OBJ=False
# 说明：append_safe 因使用 None 哨兵使 BUF2 只含 beta 而不含 alpha；stepper(10,3) 首步得 13，再步进 times=2 得 13+3*2=19；
#       qtys=(2,3,5) 总量 10，10*12.5*0.8 + (4+6.5) = 110.50；with_tag_copy 未修改 orig_tags 且返回新对象。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 如果在 `append_safe` 中把默认值直接写成 `buf=[]`，第 2 行输出的 `BUF2` 会变成什么？原因是什么？
# 2. 如果 `log_call()` 内部不写 `global call_cnt`，而直接执行 `call_cnt += 1`，Python 会报什么错？为什么前面能读全局变量、一写反倒报错？
#
# 评测：10 组测试集中在 评测/题库/45.json（重点自测空标签行、空数量行、空附加费行、负数步长与多次默认调用隔离）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第45题”。
#
# 请在下面写你的代码：

# --------------------全局变量--------------------
call_cnt = 0
# --------------------处理输入--------------------
Unit_price, Discount, Start, Step = input().split()
unit_price, discount, start, step = float(Unit_price), float(Discount), int(Start), int(Step)
item1, item2 = input().split()
orig_tags = [x for x in input().split()]
new_tag = input().strip()
qtys = [int(x) for x in input().split()]
fee = {k: float(v) for k, v in (s.split('=') for s in input().split())}
# --------------------定义函数--------------------
def log_call():
    global call_cnt
    call_cnt += 1

def append_safe(item, buf=None):
    """使用 None 哨兵安全向列表追加元素，避免默认参数共享污染。"""
    if buf is None:
        buf = []
    buf.append(item)
    return buf

def make_stepper(start, step=1): # 我天，这个理解得到位啊
    cur = start
    def next_val(times = 1) :
        nonlocal cur
        cur = cur + step * times
        return cur
    return next_val

def calc_bill(unit_price, *qtys, discount=1.0, **fees):
    total_q = sum(qtys)
    fee_sum = sum(fees.values())
    final = total_q * unit_price * discount + fee_sum
    return total_q, fee_sum, final

def with_tag_copy(tags, extra_tag):
    new_tags = tags[:]
    new_tags.append(extra_tag)
    return new_tags

# --------------------第 1 行--------------------
log_call()
ret = log_call()
buf1 = append_safe(item1)
buf2 = append_safe(item2)
print(f"CALLS={call_cnt} LOG_RET={ret} HAS_DOC={bool(append_safe.__doc__)}")
# --------------------第 2 行--------------------
print(f"BUF1={",".join(buf1)} BUF2={",".join(buf2)}")
# --------------------第 3 行--------------------
step1 = make_stepper(start, step)
val1, val2 = step1(), step1(2)
print(f"STEP={val1},{val2}")
# --------------------第 4 行--------------------
total_q, fee_sum, final = calc_bill(unit_price, *qtys, discount = discount, **fee)
print(f"BILL qty={total_q} fee={fee_sum:.2f} total={final:.2f}")
# --------------------第 5 行--------------------
new_tags = with_tag_copy(orig_tags, new_tag)
print(f"ORIG={",".join(orig_tags) if orig_tags else "NONE"} NEW={",".join(new_tags)} SAME_OBJ={orig_tags is new_tags}")