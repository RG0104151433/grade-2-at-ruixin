# 第 47 题：递归思维、调用栈与经典分治（第七部分综合题 2）
# 所属部分：七、函数与代码组织；题型：综合训练（跨部分复习字符串切片、列表二分与函数 I/O 分离）。
# 参考：课程课件 `lec5-function.pdf`（递归定义、基线条件与递归链、默认深度 1000 / RecursionError、
# 字符串递归反转、科赫雪花阶数递减），结合《python基础教程（第三版）》6.6 节（递归幂与二分查找）与
# 往年真题 `23级 pretest.pdf` 第 9 题（Tower of Hanoi 汉诺塔），改编汇总题。
#
# 先学（本节重点：用具体调用过程看懂递归两要素、调用栈深度限制，以及 4 大经典递归模型）：
#
# 1. 递归的本质（从 C 语言函数调用栈看“自己调自己”）：
#    - 在 C 和 Python 里，函数每被调用一次，内存调用栈就会为这次调用新建一份独立的参数和局部变量格子。
#      只要每次传进去的参数都在**变小**，自己调自己就完全不会错乱。
#    - 写出正确递归永远只靠 **2 要素**：
#      1) **基线条件（Base Condition / 刹车条件）**：问题小到不用再拆、可以直接 `return` 结果的终点；
#      2) **递归链（Recursive Step / 缩规模推进一步）**：把问题变成“结构完全相同但规模严格变小的子问题”，
#         先拿更小参数的返回值，再在当前层拼出最终答案。
#    - **⚠️ 最大递归深度与 RecursionError**：
#      每次递归没返回前都占着一层栈帧。Python 默认最大递归深度上限是 **`1000`**
#      （可通过 `import sys; sys.getrecursionlimit()` 查看当前上限，返回 int）。
#      一旦忘记写基线条件或规模没有严格变小，冲破上限就会直接触发：
#      `RecursionError: maximum recursion depth exceeded`！
#
# 2. 四大经典递归模型逐一拆解（全靠参数与返回值推进，不依赖外部全局变量）：
#    - **模型 1：字符串递归反转与回文判定（课件原型）**
#      * 反转 `rev_str("abc")` 展开过程：
#          rev_str("abc") -> rev_str("bc") + "a"
#                         -> (rev_str("c") + "b") + "a"
#                         -> ("c" + "b") + "a" = "cba"
#        基线条件：`len(s) <= 1` 时直接返回 `s`（对回文 `is_pal(s)` 则是 `len(s) <= 1` 返回 `True`，
#        若首尾 `s[0] != s[-1]` 提前返回 `False`，否则继续查掐头去尾的 `is_pal(s[1:-1])`）。
#    - **模型 2：分治快速幂 `fast_pow(base, exp)`（对半砍指数！呼应教材 6.6.1 与科赫分形阶数递减）**
#      * ⚠️ 常见坑 1：如果写成 `base * fast_pow(base, exp - 1)`，算 `fast_pow(1, 1200)` 要递归 1200 层，直接爆 `RecursionError`！
#      * ⚠️ 常见坑 2：如果写成 `fast_pow(base, exp // 2) * fast_pow(base, exp // 2)`，同一层调了自己**两次**，依然很慢！
#      * ✅ 正确分治写法：**先把 `half = fast_pow(base, exp // 2)` 算一次存起来**，偶次幂返回 `half * half`，
#        奇次幂返回 `half * half * base`（基线：`exp == 0` 返回 `1`）。算 1200 次幂只需约 11 层递归！
#      * （科赫分形思路顺带理解：`koch(size, order)` 每把阶数 `order` 减 1，一条直线就拆成 4 段 `order - 1` 的小折线，直到 `order == 0` 画直线。）
#    - **模型 3：递归二分查找 `binary_search(nums, target, low, high)`（教材 6.6.2 经典案例）**
#      * 在有序升序列表 `nums` 中查找 `target` 的下标，**传左右闭区间下标 `low, high`**（不要切片拷贝新列表，否则下标会错位！）：
#        1) 基线 1：`low > high` 表示区间为空，返回 `-1`；
#        2) 取中点 `mid = (low + high) // 2`：若 `nums[mid] == target` 返回 `mid`；
#        3) 若 `target < nums[mid]` 只去左半 `[low, mid - 1]` 找，否则去右半 `[mid + 1, high]` 找。
#    - **模型 4：汉诺塔移动步骤 `hanoi_steps(n, src, aux, dst)`（23 级往年真题第 9 题）**
#      * 把 `n` 个盘子从起点柱 `src` 借助辅助柱 `aux` 移到终点柱 `dst`，要求大盘不能压小盘：
#        1) 基线条件：`n == 0` 时不需要移动，返回空列表 `[]`；
#        2) 先把上面 `n - 1` 个盘子从 `src` **借 `dst`** 移到 `aux`（注意谁是辅助、谁是终点互换了！）；
#        3) 把最底下的第 `n` 号大盘子直接从 `src` 移到 `dst`，生成 1 步字符串 `f"{src}->{dst}"`；
#        4) 最后把刚才停在 `aux` 上的 `n - 1` 个盘子**借 `src`** 移到 `dst`；
#        5) 把这三段列表拼在一起返回（`left + [当前步] + right`）。
#
# 输入（若干行指令，以一个**空行**终止读入；勿打印输入提示）：
# 每行按空格分隔，属于以下 4 种指令之一：
# - `PAL <word>`：`<word>` 为非空无空格字符串；
# - `POW <base> <exp>`：`base` 为整数，`exp >= 0`（可能高达 `1200` 以上）；
# - `BS <target> [x1 x2 ...]`：`target` 为整数，后面是 0 个或多个已按升序排好的整数；
# - `HANOI <n> <src> <aux> <dst>`：`0 <= n <= 5`，`src/aux/dst` 为单个柱名标记。
#
# 输出与约束（5 个核心递归函数内**严禁使用 `for` / `while` 循环、`[::-1]`、内置 `pow`、`**`、`bisect` 或列表 `.index()`**，
#             严禁在内部修改全局变量或调用 `input()`/`print()`，必须真正用递归求解；按 exact 严格匹配，限时 2 秒）：
# 【A. 五个纯递归函数接口要求】
# 1. `rev_str(s: str) -> str`：递归返回字符串 `s` 的反转结果。
# 2. `is_pal(s: str) -> bool`：递归判断字符串 `s` 是否回文（区分大小写）。
# 3. `fast_pow(base: int, exp: int) -> int`：利用对半拆指数的分治递归计算 `base` 的 `exp` 次幂（确保大指数不超深度上限）。
# 4. `binary_search(nums: list[int], target: int, low: int, high: int) -> int`：在闭区间内递归二分查找 `target`，命中返回下标，未命中返回 `-1`。
# 5. `hanoi_steps(n: int, src: str, aux: str, dst: str) -> list[str]`：递归生成将 `n` 个盘从 `src` 经 `aux` 移到 `dst` 的步骤列表，每步格式为 `<起点>-><终点>`。
#
# 【B. 主程序输出顺序】
# - 第 1 行：检查当前解释器默认最大递归深度是否达到 1000，输出：`LIMIT_AT_LEAST_1000=<True/False>`
# - 接下来按输入顺序为每条指令输出 1 行：
#   * `PAL` 指令：`REV=<反转串> PAL=<True/False>`
#   * `POW` 指令：`POW=<幂结果>`
#   * `BS` 指令：`IDX=<查得下标或-1>`
#   * `HANOI` 指令：若步数为 0 输出 `HANOI 0:`；否则输出 `HANOI <总步数>: <各步字符串用英文逗号无空格拼接>`
#
# 样例输入：
# PAL level
# POW 2 10
# BS 7 1 3 5 7 9
# HANOI 2 A B C
#
#
# 样例输出：
# LIMIT_AT_LEAST_1000=True
# REV=level PAL=True
# POW=1024
# IDX=3
# HANOI 3: A->B,A->C,B->C
# 说明：level 为回文；2 的 10 次幂为 1024；7 在 [1,3,5,7,9] 下标为 3；2 盘汉诺塔共 3 步 A->B, A->C, B->C。
#
# 末尾思考（请用 # 注释写两句，检查时审阅）：
# 1. 在 `fast_pow(base, exp)` 中，为什么必须先把 `exp // 2` 的递归结果存进局部变量再平方，而不能连续调用两次递归来相乘？测试里的 `POW 1 1200` 如果不拆半会发生什么？
# 2. 在 `hanoi_steps` 中，如果把 3 个参数柱名直接写成全局列表并在函数里不断 `.append()`，相比于“每次用参数和返回值组装新列表”，可能会多出什么维护风险？
#
# 评测：10 组测试集中在 评测/题库/47.json（重点自测回文单字符与大小写、exp=0/1200、空序列与负数二分查找、0/1/4 盘汉诺塔）。
# 保存后按 Ctrl+Shift+B 评测，或告诉我“检查第47题”。
#
# 请在下面写你的代码：
import sys

