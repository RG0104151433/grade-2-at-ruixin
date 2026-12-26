#ifndef M3_BST_ADT_H
#define M3_BST_ADT_H

typedef struct BSTNode {
    int key;
    struct BSTNode *left;
    struct BSTNode *right;
} BSTNode;

BSTNode *bst_insert(BSTNode *root, int key);
BSTNode *bst_find(BSTNode *root, int key);
BSTNode *bst_delete(BSTNode *root, int key);
int is_valid_bst(const BSTNode *root);

#endif
