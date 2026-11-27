# Task 5 报告：残区 63 对区间算术正性认证

日期：2026-11-26 ｜ 执行：SDD Task 5 实现员 ｜ 计划：`docs/superpowers/plans/2026-11-26-dualtrack.md` Task 5
设计：`docs/superpowers/specs/2026-11-26-dualtrack-design.md` G3（mpmath.iv/arb 残区核验）
输入口径：Task 4 报告 §6.3、§7.1（残区收缩为 63 对）

## 0. 结论（先给状态）

| 判据 | 内容 | 结果 |
|---|---|---|
| C0 | 枚举集恰为 $\{1\le n\le9,\ n\le m\le2n+1\}$，63 个互异对，无缺/重/越界 | **PASS** |
| C1 | 每对的 `mpmath.iv` 外向舍入下界 $>0$ | **PASS**（63/63） |
| C2 | 每对的精确有理数区间下界 $>0$（$\gamma$、$\ln m$ 各自独立括界） | **PASS**（63/63） |
| C3 | 200 位 `digamma` 独立求值落在 C2 有理区间内 | **PASS**（63/63） |
| C4 | 负控制：$\gamma\to\gamma+10^{-9}$ 使最紧对的下界转负（测试非空转） | **PASS** |
| 最紧对 | $(n,m)=(9,19)$：$B\ge2.97622303086679025971666168334\times10^{-10}$，$B/F_2\ge3.164251\times10^{-15}$ | — |
| 残区完备性 | **未认证、未声称**：依赖 $m_0(n)$ 显式界 + $N_0(200)$ + Region I 的 (C1)–(C4)（Task 1 G1），三者均未闭 | **不在本任务范围** |

一句话：**63 对残区逐对通过双引擎区间算术正性认证（区间宽度 $\le8.05\times10^{-95}$，比最小下界小约 85 个数量级），但本交付只承接这 63 对，不构成残区分区完备性的证明。**

## 1. 认证结构（可直接审阅）

### 1.1 精确归约：只剩 $\gamma$ 与 $\ln m$ 两个超越量

对整数 $m+k+1$ 有 $\psi(m+k+1)=H_{m+k}-\gamma$。代入 `paper/main.tex` 的 `eq:thm5_identity` 得恒等式（脚本 `exact_A_and_F2` 的 docstring 同步写明）：

$$B_{n,m}=\sum_{k=0}^{n}c_k\Bigl[H_{m+k}-\gamma-\ln m+2H_{n-k}-2H_k\Bigr]
=A_{n,m}-F_{n,m;2}\,(\gamma+\ln m),$$

$$A_{n,m}=\sum_{k=0}^{n}c_k\bigl(H_{m+k}+2H_{n-k}-2H_k\bigr)\in\mathbb Q,\qquad
F_{n,m;2}=\sum_{k=0}^{n}c_k\in\mathbb Q,\qquad
c_k=\binom nk^2\prod_{j=1}^{k}\frac{m+j}{m}\in\mathbb Q .$$

$A_{n,m}$、$F_{n,m;2}$ 用 `Fraction` 精确计算（$m\le19$，$H$ 全部有理），**不含任何浮点**。正性因此等价于对 $\gamma$ 与 $\ln m$ 的两个标量做区间括界。

### 1.2 双引擎括界

1. **主引擎 `mpmath.iv`（80 dps）**：`iv.euler` 与 `iv.log(m)` 均为外向舍入区间，$A,F_2$ 经 `iv.mpf(num)/iv.mpf(den)` 入区间；$B$ 的区间端点由四则运算自动向外扩张（C1）。
2. **独立有理引擎（100 位目标宽度）**（C2）：
   - $\ln m=(a+b)\ln2+2\,\mathrm{atanh}\,z$，$z\le1/3$，几何尾界；$\ln2=2\,\mathrm{atanh}(1/3)$；
   - $\gamma=H_K-\ln K-\frac1{2K}+\sum_{r=1}^{R}\frac{B_{2r}}{2rK^{2r}}+R_R$，$K=400$，$R=40$，用显式余项界
     $|R_R|\le|B_{2R+2}|/\bigl((2R+2)K^{2R+2}\bigr)$（$|B_{2r}(x)|\le|B_{2r}|$ on $[0,1]$ + $f=1/x$ 的 $(2r)!/x^{2r+1}$）。
   实测 $\gamma$ 括号宽度 $3.09\times10^{-100}$；每对 $B$ 的括号宽度最大 $8.05\times10^{-95}$。
