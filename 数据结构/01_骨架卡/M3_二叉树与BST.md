# M3 骨架卡：树、二叉树、线索二叉树与二叉搜索树（Trees, Binary Trees & BST）

> **真值来源**：`数据结构资料/课件和文献/041-tree.pptx`（第 1–69 页，§1–§3；参考 Weiss 第 4 章 §4.1–4.3 + 本校十年期末卷/`数据结构B`高频考点）  
> **阅读限时**：20–25 分钟；先核对 §0 PPT 覆盖表，重点吃透 **英文术语表、深度/高度两套口径对照、ASCII 指针图与 C11 源码（先一般情况，再边界情况）**。

---

## 0. PPT 原文覆盖校验表（`041-tree.pptx` §1–§3 共 69 页零遗漏）
| 课件章节 | 页码范围 | 核心知识点（英文原词） | 在本卡中的位置 |
| --- | --- | --- | --- |
| §1 Preliminaries | p.3–16 | Tree definition ($N$ nodes $\implies N-1$ edges), Root, Subtree, Degree of node/tree, Child/Parent/Siblings, Leaf (terminal) vs Internal node, Path & Length, Depth (`root=0`), Height (`leaf=0`, `empty=-1`), Ancestors/Descendants, DOM/DNS intuitions | §1, §2, §4 |
| §1 Implementation | p.17–19 | Multi-link, Generic List `(A,(B,...))`, **Parent Representation** (`parent` array), **FirstChild-NextSibling Representation** | §3A |
| §1 Traversals | p.20–32 | **Breadth-First Traversal** (Queue, $\Theta(N)$), **Backtracking & Depth-First Traversal** (Pre-order vs Post-order), Directory Listing (`Pre-order`, pass `depth+1`), Computing Directory Size (`Post-order`, return sum) | §3B |
| §2 Binary Trees | p.33–40 | Binary Tree definition & ADT, **General Tree $\to$ Binary Tree** (Left-Child Right-Sibling), BT properties ($\le 2^{i-1}$ on level $i$, $\le 2^{k+1}-1$ of depth $k$, **$n_0 = n_2 + 1$** proof), **Full BT vs Complete BT**, **Array Implementation** (1-based `i/2`, `2i`, `2i+1`), Linked List Implementation | §2, §3C |
| §2 Expression & Traversals | p.41–46 | **Expression Trees (Syntax Trees)** built from Postfix via Stack ($T_1$ right, $T_2$ left), Recursive & **Iterative In-order (`goL` + Stack)**, Count/Height (`Post-order`) vs Depth (`Pre-order`), Pre/In/Post traversal reconstruction | §3D, §3E |
| §2 Threaded Binary Trees | p.47–55 | $2n$ links $\implies n+1$ NULL links, **In-order Threaded BT** (`ltag`/`rtag`: `1`=thread, `0`=child), `InThread` / `CreateThread`, `successor` / `predecessor`, `Inorder` without stack, `insert_right` | §3F |
| §3 Binary Search Trees | p.56–69 | **BST definition** (distinct keys, **entire left subtree < root < entire right subtree**), ADT, `Find` (recursive tail-recursion & iterative, $O(d)$), `FindMin` / `FindMax`, `Insert` ($O(d)$), **`Delete`** (Leaf / Degree-1 / Degree-2 via `FindMin(Right)` or `FindMax(Left)` + `DeleteMin`), **Lazy Deletion**, **Average-Case Analysis** ($h=2, \text{ASL}=2.4$ vs skewed $h=6, \text{ASL}=4$) | §3G, §4 |

---

## 1. 为什么需要它？（演化链）
- **上一结构（线性表：数组 / 链表）的瓶颈**：
  - 无法自然表达**一对多**的层次关系（文件系统、HTML DOM、语法表达式）；
  - 在有序数据上：顺序表查找可二分 $O(\log N)$ 但插删要搬移 $O(N)$；链表插删 $O(1)$ 但查找必须顺序扫 $O(N)$。
- **本结构的核心解法**：
  - **Tree / Binary Tree** 用分层父子链接刻画层次结构；
  - **Binary Search Tree（BST）** 在二叉树上施加全局有序不变量（左小右大），在树较平衡时让查找、插入、删除同时达到 **$O(\log N)$**（最坏退化成斜树链表时为 $O(N)$ $\implies$ 引出 M4 的 AVL 平衡树）。

