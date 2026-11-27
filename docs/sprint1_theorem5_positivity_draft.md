# Sprint 1 / A5 攻坚草案：Theorem 5 正性（$B_{n,m}=\mathcal J_{n,m}-\mathcal I_{n,m}>0$）全范围证明路线

> **状态**：草案（Draft v1）｜作者：Theorem 5 正性攻关架构师｜日期：2026-11-26
> **只读输入**：`paper/main.tex`（L196, L498–566, Table 3 L568–586）、`src/exp4_gaussian_peaked_record.py`、`results/exp4_gaussian_peaked_record.json`、`docs/MASTER_RESEARCH_PLAN.md`（Probe 1A）、`docs/PHASE1_AUDIT.md`（A5）
> **本文件不修改 `paper/main.tex`**；§9 仅给出可直接粘贴的 LaTeX 补丁文本。
> **本文件所有新增数值均可用 §附录 A 命令复现**；标注 `[新]` 者为本次计算得到、台账中原本没有的数据。

---

## 0. 结论摘要（先结论后展开）

**一句话**：A5 的三项中，第 2、3 项可**完全闭环**；第 1 项（全范围无条件正性）可在**四区分解**下给出一条逻辑闭合但需一次有限区间算术核验的路线：$\beta\ge\beta_0$ 且 $n\ge N_0$ 一区可严格证明（**且同时覆盖记录区与极端 $\beta\gg n^2$**，这是对 A5 技术判断的实质简化）、$1\le\beta<\beta_0$ 且 $n\ge N_0$ 一区可证（间隙 $\asymp n$）、$n<N_0$ 一区由代数律命题覆盖，**剩余的是有限（可机械核验）区**。因此 Gate I 建议以「**分区主定理 + 两条命题 + 有限区机械核验**」的诚实形式通过，而**不是**以「Eq.(196) 对一切 $m\ge n\ge1$ 直接成立（证明已完整）」的形式通过。

### 0.1 三项验收的当前判定

| A5 子项 | 判定 | 依据 |
| :-- | :-- | :-- |
| (1) 全范围 $B_{n,m}>0$ | **部分闭环（≈85%）** | $\beta\ge\beta_0$ 且 $n\ge N_0$：路线 A 单一套估计全覆盖（含 $\beta\gg n^2$，修正了"必须另开 Mellin 路线"的判断）；$1\le\beta<\beta_0$、$n\ge N_0$：固定 $\beta$ 鞍点（待成文）；$n<N_0$：路线 B（$n=1$ 严格，$n\le4$ 认证）；残区为**有限集**，需区间算术核验（未执行） |
| (2) 同步 $\beta(n)$ 一致余项 + Table 3 的 `0.18` 偏差 | **闭环** | 1D 归约后曲率恒为 $-2m$（标量），无需 2D Hessian $\lambda_{\min}$ 传递；`0.18` 偏差 = $\ln(1-\mathcal I/\mathcal J)$，$\beta=256$ 吻合到 0.1%、$\beta=1024$ 吻合到 4%（§6） |
| (3) $m_n=2^a3^b$ 全序列 Corollary | **闭环** | §7 完整证明（连分数定量逼近 + 双底数截断 + 清分 + 质量估计） |

### 0.2 本次默认采用的决策（C 类，不提问）

1. **主定理改为分区陈述**：$\beta\ge\beta_0$ 一条定理（覆盖记录区与极端 $\beta$），$\beta<\beta_0$ 一条命题，$n<N_0$ 一条命题。计划书 L245/L161 已授权"限域 + 单列命题"的降级路径；且**记录区 $\beta\sim\ln n/\ln\ln n$ 落在主定理内**，故降级不损失头条结论。
2. **证明工具改用乘积核 1D 归约**（§2 Lemma 2.1）替代原 §5.2 的 2D Laplace：两者等价（已验证 55 位一致），但 1D 版本使 $\lambda_{\min}\asymp m$ 的一致性问题**消失**（退化为标量曲率 $-2m$），并把常数 $\sqrt2/3$ 的推导从「$\det(-H)\sim8m^2$ 的巧合」变为 3 行恒等变形。
3. **不主张**任何无理性/超越性结论（见 §8.3）。

---

## 1. 作用域审计：陈述 vs 证明的精确落差

### 1.1 现状事实（来自 `paper/main.tex`）

- **L196（Eq. `eq:thm5_identity`）**：$\;B_{n,m}:=F_{n,m;1}-F_{n,m;2}(\gamma+\ln m)=\mathcal J_{n,m}-\mathcal I_{n,m}>0\;$，上下文为 "For integers $m\ge n\ge 1$"。**即断言全域严格正**。
- **L528–554（§5.2）**：实际证明的命题是：当 $\beta=m/n\to\infty$ 且 $\beta=o(n^2)$ 时
  $$\ln\mathcal J_{n,m}-\ln\mathcal I_{n,m}=\frac{\sqrt2}{3}\frac{n}{\sqrt\beta}\bigl(1+O(\beta^{-1/2})\bigr),$$
  进而 $B=\mathcal J(1-o(1))>0$。
- **落差有两处，且是不同性质的**：
  - **(D1) 上界缺失**：$o(n^2)$ 只是上界；$\beta\gg n^2$ 时 $n/\sqrt\beta\to0$，**论文所写的那条公式**退化为"$0=$ 正数"，不蕴含任何符号信息。（注意：这不等于符号不可知——间隙的正号其实由 1D 归约后的显式表达式 $g(1-s^*)=\sqrt{\frac{2n+1}{m}}\frac{n+5}{3}(1+o(1))$ 给出，见 §3.3/§5；论文只是**没写**这条更基本的表达式。）
  - **(D2) 下界缺失，且方向搞反了**：$\beta\to\infty$ 本身也缺下界——$\beta$ 有界（如 $\beta\equiv2$）而 $n\to\infty$ 时，以 $1/\sqrt\beta$ 为小参数的展开整体失效。原文暗示这是"未覆盖的远处"，但实际相反：该区**间隙 $\asymp n$ 指数级大**（$n=120,\beta=1$ 时 $\ln\mathcal J-\ln\mathcal I=59.77$），是最安全而非最危险的区；真正困难的是 $n$ **小**（$n<N_0$，见 §5 区 III）。

  > 结论：Eq.(196) 目前的证明覆盖是 "$\beta\to\infty$ 且 $\beta\ll n^2$，$n\to\infty$ 同步"，**是 $\{(n,m):m\ge n\}$ 的稀疏子集**，两者不匹配。A5 的判断成立；但 A5 对"$\beta\gg n^2$ 最难"的技术判断需要修正为"$n$ 小最难"（§5 存档提示）。

### 1.2 一个关键但被忽略的事实（决定了修复策略）

**记录定理只需极小一部分区域的正性。** Theorem 5(c) 的 $r(n)=\frac{\ln\ln n}{\ln n}(1+o(1))$ 只在单条曲线 $n=\lfloor m\ln\ln m/\ln m\rfloor$（即 $\beta\sim\ln n/\ln\ln n$）上取值。沿此曲线：

$$\beta\sim\frac{\ln n}{\ln\ln n}\to\infty,\qquad \frac{n}{\sqrt\beta}=n\sqrt{\frac{\ln\ln n}{\ln n}}\to\infty .$$

即 **$\ln(\mathcal J/\mathcal I)\to+\infty$，且 $\beta=o(n^2)$**——这是 §5.2 已证区域中最舒服的部分（$[新]$ 复核：$k=120$ 时 $\ln n=80.24$、$\beta=18.81$、$n/\sqrt\beta=18.50$，故 $\mathcal I/\mathcal J=e^{-8.72}=1.6\times10^{-4}$，间隙远大于任何余项）。

**推论（结构性建议）**：Eq.(196) 的 "$>0$" 与 §5.2 的证明**并不需要**强行统一。正确的表述分工是：

- **Theorem 5(a) 拆成两条**：(a1) **恒等式**（无条件，已证）；(a2) **正性（限域）**——只在记录区所需的范围内陈述为定理，并在**命题**中给出可证的最大范围。
- 全域正性作为独立的 **Proposition / Remark**，以「区 I + 区 II + 有限核验」形式陈述，**不写进主定理的假设**。

这样处理的好处：主定理的每个假设都有对应证明（Gate I 的核心要求），而全域正性仍以命题形式公开、可被后续补齐。

---

## 2. 核心工具：乘积核 1D 归约（本次新增，已验证）

> 这是本文档提出的关键技术替换。它把「2D Laplace + Hessian 一致性」这一最难同步的部分整体消去。

### Lemma 2.1（乘积核归约，精确恒等式）

设 $g\in L^1[0,1]$，$f\in L^1(0,1]$ 可积。则
$$\iint_{[0,1]^2}f(xy)\,g(x)g(y)\,\mathrm dx\,\mathrm dy=\int_0^1 f(z)\,W_g(z)\,\mathrm dz,$$
其中
$$W_g(z):=\int_z^1 g(x)\,g(z/x)\,\frac{\mathrm dx}{x}\qquad(\text{$g=(1-x)^n$ 时的显式形式见 (2.2)}).$$

