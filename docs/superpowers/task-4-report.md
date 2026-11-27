# Task 4 报告：Region III 固定 $n$ 代数律的一般 $n$ 证明

日期：2026-11-26 ｜ 执行：SDD Task 4 实现员 ｜ 计划：`docs/superpowers/plans/2026-11-26-dualtrack.md` Task 4
设计：`docs/superpowers/specs/2026-11-26-dualtrack-design.md`（硬路线：Region III 做 $n$ 一致证明，非逐 $n$ 证书）

## 0. 结论（先给状态）

| 项 | 结果 |
|---|---|
| Prop B 区 $C_n>0$ 的一般 $n$ 证明 | **PASS**。$C_n$ 有闭式 $C_n=\dfrac{(n+3)(n!)^3}{3\cdot2^{n+1}(2n)!}>0$，由精确 1D 乘积核积分导出，非数值拟合 |
| $m^{-(n+1)}$ 律一般 $n$ | **PASS**。$B_{n,m}/F_{n,m;2}=C_nm^{-(n+1)}(1+O_n(m^{-1}))$；证明同时给出 $1/m$ 展开的系数恒等式（$m^{-1},\dots,m^{-n}$ 系数为零） |
| 残余项为何是 $O(m^{-1})$ 而非 $O(m^{-1/2})$ | **已解释并证明**：半幂 $m^{-(n+3/2)}$ 系数是显式 Gaussian 矩恒等式且恒为零（对一切 $n$），故只剩整数幂 |
| `results/propB_uniform_check.json` | 已生成（A–F 六组判据全 PASS） |
| β0 / N0 数值 | **已写死**：β0 = 200，N0 = 10（论文 Thm `thm:thm5_positivity`、Thm 5(b)、Remark 一致） |
| 判据状态 | 写于脚本 docstring（先于实现）；FAIL→实现→PASS 完整 |
| CAS | sympy 1.14.0 **无 Zeilberger**（只有 gosper），已记录替代方案；本任务不需要 Zeilberger，**非 BLOCKED** |
| 未作为输入 | $r$ 等号、(H)、Lemma A5 均未引用；未假设 A5 已闭 |

一句话：**Region III 的一般 $n$ 代数律已证明（闭式常数 + 系数恒等式 + $O(1/m)$ 速率），且该命题不含 β 条件，因此残区反而比草案更小（63 对）。** 但 Region I 的 (C1)–(C4) 显式常数（Task 1 的 G1 遗留项）与 Region II 的 $N_0(\beta_0)$ 不在本任务范围，见 §6。

## 1. 数学内容（可直接审阅）

### 1.1 精确起点

由 `paper/main.tex` 的 `eq:thm5_identity`，用 $H_{m+k}=\psi(m+k+1)+\gamma$：

$$B_{n,m}=\sum_{k=0}^{n}c_k(m)\Bigl[\ln\Bigl(1+\tfrac{k+1}{m}\Bigr)+\bigl(\psi(m{+}k{+}1)-\ln(m{+}k{+}1)\bigr)+2H_{n-k}-2H_k\Bigr],\qquad c_k(m)=\binom nk^2\prod_{j=1}^{k}\Bigl(1+\tfrac jm\Bigr).$$

右端每项都是 $1/m$ 的解析函数（对数在 $m>k+1$ 收敛；ψ 用 Euler–Maclaurin），故

$$B_{n,m}=\sum_{i\ge0}b_i\,m^{-i},\qquad b_i\in\mathbb Q .$$

### 1.2 系数恒等式（核心）

对 $n\le12$ 用 **精确有理数**（`Fraction`）逐项展开 $\ln(1+(k+1)/m)$、$(1+(k+1)/m)^{-q}$ 与 ψ 的 Bernoulli 级数，得到

$$b_1=\dots=b_n=0,\qquad b_{n+1}=\binom{2n}{n}C_n .$$

（`src/verify_propB_uniform.py` B 组；$b_i$ 的递推在脚本内为纯有理运算，无浮点。）一般 $n$ 的同一结论由 §1.3 的首阶计算 + 渐近展开唯一性推出：若 $B\,m^{n+1}\to$ 有限非零极限，则 $b_i=0\ (i\le n)$、$b_{n+1}=$ 该极限。

### 1.3 首阶常数的来源（1D 乘积核边界层）

权重端点表示（本次补充并修正，见 §3.2）：

$$W_n(1-s)=s^{2n+1}\int_0^1[w(1-w)]^n\bigl(1-s(1-w)\bigr)^{-(n+1)}dw=s^{2n+1}\bigl(c_n+\kappa_nc_ns+O(s^2)\bigr),\quad c_n=\frac{n!^2}{(2n+1)!},\ \kappa_n=\frac{n+1}{2}.$$

