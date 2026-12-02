# 第 42 题：浅深拷贝内存隔离与字典函数分发表（第六部分基础题 4）
# 所属部分：六、元组、字典与集合；题型：基础训练。
# 参考：课程课件 `lec6-compound-data-types.pdf` / `compound-data-types.ipynb`（Dictionary values as functions, Calculator implemented with dict），
# 结合《python基础教程（第三版）》4.2.4 节 & 10.2.4 节（copy vs deepcopy）与《Python编程三剑客》4.7 节，自编题。
#
# 先学（本节重点：看清直接赋值 vs 浅拷贝 vs 深拷贝的内存边界，以及用字典存储函数/lambda 构建策略分发表）：
#
# 1. 赋值别名 vs 浅拷贝 vs 深拷贝（彻底看懂嵌套容器会不会串线！）：
#    假设原字典 orig = {'nums': [1, 2], 'tag': 1}（内层 'nums' 对应一个可变列表）：
#    - **直接赋值（起别名）**：alias = orig
#      * 不创建新字典，alias is orig 为 True；修改任何一层，orig 与 alias 同步改变。
#    - **浅拷贝**：shallow = orig.copy() -> dict（等价于 dict(orig) 或 copy.copy(orig)）
#      * 会创建**全新的外层字典**（shallow is orig 为 False）：增删改**顶层键值对**（如 shallow['tag'] = 99 或 shallow['score'] = 88）**不影响 orig**；
#      * ⚠️ **内层共享陷阱**：浅拷贝只复制顶层引用，shallow['nums'] 与 orig['nums'] 依然指向**同一个内部列表**！
#        执行 shallow['nums'].append(11) 后，**orig['nums'] 也会一起变成 [1, 2, 11]**！
#    - **深拷贝**：import copy; deep = copy.deepcopy(orig) -> dict
#      * 递归复制外层字典以及**内部全部层级的列表/子字典**，完全隔离；
#      * 无论改顶层键还是 deep['nums'].append(10)，orig 都纹丝不动！
#
# 2. 字典作“策略表 / 函数分发表”（课件 lec6 字典计算器核心）：
#    - 在 Python 中，自定义函数 def add(x, y)、内置函数 abs、匿名函数 lambda x, y: x - y 都是对象，
#      可以**不加圆括号**直接放进字典里当作值（value）：
#      ```python
#      def add(x, y):
#          return x + y
#
#      oper_dict = {
#          '+': add,                      # 存函数对象，切勿写成 add()！
#          '-': lambda x, y: x - y,       # 存匿名函数
#          'abs': abs,                    # 存内置函数
#      }
#      ```
#    - 两步安全调用流程：
#      1) 先查表取出函数对象：func = oper_dict.get(op) -> 函数对象或 None（不存在时得 None，不报 KeyError）；
#      2) 若 func 不为 None，用星号解包把数字列表 args 拆成位置参数传入调用：result = func(*args)；
#      3) 注意：若向双参函数传入 1 个或 3 个参数，会报 TypeError。
#
# 3. ⚠️ 容器直接打印 vs 字符串格式化说明：
#    - 直接打印列表 [1, 2, 11] 会输出带方括号和空格的 [1, 2, 11]（等价 f"{orig['nums']}"）；
#    - 字符串列表用 ",".join(sorted(orig.keys())) 拼接成无空格的键名串如 nums,tag。
#
# 输入（分两段，勿打印输入提示）：
# 第 1 行：三个空格分隔整数 a b extra。
# 第 2 行：两个空格分隔字段 new_key new_val（new_key 为非空无空格串且不为 "nums" 和 "tag"，new_val 为整数）。
# 第 3 行起（若干行前缀运算指令，最后以一个**空行**终止读入）：
#   每行格式为 "<操作符> <数字1> [<数字2>...]"（空格分隔），数字均为整数或浮点数。
#
# 输出与约束（第 2 段运算指令必须使用“字典函数分发表”实现分派，不得用长串 if/elif 硬编码各种运算符分支；按 exact 严格匹配，限时 2 秒）：
# 1. 第 1～3 行（赋值、浅拷贝与深拷贝对比实验）：
#    - 初始化 orig = {'nums': [a, b], 'tag': 1}，并同时分出 alias = orig、shallow（浅拷贝）、deep（深拷贝）；
#    - 按顺序仅执行下面两组修改：
#      ① 在 deep 上把顶层 'tag' 改为 99，并向 deep['nums'] 末尾追加 extra；
#      ② 在 shallow 上新增顶层键 new_key: new_val，并向 shallow['nums'] 末尾追加 extra + 1；
#    - 依次分 3 行输出 orig、shallow、deep 的当前状态（键列表按字典序升序逗号无空格拼接）：
#      第 1 行：orig nums=<orig['nums']> keys=<orig键串> tag=<orig['tag']> same_as_alias=<orig is alias>
#      第 2 行：shallow nums=<shallow['nums']> keys=<shallow键串> tag=<shallow['tag']>
#      第 3 行：deep nums=<deep['nums']> keys=<deep键串> tag=<deep['tag']>
# 2. 第 4 行起（字典函数分发表计算器）：
#    - 若空行前没有任何指令，仅额外输出 1 行：NO_CMD；
#    - 否则按输入顺序为每条指令输出 1 行计算结果（保留 2 位小数，如 8.00）：
#      * 支持 7 种指令：'+'（两数相加）、'-'（两数相减）、'*'（两数相乘）、'/'（两数相除，除数为 0 时输出 DIV_ZERO）、
#        'pow'（两数幂运算 x ** y）、'abs'（单数绝对值）、'avg'（1 个或多个数字的平均值 sum/len）；
#      * 若操作符不在支持列表中，输出 UNKNOWN_OP。
#
# 样例输入：
# 1 2 10
# score 88
# + 3 5
# / 10 0
# avg 2 4 6
# mod 7 3
#
#
# 样例输出：
# orig nums=[1, 2, 11] keys=nums,tag tag=1 same_as_alias=True
# shallow nums=[1, 2, 11] keys=nums,score,tag tag=1
# deep nums=[1, 2, 10] keys=nums,tag tag=99
# 8.00
# DIV_ZERO
# 4.00
# UNKNOWN_OP
# 说明：deep完全隔离只改了自己；shallow新增顶层score不影响orig，但修改共享的nums列表([1,2,11])同步改了orig['nums']；后面按字典分发表依次执行4条指令。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 为什么 `shallow` 新增的顶层键 `score` 没有出现在 `orig` 中，但 `shallow['nums'].append(...)` 却让 `orig['nums']` 同步变长了？如果一个字典只放整数值而不含任何可变子容器，`.copy()` 还需要换成 `deepcopy()` 吗？
# 2. 在构建分发表 `oper_dict` 时，为什么写 `'abs': abs` 而不能写成 `'abs': abs()`？如果不小心对 `+` 传入了 `3` 个数字并调用 `func(*args)`，会报什么错？
#
# 评测：10 组测试集中在 评测/题库/42.json（重点自测无指令输出 NO_CMD、除零输出 DIV_ZERO、未知命令 UNKNOWN_OP、avg 多参数与负小数 abs）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第42题”。
#
# 请在下面写你的代码：
import copy
def add(x, y) :
    return x + y
