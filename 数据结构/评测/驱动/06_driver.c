#include "06_tree_adt.h"
#include <stdio.h>
#include <stdlib.h>

static BiNode *mk(int v, BiNode *l, BiNode *r) {
    BiNode *p = (BiNode *)malloc(sizeof(BiNode));
    if (!p) exit(2);
    p->data = v;
    p->left = l;
    p->right = r;
    return p;
}

static void free_tree(BiNode *t) {
    if (!t) return;
    free_tree(t->left);
    free_tree(t->right);
    free(t);
}

static void collect_post(const BiNode *t, int *arr, int *k) {
    if (!t) return;
    collect_post(t->left, arr, k);
    collect_post(t->right, arr, k);
    arr[(*k)++] = t->data;
}

static int eq_arr(const int *a, const int *b, int n) {
    for (int i = 0; i < n; ++i) {
        if (a[i] != b[i]) return 0;
    }
    return 1;
}

static int test_build(void) {
    if (build_from_pre_in(NULL, NULL, 0) != NULL) {
        printf("FAIL [build_empty]: expected NULL\n");
        return 1;
    }
    int pre[] = {1, 2, 4, 5, 6, 3, 7};
    int in[]  = {4, 2, 6, 5, 1, 3, 7};
    int exp_post[] = {4, 6, 5, 2, 7, 3, 1};
    BiNode *root = build_from_pre_in(pre, in, 7);
    int got_post[16], k = 0;
    collect_post(root, got_post, &k);
    if (k != 7 || !eq_arr(got_post, exp_post, 7)) {
        printf("FAIL [build_7]: post-order mismatch (got len=%d)\n", k);
        free_tree(root);
        return 1;
    }
    free_tree(root);

    int pre2[] = {10, 20, 30};
    int in2[]  = {30, 20, 10};
    int exp_post2[] = {30, 20, 10};
    BiNode *skew = build_from_pre_in(pre2, in2, 3);
    k = 0;
    collect_post(skew, got_post, &k);
    if (k != 3 || !eq_arr(got_post, exp_post2, 3) || skew->right != NULL) {
        printf("FAIL [build_left_skew]: structure mismatch\n");
        free_tree(skew);
        return 1;
    }
    free_tree(skew);
    return 0;
}

static int test_height(void) {
    if (tree_height(NULL) != -1) {
        printf("FAIL [height_empty]: slides convention height(NULL) must be -1, got %d\n", tree_height(NULL));
        return 1;
    }
    BiNode *leaf = mk(1, NULL, NULL);
    if (tree_height(leaf) != 0) {
        printf("FAIL [height_leaf]: slides convention height(leaf) must be 0, got %d\n", tree_height(leaf));
        free_tree(leaf);
        return 1;
    }
    free_tree(leaf);

    /* Tree of height 3: 1->(2->(4, 5->(6, NULL)), 3->(NULL, 7)) */
    BiNode *t = mk(1,
                   mk(2, mk(4, NULL, NULL), mk(5, mk(6, NULL, NULL), NULL)),
                   mk(3, NULL, mk(7, NULL, NULL)));
    int h = tree_height(t);
    free_tree(t);
    if (h != 3) {
        printf("FAIL [height_7]: expected 3 got %d\n", h);
        return 1;
    }
    return 0;
}

static int test_leaves(void) {
    if (count_leaves(NULL) != 0) {
        printf("FAIL [leaves_empty]: expected 0\n");
        return 1;
    }
    BiNode *one = mk(9, NULL, NULL);
    if (count_leaves(one) != 1) {
        printf("FAIL [leaves_single]: expected 1\n");
        free_tree(one);
        return 1;
    }
    free_tree(one);

    BiNode *t = mk(1,
                   mk(2, mk(4, NULL, NULL), mk(5, mk(6, NULL, NULL), NULL)),
                   mk(3, NULL, mk(7, NULL, NULL)));
    int c = count_leaves(t);
    free_tree(t);
    if (c != 3) {
        printf("FAIL [leaves_7]: expected 3 got %d\n", c);
        return 1;
    }
    return 0;
}

static int test_iter_inorder(void) {
    int out[32];
    if (iter_inorder(NULL, out) != 0) {
        printf("FAIL [iter_empty]: expected 0\n");
        return 1;
    }
    BiNode *t = mk(1,
                   mk(2, mk(4, NULL, NULL), mk(5, mk(6, NULL, NULL), NULL)),
                   mk(3, NULL, mk(7, NULL, NULL)));
    int exp[] = {4, 2, 6, 5, 1, 3, 7};
    int k = iter_inorder(t, out);
    free_tree(t);
    if (k != 7 || !eq_arr(out, exp, 7)) {
        printf("FAIL [iter_7]: in-order mismatch (got len=%d)\n", k);
        return 1;
    }
    return 0;
}

int main(void) {
    int which;
    if (scanf("%d", &which) != 1) return 1;
    int rc = 0;
    if (which == 1) rc = test_build();
    else if (which == 2) rc = test_height();
    else if (which == 3) rc = test_leaves();
    else rc = test_iter_inorder();
    if (rc == 0) printf("PASS\n");
    return 0;
}
