// 6.006 Problem Set ps7, Problem 7-5 —— shorting-stocks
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
