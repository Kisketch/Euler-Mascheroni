# Task 1 报告：§5.2 切 1D 重写 + Thm5 分区

日期：2026-11-26 ｜ 状态：**DONE**（纸 lane PASS）
唯一改动文件：`paper/main.tex`（另新增本报告）
未触碰：`lean/`、`src/exp*.py`、`src/run_all.py`、`results/` 旧文件、`paper/` 其他文件。

## 1. 改动清单（按当前行号）

| 位置 | 行 | 改动 |
| :-- | :-- | :-- |
| 摘要 | 44 | 第四项改为分区表述：删去 `> 0` 与 “real two-dimensional Laplace analysis”，改为“product-kernel reduction → one-dimensional Laplace analysis”，并写明 β≥β0、n≥N0 已证、1≤β<β0 与 n<N0 由独立命题覆盖、残区有限待区间算术核验；“2D”字样在摘要中已清零。 |
| Thm 5 (a) | 197–205 | Eq.`eq:thm5_identity` 去掉 `> 0`，恒等式后加一句正性归属：Thm `thm:thm5_positivity`（β≥β0）/ Prop `prop:thm5_fixed_beta`（1≤β<β0）/ Prop `prop:thm5_extreme_beta`（n<N0）/ Remark `rem:thm5_residual`（残区）。 |
| Thm 5 (b) | 206–219 | 标题改 “One-dimensional Laplace asymptotics via the product kernel”；假设由 `β→∞, β=o(n²)` 改为 `β≥β0, n≥N0`，显式写 “no upper bound on β（含 β≫n²）”。Eq.`eq:thm5_I_over_J` 余项 `O(β^{-1/2})` → `O(n^{-1/2})+O(β^{-1/2})`；Eq.`eq:thm5_error` 同步加 `O(n^{-1/2})`，保留 `O(β^{-1/2})`。 |
| 新增 Thm 6 + 两命题 + Remark | 229–269 | 按 `sprint1_theorem5_positivity_draft.md §9.2` 原文粘贴：`thm:thm5_positivity`、`prop:thm5_fixed_beta`（0.526n, 0.505n, 0.498n）、`prop:thm5_extreme_beta`（C1=1/6, C2=5/72, C3=3/80, C4=1/40, C8≈0.022436, C12≈0.108112）、`rem:thm5_residual`（残区 + `src/verify_thm5_residual.py`）。 |
| §5.2 标题 | 588 | `2D Laplace Asymptotics and Proof of ...` → `Product-Kernel Reduction and One-Dimensional Laplace Asymptotics`（去掉标题内 \eqref 与 \texorpdfstring）。 |
| §5.2 正文 | 589–675 | 整段替换为 1D 路线：Lemma `lem:product_kernel`（乘积核恒等式，含证明）、式 `eq:thm5_1d`（J/I = C_m∫φW_n）、W_n 显式式 `eq:Wn_explicit`、端点展开 `eq:Wn_endpoint`（c_n=2^{-(2n+1)}B(1/2,n+1)）、Φ_J 展开 `eq:PhiJ`、鞍点 `eq:thm5_sstar`、标量曲率 `eq:thm5_curv`（−2m+O(1)）、1D Laplace 显式余项 O(m^{-1/2})、`eq:thm5_lnJ`（含 Stirling 的 ln C_m）、比值式 `eq:thm5_gap1d`（√2/3·n/√β，双余项）、均匀性/无 β 上界说明、Table 3 `0.18` 解释。原 2D Hessian、δ 展开、(φ_J−φ_I)√β 记法全部删除；数值序列 0.4752…0.471405 保留。 |
| §5.2 F_2 段 | 681–689 | 保留离散 Laplace 推导，仅把 “e^{O(n/β)}=e^{o(n)} as β→∞” 改为 `exp(O(n/β))` 且 `n/β≤nβ^{-1/2}`（使结论对 β≥β0 一致，不再依赖 β→∞），并把长 inline 公式拆成 display 消除 Overfull。 |

