# WP1.3 — Lean 4 形式化备注（审计 A6 / Stage V Tier 1）

**结论（先说）**
1. 已完成审计 A6 的两项 Tier-1 目标，均在 `lean/EulerApproximants.lean` 内、零 `sorry`、零自定义 `axiom`：
   - (a) 从「自然数整除核心」升级到**有理有限和对象 + 完整清分定理**：`S_{n,m,M}·F_{n,m;2} ∈ ℤ`、`S_{n,m,M}·F_{n,m;1} ∈ ℤ`、`S_{n,m,M}·(F_{n,m;1} − κ L_M F_{n,m;2}) ∈ ℤ`，其中 `S_{n,m,M} = 2^M m^n d_m`、`L_M = Σ_{j=1}^M 1/(j 2^j)`。
   - (b) Theorem 4 的**无理数无关纯代数部分**在环 `ℤ[√3]` 内形式化：`z₀*`/`c*` 的二次方程、`c* = 3z₀*`、Vieta 乘积 `|z₁*|² = 3`、`4Im(z₁*)² = 6√3`、`(1+√3)³ = 10+6√3`、`2(1+√3)(2+√3) = (1+√3)³`。
   - (c) **`Q_{n,m} ∈ ℕ` 自然性已在同一 `Frac` 框架内闭环**（不引 Mathlib）：新增 `Frac.IsNat` 谓词与 `isNat_add/mul/scale_*` 闭合引理，最终 `Qnm_isNat : IsNat (S_{n,m,M}·F_{n,m;2})`；给出显式 `Nat` 见证，强于 `IsInt`。
2. 验证：`lean.exe lean/EulerApproximants.lean` → **exit code 0**，1111 行，约 **2.3 s**，零 warning；`#print axioms` 显示新增定理最多依赖 `propext / Quot.sound / Classical.choice`（见 §4 表）。
3. 未闭环：`κ* = 3ln(1+√3)` 的对数步骤、包络定理/Vieta 的复分析前提——均需 Mathlib（Real.log / Complex / 场引理），已列为 Tier 2（§6），**未**用任何 axiom 糊弄。`Q∈ℕ` 已不再是缺口。

---

## 1. 作用域与改动

| 文件 | 状态 | 说明 |
|---|---|---|
| `lean/EulerApproximants.lean` | 修改（只增不改） | 结尾追加 §「A minimal rational layer」…「Theorem 4 代数核」及 Task 6 的 `IsNat`/`Qnm` 层，共约 727 行；原 368 行（`prime_pow_dvd_binom`、`prime_pow_dvd_fact_lcm`、`universal_clearing_Bnm`、`universal_clearing_Gnmp`）逐字保留 |
| `docs/wp1_3_lean_notes.md` | 新建（本 lane 专属） | 本文档 |

未触碰 `paper/`、`src/exp*.py`、`figures/`、`results/`。

---

## 2. 设计决策（为什么这样建模）

### 2.1 不用 Core Lean 的 `Rat`（实测证据）
`Init.Data.Rat` 提供 `Rat`、`Rat.mul/add/inv/div/divInt/normalize`、`mul_comm/mul_assoc/add_comm/add_assoc/add_mul/mul_add/one_mul/mul_one/div_def/mul_inv_cancel/inv_mul_cancel/add_left_cancel`。
但**缺少**：`Nat.cast_add`、`Nat.cast_mul`、`Nat.cast_pow`、`Rat.instSemiring/Ring/Field`、`Rat.mul_left_cancel`、`norm_num`（以上均在 v4.36.0 下实测报 `unknownIdentifier` / `unknown tactic`）。
后果：对符号 `Nat` 做 `(↑(a*b) : Rat) = ↑a * ↑b` 这类提升无法自动化，逐项清分证明会退化成长串手工重写。