---

## 2. 核心定义、性质公式与英文术语表（闭卷英文考题必备）

### 2.1 树与二叉树核心公式（务必背熟证明与口径！）
1. **边数与节点数（Tree Edges）**：任意含 $N$ 个节点的非空树，有且仅有 **$N - 1$ 条边**（除根节点外，每个节点恰好有 1 条来自父节点的入边）。
2. **二叉树第 $i$ 层最大节点数**（$i \ge 1$，根在第 1 层）：至多 **$2^{i-1}$** 个节点。
3. **深度为 $k$ 的二叉树最大节点数（⚠️ 两套口径见 §4！）**：
   - **老师英文课件口径（`depth(root) = 0`, $k \ge 0$）**：至多 $\sum_{i=1}^{k+1} 2^{i-1} = \mathbf{2^{k+1} - 1}$ 个节点；
   - **中文教材/校内中文卷口径（根深度为 $1$, $k \ge 1$）**：至多 $\mathbf{2^k - 1}$ 个节点（深度 $k$ 的完全二叉树最少有 $2^{k-1}$ 个节点）。
4. **叶子与度为 2 节点恒等式（高频证明/计算）**：任意非空二叉树，若 $n_0, n_1, n_2$ 分别为度为 $0, 1, 2$ 的节点数，则：
   $$\mathbf{n_0 = n_2 + 1}$$
   - **2 行标准证明**（`041` p.36）：总边数 $B = n - 1 = n_1 + 2n_2$，又 $n = n_0 + n_1 + n_2$，联立消去 $n_1$ 得 $n_0 = n_2 + 1$。
5. **二叉链表空指针个数（线索二叉树动机，`041` p.47）**：$n$ 个节点共有 $2n$ 个指针域，其中非空指针为边数 $n - 1$，故**空指针域数 = $2n - (n - 1) = \mathbf{n + 1}$**。
6. **1-based 完全二叉树数组下标公式（$1 \le i \le n$，`041` p.38）**：
   - `parent(i)` = $\lfloor i / 2 \rfloor$（$i \ne 1$）；
   - `left_child(i)` = $2i$（若 $2i > n$ 则无左孩子）；
   - `right_child(i)` = $2i + 1$（若 $2i + 1 > n$ 则无右孩子）。
   - **性质推论**：完全二叉树中若某节点无左孩子，则它必无右孩子，即**必为叶子节点**；$n$ 个节点的完全二叉树叶子节点数为 $\lceil n / 2 \rceil$（或 $n - \lfloor n / 2 \rfloor$）。
7. **遍历序列唯一还原二叉树定理**：
   - **Pre-order + In-order** $\implies$ **唯一确定**一棵二叉树；
   - **Post-order + In-order** $\implies$ **唯一确定**一棵二叉树；
   - **Pre-order + Post-order** $\implies$ **不能唯一确定**（无法区分单个孩子是左子树还是右子树！）。
   - **叶子相对次序不变定理**：任意二叉树的叶子节点在 Pre-order、In-order、Post-order 中的**相对出现顺序完全相同**。
   - **3 节点不同形态二叉树种数**：卡特兰数 $C_n = \frac{1}{n+1}\binom{2n}{n}$（$n=3$ 时有 $C_3 = 5$ 种）。

