#include "03_list_adt.h"
#include <stdio.h>
#include <stdlib.h>

static Node *make_node(int v) {
    Node *p = (Node *)malloc(sizeof(Node));
    if (!p) exit(2);
    p->data = v;
    p->next = NULL;
    return p;
}

static void free_list(Node *head) {
    while (head) {
        Node *nxt = head->next;
        free(head);
        head = nxt;
    }
}

static int verify_array(const Node *head, const int *exp, int n, const char *tag) {
    int i = 0;
    const Node *p = head;
    while (p != NULL && i < n) {
        if (p->data != exp[i]) {
            printf("FAIL [%s]: index %d expected %d got %d\n", tag, i, exp[i], p->data);
            return 0;
        }
        p = p->next;
        ++i;
    }
    if (p != NULL || i != n) {
        printf("FAIL [%s]: length mismatch (expected %d)\n", tag, n);
        return 0;
    }
    return 1;
}

static int test_sorted_insert(void) {
    Node *h = NULL;
    int seq[] = {20, 10, 30, 20, 5, 40};
    for (int i = 0; i < 6; ++i) {
        h = sorted_insert(h, seq[i]);
    }
    int exp[] = {5, 10, 20, 20, 30, 40};
    int ok = verify_array(h, exp, 6, "sorted_insert");
    free_list(h);
    return ok ? 0 : 1;
}

static int ptr_in_set(const Node *p, Node *const *pool, int total, int *used) {
    for (int i = 0; i < total; ++i) {
        if (pool[i] == p && !used[i]) {
            used[i] = 1;
            return 1;
        }
    }
    return 0;
}

static int run_merge_sub(const int *a, int na, const int *b, int nb, const int *exp, const char *tag) {
    Node *l1 = NULL, *t1 = NULL;
    Node *l2 = NULL, *t2 = NULL;
    Node *pool[32];
    int used[32] = {0};
    int total = 0;

    for (int i = 0; i < na; ++i) {
        Node *nd = make_node(a[i]);
        pool[total++] = nd;
        if (!l1) l1 = t1 = nd;
        else { t1->next = nd; t1 = nd; }
    }
    for (int i = 0; i < nb; ++i) {
        Node *nd = make_node(b[i]);
        pool[total++] = nd;
        if (!l2) l2 = t2 = nd;
        else { t2->next = nd; t2 = nd; }
    }

    Node *merged = merge_sorted_lists(l1, l2);
    if (!verify_array(merged, exp, total, tag)) {
        return 0;
    }
    for (Node *p = merged; p != NULL; p = p->next) {
        if (!ptr_in_set(p, pool, total, used)) {
            printf("FAIL [%s]: merge must reuse original nodes without malloc\n", tag);
            return 0;
        }
    }
    free_list(merged);
    return 1;
}

static int test_reverse(void) {
    if (reverse_list(NULL) != NULL) {
        printf("FAIL [reverse_empty]: expected NULL\n");
        return 1;
    }
    Node *single = make_node(42);
    Node *rs = reverse_list(single);
    if (rs != single || rs->next != NULL || rs->data != 42) {
        printf("FAIL [reverse_single]: pointer or next invalid\n");
        free(single);
        return 1;
    }
    free(rs);

    int vals[] = {10, 20, 30, 40, 50};
    int exp[] = {50, 40, 30, 20, 10};
    Node *pool[5];
    int used[5] = {0};
    for (int i = 0; i < 5; ++i) pool[i] = make_node(vals[i]);
    for (int i = 0; i < 4; ++i) pool[i]->next = pool[i + 1];

    Node *rev = reverse_list(pool[0]);
    if (!verify_array(rev, exp, 5, "reverse_5")) {
        return 1;
    }
    for (Node *p = rev; p != NULL; p = p->next) {
        if (!ptr_in_set(p, pool, 5, used)) {
            printf("FAIL [reverse_5]: must reuse original nodes without malloc\n");
            return 1;
        }
    }
    free_list(rev);
    return 0;
}

static int test_merge(void) {
    int a1[] = {1, 4, 7};
    int b1[] = {2, 3, 4, 9};
    int e1[] = {1, 2, 3, 4, 4, 7, 9};
    if (!run_merge_sub(a1, 3, b1, 4, e1, "interleaved")) return 1;
    if (!run_merge_sub(NULL, 0, b1, 4, b1, "left_empty")) return 1;
    if (!run_merge_sub(a1, 3, NULL, 0, a1, "right_empty")) return 1;
    if (!run_merge_sub(NULL, 0, NULL, 0, NULL, "both_empty")) return 1;
    return 0;
}

static int test_cycle(void) {
    if (has_cycle(NULL) != 0) {
        printf("FAIL: empty list should have no cycle\n");
        return 1;
    }
    Node *s = make_node(1);
    if (has_cycle(s) != 0) {
        printf("FAIL: single node without cycle\n");
        free(s);
        return 1;
    }
    s->next = s;
    if (has_cycle(s) != 1) {
        printf("FAIL: single node self-cycle\n");
        free(s);
        return 1;
    }
    free(s);

    Node *nodes[5];
    for (int i = 0; i < 5; ++i) nodes[i] = make_node(i);
    for (int i = 0; i < 4; ++i) nodes[i]->next = nodes[i + 1];
    if (has_cycle(nodes[0]) != 0) {
        printf("FAIL: 5-node acyclic list\n");
        for (int i = 0; i < 5; ++i) free(nodes[i]);
        return 1;
    }
    nodes[4]->next = nodes[2];
    if (has_cycle(nodes[0]) != 1) {
        printf("FAIL: 5-node list with mid cycle\n");
        for (int i = 0; i < 5; ++i) free(nodes[i]);
        return 1;
    }
    if (nodes[4]->next != nodes[2]) {
        printf("FAIL: has_cycle must not mutate list\n");
        for (int i = 0; i < 5; ++i) free(nodes[i]);
        return 1;
    }
    for (int i = 0; i < 5; ++i) free(nodes[i]);
    return 0;
}

int main(void) {
    int which;
    if (scanf("%d", &which) != 1) return 1;
    int rc = 0;
    if (which == 1) rc = test_sorted_insert();
    else if (which == 2) rc = test_reverse();
    else if (which == 3) rc = test_merge();
    else rc = test_cycle();
    if (rc == 0) printf("PASS\n");
    return 0;
}
