# 第 41 题：字典多方式构造与视图分组（第六部分基础题 3）
# 所属部分：六、元组、字典与集合；题型：基础训练。
# 参考：课程课件 `lec6-compound-data-types.pdf` / `compound-data-types.ipynb`（Mapping type: dict, keys/values/items），
# 结合《python基础教程（第三版）》4.2 节（fromkeys/setdefault/format_map）、《Python从入门到精通》6.1 节与《Python编程三剑客》5.1/6 章，自编题。
#
# 先学（本节重点：看清字典 7 种创建法、键的可哈希限制、get/setdefault/pop/update 区别、动态视图与打印形态）：
#
# 1. 字典创建、len() 与打印形态（返回 dict）：
#    - {} 或 dict() -> dict：创建空字典（直接 print 印出 {}）；
#    - len(d) -> int：返回字典中键值对（key: value）的个数；
#    - 字面量创建：d = {'Alice': 95, 'Bob': 80}（直接 print(d) 按插入顺序列出 {'Alice': 95, 'Bob': 80}）；
#    - 双序列拉链建字典：dict(zip(keys, values)) -> dict（按较短序列将相同位置配成键值对，后出现同名键会覆盖前值）；
#    - **字典复制的常见方法与别名陷阱**：
#      * 直接赋值 d2 = d 只是起别名（共用同一字典，不是拷贝！）；
#      * d2 = d.copy() -> dict（最常用字典方法，返回独立浅拷贝新字典）；
#      * d2 = dict(d) -> dict（构造函数浅拷贝，效果与 d.copy() 相同；还可顺手扩展 dict(d, school='CS')）；
#      * d2 = dict(name='BIT', year=1940) -> dict（关键字参数创建）。
#    - 批量同初值初始化：dict.fromkeys(keys) 或 dict.fromkeys(keys, 初始值) -> dict（仅位置参数；例：dict.fromkeys(['a', 'b'], 0) 得 {'a': 0, 'b': 0}）；
#      ⚠️ 共享大坑：不要写 dict.fromkeys(['a', 'b'], [])，否则所有键会共享**同一个**列表对象！
#    - 字典推导式：{k_expr: v_expr for ... if ...} -> dict（注意用花括号 {}，遍历键值对须写 for k, v in d.items()，如 {k: v for k, v in d.items() if v >= 80}）。
#
# 2. 键的可哈希限制与常见报错：
#    - 键必须唯一且不可变（可哈希）：int、float、str、全部由不可变元素组成的 tuple、frozenset 均可作键；
#    - ❌ 传 list、set、dict 或内部含 list 的元组作键会直接报 TypeError: unhashable type；
#    - ⚠️ 布尔与整数同键陷阱：Python 中 True == 1 且 False == 0，故 {1: 'int', True: 'bool'} 最终只有 1 个键 1（值被覆盖为 'bool'）；
#    - 值（value）没有任何限制，可以是数字、字符串、列表、字典或函数。
#
# 3. 增删改查方法全对比（⚠️ 分清哪些修改字典、哪些报错、哪些返回 None！）：
#    - 查询 3 剑客：
#      * d[k] -> 值：键不存在直接报 KeyError；
#      * d.get(k) 或 d.get(k, 默认值) -> 值或默认值（仅位置参数）：不存在时安全返回 None 或指定的第 2 参，**不往字典里写东西**；
#      * d.setdefault(k) 或 d.setdefault(k, 默认值) -> 值（仅位置参数）：键已存在则返回原值；**不存在则先写入 d[k] = 默认值 再返回该值**！
#        （分组收集神技：groups.setdefault(dept, []).append(name)，一行搞定初始化空列表并追加！）
#    - 修改与合并：
#      * d[k] = val：键存在则覆盖旧值，不存在则新增键值对；
#      * d.update(other) -> None：把另一个字典/二元序列/关键字参数**原地合并进 d**（同键覆盖），**返回 None**（别写 d = d.update(...)！）；
#      * d1 | d2 -> dict（Python 3.9+）：返回合并后的新字典（同键取右侧 d2 的值），不改原字典。
#    - 删除对比：
#      * d.pop(k) 或 d.pop(k, 默认值) -> 被删值或默认值（切勿写文档方括号 []）：删除键 k 并返回其值；无 k 时传了第 2 个参数则返回该默认值（如 tmp.pop(k, -1)），未传报 KeyError；
#      * d.popitem() -> tuple(k, v)：删除并按后进先出弹出末尾键值对元组（空字典报 KeyError）；
#      * del d[k]（无 k 报 KeyError）；d.clear() -> None（清空成 {}）；d.copy() -> dict（浅拷贝新字典）。
#
# 4. 成员判断、动态视图、字典排序（重点）与映射格式化：
#    - k in d -> bool / k not in d -> bool：**只检查键是否存在，不检查值**；
#    - list(d) -> list：返回全部键构成的列表；for k in d: 默认遍历键；
#    - d.keys() / d.values() / d.items()：分别返回**动态视图**（dict_keys / dict_values / dict_items），
#      * ⚠️ **为什么要套 list(...)？**：
#        ① 视图不是 list，不能写 d.keys()[0] 取下标或切片（报 TypeError）；
#        ② list 与 dict_keys 类型不同，用 == 比较 ['Alice', 'Bob'] == d.keys() 永远为 False！必须写成 list(d.keys()) == keys_before；
#        ③ 视图会随原字典增删改**实时同步更新**，想拍“修改前快照”必须先写 keys_before = list(d.keys())。
#    - **字典怎么排序？（字典没有 .sort()，全部用 sorted(...) 返回新列表 list！）**：
#      * ⚠️ 因为 sorted(...) 返回的是**普通列表 list**，所以可以直接紧跟下标 [0]/[-1] 或切片 [:k] 访问元素（也可连续多层取下标，如 sorted(cnt.items(), ...)[0][0] 先取第 0 项元组、再取该元组的第 0 个元素即键）；
#      * ① **仅按键名升序排**：sorted(d) -> list（只返回排好序的**键列表**，如 ['Alice', 'Bob']）；
#        配合取值遍历：",".join(f"{k}:{d[k]}" for k in sorted(d))；
#      * ② **按“值”或“(值, 键)”多关键字排**：对 d.items()（每项为 (key, value) 元组）排序：
#        items = sorted(d.items(), key=lambda x: (-x[1], x[0])) -> list[(key, value)]
#        - x 代表每个 (k, v) 元组，故 x[1] 是值（加负号降序）、x[0] 是键（升序，同分取字典序最小）；
#        - 第 1 名的键值可直接拆包取出：best_k, best_v = items[0]（若键本身是元组 (dept, name)，x[0] 会自动按元组字典序比大小！）。
#    - **join 叠加嵌套拼串（多级格式化常用）**：
#      只要内层表达式返回的是字符串 str，外层就可以直接对它们继续套用 .join(...)：
#      例：`" | ".join(f"{d}:{','.join(Groups[d])}" for d in groups)` —— 内层先把每组员工列表用 ',' 拼成单个字符串，外层再用 " | " 把各部门串起来。
#    - **f-string / str.format() / format_map() 的场景区别（全部返回 str）**：
#      * `f"{k}:{v}"`（f-string）：适合手边是散落变量，或在推导式/join 里逐项拼串（如 `f"{k}:{merged[k]}"`）；
#      * `tpl.format(a, b)`：适合手边按位置或关键字传参；
#      * `tpl.format_map(d)`：专门适合**手里已经有一个字典 d**，想直接按字典里的键名一次性填充整段模板，不用手写 `d['name'], d['score']`：
#        例：card = {'name': 'Alice', 'score': 95, 'count': 2}; `"{name}:{score} (total={count})".format_map(card)` -> `"Alice:95 (total=2)"`。
#    - **一维“部门:姓名”记录怎么拆包？**：
#      先 `input().split()` 按空格拆成多项，再遍历每项按 `':'` 切开并直接二元解包：
#      `for item in input().split(): dept, name = item.split(":")`（或列表推导式 `records = [item.split(":") for item in input().split()]`）。
#
# 输入（4 行，勿打印输入提示）：
# 第 1 行：若干空格分隔的员工英文名 keys_line（2～10 项，可能含重复名字）。
# 第 2 行：与第 1 行个数相等的空格分隔整数分数 vals_line（0 <= 分数 <= 100）。
# 第 3 行：三个空格分隔项 query_key bonus_key extra_val（query_key、bonus_key 为非空无空格姓名，extra_val 为 [0, 100] 整数）。
# 第 4 行：若干空格分隔的“部门:姓名”记录（至少 1 项，格式为 dept:name，如 dev:Alice qa:Bob）。
#
# 输出与约束（禁止使用集合 set 或定义自定义函数；按 exact 严格匹配，限时 2 秒）：
# 1. 第 1 行（拉链构造、键快照与合并视图）：将第 1、2 行配对构造字典 scores（若第 1 行有重复键则保留后出现的对应分数）；先保存 scores 修改前的键名列表快照 keys_before；再构造独立新字典 merged，把 (bonus_key: extra_val) 并入 merged（保持原 scores 不变）。
#    按按键名升序以 "k:v" 形式逗号无空格拼接输出 merged 内容，接着依次输出“原 scores 当前的键视图转成列表后是否等于 keys_before”和 merged 的键值对总数，三部分以 " | " 分隔。
# 2. 第 2 行（安全查值与安全弹出）：在原 scores 上安全查询 query_key 的分数（不存在输出 MISSING，不得向 scores 写入）；再基于 scores 副本安全删除并取出 query_key 的分数（不存在返回 -1，不得报错），空格分隔输出两项。
# 3. 第 3 行（筛选与映射格式化）：用字典推导式从 merged 选出分数 >= 80 的条目组成高分字典 high；若 high 为空输出 NONE，否则找出其中分数最高者（同分取姓名字典序较小者），组成只含 name、score、count（high 的条目总数）三个键的摘要字典，并用映射格式化输出 "<姓名>:<分数> (total=<个数>)"。
# 4. 第 4 行（分组收集）：解析第 4 行全部 dept:name，把同一部门员工名按输入出现顺序收集到对应列表中；按部门名升序、组内保持出现顺序以 "<部门>:<姓名1,姓名2>" 格式输出，各部门之间以 " | " 分隔。
# 5. 第 5 行（元组键统计与批量零初值统计）：以不可变二元组 (dept, name) 为键统计第 4 行各组合出现次数得到 pair_cnt，找出出现次数最多的 (dept, name)（同频取元组字典序最小者）；同时按部门升序用统一初值 0 初始化部门总人次字典并用记录累加各部门总出现次数，依次输出 pair_cnt 的键数、高频二元组与“各部门:总人次”升序逗号拼接串，三部分以 " | " 分隔。
#
# 样例输入：
# Alice Bob Carol
# 75 78 92
# Dave Alice 95
# dev:Alice qa:Bob dev:Carol dev:Alice
#
# 样例输出：
# Alice:95,Bob:78,Carol:92 | True | 3
# MISSING -1
# Alice:95 (total=2)
# dev:Alice,Carol,Alice | qa:Bob
# 3 | ('dev', 'Alice') | dev:3,qa:1
# 说明：scores原Alice为75，合并Alice:95后merged中Alice更新且scores不变故视图等于keys_before；Dave不在scores故MISSING与-1；high筛出Alice(95)与Carol(92)共2人，最高Alice:95；元组('dev','Alice')出现2次最多。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 如果第 4 步用 `groups = dict.fromkeys(['dev', 'qa'], [])` 批量初始化空列表，随后往 `groups['dev'].append('Alice')`，`groups['qa']` 会变成什么？怎么写才能彻底避免？
# 2. 如果把第 5 步计数表 `pair_cnt` 的键由元组 `(dept, name)` 改为列表 `[dept, name]` 会报什么错？另外 `{1: 'int', True: 'bool'}` 的长度为什么不是 2？
#
# 评测：10 组测试集中在 评测/题库/41.json（重点自测第1行重复键覆盖、high为空输出NONE、同分取最小姓名、query_key存在与不存在、高分total统计）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第41题”。
#
# 请在下面写你的代码：
names = [x for x in input().split()]
vals = [int(x) for x in input().split()]
scores = dict(zip(names, vals))
keys_before = list(scores.keys())
scores_copy = scores.copy() # 等会你把提到的两种复制方法都写清楚到上面
query_key, bonus_key, Extra_val = input().split()
extra_val = int(Extra_val)
bonus = {bonus_key : extra_val}
merged = scores | bonus
print(",".join(f"{k}:{merged[k]}" for k in sorted(merged)), '|', keys_before == list(scores.keys()), '|', len(merged)) # 对于format语法的使用范围和场景，你也没有讲全。要套上list的事情你也得说清楚

