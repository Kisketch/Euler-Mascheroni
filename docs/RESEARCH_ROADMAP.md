# Euler–Mascheroni 常数 ($\gamma$) 无理性与有理逼近：中长期前沿研究路线图（Phase 1.5 – Phase 5）

> **核心科学立场声明**：截至目前（2026 年 11 月），$\gamma$ 与 Euler–Gompertz 常数 $\delta = e E_1(1)$ **各自的无理性、代数性与超越性仍然全部开放**。本路线图严格区分三类信息：**[已证]** Phase 1 严格证明并经 Lean 4 / 高精度数值校验的定理；**[探针]** 本次规划周期新完成的符号/数值可行性探针结果；**[待攻克]** 下一阶段待严格证明的命题或高风险前沿探索方向。任何阶段均不得将数值启发或部分障碍突破夸大为 $\gamma \notin \mathbb{Q}$ 的证明。

---

## 0. 总体战略定位与完整逻辑链条

Phase 1 在 Barnes 型围道积分与混合型多重正交多项式（MOP）谱系中取得了三项关键推进：
1. 反驳了 Wolfs–Van Assche (2025, §5) 关于固定迭代次数 $p \ge 2$ 可消除 $1-\cos\frac{2\pi}{p+3}$ 衰减因子的声称（Theorem 1）；
2. 通过多尺度调参（Theorems 2–4）及严格正二重积分构造 $B_{n,m} = \mathcal{J}_{n,m} - \mathcal{I}_{n,m} > 0$（Theorem 5），将 $\gamma$ 的最佳已知渐近有理逼近质量从代数衰减 $O(n^{-1/a}/\ln n)$ 推进至双对数纪录 $r(n) = \frac{\ln\ln n}{\ln n}(1+o(1))$；
3. 揭示了为什么这一整套经典 Barnes/MOP 谱系依然被死锁在 $r(n) \to 0 < 1$（Theorem 6 的 $n\ln n$ 清分壁垒）。

由此出发，下一阶段的完整逻辑链条不是“盲目再调几个指数参数”，而是**一条环环相扣、自带证伪止损门控（Go/No-Go Gates）的五阶段长链**：

```mermaid
flowchart TD
    S0["Phase 1 已完成基线: Theorems 1-6 + Lean4 Core + 1600位验证"] --> S1["Stage I (Phase 1.5): 审稿级加固与 Paper 1 发表"]
    S1 --> G1{"Gate I: 无条件正性 + 一致鞍点 + 零警告通过?"}
    G1 -- "否: 回补分析细节" --> S1
    G1 -- "是: 投稿 Math. Comp. / arXiv" --> S2["Stage II (Phase 2): 高维 Bell/Zeta + 二维曲轨 CMF + Euler-Lehmer 理论"]

    S2 --> W21["WP2.1: d>=3 高阶极点族 B^(d)_{n,m} (同步 r ~ (d/2) lnln n / ln n)"]
    S2 --> W22["WP2.2: 3F1 二维全纯递推与曲轨 CMF 定理 (连接 Kalisch 2026)"]
    S2 --> W23["WP2.3: Euler-Lehmer 常数 gamma(a,q) 与 digamma 统一记录"]

    W21 --> G2{"Gate II: d(n) 随 n 增长能否绕过 Nesterenko / d_m 壁垒?"}
    W22 --> S3["Stage III (Phase 3): 广义 Barnes / CMF 障碍守恒律 (No-Go 定理)"]
    W23 --> S3
    G2 -- "正性/清分突破成立" --> S3
    G2 -- "d(n) 遇基维数增长壁垒: 诚实归档" --> S3

    S3 --> W31["WP3.1: 欧拉-麦克劳林尾项 Delta_m 分解 (无 d_m vs 有 d_m)"]
    S3 --> W32["WP3.2: 广义 Meijer-G 右衰减-算术清分守恒不等式"]
    S3 --> W33["WP3.3: 系统性 p-adic / GCD 赋值扫描 (n<=80)"]

    W33 --> G3{"Gate III: 是否发现 ln(gcd)/ln(Q) -> c > 0.5 异常素因子约化?"}
    G3 -- "是 (低概率高回报): 分支升级提取超常公因子" --> S4B["Track IV-B 专项突破"]
    G3 -- "否: 锁定 Barnes 架构极限 -> 必须换轨" --> S4["Stage IV (Phase 4): 跳出 Barnes 框架的三条前沿轨道"]

    S4 --> S4A["Track IV-A: (gamma, delta) 联合有效无理/超越测度 (高确定性)"]
    S4 --> S4B["Track IV-B: 非 Barnes p-adic 约化搜索 (Rhin-Viola / Zudilin / Sondow)"]
    S4 --> S4C["Track IV-C: Stieltjes 常数 gamma_k 与 Hurwitz zeta 逼近"]

    S1 --> S5["Stage V (贯穿全周期): Lean 4 + Mathlib 完整形式化与开源预印本核查基准"]
    S2 --> S5
    S3 --> S5
    S4 --> S5
```

