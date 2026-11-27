# Task 7 报告：`gamma-approx-bench` 自审模式

日期：2026-11-26 ｜ 执行：SDD Task 7 实现员
计划：`docs/superpowers/plans/2026-11-26-dualtrack.md` Task 7
设计：`docs/superpowers/specs/2026-11-26-dualtrack-design.md` 副线「Bench V2：自审模式（exp1–5 分母/GCD/r 三阈值），复用 exp5 诊断」

## 0. 结论

| 判据 | 内容 | 结果 |
|---|---|---|
| C0 | 新建 `src/gamma_approx_bench.py`，只读 exp1–5 输出 | **PASS** |
| C1 | 分母检查：`n!F2`、`n!^p F1`、`n!F1`（p∈{0,1}）与 paper L335/L857 声明及显式分母表 | **PASS**（49 行） |
| C2 | GCD 检查：`ln gcd/ln Q ≤ 0.22`（n≤18），下界 0.035 | **PASS**（38 行） |
| C3 | `r` 检查：定义复算 + `r<1` 屏障 + 渐近恒等式 | **PASS**（142 行） |
| C4 | 阈值与 `paper/main.tex` 声明逐字对齐（5/5 字面量） | **PASS** |
| C5 | `py -3 src/gamma_approx_bench.py` 退出码 0，输出 `results/bench_self_audit.json` | **PASS** |
| C6 | 未修改 `src/exp*.py`、`results/exp*`、`lean/`、`paper/` | **PASS**（仅新增 2 个文件 + 本报告） |

一句话：**在不动任何实验/论文/Lean 文件的前提下，用 paper 自身声明的三个阈值对 exp1–5 的落盘数据做只读自审，229 行全部通过，阈值字面量若与论文脱钩则整体 FAIL。**

## 1. 基线（Step 0）

- 读取：`docs/superpowers/plans/2026-11-26-dualtrack.md` Task 7、`docs/superpowers/specs/2026-11-26-dualtrack-design.md` §副线、`src/run_all.py`（阈值口径）、`results/exp5_gompertz_barriers.json`（GCD 诊断）。
- 现有实验 JSON 键：exp1 `asymptotics/clearing_checks`；exp2 `thm2_direct/thm3_direct/thm3_clearing`；exp3 `exact_rational_rows/high_n_rows`；exp4 `clearing_checks/record_regime/comparison_table`；exp5 `denom_rows/gompertz_asymp/gompertz_polylog/gcd_audit`。
- 未运行、未重算 exp1–5；bench 只做数据一致性、定义复算与阈值比对。

## 2. 阈值来源（与 paper 声明一致）

| 阈值 | 取值 | paper 出处 | bench 常量 |
|---|---|---|---|
| GCD 上界 | 0.22（n≤18） | `main.tex` L337、L863 | `GCD_CAP` |
| GCD 观察下界 | 0.035（区间 `[0.035, 0.219]`） | `main.tex` L863 | `GCD_FLOOR` |
| 无理性屏障 | `r < 1` | `main.tex` L863、Fig. 4 标题 | `R_BARRIER` |
| p=0,1 分母 | `n!F1 ∈ ℤ` | `main.tex` L335 | `nfact_F1_den == 1` |
| 全 p 分母 `n!F2 ∈ ℤ` | 所有 p | `main.tex` L335 | `nfact_F2_int` |
| 全 p 分母 `n!^p F1 ∈ ℤ` | 所有 p（含 p≥2 清分因子） | `main.tex` L857 | `nfact_p_F1_int` |
| p=2 非平凡分母 | n=3,4,5,6 → 6,3,24,72 | `main.tex` L857 | `DENOM_EXPECTED[2]` |
| p=3 非平凡分母 | n=3,4,5,6 → 18,16,480,12960 | `main.tex` L857 | `DENOM_EXPECTED[3]` |

`paper_thresholds` 门在运行时检索上表 5 个字面量（`0.22`、`[0.035, 0.219]`、`6, 3, 24, 72`、`18, 16, 480, 12960`、`r = 1`）并记录行号；任一缺失即 FAIL，避免论文改阈值而 bench 静默沿用旧值。

## 3. 三检查实现（Step 2–3）

### 3.1 分母（49 行）

- exp5 `denom_rows` 30 行：逐行断言 `nfact_F2_int`、`nfact_p_F1_int` 为真；p∈{0,1} 时 `nfact_F1_den==1`；p≥2 且 n≥3 时 `nfact_F1_den>1`；并按 paper L857 的 p=2/3、n=3..6 精确比对，实际值 `6,3,24,72` 与 `18,16,480,12960` 全部一致。
- exp2 `thm3_clearing` 6 行：`cleared` 全为 true。
- exp4 `clearing_checks` 5 行：`refined_scale_OK`、`strict_upper_approx` 全为 true。
- exp1/exp3 的 JSON 未输出布尔分母标志；bench 在 `observations` 中显式声明「未重复推导，其清分由 ln Q 与定理文本承载」，不伪造检查。