### 2.2 核心英文术语速查（完全对齐 `041-tree.pptx` 原词，考场直译零卡壳）
| 英文原词 | 中文含义 | 考场题干常见问法 / 陷阱 |
| --- | --- | --- |
| **Root / Subtree** | 根节点 / 子树 | `root` 无父节点；子树之间必须 disjoint（不相交） |
| **Degree of a node / tree** | 节点的度 / 树的度 | `degree(node)` = 子树个数；`degree(tree)` = 所有节点度的最大值 |
| **Parent / Child / Siblings** | 父节点 / 子节点 / 兄弟节点 | 同一父节点的子节点互称 `siblings` |
| **Leaf (Terminal node) / Internal node** | 叶子（终端）节点 / 内部节点 | `degree == 0` 叫 `leaf`；其余全是 `internal nodes` |
| **Path / Length of path** | 路径 / 路径长度 | **边数（number of edges）**，不是节点数！ |
| **Depth of $n_i$ / Height of $n_i$** | 深度 / 高度 | 课件口径：`depth(root) = 0`，`height(leaf) = 0`，`height(empty) = -1` |
| **Ancestors / Descendants** | 祖先 / 后代 | 注意课件定义含自身（proper ancestor/descendant 才不含自身） |
| **Parent Representation** | 双亲表示法 | 结构体数组存 `(data, parent)`，找父 $O(1)$、找子 $O(N)$ |
| **FirstChild-NextSibling Representation** | 孩子兄弟表示法（左孩子右兄弟） | 任意多叉树 $\leftrightarrow$ 二叉树的一一映射（根节点无右子树） |
| **Breadth-First Traversal (Level-order)** | 广度优先 / 层序遍历 | 用 **Queue** 实现，$\Theta(N)$，最坏空间 $O(N)$（最大层宽） |
| **Depth-First Traversal (Backtracking)** | 深度优先遍历（回溯） | 含 `Pre-order`（先序）、`In-order`（中序）、`Post-order`（后序） |
| **Full Binary Tree (Full BT)** | 满二叉树（课件口径！） | 课件 p.37：深度 $k$ 且恰好有 $2^{k+1}-1$ 个节点 |
| **Complete Binary Tree (Complete BT)** | 完全二叉树 | 节点编号与深度 $k$ 的 Full BT 的 `1..n` 完全对应 |
| **Expression Tree (Syntax Tree)** | 表达式树（语法树） | 叶子是操作数（operand），内部节点是运算符（operator） |
| **Threaded Binary Tree (`ltag`/`rtag`)** | 线索二叉树 | `tag == 1 (True)` 表示线索（**thread**），`tag == 0 (False)` 表示孩子（**child**） |
| **In-order Predecessor / Successor** | 中序前驱 / 中序后继 | 线索树查找前驱/后继的核心概念 |
| **Binary Search Tree (BST)** | 二叉搜索树 / 二叉排序树 | **左子树所有键 < 根 < 右子树所有键**；**中序遍历必为严格升序** |
| **Tail Recursion** | 尾递归 | 如 BST 的递归 `Find`，可直接改写为 `while` 迭代（空间 $O(1)$） |
| **Lazy Deletion** | 懒惰删除 | 节点加 deleted 标记位而不真正 `free`，删除少或频繁重插时高效 |

---

## 3. 核心算法、底层内存模型、ASCII 图解与 C11 源码（先一般情况，再边界情况）

### 复杂度与内存总览
| 操作 / 结构 | 平均时间 | 最坏时间 | 额外空间（含调用栈） | 底层内存机制 |
| --- | --- | --- | --- | --- |
| 完全二叉树数组存储 | 访问父/子 $O(1)$ | $O(1)$ | $O(N)$（若为斜树则 $O(2^N)$ 极度浪费！） | 连续数组按 `2i / 2i+1` 偏移寻址 |
| 二叉链表遍历（递归 DFS） | $\Theta(N)$ | $\Theta(N)$ | **$O(h)$**（平衡 $O(\log N)$，斜树 $O(N)$） | 递归栈帧深度 = 当前节点深度 |
| 层序遍历（BFS） | $\Theta(N)$ | $\Theta(N)$ | **$O(W)$**（$W$ 为最大层宽，满树底层约 $N/2 = O(N)$） | 队列暂存当前层与下一层指针 |
| 线索二叉树中序遍历 | $\Theta(N)$ | $\Theta(N)$ | **$O(1)$**（无需栈与递归！） | 复用原本浪费的 $n+1$ 个 `NULL` 指针域 |
| BST `Find` / `Insert` / `Delete` | $O(\log N)$ | **$O(N)$**（退化斜树） | 迭代 $O(1)$ / 递归 $O(h)$ | 每步仅沿一条根到叶路径下行 |

---

### A. 一般树表示法与“多叉树 $\to$ 二叉树”转换（`041` p.17–19, 34）