3. **独立代码路径交叉核对（C3）**：用 $\psi(m+k+1)$ 直接求 $B$（`mp.dps=200`），确认落在 C2 有理括号内。这是对 1.1 恒等式本身的数值复核，不是同一路径自证。

### 1.3 认证裕度

最小下界 $2.976\times10^{-10}$（$(9,19)$）对比括号宽度 $\le8.05\times10^{-95}$：裕度约 $10^{85}$。因此结论不依赖末位舍入方向；即使 `mpmath.iv` 某端点有若干 ulp 误差，也不改变符号。

### 1.4 非空转与失败测试

- **负控制（C4）**：对最紧对把 $\gamma$ 平移 $+10^{-9}$，有理下界变为 $-9.4057\times10^{-5}<0$。说明 $10^{-9}$ 量级的 $\gamma$ 误差即可被检出，认证不是"任何输入都 PASS"。
- **覆盖失败测试（C0）**：`--self-test` 对 5 种坏列表（缺 1 对、重复、越界 $(1,4)$、含 $n=10$、空集）全部拒绝；并实际以"删去 $(9,19)$"的 62 对跑完整门，在 C0 处抛 `AssertionError: residual coverage FAIL: 1 missing pairs ... count 62 != 63`。这满足计划 Task 5 Step 1–2 的"残区未覆盖即 FAIL"。

## 2. 产物（绝对路径）

- 新脚本：`C:\Users\Lgnatius\Desktop\Euler–Mascheroni\src\verify_thm5_residual.py`（独立新文件，未注册进 `run_all.py` 默认门）
- 新结果：`C:\Users\Lgnatius\Desktop\Euler–Mascheroni\results\thm5_residual_iv.json`（约 50 KB，63 行逐对记录）
- 论文：`C:\Users\Lgnatius\Desktop\Euler–Mascheroni\paper\main.tex`（仅 1 处时态）
- 本报告：`C:\Users\Lgnatius\Desktop\Euler–Mascheroni\docs\superpowers\task-5-report.md`

未触碰：`lean/`、`src/exp*.py`、`src/run_all.py`、其他 `results/` 旧文件、`docs/` 旧报告。

## 3. 论文改动明细

| 位置（当前行） | 改动 |
|---|---|
| 295（Prop `prop:thm5_extreme_beta` 内） | `is verified in exact rational arithmetic` → `has been verified in exact rational arithmetic`（完成时） |

说明：

- 任务书写的 `:267-268` 是 Task 1 评审时的旧行号；Task 4 已使该区域整体位移。当前全文件唯一的字面 `is verified` 在 295 行，已改为完成时；改后 `Select-String "is verified"` 零命中。
- 305 行的 `(verified in \texttt{src/verify\_propB\_uniform.py})` 是括号内分词，不构成"现在时谓语"，未改。

### 3.1 残留时态（修复轮 1/2 已处理，见 §8）

首轮交付时 `paper/main.tex:324` 仍写 `...the interval-arithmetic verification to be delivered in \texttt{src/verify\_thm5\_residual.py}`，与已交付事实不符；当时本任务只授权改 267–268 的时态，故仅记录未改。修复轮已按 Orchestrator 指示改为：

> `...Completeness of this partition remains conditional on the explicit bound for $m_0(n)$ and on the value of $N_0(200)$; the positivity check on the listed pairs is carried out in \texttt{src/verify\_thm5\_residual.py}.`

## 4. 验证（实际输出）

环境：Python 3.14.7，mpmath 1.3.0，MiKTeX pdflatex。

1. `py -3 src/verify_thm5_residual.py --self-test`

```
coverage self-test: all invalid lists rejected = True
  drop_one_pair: rejected=True
  duplicate_pair: rejected=True
  extra_out_of_box: rejected=True
  n_10_included: rejected=True
  empty: rejected=True
full gate rejects an incomplete box: PASS
  reason: residual coverage FAIL: 1 missing pairs, e.g. [(9, 19)]; count 62 != 63
```

2. `py -3 src/verify_thm5_residual.py`

```
wrote ...\results\thm5_residual_iv.json
C0 coverage: 63 pairs exactly {1<=n<=9, n<=m<=2n+1}: PASS
C1 mpmath.iv lower bounds > 0: PASS
C2 exact-rational lower bounds > 0: PASS
C3 digamma value inside rational bracket: PASS
C4 negative control turns negative: PASS
tightest pair n=9, m=19: B_rational_lo = 2.97622303086679025971666168334e-10 (B/F2 lower margin 3.164251e-15)
verdict: PASS (63 pairs only; partition completeness NOT claimed)
```