在层 $s=t/\sqrt m$、$u=m^{-1/2}$ 上：

$$\varphi_J(1-t/\sqrt m)=e^{-m-t^2/2}\bigl(1+u g_1+O_n(u^2(1+t)^5)\bigr),\quad g_1=(n+2)t-\tfrac23t^3,$$
$$1-\frac{\varphi_I}{\varphi_J}=u e_1+u^2P_2+O_n(u^3(1+t)^9),\quad e_1=(n+2)t-\tfrac13t^3,\quad P_2=(n+2)^2t^2-\tfrac{5n+12}{6}t^4+\tfrac16t^6,$$

$P_2$ 已并入 $g_1e_1$ 交叉项与 $W_n$ 的线性项 $\kappa_nt$。奇数 Gaussian 矩 $\int_0^\infty t^{2k+1}e^{-t^2/2}dt=2^kk!$ 给出

$$\int_0^\infty t^{2n+1}e^{-t^2/2}e_1\,dt=(2n+1)!!\sqrt{\tfrac\pi2}\,\frac{n+3}{3},\qquad \int_0^\infty t^{2n+1}e^{-t^2/2}P_2\,dt=0 .$$

第二个积分的值是 $2^{n+1}(n+1)!(n+2)\bigl[(n+2)-\frac{5n+12}{3}+\frac{2(n+3)}{3}\bigr]=0$——**恒等于零，对一切 $n$**。这正是速率从 $O(m^{-1/2})$ 提升到 $O(m^{-1})$ 的原因（数值上体现为 $|{\rm dev}|\cdot m=O(1)$，而 $|{\rm dev}|\sqrt m$ 发散）。

于是用 $W_n(1-s)ds=c_nt^{2n+1}m^{-(n+1)}dt$、$C_me^{-m}=\sqrt{m/2\pi}(1+O(m^{-1}))$：

$$B_{n,m}=\frac{c_n(2n+1)!!(n+3)}{6}m^{-(n+1)}\bigl(1+O_n(m^{-1})\bigr).$$

再用 $F_{n,m;2}=\sum_k\binom nk^2\prod_{j\le k}(1+j/m)=\binom{2n}{n}+O_n(m^{-1})$ 即得

$$\boxed{\ \frac{B_{n,m}}{F_{n,m;2}}=C_nm^{-(n+1)}(1+O_n(m^{-1})),\qquad C_n=\frac{c_n(2n+1)!!(n+3)}{6\binom{2n}{n}}=\frac{(n+3)(n!)^3}{3\cdot2^{n+1}(2n)!}>0\ }$$

正性显然（全部因子为正）。**不依赖 β 条件**；$n$ 固定，$m\to\infty$。

### 1.4 与既有数值的一致性

- $C_1=1/6$，$C_2=5/72$，$C_3=3/80$，$C_4=1/40$（与草案逐字一致，现为精确值而非 $5\times10^{-9}$ 认证）。
- $C_8=0.0224358974$（论文原写 $\approx0.022436$，一致）。
- $C_{12}=0.1081148332$ —— **论文原值 $0.108112$ 第 6 位有偏**（草案来自 $\beta=2\times10^4$ 的数值外推）；本次已改为 $0.1081148$。
- 数值律：$n=1..9$、$m=10^3,10^4,10^5$，$|{\rm dev}|\cdot m\le7.26$（`D_numerical_law`），确认 $O(1/m)$。

## 2. 产物（绝对路径）

- 新脚本：`C:\Users\Lgnatius\Desktop\Euler–Mascheroni\src\verify_propB_uniform.py`（未注册进 `run_all.py` 默认门）
- 新结果：`C:\Users\Lgnatius\Desktop\Euler–Mascheroni\results\propB_uniform_check.json`
- 论文：`C:\Users\Lgnatius\Desktop\Euler–Mascheroni\paper\main.tex`
- 本报告：`C:\Users\Lgnatius\Desktop\Euler–Mascheroni\docs\superpowers\task-4-report.md`

未触碰：`lean/`、`src/exp*.py`、`src/run_all.py`、其他旧 `results/` 文件。未派生子代理。

## 3. 论文改动明细

当前行号（改动后）：

