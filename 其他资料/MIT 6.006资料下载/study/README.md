# MIT 6.006 解题记录（C/C++）

用 C++ 重做 MIT 6.006 Spring 2020 的 Problem Set，每题都过**随机对拍**验证。

资料原文在仓库上一级的 `Week01..Week12/`（OCW 官方 PDF），本目录只放自己写的代码与笔记。

## 为什么需要自己搭判题器

MIT 6.006 不是在线判题课（原题模板是 Python + LaTeX，提交给任课教师人工批改），
所以「写完怎么知道对不对」只能自己解决。本仓库的做法：

**差分测试（differential testing）** —— 同一份输入同时喂给自己的实现和一个刻意写笨的参考实现，比对输出。
参考实现原则是「宁可慢，绝不错」。随机生成几百组输入，能盖住手写测试用例盖不住的边界。

已验证判题器确实能抓错：往 `ps0-6` 注入错误剪枝后，第 4 组随机输入就报MISMATCH。

## 快速开始

```bash
# 判一道题
python judge.py ps0/ps0-6

# 新建一道题（自动生成 solution.cpp / reference.cpp / spec.md 骨架）
python new_problem.py ps6 6-6 johnson
```

前置：g++（本机实测16.2 可用）、Python 3。不需要 cmake。

## 目录

```
study/
├── judge.py              判题器：编译 + 固定用例 + 随机对拍
├── new_problem.py        新题脚手架生成器
├── .github/workflows/judge.yml   CI：每次 push 自动判题
└── psN/psN-X-Y-slug/
    ├── solution.cpp      你的实现（只填solve 函数）
    ├── reference.cpp     朴素参考实现（用于对拍）
    └── spec.md           题面要点 + 解题思路 + 复杂度 + 对拍结果
```

## 判题器怎么用

```bash
python judge.py <题目目录>            # 固定用例 + 400 组随机对拍
python judge.py <题目目录> --quick    # 只跑固定用例（秒级）
```

接入一道新题时，需要在 `judge.py` 里补两处：

|位置 | 补什么 |
|---|---|
|`FIXED` 字典 |手写边界用例：单元素、全相等、已排好序、逆序…… |
|`gen()` 函数 | 该题的随机输入生成器，返回 `(stdin, 说明)` |

这一步不能省。随机生成器必须覆盖**答案空间退化**的情况——
比如计数类题目若值域太宽，随机数据几乎不会出现「多个解并列最长」，错的剪枝就测不出来。
建议做法：值域开到和数组长度同量级，让并列大量发生。

## 如何接入 CI

`.github/workflows/judge.yml` 里维护一份题目矩阵：

```yaml
        problem:
          - ps0/ps0-6
          - ps6/ps6-6-6-johnson
```

每完成一题就加一行，push 后 GitHub 自动判题，在仓库首页看到绿色对勾或红色叉。
PR 模式会在合入前强制跑一遍。

## 建议的提交规范

```
solve(ps0-6): O(n) 双趟扫描，400 组对拍通过
solve(ps6-6): Johnson 算法，复用 BF + Dijkstra
docs(ps4): 补充 max_prefix 的 AVL 维护思路
```

一次提交只做一件事：实现、笔记、对拍修复分开提交，git log 本身就是学习轨迹。

## 关于笔答题

PS 里有相当比例的题目（PS8 全部、PS3 的大部分）**没有编程部分**，
要求用LaTeX 写证明和算法设计。这类题判题器帮不上忙，用 `spec.md` 记录思路即可：
子问题划分、递归关系、无环性论证、基例、复杂度分析——按 6.006 评分点逐条自查。