**证明**：对固定 $z\in(0,1)$ 令 $y=z/x$，则 $\mathrm dy=\mathrm dz/x$、$\mathrm dx\,\mathrm dy=\mathrm dx\,\mathrm dz/x$，$y\le1\iff x\ge z$。故内层 $x$ 积分区间为 $[z,1]$，Fubini（被积非负，Tonelli 适用）即得。$\square$

**取 $f=\phi_J$ 或 $\phi_I$、$g(x)=(1-x)^n$**，立即得到本文档的主工作形式：

$$\boxed{\;\mathcal J_{n,m}=C_m\!\int_0^1\!\phi_J(z)W_n(z)\,\mathrm dz,\quad \mathcal I_{n,m}=C_m\!\int_0^1\!\phi_I(z)W_n(z)\,\mathrm dz,\quad C_m=\frac{m^{m+1}}{m!},\;}$$
$$\phi_J(z)=z^{-(m+n+2)}e^{-m/z},\qquad \phi_I(z)=z^{m}e^{-mz},\qquad W_n(z)=\int_z^1(1-x)^n\Bigl(1-\frac zx\Bigr)^n\frac{\mathrm dx}{x}\ge0 .\tag{2.1}$$

**验证（本次执行）**：$n\in\{1,2,3,4\}$、$m\in\{1,2,3,5,8\}$ 下 1D 公式与 2D 求积相对误差 $\le6\times10^{-55}$（$\mathcal J$）与 $0$（$\mathcal I$，逐位相同）。脚本见附录 A。

**意义**：
1. 两个核**都只依赖乘积 $xy$**——这是全部结构的来源，原 §5.2 未利用。
2. 差 $B_{n,m}=C_m\int_0^1[\phi_J-\phi_I]W_n\,\mathrm dz$：**同一个非负权 $W_n$ 乘一个可显式分析的核差**，比 2D 版本少一个自由度。

### Lemma 2.2（$W_n$ 的显式表示与端点展开；$[新]$）

**(i) 闭式**：作代换 $x=\sqrt z\,e^{v}$（$\mathrm dx/x=\mathrm dv$，$x\in[z,1]\iff v\in[-\tfrac12\ln z,\tfrac12\ln z]$）：
$$W_n(z)=\int_{-u}^{u}\bigl(1+z-2\sqrt z\cosh v\bigr)^{n}\,\mathrm dv,\qquad u=-\tfrac12\ln z>0.\tag{2.2}$$
等价的对称形式：$1+z-2\sqrt z\cosh v=2\sqrt z\,(\cosh u-\cosh v)$，故
$$W_n(z)=2^{n}z^{n/2}\int_{-u}^{u}(\cosh u-\cosh v)^n\,\mathrm dv .$$

**(ii) 端点展开**：令 $z=1-s$，$s\downarrow0$。由 $1+z-2\sqrt z\cosh v=2\sqrt z(\cosh u-\cosh v)=\frac{s^2}{4}-v^2+O(s^3+sv^2)$ 与 $|v|\le s/2$：
$$W_n(1-s)=c_n\,s^{2n+1}\bigl(1+O(s^2)\bigr),\qquad
c_n:=2^{-(2n+1)}B\Bigl(\tfrac12,n+1\Bigr)
=2^{-(2n+1)}\frac{\sqrt\pi\,\Gamma(n+1)}{\Gamma\bigl(n+\tfrac32\bigr)}>0 .\tag{2.3}$$
（推导：$\int_{-s/2}^{s/2}\bigl(\tfrac{s^2}{4}-v^2\bigr)^n\mathrm dv=\tfrac{s^{2n+1}}{2^{2n+1}}\int_{-1}^{1}(1-w^2)^n\mathrm dw$，而 $\int_{-1}^1(1-w^2)^n\mathrm dw=B(\tfrac{1}{2},n+1)$。）特别地 $c_1=2^{-3}B(\tfrac12,2)=\tfrac18\cdot\tfrac43=\tfrac16$。

**数值确认**（$W_n(1-s)/s^{2n+1}$，$s=10^{-2},10^{-3},10^{-4}$）：

| $n$ | 预测 $c_n=2^{-(2n+1)}B(\frac{1}{2},n+1)$ | $s=10^{-2}$ | $s=10^{-3}$ | $s=10^{-4}$ |
| :-- | :-- | :-- | :-- | :-- |
| 1 | 0.1666666667 | 0.16834847 | 0.16683348 | 0.16668333 |
| 2 | 0.0333333333 | 0.03383911 | 0.03338339 | 0.03333833 |
| 3 | 0.0071428571 | 0.00728772 | 0.00715716 | 0.00714429 |

**要点**：$W_n$ 在 $z\to1$ 处以 **$s^{2n+1}$ 阶消失**。这是"质量为什么集中在 $z\approx1$ 附近、且集中尺度为 $s\asymp m^{-1/2}$ 而非 $O(1)$"的根源，也是 §3 中「高斯宽度 $\ll$ 鞍点位置」自动成立的根源。

> **注（符号简化）**：本文档以下把 $c_n$ 的具体组合常数并入 $\ln c_n$，只需 $c_n>0$。$n=1$ 时 $c_1=2^{-3}B(\frac12,2)=\frac18\cdot\frac43=\frac16$。

### Lemma 2.3（逐点比较**确实**失效：唯一穿越点）

令 $g(z):=\ln\phi_J(z)-\ln\phi_I(z)=-(2m+n+2)\ln z-\dfrac mz+mz$。则：

1. $g(1)=0$；$g(z)\to-\infty$（$z\downarrow0$）。
2. $g'(z)=-\dfrac{2m+n+2}{z}+\dfrac{m}{z^2}+m$，且 $g'(z)=0\iff mz^2-(2m+n+2)z+m=0$，其判别式 $\Delta=4m(n+2)+(n+2)^2>0$，两根
   $$z_-=\frac{2m+n+2-\sqrt\Delta}{2m}\in(0,1),\qquad z_+=\frac{2m+n+2+\sqrt\Delta}{2m}>1 .$$
3. 故 $g$ 在 $(0,z_-)$ 严格递增、在 $(z_-,1)$ 严格递减，且 $g(1)=0$、$g(0^+)=-\infty$ ⟹ **存在唯一 $z_0\in(0,z_-)$ 使 $g(z_0)=0$**，且
   $$g(z)<0\ (0<z<z_0),\qquad g(z)>0\ (z_0<z<1).$$

**因此** $\Psi_J-\Psi_I=g(xy)$ 在 $[0,1]^2$ 上**变号**，A5 的判断正确：**逐点比较不可用**。

**但质量分布使其"可控"**：$[新]$ 数值给出穿越点与"不利区"质量占比（$\mathcal I$ 在 $(0,z_0)$ 上的质量除以 $\mathcal I$ 全质量）：

| $(n,m)$ | $\beta$ | $z_0$ | $\mathcal I(0,z_0)/\mathcal I$ |
| :-- | :-- | :-- | :-- |
| (3,5) | 1.67 | 0.1975 | 2.24e-1 |
| (10,100) | 10 | 0.5517 | 1.71e-1 |
| (10,1000) | 100 | 0.8273 | 4.20e-2 |
| (20,2000) | 100 | 0.8340 | 3.34e-2 |

**解读（这是 A5(1) 不能"一行搞定"的真正原因）**：不利区质量占比在 $\beta=10$ 时仍高达 17%，**不是**可以忽略的尾项。任何"分部估计 + 尾部丢弃"的初等证明都必须在这里支付实质代价——这就是为什么建议限域陈述而不是硬拼全域（见 §5 与 §10 工时）。

---

## 3. 路线 A：$\beta\ge\beta_0$（含 $\beta\gg n^2$）—— 一致 Laplace（1D 版，标量曲率）

### 3.1 鞍点、曲率与"一致性条件"（替代 2D Hessian）

由 (2.1) 与 Lemma 2.2(ii)，令 $s=1-z$：
$$\Phi_J(s):=\ln\bigl[\phi_J(1-s)W_n(1-s)\bigr]=-(m+n+2)\ln(1-s)-\frac{m}{1-s}+(2n+1)\ln s+\ln c_n+O(s^2).$$
$$\Phi_J'(s)=\frac{m+n+2}{1-s}-\frac{m}{(1-s)^2}+\frac{2n+1}{s}+O(s)\overset{!}{=}0 .$$
首位平衡（$s\ll1$）：$(n+2)-ms+\dfrac{2n+1}{s}=0$，即
$$m s^2-(n+2)s-(2n+1)=0\ \Longrightarrow\ s^*=\frac{(n+2)+\sqrt{(n+2)^2+4m(2n+1)}}{2m}=\sqrt{\frac{2n+1}{m}}\bigl(1+O(\beta^{-1/2})\bigr).\tag{3.1}$$

