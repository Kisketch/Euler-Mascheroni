# Task 3 报告：相位下界引理（保 WvA 等式标题）

日期：2026-11-26 ｜ 执行：SDD Task 3 实现员 ｜ 计划：`docs/superpowers/plans/2026-11-26-dualtrack.md` Task 3

## 0. 结论（先给状态）

| 项 | 结果 |
|---|---|
| 判据「存在显式下界 $\|\cos\Phi_n\|\ge n^{-o(1)}$」 | **FAIL（未建立，非被推翻）→ BLOCKED** |
| 显式下界是否证明 | **否**。可证障碍是数论性的，不是计算量问题（§2.2） |
| `paper/main.tex` 处理 | **已落条件式**：Thm 1(c) 的 $r$ 行降级为 $\ge$；新增 Lemma（相位非退化，含显式假设 (H)）；L133 措辞改为「在 (H) 下不达到」并明示无条件部分只到单侧界 |
| 等式标题 | **仅条件式保留**。无条件等号不成立（详见 §4 的 E4 方向勘误） |
| 一句话状态 | **相位下界未证，r 等式仅在显式 (H) 下成立；Task 3 数学上 BLOCKED，论文已按诚实降级写入** |

本轮未碰 `lean/`、`src/exp*.py`、`src/run_all.py`、其他旧 results 文件。

## 1. 产物（绝对路径）

- `C:\Users\Lgnatius\Desktop\Euler–Mascheroni\paper\main.tex`（改 L122–L163 区段：Thm 1(b) 显式相位式、Thm 1(c) 的 $\ge$、新增 Lemma、L163 措辞）
- `C:\Users\Lgnatius\Desktop\Euler–Mascheroni\src\verify_phase_lb.py`（新脚本，未注册进 `run_all.py`，不影响默认门）
- `C:\Users\Lgnatius\Desktop\Euler–Mascheroni\results\phase_lb_check.json`（新文件，只增不改旧 results）
- 本报告：`C:\Users\Lgnatius\Desktop\Euler–Mascheroni\docs\superpowers\task-3-report.md`

## 2. 判据与证据

### 2.1 判据（脚本头 docstring，先于实现写入）

PASS 需要**显式**下界：显式 $n_0$，且对每个固定 $p\ge2$、每个 $\varepsilon>0$，
$|\cos\Phi_n(1,p)|\ge n^{-\varepsilon}$（$n\ge n_0$）。

- 数值上「多数 $n$ 处 $|\cos|=O(1)$」不算 PASS（$n^{-o(1)}$ 是渐近、任意弱的下界）。
- 单个数值凹陷也不是反例，所以 `result: "FAIL"` 明确标注为 **not established; not refuted**。

### 2.2 为什么无法给出显式下界（结构性障碍）

相位律（草案 (1.6)，本轮已写入论文 `eq:Phi_explicit`）：
$$\Phi_n(1,p)=a n^{(a-1)/a}\sin\frac{2\pi}{a}+\frac{p-2}{2}n^{(a-2)/a}\sin\frac{4\pi}{a}+\frac{\pi}{a}-\frac{\pi}{2}+O\!\left(n^{(a-3)/a}\right).$$

1. 展开只把 $\Phi_n$ 定到**绝对**误差 $O(n^{(a-3)/a})\to\infty$。而 (H) 要求知道 $\Phi_n \bmod \pi$ 到 $n^{-o(1)}$ 的分辨率——信息量差一个发散量，展开原理上不能给出 (H)。
2. 在 $x=1$ 处两个非恒定项的系数 $a\sin(2\pi/a)$、$\frac{p-2}{2}\sin(4\pi/a)$ 是**代数数**（$a$ 为整数，$\sin(2\pi/a)$ 是单位根虚部），常数项是 $\pi$ 的有理倍数。写 $\Phi_n=\xi_n+q\pi+O(n^{(a-3)/a})$（$\xi_n$ 代数），(H) 等价于对 $|\xi_n-m\pi|$、$|m|\asymp n^{(a-1)/a}$ 的**有效下界**。此类「$\pi$ 与代数数的线性型有效下界」没有已知结果（属有效超越性测度范畴）。
3. 因此 (H) 不是可由鞍点展开推出的技术性遗漏，而是独立的开放数论命题；本轮**不伪称已证**。

