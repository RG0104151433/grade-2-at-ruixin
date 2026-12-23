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