### 2.2 采用「未归一化有理数对 + 整除即整数」模型
```lean
structure Frac where num : Int; den : Nat; den_pos : 0 < den
def IsInt (x : Frac) : Prop := ∃ z : Int, x.num = (x.den : Int) * z
```
- 值 `num/den` 属于 ℤ **当且仅当** `IsInt`（取 `z = num/den`）；不引入商类型、不需要等价类。
- 有限和用**交叉相乘**累加（`sumTo`）：分母真的相乘，因此「和是整数」**不是定义使然**，需要逐项清分。
- 标量清晰的四条桥接引理：`isInt_add`、`isInt_mul`、`isInt_smul`、`isInt_scale_{scale,add,smul,mul}`；标量对齐用 `isInt_scale_congr`（避免在 `Frac` 项上做 `Nat` 重写的不可判等麻烦）。
- 分母非零证明是 `Prop` 字段，两个仅在其实参上不同的 `Frac` **不是** defeq，因此证明中统一用 `unfold` 让目标与引理命中同一表达式。

### 2.3 调和数：显式整数模型 + 表示无关性
- `harmNum D N = Σ_{j<N} D/(j+1)`（`Nat`），即 `D·H_N` 在公分母 `D` 下的值。
- `harmNum_consistent`：若每个 `j ≤ N` 同时整除 `D`、`D'`，则 `D'·harmNum D N = D·harmNum D' N`（即 `harmNum D N / D` 与 `D` 无关）。这是唯一需要「表示无关」的地方，用交叉相乘的 `Nat` 恒等式表达，无需 ℚ。
- `HFrac N = Σ_{j<N} 1/(j+1)`（真·有理和），`harmonic_cleared : (∀ j<N, j+1 ∣ D) → IsInt (scale D (HFrac N))`，特例 `factorial_harmonic_isInt : N!·H_N ∈ ℤ`（复用既有 `dvd_fact_of_le`）。

### 2.4 `F_{n,m;1}` 的调和因子如何保持「忠实」
`F_{n,m;1}` 的通项含 `H_{m+k}`，而 `d_m` 只清到 `m`。忠实做法：调和因子取
`f1Harm = harmNum (C(m+k,k)·k!·d_m) N / d_m`（分子是整数 `harmNum`，故 `Frac` 只需 `d_m` 作分母）。
其合法性由 `f1Harm_legit` 保证：`universal_clearing_Bnm` 给出 `j ∣ C(m+k,k)·k!·d_m`（`j ≤ m+k`），
故 `harmNum(D,N)/D = H_N`，从而 `f1Harm` 的值确为 `C(m+k,k)·k!·H_N`（乘上 `C(n,k)²/m^k` 即通项）。

### 2.5 关于 `n ≤ m` 的诚实披露
`Fnm1_cleared`、`Pnm_cleared` 保留假设 `n ≤ m`（论文前提），但**证明中未使用**（签名前缀 `_hnm`）：
清分只需要 `k ≤ n`（`m^k ∣ m^n`）与 `d_m` 自身的整除性。`n ≤ m` 只对 `f1Harm_legit` 的忠实性必要。
两类事实分开陈述，避免把「不需要的前提」伪装成用到了。

### 2.6 自然性采用 `Nat` 见证，不引入 `Int` 序理论
`Q∈ℕ` 若写成 `0 ≤ x.num` 会依赖 `Int` 的序引理；本文件改用
`IsNat x := ∃ q : Nat, x.num = x.den · q`：
- `add`/`mul`/`scale`/`sumTo` 的闭合全部给出**显式 `Nat` 见证**（`qx+qy`、`qx·qy`、`c·q`），只做 `Nat` 加法/乘法与 `Int` 环恒等式；
- `Nat → Int` 的强制转换在 Lean 4.36 中对 `+`、`*` 是 definitional（`rfl` 可证），因此证明无需 `Nat.cast_add/mul`（Core 中不存在）；
- `IsNat.toIsInt` 说明自然性严格强于原有 `IsInt`，与原清分链兼容，不修改任何既有定理。

---

## 3. 新增定理清单（签名即文档）