### 3.2 GCD（38 行）

- exp5 `gcd_audit` 8 行（Thm1_p1、Thm5_Bnm，n≤18）：复算 `gcd_frac == ln_gcd/ln_Q_raw`（相对容差 1e-9），并断言 `≤0.22`、`≥0.035`、`n≤18`。
- exp1 `clearing_checks` 30 行（p=0..5，n=4..20）：复算 `gcd_ratio == log_gcd/log_Q_raw`（输入为 6 位小数，容差 1e-4），断言 `≤0.22`。
- 实测：exp5 最大 0.219218 / 最小 0.035230；exp1 最大 0.19733 —— 均落在论文声明内。
- **范围限定**：`[0.035, 0.219]` 仅适用于 exp5 `gcd_audit`（paper L863）；exp1 `clearing_checks` 仅适用 `≤0.22` 上界。exp1 的 n=19–20 超出论文 n≤18 的陈述范围，属保守外推（bench 对 exp1 不施加 `n≤18` 断言，仅保留上界检查）。

### 3.3 `r` 拟合/一致性（142 行）

- 定义复算（`r = -ln|dist|/ln Q`）：
  - exp2 `thm2_direct`、`thm3_direct`：`r == neg_ln_dist/ln_Q`。
  - exp3 `exact_rational_rows`、`high_n_rows`：前者用 `neg_ln_dist`，后者用 `neg_ln_dist_per_n * n`。
  - exp4 `clearing_checks`：`r_raw`、`r_red` 分别对 `lnQ_raw`、`lnQ_red` 复算。
  - exp5 `gompertz_asymp`：由 `neg_ln_dist_norm * n^((a-1)/a)` 重建 `neg_ln_dist` 后复算。
- 渐近律恒等式：exp1/exp5 的 `r_scaled == r·n^(1/a)·ln n`；`th_r_scaled` 按各自源码公式复算（exp1 为 `a(1-cos(2π/a))`，exp5 再除 `max(1,p)`）。
- 屏障：所有有限 n 的 `r` 严格 `< 1`；实测最大 `r = 0.582748`（exp5 p=0 n=15）。
- 显式排除 exp4 `comparison_table`（Thm3 行 1.3687 > 1）：paper L365 已声明该表为前渐近代入值、非有限 n 鞍点，不作为违约。
- **行数口径**：`142` 是审计行数；JSON 中 `rows_with_r = 147` 是 `r` 标量个数，差值 5 来自 exp4 `clearing_checks` 每行同时含 `r_raw`、`r_red` 两个 `r`，但按一行计数。

## 4. 失败路径验证（Step 1 语义）

不修改任何文件，在内存中把阈值改坏，确认检查会 FAIL。以下命令可直接粘贴（PowerShell）：

```powershell
py -3 -c "import sys; sys.path.insert(0,'src'); import gamma_approx_bench as b; b.GCD_CAP=0.05; c=b.check_gcd(b.load_json(b.INPUT_FILES['exp1']), b.load_json(b.INPUT_FILES['exp5'])); print('gcd_cap=0.05 ->', 'FAIL' if c.failures else 'PASS'); print(c.failures[0]); print('RESULT: FAIL' if c.failures else 'RESULT: PASS'); sys.exit(1 if c.failures else 0)"; echo "EXIT=$LASTEXITCODE"
```

实际 stdout：

```
gcd_cap=0.05 -> FAIL
exp5 gcd Thm1_p1 n=6: gcd fraction 0.219218 exceeds paper cap 0.05
RESULT: FAIL
EXIT=1
```

论文阈值字面量缺失同样致命：

```powershell
py -3 -c "import sys; sys.path.insert(0,'src'); import gamma_approx_bench as b; p=b.audit_paper_thresholds('no literals here'); print(p['status']); [print('-', f) for f in p['failures']]; sys.exit(0 if p['status']=='PASS' else 1)"; echo "EXIT=$LASTEXITCODE"
```

实际 stdout（5 条缺失，逐字面量列出）：

```
FAIL
- paper no longer states '0.22' (gcd cap)
- paper no longer states '[0.035, 0.219]' (gcd observed range)
- paper no longer states '6, 3, 24, 72' (p=2 non-trivial denominators)
- paper no longer states '18, 16, 480, 12960' (p=3 non-trivial denominators)
- paper no longer states 'r = 1' (irrationality barrier)
EXIT=1
```

即：阈值被改小 → GCD 检查 FAIL；论文文本缺字面量 → `paper_thresholds` FAIL。两条路径均以 exit 1 结束，不会被 `run_all.py` 误判为通过。

## 5. 验证命令与输出

