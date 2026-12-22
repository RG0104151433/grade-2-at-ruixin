# Chap 19｜M5：带电粒子在匀强电场中的运动与 Quiz 1 压轴实战（`★★`）

> **权威锚点**：
> - 课件：`Chap 19.pdf` P33–P34
> - 教材：Giancoli Sec 19-10（书 P474–475 / PDF P494–495，Ex 19-14 & Ex 19-15）
> - 阶段验收：`02_平时Quiz与解答/Quiz 1.pdf` & `Solution of quiz 1.pdf`

---

## 一、带电粒子在匀强电场中的类平抛运动（课件 P33–P34；教材 Ex 19-15）

### 1. 物理图像与模型建立
- 一电子（质量 $m$，电荷 $q = -e$）以水平初速度 $\vec{v}_0 = v_0\hat{i}$ 垂直射入竖直向上的匀强电场 $\vec{E} = E\hat{j}$（两平行极板之间，忽略边缘效应 `ignore fringing of the field`）。
- **为什么可以忽略重力？**（教材 P475 Ex 19-14 数量级校验）：
  - 典型电场力 $qE \sim 10^{-15}\text{ N}$，电子重力 $mg \sim 10^{-29}\text{ N}$，二者相差 **$10^{14}$ 倍**，重力完全可忽略！

### 2. 运动学推导（直接复用大物上类平抛）
1. **受力与加速度**：
   $$\vec{F} = q\vec{E} = -eE\hat{j} \implies a_x = 0, \qquad a_y = \frac{F_y}{m} = -\frac{eE}{m}$$
2. **坐标随时间方程**：
   $$x = v_0 t, \qquad y = \frac{1}{2}a_y t^2 = -\frac{eE}{2m}t^2$$
3. **消去时间 $t = x/v_0$ 得轨迹方程（抛物线 parabola）**：
   $$\boxed{y = -\frac{eE}{2mv_0^2}x^2}$$
4. **高频拓展问法（教材 P482 #57）**：若极板长度为 $L$，求电子离开极板时的偏转角 $\theta$：
   $$\tan\theta = \frac{v_y}{v_x} = \frac{a_y (L/v_0)}{v_0} = -\frac{eEL}{mv_0^2}$$

### 3. 双校验
- **量纲检查**：$\dfrac{[e][E][x]^2}{[m][v_0]^2} = \dfrac{(\text{N})\cdot\text{m}^2}{\text{kg}\cdot\text{m}^2/\text{s}^2} = \dfrac{(\text{kg}\cdot\text{m}/\text{s}^2)\cdot\text{m}^2}{\text{kg}\cdot\text{m}^2/\text{s}^2} = \text{m}$，与 $y$ 的量纲一致！
- **物理极限检查**：初速度 $v_0$ 越大，穿过电场时间越短，竖直偏转 $|y|$ 越小（反比于 $v_0^2$），合理！

---

## 二、Chap 19 终极综合验收：Quiz 1 逐行解剖（`★★★`）

> **来源**：`02_平时Quiz与解答/Quiz 1.pdf`（10 分），完美串联 **矢量叠加 + 方向踩分点 + 泰勒小量展开 + 大物上简谐振动周期推导**！

### 题干精读
两个半径均为 $R$ 的均匀带电球壳各带正电荷 $+Q$，球心 $O_1, O_2$ 间距为 $2a$。一质量为 $m$、电荷为 **$-q$** 的小粒子位于两球心连线中垂线（$x$ 轴）上的 $P$ 点，距中点 $O$ 的距离为 $d$（满足 **$d \ll a$**）。忽略重力，求：
1. **[6 分]** $P$ 点的电场 $\vec{E}$（题干明确括号提示：**don't forget the direction!**）；
2. **[4 分]** 小粒子 $-q$ 的振动周期 $T$。

### 关键桥梁（提前剧透 Chap 20 高斯定理 1 条结论）
- 均匀带电球壳在**球壳外部**产生的电场，严格等效于把全部电荷 $+Q$ 集中在球心的点电荷：
  $$E_1 = E_2 = \frac{Q}{4\pi\varepsilon_0 r^2}, \qquad r = \sqrt{a^2 + d^2}$$

### 全英文考场满分作答模板（严格对齐 `Solution of quiz 1.pdf` 逐行踩分点！）

> **(1) Electric field at point $P$:**
>
> By Gauss's law, outside each uniformly charged spherical shell, the electric field is the same as that of a point charge $+Q$ at its center:
> $$\vec{E}_1 = \frac{Q}{4\pi\varepsilon_0 r^2}\hat{r}_1, \qquad \vec{E}_2 = \frac{Q}{4\pi\varepsilon_0 r^2}\hat{r}_2, \qquad r = \sqrt{a^2 + d^2}$$
>
> By symmetry, the $y$-components cancel out ($E_{1y} + E_{2y} = 0$), while the $x$-components add up:
> $$E_{\text{total}} = 2 E_1 \sin\theta = 2 \cdot \frac{Q}{4\pi\varepsilon_0 r^2} \cdot \frac{d}{r} = \frac{Qd}{2\pi\varepsilon_0 (a^2 + d^2)^{3/2}}$$
>
> **Direction**: along the $+x$ direction.
>
> **(2) Oscillatory period of the particle $-q$:**
>
> The electrostatic force acting on the charge $-q$ is along the $-x$ direction (restoring force):
> $$F_x = -q E_{\text{total}} = -\frac{qQd}{2\pi\varepsilon_0 (a^2 + d^2)^{3/2}}$$
>
> Since $d \ll a$ (i.e., $\dfrac{d}{a} \ll 1$), by Taylor/binomial expansion:
> $$(a^2 + d^2)^{3/2} = a^3\left(1 + \frac{d^2}{a^2}\right)^{3/2} \approx a^3$$
>
> Setting $d \to x$, Newton's second law gives:
> $$m\frac{d^2 x}{dt^2} = -\frac{qQ}{2\pi\varepsilon_0 a^3}x \implies \frac{d^2 x}{dt^2} + \frac{qQ}{2\pi\varepsilon_0 m a^3}x = 0$$
>
> This is the standard equation for simple harmonic motion ($\dfrac{d^2 x}{dt^2} + \omega^2 x = 0$), with:
> $$\omega = \sqrt{\frac{qQ}{2\pi\varepsilon_0 m a^3}}$$
>
> Therefore, the oscillatory period is:
> $$T = \frac{2\pi}{\omega} = 2\pi\sqrt{\frac{2\pi\varepsilon_0 m a^3}{qQ}}$$

### 双校验
- **量纲检查**：$\dfrac{[\varepsilon_0][m][a]^3}{[q][Q]} = \dfrac{(\text{C}^2\cdot\text{s}^2/(\text{kg}\cdot\text{m}^3))\cdot\text{kg}\cdot\text{m}^3}{\text{C}^2} = \text{s}^2 \implies [T] = \text{s}$，完全正确！
- **物理直觉检查**：电荷 $q, Q$ 越大，恢复力越强，振动越快，周期 $T$ 越小（在分母）；质量 $m$ 越大惯性越大，周期 $T$ 越大（在分子）；间距 $a$ 越大电场越弱，周期 $T$ 越大（在分子），全部自洽！
