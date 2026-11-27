# 第一阶段成果同行审稿级审计报告（Phase 1 Referee-Level Audit）

> **审计基准日期**：2026 年 11 月  
> **审计对象**：[`paper/main.tex`](../paper/main.tex)（658 行）、[`paper/main.pdf`](../paper/main.pdf)（17 页）、[`lean/EulerApproximants.lean`](../lean/EulerApproximants.lean)（368 行）、[`src/exp1_wva_correction.py`](../src/exp1_wva_correction.py)–[`src/exp5_type2_gompertz_and_barriers.py`](../src/exp5_type2_gompertz_and_barriers.py)、[`src/make_figures.py`](../src/make_figures.py)、[`results/`](../results/) 与 [`figures/`](../figures/)。  
> **总体结论**：Phase 1 的核心数学发现（反驳 Wolfs–Van Assche 2025 §5、Theorem 2 相变、Theorem 3 双尺度家族、Theorem 4 闭式代数最优值、Theorem 5 严格正二重积分构造创下 $r(n)=\frac{\ln\ln n}{\ln n}(1+o(1))$ 纪录、Theorem 6 $n\ln n$ 障碍审计与 Lean 4 整除核心）**数学骨架坚实且数值/符号/形式化证据一致**；但在正式投递 arXiv 与顶尖数论期刊（*Math. Comp.* / *Acta Arithmetica* / *Comb. Number Theory*）前，必须先闭环以下 **8 项审稿级硬缺口**。

---

## 审计总览矩阵

| 编号 | 类别 | 精确位置 | 严重程度 | 核心问题 | 修复难度 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A1** | 参考文献硬伤 | `paper/main.tex:642` (`\bibitem{Kalisch2026}`) | **高（Critical）** | Kalisch 等人多名作者名首字母写错 | 极低 |
| **A2** | Theorem 1 证明严谨性 | `paper/main.tex:296-332` | **中高** | 缺少全局最速下降拓扑证明、显式 Stokes 常数 $C_1, C_2$ 与 $p=2$ 的 5 阶递推独立验证 | 中 |
| **A3** | Theorems 2 & 3 一致性证明 | `paper/main.tex:362-429` | **中高** | $p(n)\to\infty$ 且 $m(n)/n\to\infty$ 同步趋无穷时缺少一致鞍点余项引理与 $\alpha_c$ 临界双标度分析 | 中 |
| **A4** | Theorem 4 有效丢番图界 | `paper/main.tex:487-494` | **中** | 用定性“稠密性”描述 $\mathbb{Z}\ln 2 + \mathbb{Z}\ln 3$ 逼近 $c^* n$，缺少基于 $\log_2 3$ 连分数的显式有效误差阶 | 低 |
| **A5** | Theorem 5 无条件正性与全序列 | `paper/main.tex:196, 498-566` | **高（Critical）** | Eq. (196) 声称对**一切** $m\ge n\ge 1$ 有 $B_{n,m}>0$，但 §5.2 仅证明 $\beta = o(n^2)$ 渐近区；且全序列 $m_n=2^a 3^b$ 仅在括号备注 | 中高 |
| **A6** | Lean 4 形式化深度 | `lean/EulerApproximants.lean:325-362` | **中** | 仅证明了素数幂整除引理（`universal_clearing_Bnm`, `Gnmp`），尚未将有限和 $\mathbb{Q}\to\mathbb{Z}$ 整性及 Theorem 4 代数恒等式形式化 | 中 |
| **A7** | LaTeX 排版与 PDF 书签 | `paper/main.log`（10 处 Overfull + 23 处超链接警告） | **低中（投稿必改）** | 存在 10 处行溢出（最高达 `103.5pt`）及 23 处 Unicode 数学符号进 PDF 书签警告 | 低 |
| **A8** | 表格注记与一键复现 CI | `paper/main.tex:230-253`, `README.md` | **低** | Table 1 首列存在渐近公式套有限尺度产生的 $1.369^*$ 易误解项；缺少单脚本全量回归入口 `run_all.py` | 低 |

---

## 逐项详细审计与修复方案

### A1. 参考文献作者核验错误（Critical）