### 3.1 有理层（`Frac`）
```lean
isInt_zero / isInt_ofNat / isInt_smul / isInt_add / isInt_neg / isInt_mul
isInt_scale_scale / isInt_scale_congr / isInt_scale_add
isInt_scale_smul / isInt_scale_mul / isInt_scale_sumTo
natOver_cleared   {a b c} (hb : 0 < b) (hbc : b ∣ c) : IsInt (scale c (natOver a b hb))
natOver_scale_self {a b} (hb : 0 < b) : IsInt (scale b (natOver a b hb))
lcmUpto_pos : 0 < lcmUpto m      one_le_lcmUpto : 1 ≤ lcmUpto m
```

### 3.2 调和清分
```lean
harmNum_consistent {D D' N} :
  (∀ j, j < N → (j+1) ∣ D) → (∀ j, j < N → (j+1) ∣ D') → D' * harmNum D N = D * harmNum D' N
harmonic_cleared {D N} (h : ∀ j, j < N → (j+1) ∣ D) : IsInt (scale D (HFrac N))
factorial_harmonic_isInt (N) : IsInt (scale (fact N) (HFrac N))
```

### 3.3 `F_{n,m;2}`
```lean
f2Term_cleared {n m k} (hm : 0 < m) (hkn : k ≤ n) : IsInt (scale (m^n) (f2Term n m k hm))
Fnm2_cleared_m {n m} (hm : 0 < m) : IsInt (scale (m^n) (Fnm2 n m hm))
Fnm2_cleared  {n m M} (hm : 0 < m) : IsInt (scale (Sfac n m M) (Fnm2 n m hm))
```

### 3.4 `F_{n,m;1}` 与 `L_M`
```lean
f1Harm_legit {n m k N} (hkn : k ≤ n) (hnm : n ≤ m) (hN : N ≤ m+k) :
  ∀ j, j < N → (j+1) ∣ binom (m+k) k * fact k * lcmUpto m
f1Term_cleared {n m M k N} (hm : 0 < m) (hkn : k ≤ n) :
  IsInt (scale (Sfac n m M) (f1Term n m k N hm))
Fnm1_cleared {n m M} (hm : 0 < m) (_hnm : n ≤ m) : IsInt (scale (Sfac n m M) (Fnm1 n m hm))
Lfrac_cleared {M m} (hMm : M ≤ m) : IsInt (scale (2^M * lcmUpto m) (Lfrac M))
```

### 3.5 最终清分定理（论文的 `P_{n,m}`）
```lean
Pnm_cleared {n m M} (hm : 0 < m) (_hnm : n ≤ m) (hMm : M ≤ m) (κ : Int) :
  IsInt (scale (Sfac n m M) (Pnm n m M hm κ))
```
其中 `Pnm = F_{n,m;1} − κ·L_M·F_{n,m;2}`（`κ : Int` 为论文中 `L_M` 前的整系数）。

### 3.6 `Q_{n,m} ∈ ℕ` 自然性层（Task 6，无 Mathlib）
```lean
def IsNat (x : Frac) : Prop := ∃ q : Nat, x.num = x.den · q
IsNat.toIsInt
isNat_zero / isNat_ofNat
isNat_add / isNat_mul / isNat_scale
isNat_scale_scale / isNat_scale_congr / isNat_scale_add / isNat_scale_sumTo
natOver_cleared_nat {a b c} (hb : 0 < b) (hbc : b ∣ c) : IsNat (scale c (natOver a b hb))
natOver_scale_self_nat {a b} (hb : 0 < b) : IsNat (scale b (natOver a b hb))
f2Term_cleared_nat {n m k} (hm : 0 < m) (hkn : k ≤ n) : IsNat (scale (m^n) (f2Term n m k hm))
Fnm2_cleared_m_nat {n m} (hm : 0 < m) : IsNat (scale (m^n) (Fnm2 n m hm))
Fnm2_cleared_nat {n m M} (hm : 0 < m) : IsNat (scale (Sfac n m M) (Fnm2 n m hm))
def Qnm n m M hm : Frac := scale (Sfac n m M) (Fnm2 n m hm)
Qnm_isNat {n m M} (hm : 0 < m) : IsNat (Qnm n m M hm)
```
`Q_{1,2,0} = 4·(5/2) = 10` 以 `20/2` 呈现（`example` 用 `decide` 验证），分母非 1，说明 `Qnm_isNat` 非定义使然。

