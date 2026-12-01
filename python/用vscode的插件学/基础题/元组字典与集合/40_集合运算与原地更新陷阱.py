# 第 40 题：集合运算与原地更新陷阱（第六部分基础题 2）
# 所属部分：六、元组、字典与集合；题型：基础训练。
# 参考：课程课件 `lec6-compound-data-types.pdf` / `compound-data-types.ipynb`（set operations, *_update returns None），
# 结合《python基础教程（第三版）》10.3.4 节（frozenset）与《Python从入门到精通》6.2 节，自编题。
#
# 先学（本节重点：看清 {} 与 set() 差异、集合运算符与方法区别、*_update 返回 None 及 frozenset 用法）：
#
# 1. 集合创建、{} vs set() 与核心特征（返回 set）：
#    - 集合是无序、元素互异（自动去重）的可变容器；不支持下标/切片（s[0] 报 TypeError），成员检测 x in s -> bool 速度极快；
#    - len(s) -> int：通用内置函数，返回集合 s 当前不重复元素的个数（对 str/list/tuple/set/frozenset/dict 均通用）；
#    - ⚠️ **空集合大坑**：{} 创建的是空字典 dict，创建空集合**必须写成 set()**！
#    - set(iterable) -> set：把字符串/列表/元组等可迭代对象去重转为集合（传入字典时仅收集字典的**键**）；
#    - 集合推导式：{expr for x in iterable if cond} -> set；
#    - 集合中的每个元素必须可哈希（int/float/str/不可变tuple/frozenset），放进 list/set/dict 会报 TypeError: unhashable type。
#
# 2. 数学运算（返回新集合 set，不改原集合）与关系判定（返回 bool）：
#    - 并集：A | B 或 A.union(*others) -> set（A 或 B 中全部元素）；
#    - 交集：A & B 或 A.intersection(*others) -> set（同时在 A 和 B 中的元素）；
#    - 差集：A - B 或 A.difference(*others) -> set（在 A 中但不在 B 中的元素）；
#    - 对称差：A ^ B 或 A.symmetric_difference(other) -> set（仅在 A 或仅在 B 中，不同时在两者）；
#    - ⚠️ **运算符 vs 方法的区别**：| & - ^ 两边**必须都是集合**（否则报 TypeError），而 .union() / .intersection() 等方法可接收**列表、元组、字符串等任意可迭代对象**。
#    - 关系判定（全部返回 bool）：
#      * 子集：A <= B 或 A.issubset(other)；真子集：A < B（A <= B 且 A != B）；
#      * 超集：A >= B 或 A.issuperset(other)；真超集：A > B；
#      * 无公共元素：A.isdisjoint(other) -> bool（交集为空时返回 True）。
#
# 3. 增删与原地更新陷阱（⚠️ 除 pop/copy 外全部返回 None！）：
#    - s.add(elem) -> None：加入 1 个元素；
#    - s.remove(elem) -> None vs s.discard(elem) -> None：存在时均删去；**不存在时 remove 报 KeyError，discard 静默不报错**；
#    - s.pop() -> elem：随机弹出并返回 1 个元素，**空集合调用报 KeyError**；
#    - s.clear() -> None（清空为 set()）；
#    - **独立副本 vs 直接赋值（重要）**：直接写 sc = sa 只是起别名，两者指向同一个集合，修改 sc 会连原集合 sa 一起改坏！需要独立修改而不影响原集合时，必须写成 sc = sa.copy() -> set（或 set(sa)）创建新集合副本。
#    - **四大原地更新方法（全部原地改原集合、返回 None，切勿写成 A = A.update(B)！）**：
#      * A.update(*others)（等价 |=，传入字典时只添加其键）
#      * A.intersection_update(*others)（等价 &=）
#      * A.difference_update(*others)（等价 -=）
#      * A.symmetric_difference_update(other)（等价 ^=）
#
# 4. 不可变集合 frozenset(iterable=()) -> frozenset：
#    - 与 set() 的核心区别：frozenset 构造好后内容锁死、不可增删修改（没有 add/remove/update/pop/clear 方法，调用会报 AttributeError），
#      但它保留全部只读运算与查询（|、&、-、^、in、len()、<=、issubset 等，数学运算返回新的 frozenset）；
#    - 构造与字符串拆字注意：
#      * frozenset() -> 空不可变集合（直接 print 会印成 frozenset()）；
#      * frozenset(sa) -> 把已有集合 sa 冻结成不可变副本（print 印成 frozenset({'a', 'b'})）；
#      * frozenset(text) -> 因字符串可迭代，直接传 text 会拆成去重字符集（如 "abca" 得 frozenset({'a', 'b', 'c'})）；若写成 frozenset([text]) 则变成只含整个单词的 1 元集合。
#    - 为什么第 5 步必须先转成 frozenset 再放进 group？
#      * 普通集合 set 是可变的（不可哈希），直接写 {sa, sb} 把集合放进另一个集合会立刻报 TypeError: unhashable type: 'set'；
#      * frozenset 不可变（可哈希），因此可以合法放进外层集合 group = {fa, fb, fc} 中，或作为字典的键；
#      * 放入外层集合 group 后同样遵守“元素互异自动去重”原则：内容完全相等的 frozenset（如双空行时的空 fa 和 fb）会自动合并成 1 个！
#      * 用 frozenset(sa | sb) in group 可以判断“sa 与 sb 的并集”是否恰好等于 fa、fb、fc 中的某一个（返回 bool）。
#
# 5. ⚠️ 集合的打印形态与有序格式化技巧：
#    - 直接 print(s) 的打印形态：非空集印成 {'a', 'b'}（随机顺序），空集合专门印成 set()（不会印 {}）；
#    - **sorted(s) -> list**：不修改原集合，返回排序后的新列表！只写 sorted(s) 不接返回值等于没起作用；
#    - 按“升序逗号拼接、空集输出 NONE”格式输出的标准写法：",".join(sorted(s)) if s else "NONE"。
#
# 输入（4 行，勿打印输入提示）：
# 第 1 行：若干空格分隔的标签字符串 tags_a（0～20 项，**可能为空行**或有重复）。
# 第 2 行：若干空格分隔的标签字符串 tags_b（0～20 项，**可能为空行**或有重复）。
# 第 3 行：两个空格分隔的非空无空格标签 add_tag drop_tag。
# 第 4 行：一个非空无空格字符串 text（长度 1～30）。
#
# 输出与约束（禁止使用字典 dict 或定义自定义函数；集合元素输出时按字典序升序用英文逗号 ',' 无空格拼接，空集输出 NONE；按 exact 严格匹配，限时 2 秒）：
# 1. 第 1 行（去重与四大集合运算）：将 tags_a、tags_b 各自去重构成集合 sa、sb；依次输出 sa 与 sb 的并集、交集、差集（sa 中有而 sb 中无）、对称差，4 项结果之间以 " | "（空格+竖线+空格）分隔。
# 2. 第 2 行（集合关系判定）：依次判定并输出 4 个布尔值（空格分隔）——sa 是否是 sb 的子集、sa 是否是 sb 的真子集、sa 是否是 sb 的超集、sa 与 sb 是否互不相交。
# 3. 第 3 行（独立副本原地更新与安全删改）：从 sa 复制一份独立副本 sc（保持 sa 不变），依次对 sc 原地执行：加入 add_tag、安全移除 drop_tag（不存在时不能报错）、再与 sb 原地求交更新；输出更新后的 sc 与未受影响的原 sa 元素个数，两者以 " | " 分隔。
# 4. 第 4 行（集合推导式筛选）：用集合推导式从 sa 与 sb 的并集中筛出“长度 >= 3 且包含小写字母 'a'”的元素组成新集合，按规则输出（空则 NONE）。
# 5. 第 5 行（frozenset 嵌套集合）：分别将 sa、sb 以及 text 的去重字符分别构造为不可变集合 fa、fb、fc，把 fa、fb、fc 三者放入同一个外层集合 group 中；输出 group 的元素个数与“sa|sb 的不可变集合是否在 group 中”，两者空格分隔。
#
# 样例输入：
# py math ds py
# math algo
# algo java
# abca
#
# 样例输出：
# algo,ds,math,py | math | ds,py | algo,ds,py
# False False False False
# algo,math | 3
# algo,math
# 3 False
# 说明：sa={'py','math','ds'}, sb={'math','algo'}；sc副本加algo安全删java再与sb交得{'algo','math'}而原sa仍3个；并集中长>=3且含'a'的是algo,math；fa,fb,fc各不相同故group共3项，(sa|sb)有4项不在group中。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 如果第 1 行读入空行时把空集合误写成 `sa = {}`，紧接着做 `sa | sb` 或 `sa.add('x')` 会发生什么错？如果不小心写成 `sc = sc.intersection_update(sb)` 后续打印 `sc` 会发生什么？
# 2. 为什么不能直接把可变集合 `sa`、`sb` 放进外层集合 `{sa, sb}`（会报什么错），而转换成 `frozenset` 后就能放进 `group` 并自动合并相等的子集合？
#
# 评测：10 组测试集中在 评测/题库/40.json（重点自测双空行、A 是 B 真子集、两集合完全相等导致 group 去重合并与 sa|sb 在 group 中、drop_tag 不存在）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第40题”。
#
# 请在下面写你的代码：
tags_a = [x for x in input().split()]
tags_b = [x for x in input().split()]
add_tag, drop_tag = input().split()
text = input().strip()

