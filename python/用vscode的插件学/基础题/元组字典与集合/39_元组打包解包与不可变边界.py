# 第 39 题：元组打包解包与不可变边界（第六部分基础题 1）
# 所属部分：六、元组、字典与集合；题型：基础训练。
# 参考：课程课件 `lec6-compound-data-types.pdf` / `compound-data-types.ipynb`（sequence types: tuple, tuple vs list），
# 结合《python基础教程（第三版）》2.4 节与《Python从入门到精通》5.3 节（单元素逗号、生成器与元组推导式对比），自编题。
#
# 先学（本节重点：看清元组创建、星号解包、生成器与不可变性边界，所有函数/方法均标明返回类型与含义）：
#
# 1. 元组创建与“单元素逗号”铁律（返回 tuple）：
#    - () 或 tuple() -> tuple：创建空元组 ()；
#    - tuple(iterable) -> tuple：将字符串、列表、range 或生成器等可迭代对象转为元组（传单个整数如 tuple(5) 报 TypeError）。
#    - 逗号才是元组标记，圆括号可省略：t = 'a', 'b', 'c' -> ('a', 'b', 'c')；
#      ⚠️ 单元素元组末尾**必须加逗号**：(42) 的结果只是整数 42（int），而 (42,) 或 42, 才是长度为 1 的元组！
#      例：(last,) + (first,) -> (last, first)；若漏写逗号写成 (last) + (first,)，会直接报 TypeError: unsupported operand type(s) for +: 'int' and 'tuple'。
#    - ⚠️ “元组推导式”其实是生成器陷阱：
#      写 (x * 2 for x in range(4)) 得到的**不是 tuple**，而是一个**生成器对象** <generator object>（只能遍历消耗一次）；
#      必须外面包一层 tuple(...)，写成 tuple(x * 2 for x in range(4))，才会返回元组 (0, 2, 4, 6)！
#
# 2. 序列解包与星号 * 收集：
#    - 多变量解包与互换：a, b = 10, 20；a, b = b, a（本质先打包右值元组，再逐位解包赋值）；
#    - 星号收集解包：first, *mid, last = seq
#      * first 和 last 各自接收首、尾 1 个元素；
#      * 带星号的 mid **永远被收集为列表 list**（即使中间有 0 个元素也得 []，不会是元组！）；
#      * 若 seq 长度不足非星号变量个数（如只有 1 个元素却要拆 first, *mid, last），报 ValueError。
#
# 3. 元组常用操作、不可变性边界与 list 对比：
#    - t.count(x) -> int：统计 x 在元组 t 中出现的次数（找不到返回 0）；
#    - t.index(x, start=0, end=len(t)) -> int：返回 [start, end) 内首次出现 x 的正下标，**找不到报 ValueError**（检索前建议先用 x in t -> bool 判定）；
#    - 通用序列操作：支持正负下标、切片 t[::-1] -> tuple（返回新元组）、len(t)、min(t)、max(t)、+ 拼接、* 重复与逐位字典序比较（如 (1, 2) < (1, 3) 返回 True）。
#    - **不可变性边界**：不能直接改元素（t[0] = 99 报 TypeError: 'tuple' object does not support item assignment）；
#      但若元组内嵌套了列表等可变对象（如 box = ([1, 2], ('hi',))），可以通过 box[0].append(3) 或 box[0].extend(...) **就地修改内层列表内容**！
#    - 与 list 对比：tuple 不可增删改、没有 append/sort 等方法、内存占用 __sizeof__() 更小；只有**顶层和所有内嵌元素都不可变（可哈希）**的元组才能作字典键或集合元素（含列表的 box 不可作字典键）。
#
# 输入（3 行，勿打印输入提示）：
# 第 1 行：若干空格分隔的整数 nums（共 2～20 个整数）。
# 第 2 行：两个空格分隔项 word target（word 为非空字母/数字串，target 为长度为 1 的待查字符）。
# 第 3 行：三个空格分隔整数 n step x（1 <= n <= 15，1 <= step <= 10，x 为整数）。
#
# 输出与约束（禁止使用字典 dict、集合 set 或定义自定义函数；按 exact 严格匹配，限时 2 秒）：
# 1. 第 1 行（解包、单元素拼接与切片）：将 nums 转为整数元组 t_nums；用解包拆出首元素、中间段与末元素，构造“把末元素与首元素位置互换、中间部分顺序保持不变”的新元组 swapped_t，并计算中间部分全部元素之和 mid_sum（中间为空时和为 0），按 <swapped_t> | <mid_sum> 输出。
# 2. 第 2 行（内嵌可变对象与字典序比较）：构造两元素元组 box = ([首元素, 末元素], (word,))，在**保持 box 为原元组对象（不重新构建外层元组）**的前提下，把中间部分元素按原顺序追加进 box[0] 末尾；再判断 t_nums 在字典序上是否严格小于其逆序元组，按 <box> | <True/False> 输出。
# 3. 第 3 行（字符元组计数与安全定位）：将 word 转为单个字符组成的元组 chars，统计 target 在 chars 中出现的次数 cnt；若存在则获取其首次出现的下标，否则下标记为 -1（不可因找不到而报错），空格分隔输出 <cnt> <pos>。
# 4. 第 4 行（推导式生成元组与成员判定）：构造从 1 起步长为 step、共 n 项的整数序列（即 1, 1+step, ... 共 n 项），从中筛出“是偶数 **或** 严格大于 x”的元素生成最终元组 gen_t；再判断 x 是否在 gen_t 中，按 <gen_t> | <True/False> 输出。
#
# 样例输入：
# 10 20 30 40
# banana a
# 5 3 6
#
# 样例输出：
# (40, 20, 30, 10) | 50
# ([10, 40, 20, 30], ('banana',)) | True
# 3 1
# (4, 7, 10, 13) | False
# 说明：swapped_t 首尾10与40互换，中间20+30=50；box[0]原为[10,40]追加[20,30]，(10,20,30,40)<(40,30,20,10)为True；'a'在banana中出现3次且首下标为1；前5项1,4,7,10,13中偶数或>6有(4,7,10,13)，6不在其中故False。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 第 1 行如果把单元素构造写成 `(last) + tuple(mid)`（漏掉逗号）会报什么错？如果只写 `g = (k for k in range(5))` 而忘记外层 `tuple(...)`，连续两次用 `for` 遍历 `g` 第二次会得到什么？
# 2. 第 2 行中的 `box` 既然是不可变元组，为什么还能往 `box[0]` 里追加元素而 `box[0] = [1]` 却会报错？`box` 能否作为字典的键？
#
# 评测：10 组测试集中在 评测/题库/39.json（重点自测仅 2 个整数导致 mid 为空、单元素元组 (x,)、找不到字符返回 -1 与空推导式 ()）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第39题”。
#
# 请在下面写你的代码：
in_tup = tuple(int(i) for i in input().split())
first, *mid, last = in_tup
sum_mid = sum(mid)
swap = []
swap.append(last)
for n in mid :
    swap.append(n)