- **现状**：[`paper/main.tex:641-642`](../paper/main.tex#L641-L642) 写作：
  ```tex
  \bibitem{Kalisch2026}
  O.~Kalisch, T.~Monderer, R.~Leibtag, N.~Weinbaum, G.~Shalyt, and I.~Kaminer, ...
  ```
- **独立核验结果**：对照 `arXiv:2610.13919v1` 原文 HTML，真实作者全名为：
  **Rotem Kalisch, Tali Monderer, Elyasheev Leibtag, Shachar Weinbaum, Michael Shalyt, Ido Kaminer**。
  即原 BibTeX 错写了 **4 位作者** 的名字首字母（`O.` $\to$ `R.`, `R.` $\to$ `E.`, `N.` $\to$ `S.`, `G.` $\to$ `M.`）。
- **修复要求**：
  1. 立即修正 `\bibitem{Kalisch2026}` 为 `R.~Kalisch, T.~Monderer, E.~Leibtag, S.~Weinbaum, M.~Shalyt, and I.~Kaminer`。
  2. 对 `\begin{thebibliography}` 全部 9 篇文献（`Aptekarev2009`, `BrentMcMillan1980`, `HP2011`, `HP2012`, `HP2013`, `Kalisch2026`, `Lagarias2013`, `Rivoal2009`, `Rivoal2012`, `WolfsVanAssche2025`）逐篇核验作者拼写、卷号、页码、年份与 arXiv 编号，并核实是否存在同领域漏引关键文献（如 Sondow 2003/2005, Fischler–Rivoal 2024, Zudilin 有关工作）。

---

### A2. Theorem 1（反驳 Wolfs–Van Assche 2025 §5）的解析闭环

- **位置**：[`paper/main.tex:92-129, 296-332`](../paper/main.tex#L296-L332)。
- **当前缺口**：
  1. 证明给出了局部鞍点展开 $\varphi_n^{\pm}(s_n^*(\omega_{\pm 1}))$ 与绕过 $[0,n]$ 的拓扑直觉，但审稿人会要求严格的**全局最速下降（global steepest-descent）存在性引理**：证明在切片平面 $\mathbb{C}\setminus((-\infty,0]\cup[1,\infty))$ 的上下半平面内，存在分段光滑形变路径 $\Gamma_{\pm}$ 与 $\Sigma$ 同伦且不穿过极点区间 $[0,n]$，满足沿着 $\Gamma_{\pm}$ 除鞍点 $\omega_{\pm 1}$ 外严格有 $\operatorname{Re}\varphi_n^{\pm}(s) < \operatorname{Re}\varphi_n^{\pm}(\omega_{\pm 1})$，同时显式排除次级鞍点 $\omega_{\pm 2}, \dots$（对 $a = p+3 \ge 5$）。
  2. Eq. (108) 与 Eq. (114) 中的预因子 $C_1(x,p)$、$C_2(x,p)$ 与实相位 $\Phi_n(x,p)$ 目前仅作存在性记号，未写出闭式代数表达式（而 `src/exp1_wva_correction.py` 已经算到 $|\Delta_{\mathrm{sad}}| \le 0.0047$，说明常数已完全可显式化）。
  3. Wolfs & Van Assche (2025) 原文 Proposition 2.8 在 $p=1$ 时是通过**递推关系 + Birkhoff–Trjitzinsky 渐近理论**分析根分布；若在 Theorem 1 中补充 $p=2$ 的 5 阶递推 + Birkhoff–Trjitzinsky 特征指数独立推导，将从“围道积分”与“差分方程”双轨彻底封死反驳余地。

---

### A3. Theorems 2 & 3 的一致大参数鞍点理论

- **位置**：[`paper/main.tex:131-158, 362-429`](../paper/main.tex#L362-L429)。
- **当前缺口**：
  1. 在 Theorem 2（$p = \lfloor \alpha \ln n\rfloor \to \infty$）与 Theorem 3（$m/n \sim \frac{\ln n}{(\ln\ln n)^2} \to \infty, p \sim \frac{\ln n}{\ln\ln n} \to \infty$）中，Stirling 展开与鞍点曲率均随 $n$ 同步变化，不能直接套用固定 $(p,m)$ 的经典 Laplace/Saddle 定理。需补充一条**一致鞍点估计引理（Uniform Saddle-Point Lemma）**：显式验证高斯宽度 $\sigma_z = (n|W''(z_0)|)^{-1/2} \sim (np)^{-1/2}$ 与虚部偏移 $|\operatorname{Im}(z_{\pm 1})| \sim \frac{2\pi}{p}$ 之比 $\sigma_z / |\operatorname{Im}(z_{\pm 1})| \sim \sqrt{p/n} \to 0$、三次项余项 $n|W'''(z_0)|\sigma_z^3 \sim (np)^{-1/2} \to 0$，以及 $O(p^{-2})$ 泰勒余项在 $\frac{n}{p^2} \to \infty$ 下的有效控制。
  2. Theorem 2 仅覆盖了亚临界区 $0 < \alpha < \alpha_c = 1/\ln 2$ 与超临界区 $\alpha > \alpha_c$，缺失临界窗口 $p = \frac{\ln n}{\ln 2} + \tau \sqrt{\ln n}$ 处的双标度（double-scaling）转变定理。

---

### A4. Theorem 4 的有效丢番图逼近界

- **位置**：[`paper/main.tex:487-494`](../paper/main.tex#L487-L494)。
- **当前缺口**：第 487 行写“$|\ln(X_n/(c^* n))| = o(1)$（which exists by density of $\mathbb{Z}\ln 2 + \mathbb{Z}\ln 3$ in $\mathbb{R}$, with $a_n, b_n = O(\ln n)$）”。审稿人会追问为什么能同时保证误差 $o(1)$ 且指数 $|a_n|, |b_n| = O(\ln n)$ 甚至不依赖高维 Baker 定理。
- **修复方案**：用 $\theta = \log_2 3$ 的连分数渐近分数 $p_k/q_k$ 或 Kronecker 一维逼近的经典鸽巢定量界，给出**完全初等、有效**的构造算法：对任意 $n$ 选取 $|a_n|, |b_n| \le C \ln n$ 使得 $|\ln(2^{a_n}3^{b_n}/(c^* n))| \le \frac{C'}{\ln n}$ 显式成立，从而使 $O(1/\ln n)$ 误差在质量阶 $r(n) = \frac{3\ln(1+\sqrt{3})}{\ln n}(1+o(1))$ 中严格归入 $o(1)$。

---

### A5. Theorem 5 的无条件正性证明、一致 Laplace 余项与全序列化（Critical）

- **位置**：[`paper/main.tex:196, 498-566`](../paper/main.tex#L196)。
- **当前缺口（三项）**：
  1. **证明与陈述作用域不匹配（最关键数学缺口）**：Eq. (196) 断言对**所有**整数 $m \ge n \ge 1$ 都有 $B_{n,m} = \mathcal{J}_{n,m} - \mathcal{I}_{n,m} > 0$；但 §5.2 仅在 $\beta = m/n \to \infty$ 且 $\beta = o(n^2)$ 条件下证明了 $\ln\mathcal{J}_{n,m} - \ln\mathcal{I}_{n,m} \sim \frac{\sqrt{2}}{3}\frac{n}{\sqrt{\beta}} > 0$。当 $\beta \gg n^2$ 时，$n/\sqrt{\beta} \to 0$，渐近公式不再自动蕴含 $\mathcal{J}_{n,m} > \mathcal{I}_{n,m}$！
     - **Probe 1A 实证发现**：我们在计划审计阶段实测了固定 $n \in \{1,2,3,4\}$、极端大 $m \in \{1,\dots,10000\}$（此时 $\beta = 10000 \gg n^2$），发现 **$B_{n,m} > 0$ 依然全部成立**，且呈现惊人规律：
       - $n=1, m=10000$: $(B/F_2)\, m^{n+1} = 0.16665417$（趋近 $\approx 1/6$）
       - $n=2, m=10000$: $(B/F_2)\, m^{n+1} = 0.069434399$（趋近 $\approx 5/72 \approx 0.069444$）
       - $n=3, m=10000$: $(B/F_2)\, m^{n+1} = 0.037491376$（趋近 $\approx 3/80 = 0.0375$）
       - $n=4, m=10000$: $(B/F_2)\, m^{n+1} = 0.024991902$（趋近 $\approx 1/40 = 0.025$）
       说明大 $\beta \gg n^2$ 区 $B_{n,m}/F_{n,m;2} \asymp C_n m^{-(n+1)}$ 仍严格为正；同时由于被积函数对数差 $\Psi_J - \Psi_I$ 在 $(0,1)^2$ 上会变号，不能用逐点比较证明，必须采用积分变换 / Mellin 分部积分或 Laplace 变换表示来给出全范围 $m \ge n \ge 1$ 的严格正性证明（或谨慎限定主定理正性区域为 $1 \le \beta \le c n^2$ 并把极端 $\beta$ 单列成命题）。
  2. **同步增长 $\beta(n) \sim \frac{\ln n}{\ln\ln n}$ 下的一维/二维 Laplace 一致误差界**：§5.2 在 $\beta \to \infty$ 时写下 $\ln(F_{n,m;2}/B_{n,m}) = n(\ln(8e\beta)+O(\beta^{-1/2}))+O(\ln(n\beta))$，需补充对 $(s_1,s_2)$ 二维 Hessian 特征值 $\lambda_{\min} \asymp m$ 随 $n,\beta$ 同步变化的严谨一致余项控制（包含 Table 3 中 $n=120, \beta=1024$ 出现 `0.18` 偏差的解析解释：此时 $n/\sqrt{\beta}=3.75$，$\mathcal{I}/\mathcal{J} \approx e^{-\frac{\sqrt{2}}{3}\times 3.75} \approx 0.17$）。
  3. **全自然数序列 $n \in \mathbb{N}$ 定理化**：Line 566 仅在括号中顺带提及“对所有 $n$ 取 $m_n = 2^a 3^b$”，应升级为正式 Corollary 并写出显式 $L_{M_2}, L_{M_3}$ 逼近阶与完整误差验证。

---

### A6. Lean 4 形式化边界升级

- **现状**：[`lean/EulerApproximants.lean`](../lean/EulerApproximants.lean)（Lean 4.36.0，纯 `Init` 无外部依赖，零 `sorry`）已完整形式化了整除引理：
  - `prime_pow_dvd_binom`（依赖 `[propext, Quot.sound]`）
  - `prime_pow_dvd_fact_lcm`（依赖 `[propext, Quot.sound]`）
  - `universal_clearing_Bnm` 与 `universal_clearing_Gnmp`（依赖 `[propext, Classical.choice, Quot.sound]`）
- **缺口**：目前仅证明了核心整除关系 `j ∣ binom (m+k) k * fact k * lcmUpto m`，尚未在 Lean 4 中把有限调和级数和 $F_{n,m;1}, F_{n,m;2}, F_{n;1}^{(I|p)}, F_{n;2}^{(I|p)}$ 作为有理数对象定义并推出乘以 $S_{n,m,M} = 2^M m^n d_m$ 后精确属于 $\mathbb{Z}$（即从“自然数整除核心”升级到“完整有限和清分定理”），也未形式化 Theorem 4 的无理数无关纯代数极值等式 $c^* = \frac{9-3\sqrt{3}}{2}, \kappa^* = 3\ln(1+\sqrt{3})$。

---

### A7. LaTeX 排版溢出与 PDF 书签清理

从 [`paper/main.log`](../paper/main.log) 直接检出以下 **10 处 `Overfull \hbox`** 与 **23 处 `hyperref` Unicode 警告**，投稿前须清零：

1. **10 处 `Overfull \hbox` 精确定位**：
   - `L193`：`19.93568pt`（`F_{n,m;1}` 展示公式行过长）
   - `L235--250`：`1.41093pt`（Table 1 宽度略超版心）
   - `L273--274`：`11.52312pt`（正文含 `\texttt{lean/EulerApproximants.lean}` 断行问题）
   - `L392--394`：`3.38792pt`（行内数学式 `\operatorname{Re}(W_\pm(z_{\pm 1})) = ...` 溢出）
   - `L486`：`65.9847pt`（Theorem 4 末尾展示公式行过长，建议拆分为两行 `multline`/`align`）
   - `L498`：`14.38037pt`（Section 5 标题含 `\ref{thm:double_integral_record}` 过长）
   - `L553--555`：`103.48027pt`（括号中 6 组数值验证长列表未换行，最严重溢出）
   - `L620--621`：`20.3927pt`（Lean 4 函数名下划线加粗列表溢出）
   - `L621--622`：`32.512pt` 与 `12.60979pt`（Python 文件长路径 `\texttt{src/exp1\_wva\_correction.py}` 等未允许断行）
2. **23 处 `hyperref` 警告**：章节标题中包含数学符号（如 `$x=1$`、`$n\ln n$`、`\ref`），需在 `\section{...}` 中全部用 `\texorpdfstring{...}{...}` 封装。

---

### A8. 表格注记与全流程可复现框架

- Table 1（`paper/main.tex:244`）中 Theorem 3 在 $\ln Q = 500$ 处基于**首项渐近公式**给出 `1.369*`，虽已标星号加注，但仍易被外行读者误以为有限尺度 $r > 1$（实测精确鞍点值远小于 1）。在硬核审稿版中建议首列直接报告精确鞍点/数值有限尺度值或明确标注 `pre-asymp. formula`，杜绝任何误读空间。
- 增加统一入口脚本 `src/run_all.py` 与 PowerShell 回归脚本，一键顺序执行 Lean 校验 + 全部实验断言 + 绘图 + LaTeX 零警告编译检测。