### 2.3 数值（只作诊断，不作 PASS 证据）

脚本 `src/verify_phase_lb.py` 用 mpmath 60 位、**精确** `loggamma/digamma` 解鞍点（与 `src/exp1_wva_correction.py::exact_saddle_FIp` 同约定，`sign=+1`），扫 $p=2..8$、$n=100,200,400,800,1600$：

- **与 exp1 的一致性**：$n=400$、$p=0..6$ 的 $\cos\Phi$ 与 `results/exp1_wva_correction.json` 的 `cos_phase` 最大差 **$1.49\times10^{-3}$**（差异来源：exp1 用截断 Stirling，本脚本用精确 `loggamma`）。
- **相位残差**：$\Phi_n-(\text{1.6 前两项})$ 与 $n^{(a-3)/a}$ 同量级（比值在 $0.02$–$0.75$），与 E3/E2 的误差阶一致；有限区间，不作收敛断言。
- **最深凹陷**：$|\cos\Phi|=0.0457$（$p=6,n=800$），即该点 $|\cos|\approx n^{-0.461}$。单个凹陷不构成对 $n^{-o(1)}$ 的反例，JSON 中已注明。
- 结论字段：`criterion.result = "FAIL"`、`verdict = "BLOCKED"`、`obstruction` 段落记录上述数论理由。

## 3. 论文改动明细

1. **Thm 1(b)**（原 L122）：补入显式相位式 `eq:Phi_explicit`（即 (1.6)）；增长性陈述加上「沿 $|\cos\Phi_n|\ge n^{-o(1)}$ 的序列」限定。
2. **Thm 1(c)**（原 L126–127）：
   - 误差界 $O(\exp(-a(1-\cos\frac{2\pi}{a})n^{(a-1)/a}(1+o(1))))$ **保持无条件**（包络方向）。
   - $r$ 行由 `=` 改为 `\ge ... (1-o(1))`，并注明等号与 $(1+o(1))$ 在 (H) 下成立。
3. **新增 Lemma（Phase non-degeneracy and the equality case）** `lem:phase_lb`：
   - (i) 无条件包络（`eq:F_envelope`）+ 单侧 $\ge$；
   - (ii) (H) ⇒ 等号及 $(1+o(1))$；
   - (iii) 明写 (H) 不由展开推出，并给出 §2.2 的 $\pi$–代数数线性型障碍，声明未证。
4. **L133 措辞**（现 L163）：由无条件「not attained for any $p\ge2$」改为「**在 (H) 下** not attained」；并明示无条件部分只建立 `eq:r_wva_true` 的单侧界，$p+3$ 常数能否在 $|\cos\Phi_n|$ 指数小的子列上达到 **left open**。

编号影响：Lemma 与 Theorem 共享计数器，故插入了编号 1.2，其后定理自动变成 1.3 起；全文交叉引用均用 `\ref/\eqref`，编译无 undefined reference。

## 4. 重要勘误：草案 §1.8 E4 最后一句方向不成立

E4 正文先给出（正确）
$$r^{(I|p)}(n)\ \ge\ \frac{(p+3)(1-\cos\frac{2\pi}{p+3})}{n^{1/(p+3)}\ln n}(1-o(1)),$$
随后写「但反驳 WvA §5 只需上界方向：$r\le\frac{(p+3)(1-\cos)}{n^{1/a}\ln n}<\frac{p+3}{n^{1/a}\ln n}$，故 L129 的否定结论完全不受影响」。

**这两句不能同时成立**：由 $r=-\ln E/\ln Q$、$E=|F|/F_2$，
- $|F|$ 的**上界**（包络）⇒ $E$ 上界 ⇒ $r$ 的**下界**（即上面那个 $\ge$）；
- 要得到 $r\le \frac{(p+3)(1-\cos)}{n^{1/a}\ln n}$（从而否定 $p+3$ 常数）需要 $|F|$ 的**下界**，即正是 (H)。

所以「L133 的否定结论完全不受影响」**不成立**：WvA 的更大常数 $p+3$ 是否被排除，(H) 是必需的。本轮据此把 L133 改为条件式，而不是沿用 E4 的结论。