### 3.7 Theorem 4 代数核（`ZS3` = ℤ[√3]，`u = 2z₀* = 3−√3`，`cstar2 = 2c* = 9−3√3`）
```lean
mul_comm'            -- 环乘法交换（非 decide，符号证明）
u_sq                 : u·u = 12 − 6√3
u_quadratic          : u² − 6u + 6 = 0            (⇔ z₀*² − 3z₀* + 3/2 = 0)
cstar2_sq            : (2c*)² = 108 − 54√3
cstar2_quadratic     : (2c*)² − 18(2c*) + 54 = 0  (⇔ 2c*² − 18c* + 27 = 0)
cstar_eq_three_u     : 3·u = 2c*                   (c* = 3z₀*)
vieta_norm           : u·3 = 2c*                   (z₀*·|z₁*|² = c*, |z₁*|² = 3)
cubic_at_optimum     : u³ = 3u(2−u)²               (z³ = c(1−z)² @ c = 3z₀)
norm_pair            : (2−√3)(2+√3) = 1
u_ratio              : u(1+√3) = 2√3               (z₀* = √3/(1+√3))
one_minus_z_sq       : (2−2z₀*)² = 2(2−√3)         (⇔ (1−z₀*)² = (2−√3)/2)
four_minus_two_z     : 4 − 2z₀* = 1+√3
four_im_sq           : 12 − u² = 6√3               (⇔ 4·Im(z₁*)² = 6√3)
kappa_algebraic      : (1+√3)³ = 10 + 6√3
kappa_ratio          : 2(1+√3)(2+√3) = (1+√3)³
```

### 3.8 定义正确性抽查（`decide`，非定理）
```lean
(Fnm2 1 2).num = 5  ∧ .den = 2        -- F_{1,2;2} = 1 + 3/2 = 5/2
(Fnm2 2 2).num = 80 ∧ .den = 8        -- F_{2,2;2} = 1 + 6 + 3 = 10
(HFrac 2).num = 3 ∧ .den = 2          -- H_2 = 3/2
harmNum 2 2 = 3 ; harmNum 6 2 = 9     -- 6·3 = 2·9（表示无关性实例）
(Qnm 1 2 0).num = 20 ; .den = 2        -- Q_{1,2,0} = 4·5/2 = 10，呈现为 20/2
```
`F_{1,2;2}` 的分母是 2 而非 1，说明 `IsInt` 结论**不是**定义使然，清分因子确实起作用；`Q_{1,2,0}` 同理。`Qnm_isNat` 给出 `20 = 2·10` 的显式 `Nat` 见证。

---

## 4. 公理依赖（`#print axioms` 实测，v4.36.0）

| 定理 | 依赖 |
|---|---|
| `prime_pow_dvd_binom`, `prime_pow_dvd_fact_lcm` | `propext, Quot.sound` |
| `universal_clearing_Bnm`, `universal_clearing_Gnmp` | `propext, Classical.choice, Quot.sound` |
| `harmNum_consistent`, `harmonic_cleared`, `f2Term_cleared` | `propext` |
| `factorial_harmonic_isInt`, `Fnm2_cleared_m`, `Fnm2_cleared`, `f1Term_cleared`, `Fnm1_cleared`, `Lfrac_cleared`, `Pnm_cleared` | `propext, Quot.sound` |
| `Frac.isNat_add`, `Frac.isNat_mul`, `Frac.isNat_scale_sumTo`, `Frac.natOver_cleared_nat` | `propext` |
| `Fnm2_cleared_nat`, `Qnm_isNat` | `propext, Quot.sound` |
| `f1Harm_legit` | `propext, Classical.choice, Quot.sound`（继承 `universal_clearing_Bnm`） |
| `ZS3.mul_comm'` | `propext` |
| 全部 `ZS3.*` 具体恒等式（`u_quadratic`, `cstar2_quadratic`, `vieta_norm`, `cubic_at_optimum`, `four_im_sq`, `kappa_algebraic`, `kappa_ratio`, …） | **无公理** |

