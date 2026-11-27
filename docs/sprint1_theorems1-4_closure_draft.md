# Sprint-1 严格化收口草案：Theorem 1–4

> 角色：解析数论证明架构师（只读 `paper/src`，只写本文件；**未改动 `paper/main.tex`**，供排版 lane 合并）。
> 日期：2026-11-26。基线：`paper/main.tex` L92–158（陈述）、L296–494（证明）、`src/exp1..exp3`、`results/exp1..exp3*.json`、`docs/PHASE1_AUDIT.md` A2–A4。
> 本文件是**可并入论文的严格化补丁草案**，不是论文本身；每条断言均带 `[已证]`/`[探针]`/`[待攻克]` 标签与证据出处。

---

## 0. 约定、证据等级与硬边界

### 0.1 标签定义

| 标签 | 含义 |
|---|---|
| `[已证]` | 本草案内含完整推导，或由文献标准定理直接给出；不依赖未验证数值。 |
| `[探针]` | 高精度数值/符号计算支持，但未成为定理；给出可复现的键名与算法。 |
| `[待攻克]` | 明确写出缺口、缺口为何必要、以及可执行的收口路线。 |

### 0.2 记号

$a:=p+3$，$\Lambda:=n^{(a-1)/a}$，$\varepsilon:=n^{-1/a}=\Lambda/n$，$t=\Lambda s=zn$，$\mu:=\ln n$，$L(x)$ 为 $\ln\Gamma(x+1)$ 的 Stirling 主部 $(x+\tfrac12)\ln x-x+\tfrac12\ln2\pi$。$\varphi_0^{\pm}(s):=s\left(a-a\ln s+\ln x\pm2\pi i\right)$；$\varphi_n^{\pm}$ 为含 $\varepsilon$ 修正的完整相位（显式展开见 §1.8 (E1)）。$\omega_{\pm k}:=x^{1/a}e^{\pm2\pi i k/a}$。

### 0.3 **硬边界声明（不含任何无理性结论）**

所有 T1–T4 构造的逼近质量均满足 $r(n)\to0$，故**不支持 $\gamma\notin\mathbb{Q}$**，也不支持任何"$r>1$ 判据"式的无理性推断：

| 定理 | $r(n)$ 主项 | 极限 | 证据 |
|---|---|---|---|
| T1（固定 $p$） | $\dfrac{(p+3)(1-\cos\frac{2\pi}{p+3})}{n^{1/(p+3)}\ln n}$ | $0$ | `results/exp1_wva_correction.json` → `asymptotics[p=2,n=400].r_scaled = 2.6756`，`th_r_scaled = 3.4549`；$n^{-1/5}\ln n$ 因子使 $r\to0$ |
| T2（$p=\alpha\ln n$，$\alpha<\alpha_c$） | $C(\alpha)/(\ln n)^2$ | $0$ | `exp2_polylog_scaling.json` → `C_sup = 13.68217692771423`，$\sup C(\alpha)=2\pi^2\ln2$ |
| T3（$G_{n,m,p}$） | $2\pi^2\ln\ln n/(\ln n)^2$ | $0$ | `exp2...json` → `thm3_saddle_mp[3].r_ln2_over_lnln = 14.9562 < 19.7392`（$\ln n=10^{16}$ 仍在上爬） |
| T4（$X_n=2^{a}3^{b}$） | $3\ln(1+\sqrt3)/\ln n$ | $0$ | `exp3_scaled_argument.json` → `kappa_star = 3.015157616227143`，`high_n_rows[4].r_ln_n = 1.0544`（$n=640$，仍在 $O(1/\ln n)$ 预渐近区） |

**审稿级措辞建议**：T1–T4 的价值在于"刷新记录/纠正文献"，任何"逼近 $\gamma$ 的无理性"表述必须删除；唯一接近 $r=1$ 的是 T5 的 $\ln\ln n/\ln n\to0$，仍 $<1$。

---

## 1. 块 (a)：Theorem 1 的全局最速下降闭环

### 1.1 切片平面、奇点集与同伦不变量 `[已证]`

由反射公式（`main.tex` L298–305）：
$$
F_n^{(I|p)}(x)=n!^{2-p}\int_\Sigma \frac{\Gamma(t+n+1)^p}{\Gamma(t+1)^{p+3}\Gamma(n+1-t)^2}\,\frac{\pi^2x^t}{\sin^2(\pi t)}\frac{dt}{2\pi i}. \tag{1.1}
$$

**奇点集**：$1/(\sin^2\pi t)$ 在 $t\in\mathbb{Z}$ 二阶极点；$1/\Gamma(t+1)$ 整（$\Gamma$ 无零点）；$(t+1)_n^p$ 为多项式（分子）。故被积函数 $g_{n,p}(t)$ 在 $\mathbb{C}$ 上的极点集恰为 $\{0,1,\dots,n\}$（阶 2），全部在实轴上。于是

$$\mathbb{H}_+:=\{\operatorname{Im}t>0\}\ \text{上 } g_{n,p}\ \text{全纯，且}\ \mathbb{H}_+\ \text{单连通}.$$

**推论（同伦不变性，无需绕数论证）**：若 $\Gamma_+,\Gamma_+'\subset\mathbb{H}_+$ 有相同端点，则 $\int_{\Gamma_+}g=\int_{\Gamma_+'}g$。这是本草案中**唯一真正必需的拓扑事实**，也直接封死"围道是否会意外拾取 $\omega_0$ 处留数"的追问：$\omega_0=x^{1/a}$ 处**无极点**（$x>0$ 非整数时），且 $\Sigma$ 的上弧不可能穿过实轴，故 $\omega_0$ 处的"实鞍点"对 $F$ 的贡献恒为零——不是"被避开"，而是**在 $\mathbb{H}_+$ 内根本不存在对应临界点**（§1.2）。

**$z$ 平面与 $s$ 平面的对应**（澄清 A2 中"切口 $(-\infty,0]\cup[1,\infty)$"的措辞）：

| 变量 | 切口 | 极点梯 | 鞍点位置 |
|---|---|---|---|
| $z=t/n$ | $(-\infty,0]\cup[1,\infty)$ | $\{0,\tfrac1n,\dots,1\}$ | $z_*=\varepsilon s_*=O(n^{-1/a})$（边界层，退化为 $0$） |
| $s=t/\Lambda$ | $(-\infty,0]\cup[1/\varepsilon,\infty)$ | $\{0,\varepsilon/n,\dots,1/\varepsilon\}$ | $s_*=\omega_{\pm1}+O(\varepsilon)=O(1)$ |

$z=\varepsilon s$ 正是切口 $[1,\infty)\mapsto[1/\varepsilon,\infty)$ 的伸缩。**A2 要求的"$\mathbb{C}\setminus((-\infty,0]\cup[1,\infty))$"是 $z$ 平面表述，但鞍点在 $z$ 平面退化为 $0$**；因此**全局引理必须在 $s$ 平面（$z=0$ 的 $\varepsilon$-blow-up）陈述**，否则"$\operatorname{Re}\varphi<\operatorname{Re}\varphi(\omega_{\pm1})$"无意义。这是对审计措辞的必要修正，不是回避。

### 1.2 Lemma A1（临界点唯一性 + 高阶分支非鞍点）`[已证]`

**断言**：设 $a=p+3\ge3$，$x>0$。则
1. $\varphi_0^{+}$ 在 $\mathbb{H}_+$ 内**恰有一个**临界点 $\omega_{+1}$；$\varphi_0^{-}$ 在 $\mathbb{H}_-$ 内恰有一个 $\omega_{-1}$。
2. 对 $k\ge1$，$\varphi_0^{\pm\prime}(\omega_{\pm k})=\pm\,2\pi i\,(1-k)$；故 $k\ge2$ 时 $\omega_{\pm k}$ **不是**临界点。
3. 即使忽略 (2)，$\operatorname{Re}\varphi_0(\omega_{\pm k})=a x^{1/a}\cos\frac{2\pi k}{a}$ 关于 $k$ 严格递减（$0<2\pi k/a\le\pi$），故 $\operatorname{Re}\varphi_0(\omega_{\pm1})-\operatorname{Re}\varphi_0(\omega_{\pm k})=a x^{1/a}\bigl[\cos\frac{2\pi}{a}-\cos\frac{2\pi k}{a}\bigr]>0$。

**证明**：$\varphi_0^{\pm\prime}(s)=\ln x-a\ln s\pm2\pi i$。$\ln$ 在主支 $|\arg s|<\pi$ 上单射，方程 $a\ln s=\ln x\pm2\pi i$ 在主支上唯一解 $s=x^{1/a}e^{\pm2\pi i/a}=\omega_{\pm1}$；而 $\mathbb{H}_\pm$ 的辐角集 $(0,\pi)$、$(-\pi,0)$ 均含于主支，故 (1)。(2)：在 $\omega_{+k}$ 处 $a\ln\omega_{+k}=\ln x+2\pi ik$，代入得 $\ln x-(\ln x+2\pi ik)+2\pi i=2\pi i(1-k)$。(3)：$\cos$ 在 $(0,\pi]$ 严格递减。$\square$

