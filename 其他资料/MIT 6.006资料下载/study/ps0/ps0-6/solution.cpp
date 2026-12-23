// 6.006 Problem Set 0, Problem 0-6
// 题目：给定正整数数组 A（n > 0），返回"最长严格递增子数组"的数量。
//       子数组 = 连续的一段。长度需达到全局最大值才算计数。
// 例：A = (1,3,4,2,7,5,6,9,8) -> 2，因为最长长度为 3，有两段：(1,3,4) 与 (5,6,9)。
//
// 约束：仅用于自测。答案不超过 int 范围（n <= 10^5 时安全）。
//
// ===== 你只需实现下面这个函数 =====
int count_long_subarrays(const int* A, int n);
int count_long_subarrays(const int* A, int n) {
    if (n == 0) return 0;

    // 先求最长长度 L
    int L = 1, cur = 1;
    for (int i = 1; i < n; ++i) {
        cur = (A[i] > A[i - 1]) ? cur + 1 : 1;
        if (cur > L) L = cur;
    }

    // 再数长度为 L 的递增子数组个数
    int cnt = 0;
    for (int i = 0; i + L <= n; ++i) {
        int run = 1;
        for (int j = i + 1; j < i + L; ++j) {
            if (A[j] > A[j - 1]) ++run; else { run = 0; break; }
        }
        if (run == L) ++cnt;
    }
    return cnt;
}

// ===== 以下为评测脚手架，一般不用改 =====
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <climits>
int main() {
    int n;
    if (scanf("%d", &n) != 1) return 1;
    std::vector<int> A(n);
    for (int i = 0; i < n; ++i) scanf("%d", &A[i]);
    printf("%d\n", count_long_subarrays(A.data(), n));
    return 0;
}