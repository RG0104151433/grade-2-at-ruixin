#include "02_search_rec.h"
#include <stdio.h>
#include <stdlib.h>

static int check_bsearch_case(void) {
    /* 1. 空区间与单元素 */
    int single[] = {42};
    if (binary_search_rec(single, 0, -1, 42) != -1) {
        printf("FAIL: empty range should return -1\n");
        return 1;
    }
    if (binary_search_rec(single, 0, 0, 42) != 0) {
        printf("FAIL: single hit\n");
        return 1;
    }
    if (binary_search_rec(single, 0, 0, 99) != -1) {
        printf("FAIL: single miss\n");
        return 1;
    }

    /* 2. 非 2 的幂长度（11 个元素）与首尾/中间缺失 */
    int arr11[] = {-10, -3, 0, 2, 5, 8, 12, 16, 23, 38, 56};
    for (int i = 0; i < 11; ++i) {
        int idx = binary_search_rec(arr11, 0, 10, arr11[i]);
        if (idx != i) {
            printf("FAIL: arr11[%d]=%d got idx=%d\n", i, arr11[i], idx);
            return 1;
        }
    }
    int misses[] = {-100, -4, 7, 20, 99};
    for (int i = 0; i < 5; ++i) {
        if (binary_search_rec(arr11, 0, 10, misses[i]) != -1) {
            printf("FAIL: miss target=%d\n", misses[i]);
            return 1;
        }
    }

    /* 3. 大规模数组测试（n = 100000） */
    int n = 100000;
    int *big = (int *)malloc((size_t)n * sizeof(int));
    if (!big) return 2;
    for (int i = 0; i < n; ++i) big[i] = i * 2;
    if (binary_search_rec(big, 0, n - 1, 0) != 0 ||
        binary_search_rec(big, 0, n - 1, (n - 1) * 2) != n - 1 ||
        binary_search_rec(big, 0, n - 1, 123456) != 61728 ||
        binary_search_rec(big, 0, n - 1, 123455) != -1) {
        printf("FAIL: large array boundary\n");
        free(big);
        return 1;
    }
    free(big);
    return 0;
}

static int check_gcd_case(void) {
    if (gcd_rec(0, 0) != 0 || gcd_rec(0, 17) != 17 || gcd_rec(17, 0) != 17) {
        printf("FAIL: zero edge in gcd_rec\n");
        return 1;
    }
    if (gcd_rec(48, 18) != 6 || gcd_rec(18, 48) != 6) {
        printf("FAIL: basic gcd_rec(48, 18)\n");
        return 1;
    }
    if (gcd_rec(1000000007LL, 998244353LL) != 1) {
        printf("FAIL: coprime primes\n");
        return 1;
    }
    if (gcd_rec(1000000000000LL, 250000000000LL) != 250000000000LL) {
        printf("FAIL: large long long gcd\n");
        return 1;
    }
    return 0;
}

int main(void) {
    int which;
    if (scanf("%d", &which) != 1) return 1;
    int rc = (which == 1) ? check_bsearch_case() : check_gcd_case();
    if (rc == 0) {
        printf("PASS\n");
    }
    return 0;
}
