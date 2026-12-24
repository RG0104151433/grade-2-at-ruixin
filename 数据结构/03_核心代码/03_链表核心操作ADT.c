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
    Node* insert = (Node*)malloc(sizeof(Node));
    insert->data = val;
    insert->next = NULL;
    // Node* dummy = (Node*)malloc(sizeof(Node));  // 改：栈上建局部哑节点，避免每次调用泄漏 dummy 内存
    // dummy->next = head;
    // Node* ptr = dummy;
    Node dummy;
    dummy.next = head;
    Node* ptr = &dummy;
    while (ptr) {
        if (ptr->next && ptr->next->data <= val) ptr = ptr->next;
        else {
            if (!ptr->next) ptr->next = insert;
            else {
                insert->next = ptr->next;
                ptr->next = insert;
            }
            break; // 补：原代码缺 break，插入后继续循环会造出 insert->next = insert 自环 TLE
        }
    }
    // return NULL;  // 改：返回插入后的新表头
    return dummy.next;
}

Node *reverse_list(Node *head) {
    // if (head->next == NULL) return 0;  // 改：head==NULL 时 head->next 会崩，单节点也应返回 head；下方 prv=NULL 起步已自动覆盖
    // Node* prv = head;                  // 改：若 prv=head 且不置 head->next=NULL，翻转后会形成 2-环死循环
    // Node* cur = prv->next;
    Node* prv = NULL;
    Node* cur = head;
    // while (cur->next) {                // 改：while(cur->next) 会漏翻最后一个节点
    while (cur) {
        Node* nxt = cur->next;
        cur->next = prv;
        prv = cur;
        cur = nxt;
    }
    // return NULL;                       // 改：循环结束时 prv 指向新表头
    return prv;
}

Node *merge_sorted_lists(Node *l1, Node *l2) {
    if (!l1) return l2; // 补：空链表直接返回另一条，防止下方 l1->data/l2->data 崩溃
    if (!l2) return l1;
    if (l1->data > l2->data) {
        Node* tmp = l1;
        l1 = l2;
        l2 = tmp;
    }
    // Node* pos;                         // 改：pos 是未初始化野指针，直接 pos->next 会崩溃；须先建实体 dummy
    // pos->next = l1;
    Node dummy;
    dummy.next = l1;
    Node* pos = &dummy;
    // while (pos) {                      // 改：pos->next==NULL 时原循环死转，l2==NULL 时访问 l2->data 会崩
    //     if (pos->next) {
    while (pos->next && l2) {
        if (pos->next->data <= l2->data) pos = pos->next;
        else {
            Node* insert = l2;
            l2 = l2->next;
            insert->next = pos->next;
            pos->next = insert;
            pos = pos->next;
        }
    }
    // pos->next = l2;                    // 改：仅当 l2 还有剩余时才接尾，防止 l2 先空时把 l1 尾部截断
    if (l2) pos->next = l2;
    // return NULL;                       // 改：返回合并后的新表头
    return dummy.next;
}

int has_cycle(const Node *head) {
    /* TODO: 快慢指针 O(1) 空间判环（有环返回 1，无环返回 0） */
    const Node* fast = head;
    const Node* slow = head;
    while (fast && fast->next) {
        fast = fast->next->next;
        slow = slow->next;
        if (fast == slow) return 1;
    }
    return 0;
}
