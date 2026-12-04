"""第 48 题配套纯工具模块：任意深度树形配置递归工具库。

本模块仅提供树形配置的构建、深度合并、统计、扁平化展开与路径查询函数，
严格做到模块导入时不执行任何 input() 或顶层 print() 副作用。
"""

import copy


def set_nested(tree: dict, parts: list[str], value: int) -> bool:
    """递归按路径 parts 将整数 value 写入树形字典 tree；遇到标量/子字典类型冲突返回 False 且不残留空子字典。"""
    # 你的原思路：
    # 当parts空时，检查这个子字典是否是空的 -> 涉及能不能将字典的一部分作为参数继续传递
    #     如果子字典空，就将数值写进去，返回不冲突
    #     如果不空，就跳过不写，并返回冲突
    # 当parts不空，检查这个子字典是否是数字
    #     如果是，说明已经有东西了，跳过不写，返回冲突
    #     如果不是，将下一个list元素append进去设为默认为空或进入已有的部分，将字典的一部分、序列的一部分和参数传下去
    #
    # 修正说明：基线不是 len(parts) == 0，而是 len(parts) == 1（最后 1 个键名必须留在手里用来当 tree[key] 写入值！）；
    # 同时只把“已有子字典却想覆盖成整数”和“已有整数却想继续建下层”视为冲突。
    key = parts[0]
    if len(parts) == 1 :
        if key in tree and isinstance(tree[key], dict) :
            return False
        tree[key] = value
        return True

    if key not in tree :
        tree[key] = {}
    elif not isinstance(tree[key], dict) :
        return False

    ok = set_nested(tree[key], parts[1:], value)
    # 若下层写入冲突且当前层刚刚新建了空字典，必须删掉以免残留空子字典
    if not ok and isinstance(tree[key], dict) and not tree[key] :
        del tree[key]
    return ok


def merge_trees(base: dict, patch: dict) -> dict:
    """递归深度合并 base 与 patch 返回新字典（同键均为子字典时继续深入合并，否则由 patch 深拷贝覆盖），不得污染原字典。"""
    # 你的原思路（完全正确！）：
    # 用deepcopy复制一个base的副本用于操作，不动原本的字典
    # 对于当前要比较的节点，若两边同名键对应值都是子字典，就继续递归下去；否则以patch为基准深拷贝覆盖
    merged = copy.deepcopy(base)
    for k, v in patch.items() :
        if k in merged and isinstance(merged[k], dict) and isinstance(v, dict) :
            merged[k] = merge_trees(merged[k], v)
        else :
            merged[k] = copy.deepcopy(v)
    return merged


def analyze_tree(node: dict, depth: int = 1) -> tuple[int, int, int]:
    """递归统计树形字典，返回三元组 (叶子节点总数, 最大深度, 全部叶子整数值之和)；空字典返回 (0, 0, 0)。"""
    # 你的原思路（方向完全对！补全空根边界与最大深度取 max 而不是相加）：
    # 对于每一个传递下来的字典，若其对应数值，则计叶子+1、深度为当前 depth、数值加进总和
    # 若不是数值（是子字典），则对每一个子节点继续递归，叶子数与总和累加，最大深度取 max
    if not node :
        return 0, 0, 0
    total_leaves, max_d, total_sum = 0, 0, 0
    for val in node.values() :
        if isinstance(val, dict) :
            c, d, s = analyze_tree(val, depth + 1)
            total_leaves += c
            if d > max_d :
                max_d = d
            total_sum += s
        else :
            total_leaves += 1
            if depth > max_d :
                max_d = depth
            total_sum += val
    return total_leaves, max_d, total_sum


def flatten_tree(node: dict, prefix: str = "", depth: int = 1, max_depth: int = 8):
    """递归按字典序扁平化展开树形字典为 ['a.b=1', ...] 列表；若任一叶子深度超过 max_depth 则返回 None。"""
    if not node and depth == 1 :
        return []
    res = []
    for k in sorted(node) :
        full_key = f"{prefix}.{k}" if prefix else k
        val = node[k]
        if isinstance(val, dict) :
            sub = flatten_tree(val, full_key, depth + 1, max_depth)
            if sub is None :
                return None
            res.extend(sub)
        else :
            if depth > max_depth :
                return None
            res.append(f"{full_key}={val}")
    return res


def query_path(node: dict, parts: list[str]):
    """递归按路径 parts 查询节点；命中叶子返回 int，命中子树返回 dict，缺失或穿透标量返回 None。"""
    key = parts[0]
    if key not in node :
        return None
    val = node[key]
    if len(parts) == 1 :
        return val
    if not isinstance(val, dict) :
        return None
    return query_path(val, parts[1:])


if __name__ == "__main__":
    # 直接运行本工具文件时才执行自测；被 48 主程序 import 时绝不会运行下面代码！
    demo = {}
    set_nested(demo, ["a", "b"], 10)
    print("SELF_TEST", analyze_tree(demo))
