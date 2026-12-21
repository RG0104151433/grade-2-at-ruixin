#ifndef M2_LIST_ADT_H
#define M2_LIST_ADT_H

typedef struct Node {
    int data;
    struct Node *next;
} Node;

Node *sorted_insert(Node *head, int val);
Node *reverse_list(Node *head);
Node *merge_sorted_lists(Node *l1, Node *l2);
int has_cycle(const Node *head);

#endif