```text
原一般树（多叉树）：                FirstChild-NextSibling 转换后的二叉树：
        A                                   A
     /  |  \                               /          (Left  = FirstChild)
    B   C   D                             B           (Right = NextSibling)
       / \                                 \
      E   F                                 C
                                           / \
                                          E   D
                                           \
                                            F
```
- **转换铁律**：**左指针指第一个孩子（`FirstChild`），右指针指下一个兄弟（`NextSibling`）**。
- **重要推论**：一般树的**先根遍历** = 对应二叉树的**先序遍历（Pre-order）**；一般树的**后根遍历** = 对应二叉树的**中序遍历（In-order）**；单棵树转成的二叉树**根节点必无右子树**。

```c
/* FirstChild-NextSibling 表示法（节点大小固定为 2 个指针，不再依赖最大度数） */
typedef struct TreeNode {
    char Element;
    struct TreeNode *FirstChild;
    struct TreeNode *NextSibling;
} TreeNode;
```

---

### B. 二叉树遍历：递归 DFS、非递归中序（`goL` + 栈）与层序 BFS（`041` p.21–32, 44–46）

```c
typedef struct BiNode {
    int data;
    struct BiNode *left;
    struct BiNode *right;
} BiNode;
```

#### 1) 递归三序遍历 + 经典衍生（Count / Height / Depth）
- **自底向上汇总（先递归左右孩子，再算根） $\implies$ Post-order（后序）**：如 `Count`、`GetHeight`、`SizeDir`；
- **自顶向下传参（先用父信息算自己，再传给孩子） $\implies$ Pre-order（先序）**：如 `ListDir(D, depth)`、`GetDepth`。

```c
/* 1. 后序求树高（严格对齐课件口径：空树 height = -1，叶子 height = 0） */
int get_height(const BiNode *t) {
    if (t == NULL) return -1;               /* 【边界】空树高度 -1（若中文口径则改 0） */
    int hl = get_height(t->left);           /* 【一般情况】先求左右子树高度 */
    int hr = get_height(t->right);
    return (hl > hr ? hl : hr) + 1;         /* 后序汇总：取较大者 + 1 */
}

/* 2. 后序求节点总数 */
int count_nodes(const BiNode *t) {
    if (t == NULL) return 0;
    return 1 + count_nodes(t->left) + count_nodes(t->right);
}
```

#### 2) 非递归中序遍历（Iterative In-order，课件 p.44 `goL` + Stack）
- **一般情况**：从当前子树根 `cur` 出发，一路向左把沿途节点全部压栈（因为“左根右”必须先访问最左下角）；到达空后弹出栈顶 `cur` 访问之，再切到 `cur->right` 重复同样动作。
- **边界情况**：`cur == NULL && top == -1` 时整棵树访问完毕，循环终止（空树入口直接不进循环）。

```text
演示树:    2           步骤追踪（栈顶在右）：
          / \          1. cur=2 一路向左压栈: 栈 [2, 1], cur=NULL
         1   3         2. 弹 1 访问(输出 1), 切 cur = 1->right(NULL)
                       3. 弹 2 访问(输出 2), 切 cur = 2->right(3)
                       4. cur=3 一路向左压栈: 栈 [3], cur=NULL
                       5. 弹 3 访问(输出 3), 切 cur = 3->right(NULL), 栈空结束!
```

```c
void iter_inorder(const BiNode *root) {
    const BiNode *stk[1024];
    int top = -1;
    const BiNode *cur = root;
    while (cur != NULL || top >= 0) {
        while (cur != NULL) {               /* 相当于课件的 goL：一路向左压栈 */
            stk[++top] = cur;
            cur = cur->left;
        }
        cur = stk[top--];                   /* 弹出当前最左下未访问节点 */
        printf("%d ", cur->data);           /* Visit 根 */
        cur = cur->right;                   /* 转向右子树 */
    }
}
```

#### 3) 层序遍历（Breadth-First Traversal，Queue 实现，`041` p.21–22）
- **边界**：`if (root == NULL) return;`。
- **一般情况**：根先入队；只要队非空，出队头 `u` 并访问，再把非空的 `u->left`、`u->right` 依次入队。

