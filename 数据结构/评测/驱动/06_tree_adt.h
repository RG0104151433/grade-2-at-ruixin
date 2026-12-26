#ifndef M3_TREE_ADT_H
#define M3_TREE_ADT_H

typedef struct BiNode {
    int data;
    struct BiNode *left;
    struct BiNode *right;
} BiNode;

BiNode *build_from_pre_in(const int *pre, const int *in, int n);
int tree_height(const BiNode *root);
int count_leaves(const BiNode *root);
int iter_inorder(const BiNode *root, int *out);

#endif