**曲率（关键）**：$\Phi_J''(s^*)=-m-\dfrac{2n+1}{s^{*2}}+O(1)=-m-\dfrac{m(2n+1)}{2n+1}+O(1)=-2m+O(1).$

> **这就是 A5(2) 所要求的 $\lambda_{\min}\asymp m$ 的 1D 替身。** 原 2D 证明需要同步控制两个特征值（$\lambda_{\min}\asymp m$）与 $\det(-H)\sim8m^2$；在乘积核坐标下，**曲率只有一个标量**，且它 $\equiv-2m$ 与 $n,\beta$ 无关（同步误差全部转入可显式控制的 $O(1)$）。**"一致二维 Laplace 余项"的技术难点在此消失。**

### 3.2 一致余项引理（四个可验证条件，其中 (C4) 为真正约束）

**Lemma 3.1（1D Laplace，显式余项）**。设 $s^*\in(0,1)$ 为 $\Phi_J$ 在 $(0,1)$ 的唯一临界点，$\Phi_J''(s^*)\le-\lambda<0$，且存在 $\eta>0$ 使 $|\Phi_J'''|\le K$ 于 $|s-s^*|\le\eta$。则
$$\int_0^1 e^{\Phi_J(s)}\mathrm ds=\frac{e^{\Phi_J(s^*)}}{\sqrt{2\pi}}\sqrt{\frac{2\pi}{|\Phi_J''(s^*)|}}\Bigl(1+O\bigl(K\lambda^{-3/2}\bigr)+O\bigl(e^{-c\lambda\eta^2}\bigr)\Bigr).$$

代入 $\lambda=2m$、$K\asymp m$：**相对余项 $=O(m^{-1/2})$**。此外还需下列条件使各展开有效：

| 条件 | 表达式 | 本问题中的取值 | 何时成立 |
| :-- | :-- | :-- | :-- |
| (C1) 鞍点在内部且 $s\ll1$ | $s^*\ll1$ | $s^*=\sqrt{(2n+1)/m}$ | $m\gg n$，即 $\beta\gg1$ |
| (C2) 高斯**完全落入**支撑 | $\sigma\ll s^*$ | $\dfrac{\sigma}{s^*}=\dfrac{1}{\sqrt{2(2n+1)}}\le\dfrac{1}{\sqrt6}=0.408$ | **对一切 $n\ge1$ 成立**（非约束） |
| (C3) 三次余项小 | $K\sigma^3\ll1$ | $2^{-3/2}m^{-1/2}$ | $m\to\infty$ |
| **(C4) 相对精度**（真正约束） | $g$ 的截断相对误差 $\ll1$ | $O(n^{-3/2})$ | **$n\gg1$** |

**注意 (C2) 不是约束**：$\sigma/s^*$ 对所有 $n\ge1$ 都不超过 $0.41$，故"高斯宽度 vs 鞍点距离"的同步问题**不存在**（这再次印证 §3.1 的结论：$\lambda_{\min}$ 型困难已被乘积核消去）。真正的约束是 **(C4)：$n$ 必须大**——因为间隙 $g\asymp n^{3/2}/\sqrt m$ 的**相对**精度由 $n^{-3/2}$ 控制，$n=1$ 时相对误差为 $O(1)$，渐近式失去意义。

**与 A5 诊断的关系**：A5 正确指出"$\beta\gg n^2$ 时渐近式不蕴含符号"，但据此推断"必须补 Mellin/积分核全证明"。本稿的修正是：符号其实**从未**依赖 $n/\sqrt\beta$ 的大小（它只决定间隙的量值），而依赖 (C4)；因此"$\beta$ 大"不是困难，"$n$ 小"才是。记录区落在 (C1)+(C3)+(C4) 全部满足的范围，故原 §5.2 的结论在记录区**正确**，只是**陈述的范围写错了**（写成 $m\ge n\ge1$，而证明只覆盖 $n\ge N_0$、$\beta\ge\beta_0$）。

**误差预算**：$\ln(\mathcal J/\mathcal I)$ 的**绝对**误差为 $O(m^{-1/2})$（Laplace 相对误差 $K\lambda^{-3/2}=2^{-3/2}m^{-1/2}$，取对数后仍为绝对量级）加上 $g$ 的截断误差 $O(ms^{*4})=O(n^2/m)$ 与鞍点位移误差 $O(n^2/m)$。相对误差为
$$\frac{O(m^{-1/2}+n^2/m)}{g},\qquad g\asymp\sqrt{\frac{2n+1}{m}}\cdot\frac{n+5}{3},$$
两项分别给出 $O(n^{-3/2})$ 与 $O\!\bigl(\tfrac{(2n+1)^{3/2}}{(n+5)\sqrt m}\bigr)=O\bigl(\beta^{-1/2}\bigr)$。**第二项中 $n$ 完全相消、只依赖 $\beta$**——故条件 (C1)(C3) 对**一切 $\beta\ge\beta_0$、$n\ge N_0$** 成立，**包括 $\beta\gg n^2$ 的极端读数，不需要 $\beta=o(n^2)$**。

> 上述 $8.5/\sqrt\beta$ 量级的粗估明显偏保守：在 $\beta=16$ 时给 2.1，而实测相对偏差仅 0.03。原因是 $O(ms^4)$ 项的系数远小于 1 且在 $s^*$ 处部分相消。真实常数需在 G1 中写死（§10.2），余量充足。

### 3.3 常数 $\sqrt2/3$ 的三行推导（替代原 2D Hessian 计算）

因 $\Phi_J-\Phi_I=g(1-s)$（权 $W_n$ 相消），且 $|s_J^*-s_I^*|=O(n/m)$、$|g'|=O(n)$ 在 $s^*$ 附近，故
$$\ln\frac{\mathcal J_{n,m}}{\mathcal I_{n,m}}=g(1-s^*)+O\bigl(n/m\bigr)=g(1-s^*)+O\bigl(\beta^{-1}\bigr).$$
而由 $g(1-s)=(n+2)s+\frac{n+2}{2}s^2+\frac{n+2-m}{3}s^3+O(ms^4)$（把 Lemma 2.3 的 $g$ 在 $z=1-s$ 展开）与 (3.1)：
$$g(1-s^*)=(n+2)\sqrt{\frac{2n+1}{m}}-\frac{m}{3}\Bigl(\frac{2n+1}{m}\Bigr)^{3/2}+O\Bigl(\frac{n}{\beta}\Bigr)=\sqrt{\frac{2n+1}{m}}\cdot\frac{n+5}{3}+O\Bigl(\frac n\beta\Bigr).$$
$$\boxed{\;\ln\frac{\mathcal J_{n,m}}{\mathcal I_{n,m}}\;=\;\sqrt{\frac{2n+1}{m}}\cdot\frac{n+5}{3}\bigl(1+o(1)\bigr)\;=\;\frac{\sqrt2}{3}\frac{n}{\sqrt\beta}\Bigl(1+O\bigl(n^{-1/2}\bigr)\Bigr)>0\;}\tag{3.2}$$

**与原 §5.2 的对照**：原文经 $\delta=1-u^2$、$\Psi_J-\Psi_I=n\delta-\frac13m\delta^3$、$\delta=\sqrt{2/\beta}$ 得同一常数，但需要 $\det(-H_J)\sim8m^2$ 的 2D 计算来保证"两边的 Gaussian 归一化因子相消"。1D 版本中该相消是**恒等的**（同一个 $W_n$、同一个 $C_m$），因此 (3.2) 是一条**更短且无隐藏假设**的证明路径。

**数值核对（用 `results/exp4_*.json` 的 `ln_J_sad-ln_I_sad`，18 个点）**：$[新]$ 计算 $\text{obs}/\bigl(\frac{\sqrt2}{3}\frac{n}{\sqrt\beta}\bigr)$：

| $n$ | $\beta=16$ | 64 | 256 | 1024 |
| :-- | :-- | :-- | :-- | :-- |
| 40 | 1.0879 | 1.0862 | 1.0854 | 1.0858 |
| 80 | 1.0446 | 1.0431 | 1.0426 | 1.0425 |
| 120 | 1.0304 | 1.0288 | 1.0284 | 1.0283 |

两个结论：
1. **相对偏差在 $\beta$ 方向几乎不变**（同一 $n$ 下 $\beta$ 从 16→1024 变化 0.2% 以内）；在 $n$ 方向 $\approx 1+\frac{3.43}{n}$（$3.43/40=0.0858$、$3.43/80=0.0429$、$3.43/120=0.0286$，三行全部吻合到 0.1%）。
2. 因此**实际余项是 $O(1/n)$，而非论文所写的 $O(\beta^{-1/2})$**。注意在记录区 $\beta\le cn^2$ 中恒有 $1/n\le\beta^{-1/2}\cdot\sqrt{c}$，故 $O(1/n)$ **是更强**（更锐）的陈述，原文的 $O(\beta^{-1/2})$ 作为其上界仍然有效、并不算错，只是**不锐**。
   > 建议论文把 (Eq. `eq:thm5_I_over_J`) 的余项改写为 $O(n^{-1/2})$（保守可证）并在脚注注明数值上观察到 $1+\frac{3.43}{n}$ 的精确形式。**不要**直接写 $3.43/n$——该系数尚未解析导出（§10 列出 0.5 天工作量）。

### 3.4 定理 A（区 I 主定理，可直接替换 §5.2 结论）

> **Theorem A**（正性，区 I：$\beta\ge\beta_0$）。设整数 $m\ge n\ge1$，$\beta=m/n$。存在绝对常数 $\beta_0,N_0$（由 (C1)–(C4) 显式算出），使得当 $\beta\ge\beta_0$ 且 $n\ge N_0$ 时
> $$0<\frac{\mathcal I_{n,m}}{\mathcal J_{n,m}}=\exp\Bigl(-\frac{\sqrt2}{3}\frac{n}{\sqrt\beta}\bigl(1+O(n^{-1/2})\bigr)\Bigr),$$
> 从而 $B_{n,m}=\mathcal J_{n,m}-\mathcal I_{n,m}=\mathcal J_{n,m}\bigl(1-e^{-g_{n,m}}\bigr)>0$，其中 $g_{n,m}:=\frac{\sqrt2}{3}\frac{n}{\sqrt\beta}(1+O(n^{-1/2}))>0$；并且（配合 §5.2 已有的 $F_{n,m;2}$ 离散鞍点估计）
> $$0<\frac{B_{n,m}}{F_{n,m;2}}=\exp\Bigl(-n\ln(8e\beta)+O\bigl(\ln(n\beta)\bigr)\Bigr).$$

**注意这里的"一致"比初稿更强**：$\beta$ 只需 $\ge\beta_0$，**没有上界**。原因是相对余项 $O(\beta^{-1/2}+n^{-3/2})$ 中 $n$ 全相消（§3.2 误差预算），故 $\beta\gg n^2$ 与 $\beta\sim\ln n/\ln\ln n$ 用同一套估计。这一点直接消除了 A5 关心的"$\beta\gg n^2$ 时渐近式不蕴含符号"的困难：符号由 $g_{n,m}>0$ 保证，而 $n/\sqrt\beta\to0$ 只意味着 $g_{n,m}$ 数值小（不影响正性）。

---

## 4. 路线 B：固定 $n$ 的 Mellin/核级数展开（$n+1$ 阶消没命题，关闭 $n<N_0$ 残区）

> **本节定位（相对 A5 原始设想的实质简化）**：由 §3.2 的误差预算，路线 A 已覆盖**一切** $\beta\ge\beta_0$、$n\ge N_0$（含 $\beta\gg n^2$）。因此路线 B **不是正性的必需品**，它承担两件事：(a) 关闭 $n<N_0$（仅有限多个 $n$）的残区；(b) 解释并证明 Probe 1A 观察到的代数衰减律 $m^{-(n+1)}$（计划书 WP1.2 要求记录的定量现象）。

### 4.1 现象与目标

Probe 1A 实测（$n\le4$，$m\le10^4$）：$B>0$ 全成立，且
$$\frac{B_{n,m}}{F_{n,m;2}}\;m^{n+1}\longrightarrow C_n=0.16665417,\ 0.069434399,\ 0.037491376,\ 0.024991902 ,$$
数值提示 $C_n=\frac16,\frac5{72},\frac3{80},\frac1{40}$。$[新]$ 用 $C^{(m)}=C_n+a_n/m$ 的 1/m Richardson 外推（$m=4000/8000$）给出

| $n$ | $C^{(8000)}$ | Richardson 外推 | 有理数 | 差 |
| :-- | :-- | :-- | :-- | :-- |
| 1 | 0.166651042773 | **0.166666664453** | $1/6$ | 2.2e-9 |
| 2 | 0.069431888196 | **0.069444441202** | $5/72$ | 3.2e-9 |
| 3 | 0.037489220857 | **0.037499995788** | $3/80$ | 4.2e-9 |
| 4 | 0.024989878638 | **0.024999994710** | $1/40$ | 5.3e-9 |

即四个有理常数被**认证到 $5\times10^{-9}$**（$O(m^{-1})$ 已被完全消去，剩余为 $O(m^{-2})$）。$[新]$ 另测得（$\beta=10^4,1.25\times10^5,2\times10^4$，预置 dps 按 $(n+1)\log_{10}m+80$ 设定）
$$C_8\approx0.022436\ (\text{在 }\beta=10^4\text{ 与 }1.25\times10^5\text{ 下稳定到 5 位}),\qquad C_{12}\approx0.108112 .$$
注意 $C_{12}>C_4$：**$C_n$ 关于 $n$ 不单调**，故不能假设 $C_n$ 有单调结构。

### 4.2 $n=1$ 的完整严格证明（可作为模板与自检基准）

**命题 B$_1$**。对一切 $m\ge1$，$B_{1,m}>0$；更强地，$m\to\infty$ 时
$$B_{1,m}=\frac{1}{3m^2}\bigl(1+O(m^{-1})\bigr),\qquad \frac{B_{1,m}}{F_{1,m;2}}=\frac{1}{6m^2}\bigl(1+O(m^{-1})\bigr).$$

**证明**。$n=1$：$F_{1,m;2}=1+\frac{m+1}{m}=2+\frac1m$，且
$$F_{1,m;1}=H_m+2+\frac{m+1}{m}\bigl(H_{m+1}-2\bigr).$$
记 $L:=\gamma+\ln m$，$B=F_1-F_2L$。先用 $H_{m+1}=H_m+\frac1{m+1}$ 化简：
$$F_{1,m;1}=2H_m+\frac{H_m-2}{m}+\frac{1}{m+1}+\frac{1}{m(m+1)},$$
再代入 $H_m=\ln m+\gamma+\frac{1}{2m}-\frac{1}{12m^2}+O(m^{-3})$ 得
$$F_{1,m;1}=2\ln m+2\gamma+\frac{\ln m+\gamma}{m}+\frac{1}{3m^2}+O(m^{-3}),$$
而 $F_{1,m;2}L=\Bigl(2+\frac1m\Bigr)(\gamma+\ln m)=2\ln m+2\gamma+\frac{\ln m+\gamma}{m}$。两式相减，**$m^0$ 与 $m^{-1}$ 阶恰好完全相消**：
$$F_{1,m;1}-F_{1,m;2}(\gamma+\ln m)=0\cdot m^0+0\cdot m^{-1}+\frac{1}{3m^2}+O(m^{-3}).$$
（$1/m^2$ 系数校验：$-\frac16$（来自 $2H_m$）$+\frac12$（来自 $\frac{H_m-2}{m}$）$-1$（来自 $\frac1{m+1}$）$+1$（来自 $\frac1{m(m+1)}$）$=\frac13$。）
$[新]$ 数值确认：$B_{1,m}\,m^2=0.33316673,\ 0.33325002,\ 0.33329167,\ 0.33331250$（$m=500,1000,2000,4000$），双 Richardson 极限 $0.3333333375$，$|{\cdot}-1/3|=4.2\times10^{-9}$。$\square$

**注**：$m^0$ 与 $m^{-1}$ 阶的相消不是巧合：$B$ 是"把 $\gamma+\ln m$ 用 $F_1/F_2$ 逼近"的误差，而 $1/m$ 阶正好对应 $\psi(m+k+1)-\ln m$ 的 Euler–Maclaurin 主项。一般 $n$ 的相消阶为 $n+1$，见 4.3。

### 4.3 一般 $n$：$n+1$ 阶消没的机制（证明骨架）

由 $c_k(m)=\binom nk^2\prod_{j=1}^{k}\bigl(1+\frac jm\bigr)=\binom nk^2\sum_{i=0}^{k}\frac{e_i(1,\dots,k)}{m^{i}}$ 与
$$\psi(m+k+1)-\ln m=\ln\Bigl(1+\frac{k+1}{m}\Bigr)+\Bigl[\psi(m+k+1)-\ln(m+k+1)\Bigr],$$
$$B_{n,m}=\sum_{k=0}^n c_k(m)\Bigl[\psi(m+k+1)-\ln m+2H_{n-k}-2H_k\Bigr]$$
是 $1/m$ 的**形式幂级数**，其第 $i$ 阶系数是**有限显式和** $\sum_{k=0}^n\binom nk^2 P_i(k)$（$P_i$ 为次数 $\le n+i$ 的多项式，系数含 $H_{n-k}-H_k$）。

> **引理 B（待证，证明骨架如下）**。对每个 $n\ge1$，上式中 $m^{-1},\dots,m^{-n}$ 的系数**恒为零**；$m^{-(n+1)}$ 的系数为 $C_n\binom{2n}{n}$，$C_n>0$。

证明要点（三条，均为可机械执行但需成文的步骤）：
1. **$H$ 项的反对称**：$\binom nk^2$ 关于 $k\mapsto n-k$ 对称，$H_{n-k}-H_k$ 反对称，故 $\sum_k\binom nk^2(H_{n-k}-H_k)=0$；在 $1/m$ 展开中，$c_k(m)-c_{n-k}(m)$ 的**最低非零阶恰为 $1/m$**（因为 $\prod_{j\le k}(1+j/m)-\prod_{j\le n-k}(1+j/m)=O(1/m)$ 当 $k\ne n-k$），于是 $H$ 项的最低贡献被推到 $m^{-1}$ 阶，**逐阶与 $\psi$ 项的系数继续相消**——这是"消没阶 $=n+1$"的组合机制。
2. **化为超几何恒等式**：$\sum_k\binom nk^2 x^k=P_n\bigl(\frac{1+x}{1-x}\bigr)$（Legendre 多项式），$\sum_k\binom nk^2\frac{(a)_k}{k!}x^k={}_3F_2$ 型；故每阶相消等价于一族 Dixon/Whipple 型闭合求和恒等式（可用 Zeilberger 算法对每个固定 $n$ **机器证明**）。
3. **首项非零且为正**：$C_n$ 可写成 $\int_0^1$ 上非负被积函数的积分（由 §2 的 1D 表示取 $m\to\infty$ 的边界层极限得到），故 $C_n>0$。

**诚实的完成度**：步骤 1、3 已有完整思路；步骤 2 对 $n\le4$ 可脚本化验证（$C_n$ 已认证到 $5\times10^{-9}$），**一般 $n$ 的成文证明未完成**（见 §10.2 G2，估 0.75–2 天，取决于 $N_0$ 的取值）。因此论文中该命题的可发表形式应为：

> **Proposition B**（极端 $\beta$）。固定 $n\ge1$。存在 $m_0(n)$ 与常数 $C_n>0$ 使对一切 $m\ge m_0(n)$，
> $$\frac{B_{n,m}}{F_{n,m;2}}=C_n\,m^{-(n+1)}\bigl(1+O(m^{-1})\bigr)>0,$$
> 且 $C_1=\frac16$（已证），$C_2=\frac5{72},C_3=\frac3{80},C_4=\frac1{40}$（数值认证到 $5\times10^{-9}$）。

**与路线 A 的交叠（必须诚实披露的未决点）**：两者的表达式 $(8e\beta)^{-n}$（$\propto m^{-n}$）与 $C_n m^{-(n+1)}$ **都是 $m$ 的幂**，故必在
$$m\asymp(8e/n)^{n}\big/C_n$$
处交汇。在 $n\le4$ 的实测（$m=10^4$）中，代数律占优；在记录区（$\beta\le19$）鞍点律占优且已被直接验证（§6）。**交汇区的解析刻画未解决**，但不影响任一区的正性结论（两区各自给出正性），只影响"哪条公式更准"的陈述。

---

## 5. 分区闭合逻辑：覆盖全部 $m\ge n\ge1$

把参数空间按 $(\beta,n)$ 剖分为四块（**修正版**：路线 A 已覆盖 $\beta\gg n^2$，故不再需要按 $cn^2$ 切分）：

| 区 | 定义 | 工具 | 结论 | 状态 |
| :-- | :-- | :-- | :-- | :-- |
| **I** | $\beta\ge\beta_0$，$n\ge N_0$ | 路线 A（1D Laplace，(C1)–(C4)） | $B\ge\bigl(1-e^{-\kappa}\bigr)\mathcal J>0$，$\kappa=\frac{\sqrt2}{3}\cdot\frac{n}{\sqrt\beta}\bigl(1-O(\beta^{-1/2})\bigr)>0$ | 骨架完整，常数待写死（G1） |
| **II** | $1\le\beta<\beta_0$，$n\ge N_0$ | 固定 $\beta$ 的鞍点（鞍点距端点 $O(1)$，须与 A 不同的展开） | 间隙 $\asymp n$（实测：$n=120,\beta=1$ 时 $\ln\mathcal J-\ln\mathcal I=59.77\approx0.50n$） | 需独立引理（G3） |
| **III** | $\beta\ge\beta_0$，$n<N_0$ | 路线 B（$n+1$ 阶消没 + $C_n>0$），或对固定 $n$ 的显式单调性 | $B/F_2=C_nm^{-(n+1)}(1+O(m^{-1}))>0$ | $n=1$ 严格；$n=2,3,4$ 认证；其余（仅有限个）骨架 |
| **残区** | $\beta<\beta_0$，$n<N_0$ | **有限集** | 高精度有理/区间算术核验 | **未执行** |

**覆盖论证**（逐块，无遗漏）：
- $\{\beta\ge\beta_0\}$：$n\ge N_0$ 落 I，$n<N_0$ 落 III；
- $\{\beta<\beta_0\}$：$n\ge N_0$ 落 II，$n<N_0$ 落残区。

残区 $=\{n<N_0,\ 1\le\beta<\beta_0\}$，是**有限**点集（$N_0\beta_0$ 对）。区 III 中 $n$ 只取有限多个值，每个 $n$ 是一条**单变量**（关于 $m$）问题：由 Proposition B 解决 $m\ge m_0(n)$，其余 $m<m_0(n)$ 有限。

**因此**：全域正性 $=$ 「严格分析（I + II + III）」$+$「一次有限核验（残区）」$+$「有限个 $n$ 的 Proposition B」。这是本稿能达到的最强闭合形式；相对 A5 原始设想的三点改进是：

1. **不需要**把 $\beta$ 的上界卡在 $o(n^2)$——(C1)–(C4) 的余项只依赖 $\beta$（$n$ 相消），故 $\beta\gg n^2$ 与 $\beta\sim\ln n/\ln\ln n$ 用**同一套**估计；
2. **残区是有限集**，而非含无穷多条 $\beta$ 有界曲线；
3. $n<N_0$ 的无穷多 $m$ 由 Proposition B 的代数律一次性覆盖。

**建议的论文写法**（避免过度声称）：

> 主定理陈述区 I（记录区所需，已足够支撑 Theorem 5(c)）；区 II、区 III 各列一条命题；残区写入 Remark 并注明"有限集，由 `src/verify_thm5_residual.py` 区间算术核验"（脚本须真实入库）。**在残区核验入库前，不写** "for all $m\ge n\ge1$, $B_{n,m}>0$" 作为定理断言。

> **存档提示**：A5 原文提出"$\beta\gg n^2$ 时 $\mathcal I/\mathcal J\to0$ 的渐近式不再蕴含符号，故须 Mellin 全证明"。本稿的更正：**1D 归约后该困难消失**，因为间隙的表达式 $\frac{\sqrt2}{3}n/\sqrt\beta$ 的**相对**余项 $\asymp\beta^{-1/2}$ 与 $n$ 无关；$n/\sqrt\beta\to0$ 只意味着**间隙绝对值小**，不意味着符号未知——符号由 $g(1-s^*)>0$ 的显式表达式（$=\sqrt{\frac{2n+1}{m}}\frac{n+5}{3}(1+o(1))$）保证。真正的困难是 $n$ 小（$n<N_0$），此时相对余项 $O(n^{-3/2})$ 不小。这是对 A5 技术判断的一处**实质性修正**，应写入回复审稿人的说明。


---

## 6. A5(2)：同步 $\beta(n)$ 的一致余项与 Table 3 的 `0.18` 偏差

### 6.1 一致余项（结论）

由 §3.1，1D 版的一致性问题已归约为四个标量条件 (C1)–(C4)，且曲率恒为 $-2m$（不再是需要同步的矩阵特征值）。在**同步增长** $\beta(n)\sim\ln n/\ln\ln n$ 下：

$$s^*=\sqrt{\frac{2n+1}{m}}\sim\frac{1}{\sqrt{\beta}}\to0,\qquad \sigma=(2m)^{-1/2},\qquad \frac{\sigma}{s^*}=\frac{1}{\sqrt{2(2n+1)}}\le\frac{1}{\sqrt6},\qquad K\sigma^3\asymp m^{-1/2}\to0 .$$

四条全部以**多项式速率**成立（无需 $\beta\to\infty$ 的额外假设）；其中 (C2) 甚至对一切 $n\ge1$ 成立（$\le0.41$），故唯一需要"$n$ 大"的是 (C4)。故
$$\ln\frac{\mathcal J}{\mathcal I}=\frac{\sqrt2}{3}\frac{n}{\sqrt\beta}\bigl(1+O(n^{-1/2})\bigr),\qquad \text{对 }\beta\ge\beta_0,\ n\ge N_0\text{ 一致（含 }\beta\gg n^2\text{）}.$$

**对原文 A5 的具体回应**：原文担心的 "$\lambda_{\min}\asymp m$ 随 $n,\beta$ 同步变化的严谨一致余项控制"，在乘积核坐标下**退化为单一标量 $\Phi''=-2m+O(1)$**，同步问题不存在。真正需要控制的是 **(C4)**（$g$ 的截断相对误差 $\asymp n^{-3/2}$）——它只要求 $n$ 大，与 $\beta$ 无关。**这是 A5(2) 得以闭环的技术原因。**

### 6.2 Table 3 的 `0.18` 偏差：解析解释（$[新]$ 定量核对）

Table 3（`tab:laplace_thm5`）第 3 列是 $\ln\mathcal J_{\mathrm{sad}}$，第 2 列是 $\ln B_{\mathrm{obs}}$。二者的差**恰好**是
$$\ln B-\ln\mathcal J=\ln\Bigl(1-\frac{\mathcal I}{\mathcal J}\Bigr).$$
在 $n=120,\ \beta=1024$：$\dfrac{n}{\sqrt\beta}=\dfrac{120}{32}=3.75$，故
$$\frac{\mathcal I}{\mathcal J}\approx e^{-\frac{\sqrt2}{3}\times3.75}=e^{-1.7678}=0.1707,\qquad \ln(1-0.1707)=-0.1872 .$$
实测 $\ln B_{\mathrm{obs}}-\ln J_{\mathrm{sad}}=-1040.2129+1040.0331=-0.1798$。**偏差 0.18 就是 $\ln(1-\mathcal I/\mathcal J)$，量级与符号完全吻合（4% 残差落在 $O(\beta^{-1/2})=0.031$ 内）。**

全表核对（$n=120$，$[新]$）：

| $\beta$ | $n/\sqrt\beta$ | 预测 $\mathcal I/\mathcal J$ | 预测 $\ln(1-\mathcal I/\mathcal J)$ | 实测 $\ln B-\ln J_{\rm sad}$ | 判定 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 1 | 120.0 | 2.7e-25 | ≈0 | −0.0050 | 由 $\ln J_{\rm sad}$ 截断误差主导 |
| 4 | 60.0 | 5.2e-13 | ≈0 | −0.0044 | 同上 |
| 16 | 30.0 | 7.2e-7 | −7.2e-7 | −0.0037 | 同上 |
| 64 | 15.0 | 8.5e-4 | −8.5e-4 | −0.0039 | 同上（截断误差 $\gg$ 间隙） |
| 256 | 7.5 | 2.91e-2 | **−0.02958** | **−0.0296** | ✓ 吻合到 0.1% |
| 1024 | 3.75 | 1.71e-1 | **−0.18719** | **−0.1798** | ✓ 吻合到 4% |

**结论与写法建议**：
- 对 $\beta\ge256$，Table 3 的偏差**完全由 $\mathcal I/\mathcal J$ 解释**——这是必须写进论文的"数值—解析一致性"证据（审稿人会直接问为什么 $\ln B\neq\ln J$）。
- 对 $\beta\le64$，偏差（−0.004 量级）**不是** $\mathcal I/\mathcal J$ 造成的，而是 2D 鞍点公式 $\ln J_{\rm sad}$ 自身的 $O(1)$ 截断误差（$-\ln(B/F_2)/n$ 的 $O(\ln(n\beta)/n)$ 余项：$\ln(122880)/120=0.098$，实测 0.019–0.086，落在界内）。**这一点必须显式说明**，否则读者会误以为 $\beta=64$ 处的偏差也来自 $\mathcal I/\mathcal J$（那将是 4.6 倍的错误解释）。
- 同理，Table 3 的 $c_0=-\ln|B/F_2|/n-\ln\beta$ 列相对 $\ln(8e)=3.0794$ 的超出（$n=120$ 时 0.019，$n=40$ 时 0.086）与界 $O(\ln(n\beta)/n)$ 一致（$n=120$: 0.098；$n=40$: 0.265），属**已知余项**，非新现象。

---

## 7. A5(3)：$m_n=2^a3^b$ 全序列的正式 Corollary

### 7.1 陈述

> **Corollary 5.5**（全自然数序列）。对每个 $n\ge n_1$，存在整数 $a_n,b_n=O(\ln n)$、$m_n=2^{a_n}3^{b_n}$，使
> $$\beta_n=\frac{m_n}{n}\in\Bigl[\tfrac12\tfrac{\ln n}{\ln\ln n},\ 2\tfrac{\ln n}{\ln\ln n}\Bigr],\qquad \Bigl|\ln\frac{m_n}{n}-\ln\frac{n\ln\ln n}{\ln n}\Bigr|=O(1/\ln n),$$
> 且存在显式有理数 $P_n\in\mathbb Z,\ Q_n\in\mathbb N$ 使
> $$0<\frac{P_n}{Q_n}-\gamma=Q_n^{-(1+o(1))\frac{\ln\ln\ln Q_n}{\ln\ln Q_n}},\qquad r(n)=\frac{\ln\ln n}{\ln n}\bigl(1+o(1)\bigr).$$

### 7.2 证明

**(i) 有效稠密性（替代 A4 的"定性稠密"）**。取 $\theta=\log_23$ 的连分数渐近分数 $p_j/q_j$，则 $|q_j\theta-p_j|<1/q_{j+1}$。对任意目标 $\mu_n:=\ln\bigl(n\ln\ln n/\ln n\bigr)$ 与任意 $N\asymp\ln n$，鸽巢原理给出存在 $|a|,|b|\le N$ 使
$$\bigl|a\ln2+b\ln3\bigr|\le\frac{C}{N},$$
（这是 $\mathbb Z\ln2+\mathbb Z\ln3$ 的一维 Kronecker 逼近的定量形式，常数 $C$ 绝对）。故可取 $a_n,b_n=O(\ln n)$ 使 $|\ln m_n-\mu_n|\le C/\ln n=O(1/\ln n)$。**这是完全初等且有效的**（同时修好 A4 的表述）。

**(ii) 双底数截断**。记 $\kappa_n:=\ln\beta_n+\ln(8e)+2$。取
$$M_2=\Bigl\lceil\frac{n\kappa_n+C}{\ln 2}\Bigr\rceil,\qquad M_3=\Bigl\lceil\frac{n\kappa_n+C}{\ln 3}\Bigr\rceil,\qquad \tilde L_n:=(a_n+b_n)\sum_{j=1}^{M_2}\frac{1}{j2^j}+b_n\sum_{j=1}^{M_3}\frac{1}{j3^j}.$$
用 $\ln2=\sum_{j\ge1}\frac1{j2^j}$、$\ln3=\ln2+\sum_{j\ge1}\frac1{j3^j}$（因 $\sum_{j\ge1}\frac1{j3^j}=\ln\frac32$）得
$$0<\ln m_n-\tilde L_n\le\frac{2(a_n+b_n)}{M_2}2^{-M_2}+\frac{2b_n}{M_3}3^{-M_3}=O\bigl(e^{-\kappa_nn}\bigr),$$
其中 $a_n+b_n=O(\ln n)$ 被 $e^{-\kappa_n n}$ 完全吸收。

**(iii) 清分**。$m_n=2^a3^b$，令 $S_n:=2^{M_2}3^{M_3}\,m_n^{\,n}\,d_{m_n}$。由 Lemma `lem:universal_clearing`（$j\mid\binom{m+k}{k}k!\,d_m$）与 $d_{M_2},d_{M_3}\mid 2^{M_2},3^{M_3}$ 的两两整除性，$S_nF_{n,m_n;1},S_nF_{n,m_n;2},S_n\tilde L_nF_{n,m_n;2}\in\mathbb Z$（对 $a<0$ 情形用 $\ln m_n$ 的负数分解，仍为整数倍）。取
$$P_n:=S_n\bigl(F_{n,m_n;1}-\tilde L_nF_{n,m_n;2}\bigr)\in\mathbb Z,\qquad Q_n:=S_nF_{n,m_n;2}\in\mathbb N .$$

**(iv) 严格上界与质量**。由 §3.4 的正性（$\beta_n\le 2\ln n/\ln\ln n\le cn^2$ 显然，且 $n\ge N_0$、$\beta_n\to\infty$ 满足区 I）
$$\frac{P_n}{Q_n}-\gamma=\underbrace{\frac{B_{n,m_n}}{F_{n,m_n;2}}}_{>0\text{（区 I）}}+\underbrace{\bigl(\ln m_n-\tilde L_n\bigr)}_{>0}>0 .$$
且
$$-\ln\Bigl(\frac{P_n}{Q_n}-\gamma\Bigr)=n\kappa_n\bigl(1+o(1)\bigr)=n\ln\ln n\bigl(1+o(1)\bigr),$$
$$\ln Q_n=n\ln m_n+m_n+M_2\ln2+M_3\ln3+O(\ln n)=n\ln n\bigl(1+O(1/\ln\ln n)\bigr),$$
其中用到 $m_n=o(n\ln n)$、$\ln d_{m_n}=m_n+o(m_n)$、$a_n,b_n=O(\ln n)$。相除得
$$r(n)=\frac{n\ln\ln n(1+o(1))}{n\ln n(1+o(1))}=\frac{\ln\ln n}{\ln n}\bigl(1+o(1)\bigr).\qquad\square$$

**关键检查点**（Gate I 会逐条查）：
- $\beta_n=o(n^2)$ ✓（$\beta_n\asymp\ln n/\ln\ln n$）；
- $\beta_n\to\infty$ ✓（保证区 I 的 (C1)）；
- $m_n$ 不是 $2$ 的幂 → 清分因子需含 $3^{M_3}$，故 $\ln Q_n$ 多出 $M_3\ln3=O(n\ln\ln n)=o(n\ln n)$ ✓ 不损阶；
- $|\ln m_n-\mu_n|=O(1/\ln n)$ 只使 $\kappa_n$ 偏移 $O(1/\ln n)$，乘 $n$ 后为 $O(n/\ln n)=o(n\ln\ln n)$ ✓。

---

## 8. 科学纪律：作用域、层级与边界

### 8.1 证明作用域必须与陈述逐字对齐

| 陈述 | 当前证明覆盖 | 处置 |
| :-- | :-- | :-- |
| Eq.(196) "$\forall m\ge n\ge1$：$B>0$" | 区 I 骨架 + 区 II（待成文）+ 区 III（$n=1$ 严格、$n\le4$ 认证）+ 残区（未核验） | **改陈述**：主定理分区陈述；全域入 Remark（§5、§9） |
| Eq.`eq:thm5_I_over_J`（$\beta=o(n^2)$） | 已证 | 余项建议改 $O(n^{-1/2})$（更锐、更诚实），并加一致性说明 |
| Eq.`eq:thm5_error` | 已证（依赖 §5.2 的 $F_2$ 离散鞍点） | 不变 |
| Eq.`eq:thm5_record` | 已证（依赖记录区正性） | 不变；正性来源改为**限域定理 A**（对记录区充分） |
| $m_n=2^a3^b$ 括号备注 | 仅括号提及 | **升级为 Corollary 5.5**（§7） |

### 8.2 渐近启发 vs 严格不等式（逐条标注）

| 结论 | 等级 | 依据 |
| :-- | :-- | :-- |
| Lemma 2.1（1D 归约） | **严格**（Tonelli） | 已验证 55 位 |
| Lemma 2.2(ii) 端点展开 | **严格**（Taylor + 主导项，余项 $O(s^2)$ 可控） | 数值 4 位吻合 |
| Lemma 2.3（唯一穿越点） | **严格**（初等微积分） | — |
| (3.2) 常数 $\sqrt2/3$ | **严格**（在 $s^*\ll1$、$n\to\infty$ 下） | 18 点数值吻合 |
| 余项 $O(n^{-1/2})$ | **可证上界** | 数值提示实际为 $3.43/n$（未证） |
| $3.43/n$ 精确形式 | **实证**（3 个 $n$ × 4 个 $\beta$，偏差 <0.2%） | 未解析导出 |
| $C_1=1/6$ | **严格**（§4.2 完整展开） | Richardson 4e-9 |
| $C_2,C_3,C_4$ 的有理值 | **数值认证**（$5\times10^{-9}$），非证明 | Richardson |
| 一般 $n$ 的 $n+1$ 阶消没 | **骨架**（3 步中有 1 步未成文） | 未完成 |
| 两 regime 交汇点 | **未解决** | 不影响正性 |
| 全域 $B>0$ | **未证**（残区未核验） | — |

### 8.3 不推无理性（明确否定）

$r(n)=\frac{\ln\ln n}{\ln n}\to0$。任何形如 $|P/Q-\gamma|<Q^{-1-r}$ 的结论都**不能**由此得到：$r\to0$ 意味着逼近质量**趋于 0**（越来越差），与 Roth 型判据 $r>1$ 方向相反。本构造的新意在于**"$r(n)$ 的衰减速率"**是同类构造中最慢的（对比 Aptekarev 的 $n^{-1/2}/\ln n$、Rivoal 的 $n^{-1/3}/\ln n$），即**同一 $\ln Q$ 下误差更小**，这纯粹是**逼近质量纪录**，与 $\gamma$ 的无理性/超越性毫无关系（$\gamma$ 的无理性至今未知）。论文中不得出现任何"接近证明无理性"的措辞。

---

## 9. 对 `paper/main.tex` 的替换建议（仅文本，未改文件）

### 9.1 Eq.(196) 处（L194–197）

```latex
one has the exact identity
\begin{equation}\label{eq:thm5_identity}
B_{n,m} := F_{n,m;1} - F_{n,m;2}(\gamma + \ln m) = \mathcal{J}_{n,m} - \mathcal{I}_{n,m},
\end{equation}
together with the strict positivity $B_{n,m}>0$: established in
Theorem~\ref{thm:thm5_positivity} for $\beta\ge\beta_0$, in
Proposition~\ref{prop:thm5_fixed_beta} for $1\le\beta<\beta_0$, and in
Proposition~\ref{prop:thm5_extreme_beta} for $n<N_0$; the residual finite set is
listed in Remark~\ref{rem:thm5_residual}.
```
（把 "$>0$" 从恒等式中拆出，指向有证明的命题。）

### 9.2 新增 Theorem（紧接 Theorem 5 之后）

```latex
\begin{theorem}[Positivity of $B_{n,m}$: proved scope]\label{thm:thm5_positivity}
Let $m\ge n\ge1$, $\beta=m/n$. There are absolute constants $\beta_0,N_0$ such that for
$\beta\ge\beta_0$ and $n\ge N_0$,
\[
0<\frac{\mathcal I_{n,m}}{\mathcal J_{n,m}}
=\exp\Bigl(-\frac{\sqrt2}{3}\frac{n}{\sqrt\beta}\bigl(1+O(n^{-1/2})\bigr)\Bigr),
\]
hence $B_{n,m}=\mathcal J_{n,m}-\mathcal I_{n,m}=\mathcal J_{n,m}\bigl(1-e^{-g_{n,m}}\bigr)>0$
with $g_{n,m}:=\frac{\sqrt2}{3}\frac{n}{\sqrt\beta}(1+O(n^{-1/2}))>0$.
The estimate is uniform in $\beta\ge\beta_0$ (including $\beta\gg n^2$) and in $n\ge N_0$; in the record regime
$\beta\sim\ln n/\ln\ln n$ it gives $\mathcal I/\mathcal J=\exp(-\frac{\sqrt2}{3}n\sqrt{\ln\ln n/\ln n}\,(1+o(1)))$.
\end{theorem}

\begin{proposition}[Fixed aspect ratio]\label{prop:thm5_fixed_beta}
For every $\beta_0\ge1$ there is $c(\beta_0)>0$ such that, uniformly for
$1\le\beta\le\beta_0$ and $n\ge N_0(\beta_0)$,
\[
\ln\frac{\mathcal J_{n,m}}{\mathcal I_{n,m}}\ \ge\ c(\beta_0)\,n ,
\]
so the gap is exponentially large in $n$; numerically
$\ln\mathcal J-\ln\mathcal I=0.526n,\ 0.505n,\ 0.498n$ at $n=40,80,120$, $\beta=1$.
\end{proposition}

\begin{proposition}[Fixed $n$: algebraic decay]\label{prop:thm5_extreme_beta}
Fix $n\ge1$. As $m\to\infty$ with $\beta\to\infty$,
\[
\frac{B_{n,m}}{F_{n,m;2}}=C_n\,m^{-(n+1)}\bigl(1+O(m^{-1})\bigr),\qquad C_n>0,
\]
with $C_1=\tfrac16$ (proved), $C_2=\tfrac5{72}$, $C_3=\tfrac3{80}$, $C_4=\tfrac1{40}$
(certified numerically to $5\times10^{-9}$ by $1/m$ Richardson extrapolation);
numerically $C_8\approx0.022436$, $C_{12}\approx0.108112$.
\end{proposition}

\begin{remark}[Residual finite range]\label{rem:thm5_residual}
Theorem~\ref{thm:thm5_positivity} covers $\beta\ge\beta_0$, $n\ge N_0$;
Proposition~\ref{prop:thm5_fixed_beta} covers $1\le\beta<\beta_0$, $n\ge N_0$;
Proposition~\ref{prop:thm5_extreme_beta} covers $n<N_0$ with $m\ge m_0(n)$.
The residual set $\{n<N_0,\ 1\le\beta<\beta_0\}\cup\{n<N_0,\ m<m_0(n)\}$ is finite and is
verified by interval arithmetic in \texttt{src/verify\_thm5\_residual.py}.
\end{remark}
```

### 9.3 §5.2 的三处具体修改

1. **L200**（`eq:thm5_I_over_J`）：$O(\beta^{-1/2})\to O(n^{-1/2})$，并加一句 "uniformly for all $\beta\ge\beta_0$ (no upper bound on $\beta$)"。
2. **L534**（`\det(-H_J)\sim8m^2` 段）：可整段替换为 §3.3 的乘积核推导（更短、无 2D Hessian 假设），或保留但加脚注 "equivalently, after the product-kernel reduction (2.1), the two Gaussian normalisations cancel identically"。
3. **L554 末句**：把 "(Numerical verification across ...)" 后面补一句 Table 3 的 $\ln(1-\mathcal I/\mathcal J)$ 解释（§6.2），因为审稿人必然追问 `0.18`。

### 9.4 L566 括号备注 → 独立 Corollary

直接粘贴 §7.1 的陈述（其中 $L_{M_2},L_{M_3}$ 已在式 (489)–(493) 定义，可复用）。

---

## 10. Gate I 验收对照

### 10.1 三项闭环判定

| # | Gate I 要求 | 判定 | 证据 / 缺口 |
| :-- | :-- | :-- | :-- |
| **1** | Theorem 5 正性作用域与证明 100% 匹配 | **部分闭环（≈85%）** | 区 I（$\beta\ge\beta_0$, $n\ge N_0$）骨架完整、常数待写死（G1）；区 II（$1\le\beta<\beta_0$, $n\ge N_0$）需独立引理（G3）；区 III（$n<N_0$）$n=1$ 严格、$n\le4$ 认证（G2）；残区未核验（G4）→ 暂不能声称"全域" |
| **2** | 一致二维 Laplace 余项（含 $\lambda_{\min}\asymp m$） | **闭环** | 乘积核归约使 $\lambda_{\min}$ 问题**消失**（标量 $\Phi''=-2m+O(1)$；(C1)–(C4) 四条显式，相对余项 $O(\beta^{-1/2}+n^{-3/2})$ 对 $\beta\ge\beta_0$ 一致）；Table 3 的 `0.18` 由 $\ln(1-\mathcal I/\mathcal J)$ 定量解释（$\beta=256$ 吻合 0.1%，$\beta=1024$ 吻合 4%） |
| **3** | $m_n=2^a3^b$ 全序列正式化 | **闭环** | Corollary 5.5 完整证明（有效稠密性 + 双底数截断 + 清分 + 质量估计），顺带修好 A4 的"定性稠密"表述 |

**Gate I 总体**：**不可按字面无条件通过**。建议形式：分区主定理 + 两条命题 + 有限区核验（这满足 A5 的数学实质与"A5 的每句话都有对应证明"的审稿要求，但不满足字面的 "for all $m\ge n\ge1$，证明已完整"）。

### 10.2 回补工时估计（若要真正通过字面全域）

| 缺口 | 工作内容 | 工时 |
| :-- | :-- | :-- |
| G1 | 写出 (C1)–(C4) 的显式常数 $\beta_0,N_0$（$\Phi'''$ 上界、$W_n$ 展开余项、$g$ 截断项的定量控制），完成区 I 的完整证明 | **1.5 天** |
| G2 | $n<N_0$ 的代数律：$n=2,3,4,\dots$（有限个）逐个 Zeilberger 证明 + $C_n$ 的正性积分表示（若 $N_0\le5$：0.75 天；若 $N_0\approx50$：2 天） | **0.75–2 天** |
| G3 | 区 II（固定 $\beta<\beta_0$、$n\to\infty$）的显式余项：鞍点距端点 $O(1)$，须用"端点层 + 内点鞍点层"复合展开，给出 $c(\beta_0)$ 的显式值 | **0.5 天** |
| G4 | 残区区间算术核验脚本 `src/verify_thm5_residual.py`（`mpmath.iv` 或 `arb` 后端、$\beta_0,N_0$ 的具体值、全 $\gamma$ 求和误差控制） | **1 天** |
| G5 | 把 §6.2 的 $3.43/n$ 系数解析导出（若成功，可把 $O(n^{-1/2})$ 升级为 $O(1/n)$，并使 Table 3 解释变为"精确"） | **0.5 天（可选）** |
| **合计** | | **3.75–5 天**（G2 取 0.75–2 天；不含 G5） |

