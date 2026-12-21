/*
 * M2 题目 03（harness 模式）：链表核心操作 ADT（无头结点 · 按期末重要度全覆盖）
 * 对应课件：03-lists-stacks-queues (1).pptx（第 15–16、35、38 页）
 *
 * 【约定】
 * 采用课件中的“无头结点（head 直接指向首元节点，空表为 NULL）”约定，
 * 修改表头时通过函数返回值返回新的 head 指针。
 *
 * 【任务说明（只写核心函数，不要写 main()）】
 * 1. sorted_insert(head, val)：
 *    将 val 插入升序单链表 head 中（允许重复值），保持链表仍为升序；
 *    需用 malloc 创建新节点，返回插入后的链表头指针。
 *
 * 2. reverse_list(head)：
 *    原地逆置无头结点单链表 head 并返回新表头。
 *    硬性要求：必须原地翻转原有节点指针（禁止 malloc 新节点，O(1) 额外空间）。
 *
 * 3. merge_sorted_lists(l1, l2)：
 *    将两个升序单链表 l1 与 l2 合并为一个升序单链表并返回新头指针。
 *    硬性要求：必须原地复用 l1 和 l2 的原有节点并重连 next 指针，禁止 malloc 新节点。
 *
 * 4. has_cycle(head)：
 *    判断单链表 head 是否存在环（快慢指针，要求 O(1) 额外空间且不修改链表）。
 *    有环返回 1，无环返回 0。
 *
 * 【评测方式】
 * 按 Ctrl+Shift+B 一键运行 ../评测/judge.py 联合驱动检验指针复用与结构不变量。
 */

#include "03_list_adt.h"
#include <stdlib.h>

Node *sorted_insert(Node *head, int val) {
    /* TODO: 补全无头结点升序链表插入 */
    return NULL;
}

Node *reverse_list(Node *head) {
    /* TODO: 三指针原地逆置无头结点单链表（禁止 malloc 新节点） */
    return NULL;
}

Node *merge_sorted_lists(Node *l1, Node *l2) {
    /* TODO: 原地复用节点合并两个升序链表（禁止 malloc 新节点） */
    return NULL;
}

int has_cycle(const Node *head) {
    /* TODO: 快慢指针 O(1) 空间判环（有环返回 1，无环返回 0） */
    return 0;
}