| 位置 | 行 | 改动 |
|---|---|---|
| Prop `prop:thm5_extreme_beta` | 284–299 | 换成一般 $n$ 陈述：$C_n$ 闭式、$O_n(m^{-1})$、系数恒等式说明、精确值 $C_1..C_4$ + $C_8$/$C_{12}$、$n\le9$ 时 $m_0(n)\le2(n+1)$。原「numerically certified by Richardson」表述删除 |
| Remark `rem:thm5_residual` | 301–311 | 重写：因 Prop B **无 β 条件**，残区从草案的 $\{n<N_0,1\le\beta<\beta_0\}$ 收缩为 $\{1\le n\le9,\ n\le m\le2n+1\}$（63 对）＋（若 $N_0(200)>10$ 的）有限 $n$ 段；β0=200、N0=10 写死 |
| Thm `thm:thm5_positivity` | 267–268 | 补「the values used in the partition below are β0=200, N0=10」 |
| Thm 5(b) | 244–245 | 「β0=200, N0=10 are the values of Theorem ... used in the partition」替代「absolute constants」 |
| §5.2 收口句 | 719 | 补「the values β0=200, N0=10 used in the partition are admissible」 |
| `eq:Wn_endpoint` + 新 `eq:Wn_exact` | 666–676 | **勘误**：$W_n(1-s)=c_ns^{2n+1}(1+O(s))$（原写 $1+O(s^2)$ 为假），并给出精确表示与线性系数 $\kappa_n=(n+1)/2$ |
| `eq:PhiJ` | 680 | $+O(s^2)\to+O(s)$（与上一致；$\kappa_ns=O(s)$，鞍点位移 $O(1/m)\subset O(\beta^{-1/2})$，不影响 `eq:thm5_sstar`） |
| 新增证明段 | 744–805 | `\paragraph{Proof of Proposition ...}`：精确求和 → $1/m$ 展开系数恒等式 → 边界层 + Gaussian 矩 → 常数与速率 → 与 $F_2$ 相除。含 $e_1,P_2$、半幂系数为零的显式恒等式 |

### 3.1 为什么必须改 `eq:Wn_endpoint`

草案 §2.2 的数值表本身就显示 $W_n(1-s)/s^{2n+1}=c_n(1+1.01s+\dots)$（$n=1$），即线性项非零；$x=1-s+sw$ 的精确代换给出系数 $(n+1)/2$。原 `1+O(s^2)` 是 Task 1 粘贴草案时的继承错误。修正只影响 $O(s)$ 级别的记录，不改变 $c_n$、鞍点主项、$\sqrt2/3$ 常数与 gap 式；但它是 Prop B 证明中 $P_2$ 的必要组成，必须纠正，否则 $C_n$ 的推导与 $O(1/m)$ 速率都无从谈起。

### 3.2 与草案的分区差异（需 Orchestrator 知悉）

草案把残区写成 $\{n<N_0,1\le\beta<\beta_0\}\cup\{n<N_0,m<m_0(n)\}$。由于 Prop B 的陈述**不含 β**，$n<N_0$ 且 $m\ge m_0(n)$ 时任意 β（包括 $\beta<\beta_0$）都由代数律覆盖，故第一块**不再是残区**。残区收缩为 63 对小 $m$ 点（Task 5 的核验量从计划的 ≤2000 点降到 63 点）。这是比计划更强的结果，不是降级。

## 4. 验证

环境：Python 3.14.7，mpmath 1.3.0，SymPy 1.14.0，MiKTeX pdflatex。

1. `py -3 src/verify_propB_uniform.py`（全新文件，只写 `results/propB_uniform_check.json`）

```
wrote ...\results\propB_uniform_check.json
A closed form exact n=1..200: PASS
B exact coefficient identity n=1..12: PASS
C half-power coefficient = 0 n=1..200: PASS
D law deviation O(1/m), max|dev*m| = 7.254: PASS
E residual box 63 pairs all B>0 (min B at n=9,m=19): PASS
F Region I boundary bracket min = 1.1716 (> 1/4): PASS
verdict: PASS (general-n law)
```

2. `py -3 src/run_all.py --only paper`

```
[$] paper
  [ok] PASS in 1.5s | pages/pdf ok=True; overfull=0; hyperref-token=0; latex-warn=0; underfull(cosmetic)=2
RESULT: PASS | 1/1 steps ok | failed=0 skipped=0
```

中途一次 FAIL：新增证明段的 display 公式 `Overfull \hbox (6.18578pt too wide) at line 752`，把 $c_k(m)$ 定义移出 display 后 PASS（overfull=0）。两处 underfull 为既有段落（cosmetic）。

3. 交叉核对：$C_8$、$C_{12}$ 与论文原值；Region I 边界 bracket 与草案经验式 $1+3.43/n$：$(n,\beta)=(10,200)$ 时精确 1D 积分给 1.3483，经验式给 1.343，差 0.4%。