3. `py -3 src/run_all.py --only paper`

```
[$] paper
  [ok] PASS in 1.7s | pages/pdf ok=True; overfull=0; hyperref-token=0; latex-warn=0; underfull(cosmetic)=2
RESULT: PASS | 1/1 steps ok | failed=0 skipped=0 | wall=1.7s
```

## 5. 诚实边界（不得下游越读）

1. **本认证的论域只有 63 对**。它不证明残区分区完备；完备性仍条件于 $m_0(n)$ 的显式界、$N_0(\beta_0{=}200)$ 的值、Region I 的显式 (C1)–(C4)（Task 1 G1）。JSON 的 `not_claimed` 与 `verdict.scope` 已写死该口径。
2. **未把 $m_0(n)\le2(n+1)$ 当作已证输入**。该数值阈值只用于说明论文所声明的盒子 $m\le2n+1$ 的来源；脚本对 $m_0$ 的正确性不做任何判定。论文 `rem:propB_threshold` 仍为条件 Remark。
3. **未使用**：$r$ 等号、(H)、Lemma A5；未新增 $\gamma/\delta$ 的无理性或超越性声称。
4. **`mpmath.iv` 的可靠性口径**：按 mpmath 文档，`iv` 上下文使用定向舍入。为不把全部重量压在该库上，脚本额外提供**精确有理数括界**（C2）作为第二条独立严格路径；两者下界同号为正，且实测 `iv` 区间包含有理区间（63/63，`all_63_iv_contains_rational = true`）。若只信其一，C2 的有理界本身已足以给出结论（其严格性来自 EM 余项界与 atanh 几何尾界，推导写在脚本 docstring 与 §1.2）。
5. **数值最小对 $(9,19)$ 的相对裕度仅 $3.16\times10^{-15}$ 是 $B/F_2$ 的量级，不是认证精度**。认证精度由约 $10^{-95}$ 的括号宽度给出；两者不可混淆。
6. 未对 $n\ge10$ 的任何点、也未对 $m\ge2n+2$ 的任何点做认证；这些点由（同样未完全闭的）其它分区承接。

## 6. 与计划的偏差（均已记录，非降级）

| 计划文字 | 实际 | 理由 |
|---|---|---|
| 残区核验规模按草案 ≤2000 点设计 | 63 点 | Task 4 已把残区从草案的 $\{n<N_0,1\le\beta<\beta_0\}$ 收缩为 63 对；本任务按 Task 4 报告 §6.3 执行 |
| Interfaces: Consumes Task 1/4 的 $\beta_0/N_0$ | 只把 `N0=10`、`beta0=200` 记为**声明值**写入 JSON；认证只用 $n\le9$ 定盒子 | 不把未证的 $\beta_0/N_0$ 容许性偷渡进证明 |
| Step 3 "mpmath.iv/arb 区间核验" | mpmath.iv（主）+ 精确有理括界（独立）+ 200 位 digamma（交叉） | 增加两条独立路径，不降低标准 |
| 计划未要求失败测试的自动化 | 脚本内置 `--self-test`，并实际以 62 对跑完整门确认 FAIL | 满足 Task 5 Step 1–2 的可复现要求 |

## 7. 建议下一步

1. （修复轮 1/2 已处理，见 §8）324 行交付状态措辞已改为 "is carried out in"。
2. 若要无保留地宣称残区完备：补 $m_0(n)$ 的显式 EM 尾常数（Task 4 §6.2）与 $N_0(200)$（Region II），并收口 Task 1 的 G1。
3. 若审稿要求单一引擎：可直接引用 C2 的精确有理括界（不依赖 `mpmath.iv` 的内部实现），JSON 已把两者分开记录。

---

## 8. 修复轮 1/2（2026-11-26）

### 8.1 逐条修复（对 open findings）

| # | Finding | 处理 | 位置 |
|---|---|---|---|
| 1 | `paper/main.tex` 的 `to be delivered` 与已交付事实不符 | 改写 Remark 末句为「`remains conditional on the explicit bound for m0(n) and on the value of N0(200)`；`the positivity check ... is carried out in src/verify_thm5_residual.py`」。删去原「is the content of ... to be delivered」句法 | `paper/main.tex` 321–324 |
| 2 | 脚本的 EM 余项、atanh 尾界、iv 定向舍入缺可查来源 | 新增 docstring `SOURCES / RETRIEVAL ELEMENTS (retrieved 2026-11-26)` 与模块级 `REFERENCES`；函数 docstring 就地标注 DLMF 式号；JSON 增 `references` 字段 | `src/verify_thm5_residual.py`；`results/thm5_residual_iv.json` |