print(scores.get(query_key, "MISSING"), scores_copy.pop(query_key, -1))
# default那个问题赶紧改了

high = {names : vals for names, vals in merged.items() if vals >= 80}
high_sorted = sorted(high.items(), key = lambda x : (-x[1], x[0]))
if not high_sorted:
    print("NONE")
else:
    best_k, best_v = high_sorted[0]
    card = {"name": best_k, "score": best_v, "count": len(high_sorted)}
    print("{name}:{score} (total={count})".format_map(card))

# 这个第四行输入的输入方式应该如何解包？
records = [item.split(":") for item in input().split()]
Groups = {}
for dept, name in records :
    Groups.setdefault(dept, []).append(name)
groups = sorted(Groups)
print(" | ".join(f"{d}:{','.join(Groups[d])}" for d in groups))

cnt = {}
for dept, name in records :
    cnt[(dept, name)] = cnt.get((dept, name), 0) + 1
top_pair = sorted(cnt.items(), key=lambda x: (-x[1], x[0]))[0][0]

dept_cnt = dict.fromkeys(groups, 0)
for dept, _ in records :
    dept_cnt[dept] += 1
dept_str = ",".join(f"{d}:{dept_cnt[d]}" for d in groups)
print(f"{len(cnt)} | {top_pair} | {dept_str}")