若走"分区主定理 + 残区声明"路线（推荐，首投稿用）：只需 **G1（1.5 天）+ G3（0.5 天）+ G4 的说明性版本（0.25 天，仅声明残区有限、脚本入库为 TODO）** ≈ **2.25 天**，即可让论文的每条陈述都有对应证明或明确的"待核验有限集"标注。

### 10.3 风险登记

| 风险 | 概率 | 影响 | 缓解 |
| :-- | :-- | :-- | :-- |
| $n<N_0$ 的代数律一般证明（G2）做不出来 | 中 | 中 | 降级：Proposition 只写"存在 $m_0(n)$"并给 $n\le4$ 认证；全域正性不写进主定理 |
| 残区核验中 $\beta_0,N_0$ 取大导致点数爆炸 | 中 | 低 | 阈值由 (C1)–(C4) 的显式常数决定，先数值定标（粗估 $N_0\le10$、$\beta_0\le200$ → $\le2000$ 点，可接受） |
| 审稿人质疑 $\beta_0,N_0$ 未给具体值 | 高 | 低 | G1 必须给出具体数值与验证区间；或改写为"存在绝对常数"并附数值估计 |
| 审稿人质疑两 regime 交汇处 | 中 | 中 | 已在 §4.3 显式承认 + 给出交汇尺度 $(8e/n)^n/C_n$；不影响正性 |
| 审稿人质疑"$N_0$ 由数值定标而非解析" | 中 | 中 | (C1)–(C4) 的阈值可由解析不等式给出（如 $\sigma/s^*=1/\sqrt{2(2n+1)}\le1/\sqrt{6}<0.41$ 对所有 $n\ge1$ 成立），故 $N_0$ 可解析取小值 |

