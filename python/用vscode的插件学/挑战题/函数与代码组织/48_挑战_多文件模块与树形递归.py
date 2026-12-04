# 第 48 题：多文件模块化组织与不定深树形递归实战（第七部分挑战题）
# 所属部分：七、函数与代码组织；题型：挑战训练（收官压轴，真双文件工程结构 + 跨部分复合字典深层递归）。
# 参考：课程课件 `lec5-function.pdf`（模块/库/包区分、块内高内聚块间松耦合、`import` 别名与入口保护），
# 结合《Python从入门到精通》第 11 章（自定义模块与搜索路径）、《Python编程三剑客》8.6 节及第 44 题树形配置升维改编。
#
# 先学（挑战题减少具体解法提示，仅补充多文件模块化与入口保护机制）：
#
# 1. Python 模块（Module）、包（Package）与导入方式全对比：
#    - **概念区分**：一个 `.py` 文件就是一个**模块**；包含多个模块的文件夹构成**包**；一组成熟模块/包统称**库**。
#      “写出了几个函数”只是模块化的必要条件而非充分条件——真正把通用纯工具抽进独立 `.py` 模块文件、
#      主入口文件只管调配输入输出，才实现**块内紧耦合（高内聚）、块间松耦合**。
#    - **模块搜索路径顺序**：`import tree_cfg_lib` 时，Python 按 `sys.path` 顺序查找，**排在第一位的就是“当前主运行脚本所在的文件夹”**。
#      因此同目录（`挑战题/函数与代码组织/`）下的 `tree_cfg_lib.py` 可以直接被本文件导入。
#    - **4 种常见导入语法（在同目录有 `tree_cfg_lib.py` 时）**：
#      1) `import tree_cfg_lib`                 -> 调用时写 `tree_cfg_lib.set_nested(...)`
#      2) `import tree_cfg_lib as tlib`         -> 起模块别名，调用写 `tlib.analyze_tree(...)`
#      3) `from tree_cfg_lib import set_nested, merge_trees as merge_cfg` -> 导入特定函数并可起函数别名
#      4) ⚠️ **切忌滥用 `from mod import *`**：会把未知名字一股脑倒进当前文件，极易发生同名覆盖冲突。
#
# 2. 为什么工具模块里必须加 `if __name__ == "__main__":`？
#    - 记住：`import` 一个模块的本质，就是**从头到尾把那个 `.py` 文件执行一遍**并把里面定义好的函数收进内存！
#    - 如果 `tree_cfg_lib.py` 在顶层直接写了 `print("test...")` 或 `input()`，一旦本文件执行 `import tree_cfg_lib`，
#      那些自测代码就会当场乱打印甚至卡死评测！
#    - 加上 `if __name__ == "__main__":` 后：直接运行 `tree_cfg_lib.py` 时 `__name__` 为 `"__main__"`（执行自测）；
#      被本文件 `import` 时 `__name__` 变成 `"tree_cfg_lib"`（跳过自测，干净安全）。
#
# 3. 不定深树形结构的类型判断提示：
#    - 本题中嵌套字典深度不固定（可能 1 层也可能 6 层），每次递进只需用 `isinstance(val, dict)` 区分
#      “还要继续往里钻的子树”与“已到底的整数叶子”。
#
# 输入（分四段，勿打印输入提示）：
# 第 1 行：整数 `max_depth`（`1 <= max_depth <= 10`，表示允许展开的最大路径深度）。
# 第 2 段（若干行基准配置，以一个**空行**结束）：每行格式为 `<点分路径>=<整数>`（如 `core.net.port=8080`）。
# 第 3 段（若干行补丁配置，以一个**空行**结束）：格式同上，用于对基准配置执行深度合并。
# 最后 1 行：若干个空格分隔待查询的点分路径 `<q1> <q2> ...`（可能是空行，表示无查询）。
#
# 输出与约束（必须把树形操作全部实现在同目录配套模块 `tree_cfg_lib.py` 中，本主文件只负责导入调用、输入解析与结果输出；
#             须使用递归处理任意深度树，禁止用写死固定层数的嵌套循环，且在导入时不得触发 `tree_cfg_lib.py` 内的自测输出；
#             按 exact 严格匹配，限时 2 秒）：
# 1. 请先补全同目录工具模块 [tree_cfg_lib.py](tree_cfg_lib.py) 中的 5 个核心函数（保持参数表不变，均用递归处理任意深度）：
#    - **写入规则与类型冲突防线（`set_nested`）**：
#      沿路径把整数写入树形字典；若写到某个已是子字典的节点上（想把子树覆盖成整数），或路径中途撞上了一个已是整数的叶子
#      （无法继续向下建层），均判定为“写入冲突”，放弃本次修改并返回 `False`，**且不得因中途失败而在树中留下空子字典**。
#    - **深度合并与完全隔离（`merge_trees`）**：
#      返回全新合并树，**绝不修改原基准树和补丁树**；若同一个键在两边都是子字典则递归深入合并，否则由补丁侧覆盖（补丁中的整数可替换原整棵子树，反之亦然）。
#    - **递归统计（`analyze_tree`）**：返回 `(叶子总数, 最大深度, 全部叶子整数之和)`；根字典为空时返回 `(0, 0, 0)`。
#    - **深度保护与扁平化展开（`flatten_tree`）**：按每层键名升序收集全部 `<点分完整路径>=<整数>` 字符串列表；
#      若树中存在任何深度严格大于 `max_depth` 的叶子，返回 `None` 作为超限标记。
#    - **递归路径查询（`query_path`）**：命中整数叶子返回该整数，命中非空子树返回该子字典，路径不存在或中途穿透整数返回 `None`。
# 2. 本主文件必须同时练习使用模块别名导入或指定函数别名导入，调用上述工具函数完成以下 4 段输出：
#    - 第 1 行：累计基准与补丁构建时的冲突次数，并校验合并后原基准与原补丁均未被改动：
#      `BUILD BASE_CONFLICT=<c1> PATCH_CONFLICT=<c2> INTACT=<True/False>`
#    - 第 2 行：`STATS LEAVES=<叶子总数> MAX_DEPTH=<最大深度> SUM=<整数总和>`
#    - 第 3 行：空树输出 `FLAT=EMPTY`；超深度限制输出 `FLAT=DEPTH_EXCEEDED`；否则输出 `FLAT=<按路径逐层升序以逗号无空格拼接>`
#    - 第 4 段：无查询输出 1 行 `QUERY=NONE`；否则按查询输入顺序逐行输出：
#      * 命中整数叶子：`QUERY <路径>: VAL=<值>`
#      * 命中子字典：`QUERY <路径>: SUB_LEAVES=<该子树叶子数> SUM=<该子树整数和>`
#      * 未找到或冲突：`QUERY <路径>: NOT_FOUND`
#
# 样例输入：
# 4
# core.net.port=8080
# core.net.tls=1
# core.net.port.sub=9
# app.workers=4
#
# core.net.tls=2
# core.db.pool.max=16
# core.db.pool.min=2
#
# core.net core.db.pool.max app.workers core.missing
#
# 样例输出：
# BUILD BASE_CONFLICT=1 PATCH_CONFLICT=0 INTACT=True
# STATS LEAVES=5 MAX_DEPTH=4 SUM=8104
# FLAT=app.workers=4,core.db.pool.max=16,core.db.pool.min=2,core.net.port=8080,core.net.tls=2
# QUERY core.net: SUB_LEAVES=2 SUM=8082
# QUERY core.db.pool.max: VAL=16
# QUERY app.workers: VAL=4
# QUERY core.missing: NOT_FOUND
# 说明：core.net.port 已是整数，再插 core.net.port.sub 冲突计数+1；合并时 core.net 两边均是子字典故递归合并保留 port=8080 且 tls 被覆盖为 2；
#       最深路径 core.db.pool.max 深度为 4 未超限；查询 core.net 返回子字典，再调用统计得 2 个叶子与和 8082。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 如果在 `tree_cfg_lib.py` 最底部忘记写 `if __name__ == "__main__":`，直接裸露写 `print("SELF_TEST", ...)`，运行本文件时会发生什么？为什么？
# 2. 在 `set_nested` 写入 `"a.b.c"` 时，如果 `"a"` 本来不存在且中途发现 `"a.b"` 写入失败，为什么必须把刚刚新建的空 `"a"` 清掉（如果不清掉，`analyze_tree` 或 `FLAT` 会出什么问题）？
#
# 评测：12 组测试集中在 评测/题库/48.json（重点自测全空树、深度恰达上限 vs 超限、标量覆盖子树与子树覆盖标量、失败不留空字典与穿透整数查询）。
# 请同时完成 `tree_cfg_lib.py` 与本文件并保存后，按 Ctrl+Shift+B 评测，或告诉我“检查第48题”。
#
# 请在下面写你的代码：
import copy
import tree_cfg_lib as tlib
from tree_cfg_lib import merge_trees as merge_cfg

