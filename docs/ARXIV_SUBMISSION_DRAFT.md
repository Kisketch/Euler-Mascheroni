# arXiv Submission Draft — Paper 1 (DO NOT UPLOAD YET / 待人工确认后投递)

> 草稿状态：待作者确认署名、致谢名单与代码仓库链接后，由人工在 arXiv 提交页逐项粘贴投递。
> 科学诚实：γ 与 δ 的无理性/超越性仍开放；本文纪录 `r → 0 < 1`，不构成无理性证明。

---

## 1. Title（标题，原样）

Sharp Asymptotics, Polylogarithmic Scaling, and Strictly Positive Double-Integral Approximants for Euler's Constant

## 2. Authors（作者，需确认）

当前稿：Euler--Mascheroni Analytic Approximation Project

- [ ] 确认：是否保留集体署名，或列出真实姓名？（arXiv 要求每个作者有独立条目；集体名可放作者栏，真实成员放致谢或附注）
- [ ] 确认：作者顺序与 Texas（如适用）、ORCID 是否填写

## 3. Abstract（摘要，原样粘贴，勿改写）

We investigate the sharp asymptotic, Diophantine, and structural boundaries of rational approximations to the Euler--Mascheroni constant gamma = lim_{n→∞}(H_n − log n) and the Euler--Gompertz constant delta = e E_1(1) arising from Barnes-type contour integrals and mixed-type multiple orthogonal polynomials. First, we establish the exact saddle-point asymptotics of the p-iterated mixed-type approximants F_n^{(I|p)}(x) proposed by Wolfs and Van Assche (Comb. Number Theory, 2025, §5), proving that for every p ≥ 2 the steepest-descent contour necessarily traverses complex conjugate saddles ω_{±1} = x^{1/(p+3)} e^{±2πi/(p+3)} with positive real part. At x=1 this yields unconditionally the one-sided bound r^{(I|p)}(n) ≥ (p+3)(1−cos(2π/(p+3)))/(n^{1/(p+3)} ln n)(1−o(1)); the matching equality, and hence the exclusion of the heuristic exponent (p+3)/(n^{1/(p+3)} ln n) anticipated in §5 of Wolfs and Van Assche, is established under the explicit phase hypothesis (H) of Lemma phase_lb, which remains open. Along sequences satisfying (H), |F_n^{(I|p)}(x)| grows sub-exponentially. Second, we show that letting p = ⌊α ln n⌋ grow logarithmically with n breaks the algebraic n^{−1/a}/ln n barrier via a sharp phase transition at α_c = 1/ln 2, achieving r(n) = C(α)/(ln n)^2(1+o(1)) purely at x=1, while a two-scale shifted Barnes family G_{n,m,p}(1) attains r(n) = 2π^2 ln ln n/(ln n)^2(1+o(1)) without auxiliary logarithm approximations. Third, by scaling the argument X_n ∼ c^* n in Rivoal's (p=0) family and eliminating ln X_n via elementary smooth partial sums, we obtain the exact algebraic optimum c^* = (9−3√3)/2, yielding r(n) = 3 ln(1+√3)/ln n (1+o(1)). Fourth, we introduce the double-integral decomposition B_{n,m} := F_{n,m;1} − F_{n,m;2}(γ+ln m) = J_{n,m} − I_{n,m}, prove its strict positivity for β≥β_0 and n≥N_0 (with no upper bound on β) via an exact product-kernel reduction to a one-dimensional Laplace analysis without contour deformation, and cover the regimes 1≤β<β_0 and n<N_0 by separate propositions, leaving only a finite residual set for interval-arithmetic verification; we then construct explicit monotone upper approximants P_n/Q_n > γ achieving r(n) = (ln ln n)/ln n (1+o(1)), i.e. |γ − P_n/Q_n| = Q_n^{−(1+o(1)) ln ln ln Q_n/ln ln Q_n}, establishing a new asymptotic record within this class while remaining strictly below the irrationality threshold r > 1. Finally, we analyze the dual Type II Gompertz denominator obstruction (n!^p vs. n!) and prove a structural n ln n clearing barrier explaining why the irrationality of γ and δ remains open. All universal clearing lemmas are formally verified in Lean 4 without external axioms, and all asymptotic and arithmetic theorems are corroborated to up to 1464 decimal digits.

## 4. Comments（评论栏，建议粘贴）