> 这与设计文档 G2「r 降级为 $\ge$」一致；但与计划 Task 3 标题「保等式」只能在**条件式**意义上满足。若主线要求无条件保等式/无条件否定 WvA，则 Task 3 应保持 BLOCKED 并按 Gate I 硬门规则处理（不得以措辞绕过）。

## 5. 验证

- `py -3 src/verify_phase_lb.py` → 写出 JSON，打印 `criterion: FAIL ... verdict BLOCKED`（Python 3.14.7 / mpmath 1.3.0，耗时 < 5 s）。
- `py -3 src/run_all.py --only paper` → **PASS**：`overfull=0; hyperref-token=0; latex-warn=0; underfull(cosmetic)=3`。
  - 3 个 underfull 位于 L446、L779–781，均为既有段落（cosmetic，非本轮引入；run_all 不据此判 FAIL）。
- 未运行 `--only lean/experiments`：本轮未触碰 `lean/`、`src/exp*.py`，机器门状态按隔离原则不变。

## 6. 疑虑 / 需裁决

1. **论文标题级声称被条件化**：Thm 1(c) 的等号与 L133 的「not attained」现均为 (H) 下成立。这是数学上唯一诚实的写法，但意味着对 WvA §5 的「correction」在无条件层面只剩单侧界。若主线不接受该降级，需要先证 (H)，或撤下「correction」表述。**需 Orchestrator 明示取哪条。**
2. **$n^{-o(1)}$ 其实强于所需**：要使等号带 $(1+o(1))$，只需 $-\ln|\cos\Phi_n|=o(n^{(a-1)/a})$（远弱于 $n^{-o(1)}$）；否定 $p+3$ 常数只需 $|\cos\Phi_n|\ge \exp(-\delta n^{(a-1)/a})$ 且 $\delta<\cos(2\pi/a)$。放宽后仍未证，但若后续有人做出「相位不指数小」的弱结论，论文可用更弱的显式条件替换 (H)。当前按草案/设计用 $n^{-o(1)}$。
3. **A5 仍 BLOCKED**：本引理不依赖 Lemma A5，也不引用它；Task 2 的 A5 阻塞未因本轮改变。
4. **数值与 exp1 差 $1.5\times10^{-3}$** 已归因于 exp1 的截断 Stirling；若要求 $10^{-6}$ 级一致性，应把 exp1 的 Stirling 换成 `loggamma` 后重跑（会改动 exp1，超出本轮禁改范围）。
5. **`phase_lb_check.json` 的 `max_observed_exponent_c=0.461`** 易被误读为「界被违反」，JSON 中已加 `..._meaning` 说明单点凹陷不算反例；如审阅界面展示该字段，建议同时展示 `result_meaning`。

---

## 7. 修复轮 1/5（2026-11-26，resume）

### 7.1 逐条修复

**Finding 1（阻断，无条件声称残留）→ 已修 5 处**
- 摘要（`main.tex` L44）：删除「true quality exponent … correcting the heuristic」的无条件表述，改为：无条件只得单侧
  $r^{(I|p)}\ge (p+3)(1-\cos\frac{2\pi}{p+3})/(n^{1/(p+3)}\ln n)(1-o(1))$；等号与排除启发式常数 $p+3$ **在显式 (H) 下（Lemma 1.2）**；增长性限定在满足 (H) 的序列。
- 目的 L90：`rigorous asymptotic correction` → `rigorous one-sided asymptotic correction … with the matching two-sided rate established under (H) of Lemma 1.2`。
- 定理标题 L96：`Sharp Asymptotics and Correction …` → **`Sharp Asymptotics and One-Sided Correction of Wolfs--Van Assche §5`**。
- 图注 L446：`Refutation of …` → `One-sided comparison with … (see Lemma 1.2)`，并加一句「排除常数 $p+3$ 在 (H) 下成立，非无条件」；`true saddle limit` 改为 `saddle limit`。
- Remark L419：保留对 WvA 鞍点论证的批评，但补句：「数值比较针对包络与相位 $\Theta_n$ 本身；排除 $p+3$ 是 `eq:r_wva_true` 与 Lemma 1.2(ii) 的条件结论，不是鞍点分析的无条件推论」。

