# Task 6 报告：Lean `Q_{n,m} ∈ ℕ` 自然性收尾

日期：2026-11-26 ｜ 执行：SDD Task 6 实现员 ｜ 计划：`docs/superpowers/plans/2026-11-26-dualtrack.md` Task 6
设计：`docs/superpowers/specs/2026-11-26-dualtrack-design.md` 副线「补 Q∈ℕ 自然性（现有 Frac 框架内，无需 Mathlib）」

## 0. 结论

| 判据 | 内容 | 结果 |
|---|---|---|
| C0 | 基线复跑 `lean lean/EulerApproximants.lean` | **PASS**（exit 0，949 行） |
| C1 | 新增 `Frac.IsNat` 自然性谓词与闭合引理，不引 Mathlib、不加自定义 axiom | **PASS** |
| C2 | `Qnm_isNat : IsNat (S_{n,m,M}·F_{n,m;2})`，即 `Q_{n,m} ∈ ℕ` | **PASS** |
| C3 | 复跑 exit 0、零 warning、无 `sorryAx` | **PASS**（1111 行，约 2.3 s） |
| C4 | `grep "sorry\|^\s*axiom"` 仅命中头部 2 行注释，无实际 `sorry`/`axiom` | **PASS** |
| C5 | `docs/wp1_3_lean_notes.md` 同步（结论/设计/清单/公理表/验证/未闭环/导航） | **PASS** |

一句话：**在既有 `Frac` 框架内把 `Q_{n,m}=S_{n,m,M}F_{n,m;2}` 从「整数」收紧为「自然数」，给出显式 `Nat` 见证，未引入 Mathlib、未使用 `sorry`、未新增自定义 axiom。**

## 1. 基线（Step 1）

```
> C:\Users\Lgnatius\.elan\bin\lean.exe lean\EulerApproximants.lean
EXIT=0   （949 行，约 2.1 s）
```

环境：Lean 4.36.0, commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9, win32 x86_64。

## 2. 实现（Step 2–3）

### 2.1 建模选择

```lean
def IsNat (x : Frac) : Prop := ∃ q : Nat, x.num = (x.den : Int) * (q : Int)
```

- 用 **`Nat` 见证**而非 `0 ≤ x.num`，避免引入 `Int` 序理论；闭合证明只做 `Nat` 加法/乘法与 `Int` 环恒等式。
- Lean 4.36 中 `Nat → Int` 的强制转换对 `+`、`*` 是 definitional（`rfl` 可证），因此无需 Core 中不存在的 `Nat.cast_add/mul`。
- `IsNat.toIsInt` 证明自然性强于原 `IsInt`，既有清分链零修改。

### 2.2 新增定理（`Frac` 命名空间）

```lean
IsNat.toIsInt
isNat_zero / isNat_ofNat
isNat_add / isNat_mul / isNat_scale
isNat_scale_scale / isNat_scale_congr / isNat_scale_add / isNat_scale_sumTo
natOver_cleared_nat {a b c} (hb : 0 < b) (hbc : b ∣ c) : IsNat (scale c (natOver a b hb))
natOver_scale_self_nat {a b} (hb : 0 < b) : IsNat (scale b (natOver a b hb))
```

### 2.3 `F_{n,m;2}` 与 `Q` 的自然性

```lean
f2Term_cleared_nat {n m k} (hm : 0 < m) (hkn : k ≤ n) :
  IsNat (scale (m^n) (f2Term n m k hm))
Fnm2_cleared_m_nat {n m} (hm : 0 < m) :
  IsNat (scale (m^n) (Fnm2 n m hm))
Fnm2_cleared_nat {n m M} (hm : 0 < m) :
  IsNat (scale (Sfac n m M) (Fnm2 n m hm))
def Qnm (n m M : Nat) (hm : 0 < m) : Frac := scale (Sfac n m M) (Fnm2 n m hm)
Qnm_isNat {n m M} (hm : 0 < m) : IsNat (Qnm n m M hm)
```

### 2.4 非空转抽查

```lean
example : (Qnm 1 2 0 (by decide)).num = 20 := by decide
example : (Qnm 1 2 0 (by decide)).den = 2  := by decide
```

`Q_{1,2,0} = 2^0·2^1·d_2·(1+3/2) = 4·5/2 = 10`，以 `20/2` 呈现；分母非 1，说明 `Qnm_isNat` 不是定义使然。

## 3. 验证（Step 4，实际输出）

```
> C:\Users\Lgnatius\.elan\bin\lean.exe lean\EulerApproximants.lean
EXIT=0
```

- 行数 **1111**；编译约 **2.29 s**（单文件、无 Mathlib、无 `.olean` 依赖）。
- 输出中 **零** `error` / `warning` / `sorryAx`。
- `grep "sorry|^\s*axiom"` 命中仅第 15、24 行头部注释（原文告示），无实际 `sorry`/`axiom`。

### 3.1 新增定理 `#print axioms`

```
'EulerApproximants.Frac.isNat_add'          depends on axioms: [propext]
'EulerApproximants.Frac.isNat_mul'          depends on axioms: [propext]
'EulerApproximants.Frac.isNat_scale_sumTo'  depends on axioms: [propext]
'EulerApproximants.Frac.natOver_cleared_nat' depends on axioms: [propext]
'EulerApproximants.Fnm2_cleared_nat'        depends on axioms: [propext, Quot.sound]
'EulerApproximants.Qnm_isNat'               depends on axioms: [propext, Quot.sound]
```

均为 Lean 内核/核心库自带公理（`propext`、`Quot.sound`）；**无 `sorryAx`，无自定义 `axiom`**。既有定理公理依赖不变（见 `docs/wp1_3_lean_notes.md` §4）。

## 4. 产物（绝对路径）

- 修改：`C:\Users\Lgnatius\Desktop\Euler–Mascheroni\lean\EulerApproximants.lean`（949 → 1111 行）
- 修改：`C:\Users\Lgnatius\Desktop\Euler–Mascheroni\docs\wp1_3_lean_notes.md`
- 本报告：`C:\Users\Lgnatius\Desktop\Euler–Mascheroni\docs\superpowers\task-6-report.md`

未触碰：`paper/`、`src/`、`figures/`、`results/`、其他 docs 旧报告。

## 5. 诚实边界

1. 本任务只补 **`Q` 的自然性**。`F_{n,m;1}` 含负系数组合，天然只到 `IsInt`，未声称自然性。
2. `κ* = 3ln(1+√3)` 的对数步骤、包络定理/Vieta 复分析前提仍未闭环，需 Mathlib；本任务未触碰。
3. `IsNat` 只断言分子是分母的非负整数倍，不化简 `Frac`；这与既有「未归一对 + 交叉相乘」模型一致。
4. 计划 Task 6 未要求新增数值门槛；抽查 `Q_{1,2,0}=20/2` 仅为反空转证据，非定理的证明输入。
