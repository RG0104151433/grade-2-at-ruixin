#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
6.006 解题判题器（stress / differential testing）

用法：
    python judge.py <题目目录>            # 跑固定用例 + 随机对拍
    python judge.py <题目目录> --quick    # 只跑固定用例（秒级）

工作原理（不依赖题目自带的测试数据）：
    1. 编译 solution.cpp 和 reference.cpp
    2. 跑一组手写固定用例（边界、对拍最容易漏的情况）
    3. 随机生成 N 组输入，同一份输入分别喂给两个程序，比对输出
    4. 额外统计运行时间，暴露复杂度不达标（超时）的情况
"""
import os, random, subprocess, sys, time

GXX = os.environ.get("CXX", "g++")
STD = "-std=c++17"
FLAGS = [STD, "-O2", "-Wall", "-Wextra"]

HERE = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(HERE, ".build")


def build(src: str) -> str:
    os.makedirs(BIN, exist_ok=True)
    exe = os.path.join(BIN, os.path.splitext(os.path.basename(src))[0] + ".exe")
    cmd = [GXX] + FLAGS + [src, "-o", exe]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"[编译失败] {src}\n{r.stderr}")
        sys.exit(1)
    warn = [l for l in r.stderr.splitlines() if "warning" in l.lower()]
    for w in warn:
        print("  [警告]", w.strip())
    return exe


def run(exe: str, stdin: str, timeout=5.0):
    t0 = time.perf_counter()
    try:
        p = subprocess.run([exe], input=stdin, capture_output=True,
                           text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, timeout, "超时"
    dt = time.perf_counter() - t0
    if p.returncode != 0:
        return None, dt, f"崩溃(退出码 {p.returncode})"
    return p.stdout.strip(), dt, None


# ---- 随机输入生成器：按需扩展，每个函数返回 (stdin, 说明) ----
def gen(problem: str):
    n = random.randint(1, 12)
    if problem == "ps0-6":
        # 正整数（题目要求 n > 0 positive integers），小值域以制造大量相等段
        a = [random.randint(1, 6) for _ in range(n)]
        return f"{n}\n{' '.join(map(str, a))}\n", f"n={n} A={a}"
    raise ValueError(problem)


# ---- 固定用例：专挑对拍容易漏的边界 ----
FIXED = {
    "ps0-6": [
        (1, "1\n5\n", "单元素"),
        (2, "2\n1 2\n", "整个递增"),
        (3, "2\n2 1\n", "整个递减"),
        (4, "3\n1 1 1\n", "全相等 -> 长度均为1, 共3个"),
        (5, "9\n1 3 4 2 7 5 6 9 8\n", "题面原例 -> 2"),
        (6, "6\n1 2 1 2 1 2\n", "锯齿, 最长长度2"),
        (7, "5\n5 4 3 2 1\n", "递减"),
        (8, "7\n1 2 3 4 5 6 7\n", "全递增 -> 1"),
    ],
}


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    pdir = sys.argv[1]
    quick = "--quick" in sys.argv
    prob = os.path.basename(pdir.rstrip("/\\"))

    sol = build(os.path.join(pdir, "solution.cpp"))
    ref = build(os.path.join(pdir, "reference.cpp"))

    print(f"=== 判题 {prob} ===")
    fails = 0

    # 1. 固定用例
    print("[1] 固定用例")
    for _, stdin, desc in FIXED.get(prob, []):
        got, dt, err = run(sol, stdin)
        exp, _, _ = run(ref, stdin)
        if err or got != exp:
            print(f"  FAIL {desc}\n    输入={stdin.strip()!r}\n    你的输出={got} 标准={exp} {err or ''}")
            fails += 1
        else:
            print(f"  PASS {desc}  ({dt*1000:.1f}ms)")

    # 2. 随机对拍
    if not quick:
        N = 400
        print(f"[2] 随机对拍 {N} 组")
        worst_sol = worst_ref = 0.0
        for i in range(N):
            stdin, desc = gen(prob)
            gs, ts, es = run(sol, stdin)
            gr, tr, _ = run(ref, stdin)
            worst_sol = max(worst_sol, ts)
            worst_ref = max(worst_ref, tr)
            if es:
                print(f"  FAIL#{i} {es}\n    输入={stdin.strip()!r}")
                fails += 1
                if fails > 5:
                    print("  ...错误过多，停止")
                    return1()
                continue
            if gs != gr:
                print(f"  MISMATCH#{i}\n    输入={stdin.strip()!r}\n    你的输出={gs} 参考输出={gr}")
                fails += 1
                if fails > 5:
                    print("  ...错误过多，停止")
                    return1()
        if fails == 0:
            print(f"  全部一致。你的程序最慢 {worst_sol*1000:.1f}ms，参考 {worst_ref*1000:.1f}ms")

    print(f"=== {'通过' if fails == 0 else f'失败 {fails} 项'} ===")
    sys.exit(1 if fails else 0)


def return1():
    sys.exit(1)


if __name__ == "__main__":
    main()