swap.append(first) # 这里应该有更简便的方法，例如可以在初始化swap时直接解决的办法（只是单独说生成倒转后的list）
swap_tuple = tuple(x for x in swap) # 我认为这里也应该有更简单的办法，且你没有讲清楚tuple元素直接print是什么形式
print(swap_tuple, '|', sum_mid)

target, ch = input().split()
box = ([first, last], (target, )) # 是这么初始化的对吧
for x in mid :
    box[0].append(x)
print(box, '|', "True" if in_tup < in_tup[::-1] else "False") # 确实不知道这里到底会这么输出

cnt = 0
pos = -1
target_tup = tuple(target)
for i in range(len(target_tup)) :
    if target_tup[i] == ch :
        cnt += 1
        pos = i if pos == -1 else pos
print(cnt, pos)

N, Step, X = input().split()
n, step, x = int(N), int(Step), int(X)
int_seq = [i * step + 1 for i in range(n)]
final_tup = tuple(i for i in int_seq if i % 2 ==0 or i > x) # 既有for又有if语句是否正确呢
print(final_tup, '|', "False" if final_tup.count(x) == 0 else "True")

# 思考1：如果写成 `(last) + tuple(mid)`（漏掉逗号），`(last)` 只是一个普通整数 `int`，Python 会报错 `TypeError: unsupported operand type(s) for +: 'int' and 'tuple'`；如果只写 `g = (k for k in range(5))` 而不加外层 `tuple(...)`，`g` 是一个只能消耗一次的生成器对象 `<generator object>`，第一次 `for` 遍历输出 `0 1 2 3 4` 后就会耗尽，第二次再遍历将什么也得不到（0 次循环）。
# 思考2：元组不可变指的是“元组每个位置所存的对象引用不能被重新赋值”（所以 `box[0] = [1]` 改指向会报 `TypeError`），但 `box[0]` 指向的是一个可变的列表对象，通过 `box[0].append(...)` 或 `extend(...)` 修改列表自身内容并不会改变 `box[0]` 的引用指向，所以允许操作；也正因为 `box` 内部嵌套了不可哈希的 `list`，`box` 不能作为字典的键（会报 `TypeError: unhashable type: 'list'`）。

# 问答补充（第 39 题所提疑问归纳，后续也将整理进第六部分学习资料）：
# 1. 更简便的 `swap` / `swap_tuple` 写法：不用建列表再 `for` 循环，可直接写纯元组拼接 `swap_tuple = (last,) + tuple(mid) + (first,)`，或者先写成 `tuple([last, *mid, first])`；另外 `tuple(swap)` 就能直接把列表转成元组，不必写成 `tuple(x for x in swap)`。
# 2. `print(元组)` 与嵌套容器的打印形式：`print(t)` 会按标准格式原样输出圆括号、`, ` 分隔及字符串的单引号——空元组印 `()`，单元素元组会自动带尾逗号如 `(2,)` / `('banana',)`，嵌套列表仍印方括号如 `([10, 40, 20, 30], ('banana',))`。
# 3. `box` 初始化与比较：`box = ([first, last], (target,))` 写法完全正确（后续追加也可写成 `box[0].extend(mid)`）；`in_tup < in_tup[::-1]` 与 `x in final_tup` 本身就是布尔表达式，直接 `print` 就会输出 `True` 或 `False`，不必手写 `"True" if ... else "False"`。
# 4. 推导式语序：`tuple(i for i in int_seq if i % 2 == 0 or i > x)` 既有 `for` 又有 `if` 完全正确——过滤条件的 `if` 写在 `for ... in ...` 后面；只有三元表达式 `a if cond else b` 做值映射时才写在 `for` 前面。