def rev_str(s: str) -> str:
    if len(s) <= 1 :
        return s
    return rev_str(s[1:]) + s[0]

def is_pal(s: str) -> bool:
    if len(s) == 1 :
        return True
    if len(s) == 2 :
        return s[0] == s[1]
    if s[0] != s[len(s) - 1] :
        return False
    return is_pal(s[1:len(s) - 1])

def fast_pow(base: int, exp: int) -> int:
    if exp == 0 :
        return 1
    if exp == 1 :
        return base
    if exp % 2 == 0 :
        half = fast_pow(base = base, exp = exp // 2)
        return half * half
    else :
        half = fast_pow(base = base, exp = exp // 2)
        return half * half * base

def binary_search(nums: list[int], target: int, low: int, high: int) -> int:
    if low > high :
        return -1
    mid = (low + high) // 2
    if nums[mid] == target :
        return mid
    if nums[mid] > target :
        return binary_search(nums = nums, target = target, low = low, high = mid - 1)
    if nums[mid] < target :
        return binary_search(nums = nums, target = target, low = mid + 1, high = high)

def hanoi_steps(n: int, src: str, aux: str, dst: str) -> list[str]:
    if n == 0 :
        return []
    # 1. 先把上面 n - 1 个盘子从 src 借助 dst 移到 aux（目标与辅助柱互换）
    left = hanoi_steps(n - 1, src, dst, aux)
    # 2. 把最底下的大盘子直接从 src 移到 dst
    mid = [f"{src}->{dst}"]
    # 3. 再把停在 aux 上的 n - 1 个盘子借助 src 移回目标柱 dst（起点与辅助柱互换）
    right = hanoi_steps(n - 1, aux, src, dst)
    return left + mid + right

def main():
    print(f"LIMIT_AT_LEAST_1000={sys.getrecursionlimit() >= 1000}")
    while True :
        line = input().split()
        if not line :
            break
        if line[0] =='PAL' :
            rev = rev_str(line[1])
            print(f"REV={rev} PAL={is_pal(line[1])}")
        elif line[0] == 'POW' :
            print(f"POW={fast_pow(base = int(line[1]), exp = int(line[2]))}")
        elif line[0] == 'BS' :
            print(f"IDX={binary_search(nums = [int(x) for x in line[2:]], target = int(line[1]), low = 0, high = len(line) - 3)}")
        elif line[0] == 'HANOI' :
            op = hanoi_steps(n = int(line[1]), src = line[2], aux = line[3], dst = line[4])
            if not op :
                print("HANOI 0:")
            else :
                print(f"HANOI {len(op)}: {','.join(op)}")

if __name__ == "__main__":
    main()

# 如果不先算，就相当于一次运算变成了两次，整体上将logn的时间复杂度变回了n
# 