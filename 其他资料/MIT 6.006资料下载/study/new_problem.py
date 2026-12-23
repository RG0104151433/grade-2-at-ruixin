#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把 solution.cpp / reference.cpp / judge.py 复制成一道新题的骨架。

用法：
    python new_problem.py ps1 1-4 doubly-linked-list

会创建 study/ps1/ps1-1-4-doubly-linked-list/ 并生成：
    solution.cpp   —— 填你的实现
    reference.cpp  —— 填朴素参考实现
    spec.md        —— 题面要点（从 PDF 摘出来贴这里）
"""
import os, sys, textwrap

TPL_SOLUTION = textwrap.dedent(r'''
// 6.006 Problem Set @@PS@@, Problem @@PID@@ —— @@TITLE@@
//
// 题目要点：
//   （从 PDF 复制过来，或自己概括）
//
// 输入约定（judge.py 靠这个喂数据）：
//   第一行 n，随后 n 个整数（按题目实际格式修改）
// 输出约定：
//   一个整数
//
// ===== 只需实现下面这个函数 =====
long long solve(const int* A, int n);

// ===== 以下为评测脚手架，一般不用改 =====
#include <cstdio>
#include <vector>
long long solve(const int* A, int n);

int main() {{
    int n;
    if (scanf("%d", &n) != 1) return 1;
    std::vector<int> A(n);
    for (int i = 0; i < n; ++i) scanf("%d", &A[i]);
    printf("%lld\n", solve(A.data(), n));
    return 0;
}}
''')

TPL_REFERENCE = textwrap.dedent(r'''
// 朴素参考实现（用于对拍，不是提交答案）
// 原则：宁可 O(n^3) 也不要出错。
#include <cstdio>
#include <vector>
long long solve_ref(const int* A, int n);

int main() {
    int n;
    if (scanf("%d", &n) != 1) return 1;
    std::vector<int> A(n);
    for (int i = 0; i < n; ++i) scanf("%d", &A[i]);
    printf("%lld\n", solve_ref(A.data(), n));
    return 0;
}
''')

TPL_SPEC = textwrap.dedent('''
# PS@@PS@@ Problem @@PID@@ — @@TITLE@@

## 题面
（从 `Week../ProblemSets/...pdf` 摘录，或直接贴链接）

## 输入 / 输出
（说明 judge.py 用的格式）

## 解题思路
（自己的推导，不要抄答案）

## 复杂度
- 时间：
- 空间：

## 对拍结果
贴 `python judge.py <本目录>` 的输出

## 参考答案对照
（可选）对完官方 solutions PDF 后记录分歧
''')


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    ps, pid, title = sys.argv[1], sys.argv[2], sys.argv[3]
    root = os.path.dirname(os.path.abspath(__file__))
    dirname = "-".join([ps, pid, title])
    d = os.path.join(root, ps, dirname)
    os.makedirs(d, exist_ok=True)
    for fn, tpl in [("solution.cpp", TPL_SOLUTION), ("reference.cpp", TPL_REFERENCE), ("spec.md", TPL_SPEC)]:
        p = os.path.join(d, fn)
        if os.path.exists(p):
            print(f"跳过（已存在）{p}")
            continue
        with open(p, "w", encoding="utf-8") as f:
            body = tpl.replace("@@PS@@", ps).replace("@@PID@@", pid).replace("@@TITLE@@", title)
            f.write(body.lstrip("\n"))
        print(f"已创建 {p}")


if __name__ == "__main__":
    main()