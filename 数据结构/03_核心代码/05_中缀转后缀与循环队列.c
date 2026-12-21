/*
 * M2 题目 05（stdio 模式）：中缀转后缀求值与循环数组队列
 * 对应课件：03-lists-stacks-queues (1).pptx（第 71–75、88–91 页）+ 校内高频考题
 *
 * 【任务说明】
 * 标准输入首先给出整数 op：
 * - 若 op == 1（中缀转后缀 + 后缀求值）：
 *   第 2 行给出一个以空格分隔的中缀表达式（含非负整数与 + - * / ( )，token 数 <= 200）。
 *   请输出两行：
 *   - 第 1 行：转换后的后缀表达式（各 token 以单个空格分隔）；
 *   - 第 2 行：按整数运算（C 语言 `/` 向零整除）求得的最终整数值（使用 long long）。
 *   约定：输入表达式合法且除数不为 0。
 *
 * - 若 op == 2（循环数组队列 · 校内“留 1 空位”经典口径）：
 *   接着输入数组总容量 K（2 <= K <= 1000，最多存 K - 1 个元素）和操作数 M（1 <= M <= 10000），
 *   随后有 M 条操作：
 *   - ENQ x : 若队满 (rear + 1) % K == front，输出 FULL；否则将整数 x 入队（不输出）
 *   - DEQ   : 若队空 rear == front，输出 EMPTY；否则出队并输出队头整数
 *   - SIZE  : 输出当前队内元素个数 (K + rear - front) % K
 *
 * 【评测方式】
 * 在 VS Code 打开“数据结构/”目录后按 Ctrl+Shift+B 一键评测。
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_TOKENS 256
#define MAX_CAP 1005

/*
 * 将中缀 token 数组 infix[0..n-1] 转为后缀 token 数组 postfix（存入 out_len 个 token），
 * 并返回后缀表达式的 long long 计算结果。
 */
long long infix_to_postfix_and_eval(char infix[][32], int n, char postfix[][32], int *out_len) {
    /* TODO: 1) 按 In-stack / Incoming 优先级将 infix 转为 postfix；
             2) 用操作数栈对 postfix 求值并返回结果（注意减法与除法的左右操作数顺序）。 */
    *out_len = 0;
    return 0;
}

typedef struct {
    int data[MAX_CAP];
    int cap;
    int front;
    int rear;
} CircularQueue;

void cq_init(CircularQueue *q, int cap) {
    /* TODO: 初始化循环队列（front = rear = 0，cap = cap） */
}

int cq_size(const CircularQueue *q) {
    /* TODO: 返回 (q->cap + q->rear - q->front) % q->cap */
    return 0;
}

int cq_enqueue(CircularQueue *q, int x) {
    /* TODO: 若满返回 0；否则入队并返回 1 */
    return 0;
}

int cq_dequeue(CircularQueue *q, int *out) {
    /* TODO: 若空返回 0；否则出队写入 *out 并返回 1 */
    return 0;
}

int main(void) {
    int op;
    if (scanf("%d", &op) != 1) return 1;
    if (op == 1) {
        static char infix[MAX_TOKENS][32];
        static char postfix[MAX_TOKENS][32];
        int n = 0;
        while (n < MAX_TOKENS && scanf("%31s", infix[n]) == 1) {
            ++n;
        }
        int out_len = 0;
        long long ans = infix_to_postfix_and_eval(infix, n, postfix, &out_len);
        for (int i = 0; i < out_len; ++i) {
            if (i > 0) putchar(' ');
            fputs(postfix[i], stdout);
        }
        putchar('\n');
        printf("%lld\n", ans);
    } else if (op == 2) {
        int k, m;
        if (scanf("%d %d", &k, &m) != 2) return 1;
        CircularQueue q;
        cq_init(&q, k);
        char cmd[16];
        for (int i = 0; i < m; ++i) {
            if (scanf("%15s", cmd) != 1) return 1;
            if (strcmp(cmd, "ENQ") == 0) {
                int x;
                if (scanf("%d", &x) != 1) return 1;
                if (!cq_enqueue(&q, x)) printf("FULL\n");
            } else if (strcmp(cmd, "DEQ") == 0) {
                int v;
                if (cq_dequeue(&q, &v)) printf("%d\n", v);
                else printf("EMPTY\n");
            } else if (strcmp(cmd, "SIZE") == 0) {
                printf("%d\n", cq_size(&q));
            }
        }
    }
    return 0;
}