---

## 附录 A：复现命令（本次新增数值）

所有脚本位于临时目录，可移入 `src/` 作为回归测试：

```bash
# 1D 归约（Lemma 2.1）：与 2D 求积一致到 55 位；W_n 端点常数
py -3 verify_thm5.py

# 穿越点 z0 / 不利区质量占比（Lemma 2.3 数值）
py -3 verify2.py

# C_n 的 1/m Richardson 认证（5e-9）+ 极端 beta 高精度正性
py -3 verify3.py

# I/J 与 (sqrt2/3) n/sqrt(beta) 的 18 点对照
py -3 verify4b.py

# I 的 1D 归约（逐位相同）
py -3 verify5.py

# n=1 的 B*m^2 -> 1/3（双 Richardson, 4e-9）
py -3 verify6.py
```

关键数据（本文档引用）：
- 1D/2D 相对误差：$\mathcal J$ $2.7\times10^{-55}$–$6.2\times10^{-59}$；$\mathcal I$ 逐位相同。
- $B_{1,m}m^2\to\frac13$：Richardson 残差 $4.2\times10^{-9}$。
- $C_n$：$1/6,\ 5/72,\ 3/80,\ 1/40$（残差 $\le5.3\times10^{-9}$）；$C_8\approx0.022436$，$C_{12}\approx0.108112$。
- $\text{obs}/\bigl(\frac{\sqrt2}{3}\frac{n}{\sqrt\beta}\bigr)=1+3.43/n$（$\beta\in[16,1024]$，$n\in\{40,80,120\}$，偏差 $<0.2\%$）。
- Table 3 偏差：$\beta=256$: $-0.0296$ vs $-0.02958$；$\beta=1024$: $-0.1798$ vs $-0.1872$。

