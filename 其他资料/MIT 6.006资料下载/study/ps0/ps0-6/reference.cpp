// 参考实现（用于对拍，不是提交的答案）
// 单调递增判断 + 枚举起点，O(n^2)，最朴素但绝不含错。
#include <cstdio>
#include <vector>
int count_long_subarrays_ref(const int* A, int n) {
    if (n == 0) return 0;
    int best = 0, cnt = 0;
    for (int i = 0; i < n; ++i) {
        int j = i;
        while (j + 1 < n && A[j + 1] > A[j]) ++j;
        int len = j - i + 1;
        if (len > best) { best = len; cnt = 1; }
        else if (len == best) ++cnt;
    }
    return cnt;
}
int main() {
    int n;
    if (scanf("%d", &n) != 1) return 1;
    std::vector<int> A(n);
    for (int i = 0; i < n; ++i) scanf("%d", &A[i]);
    printf("%d\n", count_long_subarrays_ref(A.data(), n));
    return 0;
}