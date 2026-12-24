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

static int in_stack_prec(char op) {
    if (op == '(') return 20;
    if (op == '+' || op == '-') return 40;
    if (op == '*' || op == '/') return 60;
    return 0;
}

static int incoming_prec(char op) {
    if (op == '(') return 100;
    if (op == '+' || op == '-') return 30;
    if (op == '*' || op == '/') return 50;
    return 0;
}

/*
 * 将中缀 token 数组 infix[0..n-1] 转为后缀 token 数组 postfix（存入 out_len 个 token），
 * 并返回后缀表达式的 long long 计算结果。
 */
long long infix_to_postfix_and_eval(char infix[][32], int n, char postfix[][32], int *out_len) {
    /* 阶段 1：中缀转后缀 */
    char op_stk[MAX_TOKENS];
    int op_top = -1, k = 0;
    for (int i = 0; i < n; ++i) {
        char *tok = infix[i];
        if (tok[0] >= '0' && tok[0] <= '9') {
            strcpy(postfix[k++], tok);
        } else if (tok[0] == ')') {
            while (op_top >= 0 && op_stk[op_top] != '(') {
                postfix[k][0] = op_stk[op_top--];
                postfix[k][1] = '\0';
                k++;
            }
            if (op_top >= 0) op_top--; /* 丢弃 '(' */
        } else {
            char op = tok[0];
            while (op_top >= 0 && in_stack_prec(op_stk[op_top]) > incoming_prec(op)) {
                postfix[k][0] = op_stk[op_top--];
                postfix[k][1] = '\0';
                k++;
            }
            op_stk[++op_top] = op;
        }
    }
    while (op_top >= 0) {
        postfix[k][0] = op_stk[op_top--];
        postfix[k][1] = '\0';
        k++;
    }
    *out_len = k;

    /* 阶段 2：后缀求值（先弹右操作数 rhs，后弹左操作数 lhs） */
    long long val_stk[MAX_TOKENS];
    int val_top = -1;
    for (int i = 0; i < k; ++i) {
        char *tok = postfix[i];
        if (tok[0] >= '0' && tok[0] <= '9') {
            val_stk[++val_top] = strtoll(tok, NULL, 10);
        } else {
            long long rhs = val_stk[val_top--];
            long long lhs = val_stk[val_top--];
            long long res = 0;
            if (tok[0] == '+') res = lhs + rhs;
            else if (tok[0] == '-') res = lhs - rhs;
            else if (tok[0] == '*') res = lhs * rhs;
            else if (tok[0] == '/') res = lhs / rhs;
            val_stk[++val_top] = res;
        }
    }
    return val_top >= 0 ? val_stk[val_top] : 0;
}

typedef struct {
    int data[MAX_CAP];
    int cap;
    int front;
    int rear;
} CircularQueue;

void cq_init(CircularQueue *q, int cap) {
    // q->data = [0]; // 改：C 语言不能用 [0] 给数组赋值；循环队列靠 front == rear 判空，不必清零 data[]
    q->front = 0;
    q->rear = 0;
    q->cap = cap;
}

int cq_size(const CircularQueue *q) {
    return (q->cap + q->rear - q->front) % q->cap;
}

int cq_enqueue(CircularQueue *q, int x) {
    if (cq_size(q) == q->cap - 1) return 0;
    // q->data[q->rear++] = x; // 改：循环队列推进 rear 必须对 q->cap 取模回绕，否则越界
    q->data[q->rear] = x;
    q->rear = (q->rear + 1) % q->cap;
    return 1;
}

int cq_dequeue(CircularQueue *q, int *out) {
    // if (cq_size(q) == q->cap - 1) return 0; // 改：出队判空应是 front == rear（或 cq_size(q) == 0），不是判满
    if (q->front == q->rear) return 0;
    // out = q->data[--q->rear];               // 改：1) 写输出参数必须解引用 *out；2) 队列从 front 出队（--rear 是栈尾弹出）且须取模回绕
    *out = q->data[q->front];
    q->front = (q->front + 1) % q->cap;
    return 1;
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