### 逻辑链条的因果闭环解释
1. **Stage I $\to$ Stage II**：只有先把 Paper 1 的基础引理（特别是全局最速下降、一致鞍点余项与 $B_{n,m}>0$ 全域证明）打牢并建立对 WvA (2025) 与 Kalisch et al. (2026) 的精确学术对话，才能安全推广到高维与二维动力学系统（Paper 2）。
2. **Stage II $\to$ Stage III**：Probe 2B/2C 与 Probe 4A 已经揭示，在固定 $d$、二维 CMF 曲线轨迹、以及有理点 $\psi(a/q)$ 上，都能把质量推至 $O(\frac{\ln\ln n}{\ln n})$，但依然受制于 $d_m$ 或 $n!$ 增长。Stage II 完成后，我们已摸清 Barnes / Meijer-$G$ / CMF 宇宙的全部边界，正好水到渠成地在 Stage III 证明统一的**结构性 No-Go 守恒定理**（Paper 3），回答“为什么过去二十年所有超几何/MOP 方法全都止步于 $r(n)\to 0$”。
3. **Stage III $\to$ Stage IV**：一旦定理级别地确认“不打破 $d_m / n!$ 分母机制就绝对无法越过 $r=1$”，研究重心便可名正言顺且精准地转向**两条本质不同的突围方向**：一条是高确定性的有效联合测度（Track IV-A：$(\gamma,\delta)$ 联合有效无理/超越测度）；另一条是高风险高回报的非 Barnes 组合约化搜索（Track IV-B：Rhin–Viola 群作用 / Zudilin 良平衡级数 / Sondow 积分）以及 Stieltjes 常数扩展（Track IV-C）。
4. **Stage V（横切层）**：随着每阶段定理推进，用 Lean 4 + Mathlib 将代数清分核心、零曲率矩阵恒等式与严格区间算术证书固化下来，同时沉淀为社区检验“声称证明 $\gamma \notin \mathbb{Q}$”预印本的自动化工具链。

---

## 0.5 规划期预研探针（Feasibility Probes）实证台账

在起草本路线图前，我们对关键候选方向进行了 **6 项独立数值与符号可行性探针测试**（全部使用 `mpmath` 50–120 位精度、`fractions.Fraction` 精确有理算术与 `SymPy` 符号求解），直接淘汰虚假路线、确认真实突破口：

| 探针编号 | 测试对象与命题 | 核心观测事实（Exact Observed Output） | 战略启示与证据等级 |
| :--- | :--- | :--- | :--- |
| **Probe 1A** | $B_{n,m} > 0$ 在 $\beta \gg n^2$ 极端区及 $m\to\infty$ 渐近 | $n=1,2,3,4$ 下直至 $m=10000$ 全部满足 $B_{n,m}>0$；$(B_{n,m}/F_{n,m;2})\,m^{n+1}$ 在 $m=10000$ 分别稳定趋于 $0.16665417$, $0.069434399$, $0.037491376$, $0.024991902$（数值提示常数 $\approx \frac{1}{6}, \frac{5}{72}, \frac{3}{80}, \frac{1}{40}$） | **[探针]** $B_{n,m}>0$ 极可能对一切 $m\ge n\ge 1$ 无条件成立，但 $\beta \gg n^2$ 衰减律变为 $O(m^{-(n+1)})$ 而非 $O((8e\beta)^{-n})$，必须单补积分正性证明 |
| **Probe 1C** | $H_{m+k} = H_m + (H_{m+k}-H_m)$ 尾项分离结构 | 精确 `Fraction` 验证 $m^n d_n \widetilde{F}_{n,m;1} \in \mathbb{Z}$ 对所有测试 $(n,m)$ 成立（**完全不需要 $d_m$**！） | **[探针]** $B_{n,m}$ 本质上是以 $m^n d_n$ 代价高精度逼近移动尾项 $\Delta_m = H_m - \ln m - \gamma$；$d_m = e^m$ 代价**纯粹**源于剥离 $H_m$ 以单独分离 $\gamma$ |
| **Probe 2B-Exact & 鞍点扫描** | $d$ 重极点族 $B_{n,m}^{(d)}$（$d=2..6$ 有限留数及 $d\le 1000$ 鞍点） | $d=3, n=20, \beta=8$ 时 $-\ln|B|/n = 6.50676$（理论 $\frac{3}{2}\ln(3e\beta)=6.26708$），$-\ln|B/c|/n = 7.98231$；发现 $\mathcal{J}^{(d)}$ 对称鞍点方程 $x^{-d} = 1 + \frac{1}{\beta(1-x)}$，且 **$d \ge 4$ 发生主导积分反转**：$d=4,\beta=16$ 时 $\phi_J - \phi_I = -0.16448 < 0$（$\mathcal{I}^{(d)}$ 反超 $\mathcal{J}^{(d)}$），且 $d=4, n=20$ 在 $\beta=8$ ($-1$) 与 $\beta=32$ ($+1$) 间发生符号翻转；当 $d=100, \beta=1$ 时 $-\ln|\text{err}|/n \approx 431.41$ vs $(d-1)\beta + \phi_c \approx 168.42$ | **[探针]** 固定 $d \ge 3$ 给出 $\{1, L, L^2+\zeta(2), \dots, Y_{d-1}\}$ 同时逼近新纪录 $\frac{d}{2}\frac{\ln\ln n}{\ln n}$；同时暴露变维 $d=d(n)$ 与 $d\ge 4$ 主导积分反转这一全新解析现象 |
| **Probe 2C** | $d \ge 3$ 高阶极点有理部分清分测试 | 精确 `Fraction` 验证 $d=2,3,4$ 下，$m^n d_m^{d-1}$ **无需再乘 $(d-1)!$** 即可把常数有理部分 $R_0$ 完全清分为整数（`denom = 1`） | **[探针]** 因为 $(m+k+\varepsilon)_k$ 中超 $m$ 因子全在分子，仅 $\Gamma(1+\varepsilon)\prod_{j=1}^m(1+\varepsilon/j)$ 分母贡献极点，节省了 $(d-1)!$ 因子 |
| **Probe 4A** | $F_{n,m;2}(X) = {}_3F_1(-n,-n,m+1;1;1/X)$ 双方向递推 | `SymPy` 精确求核并过约束检验（$n=0..22, m=0..24$）：固定 $m=1,X=2$ 沿 $n$ 满足**仅 2 阶（$n$ 的 4 次多项式系数）**递推；固定 $n=3,X=2$ 沿 $m$ 满足**仅 2 阶（$m$ 的 1 次线性系数）**递推 | **[探针]** $B_{n,m}$ 的分母多项式天然构成极低阶二维整全系统（2D Holonomic / Rank-2~4 CMF），直接连通 Kalisch et al. (2026) |
| **Probe 4C** | 有理偏移 $\Gamma(t+m+a/q)$ 对 $-\psi(a/q)$ 与 Euler–Lehmer 常数 $\gamma(a,q)$ 的推广 | 测试 $a/q \in \{1/2, 1/3, 1/4, 2/3\}$，在 $n=20, m=160$ ($\beta=8$) 全部满足 $B>0$，且 $-\ln|B/F_2|/n \in [5.12585, 5.13525]$，紧密吻合 $\ln(8e\beta) = 5.15888$ | **[探针]** Theorem 5 可全量平行推广至所有 $-\psi(a/q)$ 与 Euler–Lehmer 常数 $\gamma(a,q)$，均达到 $r(n)=\frac{\ln\ln n}{\ln n}$ |

