# Dualtrack Hard-Route Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 以硬路线闭环 Gate I 并交付自审 bench

**Architecture:** 主线切 1D 乘积核重写 §5.2，硬证 A5/相位/一致 Region III，残区区间算术全闭；副线 Lean 补 Q 自然性 + bench 自审，三者写作用域隔离。

**Tech Stack:** LaTeX (MiKTeX pdflatex), Lean 4.36.0 Core Init, Python 3.14 + mpmath 1.3.0 + SymPy 1.14.0

**Spec:** `docs/superpowers/specs/2026-11-26-dualtrack-design.md`（补丁源：`docs/sprint1_theorem5_positivity_draft.md §9`、`docs/sprint1_theorems1-4_closure_draft.md §6`）

## Global Constraints
- 科学诚实：γ、δ 各自无理性/超越性仍开放；全程 r(n)→0<1，不推无理性。
- `paper/main.tex` 仅主线任务写；`lean/` 仅 Lean 任务写；不改 `src/exp*.py`；`src/run_all.py` 接口冻结。
- 机检门：pdflatex 零 Overfull/零 hyperref、lean exit 0 零sorry、`run_all.py --only paper/lean` PASS。
- 硬通过：机器三绿 + 数学 G1–G3 全闭；残区失败即阻塞，不降级投稿。

## Review Focus
- A5 相消在 Stokes 段外是否漏项：期望主项外余项一致可控，否则 Thm1(b) 条件化。
- |cosΦ| 下界在 n^{(a-3)/a} 相位不确定下是否成立：期望显式 n^{-o(1)} 下界，否则 r 退回 ≥。
- C_n>0 对小 n 是否一致：期望一般 n 代数律，否则 Region III 仍有洞。
- β≥β0 无上界一致性：期望余项与 β 无关，否则 Thm5(b) 假设回退 o(n^2)。
- bench 阈值误报：期望分母/GCD/r 三阈值与 paper 声明一致，否则自审无意义。

---

### Task 1: §5.2 切 1D 重写 + Thm5 分区

**Files:**
- Modify: `paper/main.tex:196-217` (Eq.196 拆分 + Thm5(a)/(b) 假设改 β≥β0)
- Modify: `paper/main.tex:536-571` (§5.2 换 W_n/s*/c_n 1D 路线，删 2D Hessian，改小节标题)
- Modify: `paper/main.tex:44` + 摘要 (去“2D”字样，改分区表述)

**Interfaces:**
- Consumes: `docs/sprint1_theorem5_positivity_draft.md §9.1-§9.3` 补丁文本
- Produces: 分区后 Thm5 陈述（后续 Task 5 引用 β0/N0 数值）

- [ ] **Step 1: 粘贴补丁后跑纸 lane 验证**
- [ ] **Step 2: 跑验证** Run: `python src/run_all.py --only paper` Expected: PASS (overfull=0; hyperref=0)
- [ ] **Step 3: 提交** (git 非仓库则跳过，记录改动文件清单)

### Task 2: Lemma A5 硬门控（R1/R2 二选一）

**Files:**
- Modify: `paper/main.tex:296-332` (Thm1 全局段，Lemma A5 + 收口)
- Test: `results/logs/a5_check.log` (R1 主项复算 / R2 Zeilberger 阶数=5 证书)

**Interfaces:**
- Consumes: `docs/sprint1_theorems1-4_closure_draft.md §1.6` R1/R2
- Produces: A5 引理编号（Task 3 相位引理引用鞍点框架）

- [ ] **Step 1: 写失败判据**（R1 主项未写出 / R2 阶数≠5 即 FAIL）
- [ ] **Step 2: 跑判据确认 FAIL**
- [ ] **Step 3: 实现 R1 或 R2 最小闭环**
- [ ] **Step 4: 跑判据确认 PASS**
- [ ] **Step 5: 记录所选路线与止损证据**

### Task 3: 相位下界引理（保 WvA 等式标题）

**Files:**
- Modify: `paper/main.tex:122-133` (Thm1(c) + L133措辞，r等号保留条件 |cosΦ|≥n^{-o(1)})
- Test: 数值相位扫描脚本（新文件 `results/phase_lb_check.json` 只增不改旧 results）

**Interfaces:**
- Consumes: Task 2 鞍点框架；`docs/sprint1_theorems1-4_closure_draft.md §1.8 E3-E4`
- Produces: 相位下界引理编号

- [ ] **Step 1: 写失败测试**（无显式下界即 FAIL）
- [ ] **Step 2-4: 实现 + 验证 + 记录**

### Task 4: Region III n 一致证明

**Files:**
- Modify: `paper/main.tex` Prop B 区（C_n>0 + m^{-(n+1)}律一般 n）
- Test: `results/propB_uniform_check.json`（N0 以下抽查 + C_n 符号）

**Interfaces:**
- Consumes: Task 1 的 β0/N0；`docs/sprint1_theorem5_positivity_draft.md §4`
- Produces: N0 数值（Task 5 残区输入）

- [ ] **Step 1-4: 判据 FAIL→实现→PASS**
- [ ] **Step 5: 若需 CAS，记录 sympy 无 Zeilberger 的替代方案**

### Task 5: 残区区间算术全闭

**Files:**
- Create: `src/verify_thm5_residual.py`（独立新文件，不进 run_all 默认门）
- Test: `results/thm5_residual_iv.json`

**Interfaces:**
- Consumes: Task 1/4 的 β0/N0
- Produces: Gate I 数学全闭证据

- [ ] **Step 1: 写失败测试**（残区未覆盖即 FAIL）
- [ ] **Step 2: 跑测试确认 FAIL**
- [ ] **Step 3: 实现 mpmath.iv/arb 区间核验**
- [ ] **Step 4: 跑测试确认 PASS**

### Task 6: Lean Q 自然性收尾

**Files:**
- Modify: `lean/EulerApproximants.lean`（补 Q∈ℕ，Frac 框架内）
- Modify: `docs/wp1_3_lean_notes.md`

**Interfaces:**
- Consumes: 现有 Frac/IsInt 链
- Produces: 新增定理 axioms 清单

- [ ] **Step 1: 跑 lean 确认基线** Run: `lean lean/EulerApproximants.lean` Expected: exit 0
- [ ] **Step 2-4: 实现 + 复验 exit 0 + #print axioms 无 sorryAx**

### Task 7: bench 自审模式

**Files:**
- Create: `src/gamma_approx_bench.py`（只读 exp1-5，分母/GCD/r 三检查）
- Test: `results/bench_self_audit.json`

**Interfaces:**
- Consumes: `src/run_all.py` 阈值口径，`results/exp5_gompertz_barriers.json` GCD 诊断
- Produces: 自审 PASS/FAIL 汇总

- [ ] **Step 1: 写失败测试**（阈值与 paper 不一致即 FAIL）
- [ ] **Step 2-4: 实现 + 验证**