**意义**：(3) 是"排除 $\omega_{\pm2},\dots$"的**双重保险**。审计担心"多鞍点竞争"，实际有两层原因使其不成立：它们连临界点都不是；即便强行在它们的"高度"上取水平集，指数也严格低 $a x^{1/a}[\cos\frac{2\pi}{a}-\cos\frac{2\pi k}{a}]$（$a=5$：$5(0.309+0.809)=5.59$，是 $O(1)$ 的正间隙，$\varepsilon$-修正无法吃掉）。

### 1.3 Lemma A3（谷 / 峰 / 边界三分）`[已证]`

沿射线 $s=re^{i\alpha}$（$r\to\infty$）：
$$\operatorname{Re}\varphi_0^{+}(s)=-a r\cos\alpha\,(\ln r-1)+a r\,\alpha\sin\alpha+r\cos\alpha\ln x-2\pi r\sin\alpha+o(r).$$
故（$r\to\infty$，$\alpha\ne\pm\pi/2$）：
- $\cos\alpha>0$（右半平面）$\Rightarrow \operatorname{Re}\varphi_0\to-\infty$（**凹谷**）；
- $\cos\alpha<0$（左半平面）$\Rightarrow \operatorname{Re}\varphi_0\to+\infty$（**凸峰**）；
- $r\to0$：$\operatorname{Re}\varphi_0\to0$（分支点，有限高度）；
- 沿虚轴 $s=iy$（$y\to+\infty$）：**精确** $\operatorname{Re}\varphi_0^{+}(iy)=\bigl(\frac{a\pi}{2}-2\pi\bigr)y=\frac{\pi(a-4)}{2}y$。故 $a>4$（即 $p\ge2$）时为峰，$a=4$ 时为零，$a<4$（$p\le0$）时为谷。**注意此处 $\pm2\pi is$ 项贡献 $-2\pi y$，不可漏。**

**推论**：任何水平集 $\{\operatorname{Re}\varphi_0=c\}$ 在右半平面内有界、在左半平面与上半虚轴方向无界；下降路径的"出口"只能朝右半平面。

### 1.4 **反例：全局不等式在整半平面内为假**（必须改写 A2 的措辞）`[已证]`

A2 写作"$\operatorname{Re}\varphi_n^{\pm}(s)<\operatorname{Re}\varphi_n^{\pm}(\omega_{\pm1})$ 全局成立"。**这在开半平面 $\mathbb{H}_+$ 内就是假的。** 实轴上 $\operatorname{Re}\varphi_0^{+}(y)=y\bigl(a-a\ln y+\ln x\bigr)$（$y>0$），由 $\partial_y=a-a\ln y+\ln x-a=\ln x-a\ln y$ 得唯一极大点 $y=x^{1/a}=\omega_0$，故
$$\sup_{y>0}\operatorname{Re}\varphi_0^{+}(y)=a x^{1/a}\quad(\text{在 } \omega_0 \text{ 处取到}).$$
而 $\operatorname{Re}\varphi_0^{+}(\omega_{+1})=a x^{1/a}\cos\frac{2\pi}{a}$。又 $\varphi_0^{+\prime}(\omega_0)=2\pi i\ne0$，故沿内法向
$$\operatorname{Re}\varphi_0^{+}(\omega_0+i\eta)=a x^{1/a}-2\pi\eta+O(\eta^2).$$
于是对 $0<\eta<\eta_{\max}:=\frac{a x^{1/a}}{2\pi}\bigl(1-\cos\frac{2\pi}{a}\bigr)$，点 $s=\omega_0+i\eta\in\mathbb{H}_+$ 满足
$$\operatorname{Re}\varphi_0^{+}(\omega_0+i\eta)>a x^{1/a}\cos\frac{2\pi}{a}=\operatorname{Re}\varphi_0^{+}(\omega_{+1}).$$
数值（$x=1,a=5$）：$\eta_{\max}=0.550$；$\eta=0.05$ 时左端 $=4.6858$，右端 $=1.5451$。**失效区域恰是"被禁用的"实鞍点 $\omega_0$ 的一个内邻域——这正是定理的全部内容所在。**

**结论**：正确的陈述只能是
$$\operatorname{Re}\varphi_n^{\pm}(s)<\operatorname{Re}\varphi_n^{\pm}(s_*)\quad\text{对所有 }s\in\Gamma_\pm\setminus\{s_*\}\ (\text{形变路径}),$$
而非"对所有 $s\in\mathbb{H}_\pm$"。这一条必须改写，否则审稿人一行反例即可击穿。

### 1.5 Lemma A4（局部最速下降正规形）`[已证]`