说明：三条公理都是 Lean 4 内核/核心库自带的（`propext` 由 `omega`/`simp` 类重写引入，`Quot.sound` 由 `omega`/`decide` 引入，`Classical.choice` 仅出现在原有 `exists_prime_factor` 的 `Classical.byContradiction`）。文件中**不存在** `sorryAx`，也不存在任何 `axiom` 声明（`Select-String '\bsorry\b|^\s*axiom '` 仅命中注释文本）。

---

## 5. 验证命令与结果（可复现）

```
> C:\Users\Lgnatius\.elan\bin\lean.exe lean\EulerApproximants.lean
... #print axioms 输出（§4 表）
EXITCODE=0
```
- 行数 1111；编译约 2.3 s（单文件、无 Mathlib、无 `.olean` 依赖）。
- 无 warning（`unusedVariables` 亦无）；`grep -n "sorry\|^\s*axiom"` 仅命中头部两行注释，无实际 `sorry`/`axiom`。
- 环境：Lean 4.36.0, commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9, win32 x86_64；命令 `C:\Users\Lgnatius\.elan\bin\lean.exe`。

---

## 6. 未闭环事项与 Tier 2 计划（不强行做）

`Q_{n,m} = S·F_{n,m;2} ∈ ℕ` 已在 Task 6 闭环（§3.6），下列为剩余未闭环项。

| # | 未闭环项 | 原因 | Tier 2 依赖 |
|---|---|---|---|
| 1 | `κ* = ln(10+6√3) = 3ln(1+√3)` | 需 `Real.log`；代数核 `(1+√3)³ = 10+6√3` 已完成 | Mathlib: `Real.log`, `Real.sqrt`, `Real.log_pow` |
| 2 | 包络定理 `dκ₀/dc = (z₀ − Re z₁)/c`、Vieta 三根分解、鞍点渐近 | 复分析/实分析（`W_c`、Laplace 方法） | Mathlib: `Complex`, `Polynomial`, `Asymptotics` |
| 3 | `c*` 唯一性（`(0,1)` 内唯一实根）、`|z₁*|²=3 ⇒ Im²=3−z₀²` 的实数推理 | 需 `Real` 序与 `sqrt` 单调性；代数骨架已给 | Mathlib: `Real.sqrt`, `nlinarith` |
| 4 | 审计 A4（`log₂3` 连分数的显式有效逼近界） | 属独立 lane，不在本 lane 范围 | 见 `docs/PHASE1_AUDIT.md` A4 |

Tier 2 若引入 Mathlib，可将 `Frac` 换成 `ℚ`（`Rat` + 场引理），把本文件的 `IsInt` 定理改写为
`(S : ℚ) * F = (z : ℚ)`；当前 Tier-1 结论与之一一对应，迁移是机械的。

---

## 7. 文件内导航（`lean/EulerApproximants.lean`）

| 行区间 | 内容 |
|---|---|
| 1–31 | 头部注释（公理披露） |
| 33–383 | 原有：素数幂整除、`universal_clearing_Bnm/Gnmp`（未改动） |
| 385–554 | `Frac` 有理层与 `IsInt` 闭合引理 |
| 556–695 | `IsNat` 自然性闭合引理（`isNat_*`、`natOver_cleared_nat`、`natOver_scale_self_nat`） |
| 697–749 | `harmNum` / `harmNum_consistent` / `HFrac` / `harmonic_cleared` / `factorial_harmonic_isInt` |
| 751–812 | `F_{n,m;2}` 清分（`IsInt` + `IsNat`，含 `Fnm2_cleared_nat`）、`Sfac` |
| 814–882 | `F_{n,m;1}` 清分与忠实性（`f1Harm_legit`） |
| 884–920 | `L_M` 清分 |
| 922–940 | `P_{n,m}` 清分 |
| 942–953 | `Qnm` / `Qnm_isNat`（`Q ∈ ℕ`） |
| 955–985 | 定义抽查（`example`，含 `Q_{1,2,0} = 20/2`） |
| 987–1081 | `ZS3` = ℤ[√3] 与 Theorem 4 代数核 |
| 1083–1111 | `#print axioms` |
