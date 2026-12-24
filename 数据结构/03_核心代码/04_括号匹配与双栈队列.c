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
    char data[MAXN];
    // int len = s.size();  // 改：C 语言字符串是 const char*（没有 .size()），求长度用 strlen(s)
    int len = (int)strlen(s);
    int top = -1;
    for (int i=0;i < len;i++) {
        if (s[i] != '(' && s[i]!=')' && s[i]!='[' && s[i]!=']' && s[i]!='{' && s[i]!='}') continue;
        else if (top==-1 || (s[i]=='(' || s[i]=='[' || s[i]=='{')) data[++top] = s[i];
        else if ((s[i]==')' && data[top]=='(') || (s[i]==']' && data[top]=='[') || (s[i]=='}' && data[top]=='{')) {
            // data[top--] = '0';  // 改：数组栈出栈只需 top--（逻辑边界由 top 决定，不必擦写内存）
            top--;
        }
        else data[++top] = s[i];
    }
    // if (data[0] == '0') return 1;  // 改：空串/无括号串时 data[0] 未初始化！判栈空必须看 top == -1
    if (top == -1) return 1;
    return 0;
}

/* 可用数组栈实现双栈队列 */
typedef struct {
    int data[MAXN];
    int top; /* 建议 EmptyTOS = -1 */
} IntStack;

/* 补：两个栈必须声明在函数外部作为全局/静态实体变量，供所有函数共享，且不需要野指针 */
static IntStack stk1;
static IntStack stk2;

/* 补：仅当 stk2 为空时，把 stk1 全部元素依次弹入 stk2（颠倒两次 = 恢复 FIFO 顺序） */
static void transfer_if_empty(void) {
    if (stk2.top == -1) {
        while (stk1.top != -1) {
            stk2.data[++stk2.top] = stk1.data[stk1.top--];
        }
    }
}

void queue_init(void) {
    /* TODO: 初始化两个栈 */
    // IntStack* stk1;       // 改：函数内定义的局部变量出函数就销毁，且未初始化指针直接 -> 会崩溃
    // stk1->data = [0];     // 改：[0] 是 Python 语法；数组栈靠 top = -1 判空，不必清空 data[]
    // stk1->top = -1;
    // IntStack* stk2;
    // stk2->data = [0];
    // stk2->top = -1;
    stk1.top = -1;
    stk2.top = -1;
}

void queue_enq(int x) {
    /* TODO: 入队 */
    // stk1->data[top++] = x; // 改：top 初始为 -1，必须先 ++top 再写（否则越界写 data[-1]），且应访问 stk1.top
    stk1.data[++stk1.top] = x;
}

int queue_deq(int *out) {
    /* TODO: 出队，成功返回 1 并写入 *out；队空返回 0 */
    // if (stk2->data[0] != 0) return 0;  // 改：0 可能是合法入队数据，不能用 ==0 判空；应看 stk2.top == -1
    // int top = -1;                      // 改：*out 只指向单个 int（见 main 中的 &v），不是数组
    // for (int i=0;i<MAXN;i++) {
    //     if (stk2->data[i] == 0) break;
    //     out[++top] = stk2->data[i];
    //     stk2->data[i] = 0;
    // }
    transfer_if_empty();
    if (stk2.top == -1) return 0;
    *out = stk2.data[stk2.top--];
    return 1;
}

int queue_front(int *out) {
    /* TODO: 取队头但不出队，成功返回 1 并写入 *out；队空返回 0 */
    // return 0;
    transfer_if_empty();
    if (stk2.top == -1) return 0;
    *out = stk2.data[stk2.top]; /* 只取队头不出栈，top 不减 */
    return 1;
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
