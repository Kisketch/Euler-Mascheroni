# Euler–Mascheroni 常数 ($\gamma$) 无理性与有理逼近：整合建议书与全流程研究计划书

> **文档定位**：本文件为本项目的**总控整合文档**，将专家战略建议、Phase 1 同行审稿级审计清单（A1–A8）、规划期 6 项可行性探针实证结果，以及 Phase 1.5 – Phase 5 五阶段完整长链研究路线图整合于一处，作为后续科研推进、论文写作与形式化验证的唯一主入口。  
> **科学诚实与数学纪律声明**：截至目前（2026 年 11 月），Euler–Mascheroni 常数 $\gamma = \lim_{n\to\infty}(H_n - \ln n)$ 与 Euler–Gompertz 常数 $\delta = e E_1(1)$ **各自的无理性、代数性与超越性仍然全部开放**（目前已知的最高无条件结果仅为 Shidlovskii / Rivoal 定理：$\gamma$ 与 $\delta$ 至少有一者超越）。本计划严格区分 **[已证]**（Phase 1 定理）、**[探针]**（数值/符号测试实证）与 **[待攻克]**（待严格证明的命题或前沿探索），绝不将数值精度、渐近改进或部分障碍突破混同为 $\gamma \notin \mathbb{Q}$ 的证明。

---

## 第一部分：执行摘要与专家核心建议

### 1.1 总体判断与战略定位
Phase 1 已经完成了极其扎实的第一步工作（见 [`paper/main.pdf`](../paper/main.pdf) 17 页完整手稿、[`lean/EulerApproximants.lean`](../lean/EulerApproximants.lean) 无外部依赖 Core Lean 4 证明及 5 组 1140–1600 位 `mpmath` / `SymPy` 实验）：
- 在学术纠错上，严格反驳了 Wolfs–Van Assche (2025, §5) 关于固定迭代次数 $p \ge 2$ 可消除 $1-\cos\frac{2\pi}{p+3}$ 衰减因子的声称（Theorem 1）；
- 在构造纪录上，通过正二重积分分解 $B_{n,m} = F_{n,m;1} - F_{n,m;2}(\gamma+\ln m) = \mathcal{J}_{n,m} - \mathcal{I}_{n,m} > 0$（Theorem 5），将 $\gamma$ 的已知最佳渐近有理逼近质量从代数衰减 $O(n^{-1/a}/\ln n)$ 推进到 $r(n) = \frac{\ln\ln n}{\ln n}(1+o(1))$；
- 在边界认识上，通过 Theorem 6 量化揭示了该谱系停留在 $r(n)\to 0 < 1$ 的根源在于 $n\ln n$ 清分壁垒。

**专家核心判断**：当前**最切忌盲目继续在双极点 Barnes 积分上微调参数**。真正高价值、逻辑自洽且能持续产出顶刊论文的战略路径是“**先加固抢占首发权 $\to$ 横向升维统合 $\to$ 定理级封顶障碍 $\to$ 跳出旧架构实质突围**”的五阶段长链：
1. **先发制人**：用 4–6 周先修复 Paper 1 的 8 项审稿硬缺口并火速发上 arXiv (`math.NT`)，锁定对 Wolfs–Van Assche (2025) 勘误与 Theorem 5 双对数纪录的学术优先权（避免被 Kalisch / WvA / Rivoal 团队撞车）；
2. **升维展开**：把二维正双积分升维到 $d \ge 3$ 同时 Bell/Zeta 家族、与 Kalisch et al. (2026) 连通的 ${}_3F_1$ 二维曲轨 CMF，以及 Euler–Lehmer 常数 $\gamma(a,q)$，形成理论厚度极高的 Paper 2；
3. **封顶定界**：在 Stage III 证明“广义 Meijer-$G$ / CMF 架构的衰减–清分守恒律（No-Go 定理）”，从根本上解释为何整个 Barnes 谱系止步于 $r(n)\to 0$，形成 Paper 3；
4. **分轨突围**：在 Stage IV 用高确定性的“$(\gamma,\delta)$ 无条件有效联合无理/超越测度（Track IV-A）”保底产出，同时对 Sondow 反对称多重积分 / Zudilin 良平衡合流级数设 **6 周快速证伪止损线**，精准搜寻真正的非 Barnes $p$-adic 素因子约化机制。