set_a = set(x for x in tags_a)
set_b = set(x for x in tags_b)
u, inter, diff, sym = set_a | set_b, set_a & set_b, set_a - set_b, set_a ^ set_b
print(
    ",".join(sorted(u)) if u else "NONE", "|",
    ",".join(sorted(inter)) if inter else "NONE", "|",
    ",".join(sorted(diff)) if diff else "NONE", "|",
    ",".join(sorted(sym)) if sym else "NONE",
)

print(set_a <= set_b, set_a < set_b, set_a >= set_b, set_a.isdisjoint(set_b))

set_c = set_a.copy()
set_c.add(add_tag)
set_c.discard(drop_tag)
set_c.intersection_update(set_b)
print(",".join(sorted(set_c)) if set_c else "NONE", '|', len(set_a))

set_select = {x for x in (set_a | set_b) if len(x) >= 3 and 'a' in x}
print(",".join(sorted(set_select)) if set_select else "NONE")

fa = frozenset(set_a)
fb = frozenset(set_b)
fc = frozenset(text)
group = {fa, fb, fc}
print(len(group), frozenset(set_a | set_b) in group)

# 思考1：若空行误写成 `sa = {}`，得到的是空字典 `dict`（不是集合），因此 `sa | sb` 会因类型不兼容报 `TypeError`、`sa.add('x')` 会报 `AttributeError`；若写成 `sc = sc.intersection_update(sb)`，因原地更新方法返回 `None`，`sc` 会变成 `None`，后续再对 `sc` 调用 `sorted(sc)` 或集合操作会立刻报 `TypeError`。
# 思考2：可变集合 `set` 是不可哈希类型，直接写 `{sa, sb}` 放进外层集合会报 `TypeError: unhashable type: 'set'`；转换成不可变集合 `frozenset` 后变为可哈希对象，既能放进 `group` 让相等的子集合自动去重合并，也能作为字典的键。

# 易错与问答补充（本次最小改动修复记录）：
# 1. `sorted(s)` 返回新列表而非原地修改集合，且题目要求按逗号拼接、空集输出 `NONE`，因此不能直接 `print(集合)`（直接 `print` 非空集印 `{...}`、空集印 `set()`），应写 `",".join(sorted(s)) if s else "NONE"`。
# 2. 安全删除应使用 `set_c.discard(drop_tag)` 而不是 `remove(drop_tag)`（元素不存在时 `remove` 会报 `KeyError`，`discard` 静默跳过）。
# 3. 第 4 步需从并集 `set_a | set_b`（而非交集 `&`）筛选；复制独立副本优先写 `set_a.copy()`，求元素个数通用 `len(set_a)`。