```c
void level_order(const BiNode *root) {
    if (root == NULL) return;               /* 【边界】空树直接返回 */
    const BiNode *q[1024];
    int front = 0, rear = 0;
    q[rear++] = root;
    while (front < rear) {                  /* 【一般情况】队头出、左右孩子依次入尾 */
        const BiNode *u = q[front++];
        printf("%d ", u->data);
        if (u->left)  q[rear++] = u->left;
        if (u->right) q[rear++] = u->right;
    }
}
```

---

### C. 由后缀表达式构造表达式树（Expression Tree，`041` p.41–45）
- **核心思路**：栈中存放的是**子树根节点指针 `ExprNode*`**！
  - 读到**操作数（operand）**：建单节点树，把指针压栈；
  - 读到**运算符（operator）**：连续弹出两棵子树 **`T1`（先弹，必作右孩子！）** 与 **`T2`（后弹，必作左孩子！）**，以该运算符为根拼成新树再压回栈。

```text
输入后缀: a b + c *
  读 a: 栈 [ (a) ]
  读 b: 栈 [ (a), (b) ]
  读 +: 先弹 T1=(b) 作右, 后弹 T2=(a) 作左 -> 建 (+, left=a, right=b), 压栈:
        栈 [  (+)  ]
              / \
             a   b
  读 c: 栈 [ (+), (c) ]
  读 *: 先弹 T1=(c) 作右, 后弹 T2=(+) 作左 -> 最终整棵树:
              (*)
             /   \
           (+)    c
           / \
          a   b
```
- **三序遍历表达式树的输出**：
  - **Post-order** = 后缀表达式 `a b + c *`；
  - **Pre-order** = 前缀表达式（波兰式）`* + a b c`；
  - **In-order**（加括号）= 中缀表达式 `((a + b) * c)`。

---

### D. 中序线索二叉树（In-order Threaded Binary Tree，`041` p.47–55）

**动机**：$n$ 节点二叉链表浪费了 $n + 1$ 个 `NULL` 指针，把这些 `NULL` 改指中序遍历的**前驱（predecessor）**和**后继（successor）**，实现 **$O(1)$ 空间无栈中序遍历**。

```c
typedef struct ThreadNode {
    int ltag;                       /* 0 = lchild 指左孩子；1 = lchild 指中序前驱线索 */
    struct ThreadNode *lchild;
    char element;
    struct ThreadNode *rchild;
    int rtag;                       /* 0 = rchild 指右孩子；1 = rchild 指中序后继线索 */
} ThreadNode;
```

#### 1) 中序线索化（`InThread` + `CreateThread`）
- **一般情况**：中序遍历到当前节点 `t`，同时维护全局/引用指针 `pre` 指向“刚刚访问过的上一个节点”：
  - 若 `t->lchild == NULL` $\implies$ 连**前驱线索** `t->lchild = pre; t->ltag = 1;`；
  - 若 `pre != NULL && pre->rchild == NULL` $\implies$ 连上个节点的**后继线索** `pre->rchild = t; pre->rtag = 1;`；
  - 更新 `pre = t;`。
- **边界情况**：① 第一个中序节点（最左下）的 `pre == NULL`，其 `lchild = NULL, ltag = 1`；② 最后一个中序节点（最右下）离开递归后无人再回填它的右线索，必须在 `CreateThread` 末尾补 **`pre->rtag = 1; pre->rchild = NULL;`**！

```c
void in_thread(ThreadNode *t, ThreadNode **pre) {
    if (t == NULL) return;
    in_thread(t->lchild, pre);              /* 1. 线索化左子树 */
    if (t->lchild == NULL) {                /* 2. 给 t 建前驱线索 */
        t->lchild = *pre;
        t->ltag = 1;
    }
    if (*pre != NULL && (*pre)->rchild == NULL) { /* 3. 给 pre 建后继线索 */
        (*pre)->rchild = t;
        (*pre)->rtag = 1;
    }
    *pre = t;
    in_thread(t->rchild, pre);              /* 4. 线索化右子树 */
}
```

#### 2) 线索树找中序后继 `successor(p)` 与前驱 `predecessor(p)`（高频考题！）
- **找后继 `successor(p)`**：
  - **情况 1（有右线索 `p->rtag == 1`）**：直接 `return p->rchild;`（$O(1)$ 直达！）；
  - **情况 2（有右孩子 `p->rtag == 0`）**：先迈进右子树 `p = p->rchild;`，再**一路沿实左孩子向左走到底**（`while (p->ltag == 0) p = p->lchild;`），即右子树中最左下角的节点！