# 思考1：如果写成 `groups = dict.fromkeys(['dev', 'qa'], [])`，两个键会共享**同一个**列表对象，往 `groups['dev']` 里 `append('Alice')` 时 `groups['qa']` 也会跟着变成 `['Alice']`；正确避坑做法是改用字典推导式 `{k: [] for k in ['dev', 'qa']}`（为每个键单独新建列表），或者在循环里写 `groups.setdefault(dept, []).append(name)`。
# 思考2：列表是可变且不可哈希的对象，把键从元组 `(dept, name)` 改为列表 `[dept, name]` 会直接报错 `TypeError: unhashable type: 'list'`；Python 中 `True == 1` 且哈希值相同，所以 `{1: 'int', True: 'bool'}` 里的 `True` 会被视作同一个键 `1` 并覆盖其值，最终长度只有 `1`。
#
# 技巧归纳（第 41 题实操两条）：
# 1. `join` 可以叠加嵌套使用：只要内层返回的是 `str`（如 `','.join(Groups[d])`），外层就可以继续对生成器直接调用 `" | ".join(...)` 做二级拼串，一行完成多级分隔输出。
# 2. `sorted(...)` 返回的是普通 `list`：因此排完序可直接用下标/切片取值（包括连续下标 `sorted(cnt.items(), ...)[0][0]`，先取第一项二元组再取键）。