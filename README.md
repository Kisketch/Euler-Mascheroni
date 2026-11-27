# Rational Approximations to Euler's Constant $\gamma$ and Gompertz's Constant $\delta$

本项目对 Euler–Mascheroni 常数 $\gamma = \lim_{n\to\infty}(H_n - \ln n)$（及对偶的 Euler–Gompertz 常数 $\delta = e E_1(1)$）在 Barnes 型围道积分与混合型多重正交多项式（MOP）框架下的有理逼近极限进行了系统解析研究、高精度数值验证与 Lean 4 形式化证明。

> **科学诚实声明**：$\gamma$ 与 $\delta$ 各自的无理性与超越性**目前仍然开放**。本文证明的最高渐近有理逼近质量 $r(n) = \frac{\ln\ln n}{\ln n}(1+o(1))$ 显著超越此前已知的代数级衰减 $O(n^{-1/a}/\ln n)$，但仍满足 $r(n) \to 0 < 1$，无法推出 $\gamma \notin \mathbb{Q}$。

## 核心定理总览

| 定理 | 研究对象 | 关键结果与逼近质量 $r(n) = -\frac{\ln|\gamma - P_n/Q_n|}{\ln Q_n}$ | 状态 |
| :--- | :--- | :--- | :--- |
| **Theorem 1** | Wolfs–Van Assche (2025, §5) $p$ 次迭代族 $F_n^{(I|p)}(x)$ | 证明 $p\ge 2$ 时最速下降路径必过 $\operatorname{Re}(\omega_{\pm 1})>0$ 鞍点，$|F_n^{(I|p)}(1)|$ 亚指数**增长**；真实质量 $r^{(I|p)}(n) = \frac{(p+3)(1-\cos\frac{2\pi}{p+3})}{n^{1/(p+3)}\ln n}(1+o(1))$，反驳原文 §5 的 $p+3$ 常数声称 | 已证明 + 1600 位验证 |
| **Theorem 2** | 对数尺度迭代族 $F_n^{(I|p)}(1)$ ($p = \lfloor\alpha\ln n\rfloor$) | 发现 $\alpha_c = \frac{1}{\ln 2}$ 处相变；$0<\alpha<\alpha_c$ 时纯在 $x=1$ 突破代数衰减壁垒，达到 $r(n) = \frac{C(\alpha)}{(\ln n)^2}(1+o(1))$，$\sup C = 2\pi^2\ln 2 \approx 13.6821$ | 已证明 + 1500+ 位验证 |
| **Theorem 3** | 双尺度平移族 $G_{n,m,p}(1)$（纯 $x=1$） | 无需辅助逼近 $\ln 2$，证明 $n!d_m$ 整除性并实现 $r(n) = \frac{2\pi^2\ln\ln n}{(\ln n)^2}(1+o(1))$ | 已证明 + Lean 4 + 数值验证 |
| **Theorem 4** | 尺度化自变量 Rivoal 族 $F_n^{(I|0)}(X_n)$ | 闭式代数最优解 $c^* = \frac{9-3\sqrt{3}}{2}$，消去 $\ln X_n$ 后全序列达到 $r(n) = \frac{3\ln(1+\sqrt{3})}{\ln n}(1+o(1))$（较截断 Brent–McMillan 提升 $5.41\times$） | 已证明 + SymPy + 1140 位验证 |
| **Theorem 5** | **正双积分族 $B_{n,m} = \mathcal{J}_{n,m} - \mathcal{I}_{n,m} > 0$** | 证明严格正二重积分分解及实二维 Laplace 渐近（$\ln(8e)+\ln\beta$），取 $m=2^k$, $n\sim m\ln\ln m/\ln m$ 构造严格单调上逼近 $P_{n,m}/Q_{n,m} > \gamma$，创下新纪录 $r(n) = \frac{\ln\ln n}{\ln n}(1+o(1))$ | 已证明 + Lean 4 + 75 位积分 + 1464 位验证 |
| **Theorem 6** | 对偶 Type II Gompertz $\delta$ 族与 $n\ln n$ 障碍 | 证明 $p\ge 2$ 时 $n!$ 不再消去分子分母（需 $n!^p$），固定 $p$ 同受 $1-\cos\frac{2\pi}{p+3}$ 惩罚，对数尺度得 $(\ln n)^{-3}$；量化解释 Barnes 类函数的 $n\ln n$ 分母壁垒 | 已证明 + 数值验证 |

## 目录结构