def main():
    max_depth = int(input())
    base = {}
    patch = {}
    base_conflict = 0
    patch_conflict = 0
    while True :
        cur = input().strip() # 老是忘了strip
        if not cur :
            break
        Pos, Val = cur.split('=')
        val = int(Val.strip())
        pos = [p.strip() for p in Pos.split('.')] # 构建list要用递推式
        base_conflict += 0 if tlib.set_nested(tree = base, parts = pos, value = val) else 1
    base_snapshot = copy.deepcopy(base)
    while True :
        cur = input().strip()
        if not cur :
            break
        Pos, Val = cur.split('=')
        val = int(Val.strip())
        pos = [p.strip() for p in Pos.split('.')]
        patch_conflict += 0 if tlib.set_nested(tree = patch, parts = pos, value = val) else 1
    patch_snapshot = copy.deepcopy(patch)
    merge = merge_cfg(base = base, patch = patch) # 这个专门import过了
    print(f"BUILD BASE_CONFLICT={base_conflict} PATCH_CONFLICT={patch_conflict} INTACT={base == base_snapshot and patch == patch_snapshot}")

    leaves, depth, leave_sum = tlib.analyze_tree(node = merge, depth = 1)
    print(f"STATS LEAVES={leaves} MAX_DEPTH={depth} SUM={leave_sum}")

    flatten_list = tlib.flatten_tree(node = merge, prefix = "", depth = 1, max_depth = max_depth)
    if not merge :
        print("FLAT=EMPTY")
    elif flatten_list is None :
        print("FLAT=DEPTH_EXCEEDED")
    else :
        print(f"FLAT={','.join(flatten_list)}")

    query = [x for x in input().split()]
    if query :
        for s in query :
            res = tlib.query_path(node = merge, parts = s.split('.'))
            if res is None :
                print(f"QUERY {s}: NOT_FOUND")
            elif isinstance(res, dict) :
                sub_leaves, _, sub_sum = tlib.analyze_tree(res)
                print(f"QUERY {s}: SUB_LEAVES={sub_leaves} SUM={sub_sum}")
            else :
                print(f"QUERY {s}: VAL={res}")
    else :
        print("QUERY=NONE")

if __name__ == "__main__":
    main()

# 思考1：如果 tree_cfg_lib.py 底部没有写 if __name__ == "__main__": 而直接写了 print("SELF_TEST", ...)，当本文件执行 import tree_cfg_lib 时会从头到尾执行一遍该模块，导致刚一导入就额外印出 SELF_TEST 破坏严格输出格式；加上入口保护后，被导入时 __name__ 是 "tree_cfg_lib" 而非 "__main__"，就会自动跳过自测代码。
# 思考2：如果在写入 "a.b.c" 中途失败却把刚刚新建的空字典 "a": {} 留在树里，它既算不上合法叶子也会成为空分支，导致后续合并、遍历判断（如 not merge）或树统计出现歧义和残留垃圾节点，所以必须在下层返回 False 时顺手清理掉空分支。