### 8.2 检索要素（均于 2026-11-26 检索）

| 用途 | 来源（版本化链接） | 条目 |
|---|---|---|
| iv 定向舍入 | `https://mpmath.org/doc/1.3.0/contexts.html#arbitrary-precision-interval-arithmetic-iv` | 文档保证 `f(v) ⊆ f̂(v)`；同页警告「interval arithmetic ... still experimental」；页面标题仍写 1.2.0（站点标注滞后），URL 为 1.3.0 版本路径 |
| iv 实现 | `https://github.com/mpmath/mpmath/blob/1.3.0/mpmath/ctx_iv.py` | 1.3.0 tag 的区间核 |
| EM 余项 | `https://dlmf.nist.gov/2.10.E1`、`https://dlmf.nist.gov/2.10.E8` | DLMF 2.10.1；2.10.8 后正文：余项「bounded in absolute value by the first neglected term ... same sign」 |
| Bernoulli 不等式 | `https://dlmf.nist.gov/24.9.E1` | DLMF 24.9.1：`|B_2n| > |B_2n(x)|`（0<x<1，A&S 23.1.13），用于 `|B_2r(x)| ≤ |B_2r|` on [0,1] |
| atanh/ln 级数 | `https://dlmf.nist.gov/4.6.E4` | DLMF 4.6.4：`ln z = 2 Σ ((z−1)/(z+1))^(2j+1)/(2j+1)`（ℜz≥0，A&S 4.1.27），`z=m` 与 `z=2` 给 `ζ≤1/3` |
| 教材交叉 | `https://dlmf.nist.gov/2.10#iii` | Olver, *Asymptotics and Special Functions* (1997), Ch. 8（DLMF 2.10(iii) 引用） |

口径说明：mpmath 文档自述 iv 仍属 experimental，故认证的**承重路径**是 C2 的精确有理括号（不依赖 `mpmath.iv`）；`mpmath.iv` 仍是任务要求的主引擎与一致性交叉（`all_63_iv_contains_rational = true`）。该口径已写入脚本 docstring、JSON `environment.load_bearing_path` 与 `references`。

### 8.3 复跑（修复后，均 PASS）

1. `py -3 src/verify_thm5_residual.py --self-test`

```
coverage self-test: all invalid lists rejected = True
  drop_one_pair: rejected=True
  duplicate_pair: rejected=True
  extra_out_of_box: rejected=True
  n_10_included: rejected=True
  empty: rejected=True
full gate rejects an incomplete box: PASS
  reason: residual coverage FAIL: 1 missing pairs, e.g. [(9, 19)]; count 62 != 63
```

2. `py -3 src/verify_thm5_residual.py`

```
wrote ...\results\thm5_residual_iv.json
C0 coverage: 63 pairs exactly {1<=n<=9, n<=m<=2n+1}: PASS
C1 mpmath.iv lower bounds > 0: PASS
C2 exact-rational lower bounds > 0: PASS
C3 digamma value inside rational bracket: PASS
C4 negative control turns negative: PASS
tightest pair n=9, m=19: B_rational_lo = 2.97622303086679025971666168334e-10 (B/F2 lower margin 3.164251e-15)
verdict: PASS (63 pairs only; partition completeness NOT claimed)
```

3. `py -3 src/run_all.py --only paper`

```
[$] paper
  [ok] PASS in 1.5s | pages/pdf ok=True; overfull=0; hyperref-token=0; latex-warn=0; underfull(cosmetic)=2
RESULT: PASS | 1/1 steps ok | failed=0 skipped=0 | wall=1.5s
```

4. `Select-String "to be delivered"`：**0 命中**。当前 Remark 末句（322–324）：

> `Completeness of this partition remains conditional on the explicit bound for m0(n) and on the value of N0(200); the positivity check on the listed pairs is carried out in src/verify_thm5_residual.py.`

### 8.4 残余状态（不变）

- 数学结论不变：63 对 C0–C4 全 PASS，最紧对 $(9,19)$ 下界 $2.97622303086679025971666168334\times10^{-10}$。
- 完备性仍未证、仍不声称：$m_0(n)$ 显式界、$N_0(200)$、Region I (C1)–(C4)（Task 1 G1）三项未闭。
- 论文本轮只改 Remark 末句；未改陈述、命题、证明或其他章节。未触碰 `lean/`、`src/exp*.py`、`src/run_all.py`、其他 `results/` 文件。