```
> py -3 src/gamma_approx_bench.py
[gamma-approx-bench] self-audit mode (read-only: results/exp1..exp5)
  root : C:\Users\Lgnatius\Desktop\Euler–Mascheroni
  [ok] denominator    49 rows | clearing denominators of n! F2, n! F1 and n!^p F1
  [ok] gcd            38 rows | prime-factor cancellation is bounded away from 1
  [ok] r_fit         142 rows | r(n) = -ln|dist| / ln Q is self-consistent and stays below 1
  [ok] paper_thresholds  5/5 literals
  wrote : C:\Users\Lgnatius\Desktop\Euler–Mascheroni\results\bench_self_audit.json
RESULT: PASS
EXIT=0
```

`results/bench_self_audit.json` 关键字段：

```json
"summary": {"status": "PASS", "checks_run": 3, "checks_failed": 0,
            "paper_thresholds_status": "PASS", "rows_checked": 229}
```

文件同时记录 5 个输入 JSON 与 `paper/main.tex` 的 SHA-256，便于把审计结论绑定到具体数据版本。

## 6. 已知限制（诚实披露）

1. **自审而非独立审计**：只校验已落盘数据与论文声明的内部一致性，不重新计算高精度 `F_n`、`Q_n`；上游数值正确性仍依赖 exp1–5 与独立区间算术任务（Task 5）。
2. **exp1 的 `r` 无法定义复算**：JSON 只存 `neg_ln_dist_norm`（已除以 `n^((a-1)/a)`），未存原始 `-ln|dist|`；bench 仅校验屏障与渐近恒等式，不反推未导出量。
3. **exp1/exp3 分母无布尔证书**：这两份输出未提供整除标志，分母检查对其不作数值断言（已在 JSON observations 注明）。
4. **GCD 上界按论文取值 0.22**，与 L863 的三位小数区间 `[0.035, 0.219]` 相容；loose cap 是论文原话，未擅自收紧。`[0.035, 0.219]` 仅覆盖 exp5 `gcd_audit`（n≤18）；exp1 `clearing_checks` 只验 `≤0.22`，其 n=19–20 属对论文 n≤18 范围的保守外推。
5. **paper 字面量门是弱结构检查**：仅保证关键字面量仍在文中，不解析上下文语义；论文若改写表述需同步更新 `PAPER_LITERALS`。
6. **纯标准库**：bench 仅用 `json`、`math`、`hashlib`、`pathlib`、`sys`，不依赖 numpy/mpmath/sympy，也不导入 `src/common.py`；可在任意 Python ≥3.9 环境独立运行。

## 7. 产物

- `src/gamma_approx_bench.py`（新建，407 行）
- `results/bench_self_audit.json`（新建，4.4 KB）
- `docs/superpowers/task-7-report.md`（本报告）

未触碰：`src/exp*.py`、`results/exp*`、`src/run_all.py`、`lean/`、`paper/`。

## 8. 修复轮 1（2026-11-26）

本轮只改报告，未改 `src/gamma_approx_bench.py` 与输入数据。

| # | 修复项 | 处理 |
|---|---|---|
| 1 | `n!^p F1 ∈ ℤ` 出处 | §2 拆行：`n!F2∈ℤ` 归 L335，`n!^pF1∈ℤ` 归 L857（与代码 `source="paper/main.tex L335, L857"` 一致） |
| 2 | GCD 阈值适用范围 | §3.2 新增「范围限定」：`[0.035, 0.219]` 仅 exp5 `gcd_audit`（L863）；exp1 仅验 `≤0.22`，n=19–20 属对 n≤18 的保守外推。§6 第 4 条同步补注 |
| 3 | 失败路径可粘贴命令 | §4 改为两条完整 PowerShell 命令 + 实际 stdout + `EXIT=1`（GCD 改小、论文字面量缺失各一条） |
| 4 | 142 vs 147 差值 | §3.3 新增「行数口径」：147 个 `r` 标量，142 个审计行，差值 5 = exp4 `clearing_checks` 每行双 `r`（`r_raw`/`r_red`） |
| 5 | 依赖声明 | §6 新增第 6 条：纯标准库（`json/math/hashlib/pathlib/sys`），不依赖 numpy/mpmath/sympy，不导入 `src/common.py` |

修复后复跑：

```
> py -3 src/gamma_approx_bench.py
[gamma-approx-bench] self-audit mode (read-only: results/exp1..exp5)
  root : C:\Users\Lgnatius\Desktop\Euler–Mascheroni
  [ok] denominator    49 rows | clearing denominators of n! F2, n! F1 and n!^p F1
  [ok] gcd            38 rows | prime-factor cancellation is bounded away from 1
  [ok] r_fit         142 rows | r(n) = -ln|dist| / ln Q is self-consistent and stays below 1
  [ok] paper_thresholds  5/5 literals
  wrote : C:\Users\Lgnatius\Desktop\Euler–Mascheroni\results\bench_self_audit.json
RESULT: PASS
EXIT=0
```

`results/bench_self_audit.json` 的 `summary.status` 仍为 `PASS`，`rows_checked=229`。
