#include "07_bst_adt.h"
#include <stdio.h>
#include <stdlib.h>

static BSTNode *mk(int k, BSTNode *l, BSTNode *r) {
    BSTNode *p = (BSTNode *)malloc(sizeof(BSTNode));
    if (!p) exit(2);
    p->key = k;
    p->left = l;
    p->right = r;
    return p;
}

static void free_bst(BSTNode *t) {
    if (!t) return;
    free_bst(t->left);
    free_bst(t->right);
    free(t);
}

static void collect_in(const BSTNode *t, int *arr, int *k) {
    if (!t) return;
    collect_in(t->left, arr, k);
    arr[(*k)++] = t->key;
    collect_in(t->right, arr, k);
}

static int check_inorder(const BSTNode *t, const int *exp, int n, const char *tag) {
    int got[64], k = 0;
    collect_in(t, got, &k);
    if (k != n) {
        printf("FAIL [%s]: expected size %d got %d\n", tag, n, k);
        return 0;
    }
    for (int i = 0; i < n; ++i) {
        if (got[i] != exp[i]) {
            printf("FAIL [%s]: idx %d expected %d got %d\n", tag, i, exp[i], got[i]);
            return 0;
        }
    }
    return 1;
}

static int test_insert_find(void) {
    BSTNode *root = NULL;
    int seq[] = {40, 20, 60, 10, 30, 50, 70, 55, 65, 30, 60};
    for (int i = 0; i < 11; ++i) {
        root = bst_insert(root, seq[i]);
    }
    int exp[] = {10, 20, 30, 40, 50, 55, 60, 65, 70};
    if (!check_inorder(root, exp, 9, "insert_dup")) {
        free_bst(root);
        return 1;
    }
    if (!bst_find(root, 55) || bst_find(root, 55)->key != 55) {
        printf("FAIL [find_55]: should find 55\n");
        free_bst(root);
        return 1;
    }
    if (bst_find(root, 99) != NULL || bst_find(NULL, 10) != NULL) {
        printf("FAIL [find_missing]: should return NULL\n");
        free_bst(root);
        return 1;
    }
    free_bst(root);
    return 0;
}

static int test_delete(void) {
    BSTNode *root = NULL;
    int seq[] = {40, 20, 60, 10, 30, 50, 70, 55, 65};
    for (int i = 0; i < 9; ++i) root = bst_insert(root, seq[i]);

    /* 1. Delete missing key */
    root = bst_delete(root, 999);
    int e0[] = {10, 20, 30, 40, 50, 55, 60, 65, 70};
    if (!check_inorder(root, e0, 9, "del_missing")) { free_bst(root); return 1; }

    /* 2. Delete leaf (10) */
    root = bst_delete(root, 10);
    int e1[] = {20, 30, 40, 50, 55, 60, 65, 70};
    if (!check_inorder(root, e1, 8, "del_leaf")) { free_bst(root); return 1; }

    /* 3. Delete degree-1 node (50, has right child 55) */
    root = bst_delete(root, 50);
    int e2[] = {20, 30, 40, 55, 60, 65, 70};
    if (!check_inorder(root, e2, 7, "del_deg1")) { free_bst(root); return 1; }

    /* 4. Delete degree-2 node (60) and root (40) */
    root = bst_delete(root, 60);
    root = bst_delete(root, 40);
    int e3[] = {20, 30, 55, 65, 70};
    if (!check_inorder(root, e3, 5, "del_deg2_and_root")) { free_bst(root); return 1; }

    /* 5. Delete remaining down to empty */
    for (int i = 0; i < 5; ++i) root = bst_delete(root, e3[i]);
    if (root != NULL) {
        printf("FAIL [del_all]: expected NULL after deleting all keys\n");
        free_bst(root);
        return 1;
    }
    return 0;
}

static int test_valid_bst(void) {
    if (is_valid_bst(NULL) != 1) {
        printf("FAIL [valid_empty]: empty tree must be valid BST (1)\n");
        return 1;
    }
    /* Classic trap: 12 is in left subtree of 10! Local check fails, global check catches it */
    BSTNode *trap = mk(10, mk(5, mk(2, NULL, NULL), mk(12, NULL, NULL)), mk(15, NULL, NULL));
    if (is_valid_bst(trap) != 0) {
        printf("FAIL [valid_global_trap]: tree with 12 in left subtree of 10 is NOT a BST\n");
        free_bst(trap);
        return 1;
    }
    free_bst(trap);

    /* Duplicate key trap: BST keys must be strictly distinct */
    BSTNode *dup = mk(10, mk(10, NULL, NULL), NULL);
    if (is_valid_bst(dup) != 0) {
        printf("FAIL [valid_dup]: duplicate keys violate strict BST definition\n");
        free_bst(dup);
        return 1;
    }
    free_bst(dup);

    /* Valid BST including extreme int values */
    BSTNode *ok = mk(0, mk(-2147483647 - 1, NULL, NULL), mk(2147483647, NULL, NULL));
    if (is_valid_bst(ok) != 1) {
        printf("FAIL [valid_int_limits]: valid BST with INT_MIN/INT_MAX returned 0\n");
        free_bst(ok);
        return 1;
    }
    free_bst(ok);
    return 0;
}

int main(void) {
    int which;
    if (scanf("%d", &which) != 1) return 1;
    int rc = 0;
    if (which == 1) rc = test_insert_find();
    else if (which == 2) rc = test_delete();
    else rc = test_valid_bst();
    if (rc == 0) printf("PASS\n");
    return 0;
}
