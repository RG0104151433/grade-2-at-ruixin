/*
 * M3 题目 06（harness 模式）：二叉树重建、高度/叶子统计与非递归中序遍历 ADT
 * 对应课件：041-tree.pptx（第 12、36、44–46 页）+ 本校十年期末高频考点
 *
 * 【结构体定义（与 06_tree_adt.h 一致，直接对照字段名使用）】
 * typedef struct BiNode {
 *     int data;
 *     struct BiNode *left;
 *     struct BiNode *right;
 * } BiNode;
 *
 * 【任务说明（只写核心函数，不要写 main()）】
 * 1. build_from_pre_in(pre, in, n)：
 *    根据不含重复值的先序序列 pre[0..n-1] 与中序序列 in[0..n-1] 递归重建唯一二叉树，
 *    用 malloc 创建节点并返回根节点指针；当 n <= 0 时返回 NULL。
 *
 * 2. tree_height(root)：
 *    严格按老师英文课件口径（041-tree.pptx p.12 / p.74）返回二叉树高度：
 *    空树 height(NULL) = -1，单节点叶子 height(leaf) = 0。
 *
 * 3. count_leaves(root)：
 *    返回二叉树中叶子节点（left == NULL && right == NULL）的总数；空树返回 0。
 *
 * 4. iter_inorder(root, out)：
 *    用显式指针栈实现非递归中序遍历（课件 p.44 goL 思路，节点数 <= 1000），
 *    依次将访问到的 data 写入 out[0..k-1] 并返回写入的节点个数 k；空树返回 0。
 *
 * 【评测方式】
 * 按 Ctrl+Shift+B 一键运行 ../评测/judge.py 联合驱动评测。
 */

#include "06_tree_adt.h"
#include <stdlib.h>

BiNode *build_from_pre_in(const int *pre, const int *in, int n) {
    /* TODO: 根据 pre[0..n-1] 与 in[0..n-1] 递归重建二叉树（n <= 0 返回 NULL） */
    return NULL;
}

int tree_height(const BiNode *root) {
    /* TODO: 后序递归求树高（空树返回 -1，叶子返回 0） */
    return -1;
}

int count_leaves(const BiNode *root) {
    /* TODO: 统计叶子节点数量（空树返回 0） */
    return 0;
}

int iter_inorder(const BiNode *root, int *out) {
    /* TODO: 显式指针栈非递归中序遍历，结果写入 out[] 并返回写入个数 */
    return 0;
}