- **找前驱 `predecessor(p)`（完全对称！）**：
  - `p->ltag == 1` $\implies$ 直接 `return p->lchild;`；
  - `p->ltag == 0` $\implies$ 迈进左子树后**一路沿实右孩子向右走到底**（`while (p->rtag == 0) p = p->rchild;`）。

```c
ThreadNode *successor(ThreadNode *p) {
    if (p->rtag == 1) return p->rchild;     /* 线索直达 */
    p = p->rchild;                          /* 否则进入右子树 */
    while (p->ltag == 0) p = p->lchild;     /* 找右子树最左下节点 */
    return p;
}
```
> **右插节点 `insert_right(parent, child)`（`041` p.54–55）**：让 `child` 接管 `parent` 原右指针与 `rtag`，`child->lchild = parent; child->ltag = 1;`；再改 `parent->rchild = child; parent->rtag = 0;`；**边界**：若 `child->rtag == 0`（即 `parent` 原来有实右子树），必须找 `temp = successor(child)`，把原右子树最左下节点的前驱指针改指 `child`（`temp->lchild = child;`）！

---

### E. 二叉搜索树（BST：`Find` / `Insert` / `Delete`，`041` p.56–69）

**核心不变量（Global BST Invariant）**：对任意节点 $u$，**左子树中的所有节点值 $< u.\text{key} <$ 右子树中的所有节点值**（不只是直接左右孩子！）。
- **黄金推论**：**对 BST 做中序遍历（In-order Traversal），必然得到严格递增的有序序列**。

```c
typedef struct BSTNode {
    int key;
    struct BSTNode *left;
    struct BSTNode *right;
} BSTNode;
```

#### 1) 查找 `Find` 与极值 `FindMin` / `FindMax`
- **一般情况**：拿 `x` 和 `t->key` 比——小往左走、大往右走、相等命中；
- **边界情况**：走到 `t == NULL` 说明不存在，返回 `NULL`；`FindMin` 一路向左直到 `t->left == NULL`，`FindMax` 一路向右直到 `t->right == NULL`。

```c
/* 迭代版 Find（尾递归消除，空间 O(1)，时间 O(d)） */
BSTNode *bst_find(BSTNode *t, int x) {
    while (t != NULL) {
        if (x == t->key) return t;
        else if (x < t->key) t = t->left;
        else t = t->right;
    }
    return NULL;
}

BSTNode *bst_find_min(BSTNode *t) {
    if (t == NULL) return NULL;
    while (t->left != NULL) t = t->left;
    return t;
}
```

#### 2) 插入 `Insert`（新节点永远作为**叶子**挂在查找失败的落点！）
- **一般情况（树非空）**：按大小递归进左或右子树，并把返回值重新赋给 `t->left` 或 `t->right`；
- **边界情况**：① `t == NULL`（空树或走到空落点）时 `malloc` 新节点返回；② `x == t->key`（键已存在）时什么也不做直接返回 `t`。

```c
BSTNode *bst_insert(BSTNode *t, int x) {
    if (t == NULL) {                        /* 【边界 1】空落点：创建单节点返回 */
        t = (BSTNode *)malloc(sizeof(BSTNode));
        t->key = x;
        t->left = t->right = NULL;
    } else if (x < t->key) {                /* 【一般情况】递归挂回左/右子树 */
        t->left = bst_insert(t->left, x);
    } else if (x > t->key) {
        t->right = bst_insert(t->right, x);
    }
    /* 【边界 2】x == t->key：重复键直接忽略 */
    return t;
}
```

#### 3) 删除 `Delete`（期末考场绝对核心！分三类情况）
先像 `Insert` 一样沿路径找到目标节点 `t`（**边界**：`t == NULL` 未找到直接返回 `NULL`）。找到 `t` 后按孩子个数分 3 类：