24 pages, 4 figures. All universal clearing lemmas formally verified in Lean 4 (zero sorry, standard Core axioms only); all asymptotic and arithmetic claims corroborated by exact rational arithmetic and up to 1464-digit precision scripts (reproducible pipeline included). Irrationality and transcendence of Euler's constant γ and Gompertz's constant δ remain open; this work stays strictly below the irrationality threshold r > 1.

## 5. Subjects（分类）

- Primary: math.NT (Number Theory)
- Secondary (建议勾选): math.CA (Classical Analysis and ODEs)
- MSC 2020 (正文未标，提交页可选填，建议): 11J72 (Diophantine approximation), 11Y60 (evaluations), 33C20 (hypergeometric), 41A60 (asymptotic approximations)

## 6. Upload files（上传文件清单）

从本 worktree 根目录打包（arXiv 会重编，只需源码 + 图）：

- `paper/main.tex`（主文件，1110 行；编译零 overfull/零 hyperref/零 latex-warn）
- `figures/fig1_wva_correction.pdf`
- `figures/fig2_phase_transition.pdf`
- `figures/fig3_double_integral_landscape.pdf`
- `figures/fig4_quality_hierarchy.pdf`
- 不要上传：`main.aux/.log/.out/.toc/.pdf`（编译产物）、`results/*.json`、`src/*.py`、`lean/*`（放代码仓库，见 §8）

打包命令（PowerShell，在 worktree 根执行）：

```powershell
mkdir arxiv_upload
Copy-Item paper/main.tex arxiv_upload/
Copy-Item figures/fig1_wva_correction.pdf,figures/fig2_phase_transition.pdf,figures/fig3_double_integral_landscape.pdf,figures/fig4_quality_hierarchy.pdf arxiv_upload/
```

## 7. Journal-ref / DOI（留空）

- Journal-ref：留空（首选 *Mathematics of Computation*，待定稿后补）
- DOI：留空

## 8. Code & data（提交页“关联代码”栏 + 致谢语，建议）

- 代码仓库链接（需确认公开地址后填）：`[GitHub/Zenodo URL]`
- 致谢建议句（Acknowledgments，需确认名单后写入正文或提交页备注）：
  > We thank J. Van Assche and coauthors, the Kalisch et al. Conservative Matrix Field team, and T. Rivoal for their foundational constructions against which the present corrections and records are measured. Numerical verification used mpmath/SymPy exact arithmetic; formal clearing lemmas were checked with Lean 4 (v4.36.0, zero sorry, Core axioms only).

## 9. Submission checklist（投递前逐项打勾）

- [ ] A1–A8 已关闭（A4 Dirichlet 界 `C0≤0.07` 已入正文；H/A5 为正文条件陈述）
- [ ] `run_all.py --only lean paper` PASS（0/0/0）；`gamma_approx_bench.py` PASS 5/5
- [ ] 摘要与正文 Abstract 逐字一致（含 `(H) remains open` 与 `r > 1` 阈值声明）
- [ ] 14 条 BibTeX 全：Aptekarev2009 / BrentMcMillan1980 / FischlerRivoal2024 / HP2011 / HP2012 / HP2013 / Kalisch2026（作者已正）/ KrattenthalerZudilin2019 / Lagarias2013 / Rivoal2009 / Rivoal2012 / Sondow2003 / Sondow2005 / WolfsVanAssche2025
- [ ] 作者栏与致谢名单已获全体确认
- [ ] 代码仓库已公开并写入 §8 链接
- [ ] Fig.5 (`fig5_padic_heatmap.pdf`) 不在上传清单（正文未引用；如需引用请先补 `\ref`）
- [ ] T-011（phi_n cubic 符号）为 Judge 待决事项，不阻塞投递（测试 T1_F04_01 保持失败为诚实记录）

## 10. Post-submission（投递后动作）

1. arXiv 返回 `arXiv:26MM.NNNNN` 后：回填本文件 §8 与正文致谢（如需发 v2）
2. 致函（附 arXiv 号）：
   - Wolfs–Van Assche：Theorem 1 勘误说明（单边无条件 / 等号需 (H)；A5 开放）
   - Kalisch et al.：曲轨 CMF 对比（直线轨迹代数衰减 vs 超线性曲线 `lnln n/ln n`）
   - Rivoal：Theorem 4/6 引用确认
3. 期刊投递排序：*Math. Comp.* → *Acta Arith.* → *Comb. Number Theory*
4. 本 worktree 后续：P0 已封口；新工作（Stage II/III、RV 符号特征标、S₃×S₃）另开分支