def minus(x, y) :
    return x - y
def times(x, y) :
    return x * y
def devide(x, y) :
    return "DIV_ZERO" if y == 0 else x / y
# def pow(x, y) :
#     return x ** y
# def abs(x) :
#     return abs(x)
def avg(*nums) :
    return sum(nums) / len(nums)
op_dict = {
    '+' : add,
    '-' : minus,
    '*' : times,
    '/' : devide,
    'pow' : pow,
    'abs' : abs,
    'avg' : avg,
}

A, B, Extra = input().split()
new_key, New_val = input().split()
a, b, extra = int(A), int(B), int(Extra)
new_val = int(New_val)

orig = {'nums': [a, b], 'tag': 1}
alias = orig
shallow = orig.copy()
deep = copy.deepcopy(orig)
deep['tag'] = 99
deep['nums'].append(extra)
shallow.update({new_key : new_val})
shallow['nums'].append(extra + 1)
print(f"orig nums={orig['nums']} keys={','.join(sorted(orig))} tag={orig['tag']} same_as_alias={orig is alias}")
print(f"shallow nums={shallow['nums']} keys={','.join(sorted(shallow))} tag={shallow['tag']}")
print(f"deep nums={deep['nums']} keys={','.join(sorted(deep))} tag={deep['tag']}")

cmd_cnt = 0
while True :
    line = input().strip()
    if not line :
        break
    cmd_cnt += 1
    cur_cmd = [x for x in line.split()]
    cur_operands = [float(x) for x in cur_cmd[1:]]
    func = op_dict.get(cur_cmd[0])
    if func is None:
        print("UNKNOWN_OP")
    else:
        result = func(*cur_operands)
        print(result if isinstance(result, str) else f"{result:.2f}")
if not cmd_cnt :
    print("NO_CMD")

# 思考1：`shallow = orig.copy()` 只复制了最外层字典本身，所以往 `shallow` 新增顶层键 `score` 不会影响 `orig`；但 `'nums'` 这个键的值指向的是一个可变列表，浅拷贝没有复制内层列表对象，因此 `shallow['nums'].append(...)` 会通过共享引用把 `orig['nums']` 同步改长。如果字典的值全都是 `int`/`str` 等不可变类型且没有任何嵌套可变容器，用 `.copy()` 就已经完全独立，不需要换成 `deepcopy()`。
# 思考2：字典分发表存的是“函数对象本身”（供后面拿到再传参数执行），写成 `'abs': abs()` 会立刻尝试无参调用 `abs()` 引发 `TypeError`；对只接收 2 个位置参数的 `+` 传入 3 个数字并写 `func(*args)` 解包调用时，会直接抛出 `TypeError: add() takes 2 positional arguments but 3 were given`。