$\varphi_n^{\pm\prime\prime}(s_*)=-a/s_*+O(\varepsilon)$，非退化。局部下降方向为 $\arg(s-s_*)\in\{\tfrac{\theta}{2},\tfrac{\theta}{2}+\pi\}$（$\theta=\arg s_*=2\pi/a$），因
$$\operatorname{Re}\bigl[\tfrac12\varphi''(s_*)(s-s_*)^2\bigr]<0\iff \cos(\pi-\theta+2\arg(s-s_*))=-1 .$$
在此两方向上取 $\Gamma_\pm^{\rm loc}=\{s_*+\rho e^{i\theta/2},|\rho|\le R\sigma_z\}$，$R\to\infty$ 慢于 $\ln n$，则
$$\int_{\Gamma_\pm^{\rm loc}}e^{\Lambda\varphi_n^{\pm}(s)}\,ds=\pm\,e^{\Lambda\varphi_n^{\pm}(s_*)}\sqrt{\frac{2\pi\Lambda}{-\varphi_n^{\pm\prime\prime}(s_*)}}\Bigl(1+O\bigl(\Lambda|\varphi'''|\sigma_z^3\bigr)\Bigr),$$
$\sigma_z:=(\Lambda|\varphi''|)^{-1/2}$。**这是标准 Laplace 方法，含误差项的完整形式；无缺口。**

### 1.6 Lemma A5（存在性：$\Gamma_\pm$ 上除鞍点外严格不等式）`[待攻克]`

**精确陈述（建议并入论文的形态）**：存在 $\eta=\eta(a,x)>0$ 与分段 $C^1$ 路径 $\Gamma_\pm\subset\mathbb{H}_\pm$，$\Gamma_\pm$ 连接 $\Sigma_\pm$ 的两端，使
$$\operatorname{Re}\varphi_n^{\pm}(s)\le \operatorname{Re}\varphi_n^{\pm}(s_*)-\eta\min\bigl(1,|s-s_*|^2/\sigma_z^2\bigr)\quad (s\in\Gamma_\pm),\tag{1.2}$$
且等号仅于 $s=s_*$（加性常数为 $o(1)$ 时结论不变）。

**已具备的三块拼图**：A1（唯一临界点）、A3（谷/峰分类）、A2（半平面同伦不变）+ A4（局部）。缺的只有**整体的连通性**：

- **缺口 1（Stokes 段）**：由 §1.4，$\Gamma_\pm$ 从"左端"（$\operatorname{Re}t<0$ 一侧）出发时，$t$ 沿负实轴方向 $\operatorname{Re}\varphi\to+\infty$，路径必须从峰区下行；它与实轴鞍点 $\omega_0$ 的邻域（高度 $a x^{1/a}$，且 $\omega_0$ 本身不可达）之间会形成一段 $\operatorname{Re}\varphi>\operatorname{Re}\varphi(s_*)$ 的连接段（Stokes 段）。该段的贡献**不**指数小，它必须与 §1.1 的留数和（即离散和）精确相消。这正是这些线性型"极其精巧的相消"的解析体现，**不能靠"沿路径严格递减"一句话带过**。
- **缺口 2（尾部）**：$\Gamma_\pm$ 的两端到达 $|s|\to\infty$ 或 $s\to0$ 时，$(1-e^{2\pi i\Lambda s})^{-2}$ 修正（即 $1/\sin^2$ 的精确因子）不再 $\to1$；需证尾部对积分的贡献 $\le e^{\operatorname{Re}\varphi(s_*)\Lambda-c\Lambda}$。

**两条可执行收口路线（按性价比排序）**：

- **(R1) 绕过拓扑：离散 Laplace + 相消。** 直接对 $F_n^{(I|p)}(x)=F_{n;2}(\gamma+\ln x)-F_{n;1}$ 的两个**正项和**做离散 Laplace（§2.2 的 B2），得 $F_{n;2},F_{n;1}$ 各自的主项（均为 $e^{a\Lambda}$ 级）；再做差。难点是差分为 $e^{a(1-\cos)\Lambda}$ 级——这恰是把"围道两鞍点"翻译成"两条正和之差"的代数版本，与 T2/T3 用 §2 的一致引理完全同构。**优点**：完全避开 §1.4 的 Stokes 段；**代价**：需要 $F_{n;1}$ 的离散 Laplace 主项（含 $\sum_k a_k w_k$ 型的 $k$-导数展开）。
- **(R2) 绕过围道：$p=2$ 递推 + Birkhoff–Trjitzinsky。** 见 §1.9；由差分方程直接读出指数率，与围道完全独立。**优点**：双轨互证，正面回应 WvA Prop 2.8；**代价**：需 Zeilberger 证书（符号计算，未执行）。

> 结论：A2 的"全局最速下降引理"目前应标为 `[待攻克]`，但缺口已被压缩为**一个**可陈述的引理（1.2），且两条独立路线均不依赖它。

### 1.7 显式 $C_1(x,p)$、$C_2(x,p)$、$\Phi_n(x,p)$ `[已证至 $o(1)$]`

#### (i) 离散和 $F_{n;2}$ 的常数 $C_2$

项比（`main.tex` 隐含；本草案独立导出）：
$$\frac{a_{k+1}}{a_k}=\frac{x\,(n-k)^2(n+k+1)^p}{(k+1)^{p+3}},\qquad a_k=\binom nk^2\binom{n+k}{k}^p\frac{x^k}{k!}.$$
设 $k_*=\Lambda s$。对 $n!,(n+k)!,(n-k)!,k!$ 逐项作 Stirling 展开 $L(m)=(m+\tfrac12)\ln m-m+\tfrac12\ln2\pi$（即用 $\ln a_k=(2-p)L(n)+pL(n+k)-aL(k)-2L(n-k)+k\ln x$，**不含** $2\pi i$ 项），得
$$
\ln a_k= \Lambda s\Bigl(a-a\ln s+\ln x\Bigr)+\frac{p-2}{2}\frac{\Lambda^2s^2}{n}-\frac{p+2}{6}\frac{\Lambda^3s^3}{n^2}
-\frac{a-1}{2}\mu-\frac a2\ln s-\frac a2\ln2\pi+O(\varepsilon).\tag{1.3}
$$
三个常数来源：$\mu$ 系数 $=-\frac{a-1}{2}=-\frac{p+2}{2}$（四份 $\tfrac12\mu$ 之和）；常数 $=-\frac a2\ln2\pi$（四份 $\tfrac12\ln2\pi$ 之和为 $[(2-p)+p-2-a]\tfrac12\ln2\pi$）。在 $s=x^{1/a}$（即 $s^a=x$）处前两项合并为 $a\Lambda$；离散高斯和给 $+\tfrac12\ln(2\pi k_*/a)=\tfrac12\ln2\pi+\tfrac12\ln\Lambda+\tfrac12\ln s-\tfrac12\ln a$。合并：
$$\mu:\ -\frac{a-1}{2}+\frac{a-1}{2a}=-\frac{(a-1)^2}{2a},\quad
\ln s:\ -\frac a2+\frac12=-\frac{a-1}{2},\quad
\text{常数}:\ -\frac{a-1}{2}\ln2\pi-\frac{a-1}{2a}\ln x-\frac12\ln a .$$
故

$$\boxed{\;C_2(x,p)=\frac{(2\pi)^{-\frac{a-1}{2}}}{\sqrt{a}\;x^{\frac{a-1}{2a}}}=\frac{1}{\sqrt{a\,x^{(a-1)/a}}\,(2\pi)^{a-1}}\;}\tag{1.4}$$

#### (ii) 围道积分 $F$ 的常数 $C_1$

上弧用精确恒等式 $\pi^2/\sin^2(\pi t)=-4\pi^2e^{2\pi it}(1-e^{2\pi it})^{-2}$（$\operatorname{Im}t>0$）。记 $G$ 为被积函数的复对数，则 $G''=\varphi''/\Lambda$，且鞍点公式为 $\int e^{G}dt=e^{G(t_*)}\sqrt{2\pi/(-G'')}\cdot(\text{分支})$：
$$|F|\simeq 2\cdot4\pi^2\,e^{\operatorname{Re}Z},\qquad Z=\bigl[\text{(1.3) 的 }\ln a_k\text{ 结构}\bigr]+2\pi it_*-\tfrac12\ln(2\pi|G''|),$$
其中 $\operatorname{Re}\bigl[-\tfrac12\ln(2\pi G'')\bigr]=-\tfrac12\ln(2\pi|G''|)$，$|G''|=a/(|s_*|\Lambda)$。代入得
$$|F|\simeq 8\pi^2(2\pi)^{-\frac{a+1}{2}}a^{-\frac12}|s_*|^{-\frac{a-1}{2}}n^{-\frac{(a-1)^2}{2a}}e^{\operatorname{Re}\Lambda\varphi(s_*)},\qquad |s_*|=x^{1/a},$$
即（$8\pi^2=2(2\pi)^2$）

$$\boxed{\;|C_1(x,p)|=\frac{(2\pi)^{\frac{3-a}{2}}}{\sqrt{a}\;x^{\frac{a-1}{2a}}}=2\pi\,C_2(x,p)\;}\tag{1.5}$$

$$\boxed{\;\Phi_n(x,p)=a x^{1/a}n^{(a-1)/a}\sin\frac{2\pi}{a}+\frac{p-2}{2}x^{2/a}n^{(a-2)/a}\sin\frac{4\pi}{a}+\frac{\pi}{a}-\frac{\pi}{2}+O\!\left(n^{(a-3)/a}\right)\;}\tag{1.6}$$

（相位常数按 `src/exp1_wva_correction.py` L115–128 的约定：$\arg(4\pi^2)+\arg(2\pi G'')^{-1/2}=-\tfrac12\bigl(\pi-\tfrac{2\pi}{a}\bigr)=\tfrac{\pi}{a}-\tfrac{\pi}{2}$；该约定已被 Table 1 的 $\Delta_{\rm sad}\le0.005$ 数值验证。**提醒 (1.4)(1.5) 的两个 $(2\pi)$ 幂次是在把 $1/(2\pi i)$、$\sqrt{2\pi/|G''|}$ 与 Stirling 的 $\tfrac12\ln2\pi$ 逐项归位后得到的；漏掉任一项即产生 $(2\pi)^{a/2}$ 级错误——本草案初稿曾如此，已由下文 (iii) 的数值核验纠正。**）

#### (iii) 数值标定 `[探针]`（两条独立检验）

**检验 1：$C_2$ 的绝对值（决定性）。** 本草案用精确 $\ln\Gamma$（Stirling + 递推，绝对精度 $\lesssim10^{-11}$）直接求和 $F_{n;2}=\sum_k\binom nk^2\binom{n+k}{k}^p/k!$（$x=1$），定义
$$R:=\ln F_{n;2}-\Bigl[a\Lambda+\frac{p-2}{2}\frac{\Lambda^2}{n}-\frac{(a-1)^2}{2a}\ln n+\ln C_2\Bigr].$$
$n=400$ 的结果（$n=200$ 同趋势）：

| $p$ | $a$ | $\ln C_2$（(1.4)） | $R$ | $R/n^{(a-3)/a}$ | $\ln C_2+R$ | `two_term_F2_err`（json） |
|---|---|---|---|---|---|---|
| 0 | 3 | $-2.39$ | $+0.50$ | $+0.50$ | $-1.89$ | $-1.889$ |
| 1 | 4 | $-3.45$ | $-1.04$ | $-0.23$ | $-4.49$ | $-4.490$ |
| 2 | 5 | $-4.48$ | $-6.50$ | $-0.59$ | $-10.98$ | $-10.976$ |
| 3 | 6 | $-5.49$ | $-15.84$ | $-0.79$ | $-21.33$ | $-21.333$ |
| 4 | 7 | $-6.49$ | $-27.86$ | $-0.91$ | $-34.35$ | $-34.345$ |
| 5 | 8 | $-7.47$ | $-41.05$ | $-0.97$ | $-48.52$ | $-48.522$ |
| 6 | 9 | $-8.45$ | $-54.11$ | $-1.00$ | $-62.56$ | $-62.563$ |

**判读**：$\ln C_2+R$ 与 `results/exp1_wva_correction.json` → `asymptotics[n=400].two_term_F2_err`（该字段的定义恰为 $\ln F_2-[a\Lambda+\cdots+\texttt{pref\_pow}\ln n]$）**逐 $p$ 吻合到 $0.003$**，这是 (1.4) 常数的决定性证据。若漏掉 $(2\pi)^{-\frac{a-1}{2}}$，$\ln C_2$ 将整体上移 $\frac{a-1}{2}\ln2\pi=1.84,\dots,7.36$，上表末两列立即失配。$R/n^{(a-3)/a}\to-1$ 同时确认 (E2) 的余项阶。

**检验 2：$|C_1|/C_2=2\pi$ 与绝对值。** $a=3$（$p=0$），$n=400$，取自同一 json 的 `asymptotics[p=0,n=400]`：$\ln|F|=-81.54$（含 $\cos$），$\ln F_2=149.61$，`cos_phase = 0.8241`（故 $\ln|F|_{\rm env}=-81.35$）。模型
$$\ln\frac{|F|}{F_2}=\Bigl(\cos\frac{2\pi}{3}-1\Bigr)a\Lambda+\Bigl(\cos\frac{4\pi}{3}-1\Bigr)\frac{p-2}{2}\Lambda\varepsilon+\ln\frac{2|C_1|}{C_2}+\ln|\cos\Phi_n|$$
$$=-244.30+11.05+\ln(4\pi)-0.194=-230.91,\qquad\text{观测 }-231.15,\ \textbf{差 }-0.24 .$$
绝对值：预测 $\ln|F|_{\rm env}=a\cos\frac{2\pi}{3}\Lambda+\frac{p-2}{2}\operatorname{Re}(\omega_1^2)\Lambda\varepsilon-\frac{(a-1)^2}{2a}\ln n+\ln(2|C_1|)=-81.60$，观测 $-81.35$，差 $+0.25$；$\ln F_2$ 侧残差 $+0.49$；两残差之差 $-0.24$ 与上式一致 ✓。

$\cos\Phi_n$ 数据：`asymptotics[p=0..6,n=400].cos_phase = 0.8241, −0.6117, −0.9777, −0.4549, −0.4096, −0.7420, −0.7378`（$|\cos|$ 无单调规律，与 E3 一致）。

### 1.8 **勘误与量纲澄清（4 条，建议逐条改入论文）**

**(E1) 式 (316) 三次项符号错。** 两种独立推导（直接展开 `main.tex` L312 的 $\varphi$；以及 §1.7(i) 的离散 Stirling）一致给出
$$\varphi_n^{\pm}(s)=s\bigl(a-a\ln s+\ln x\pm2\pi i\bigr)+\frac{p-2}{2}s^2\varepsilon-\frac{p+2}{6}s^3\varepsilon^2+O(\varepsilon^3).$$
即三次项为 **$-\frac{p+2}{6}s^3\varepsilon^2$**，论文 L316 写作 $+\frac{p+2}{6}$。同时 L312 的展开式本身二次项系数为 $\frac{p+2}{2}$，与 L316 的 $\frac{p-2}{2}$ 自相矛盾；**正确的组合是 $(p-2)/2$ 与 $-(p+2)/6$**。此项只影响 $O(n^{(a-3)/a})$ 层，不改任何主定理，但属必改笔误。

**(E2) $O(n^{(a-3)/a})$ 是"指数的绝对误差"，不是小量。** 由 (1.3)，截断式 (108) 的真实余项为 $R$（§1.7(iii) 的表格），且
$$\frac{R}{n^{(a-3)/a}}=-0.23,\,-0.59,\,-0.79,\,-0.91,\,-0.97,\,-1.00\quad(a=4,\dots,9;\ n=400),$$
即 $R=-n^{(a-3)/a}(1+o(1))$（$a$ 增大时系数趋于 $-1$；与 (1.3) 的三次项 $-\frac{p+2}{6}\frac{\Lambda^3s^3}{n^2}$ 在 $s=1$ 处同阶同号）。**含义**：(108) 只有**相对**精度 $O(n^{-2/a})$；在 $\ln$ 尺度上必须读作"余项 $O(n^{(a-3)/a})$"。因此 Table 1 的 $\Delta_{\rm sad}\le0.005$ 验证的是 `exact_saddle_FIp`（`src/exp1_wva_correction.py` L69–129）的**精确 Stirling 鞍点**，而**不是** (108) 的三项截断——这也解释了为什么 §1.7(iii) 中 $R$ 在 $n=400$ 可达 $-54$。论文 Remark 3（L330–332）与 (108) 之后都应加一句说明。

**(E3) $\Phi_n$ 与 $|\cos\Phi_n|$ 不可渐近确定。** (1.6) 的相位不确定度为 $O(n^{(a-3)/a})$（$a=5,n=400$ 时 $\approx 11$ rad）。故 $|\cos\Phi_n|$ **不是**可通过前两项算出的量。后果：$|F_n^{(I|p)}|$ 只有**包络**渐近，$|F|\le 2|C_1|n^{-\frac{(a-1)^2}{2a}}e^{\operatorname{Re}(\cdot)}$ 严格成立；下界需 $|\cos\Phi_n|\ge n^{-o(1)}$，**未证**。因此 (123) 的第一个等式应写成 $\le$（见 E4）。

**(E4) $r^{(I|p)}(n)$ 的等号只能给"上界方向"。** $|{\rm dist}|=|F|/F_{n;2}\cdot$(清除因子) 的上界给出 $r$ 的**下界**：
$$r^{(I|p)}(n)\ \ge\ \frac{(p+3)\bigl(1-\cos\frac{2\pi}{p+3}\bigr)}{n^{1/(p+3)}\ln n}\,(1-o(1)).$$
反方向（等号）需 E3 的下界。**但反驳 WvA §5 只需上界方向**：$r\le\frac{(p+3)(1-\cos)}{n^{1/a}\ln n}< \frac{p+3}{n^{1/a}\ln n}$，故 L129 的否定结论**完全不受影响**。建议把 (123) 改为"$\ge$"，并把"$=$"降级为"typical / 至多"。

### 1.9 $p=2$：五阶递推 + Birkhoff–Trjitzinsky 独立验证（小节提纲）`[探针]/[待攻克]`

**(a) 超几何识别** `[已证]`。由项比，
$$F_{n;2}^{(I|p)}(x)={}_{p+2}F_{p+2}\!\left(\begin{matrix}-n,\dots,-n,n+1,\dots,n+1\\1,\dots,1\end{matrix};x\right),$$
即 $p=2$ 时 $F_{n;2}^{(I|2)}(x)={}_4F_4(-n,-n,n+1,n+1;1,1,1,1;x)$（分子 4 个、分母 4 个 Pochhammer + $k!$ 给出 $(k+1)^5$，与项比 $x(n-k)^2(n+k+1)^2/(k+1)^5$ 吻合）。这给出 $p=2$ 情形的**可机检入口**（不再只有围道）。

**(b) 预期结论（可证伪）**：$y_n(x):=F_{n;2}^{(I|2)}(x)$ 满足 $n$ 方向**五阶**（$=a$）线性递推 $\sum_{j=0}^{5}P_j(n;x)y_{n+j}=0$，$P_j\in\mathbb{Q}[n,x]$；其 Newton 多边形在 $\infty$ 处**唯一边斜率 $4/5$**（对应 BT 的 $q=5$ 分支）。BT 正规形给出
$$y_n=n^{\theta}e^{Q(n^{1/5})}\bigl(1+O(n^{-1/5})\bigr),\qquad Q(t)=c_4t^4+c_3t^3+c_2t^2,\quad c_4=a x^{1/a}.$$
$c_4=5x^{1/5}$ 与 (108) 的 $a x^{1/a}n^{4/5}$ **完全一致**——这就是"差分方程轨"对"围道轨"的独立复算。

**(c) 执行协议（尚未执行，标记 `[待攻克]`）**：
1. 对 $t_{n,k}=\binom nk^2\binom{n+k}{k}^2x^k/k!$ 用 Zeilberger 求证书 $G(n,k)$ 与递推；记录 $(\text{order},\deg_{n}P_j)$。
2. 若 order $\ne5$（例如 4 或 6），则 §1.9(b) 的"$a=p+3$ 阶"模式不成立，需重检 (108) 的参数化——**这就是本提纲的止损点**。
3. 用 BT（Wong–Li 综述或 WvA Prop 2.8 的引用链）核 $c_4$；若 $c_4\ne5x^{1/5}$，则 E1 或 $\Lambda$-标度有误。
4. 与 (1.4) 的 $C_2$ 对照（$n^{\theta}$ 与 $-(a-1)^2/(2a)$ 应一致）。

**(d) 与 WvA Prop 2.8 的呼应**：WvA 在 $p=1$ 用"递推 + BT 根分布"处理（`docs/PHASE1_AUDIT.md` L48）。本小节若成立，则"$p=1\Rightarrow a=4$ 阶、$p=2\Rightarrow5$ 阶"构成同一机制的两个数据点，把反驳从"围道论证"升级为"双轨闭合"。

**(e) 风险**：$F_{n;1}$ 与 $F_{n;2}$ 是**同一递推的两个解**（WvA 的核心观察），$F$ 的 $(1-\cos)$ 惩罚来自"两解指数差"。若 (c)3 的 $c_4$ 只对 $F_{n;2}$ 成立而对第二解不成立，则 §1.6 的 (R2) 路线失效，必须回到 (R1)。**未执行符号计算前，不得声称已闭环。**

---

## 2. 块 (b)：Theorem 2–3 的一致大参数鞍点引理

### 2.1 Lemma B1（一致复鞍点/Laplace 引理）`[已证]`

设 $D\subset\mathbb{C}$ 含 $z_0$，$W_n$ 在 $D$ 上全纯，$W_n'(z_0)=0$，并设存在与 $n$ 无关的 $c_j,C_j>0$、以及参数 $p=p(n)\to\infty$：
1. $c_1p\le|W_n''(z)|\le c_2p$，$|W_n'''|\le C_3p$，$|W_n''''|\le C_4p$（$z\in D$）；
2. $\sigma_z:=(n|W_n''(z_0)|)^{-1/2}$ 满足 $\sigma_z\le \operatorname{dist}(z_0,\partial D)/2$；
3. $|z_{\pm1}-z_0|=\frac{2\pi}{|W_n''(z_0)|}(1+O(p^{-1}))$ 且 $\sigma_z\ll|z_{\pm1}-z_0|$。

则沿 $z_0$ 的局部最速下降路径，
$$\int e^{nW_n(z)}dz=e^{nW_n(z_0)}\sqrt{\frac{2\pi}{-nW_n''(z_0)}}\Bigl(1+O\bigl(n|W'''|\sigma_z^3+n|W''''|\sigma_z^4\bigr)\Bigr),$$
且两鞍点比较满足
$$n\bigl(W_n(z_0)-\operatorname{Re}W_n(z_{\pm1})\bigr)=\frac{2\pi^2n}{|W_n''(z_0)|}\Bigl(1+O(p^{-2})\Bigr).\tag{2.1}$$

**证明要点**：Taylor 到四阶；三次项 $(i\delta)^3/6\cdot W'''$ 纯虚（对 $\operatorname{Re}$ 无贡献，但对相位有贡献，与 E3 一致）；四阶项对 $-\frac12\delta^2|W''|$ 的相对比为 $\frac{\delta^2}{12}\frac{|W''''|}{|W''|}=O(p^{-2})$，即 (2.1) 的误差。$\square$

三大量纲（审计 A3 要求逐条核）：
$$
\frac{\sigma_z}{|z_{\pm1}-z_0|}=\frac{|W''|^{1/2}}{2\pi\sqrt n}\asymp\sqrt{\frac{p}{n}},\qquad
n|W'''|\sigma_z^3\asymp\frac{1}{\sqrt{np}},\qquad
n|W''''|\sigma_z^4\asymp\frac{1}{np}.$$

**条件归约**：$p=o(\sqrt n)$ 同时给出 $\sqrt{p/n}\to0$、$(np)^{-1/2}\to0$、$n/p^2\to\infty$。故审计列出的 $n/p^2\to\infty$ **不是独立条件**，它是 $p=o(\sqrt n)$ 的等价改写之一；实际起作用的限制是 $\sigma_z\ll|z_{\pm1}-z_0|$。**这解释了为何 T2（$p\asymp\ln n$）与 T3（$p\asymp\ln n/\ln\ln n$）都能"白拿"一致鞍点**：不是精度恰好够，而是 $p$ 只有对数阶，$n$ 的幂次余量极大。

### 2.2 Lemma B2（离散变体，Euler–Maclaurin）`[已证]`

对 $F_{n;2}=\sum_{k}a_k$，$k_*=nz_0$，高斯宽 $\sigma_k=(2\pi/|g'(k_*)|)^{1/2}\asymp(k_*/p)^{1/2}$，
$$\sum_{k=0}^n a_k=a_{k_*}\sqrt{\frac{2\pi}{|g'(k_*)|}}\Bigl(1+O(\sigma_k^{-2})\Bigr),\qquad \sigma_k^{-2}=O\bigl(p/(nz_0)\bigr)\to0 .$$
（$g(k)=\ln a_k-\ln a_{k-1}$，$g'(k_*)\approx-a/k_*$。）两端的不完整 $\Gamma$ 尾部为 $e^{-c\sigma_k^2|g'|}=e^{-c'}$ 级，可忽略。**这一条独立于围道，是 §1.6(R1) 的基石。**

### 2.3 Theorem 2 的 $C(\alpha)$ 重推 `[已证]`

由 (2.1)+(B2)：$-\ln|{\rm dist}|=\frac{2\pi^2n}{|W_0''(z_0)|}(1+o(1))$，而
$$|W_0''(z_0)|=\frac{p}{z^*(1+z^*)}+\frac3{z^*}+\frac2{1-z^*}=\frac{\alpha\ln n}{z^*(1+z^*)}\bigl(1+O(1/\ln n)\bigr).$$
故
$$-\ln|{\rm dist}|=\frac{2\pi^2n\,z^*(1+z^*)}{\alpha\ln n}(1+o(1)),\qquad z^*(1+z^*)=\frac{e^{1/\alpha}}{(e^{1/\alpha}-1)^2},$$
$\ln Q_n=n\ln n\bigl(2-\alpha\ln(e^{1/\alpha}-1)+o(1)\bigr)$（`main.tex` L398–403 的算式正确），相除即 (136)–(138) 的 $C(\alpha)$。**结论：$C(\alpha)$ 的常数不是拟合，而是 (2.1) 的直接推论；审计要求"一致余项"的核心已被 B1 覆盖。**

**慢收敛警示** `[探针]`：`exp2...json` → `thm2_saddle[alpha=1.0]` 的 $r(\ln n)^2$ 序列为 $4.57,6.78,8.31,9.37,10.41$（$\log_{10}n=3,6,10,15,25$），而 $C(1)=12.4588$：**在 $n=10^{25}$ 仍差 $16\%$**。原因是 $\frac{2\ln(1-z)-3\ln z}{\ln n}$ 项给出 $O(1/\ln n)$ 相对修正，且系数不小（$\approx9.5$）。因此在 Table 2 中"$r(n)(\ln n)^2$ vs $C(\alpha)$"的偏差是**预期行为**，不是定理错误；建议在表注写明"偏差 $\asymp 9.5/\ln n$"。

### 2.4 Theorem 3 的验证 `[已证]`

$M=m/n\asymp\ln n/(\ln\ln n)^2\to\infty$，$p\asymp\ln n/\ln\ln n$，$z_0=1-\frac1{\ln\ln n}(1+o(1))$。此时
$$|W''_{n,m,p}(z_0)|=\frac p{M+z_0}-\frac{p+3}{z_0}-\frac2{1-z_0}=-p\bigl(1+o(1)\bigr)$$
（因 $p/M\asymp\ln\ln n\ll p$，$2/(1-z_0)\asymp2\ln\ln n\ll p$）。故
$$-\ln|{\rm dist}|=\frac{2\pi^2n}{p}(1+O(p^{-2}))=\frac{2\pi^2n\ln\ln n}{\ln n}(1+o(1)),\quad \ln Q=n\ln n(1+o(1)),$$
得 (154)。**量纲核对**：$\sigma_z=(np)^{-1/2}$，$|z_{\pm1}-z_0|=2\pi/p$，比值 $=\sqrt{p/n}\cdot\frac{1}{2\pi}\sqrt{1}\to0$ ✓；$n|W'''|\sigma^3\asymp(np)^{-1/2}\to0$ ✓。数据：`exp2...json` → `thm3_saddle_mp[0..3].r_ln2_over_lnln = 4.2344, 7.8015, 11.8948, 14.9562`（$\ln n=10^2,10^4,10^8,10^{16}$），单调趋向 $19.7392$ ✓。`thm3_direct`（$n=100..600$）为 $2.55,2.55,2.52,2.61$，与极限差很大——**这正是 Table 2 脚注 $^*$ 所说的预渐近修正**，建议把该脚注升级为定量式（$\approx 2\pi^2/\ln\ln n\cdot$ 修正）。

### 2.5 **$\alpha_c=1/\ln2$ 的临界双标度窗口** `[已证]/[探针]`

#### 结论 1：以 $\sqrt{\ln n}$ 为宽度的窗口是**退化**的（阶跃）

取 $p=\frac{\ln n}{\ln2}+\tau\sqrt{\ln n}$（即 $\tau$ 为审计 A3 建议的双标度参数），记
$$c:=p\ln2-\ln n=\tau\ln2\sqrt{\ln n},\qquad \Delta:=1-z_0,\quad \delta:=\Delta\ln n .$$
精确鞍点方程 $W_0'(1-\Delta)=0$（$x=1$）在 $\Delta\to0$ 下为
$$c+\frac{\delta}{2\ln2}+2\ln\delta-2\ln\ln n+O\!\left(\frac{\ln\ln n}{\ln n}\right)=0.\tag{2.2}$$
（推导：$p\ln(2-\Delta)-(p+3)\ln(1-\Delta)+2\ln\Delta-\ln n=0$，展开 $\ln(1-\frac\Delta2)$、$\ln(1-\Delta)$。）当 $\tau>0$ 固定时 $c\gg\ln\ln n$，于是 $2\ln\delta\approx-c$，$\delta\approx e^{-\tau\ln2\sqrt{\ln n}/2}$，从而 $\frac2\Delta=2\ln n/\delta\gg p/2$，
$$|W''|\approx\frac2{\Delta},\qquad r(\ln n)^2=\frac{\pi^2\ln n}{|W''|}\approx\frac{\pi^2\delta}{2}\to0 .$$
当 $\tau<0$ 固定时 $c<0,|c|\gg\ln\ln n$，$\delta\approx2\ln2|c|$，$\frac2\Delta\ll p/2$，于是 $r(\ln n)^2\to2\pi^2\ln2$。**即 $F(\tau)=2\pi^2\ln2\cdot\mathbf 1_{\tau<0}$：纯阶跃。** 故 $\sqrt{\ln n}$ 窗口**看不到交叉**，只能看到两侧极限。

#### 结论 2：真正的双标度窗口宽度为 $O(1)$，中心有 $\frac{2}{\ln2}\ln\ln n$ 的平移 `[已证]`

连续交叉要求 $\frac2\Delta\asymp\frac p2$，即 $\delta=O(1)$。代入 (2.2)：$c=2\ln\ln n+O(1)$。故**正确的双标度窗口**是
$$\boxed{\;p=p_c(n)+t,\qquad p_c(n):=\frac{\ln n}{\ln2}+\frac{2}{\ln2}\ln\ln n+O(1),\quad t\in\mathbb R\;}\tag{2.3}$$
并令 $\delta(t)>0$ 为
$$\frac{\delta}{2\ln2}+2\ln\delta=-t\ln2\quad\Longleftrightarrow\quad \delta^2e^{\delta/(2\ln2)}=e^{-t\ln2}\tag{2.4}$$
的唯一正解。则
$$\boxed{\;r(n)\,(\ln n)^2\ \longrightarrow\ F(t)=2\pi^2\ln2\cdot\frac{\delta(t)}{\delta(t)+4\ln2}\;}\tag{2.5}$$
$F$ 连续、严格递减，$F(-\infty)=2\pi^2\ln2=13.6822$，$F(+\infty)=0$，半高点 $t_{1/2}=-\frac{2+2\ln(4\ln2)}{\ln2}\approx-6.88$（$F=6.84$ 处 $\delta=4\ln2$，即 $\frac2\Delta=\frac p2$ 的交界）。

**推论（对论文陈述的修正）**：(a) 论文的 $\alpha_c=1/\ln2$ 只是**首项**；以 $r(\ln n)^2$ 为判据的真实分界在
$$\alpha_c^{\rm eff}(n)=\frac1{\ln2}+\frac{2}{\ln2}\cdot\frac{\ln\ln n}{\ln n}+o\!\left(\frac{\ln\ln n}{\ln n}\right).$$
(b) T2(a)(b) 的"亚临界/超临界"二分在窗口 $|p-p_c|\lesssim 1$ 内失效，必须用 (2.5) 取代。(c) 这不改变 $C(\alpha)$ 在 $(0,\alpha_c)$ 上的单调性与 $\sup=2\pi^2\ln2$，只是把"边界"精确定位。

#### 数值核对 `[探针]`

取 `exp2...json` → `thm2_saddle[alpha=1.4, log10_n=25]`：$z_0=0.876434$，$\Delta=0.123566$，$\delta=7.111$，$\mu=57.565$，$p=80.591$，$c=p\ln2-\mu=-1.703$，$2\ln\ln n=8.107$。方程 (2.2) 左边（含 $(p/2)\Delta^2=0.615$ 的非线性项）：
$$-1.703+5.134+0.615+3.924-8.107=-0.137 .$$
**残差 $-0.14$，与截断误差一致** ✓。同点 $\alpha=1.0$（$\Delta=0.420$）不属窗口（$c=-17.7\ll\ln\ln n$），符合"深亚临界"分支。

### 2.6 一致化的三个技术要点（其中两个影响陈述的强弱）`[已证]`

**(i) 不要对 $\varepsilon$ 展开。** T1 的 $\varphi_n^\pm$ 展开式（§1.7）在 T2/T3 中**失效**：T3 里 $\varepsilon=n^{-1/a}$，$a\asymp\ln n/\ln\ln n$，故 $\varepsilon=1/\ln\ln n$，而 $n\varepsilon^2=n/\ln^2\ln n\to\infty$——$\varepsilon$-级数根本不是渐近级数。正确处理：对 $z=t/n$ 的**精确** $W_{n,m,p}(z)$ 直接用 Lemma B1；展开只用在对 $z$ 的局部 Taylor（步长 $\delta=2\pi/|W''|\asymp1/p$，故 $n|W'''|\delta^3\asymp n/p^2$，见 (ii)）。`src/exp2_polylog_scaling.py` L55–115 的 `saddle_Gnmp` 正是按精确相位写的，**代码与定理一致，无需改**；但任何把 §1 的 $\varepsilon$-展开套到 T2/T3 的写法都会出错。

**(ii) 相位不确定度 $O(n/p^2)$ 使 T2/T3 的 $r(n)$ 同样只能给"下界方向"。** (2.1) 的三次项贡献 $-\tfrac{i}{6}n\delta^3W'''$，实部量级
$$n\delta^3|W'''|\asymp\frac{n}{p^2}\quad\begin{cases}\asymp n/\ln^2n & (\text{T2})\\[2pt] \asymp n\ln^2\ln n/\ln^2n & (\text{T3})\end{cases}\longrightarrow\infty .$$
故 $\Phi$ 的绝对不确定度无界增长（与 E3 同源），$|\cos\Phi|$ 不可定。于是 T2 (136) 与 T3 (154) 的 $r(n)$ 等式严格只成立为
$$r(n)\ \ge\ \frac{C(\alpha)}{(\ln n)^2}\bigl(1-o(1)\bigr),\qquad r(n)\ \ge\ \frac{2\pi^2\ln\ln n}{(\ln n)^2}\bigl(1-o(1)\bigr).$$
**但相对误差仍为 $1/p\to0$**（$\frac{n/p^2}{n/p}=1/p$），故 $C(\alpha)$ 与 $2\pi^2$ 的常数结论**不变**；只需把等号降级。

**(iii) 论文 (421) 的 $+O(\ln n)$ 可收紧为 $+O(1)$。** 由 §1.7，$|C_1|/C_2=2\pi$，两点的 Gaussian 宽均为 $(n|W''|)^{-1/2}$，故预因子比 $\to2\pi$，残余 $O(1)+O(p^{-2})$。$O(\ln n)$ 虽已足够（$\ln n/(n\ln n)\to0$），但写得越松，审稿人越会怀疑 $r(n)$ 的 $(1+o(1))$；建议直接引用 (1.5) 并写 $+O(1)$。

---

## 3. 块 (c)：Theorem 4 的初等有效丢番图界

### 3.1 先纠正目标：真正需要的条件比 $C/\ln n$ **弱得多** `[已证]`

$\kappa_0(c)$ 在 $c^*$ 处取极大，故 $\kappa_0'(c^*)=0$。由 `main.tex` L470–473 的包络公式 $\kappa_0'(c)=\frac{z_0-\operatorname{Re}z_1}{c}$，在 $c^*$ 处 $z_0=\operatorname{Re}z_1$。二阶导：
$$z_0'(c)=\frac{(1-z_0)^2}{3z_0^2+2c(1-z_0)},\qquad 2\operatorname{Re}z_1'=1-z_0'\ (\text{Vieta}),\qquad \kappa_0''(c^*)=\frac{z_0'-\operatorname{Re}z_1'}{c^*}\Big|_{c^*}.$$
数值：$z_0^*=0.633975$，$z_0'=0.051567$，$\operatorname{Re}z_1'=0.474216$，$\Rightarrow \kappa_0''(c^*)=-0.2223$。故
$$\kappa_0(c^*+\Delta c)=\kappa^*-\tfrac12(0.2223)(\Delta c)^2+O((\Delta c)^3).$$
**结论**：只要 $|\ln(X_n/(c^*n))|=o(1)$、且 $X_n=2^{a}3^{b}$ 为**整数**（保证清分不额外付费）、$a,b=O(\ln n)$，则
$$-\ln|\gamma-P_n/Q_n|=n\kappa^*\bigl(1-o(1)\bigr)$$
已足够，$r(n)=\kappa^*/\ln n\,(1+o(1))$ 成立。**审计要求的 $C/\ln n$ 是充分条件，不是必要条件**；它的价值在于把"稠密性"从非构造升级为**显式有效**。这一区分应写进论文，因为它把 T4 的解析要求从"Baker 型"降到"初等"。

### 3.2 三项距离定理给出的构造 `[已证]`

归约：$a\ln2+b\ln3=\ln2\,(a+b\theta)$，$\theta=\log_23$；目标 $T=\ln(c^*n)$，$\gamma=\{T/\ln2\}$；需 $\|b\theta-\gamma\|\le\eta$。取 $a$ 为**最接近** $T/\ln2-b\theta$ 的整数，则 $|a+b\theta-T/\ln2|=\|b\theta-\gamma\|\le\eta$。（**关键**：必须控制到 $O(\eta)$ 的分数部分；若只把 $b\theta$ 控制到 $O(1)$，则 $a$ 的取整会引入 $1/2$ 的致命误差，$\eta$ 必须 $\ll1/2$。）

**Fact（三项距离定理，Sós/Świerczkowski）**：设 $\theta$ 的收敛子分母为 $q_k$。对 $q_k\le N<q_{k+1}$，$\{\{j\theta\}:0\le j<N\}$ 的相邻间隙只取 $\|q_{k-1}\theta\|,\|q_k\theta\|,\|q_{k-1}\theta\|+\|q_k\theta\|$ 三值。故对任意 $\gamma$ 存在 $1\le b<q_k$ 使
$$\|b\theta-\gamma\|\le \|q_{k-1}\theta\|+\|q_k\theta\|\le \frac{2}{q_k}.$$

**算法 SMOOTH$(n)$**：
1. $T\leftarrow\ln(c^*n)$；$B\leftarrow\lfloor T/\ln3\rfloor$（$=O(\ln n)$）。
2. 计算 $\theta$ 的连分数直到 $q_k>B$；记 $q_{k-1}\le B<q_k$。
3. 用 Ostrowski 表示/三项距离递归（$O(k)=O(\log\ln n)$ 步）定位 $\gamma$ 所在间隙，输出 $b$。
4. $a\leftarrow$ 最接近 $T/\ln2-b\theta$ 的整数；输出 $X=2^a3^b$。
5. **不必实现 3**：直接暴力 $b=0,\dots,\lfloor T/\ln3\rfloor$ 取最优，成本 $O((\ln n)^2)$ 次高精度对数运算（$n=10^{300}$ 时 $\approx 10^5$ 次）。`src/exp3_scaled_argument.py` L48–60 的 `smooth_2_3_approx` 已是此形式（但只扫 $a$、对每个 $a$ 取最近 $b$，等价）。

**大小约束是自动的**：$b\theta\le B\theta=T/\ln2$ $\Rightarrow a\ge0$；且 $a\le T/\ln2=O(\ln n)$，$b\le T/\ln3=O(\ln n)$ ✓。故**无需额外假设**。

### 3.3 显式界 `[已证]`（含常数可计算性）

$$\boxed{\;\bigl|\ln\bigl(2^{a_n}3^{b_n}/(c^*n)\bigr)\bigr|\le \ln2\cdot\frac{2}{q_k(n)}\le \frac{2\ln2\,\ln3\,(1+a_{k+1})}{\ln n}\,\bigl(1+o(1)\bigr)\;}\tag{3.1}$$
其中 $q_k(n)\le B<q_{k+1}$，$a_j$ 为 $\theta$ 的部分商；由 $q_{k+1}=a_{k+1}q_k+q_{k-1}>B$ 与 $q_{k-1}\le q_k$ 得 $q_k>B/(1+a_{k+1})$，故第二步不等式。

- **无条件**：$C(n)=2\ln2\ln3\,(1+a_{k+1})\approx1.523\,(1+a_{k+1})$；$a_{k+1}$ 由 $\theta$ 的连分数**可计算**（$\theta$ 可算到任意精度）⇒ (3.1) 是**有效**界，且算法可在 $\mathrm{poly}(\ln n)$ 时间验算。**注意依赖方向**：部分商越大，界越松（这与"收敛子越好"相反，因为我们需要的是**最大间隙**而非最佳逼近）。
- **若**相关部分商一致有界（数值上不大，见 §3.6），则得到**绝对常数** $C$。

### 3.4 现有数值证据**不足以**支持 $C/\ln n$ `[探针]`（重要审计发现）

`src/exp3_scaled_argument.py` L208–240 的 `high_n_rows` 给出 $n=40,80,160,320,640$ 时 $X=72,144,288,576,1152$，即 $X/n\equiv1.8$，故
$$|\ln(X/(c^*n))|=|\ln1.8-\ln1.9019237886|=0.05497\quad(\text{与 }n\text{ 无关}).$$
这**不随 $n$ 衰减**，因此该组数据**不能**支持"$|\ln(X/(c^*n))|\le C/\ln n$"；它们只说明 $n\le640$ 时 $0.055\le1/\ln n=0.155$（$n=640$）恰好成立。原因：`exp3` 的 `high_n_rows` 把 $X$ 固定为 $5$ 个 $1.8n$ 型点（$1.8=72/40$ 等），而 $2^{a}3^{b}$ 在 $1217$ 附近的相邻间距达 $26\%$（$1152$ 与 $1458$ 之间无其它 2-3 光滑数）。**即：该实验证明了"$\kappa^*$ 对 $c$ 的驻点性使 $O(1)$ 的 $c$-误差无害"，但没有检验 $C/\ln n$ 的衰减。**

**本草案新算的暴力最优**（$b$ 扫到 $\lfloor T/\ln3\rfloor$，$a$ 取精确下取整）：

| $n$ | $\ln n$ | $\min|\ln(X/(c^*n))|$ | $\ln n\cdot$误差 | 最优 $(a,b)$ | $X/n$ |
|---|---|---|---|---|---|
| $10^{3}$ | 6.91 | $2.19\times10^{-2}$ | 0.151 | (3,5) | 1.9440 |
| $10^{6}$ | 13.82 | $6.52\times10^{-3}$ | 0.090 | (5,10) | 1.8896 |
| $10^{10}$ | 23.03 | $1.61\times10^{-2}$ | 0.370 | (31,2) | 1.9327 |
| $10^{20}$ | 46.05 | $4.59\times10^{-3}$ | 0.211 | (42,16) | 1.8932 |
| $10^{30}$ | 69.08 | $2.36\times10^{-4}$ | 0.016 | (99,1) | 1.9015 |
| $10^{50}$ | 115.13 | $9.02\times10^{-4}$ | 0.104 | (64,65) | 1.9002 |

**$\sup \ln n\cdot{\rm err}=0.370<1$**（$n\le10^{50}$），与 (3.1) 的**方向**一致（$C$ 实测 $<0.4$，理论保守 $C\le1.523(1+a_{k+1})$）。

**建议的决定性实验（20 行脚本，代价可忽略）**：对 $n=2^{j}$（$3\le j\le1000$）计算 $\ln n\cdot\min|\ln(X_n/(c^*n))|$，报告最大值 $C_{\rm emp}$。若 $C_{\rm emp}$ 有界 $\le 5$，则 (3.1) 的常数可实测锁定；若随 $n$ 缓慢上升且与 $a_{k+1}$ 同步，则 (3.1) 的 $a_{k+1}$ 依赖是本质的（**不能**声称绝对常数）。

### 3.5 $r(n)$ 与实验 0.002 亏损的定量解释 `[已证]/[探针]`

`exp3...json` → `high_n_rows[4]`（$n=640$）：
- $-\ln|{\rm dist}|/n=3.01306$ vs $\kappa^*=3.0151576162$，亏 $0.0021$；
- 由 §3.1，$c_{\rm eff}=1.8$，$\Delta c=-0.10193$，预测亏 $\tfrac12(0.2223)(0.10193)^2=0.00116$。

**同量级、同方向**（差因子 1.8，可由 $O(1/n)$ 预因子项吸收）。**含义**：(154) 的 $r\ln n=1.0544$ 远低于 $\kappa^*$ **主要是 $O(1/\ln n)$ 分母通胀**（$M_2,M_3$ 使 $\ln Q$ 从 $n\ln n$ 涨到 $\approx n\ln n+\kappa^*n$）**加上 c 的二次损失**，**不是**定理失效。建议在 Table 2 的表注中写入这两项，避免读者把 1.05 误读为"$\kappa^*$ 只有 1/3"。

### 3.6 $\theta=\log_23$ 的部分商（本次实算，14 项）`[探针]`

$$\theta=[1;1,1,2,2,3,1,5,2,23,2,2,1,1,\dots]$$
（PowerShell 双精度实算，$\theta=1.58496250072116$；第 14 项后受双精度限制）。**用途**：$n\le10^{50}$ 时 $B=\lfloor\ln(c^*n)/\ln3\rfloor\lesssim105$，涉及的 $q_k\le105$；取上表**全部**部分商的最大值 $23$ 作保守估计，得 $C\le1.523\times24\approx37$（实际相关的 $a_{k+1}$ 更小，见分母增长）。实测 $C=0.37$。**注意**：本草案**不**声称"部分商一致有界"；只声称"在可及范围内部分商可计算且不大"。双精度只能给出前 14 项，正式数值实验须用 `mpmath`（协议见 §3.4 末）。

### 3.7 与 `main.tex` L487 的措辞差异（必改）

论文写"$|\ln(X_n/(c^*n))|=o(1)$（which exists by density ... with $a_n,b_n=O(\ln n)$）"。**问题**：稠密性给不出 $O(\ln n)$ 与 $o(1)$ 的同步定量。**建议替换为**：
> 由三项距离定理（Sós），存在 $1\le b<q_k(n)$ 使 $\|b\theta-\gamma\|\le2/q_k(n)$，其中 $q_k(n)$ 为 $\log_23$ 的连分数分母中不超过 $\log_3(c^*n)$ 的最大者；取 $a_n$ 为最接近 $T/\ln2-b\theta$ 的整数得 $X_n=2^{a_n}3^{b_n}$，满足 (3.1) 且 $0\le a_n,b_n\le\log_2(c^*n)=O(\ln n)$。由 $q_k(n)>B/(1+a_{k+1})$（$B\asymp\ln n/\ln3$）得误差 $\le C(n)/\ln n$，$C(n)=2\ln2\ln3(1+a_{k+1})$ 可计算。

---

## 4. Gate I 自检对照

Gate I 原始条件见 `docs/RESEARCH_ROADMAP.md` L104–105 与 `docs/MASTER_RESEARCH_PLAN.md` L109。

| Gate I 子项 | 本草案状态 | 证据 / 缺口 |
|---|---|---|
| Thm 1 证明作用域与陈述一致 | `[已证]` 部分 | §1.4 指出"全局不等式"表述为假并给出反例与正确形态；E4 把 (123) 降级为"$\ge$"，**反驳结论不变**（L129） |
| Thm 1 全局最速下降引理 | `[待攻克]` | §1.6 Lemma A5：缺口压缩为"Stokes 段相消"，两条独立路线 (R1)(R2)；A1/A2/A3/A4 已证 |
| Thm 1 显式 Stokes 常数 | `[已证至 $o(1)$]` | §1.7 (1.4)(1.5)(1.6)；比值 $2\pi$ 数值验证到 $0.24$（$a=3,n=400$） |
| Thm 1 $p=2$ 五阶递推 + BT | `[探针]/[待攻克]` | §1.9：超几何识别 $[已证]$，递推与 Newton 斜率 $[待攻克]$，附止损点 |
| Thm 2–3 一致鞍点引理 | `[已证]` | §2.1 Lemma B1 + §2.2 B2；三量纲表；$p=o(\sqrt n)$ 归约 |
| Thm 2–3 的 $r(n)$ 强弱 | `[已证]`（降级） | §2.6(ii)：相位不确定度 $O(n/p^2)\to\infty$ ⇒ 只能给 $r\ge\cdots(1-o(1))$；常数 $C(\alpha),2\pi^2$ 不变 |
| $\alpha_c$ 临界双标度 | `[已证]/[探针]` | §2.5：$\sqrt{\ln n}$ 窗口退化为阶跃；真窗口 (2.3)(2.4)(2.5)，$t_{1/2}\approx-6.88$；$\alpha=1.4,n=10^{25}$ 残差 $-0.14$ |
| Thm 4 有效丢番图界 | `[已证]`（条件性） | §3.2 三项距离构造；§3.3 (3.1) 显式 $C(n)$；§3.4 现有数值**不支持** $C/\ln n$，附新算表与决定性实验 |
| Thm 4 与数值的一致性 | `[探针]` | §3.5：0.002 亏损 = c 的二次损失 $0.0012$ + $O(1/n)$ |
| `pdflatex` 零警告 | 未触及 | 本草案不改 `main.tex`；E1–E4 的改动交排版 lane |
| Lean 4 零 `sorry` | 未触及 | 本草案不涉及 `lean/` |
| `run_all.py` 100% | 未触及 | 未运行（无 Python 环境）；数值引用均来自既有 `results/*.json` 与本次 PowerShell 实算 |
| **无过度声称** | `[已证]` | §0.3：$r(n)\to0$，**明确不声称 $\gamma\notin\mathbb{Q}$** |

**Gate I 结论**：本草案使 A2/A3/A4 从"缺口"降为"**一个已精确陈述的引理 + 一个可证伪的符号计算 + 一个可实测的常数**"，但 **Gate I 仍不能通过**，阻塞项按优先级：
1. §1.6 Lemma A5（Stokes 段相消）或 §1.9 的 Zeilberger+BT 证书（二者取一即可解锁 Thm 1）；
2. §2.6(ii) 的"$r(n)$ 降级为 $\ge$"需写进 T2/T3 的陈述与表注（否则等号站不住）；
3. §3.4 的决定性数值实验（锁定 Thm 4 的 $C$）。

---

## 5. 证据索引（文件 : 行 / JSON 键）

| 断言 | 出处 |
|---|---|
| Thm 1 陈述、$C_1,\Phi_n$ 存在性 | `paper/main.tex` L92–129 |
| 反射式 (1.1)、$\varphi_n^\pm$、鞍点 $\omega_{\pm1}$ | `paper/main.tex` L298–328 |
| 式 (312)(316) 的展开（E1 勘误对象） | `paper/main.tex` L312, L316 |
| Table 1 $\Delta_{\rm sad}\le0.0047$ | `paper/main.tex` L334–353 |
| Thm 2 证明、$C(\alpha)$ | `paper/main.tex` L364–405（L398–403 关键） |
| Thm 3 证明 | `paper/main.tex` L407–428 |
| Thm 4 证明、$c^*,z_0^*,z_1^*,\kappa^*$ | `paper/main.tex` L456–486 |
| Thm 4 稠密性措辞（§3.7 改写对象） | `paper/main.tex` L487–494 |
| A2/A3/A4 缺口原文 | `docs/PHASE1_AUDIT.md` L14–16, L42–48, L52–57, L61–65 |
| 精确 Stirling 鞍点（Table 1 的真实依据） | `src/exp1_wva_correction.py` L69–129 |
| 围道定向断言 $10^{-50}$ | `src/exp1_wva_correction.py` L137–142 |
| 清分断言（$p\le5,n\le20$） | `src/exp1_wva_correction.py` L155–183 |
| $n=400$ 渐近扫描与 `two_term_*_err` | `src/exp1_wva_correction.py` L185–251；`results/exp1_wva_correction.json` → `asymptotics[].two_term_F2_err` |
| $C_2$ 常数的决定性检验（$\ln C_2+R$ 复现 `two_term_F2_err` 到 $0.003$） | **本次实算**：精确 $\ln\Gamma$ 直接求和 $F_{n;2}$，$n=200,400$，$p=0..6$（§1.7(iii) 表）；建议补 `scripts/probe_C2_constant.py` |
| `cos_phase` 序列 | 同上 → `asymptotics[n=400, p=0..6].cos_phase` |
| $C(\alpha)$ 理论式 | `src/exp2_polylog_scaling.py` L25–32 |
| 复鞍点求解器 $W_{n,m,p}$ | `src/exp2_polylog_scaling.py` L55–115 |
| T2 慢收敛序列 | `results/exp2_polylog_scaling.json` → `thm2_saddle` |
| T3 mp 鞍点序列 | 同上 → `thm3_saddle_mp`；`thm3_direct` |
| 超临界 $F_1/F_2\to-\infty$ | 同上 → `thm2_divergence`（$p=80$：$-42.12$） |
| $\kappa^*,c^*$、BM 常数、5.4139× | `results/exp3_scaled_argument.json` → `kappa_star`, `c_star`, `brent_mcmillan_const=0.5569290855`, `improvement_over_bm=5.4138986` |
| `(p,b,r)` 唯一性扫描 | 同上 → `generalized_scan`（$(0,0,1)$:3.0151；$(1,0,1)$:2.5213；$(0,.25,1)$:2.5931；$(0,1,1)$:1.8624；$(0,0,2)$:1.0986） |
| $X/n=1.8$ 恒定（§3.4 的批评对象） | `src/exp3_scaled_argument.py` L208–240；`results/...json` → `high_n_rows[].X` |
| 光滑数暴力扫描 | `src/exp3_scaled_argument.py` L48–60 |
| $\theta$ 部分商、$n\le10^{50}$ 暴力最优 | **本次 PowerShell 实算**（§3.4, §3.6），未落盘；建议补 `scripts/probe_log2_3_cf.py` |

---

## 6. 建议的最小改动清单（交排版/主笔 lane）

1. **L316**：三次项改 $-\frac{p+2}{6}s^3\varepsilon^2$；同步修正 L312 的展开（E1）。
2. **L123**：第一个等号改 $\ge$，并注明"等号需 $|\cos\Phi_n|\ge n^{-o(1)}$，未证"（E4）。
3. **L330–332 Remark + (108) 之后**：声明 $\Delta_{\rm sad}$ 验证的是精确 Stirling 鞍点而非三项截断；引用 §1.7(iii) 的 $R/n^{(a-3)/a}\to-1$，并给出 (1.4)(1.5) 的显式常数（这是 (108)(114) 中 $C_1,C_2$ 的可核验形式）（E2）。
4. **A2 措辞**：全局不等式限定在 $\Gamma_\pm$ 上，并引用 §1.4 反例（否则被一行击穿）。
5. **L487**：替换为三项距离定理 + (3.1)（§3.7）。
6. **T2 表注**：偏差 $\asymp9.5/\ln n$（§2.3）；**T3 表注**：$O(\ln n)$ 可收紧为 $O(1)$，且 $r(n)$ 同等号降级（§2.6）；**T4 表注**：$M_2,M_3$ 通胀 + c 的二次损失（§3.5）。
7. **新增小节**：§2.5 的双标度窗口 (2.3)–(2.5)，作为 T2 的补强（而非替换）。