## 2. 验证

命令（原计划写 `python`，本机无该别名，等价改用 `py -3`）：

```
cd C:\Users\Lgnatius\Desktop\Euler–Mascheroni
py -3 src/run_all.py --only paper
```

改动前基线（同命令）：PASS，overfull=0 / hyperref-token=0 / latex-warn=0 / underfull=3。
改动后最终输出：

```
[$] paper
  [ok] PASS in 1.5s | pages/pdf ok=True; overfull=0; hyperref-token=0; latex-warn=0; underfull(cosmetic)=3
RESULT: PASS | 1/1 steps ok | failed=0 skipped=0 | wall=1.5s
```

中途一次 FAIL：`Overfull \hbox (10.57709pt too wide) in paragraph at lines 680--681`，已通过拆分 F_2 段公式修复；复跑 PASS。

## 3. 与补丁原文的偏离（需 Orchestrator 知悉）

1. **余项写成 `O(n^{-1/2})+O(β^{-1/2})`，而非 §9.2 字面的 `O(n^{-1/2})`。**
   依据：草案 §3.2 误差预算明确给出相对误差两项 `O(n^{-3/2})` 与 `O(β^{-1/2})`（后者来自 `O(n²/m)` 截断）。若只写 `O(n^{-1/2})`，固定 β、n→∞ 时该式不成立（`1/√β ≫ 1/√n` 于记录区）。加上 `O(β^{-1/2})` 后：(i) 余项不随 β 增长（β≥β0 时有界），满足 Review Focus “无 β 上界、不回退 o(n²)”；(ii) 严格正性只需括号 ≥1/4，已写入正文；(iii) 记录区 β→∞ 时两项均 o(1)，仍得 `exp(-(√2/3)n√(lnln n/ln n)(1+o(1)))`。
2. 草案 §3.3 的 `ln(J/I)=g(1-s*)+O(n/m)` 改为 `O(n/β)`：因 `|s_J*-s_I*|=O(n/m)`、`|g'|=O(n)`，乘积为 `O(n²/m)=O(n/β)`；与下一行 `g(1-s*)=…+O(n/β)` 一致。原 O(n/m) 与自身推导不自洽。
3. `eq:thm5_lnJ` 补入 `ln C_m`（Stirling），否则 1D 路线漏掉 `C_m` 的 `m` 与 `−½ln m` 项；`−m` 与 Φ_J 的 `−m/(1−s)` 相消后得原式。
4. 摘要新增 “finite residual set for interval-arithmetic verification”；未声称全域正性（与 Global Constraints 一致）。

## 4. 未决事项 / 疑虑

- **β0、N0 具体值未写死**：正文只写 “存在绝对常数”，符合 §10.3 风险缓解的允许形式；Task 4/5 需给出数值（草案粗估 N0≤10、β0≤200）。
- **`prop:thm5_fixed_beta` 的 0.526n/0.505n/0.498n 与 `prop:thm5_extreme_beta` 的 C_n 数值按“逐字采用”粘贴，本次未复算**；来源为草案 §9.2，非本次实验产物。
- **`rem:thm5_residual` 引用的 `src/verify_thm5_residual.py` 尚未创建**（Task 5）；当前仅为文本引用，不参与编译。
- **插入 Thm 6 + 两命题 + Remark 使后文定理编号整体后移**；已 grep 无硬编码 “Theorem 5/Proposition n” 文本，`\ref` 全部解析（latex-warn=0）。
- 剩余 “2D/two-dimensional” 出现处均为合理语境：§5.2 首句“replaces the two-dimensional Hessian analysis”、Verification 的 “75-digit 2D quadrature”、图注 “Two-dimensional log-density”，均非证明路线声明。
- 未跑 `--only lean`/experiments（不在 Task 1 验证范围，且未改其文件）。