### 1.2 三条立即可选启动路径对比与推荐

| 启动方案 | 切入点 | 优点 | 潜在风险 | 专家推荐度 |
| :--- | :--- | :--- | :--- | :--- |
| **路径 A（强烈推荐）** | **Stage I / Sprint 1**：先修 `Kalisch2026` 引用、LaTeX 溢出与 Theorem 5 全范围正性，立即投 arXiv 与 *Math. Comp.* | 4–6 周即形成可发表级硬成果；彻底封堵审稿退稿风险；为后续 3 篇论文确立引用基准与优先权 | 需先克制直接开新分支的冲动，集中精力完成“最后一公里”严格化 | **★★★★★（首选）** |
| **路径 B** | **直接切入 Stage II**：先推 $d\ge 3$ 家族与 ${}_3F_1$ 二维 CMF 零曲率系统 | 直观延续近期 Probe 2B/4A 发现的新现象，研究兴奋感强 | 若 Paper 1 尚未定稿发表，地基定理（尤其 Theorem 5 正性作用域）未闭环，易导致两篇稿件同时拖延 | **★★★☆☆** |
| **路径 C（可与 A 并行）** | **优先推进 Stage V**：先完善 Lean 4 + Mathlib 有限和清分与 `gamma-approx-bench` 工具链 | 工程复用性强，可直接服务于 Paper 1 附录与社区预印本核查 | 纯形式化工程单独产出顶刊数学论文周期偏长，宜作为 Stage I/II 的并行支撑层 | **★★★★☆（建议与路径 A 同步轻量启动）** |

---

## 第二部分：Phase 1 成果同行审稿级审计清单（A1–A8）

对照 [`paper/main.tex`](../paper/main.tex)（658 行）、[`paper/main.log`](../paper/main.log)、[`lean/EulerApproximants.lean`](../lean/EulerApproximants.lean)（368 行）及 5 组脚本，正式投稿前必须逐项清零以下 **8 项问题**（详情归档于 [`PHASE1_AUDIT.md`](PHASE1_AUDIT.md)）：

