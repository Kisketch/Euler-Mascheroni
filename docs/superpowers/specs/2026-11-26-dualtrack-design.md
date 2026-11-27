# 双轨并行设计（Gate I 闭环 + Stage V 轻量并行）— 2026-11-26

## 意图与 why
- 主线 4–6 周内达到 arXiv/Math.Comp. 投稿门控：Overfull 0 已达成，需补证明作用域一致性。
- 副线不拖纸：Lean Tier1 收尾 + `gamma-approx-bench` 雏形，随主线交付开源套件。

## 目标 / 非目标 / 反目标
- 目标 G1：Eq.196 分区陈述（β≥β0 定理 + β<β0 命题 + n<N0 命题），记录曲线 β∼ln n/ln ln n 落主定理内。
- 目标 G2：Lemma A5 二选一（R1 离散Laplace相消 / R2 p=2递推+BT），r 降级为 ≥，L316 符号与余项勘误并入。
- 目标 G3：残区有限集区间算术核验（mpmath.iv/arb），Table3 0.18 解释并入 §5.2。
- 目标 V1：Lean 自然数 Q 分量收尾（不引 Mathlib）；V2：bench 最小可用（GCD/分母/r拟合三检查）。
- 非目标：Stage II 高维证明、变维 d(n) 无理性声称、Sondow/Zudilin 新搜索。
- 反目标：把数值吻合写成定理；为凑 r>1 改动清分假设；大改已验证的排版/书目。

## 约束
- 科学诚实：γ、δ 各自无理性/超越性仍开放；全程 r(n)→0<1，不推无理性。
- 写作用域隔离：`paper/main.tex` 仅主笔 lane 写；`lean/` 仅 Lean lane；`src/run_all.py` 已冻结接口。
- 机检门：pdflatex 零 Overfull/零 hyperref、lean exit 0 零sorry、`run_all.py --only paper/lean` PASS。

## 考虑过的 approaches
- A 先闭环 Gate I（主选，已选）：稳、最快形成首发优先权；代价是 Stage II 推后 1–2 周。
- B 直接开 Stage II：热度高但地基未闭环，两稿同拖风险大，已弃。
- C 双轨并行（本次）：A + Stage V 轻量并行；需严守 V 不碰 paper 数学内容。

## 主线做法（builder 按此执行）
1. 按 `docs/sprint1_theorem5_positivity_draft.md §9` 补丁分区改 Eq.196/Theorem5(a)，并入 §5.2 三处修改 + Table3 解释。
2. 按 `docs/sprint1_theorems1-4_closure_draft.md §6` 7 条最小改动并入：L316 符号、余项相对精度、|cosΦ| 不确定→r≥、α_c 补 (2.3)-(2.5)、L487 换三项距离界。
3. Lemma A5 二选一落地；残区跑区间算术，失败则按“分区主定理+两命题+残区声明”诚实降级。
4. 跑 `run_all.py --only paper/lean` 全绿即 Gate I 通过。

## 副线做法
- Lean：补 Q∈ℕ 自然性（现有 Frac 框架内，无需 Mathlib），更新 `docs/wp1_3_lean_notes.md`。
- bench：在 `src/` 新建独立 `gamma_approx_bench.py`（只读被测算法 + 输出三项检查），不改 exp*.py。

## 留给 builder 的（第二轮已定，硬路线）
- A5：硬门控死磕，不接受条件式交付；R1/R2开放式攻关，阻塞投稿。
- WvA：加预算证相位下界引理（|cosΦ|≥n^{-o(1)}），保等式标题与 L133。
- Region III：做 n 一致证明（Lemma B 一般 n），非逐 n 证书。
- §5.2：切 1D 重写（W_n/s*/c_n 进正文），同步改摘要“2D”表述、Thm5(b)标题与假设为 β≥β0 无上界。
- Gate I：硬通过 = 机器三绿 + 数学 G1–G3 全闭；残区失败即阻塞，不以降级投稿。
- Bench V2：自审模式（exp1–5 分母/GCD/r 三阈值），复用 exp5 诊断；外部审计器另立项。