- `lean/EulerApproximants.lean` — Core Lean 4 (v4.36.0) 无依赖形式化证明（零 `sorry`、零自定义公理），严格验证统一整除引理（`prime_pow_dvd_binom`, `prime_pow_dvd_fact_lcm`, `universal_clearing_Bnm`, `universal_clearing_Gnmp`）。
- `src/` — 可复现实验代码：
  - `common.py` — 动态精度 `mpmath` 检查、精确有理数与鞍点求解器；
  - `exp1_wva_correction.py` — Theorem 1 验证；
  - `exp2_polylog_scaling.py` — Theorems 2 & 3 验证；
  - `exp3_scaled_argument.py` — Theorem 4 验证与广义 $(p,b,r)$ 扫描；
  - `exp4_gaussian_peaked_record.py` — Theorem 5 二重积分、Laplace 渐近、严格整除与 7 方法对比表；
  - `exp5_type2_gompertz_and_barriers.py` — Theorem 6 Gompertz 障碍与 GCD 审计；
  - `make_figures.py` — 生成 `figures/fig1..fig4.pdf`。
- `results/` — 所有实验输出的 JSON / CSV 数据。
- `figures/` — 4 张矢量 PDF 论文插图。
- `paper/main.tex`, `paper/main.pdf` — 完整英文研究论文。
- `docs/MASTER_RESEARCH_PLAN.md` — **整合建议书与全流程研究计划书（主入口）**，汇总专家启动建议、Phase 1 审计清单、6 项探针台账及 Phase 1.5–Phase 5 完整计划。
- `docs/PHASE1_AUDIT.md` — Phase 1 审稿级审计报告（文献核验、解析证明补全点、Lean 4 与 LaTeX 排版清零清单）。
- `docs/RESEARCH_ROADMAP.md` — Phase 1.5–Phase 5 完整长链前沿研究路线图（含预研探针台账、Go/No-Go 门控与 4 篇论文规划）。

## 下一步研究规划（长期路线图）

基于 Phase 1 已证实的边界与规划期新增 6 项符号/数值探针，项目后续按五阶段长链推进（主入口见 [整合建议与全流程计划书](docs/MASTER_RESEARCH_PLAN.md)，分卷见 [研究路线图](docs/RESEARCH_ROADMAP.md) 与 [Phase 1 审计](docs/PHASE1_AUDIT.md)）：
- **Stage I (Phase 1.5)**：修复 `Kalisch2026` 作者引用与 LaTeX 溢出，闭环 Theorem 1 全局最速下降/5 阶递推、Theorems 2–3 一致鞍点引理与 Theorem 5 无条件正性证明，完成 Paper 1 arXiv 首发与期刊投稿；
- **Stage II (Phase 2)**：发展高阶极点 $d \ge 3$ 同时 Bell/Zeta 逼近（已探明 $m^n d_m^{d-1}$ 无 $(d-1)!$ 清分与 $d\ge 4$ 主导积分反转）、${}_3F_1$ 二维曲轨 CMF 理论（直连 Kalisch et al. 2026）及 Euler–Lehmer 常数 $\gamma(a,q)$ 统一纪录；
- **Stage III (Phase 3)**：证明欧拉–麦克劳林尾项 $\Delta_m$ 二分法与广义 Meijer-$G$/CMF “衰减–清分”守恒律（No-Go 定理），并完成 $n \le 80$ 系统性 $p$-adic / GCD 约化诊断；
- **Stage IV (Phase 4)**：跳出 Barnes 障碍，并行推进 $(\gamma, \delta)$ 联合有效无理/超越测度（高确定性）、非 Barnes $p$-adic 约化搜索（Rhin–Viola / Zudilin / Sondow 路线，带 6 周证伪止损）与 Stieltjes 常数 $\gamma_k$ 逼近；
- **Stage V（贯穿全周期）**：将 Lean 4 + Mathlib 形式化延伸至有限和清分与区间证书，并开源预印本核查基准套件。

## 一键复现

```powershell
# 1. Lean 4 形式化校验
C:\Users\Lgnatius\.elan\bin\lean.exe lean\EulerApproximants.lean

# 2. 运行全部数值与符号实验
C:\Users\Lgnatius\AppData\Local\Python\bin\python3.14.exe src\exp1_wva_correction.py
C:\Users\Lgnatius\AppData\Local\Python\bin\python3.14.exe src\exp2_polylog_scaling.py
C:\Users\Lgnatius\AppData\Local\Python\bin\python3.14.exe src\exp3_scaled_argument.py
C:\Users\Lgnatius\AppData\Local\Python\bin\python3.14.exe src\exp4_gaussian_peaked_record.py
C:\Users\Lgnatius\AppData\Local\Python\bin\python3.14.exe src\exp5_type2_gompertz_and_barriers.py

# 3. 生成论文插图并编译 LaTeX PDF
C:\Users\Lgnatius\AppData\Local\Python\bin\python3.14.exe src\make_figures.py
cd paper; C:\Users\Lgnatius\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe -interaction=nonstopmode main.tex; C:\Users\Lgnatius\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe -interaction=nonstopmode main.tex
```