| 编号 | 类别 | 精确位置 | 严重程度 | 问题实质与精确修复动作 |
| :--- | :--- | :--- | :--- | :--- |
| **A1** | **参考文献硬伤** | [`paper/main.tex:642`](../paper/main.tex#L642) (`\bibitem{Kalisch2026}`) | **高（Critical）** | 原文误写 4 位作者名首字母为 `O.~Kalisch, T.~Monderer, R.~Leibtag, N.~Weinbaum, G.~Shalyt, and I.~Kaminer`；对照 `arXiv:2610.13919v1` 实为 **Rotem Kalisch, Tali Monderer, Elyasheev Leibtag, Shachar Weinbaum, Michael Shalyt, Ido Kaminer**（`R.`, `E.`, `S.`, `M.`）。需修正并逐篇全量核验其余 9 篇 BibTeX，补齐 Sondow、Fischler–Rivoal (2024) 等关键文献。 |
| **A2** | **Theorem 1 解析完备性** | [`paper/main.tex:296-332`](../paper/main.tex#L296-L332) | **中高** | 补充切片平面上全局最速下降形变路径 $\Gamma_{\pm}$ 的严格存在性引理（全局验证 $\operatorname{Re}\varphi_n^{\pm}(s) < \operatorname{Re}\varphi_n^{\pm}(\omega_{\pm 1})$ 并排除 $\omega_{\pm 2},\dots$）；写出预因子 $C_1(x,p), C_2(x,p)$ 与相位 $\Phi_n(x,p)$ 的显式表达式；新增 $p=2$ 的 5 阶递推 + Birkhoff–Trjitzinsky 独立证明，直面呼应 WvA (2025) Prop. 2.8。 |
| **A3** | **Theorems 2–3 一致鞍点理论** | [`paper/main.tex:362-429`](../paper/main.tex#L362-L429) | **中高** | 针对 $p(n)\to\infty$ 且 $m(n)/n\to\infty$ 同步趋无穷情形，建立**一致鞍点估计引理**（显式验证高斯宽度/虚位移比 $\sigma_z / |\operatorname{Im}(z_{\pm 1})| \sim \sqrt{p/n} \to 0$ 与三阶余项 $n|W'''|\sigma_z^3 \sim (np)^{-1/2}\to 0$）；补充 $\alpha_c = 1/\ln 2$ 临界双标度窗口分析。 |
| **A4** | **Theorem 4 有效逼近界** | [`paper/main.tex:487-494`](../paper/main.tex#L487-L494) | **中** | 用 $\theta = \log_2 3$ 连分数渐近分数替代定性“稠密性”表述，给出显式有效构造：$|\ln(2^{a_n}3^{b_n}/(c^* n))| \le C/\ln n$ 且 $|a_n|, |b_n| = O(\ln n)$。 |
| **A5** | **Theorem 5 无条件正性与全序列** | [`paper/main.tex:196, 498-566`](../paper/main.tex#L196) | **高（Critical）** | Eq. (196) 声称对**一切** $m\ge n\ge 1$ 有 $B_{n,m}>0$，但 §5.2 仅证明了 $\beta=o(n^2)$ 渐近区！因 Probe 1A 提示 $\beta \gg n^2$ 时 $B_{n,m}/F_{n,m;2} \asymp C_n m^{-(n+1)}$ 且被积函数对数差会变号，须用 Mellin/积分核级数展开补全全域正性证明（或谨慎限定主定理区间 $1\le\beta\le c n^2$ 并将极端 $\beta$ 单列命题）；另须补写同步 $\beta(n)$ 的一致二维 Laplace 余项、解释 Table 3 在 $n=120,\beta=1024$ 的 `0.18` 偏差（源自 $n/\sqrt{\beta}=3.75$ 下 $\mathcal{I}/\mathcal{J}\approx 0.17$），并把 $m_n=2^a 3^b$ 全序列升级为正式 Corollary。 |
| **A6** | **Lean 4 形式化深化** | [`lean/EulerApproximants.lean:325-362`](../lean/EulerApproximants.lean#L325-L362) | **中** | 从当前的素数幂整除引理（`universal_clearing_Bnm`, `universal_clearing_Gnmp`）进一步推广到有理有限和乘 $S_{n,m,M}$ 确属 $\mathbb{Z}$ 的完整定理，并形式化 Theorem 4 纯代数极值恒等式。 |
| **A7** | **LaTeX 溢出与书签警告清零** | [`paper/main.log`](../paper/main.log) | **低中（投稿必改）** | 修复日志中全部 **10 处 `Overfull \hbox`**（`L193: 19.9pt`, `L235-250: 1.4pt`, `L273-274: 11.5pt`, `L392-394: 3.4pt`, `L486: 66.0pt`, `L498: 14.4pt`, `L553-555: 103.5pt`, `L620-621: 20.4pt`, `L621-622: 32.5pt & 12.6pt`）及 **23 处 `hyperref` Unicode 警告**（使用 `multline`/`align`、`\allowbreak` 与 `\texorpdfstring`）。 |
| **A8** | **表格注释与 CI 一键回归** | [`paper/main.tex:244`](../paper/main.tex#L244), [`README.md`](../README.md) | **低** | 清除 Table 1 首列因渐近公式套用有限尺度导致的 `1.369*` 易误解项（改用精确鞍点/有限尺度值），并新增全自动校验脚本 `src/run_all.py`。 |

---

## 第三部分：规划期 6 项可行性探针实证台账

在起草本计划前，我们直接运行了 6 组高精度数值与符号探针（`mpmath` 50–120 位、`fractions.Fraction` 与 `SymPy`），用真实现象校准后续研究方向：

| 探针编号 | 验证对象 | 精确观测数据（Observed Output） | 对计划书的直接导向意义 |
| :--- | :--- | :--- | :--- |
| **Probe 1A** | $B_{n,m} > 0$ 在极端大 $\beta \gg n^2$ 区的行为 | $n=1,2,3,4$ 直至 $m=10000$ 全部满足 $B_{n,m}>0$；$(B_{n,m}/F_{n,m;2})\,m^{n+1}$ 稳定趋于 $0.16665417$, $0.069434399$, $0.037491376$, $0.024991902$（数值提示常数 $\approx \frac{1}{6}, \frac{5}{72}, \frac{3}{80}, \frac{1}{40}$） | **[探针]** 确认无条件正性极可能全面成立，同时指明大 $\beta \gg n^2$ 衰减阶为 $m^{-(n+1)}$，引导 WP1.2 采用非逐点积分证明 |
| **Probe 1C** | $H_{m+k} = H_m + (H_{m+k}-H_m)$ 尾项正交分解 | 精确 `Fraction` 验证 $m^n d_n \widetilde{F}_{n,m;1} \in \mathbb{Z}$ 对测试 $(n,m)$ 全部成立（**无须 $d_m$**） | **[探针]** 直接催生 Stage III 的结构二分法定理：逼近移动尾项 $\Delta_m$ 不需要 $d_m$，暴露固定常数 $\gamma$ 才被迫付出 $d_m = e^m$ 代价 |
| **Probe 2B-Exact & 鞍点扫描** | $d$ 重极点族 $B_{n,m}^{(d)}$（$d=2..6$ 留数 + $d\le 1000$ 鞍点） | $d=3,n=20,\beta=8$: $-\ln|B|/n = 6.50676$（理论 $\frac{3}{2}\ln(3e\beta)=6.26708$），$-\ln|B/c|/n = 7.98231$；$\mathcal{J}^{(d)}$ 对称鞍点方程为 $x^{-d} = 1 + \frac{1}{\beta(1-x)}$；**$d \ge 4$ 出现主导积分反转**（如 $d=4,\beta=16$ 时 $\phi_J-\phi_I = -0.16448<0$，$d=4,n=20$ 在 $\beta=8$ 与 $32$ 间变号）；当 $d=100,\beta=1$ 时 $-\ln|\text{err}|/n \approx 431.41$ vs $(d-1)\beta+\phi_c \approx 168.42$ | **[探针]** 确立 Stage II WP2.1 固定 $d$ 同时逼近新纪录 $\frac{d}{2}\frac{\ln\ln n}{\ln n}$ 及 $d \ge 4$ 反转研究课题；同时警示变维 $d(n)$ 受基维数增长限制 |
| **Probe 2C** | $d \ge 3$ 高阶极点有理部分清分因子 | `Fraction` 检验 $d=2,3,4$ 全部证明 $m^n d_m^{d-1}$ **无需额外乘 $(d-1)!$** 即令有理部分整除（`denom = 1`） | **[探针]** 发现高阶清分节流机制：$(m+k+\varepsilon)_k$ 中超 $m$ 因子全在分子不产生极点 |
| **Probe 4A** | $F_{n,m;2}(X) = {}_3F_1(-n,-n,m+1;1;1/X)$ 双方向递推 | `SymPy` 过约束求核（$n=0..22, m=0..24$）：沿 $n$ 方向精确为**2 阶（4 次多项式系数）**；沿 $m$ 方向精确为**2 阶（1 次线性系数）** | **[探针]** 直接打通 Theorem 5 与 Kalisch et al. (2026) CMF 框架，奠定 WP2.2“二维曲轨 CMF”基础 |
| **Probe 4C** | 有理偏移 $\Gamma(t+m+a/q)$ 推广至 $-\psi(a/q)$ / $\gamma(a,q)$ | $a/q \in \{1/2, 1/3, 1/4, 2/3\}$ 在 $n=20, m=160$ ($\beta=8$) 全部满足 $B>0$，且 $-\ln|B/F_2|/n \in [5.1259, 5.1353]$，精准匹配 $\ln(8e\beta)=5.1589$ | **[探针]** 确认 WP2.3 可为全部 Euler–Lehmer 常数 $\gamma(a,q)$ 建立统一 $\frac{\ln\ln n}{\ln n}$ 新纪录 |

---

## 第四部分：五阶段完整长链研究计划书（Stages I–V）

### 4.1 全局因果逻辑链与决策门控图

```mermaid
flowchart TD
    S0["Phase 1 基线: Theorems 1-6 + Lean 4 Core + 1600位验证"] --> S1["Stage I (Phase 1.5): Paper 1 审稿级加固与首发"]
    S1 --> G1{"Gate I: Thm 5 正性 + 一致鞍点 + 零警告通过?"}
    G1 -- "否: 补齐分析细节" --> S1
    G1 -- "是: arXiv 首发 + 投 Math. Comp." --> S2["Stage II (Paper 2): d>=3 Bell/Zeta + 2D 曲轨 CMF + Euler-Lehmer"]

    S2 --> W21["WP2.1: B^(d)_{n,m} 同时逼近与 d>=4 反转"]
    S2 --> W22["WP2.2: 3F1 零曲率 2D CMF (连通 Kalisch 2026)"]
    S2 --> W23["WP2.3: Euler-Lehmer gamma(a,q) 与 digamma 记录"]

    W21 --> G2{"Gate II: d(n) 能否满足 Nesterenko 判据?"}
    G2 -- "大概率受阻于维数-分母权衡: 诚实归档" --> S3["Stage III (Paper 3): 广义 Barnes/CMF 障碍守恒律 No-Go 定理"]
    W22 --> S3
    W23 --> S3

    S3 --> W31["WP3.1: 尾项 Delta_m 二分法 (无 d_m vs 有 d_m)"]
    S3 --> W32["WP3.2: 广义 Meijer-G 右衰减-算术清分守恒不等式"]
    S3 --> W33["WP3.3: 系统性 p-adic / GCD 赋值扫描 (n<=80)"]

    W33 --> G3{"Gate III: 是否出现 ln(gcd)/ln(Q) -> c > 0.5 异常约化?"}
    G3 -- "是 (低概率高回报): 分支升级专项突破" --> S4B["Track IV-B 专项提取公因子"]
    G3 -- "否: 锁定 Barnes 架构极限 -> 强制换轨" --> S4["Stage IV (Paper 4): 跳出 Barnes 框架的三条轨道"]

    S4 --> S4A["Track IV-A: (gamma, delta) 无条件有效联合无理/超越测度 (保底高价值)"]
    S4 --> S4B["Track IV-B: 非 Barnes p-adic 搜索 (Rhin-Viola / Zudilin / Sondow, 6周止损)"]
    S4 --> S4C["Track IV-C: Stieltjes 常数 gamma_k 与 Hurwitz zeta 逼近"]

    S1 --> S5["Stage V (贯穿全周期): Lean 4 + Mathlib 完整形式化与 gamma-approx-bench"]
    S2 --> S5
    S3 --> S5
    S4 --> S5
```

### 4.2 各阶段工作包（WP）详细技术设计

#### Stage I (Phase 1.5)：Paper 1 审稿级加固、arXiv 首发与期刊投稿
- **WP1.1 文献与排版清零**：修正 `Kalisch2026` 作者名、全量校验 BibTeX、清理全部 10 处 `Overfull \hbox` 与 23 处 `hyperref` 警告。
- **WP1.2 解析证明全闭环**：补全 Theorem 1 全局最速下降 + 显式 Stokes 常数 + $p=2$ 5 阶递推 Birkhoff–Trjitzinsky 独立证明；补全 Theorems 2–3 一致大参数鞍点引理与 $\alpha_c$ 临界双标度律；补全 Theorem 4 连分数有效界；解决 Theorem 5 全范围正性（含 $\beta \gg n^2$ 或严格限定作用域）、一致二维 Laplace 余项及全序列 $m_n = 2^a 3^b$ Corollary。
- **WP1.3 Lean 4 与自动化**：扩充 Lean 4 有限和清分定理，构建 `src/run_all.py` 一键回归测试套并优化 Table 1 注记。
- **WP1.4 发表行动**：首发 `arXiv [math.NT]` 确立优先权；致函 Wolfs–Van Assche、Kalisch 等作者学术沟通；首选投递 ***Mathematics of Computation***（备选 *Acta Arithmetica*、*Comb. Number Theory*）。
- **Gate I**：`pdflatex` 零警告 + Lean 4 零 `sorry` + 全测试脚本 100% 通过 + 证明作用域无懈可击。

#### Stage II (Phase 2)：高维同时 Bell/Zeta 逼近、二维曲轨 CMF 与 Euler–Lehmer 统一理论（Paper 2）
- **WP2.1 高阶极点族 $B_{n,m}^{(d)}$（$d \ge 3$）**：
  - 证明不含 $(d-1)!$ 的严格清分定理：$m^n d_m^{d-1}$ 完全整除全部有理调和积系数；
  - 用 $d$ 维实 Laplace 与对称鞍点方程 $x^{-d} = 1 + \frac{1}{\beta(1-x)}$（$\mathcal{J}^{(d)}$）和 $x^d = 1 - \frac{x}{\beta(1-x)}$（$\mathcal{I}^{(d)}$），建立 $d \ge 4$ 主导积分反转阈值的完整渐近理论，并比较偶 $d$（全正系数）与奇 $d$（交错和）的消长机制；
  - 对固定 $d \ge 3$ 取 $m = 2^k \sim \frac{n\ln n}{(d-1)\ln\ln n}$，证明同时线性型逼近 $\{1, L, L^2+\zeta(2), \dots, Y_{d-1}\}$ 创下新纪录 $r^{(d)}(n) = \frac{d}{2}\frac{\ln\ln n}{\ln n}(1+o(1))$；
  - 严格评估变维 $d = d(n) \sim \alpha\ln n$ ($\alpha > \frac{1}{2\ln 2-1} \approx 2.5887$) 是否满足 Nesterenko/Fischler 线性无关判据；如不能绕过维数随 $n$ 增长引起的高度比恶化，诚实归档为障碍推论。
- **WP2.2 二维整全系统与“曲轨 CMF”统一理论**：
  - 利用 Zeilberger 创造性套叠法由 Probe 4A 的 2 阶递推构造全符号 $(n,m,X)$ 相容转移矩阵 $M_n, M_m$（含非齐次 $(F_{n,m;2}, F_{n,m;1})$ 增广块），验证零曲率方程 $M_n(n,m+1)M_m(n,m) = M_m(n+1,m)M_n(n,m)$；
  - 证明 **Curved-Trajectory CMF Theorem**：解释为何 Kalisch et al. (2026) 的定系数直线轨迹无法突破代数衰减或 $O(1/\ln n)$，而超线性曲线轨迹 $(n, m(n))$ ($m(n)\sim \frac{n\ln n}{\ln\ln n}$) 正是跃升至 $\frac{\ln\ln n}{\ln n}$ 区的代数动力学本质。
- **WP2.3 Euler–Lehmer 常数 $\gamma(a,q)$ 与 Digamma 值 $-\psi(a/q)$**：
  - 推广 $\Gamma(t+m+a/q)$ 双积分恒等式至所有有理点 $a/q \in (0,1)$；
  - 结合等差数列最小公倍数 $d_{q,a}(m) = \mathrm{lcm}\{qj+a : 0 \le j < m\}$ 与 Dirichlet 定理 $\ln d_{q,a}(m) \sim \frac{q}{\varphi(q)}m$，证明所有 $-\psi(a/q)$ 与 $\gamma(a,q)$ 统一达到 $r_{a/q}(n) = \frac{\ln\ln n}{\ln n}(1+o(1))$，并检验 $a/q = 1/2, 1/3, 1/4$ 线性组合的约化潜力。

#### Stage III (Phase 3)：广义 Barnes / Meijer-$G$ / CMF 架构的 $n\ln n$ 障碍守恒律（Paper 3）
- **WP3.1 欧拉–麦克劳林尾项 $\Delta_m$ 二分法定理**：由 Probe 1C 严格证明，逼近移动目标 $\Delta_m = H_m - \ln m - \gamma$ 在 $m=n^\theta$ 时质量 $r(\Delta_m; n) \to 1 - 1/\theta$（且无须 $d_m$），但只要从 $\Delta_m$ 中把固定常数 $\gamma$ 剥离出来，有理数 $H_m$ 不可避免地强制引入 $d_m = e^{m(1+o(1))}$。
- **WP3.2 广义 Mellin–Barnes / Meijer-$G$ “衰减–清分”守恒不等式（No-Go 定理）**：证明在无指数级 $p$-adic 公因子约化（$\limsup \frac{\ln\gcd(P_n,Q_n)}{\ln Q_n} < 1$）条件下，凡以 $X^{-t}$ 或 $1/\Gamma(t+1)$ 压制右半平面积分并靠 $\Gamma(t+m+1)$ 产生调和留数的标准 Barnes/曲轨 CMF 构造，必然受限于 $r(n) \le O(\frac{\ln\ln n}{\ln n})$。
- **WP3.3 系统性 $p$-adic / GCD 诊断（$n \le 80$）**：用模素数算术与 CRT 重构对 $B_{n,m}, B_{n,m}(a/q), B_{n,m}^{(d)}$ 及 Kalisch 轨迹绘制全素数谱 $\Delta v_p(n)$，触发 **Gate III** 分叉决策。

#### Stage IV (Phase 4)：突破 Barnes 障碍的非传统前沿探索（Paper 4）
- **Track IV-A（高确定性保底顶刊线）：$(\gamma, \delta)$ 联合有效无理与超越测度**
  - 结合 Siegel–Shidlovskii / Rivoal (2012) / Fischler–Rivoal (2024) 理论与本项目的同步逼近显式矩阵，攻克**完全无条件且常数可显式计算（effective）的 $(\gamma,\delta)$ 联合无理性测度下界与联合超越性测度下界**。
- **Track IV-B（高风险/高回报突围线，设 6 周止损线）：非 Barnes 的 $p$-adic 约化搜索**
  - **路线 1**：Sondow 型多重对数积分 $\int_{[0,1]^k} \frac{-\ln(x_1\cdots x_k)}{1-x_1\cdots x_k} R_n(x)\,\mathrm{d}x$ 引入 Rhin–Viola 置换群对称核与反对称 Vandermonde 因子；
  - **路线 2**：Zudilin 良平衡 ${}_7F_6$ 家族合流极限中残余 $\Phi_n$ 素因子的定量筛查；
  - **止损**：$n \le 30$ 测试若全部满足 $\ln\Phi_n/\ln Q_n < 0.35$，6 周即止损并转为反例文献。
- **Track IV-C（横向新领域线）：Stieltjes 常数 $\gamma_1, \gamma_2, \dots$**
  - 通过改进型带 $(\ln t)^k$ 权 Mellin–Barnes 积分及 $B_{n,m}^{(d)}$ 组合，探索首个面向高阶 Stieltjes 常数的超代数逼近家族。

#### Stage V（贯穿全周期）：Lean 4 + Mathlib 形式化与开源审慎核查生态
- **WP5.1 Lean 4 分层库**：(Tier 1) 有限和整性 + Thm 4 代数恒等式 $\to$ (Tier 2) 无 $d_m$/无 $(d-1)!$ 引理 + 2D CMF 零曲率 $\to$ (Tier 3) 经验证区间算术证书。
- **WP5.2 开源预印本核查基准（`gamma-approx-bench`）**：提供自动化检测外部声称证明 $\gamma\notin\mathbb{Q}$ 预印本或 AI 形式化代码的工具（自动排查自定义公理、`sorry`、GCD 幻觉与真实 $r(n)$ 拟合）。

---

## 第五部分：论文产出矩阵、风险对策与 Sprint 1 启动清单

### 5.1 论文与成果产出矩阵

| 论文/产物 | 核心数学贡献 | 前置依赖 | 目标期刊/平台 | 确定性 | 预计周期 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Paper 1** | 纠正 WvA §5、Thm 2 相变、Thm 3 双尺度、Thm 4 闭式、Thm 5 双积分纪录、Thm 6 障碍 + Lean 4 | Phase 1 + Stage I | arXiv $\to$ *Math. Comp.* / *Acta Arith.* / *Comb. Number Theory* | **>95%** | 4–6 周 |
| **Paper 2** | $d \ge 3$ Bell/Zeta 同时逼近（无 $(d-1)!$ 清分与 $d\ge 4$ 反转）、${}_3F_1$ 二维曲轨 CMF、$\gamma(a,q)$ 纪录 | Stage I + Stage II | *Trans. AMS* / *J. Number Theory* / *Ramanujan J.* | **85–90%** | 8–12 周 |
| **Paper 3** | $\Delta_m$ 尾项二分法、广义 Barnes/CMF 衰减–清分守恒律（No-Go 定理）与 $n \le 80$ $p$-adic 诊断 | Stage II + Stage III | *J. Number Theory* / *IMRN* / *Forum Math. Sigma* | **80–85%** | 8–10 周 |
| **Paper 4** | $(\gamma,\delta)$ 无条件有效联合测度（IV-A）+ Stieltjes 常数与非 Barnes 搜索（IV-B/C） | Stage III + Stage IV | *Acta Arith.* / *Bull. LMS* | **IV-A 80% / IV-B <20%** | 12–16 周 |
| **Open Suite** | Lean 4 + Mathlib 库与 `gamma-approx-bench` 自动核查工具 | Stage V（并行） | GitHub / Zenodo / Mathlib PR | **95%** | 持续交付 |

### 5.2 核心风险与止损对策

| 风险场景 | 触发条件 | 应对策略 |
| :--- | :--- | :--- |
| **Theorem 5 极端 $\beta$ 证明冗长** | $\beta \gg n^2$ 初等积分正性证明篇幅过大 | 先把主定理正性限定在可证区间 $1 \le \beta \le c n^2$（已含全部纪录区），极端 $\beta$ 单列成命题确保 Paper 1 按期投稿 |
| **变维 $d(n)$ 无法证无理性** | $d(n)\to\infty$ 不满足 Nesterenko 判据 | 严守数学纪律，定性为增长基空间上的小线性型并归入 Paper 3 维数–分母障碍理论 |
| **Track IV-B 零公因子约化** | 6 周内 $n \le 30$ 扫描均无 $\ln\Phi_n/\ln Q_n > 0.35$ | 严格止损，转向高确定性的 Track IV-A 有效联合测度与 IV-C Stieltjes 常数 |
| **学术撞车（Scoop Risk）** | 同行近期跟进 WvA §5 或双积分方向 | 优先执行 Sprint 1，4–6 周内完成 Paper 1 arXiv 首发确立优先权 |

### 5.3 Sprint 1 立即执行清单（Stage I 第一步）
1. **文献与排版**：修正 `paper/main.tex:642` `Kalisch2026` 作者名，核查全量 BibTeX，清零 10 处 `Overfull \hbox` 与 23 处 `hyperref` 警告；
2. **Theorem 5 闭环**：补全正性适用范围证明、一致二维 Laplace 余项与全序列 $m_n=2^a 3^b$ Corollary；
3. **Theorems 1–4 加固**：补全全局最速下降与 Stokes 常数、$p=2$ 5 阶递推验证、一致大参数鞍点引理与 $\log_2 3$ 有效逼近界；
4. **验证与工程**：优化 Table 1 注记，新增 `src/run_all.py` 一键脚本，扩充 `lean/EulerApproximants.lean` 至有限和整性，完成零警告编译与 arXiv 投递准备。

---

## 第六部分：工作区文件导航与一键复现指引

- **规划与审计文档目录（`docs/`）**：
  - 总控整合文档（本文）：[`docs/MASTER_RESEARCH_PLAN.md`](MASTER_RESEARCH_PLAN.md)
  - 第一阶段审计专报：[`docs/PHASE1_AUDIT.md`](PHASE1_AUDIT.md)
  - 五阶段完整技术路线图：[`docs/RESEARCH_ROADMAP.md`](RESEARCH_ROADMAP.md)
- **第一阶段核心研究资产**：
  - 论文源码与 PDF：[`paper/main.tex`](../paper/main.tex)、[`paper/main.pdf`](../paper/main.pdf)
  - Lean 4 形式化证明：[`lean/EulerApproximants.lean`](../lean/EulerApproximants.lean)
  - 数值与符号实验：[`src/exp1_wva_correction.py`](../src/exp1_wva_correction.py)–[`src/exp5_type2_gompertz_and_barriers.py`](../src/exp5_type2_gompertz_and_barriers.py)、[`src/make_figures.py`](../src/make_figures.py)
  - 图表与数据输出：[`figures/`](../figures/)、[`results/`](../results/)、[`README.md`](../README.md)