**Finding 2（阻断，JSON 写反）→ 已修并重跑**
`src/verify_phase_lb.py` 中重写：
- `verdict_reason`：明确「无条件只有单侧 $\ge$；等号与排除 WvA 常数 $p+3$ 仅在 (H)（Lemma 1.2）下；**WvA refutation is NOT unconditional**，因为 $r$ 的上界需要 $|F|$ 的下界，进而需要 $|\cos\Phi_n|$ 的下界」。
- `paper_action.line_133_change`：改为「`not attained` 仅在 (H) 下；无 (H) 时只建立单侧界，$p+3$ 在 $|\cos\Phi_n|$ 指数小的子列上是否可达 left open」。
- 另将 `criterion.target` 改为量词显式式（见 Finding 4），`obstruction.resolution_needed` 同步。
- 重跑脚本再生 `results/phase_lb_check.json`。

**Finding 3（重要，L416 收口）→ 已修**
证明收口拆为两句：
1. `Dividing (eq:FIp_asymp) by (eq:F2_asymp) gives, unconditionally, the one-sided bound in (eq:r_wva_true);`
2. `under hypothesis (H) the same division gives the matching equality, which is Lemma 1.2(ii).`
并把前文 `producing … and sub-exponential growth` 改为「产生 `eq:FIp_asymp`；增长性沿满足 (H) 的序列」。

**Finding 4（重要，(H) 量词）→ 已修**
Lemma 1.2 中 (H) 由 `n^{-o(1)}` 改为量词显式：
$$\textbf{(H)}\quad \forall\varepsilon>0\ \exists N=N(\varepsilon,p,x)\ \forall n\ge N:\ |\cos\Phi_n(x,p)|\ge n^{-\varepsilon}.$$
`p` 的全称位置由 Lemma 开头 `Fix p ≥ 2 and x > 0` 固定（$N$ 可依赖 $p,x$）。Thm 1(b) L131 与 Lemma (iii) 的 `n^{-o(1)}` 措辞同步改为引用 (H) / $n^{-\varepsilon}$。

**Finding 5（E4 勘误固化）→ 已修**
所有涉及 WvA 否定的位置（L44 摘要、L90 目的、L96 标题、L163、L419 remark、L446 图注）均改为条件式并指向 `lem:phase_lb(ii)` / `eq:phase_hyp`；无一处再称「无条件否定 WvA」。

### 7.2 修复后验证（命令 + 输出）

1. `py -3 src/verify_phase_lb.py`
```
wrote C:\Users\Lgnatius\Desktop\Euler–Mascheroni\results\phase_lb_check.json
validation max |diff| vs exp1 json: 1.49e-03
min |cos Phi| in scan: 0.045733 at p=6, n=800
criterion: FAIL (no explicit lower bound) -> verdict BLOCKED
```
JSON 关键字段复核：
```
criterion.target = for every fixed p >= 2 and every eps > 0 there is N = N(eps,p) such that
                   |cos Phi_n(1,p)| >= n^{-eps} for all n >= N
verdict = BLOCKED
paper_action.line_133_change = refutation stated conditionally: 'not attained' only under (H);
                   without (H) only the one-sided bound is established and attainability of p+3
                   along exponentially small |cos Phi_n| subsequences is left open
```

2. `py -3 src/run_all.py --only paper`
```
[$] paper
  [ok] PASS in 1.5s | pages/pdf ok=True; overfull=0; hyperref-token=0; latex-warn=0; underfull(cosmetic)=2
RESULT: PASS | 1/1 steps ok | failed=0 skipped=0 | wall=1.5s
```
3. 交叉检查：`grep -n "refut\|not attained\|correcting\|true quality" paper/main.tex` 仅命中 L163 的**条件式** `not attained` 与 L96/L446 的 `One-Sided` 标题；无无条件否定残留。
4. 未触碰 `lean/`、`src/exp*.py`、`src/run_all.py`；本轮文件改动仍限于 `paper/main.tex`、`src/verify_phase_lb.py`、`results/phase_lb_check.json`、本报告。

### 7.3 残余状态

- 数学状态不变：**BLOCKED**（(H) 未证）。
- 论文所有 WvA 相关声称现与 L163 一致：无条件单侧 $\ge$；等号与排除 $p+3$ 仅在 (H) 下。
- underfull 从 3 降为 2（重写图注消除了 L446 处的 cosmetic 提示）；两处均位于既有段落，不影响 PASS。