---

## Stage I (Phase 1.5)：Paper 1 审稿级加固、arXiv 首发与期刊投稿

- **目标定位**：将 Phase 1 手稿从“结果正确、数值与核心引理完备”提升为“无懈可击、零审稿漏洞的顶刊发表级论文（Paper 1）”。
- **依赖关系**：以 [`docs/PHASE1_AUDIT.md`](PHASE1_AUDIT.md) 的 A1–A8 清单为直接输入；是后续所有 Stage 的学术信誉与方法论地基。

### 工作包分解（Work Packages）

1. **WP1.1：文献勘误与全量 BibTeX 审计（优先级 P0）**
   - 修正 `paper/main.tex:642` `\bibitem{Kalisch2026}` 的 4 位作者名首字母（`R.~Kalisch, T.~Monderer, E.~Leibtag, S.~Weinbaum, M.~Shalyt, and I.~Kaminer`）。
   - 用 Crossref / OpenAlex / arXiv 元数据逐条核对其余全部参考文献，并检索补充近期关键文献（Sondow, Fischler–Rivoal 2024 等）。
   - 修复全部 10 处 `Overfull \hbox` 与 23 处 `hyperref` PDF 书签警告，确保 `pdflatex` 零报错、零溢出、零书签警告。

2. **WP1.2：解析证明全闭环（Theorems 1–5 严格化）**
   - **Theorem 1**：补写全局最速下降形变路径引理（验证 $\operatorname{Re}\varphi_n^{\pm}(s) < \operatorname{Re}\varphi_n^{\pm}(\omega_{\pm 1})$ 沿上下弧全局成立并排除 $\omega_{\pm 2},\dots$）；给出显式 Stokes 预因子 $C_1(x,p), C_2(x,p)$ 与相位 $\Phi_n(x,p)$；新增 $p=2$ 情况的 5 阶递推关系 + Birkhoff–Trjitzinsky 独立证明小节，直接呼应 Wolfs–Van Assche (2025) Prop. 2.8。
   - **Theorems 2 & 3**：建立统一“一致大参数鞍点引理（Uniform Saddle-Point Lemma）”，严格控制同步变化的 $\sigma_z/|\operatorname{Im}(z_{\pm 1})| \sim \sqrt{p/n} \to 0$ 与三阶余项 $n|W'''(z_0)|\sigma_z^3 \sim (np)^{-1/2}\to 0$；补充 $\alpha_c = 1/\ln 2$ 处的临界双标度律分析。
   - **Theorem 4**：基于 $\log_2 3$ 连分数逼近给出 $|\ln(2^{a_n}3^{b_n}/(c^* n))| \le C/\ln n$ 且 $a_n, b_n = O(\ln n)$ 的显式初等构造，消除定性“稠密性”表述。
   - **Theorem 5（核心硬仗）**：
     - 对 $m \ge n \ge 1$ 全范围证明 $B_{n,m} > 0$（结合 Probe 1A：先对 $1 \le \beta \le c n^2$ 用二维 Laplace 一致界解决；对 $\beta \gg n^2$ 通过把 $(xy)^{-m-n-2}e^{-m/(xy)} - (xy)^m e^{-mxy}$ 在 $m\to\infty$ 下作 Mellin/积分核级数展开证明正性；若全范围初等证明过长，则先将主定理严格陈述为 $1 \le \beta \le c n^2$ 并在独立命题中证明 $m \gg n^3$ 正性，确保证明与定理作用域 100% 匹配）；
     - 补全 $\beta(n) \sim \ln n/\ln\ln n$ 同步增长时二维 Hessian 最小特征值 $\lambda_{\min}\asymp m$ 下的一致 Laplace 余项估计；
     - 将 $m_n = 2^a 3^b$ 全序列逼近升级为正式 Corollary 并补充验证实验。

3. **WP1.3：Lean 4 有限和清分扩展与全套 CI 脚本**
   - 在 Lean 4 中从 `universal_clearing_Bnm` 进一步推进到实际有理和式 $S_{n,m,M}(F_{n,m;1} - k L_M F_{n,m;2})$ 的 $\mathbb{Z}$ 整性定理，以及 Theorem 4 的无理数无关纯代数等式形式化。
   - 统一 Table 1 注记（以真实有限尺度精确值替代易误解的 `1.369*` 渐近估算展示）并编写 `src/run_all.py` 一键回归测试套。

4. **WP1.4：arXiv 首发、学术通信与期刊投稿**
   - 首发 `arXiv [math.NT]`，同时附带公开 GitHub/Zenodo 代码与 Lean 4 校验包。
   - 向 Wolfs & Van Assche（就 Theorem 1 勘误）、Kalisch et al.（就 CMF 曲轨对比）、Rivoal 及 Hessami Pilehrood 发送学术交流邮件。
   - 期刊投递排序：**首选 *Mathematics of Computation***（完美契合：解析逼近新纪录 + 纠正前沿论文误差 + 高精度计算 + Lean 4 形式化），备选 *Acta Arithmetica* 或 *Combinatorics and Number Theory*（Wolfs–Van Assche 原刊）。

### Gate I（Stage I 验收门控）
- **[通过条件]**：`pdflatex` 零 `Overfull \hbox` 与零 `hyperref` 警告；`lean.exe` 零 `sorry` 通过；`run_all.py` 全部单元测试与高精度断言通过；所有定理证明作用域（尤其 Theorem 5 正性条件）与文本证明完全一致。

---

## Stage II (Phase 2)：高维同时 Bell/Zeta 逼近、二维曲轨 CMF 与 Euler–Lehmer 统一理论（Paper 2）

- **目标定位**：将 Phase 1 的单常数二重积分技术全面推广至三个天然关联的高维数学结构，形成第二篇独立重磅论文（Paper 2）。
- **可行性支撑**：已由 Probe 2B-Exact、Probe 2C、Probe 4A、Probe 4C 及 $(d,\beta)$ 精确鞍点扫描验证可行性。

### WP2.1：高阶极点族 $B_{n,m}^{(d)}$ 与同时 Bell/Zeta 线性型（$d \ge 3$）
1. **解析恒等式与新代数清分定理**：
   研究 $d$ 重极点围道积分
   $$\Phi_{n,m}^{(d)} := \frac{n!^d}{m!}\frac{1}{2\pi i}\int_{\operatorname{Re}(t)=c>n} \frac{\Gamma(t+m+1)\Gamma(t-n)^d}{\Gamma(t+1)^d} m^{-t}\,\mathrm{d}t = \mathcal{J}_{n,m}^{(d)} - (-1)^{d(n+1)}\mathcal{I}_{n,m}^{(d)},$$
   它在 $t=0,\dots,n$ 的留数和生成关于完全 Bell 多项式基 $\{1, L, L^2+\zeta(2), \dots, Y_{d-1}(-L,\zeta(2),\dots,(-1)^{d-2}(d-2)!\zeta(d-1))\}$（其中 $L = \gamma+\ln m$）的同时线性型。
   - **待证清分定理（Probe 2C 已在 $d=2,3,4$ 精确验证）**：证明 $m^n d_m^{d-1}$ **无需额外乘 $(d-1)!$** 即可把全部有理调和积系数清分为整数！核心算术机制：$\Gamma(m+k+1+\varepsilon)/\Gamma(m+1)$ 中大于 $m$ 的因子 $(m+1+\varepsilon)\cdots(m+k+\varepsilon)$ 全在分子（无极点），仅前 $m$ 项 $\prod_{j=1}^m(1+\varepsilon/j)$ 及 $\binom{n}{k}^d$ 中的 $(-t)_{n+1}^{-d}$ 贡献阶数不超 $d-1$ 的 $1/j^r$ 极点，分母素数幂次严格被 $d_m^{d-1}$ 吸收。
2. **$d \ge 4$ 主导积分反转现象与同步逼近新纪录**：
   - 利用 $d$ 维对称鞍点方程 $x^{-d} = 1 + \frac{1}{\beta(1-x)}$（对 $\mathcal{J}^{(d)}$）与 $x^d = 1 - \frac{x}{\beta(1-x)}$（对 $\mathcal{I}^{(d)}$），建立 $d$ 维实 Laplace 渐近理论。
   - **关键新现象（待完整解析定界）**：在 $d=2$ 时 $\mathcal{J}^{(2)}$ 永远主导 $\mathcal{I}^{(2)}$；但在 $d \ge 4$ 时，当 $\beta$ 跨越某临界值（或整个大 $\beta$ 渐近区）时，$\mathcal{I}^{(d)}$ 反超 $\mathcal{J}^{(d)}$（如 Probe 2B 精确扫描所示，$d=4,\beta=16$ 时 $\phi_J - \phi_I = -0.1645 < 0$），且偶 $d$ 与奇 $d$ 在求和符号上呈现完全不同的消长机制（奇 $d$ 因 $(-1)^{d(k+1)}$ 交错导致 $|c_{d-1}|$ 缩减但实测仍有指数级非零下界）。
   - 取 $m = 2^k \sim \frac{n\ln n}{(d-1)\ln\ln n}$，证明固定 $d \ge 3$ 的同时有理/线性型逼近质量达到
     $$r^{(d)}(n) = \frac{d}{2}\frac{\ln\ln n}{\ln n}(1+o(1))$$
     （例如 $d=3$ 达 $\frac{3}{2}\frac{\ln\ln n}{\ln n}$，$d=4$ 达 $2\frac{\ln\ln n}{\ln n}$），相比 Hessami Pilehrood & Hessami Pilehrood (2012) 的代数衰减同时逼近提升至双对数阶。
3. **变维 $d = d(n) \to \infty$ 的可行性与严格限制评估**：
   - 精确鞍点扫描表明：在 $m = n = 2^k$ ($\beta=1$) 下取 $d = \lfloor \alpha \ln n\rfloor$ 时，清分后线性型绝对值满足 $\frac{1}{n}\ln|n^n d_n^{d-1}(d-1)! B_{n,n}^{(d)}| \approx -(2\ln 2 - 1)d + \ln n$，只要 $\alpha > \frac{1}{2\ln 2 - 1} \approx 2.5887$ 即呈指数趋零！
   - **严格数学纪律边界**：随着 $d(n) \to \infty$，该线性型张成的 $\mathbb{Q}$-线性空间维数 $d(n)$ 本身也在增长（类似 Ball–Rivoal 对 $\zeta(2k+1)$ 的机制，但这里多出 $\gamma, \ln 2$ 混合项）。WP2.1 必须严格检验其系数高度（height）增长是否满足 Fischler–Nesterenko 线性无关判据；若因 $d_n^{d-1}$ 导致线性无关维数下界失效，必须坦诚将其定性为“增长基空间上的超指数小线性型”，不得包装成固定有限集的无理性证明。

### WP2.2：二维整全系统与“曲轨保守矩阵场（Curved-Trajectory CMF）”统一理论
- **出发点**：Probe 4A 已在 `SymPy` 中发现并验证 $F_{n,m;2}(X) = {}_3F_1(-n, -n, m+1; 1; 1/X)$ 同时满足：
  - 沿 $n$ 方向：**2 阶**整全递推（$n$ 的 **4 次**多项式系数，在 $m=1, X=2, n=0..22$ 过约束验证唯一）；
  - 沿 $m$ 方向：**2 阶**整全递推（$m$ 的 **1 次**线性系数，在 $n=3, X=2, m=0..24$ 过约束验证唯一）。
- **核心研究任务**：
  1. 用 Zeilberger 创造性套叠法（creative telescoping）推导全符号参数 $(n,m,X)$ 下的 $M_n(n,m,X), M_m(n,m,X)$ 转移矩阵（并将 $(F_{n,m;2}, F_{n,m;1})$ 非齐次伴随项并入秩 3 或秩 4 增广矩阵场）；
  2. 验证二维 CMF 零曲率相容条件 $M_n(n,m+1,X)M_m(n,m,X) = M_m(n+1,m,X)M_n(n,m,X)$；
  3. **建立“直线轨迹 vs. 曲线轨迹”桥接定理**：与 Kalisch et al. (2026, `arXiv:2610.13919`) 对比——证明任何定系数直线 CMF 轨迹 $\mathbf{s} + n\mathbf{t}$ 的特征方程自由度固定，只能产生代数衰减 $O(n^{-1/a}/\ln n)$ 或常数分子 $O(1/\ln n)$ 质量；而沿着**超线性曲线轨迹** $m(n) \sim \frac{n\ln n}{\ln\ln n}$ 演化，恰恰是打破代数衰减进入 $\frac{\ln\ln n}{\ln n}$ 区的代数动力学本质！

### WP2.3：Euler–Lehmer 常数 $\gamma(a,q)$ 与有理点 Digamma 值 $-\psi(a/q)$ 族
- **出发点**：Probe 4C 对 $a/q \in \{1/2, 1/3, 1/4, 2/3\}$ 的实测表明，将核中 $\Gamma(t+m+1)$ 替换为 $\Gamma(t+m+a/q)$ 可保持完全相同的正二重积分结构与 $-\ln|B/F_2|/n \approx \ln(8e\beta)$ 收敛率。
- **核心研究任务**：
  1. 证明所有 $-\psi(a/q) = \gamma + \ln q + \sum_{j=1}^{q-1} \cdots$ 及 Euler–Lehmer 常数 $\gamma(a,q) := \lim_{x\to\infty}(\sum_{\substack{k\le x \\ k\equiv a(q)}}\frac{1}{k} - \frac{\ln x}{q})$ 的通用双积分恒等式；
  2. 引入等差数列最小公倍数 $d_{q,a}(m) := \mathrm{lcm}\{qj+a : 0 \le j < m\}$，利用 Dirichlet 素数定理 $\ln d_{q,a}(m) = \frac{q}{\varphi(q)}m(1+o(1))$，优化 $m \sim \frac{\varphi(q)}{q}\frac{n\ln n}{\ln\ln n}$ 与光滑数近似 $\ln m$，对所有有理数 $a/q \in (0,1)$ 证明 $r_{a/q}(n) = \frac{\ln\ln n}{\ln n}(1+o(1))$，全面刷新 Hessami Pilehrood & Hessami Pilehrood (2011) 关于 $-\psi(a/q)$ 的 $O(n^{-1/3}/\ln n)$ 纪录；
  3. **专项组合实验**：在 $q=2$ ($-\psi(1/2) = \gamma + 2\ln 2$) 与 $q=3,4$ 之间测试整数线性组合能否利用 $2\ln 2$ 与 $\ln m$ ($m=2^k$) 的同底关系简化有理逼近项，或消除 $\pi\cot(\pi a/q)$ 代数部分以获得更紧清分因子。

### Gate II（Stage II 验收与证伪门控）
- **[完成标准]**：$d \ge 3$ 清分定理、$d \ge 4$ 反转阈值定理、二维 CMF 零曲率恒等式与 $\gamma(a,q)$ 定理均完成严格解析证明并获 500–1000 位数值验证；整理成 Paper 2 投稿（目标期刊：*Trans. Amer. Math. Soc.* 或 *J. Number Theory* / *Ramanujan J.*）。
- **[止损原则]**：若变维 $d(n)\to\infty$ 测试无法达到 Nesterenko 判据所需的增长比率（极大概率如此），则严格将其写为解释维数-分母权衡的定量障碍推论，绝不强行构造含糊推论。

---

## Stage III (Phase 3)：广义 Barnes / Meijer-$G$ / CMF 架构的 $n\ln n$ 障碍守恒律（Paper 3）

- **目标定位**：从“构造越来越巧的逼近”上升到“**证明这一整类构造方法为何必然受阻**”的结构性元定理（No-Go / Conservation Theorem），为领域划定清晰的方法论边界。

### WP3.1：欧拉–麦克劳林尾项 $\Delta_m$ 结构分解定理（基于 Probe 1C）
- **实证基石**：Probe 1C 证实将 $H_{m+k}$ 拆为 $H_m + \sum_{j=1}^k \frac{1}{m+j}$ 后，得到正交分解
  $$B_{n,m} = \widetilde{F}_{n,m;1} + F_{n,m;2}\,\Delta_m, \qquad \Delta_m := H_m - \ln m - \gamma = O\!\left(\frac{1}{m}\right),$$
  其中**$m^n d_n \widetilde{F}_{n,m;1} \in \mathbb{Z}$ 完全不含 $d_m$**！
- **待证元定理（Moving-Target vs. Fixed-Target Dichotomy）**：
  - 当 $m = n^\theta$ ($\theta > 1$) 时，$(P_n, Q_n)$ 对移动目标 $\Delta_m$ 的相对逼近质量满足 $r(\Delta_m; n) \to 1 - \frac{1}{\theta}$（随 $\theta \to \infty$ 可任意逼近 $1$，甚至越过 $1$ 若以 $n\ln n$ 为基准）；
  - 然而 $\Delta_m$ 与固定常数 $\gamma$ 之间隔着一个具有**不可压缩算术复杂性**的有理数 $H_m$（其分母在无巨大素因子消去时就是 $d_m = e^{m(1+o(1))}$）。一旦把 $H_m$ 并入分子以暴露 $\gamma$，分母被迫吃下 $e^m$ 代价，迫使 $m$ 跌回 $o(n\ln n)$，从而将逼近质量压缩回 $O(\frac{\ln\ln n}{\ln n})$。

### WP3.2：Mellin–Barnes / Meijer-$G$ “衰减–清分”守恒不等式
- 对广义 Mellin–Barnes / Meijer-$G$ 核
  $$\mathcal{K}_n(t) = C_n \frac{\prod_{i=1}^A \Gamma(t+\alpha_i) \prod_{j=1}^B \Gamma(\beta_j - t)}{\prod_{k=1}^C \Gamma(t+\gamma_k) \prod_{\ell=1}^D \Gamma(\delta_\ell - t)} X_n^{-t}$$
  （满足极点阶数仅产生直到 $H^{(r)}$ 的多调和数、且通过单参数或曲轨生成 $\gamma$ 的线性型），建立统一渐近估计：
  1. **右半平面收敛与误差衰减来源守恒**：积分 $\mathcal{J}_n$ 的衰减 $\exp(-E_n)$ 必然来自（i）$X_n \to \infty$ 的指数压制，或（ii）净阶乘衰减 $\Gamma(\cdot)/\Gamma(\cdot)$ 导致的鞍点偏移；
  2. **算术清分下界**：任何保留 $\Gamma(t+m+1)$ 以消去 $k!$ 并推高 $m \sim n\ln n/\ln\ln n$ 的方案，必因留数含 $H_{m+k}$ 而支付 $\ln d_m \sim m$；任何保留 $n!$ 压制的方案必支付 $\ln(n!) \sim n\ln n$；
  3. **定量上界目标**：证明在不发生指数级非平凡公因子消去（$\limsup_{n\to\infty}\frac{\ln\gcd(P_n,Q_n)}{\ln Q_n} < 1$）的假设下，一切有限极点重数的标准 Meijer-$G$ / 曲轨 CMF 构造对 $\gamma$ 的质量指数必满足 $r(n) \le O\!\left(\frac{\ln\ln n}{\ln n}\right)$（或争取定出精确常数上界）。

### WP3.3：大规模 $p$-adic 赋值与 GCD 约化诊断实验
- 将 Phase 1 的 $n \le 18$ 审计（$\ln\gcd/\ln Q \in [0.035, 0.219]$）利用模素数 $p$ 算术与 CRT 重构扩展至 $n \le 80$，系统扫描：
  - $B_{n,m}$（含最优记录参数 $m=2^k$ 与 $m=2^a 3^b$）、$B_{n,m}(a/q)$、$B_{n,m}^{(d)}$（$d=3,4$）、以及 Kalisch et al. (2026) 多条代表性 CMF 轨迹；
  - 对每个素数 $p \le 2m$ 绘制 $p$-adic 赋值超额谱 $\Delta v_p(n) := v_p(\gcd(P_n, Q_n)) / v_p(S_n)$，严格检验是否存在隐藏在较大 $n$ 区的结构性消去因子（例如类似 $\zeta(3)$ 中的 $d_n^3$ 约化或良平衡级数中的特殊阶乘消去）。

### Gate III（Stage III 决策分叉门控）
- **[分支 A — 常规闭环（预期高概率）]**：若所有扫描族均满足 $\Delta v_p$ 无系统性 $1-o(1)$ 超额约化，则完成 Paper 3《*A Structural $n\ln n$ Clearing Barrier for Barnes and CMF Rational Approximations to Euler's Constant*》（投递 *J. Number Theory* / *Forum Math. Sigma* 或 *Int. Math. Res. Not.*），并果断切换至 Stage IV 跳出 Barnes 架构。
- **[分支 B — 异常突破升级（低概率高回报触发器）]**：一旦在某新参数族（例如特定 $a/q$ 组合或高阶 $d$ 交错和）中观测到随 $n$ 增长的 $\frac{\ln\gcd(P_n,Q_n)}{\ln Q_n} \to c > 0.5$，立即暂停常规障碍写作，**最高优先级升级**至对偶模素数结构与 Sondow/Zudilin 式素因子提取定理攻关！

---

## Stage IV (Phase 4)：突破 Barnes 障碍的非传统前沿探索（Paper 4）

> **战略原则**：既然 Stage III 将证明传统单/多维 Barnes 核无法给出 $r > 1$，Stage IV 的唯一使命是在**本质不同的算术–分析机制**中寻找突破口，同时确保高风险探索配对高确定性成果，避免研究陷入“全或无”僵局。

### Track IV-A（高确定性前沿）：$(\gamma, \delta)$ 联合有效无理性与超越性测度
- **数学基础**：由 Siegel–Shidlovskii 定理及 Rivoal (2012)、Fischler–Rivoal (2024) 的最新 $E$-函数 / Laplace–Borel 理论已知 $\gamma$ 与 $\delta$ 中**至少有一个是超越数**（进而至少一个无理）。然而现有证明偏重非构造性存在结论或粗略测度。
- **具体切口**：
  1. 联合调用与改进 Aptekarev–Rivoal–Kalisch 型的同步 $\gamma/\delta$ Padé-II 逼近族及我们 Theorem 5/6 的双积分恒等式，构造同时逼近 $(\gamma, \delta)$ 或 $(\gamma\delta^{-1}, \gamma+\delta)$ 的显式全有理矩阵逼近序列；
  2. 利用 Fischler–Rivoal 有效消除引理（eliminating non-vanishing determinants via differential Galois / Picard–Vessiot 或 Wronskian 非零性检验），推导出**完全可计算（effective）的联合无理性测度下界**：例如给出显式可算常数 $C_{\mathrm{eff}}, \mu_{\mathrm{eff}}$，使对所有 $p_1, p_2 \in \mathbb{Z}, q \ge 2$ 成立
     $$\max\!\left(\left|\gamma - \frac{p_1}{q}\right|,\, \left|\delta - \frac{p_2}{q}\right|\right) > \frac{C_{\mathrm{eff}}}{q^{\mu_{\mathrm{eff}}}}$$
     以及相应的有效联合代数无关度/超越测度下界（不依赖任何未证猜想，完全无条件！）。
- **风险与产出评估**：风险低、学术价值极高（即使 $\gamma \notin \mathbb{Q}$ 仍未解决，有效联合测度本身即是数论顶刊级无条件结果）。

### Track IV-B（高风险/高回报突破搜索）：非 Barnes 的 $p$-adic 约化机制
- **核心思路**：Apéry 对 $\zeta(3)$ 与 Rhin–Viola、Zudilin 对 $\zeta(2), \zeta(3)$ 及奇 $\zeta$ 值之所以能突破 $d_n^3$ 分母惩罚，靠的不是降低积分误差，而是发现逼近系数具有**巨大的额外整公因子 $\Phi_n = \prod_{p} p^{\nu_p}$**（来自置换群对多重积分对称性的支配，或良平衡超几何级数在整数点的 $p$-adic 零点重合）。
- **两条具体搜索路线**：
  1. **Sondow 型反对称多重积分与 Rhin–Viola 群作用**：考察 Sondow (2003/2005) 关于 $\gamma$ 的多重对数积分
     $$I_n = \int_{[0,1]^k} \frac{-\ln(x_1\cdots x_k)}{1 - x_1\cdots x_k} R_n(x_1,\dots,x_k)\,\mathrm{d}x_1\cdots \mathrm{d}x_k,$$
     其中由于积分核中 $1/(1-x_1\cdots x_k)$ 的存在，$x_i \mapsto 1-x_i$ 等双有理变换群的轨道结构与 $\zeta(k)$ 完全不同。系统构造并测试带对称化因子的有理函数核 $R_n$（特别是包含 $\prod (x_i - x_j)$ 的反对称 Vandermonde 核，以强制消去对角高阶极点产生的部分调和分母 $d_n$！）。
  2. **良平衡（Well-Poised）超几何级数的合流极限（Confluent Limits）**：研究 Zudilin 7-parameter 良平衡 ${}_7F_6$ 家族在参数趋于无穷合流成 $\gamma$ 线性型时，$p$-adic $\Phi_n$ 约化因子是否能以退化形式部分幸存。
- **硬性证伪门控（6 周快速止损）**：
  - 在 $n \le 30$ 精确有理计算与模素数扫描中，计算净缩减后分母对数 $\ln \widetilde{Q}_n = \ln Q_n - \ln \Phi_n$；
  - 若所有候选对称核/合流族均满足 $\ln\Phi_n / \ln Q_n < 0.35$ 且比值不随 $n$ 单调逼近 $1$，**果断止损**，将精确定量反例归入 Paper 3/4 障碍研究，绝不陷入无效参数猜谜。

### Track IV-C（横向拓展）：Stieltjes 常数 $\gamma_1, \gamma_2, \dots$ 与 Hurwitz $\zeta$ 函数 Laurent 系数
- **数学动机**：$\zeta(s) = \frac{1}{s-1} + \sum_{k=0}^\infty \frac{(-1)^k}{k!}\gamma_k (s-1)^k$（$\gamma_0 = \gamma$）。目前对于更高阶 Stieltjes 常数 $\gamma_1, \gamma_2, \dots$ 甚至连系统性的超代数速度有理/同时逼近家族都极度匮乏。
- **切口**：在 WP2.1 的 $B_{n,m}^{(d)}$ 基础上，把 $\Gamma(t+m+1)$ 的留数展开与带 $(\ln t)^k$ 权的改进型 Mellin–Barnes 积分结合，探索剥离 $\zeta(2),\zeta(3)$ 项而直接生成含 $(\gamma, \gamma_1, \dots, \gamma_k)$ 或单个 $\gamma_1$ 的多维正积分逼近，测试其是否同样达到 $\frac{\ln\ln n}{\ln n}$ 质量阶。

---

## Stage V（贯穿 Stages I–IV）：Lean 4 + Mathlib 形式化与开源审慎核查生态

- **战略定位**：不仅把 Lean 4 当成“做完数学后补的装饰”，而是把本项目建设成特殊常数丢番图逼近领域**可机检、零隐含公理、防 AI 幻觉证明**的基准标杆。

### WP5.1：分阶段 Lean 4 + Mathlib 工程升级路线
1. **Tier 1（随 Stage I 完成）**：升级为带 `Mathlib` 的标准 `lake` 项目（保留零依赖核心版 `EulerApproximantsCore.lean` 以便极速编译）；形式化有限调和和的 $\mathbb{Q}\to\mathbb{Z}$ 整性定理，以及 Theorem 4 的无理数无关代数最优化等式。
2. **Tier 2（随 Stage II 完成）**：形式化 Probe 1C（无 $d_m$ 的 $\widetilde{F}_{n,m;1}$ 清分）、Probe 2C（无 $(d-1)!$ 的 $m^n d_m^{d-1}$ 高阶极点清分）、Euler–Lehmer 等差清分引理 $d_{q,a}(m)$，以及二维 CMF 转移矩阵零曲率恒等式。
3. **Tier 3（随 Stage III–IV 推进）**：形式化高维/非 Barnes 逼近的有限 $n$ **严格区间算术证书（Verified Interval Arithmetic Certificates）**，在 Lean 4 内机检出严格不等式 $|P_n/Q_n - \gamma| < \varepsilon_n$ 与下界 $Q_n > 10^{N}$。

### WP5.2：预印本审慎核查基准库（`gamma-approx-bench`）
- 针对文献调研中指出的高发问题（例如声称证明 $\gamma \notin \mathbb{Q}$ 的未评议预印本或未经审计的 AI 形式化证明），开源发布标准验证套件：
  - **形式化审计器**：自动检查外部 Lean/Coq 代码是否使用了自定义 `axiom`、隐蔽 `sorry`、或者桥接公理（把待证渐近下界当作前提输入）；
  - **数值/算术体检器**：输入任意宣称逼近 $\gamma$ 的有理序列算法，自动运行高精度 `mpmath` 校验、精确 `Fraction` 分母检验、GCD 约化比例审计与真实质量 $r(n)$ 拟合曲线生成。

---

## 6. 全周期里程碑、论文产出矩阵与风险管理

### 6.1 论文与成果规划矩阵

| 论文/产物 | 核心内容 | 直接前置依赖 | 目标发表渠道 | 确定性评级 | 预计周期 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Paper 1** | 纠正 WvA §5、Theorem 2 相变、Theorem 3 双尺度、Theorem 4 闭式、Theorem 5 正双积分纪录、Theorem 6 障碍 + Lean 4 | Phase 1 成果 + Stage I (WP1.1–1.4) | arXiv 首发 $\to$ *Math. Comp.* / *Acta Arith.* / *Comb. Number Theory* | **极高（>95%）** | 4–6 周 |
| **Paper 2** | $d \ge 3$ 同时 Bell/Zeta 逼近（含 $d\ge 4$ 反转与无 $(d-1)!$ 清分）、${}_3F_1$ 二维曲轨 CMF 理论、Euler–Lehmer $\gamma(a,q)$ 统一纪录 | Stage I + Stage II (WP2.1–2.3) | *Trans. AMS* / *J. Number Theory* / *Ramanujan J.* | **高（85–90%）** | 8–12 周 |
| **Paper 3** | $\Delta_m$ 尾项二分法、广义 Meijer-$G$/CMF “衰减–清分”守恒律（No-Go 定理）与系统性 $n\le 80$ $p$-adic GCD 诊断 | Stage II + Stage III (WP3.1–3.3) | *J. Number Theory* / *IMRN* / *Forum Math. Sigma* | **高（80–85%）** | 8–10 周 |
| **Paper 4** | $(\gamma,\delta)$ 无条件有效联合测度（Track IV-A）+ Stieltjes 常数与非 Barnes 搜索（Tracks IV-B/C） | Stage III + Stage IV | *Acta Arith.* / *Bull. LMS* / *Math. Ann.*（若 Track IV-B 获重大突破） | **IV-A 高（80%）/ IV-B 探索性（<20%）** | 12–16 周 |
| **Open Suite** | Lean 4 + Mathlib 库 + `gamma-approx-bench` 预印本自动审查工具 | Stage V（贯穿全周期） | GitHub / Zenodo / Mathlib PR | **极高（95%）** | 持续交付 |

### 6.2 核心风险与止损对策矩阵

| 风险类型 | 具体触发场景 | 影响等级 | 预设缓解与止损方案 |
| :--- | :--- | :--- | :--- |
| **证明作用域失配** | Theorem 5 在极高 $\beta \gg n^2$ 下 $B_{n,m} > 0$ 的初等全证明过于冗长 | 高 | 立即将主定理正性限定在可证区间 $1 \le \beta \le c n^2$（已完全覆盖 $\beta \sim \ln n/\ln\ln n$ 纪录区），并把极大 $\beta$ 正性单列为后续命题 |
| **变维 $d(n)$ 误用陷阱** | $d(n)\to\infty$ 的线性型虽指数趋零但无法满足 Nesterenko 固定集线性无关判据 | 中 | 严格按数学纪律标注为“增长维空间中的小线性型”，直接转化为 Paper 3 维数–分母障碍素材 |
| **Track IV-B 零突破** | Sondow 反对称核与合流良平衡级数在 $n \le 30$ 均无超常素因子约化 | 中 | 严格执行 6 周证伪门控，将扫描数据写为负结果/障碍截面，资源全部聚焦高确定性的 Track IV-A 与 IV-C |
| **学术撞车（Scoop Risk）** | Kalisch / Wolfs–Van Assche / Rivoal 团队近期同步推进相关方向 | 中高 | 通过 Stage I 在 4–6 周内迅速完成 Paper 1 arXiv 首发，抢先确立 Theorem 1 勘误与 Theorem 5 双积分纪录的优先权 |

---

## 7. 立即启动清单（Sprint 1：Stage I 第一步可执行任务）

当决定立即进入执行时，建议按以下精准顺序启动 **Sprint 1**：
1. **立刻修复 [`paper/main.tex`](../paper/main.tex) 排版与文献**：修正 `Kalisch2026` 作者名、全量核验 BibTeX、清理全部 10 处 `Overfull \hbox` 与 23 处 `hyperref` 警告；
2. **攻克 Theorem 5 全范围正性与一致二维 Laplace 证明**：先从 Probe 1A 发现的 $B_{n,m}/F_{n,m;2} \sim C_n m^{-(n+1)}$ 出发，给出 $\mathcal{J}_{n,m} > \mathcal{I}_{n,m}$ 对全范围 $m \ge n \ge 1$ 的积分/Mellin 严格证明（或明确区间界定），并补写 Corollary（全序列 $m_n = 2^a 3^b$）；
3. **补全 Theorems 1–4 审稿级分析细节**：Theorem 1 全局最速下降 + 显式 Stokes 常数 + $p=2$ 5 阶递推验证；Theorems 2–3 一致大参数鞍点引理；Theorem 4 基于 $\log_2 3$ 连分数的有效逼近界；
4. **编写 `src/run_all.py` 与扩展 `lean/EulerApproximants.lean`**，确保全栈一键零报错复现，准备 arXiv 投稿。