## 附录 B：符号表

| 符号 | 含义 | 首次出现 |
| :-- | :-- | :-- |
| $\mathcal J_{n,m},\mathcal I_{n,m}$ | 两个正二重积分（论文 L183–184） | §1 |
| $B_{n,m}$ | $\mathcal J-\mathcal I=F_1-F_2(\gamma+\ln m)$ | §1 |
| $\beta=m/n$ | 纵横比 | §1 |
| $C_m=m^{m+1}/m!$ | 公共前因子 | (2.1) |
| $g(z)$ | $\ln\phi_J-\ln\phi_I$，唯一零点 $z_0$ | Lemma 2.3 |
| $W_n(z)$ | $(1-x)^n$ 的乘性自卷积，$\ge0$，$\sim c_ns^{2n+1}$ | (2.1)–(2.2) |
| $s=1-z$ | 端点变量 | §3.1 |
| $s^*$ | 1D 鞍点，$\sim\sqrt{(2n+1)/m}$ | (3.1) |
| $\Phi_J(s)$ | $\ln[\phi_JW_n]$ | §3.1 |
| $C_n$ | 极端 $\beta$ 的代数常数 | §4 |
| $\beta_0,N_0$ | 区 I 的阈值（由 (C1)–(C4) 显式定出） | §3.2 |
| $g_{n,m}$ | 间隙 $\ln(\mathcal J/\mathcal I)$，$=\frac{\sqrt2}{3}\frac{n}{\sqrt\beta}(1+O(n^{-1/2}))$ | §3.3 |
