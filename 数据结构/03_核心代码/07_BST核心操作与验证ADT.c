/*
 * M3 题目 07（harness 模式）：二叉搜索树（BST）核心操作与全局合法性验证 ADT
 * 对应课件：041-tree.pptx（第 57–67 页）+ 本校十年期末高频算法设计
 *
 * 【结构体定义（与 07_bst_adt.h 一致，直接对照字段名使用）】
 * typedef struct BSTNode {
 *     int key;
 *     struct BSTNode *left;
 *     struct BSTNode *right;
 * } BSTNode;
 *
 * 【任务说明（只写核心函数，不要写 main()）】
 * 1. bst_insert(root, key)：
 *    将 key 插入 BST（若 key 已存在则忽略、不插入重复键）；用 malloc 创建新节点，返回更新后的根指针。
 *
 * 2. bst_find(root, key)：
 *    在 BST 中查找 key，找到返回对应节点指针，未找到或空树返回 NULL。
 *
 * 3. bst_delete(root, key)：
 *    从 BST 中删除 key 并 free 被删节点，返回更新后的根指针；若 key 不存在则树保持不变。
 *    （覆盖：叶子、度为 1、度为 2 用右子树最小值或左子树最大值顶替、删根节点、删空）
 *
 * 4. is_valid_bst(root)：
 *    判断以 root 为根的二叉树是否满足严格 BST 定义（左子树所有节点 < 根 < 右子树所有节点，
 *    不含重复键，且兼容 INT_MIN / INT_MAX 极值；空树返回 1）；合法返回 1，否则返回 0。
 *    提示：可用 long long 传开区间 (lo, hi) 辅助函数，避免只查父子漏掉跨层反例！
 *
 * 【评测方式】
 * 按 Ctrl+Shift+B 一键运行 ../评测/judge.py 联合驱动评测。
 */

#include "07_bst_adt.h"
#include <limits.h>
#include <stdlib.h>

BSTNode *bst_insert(BSTNode *root, int key) {
    /* TODO: 补全 BST 插入（重复键忽略） */
    return NULL;
}

BSTNode *bst_find(BSTNode *root, int key) {
    /* TODO: 补全 BST 查找（迭代或尾递归均可，未找到返回 NULL） */
    return NULL;
}

BSTNode *bst_delete(BSTNode *root, int key) {
    /* TODO: 补全 BST 删除（叶子 / 度1 / 度2） */
    return NULL;
}

int is_valid_bst(const BSTNode *root) {
    /* TODO: 全局验证严格 BST 不变量（空树返回 1，注意跨层反例与 INT 极值） */
    return 0;
}