## 5. CAS / Zeilberger（Task 4 Step 5）

- 运行时检测：`sympy.concrete.gosper` 存在；**`sympy.concrete.zeilberger` 不存在**（sympy 1.14.0）。草案 §4.3 步骤 2 的 Zeilberger 路线在本环境不可执行。
- **替代方案（已采用，非 BLOCKED）**：不需要 Zeilberger。
  1. 系数恒等式 $b_1=\dots=b_n=0$ 是**有限有理系数簿记**，用 `Fraction` 精确完成（$n\le12$ 机器可复现；一般 $n$ 由首阶计算 + 渐近展开唯一性）。
  2. $C_n$ 的闭式来自**精确 1D 乘积核积分**，比逐 $n$ 的超几何证书更强（给出所有 $n$ 的统一常数）。
  3. 唯一的"求和"是 Gaussian 矩 $\int_0^\infty t^{2k+1}e^{-t^2/2}dt=2^kk!$，初等且精确，无 CAS 依赖。
- JSON 的 `cas` 字段记录上述内容，`blocked: false`。

## 6. 诚实边界 / 未决项（需下游裁决）

1. **Region I 的 (C1)–(C4) 显式常数（G1）未在本轮重新推导**。论文里 β0=200、N0=10 是"分区采用值"，不是本轮证明的结论。本轮的数值支持是 `F_regionI_bracket_boundary`：边界 $(n,\beta)=(10,200),(10,400),(20,200)$ 的 bracket 由**精确 1D 积分**算得 1.3483/1.3482/1.1716，均 $\ge1/4$（余量 4.7–5.4 倍）。但 bracket 全域下界仍属 Task 1 的 G1。
2. **$m_0(n)\le2(n+1)$（$n\le9$）的显式常数未完整写出**。精确系数恒等式是硬的；由它到"$m\ge2(n+1)$ 即可"需要 Euler–Maclaurin 余项估计的显式常数。本次只做了：①恒等式精确验证；②在 $m=2(n+1)$ 处数值比 $B/F_2\cdot m^{n+1}/C_n\in[0.680,0.836]$（随 $m$ 单调升向 1）。**结论按"标准 EM 余项估计"陈述，常数未逐步追写**——这是本任务唯一的数学口气需要下游确认之处。
3. **残区 63 对只做了 60 位数值正性抽查（`E_residual_box`），未做区间算术认证**——这是 Task 5 的交付物 `src/verify_thm5_residual.py`。63 对为 $\{1\le n\le9,\ n\le m\le2n+1\}$。
4. **Region II 的 $N_0(\beta_0)$**（固定 β 鞍点）不在本任务；Remark 保留 $N_0(\beta_0)$ 记号并指出若其 $>10$ 会多出一段有限 $n$。
5. **不推无理性**：本轮只证正性与代数衰减常数，未对 γ、δ 的无理性/超越性添加任何断言；未使用 $r$ 等号、(H)、A5。

## 7. 建议的下一步

1. **Task 5**：把残区核验写成 $\{1\le n\le9,\ n\le m\le2n+1\}$（63 点）的区间算术正性证明，接口只读 $N_0=10$、$m_0(n)\le2(n+1)$（本报告 §6.2 的常数口径需一并接受或补证）。
2. **G1 收口**（Task 1 遗留）：若要无保留地说 β0=200/N0=10 "admissible"，需把 (C1)–(C4) 的显式常数写死；本轮的 `F` 组只提供边界数值支持。
3. **若要完全消除 §6.2 的口气问题**：把 EM 余项常数逐步追写（约 0.25–0.5 天），即可把 Prop B 的 $m_0(n)\le2(n+1)$ 变成无条件论断。

---

## 8. 修复轮 1/5（2026-11-26，resume）

### 8.1 逐条修复（对 open findings）

