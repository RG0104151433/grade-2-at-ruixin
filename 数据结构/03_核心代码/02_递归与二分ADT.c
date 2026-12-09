/*
 * M1 题目 02（harness 模式）：递归二分查找与递归 GCD
 * 对应课件：02-recursion.pptx（第 12–16、34–35 页）
 *
 * 【任务说明（只写核心函数，不要写 main()）】
 * 1. binary_search_rec(a, low, high, target)：
 *    在升序数组 a[low..high]（闭区间）中递归查找 target。
 *    找到则返回下标（若存在多个相同值，返回任意合法下标即可）；
 *    未找到或区间为空（low > high）返回 -1。
 *    要求：使用递归实现，注意防止 mid 计算溢出与死循环边界。
 *
 * 2. gcd_rec(a, b)：
 *    用递归版欧几里得算法求非负整数 a, b 的最大公约数（不要求事先保证 a >= b）。
 *    约定：gcd_rec(0, x) == x，gcd_rec(x, 0) == x，gcd_rec(0, 0) == 0。
 *
 * 【评测方式】
 * 本文件由 ../评测/驱动/02_driver.c 联合编译并检验边界与不变量。
 * 按 Ctrl+Shift+B 一键评测。
 */

#include "02_search_rec.h"

int binary_search_rec(const int a[], int low, int high, int target) {
    /* TODO: 补全递归二分查找 */
    if (low > high) return -1;
    int mid = low + (high - low) / 2;
    if (a[mid] == target) return mid;
    else if (a[mid] > target) return binary_search_rec(a, low, mid - 1, target);
    else return binary_search_rec(a, mid + 1, high, target);
}

long long gcd_rec(long long a, long long b) {
    /* TODO: 补全递归欧几里得 GCD */
    if (a == 0 || b == 0) return a + b;
    long long rem = a % b;
    return gcd_rec(b, rem);
}
