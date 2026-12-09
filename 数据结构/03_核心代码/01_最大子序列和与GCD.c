/*
 * M1 题目 01（stdio 模式）：最大子序列和与 GCD / LCM
 * 对应课件：01-introduction.pptx（第 52–56 页）+ 02-recursion.pptx（第 34–36 页）
 *
 * 【任务说明】
 * 标准输入首先给出一个整数 op：
 * - 若 op == 1：
 *   紧接着输入整数 N（1 <= N <= 200000）和 N 个整数 A[0..N-1]。
 *   请用 O(N) 在线算法计算并输出最大子序列和（按课件约定：若全为负数，输出 0）。
 *   注意：单个元素可达 10^9，总和可能超过 32 位 int 范围，请使用 long long。
 *
 * - 若 op == 2：
 *   紧接着输入两个非负整数 a, b（0 <= a, b <= 10^12）。
 *   请输出一行两个整数：gcd(a, b) 与 lcm(a, b)（空格分隔）。
 *   约定：若 a == 0 或 b == 0，lcm 输出 0；注意防止乘法溢出。
 *
 * 【评测方式】
 * 在 VS Code 打开“数据结构/”目录后按 Ctrl+Shift+B；或命令行运行：
 *   judge.py --file 03_核心代码/01_最大子序列和与GCD.c
 */

#include <stdio.h>

long long max_subseq_sum(const long long a[], int n) {
    /* TODO: 实现 O(N) 在线最大子序列和算法（全负返回 0） */
    long long max_sum = 0, sum = 0;
    for (int i = 0; i < n; i++) {
        sum = (sum + a[i]) > 0 ? sum + a[i] : 0;
        max_sum = sum > max_sum ? sum : max_sum;
    }
    return max_sum;
}

long long gcd_ll(long long a, long long b) {
    /* TODO: 实现欧几里得 GCD */
    while (b > 0) {
        long long rem = a % b;
        a = b;
        b = rem;
    }
    return a;
}

long long lcm_ll(long long a, long long b) {
    /* TODO: 基于 gcd_ll 实现防溢出的 LCM（任一为 0 返回 0） */
    if (a == 0 || b == 0) return 0;
    long long gcd = gcd_ll(a, b);
    return (long long)a / gcd * b;
}

static long long buf[200005];

int main(void) {
    int op;
    if (scanf("%d", &op) != 1) {
        return 1;
    }
    if (op == 1) {
        int n;
        if (scanf("%d", &n) != 1) {
            return 1;
        }
        for (int i = 0; i < n; ++i) {
            if (scanf("%lld", &buf[i]) != 1) {
                return 1;
            }
        }
        printf("%lld\n", max_subseq_sum(buf, n));
    } else if (op == 2) {
        long long a, b;
        if (scanf("%lld %lld", &a, &b) != 2) {
            return 1;
        }
        printf("%lld %lld\n", gcd_ll(a, b), lcm_ll(a, b));
    }
    return 0;
}
