/*
 * M2 题目 04（stdio 模式）：括号匹配与双栈实现队列
 * 对应课件：03-lists-stacks-queues (1).pptx（第 69–70、95–96 页）
 *
 * 【任务说明】
 * 标准输入首先给出一个整数 op：
 * - 若 op == 1（括号匹配 Bracket Matching）：
 *   第 2 行给出一个字符串（长度 0 <= len <= 100000，可能包含空白或普通字符）。
 *   请忽略非括号字符，仅判断其中的圆括号 ()、方括号 []、花括号 {} 是否完全匹配：
 *   匹配输出 YES，否则输出 NO。
 *   约定：空串或不含任何括号的字符串输出 YES。
 *
 * - 若 op == 2（双栈模拟队列 Two Stacks to Queue）：
 *   接着输入整数 M（1 <= M <= 100000），随后有 M 条操作：
 *   - ENQ x : 将整数 x 放入队尾（int 范围）
 *   - DEQ   : 若队非空，弹出并输出队头整数；若队空输出 EMPTY
 *   - FRONT : 若队非空，输出队头整数（不弹出）；若队空输出 EMPTY
 *   硬性要求：用两个栈 s_in / s_out 实现，保证均摊 O(1)（M=100000 时不可超时）。
 *
 * 【评测方式】
 * 在 VS Code 打开“数据结构/”目录后按 Ctrl+Shift+B 一键评测。
 */

#include <stdio.h>
#include <string.h>

#define MAXN 100005

int is_balanced(const char *s) {
    /* TODO: 用字符栈判断 () [] {} 是否匹配，匹配返回 1，否则返回 0 */
    return 0;
}

/* 可用数组栈实现双栈队列 */
typedef struct {
    int data[MAXN];
    int top; /* 建议 EmptyTOS = -1 */
} IntStack;

void queue_init(void) {
    /* TODO: 初始化两个栈 */
}

void queue_enq(int x) {
    /* TODO: 入队 */
}

int queue_deq(int *out) {
    /* TODO: 出队，成功返回 1 并写入 *out；队空返回 0 */
    return 0;
}

int queue_front(int *out) {
    /* TODO: 取队头但不出队，成功返回 1 并写入 *out；队空返回 0 */
    return 0;
}

static char line_buf[MAXN];

int main(void) {
    int op;
    if (scanf("%d", &op) != 1) return 1;
    if (op == 1) {
        int ch = getchar();
        if (ch == '\r') ch = getchar();
        if (fgets(line_buf, sizeof(line_buf), stdin) == NULL) {
            line_buf[0] = '\0';
        }
        size_t len = strlen(line_buf);
        while (len > 0 && (line_buf[len - 1] == '\n' || line_buf[len - 1] == '\r')) {
            line_buf[--len] = '\0';
        }
        printf("%s\n", is_balanced(line_buf) ? "YES" : "NO");
    } else if (op == 2) {
        int m;
        if (scanf("%d", &m) != 1) return 1;
        queue_init();
        char cmd[16];
        for (int i = 0; i < m; ++i) {
            if (scanf("%15s", cmd) != 1) return 1;
            if (strcmp(cmd, "ENQ") == 0) {
                int x;
                if (scanf("%d", &x) != 1) return 1;
                queue_enq(x);
            } else if (strcmp(cmd, "DEQ") == 0) {
                int v;
                if (queue_deq(&v)) printf("%d\n", v);
                else printf("EMPTY\n");
            } else if (strcmp(cmd, "FRONT") == 0) {
                int v;
                if (queue_front(&v)) printf("%d\n", v);
                else printf("EMPTY\n");
            }
        }
    }
    return 0;
}