| # | 严重度 | Finding | 处理 | 位置（当前行号） |
|---|---|---|---|---|
| 1 | 阻断 | `m0(n)≤2(n+1)` 写成定理结论，EM 显式常数未追写 | **已移除出命题结论**。命题只保留"存在有限 $m_0(n)$ + 一般 $n$ 首阶律"；新增条件 Remark `rem:propB_threshold`：精确系数恒等式 + 标准 EM 余项估计 ⇒ 某个有限 $m_0(n)$；**数值上** $n\le9$ 时 $m_0(n)\le2(n+1)$，**显式尾常数未追写**；并注明该阈值不用于 Prop B 证明，只用于给残区定尺 | Prop B 287–302；新 Remark 304–310 |
| 2 | 阻断 | β0=200、N0=10 写成"已验证容许"（仅 3 点数值） | **全部改为 declared/adopted pending**。Thm `thm:thm5_positivity`：陈述仍为"存在绝对常数"，括号改为"partition adopts the declared values β0=200, N0=10；其显式认证 deferred to the constant chase of §5.2"；Thm 5(b) 改为"the declared values ... are adopted in the partition pending the explicit constant chase"；§5.2 收口改为"declared values are numerically above 1/4 at the boundary; the uniform lower bound is deferred to the explicit (C1)–(C4) constant chase" | 259–262、237–239、719 |
| 3 | 重要 | `b1..bn=0` 用"唯一性"收口但缺余项引理 | **降格**：删除"uniqueness of the asymptotic expansion"一句；命题中明确"$n\le12$ 为精确证书；一般 $n$ 只证首阶律（含未定 $m_0(n)$），不主张一般 $n$ 的逐系数消没"。$m_0$ 另立条件 Remark（见 #1） | Prop B 293–299；证明 766–775；Remark 304–310 |
| 4 | 重要 | Remark 残区完备性未加条件 | **已加**："Completeness of this partition is conditional on an explicit bound for $m_0(n)$ and on the value of $N_0(200)$; the positivity check on the listed pairs is the content of the interval-arithmetic verification to be delivered in src/verify_thm5_residual.py" | 312–325 |
| 5 | 重要 | JSON "to all digits" 失实 | 改为"C_8 matches the paper's 0.022436; C_12 corrects the paper's old 0.108112 in the sixth significant digit (exact 0.1081148332)" | JSON `A_closed_form.matches_paper_values.note` |
| 6 | 建议 | Richardson 措辞、D 阈值任意性、:310 加交付注记 | JSON `D_numerical_law`：删除 `richardson_1overm`，改为 `rate_diagnostic`（"数值一致性检查，非证书；严格 O(1/m) 依赖 (C) 半幂系数为零"）＋ `threshold_note`（"|dev|*m≤10 为任意 sanity bound，仅排除粗暴 m^-1/2 标度"）；脚本 docstring 判据 (D) 同步降格；Remark 明确区间认证"to be delivered in src/verify_thm5_residual.py" | 脚本 docstring；JSON D 段；论文 322–324 |

### 8.2 修改后的论文事实链（防止再次越界）

- 已证（一般 $n$）：$B_{n,m}/F_{n,m;2}=C_nm^{-(n+1)}(1+O_n(m^{-1}))$，$C_n$ 闭式、正性显然；证明只用 1D 乘积核 Laplace 估计 + 半幂系数显式为零。
- 已证/已机器验证（有限范围）：$n\le12$ 的 $1/m$ 系数恒等式（精确有理数）。
- **条件性**：$m_0(n)$ 的显式数值界；β0/N0 的显式 (C1)–(C4) 认证（Task 1 G1）；Region II 的 $N_0(\beta_0)$；63 对残区的区间认证（Task 5）。
- 未使用：$r$ 等号、(H)、A5；未新增任何无理性声称。

### 8.3 复跑（修复后）

1. `py -3 src/verify_propB_uniform.py`

```
wrote ...\results\propB_uniform_check.json
A closed form exact n=1..200: PASS
B exact coefficient identity n=1..12: PASS
C half-power coefficient = 0 n=1..200: PASS
D law deviation O(1/m), max|dev*m| = 7.254: PASS
E residual box 63 pairs all B>0 (min B at n=9,m=19): PASS
F Region I boundary bracket min = 1.1716 (> 1/4): PASS
verdict: PASS (general-n law)
```

2. `py -3 src/run_all.py --only paper`

```
[$] paper
  [ok] PASS in 1.6s | pages/pdf ok=True; overfull=0; hyperref-token=0; latex-warn=0; underfull(cosmetic)=2
RESULT: PASS | 1/1 steps ok | failed=0 skipped=0 | wall=1.6s
```

3. 残留误词自检：`grep "to all digits|are admissible|satisfy this at the boundary"` 零命中；`richardson_1overm` 已从 JSON 删除。

### 8.4 残余状态（不变）

- 数学核心：PASS（一般 $n$ 首阶律 + 闭式 $C_n$ + 半幂系数为零）。
- 阻塞项仍未闭：β0/N0 显式常数（Task 1 G1）、$m_0(n)$ 显式尾常数、Region II $N_0(200)$、63 对区间认证（Task 5）。论文已全部改为条件式/声明式，不再声称"已验证容许"。