```text
情况 1（叶子，0 个孩子）: 直接 free(t) 返回 NULL。
情况 2（只有 1 个孩子） : 用唯一的那个孩子顶替 t 的位置，free(t) 返回该孩子。
情况 3（有 2 个孩子，以删 60 为例）:
        60                                 65
       /  \       用右子树最小值 65 覆盖 60 /  \
      50   70     再在右子树中递归删除 65  50   70
          /  \    (65 必无左孩子->退化为   /  \
         65  80    情况 1 或 2！)         68  80
          \
           68
  （对称写法：也可用左子树最大值覆盖，再在左子树中删除该最大值！）
```

```c
BSTNode *bst_delete(BSTNode *t, int x) {
    if (t == NULL) return NULL;             /* 【边界】空树或未找到 */

    if (x < t->key) {                       /* 【一般定位】沿路径递归并接回子树 */
        t->left = bst_delete(t->left, x);
    } else if (x > t->key) {
        t->right = bst_delete(t->right, x);
    } else if (t->left != NULL && t->right != NULL) {
        /* 【情况 3】度为 2：用右子树最小节点（中序后继）顶替值，再删右子树中那个最小节点 */
        BSTNode *succ = bst_find_min(t->right);
        t->key = succ->key;
        t->right = bst_delete(t->right, succ->key);
    } else {
        /* 【情况 1 & 2】叶子或单孩子：统一合并处理！ */
        BSTNode *tmp = t;
        t = (t->left != NULL) ? t->left : t->right;
        free(tmp);
    }
    return t;
}
```
> **平均性能与退化警告（`041` p.69）**：同样插入 `{1,2,3,4,5,6,7}`：
> - 按 `4, 2, 1, 3, 6, 5, 7` 插入 $\implies$ 满二叉树，$h = 2$，平均查找长度 $\text{ASL} = \frac{1\cdot 1 + 2\cdot 2 + 4\cdot 3}{7} = \frac{17}{7} \approx \mathbf{2.43}$；
> - 按升序 `1, 2, 3, 4, 5, 6, 7` 插入 $\implies$ 退化右斜链表，$h = 6$，$\text{ASL} = \frac{1+2+\dots+7}{7} = \mathbf{4.0}$。

---

## 4. 课件特有口径与 5 个高频考场陷阱（中英文双口径对照！）
- **陷阱 1 · 深度/高度的 0-based vs 1-based 口径（闭卷第一大坑！）**：
  - **老师英文课件口径（`041` p.11–12, 36–37, 74）**：`depth(root) = 0`，`height(leaf) = 0`，`height(empty) = -1`；深度为 $k$ 的满二叉树有 **$2^{k+1} - 1$** 个节点（例如 `k = 2` 有 $2^3 - 1 = 7$ 个节点）。
  - **中文教材 / 校内中文卷口径**：根在第 1 层，`height(leaf) = 1`，`height(empty) = 0`；深度为 $k$ 的二叉树最多 **$2^k - 1$** 个节点。
  - **对策**：做题前先看题干有没有明说 `depth(root) = 0` 或 `levels`；若英文卷没另行声明，默认以**老师课件 `depth(root)=0, height(leaf)=0, height(empty)=-1`** 为准！
- **陷阱 2 · Full Binary Tree 的英文歧义**：部分英文教材把“每个节点度为 0 或 2”叫 Full BT、把满二叉树叫 Perfect BT；但**本课课件 p.37 明确定义 Full BT = 深度 $k$ 且含 $2^{k+1}-1$ 个节点的满二叉树**（*"The slides will prevail"*）。
- **陷阱 3 · 判 BST 只查父子不查整棵子树**：如根为 `10`，左孩子 `5`，`5` 的右孩子是 `12`——局部满足 `5 < 10` 且 `12 > 5`，但 **`12` 在根 `10` 的左子树里却大于 `10`**，**不是 BST！**（正确代码必须向下传递合法区间 `[min_bound, max_bound]` 或检查中序是否严格递增）。
- **陷阱 4 · 线索二叉树判“无左子树”**：在线索二叉树中，没有左孩子时 `lchild` 往往指向**前驱线索**（不一定是 `NULL`！），所以充要条件是 **`t->ltag == 1`**，而**不是** `t->lchild == NULL`！
- **陷阱 5 · 构造表达式树左右操作数搞反**：从后缀表达式建树遇到 `-` 或 `/` 时，先 `Pop` 出的 `T1` 是**右子树**，后 `Pop` 出的 `T2` 才是**左子树**。
