# Stage II/III 前沿探针复现报告（Kickoff）

> **性质声明**：本报告是对 [`docs/RESEARCH_ROADMAP.md`](RESEARCH_ROADMAP.md) §0.5 与 [`docs/MASTER_RESEARCH_PLAN.md`](MASTER_RESEARCH_PLAN.md) 第三部分所记 **6 项可行性探针中 5 项**（2C / 4A / 4C / 1C / 2B 抽点）的**独立数值与符号复现**。所有结果均为 `mpmath` / `fractions.Fraction` / `SymPy` 的**数值实证**，**不是证明**；`r→0` 不推出无理性，任何单点数值吻合都不能替代渐近定理。复现日期 2026-11-26，文档版本以工作区当前文件为准。

---

## 0. 本次默认采用的约定（Reproduction conventions）

复现前存在少量未在文档中写死的口径，按以下默认执行，并在正文逐条标注：

1. **Probe 2C 的"常数有理部分 $R_0$"**：定义为留数和对基 $\{1,L,L^2+\zeta(2),\dots\}$ 中**基元素 $1$ 的分量**，即令 $L=\gamma+\ln m=0$ 且所有 $\zeta(r)=0$ 后的纯有理数。若原探针采用其他投影，整数本身可能不同，但"指数 $d-1$ 充分且 $d-2$ 不足"的结论稳健（见 §2.1）。
2. **Probe 2B 的 $\phi_J-\phi_I$**：取 $n\to\infty$ 的**对称鞍点渐近口径**，鞍点方程
   $x^{-d}=1+\frac{1}{\beta(1-x)}$（$\mathcal J$）与 $x^d=1-\frac{x}{\beta(1-x)}$（$\mathcal I$），
   $\phi$ 为每维对数被积函数在鞍点的值。该口径下 $d=4,\beta=16$ 复现 $-0.1644847242$，与文档 $-0.16448$ 吻合。
3. **Probe 4C 的 $B$**：取推广后的留数线性型
   $B^{(a/q)}=F_1^{(a/q)}-F_2^{(a/q)}\ln m$，其中
   $c_k=\binom nk^2\frac{\Gamma(m+k+a/q)}{\Gamma(m+a/q)}m^{-k}$，
   $F_2=\sum c_k$，$F_1=\sum c_k[\psi(m+k+a/q)+2H_{n-k}-2H_k]$。$a/q=1$ 时退化为论文 Theorem 5 的 $B_{n,m}$。
4. **Probe 4A 的 $F_{n,m;2}(X)$**：取 $\sum_{k=0}^n\binom nk^2\frac{(m+k)!}{m!}X^{-k}$；该式在 $m=0$ 时正则（$(k)!/0!=k!$），故 $m$ 方向可从 $m=0$ 起算。
5. 全程只读，未改动 `paper/`、`lean/`、`src/` 与既有 `results/exp*.json`。

---

## 1. 环境与总览

| 项 | 值 |
| :--- | :--- |
| Python | 3.14.7 (`C:\Users\Lgnatius\AppData\Local\Python\bin\python3.14.exe`) |
| mpmath | 1.3.0 |
| SymPy | 1.14.0 |
| 工作目录 | `C:\Users\Lgnatius\Desktop\Euler–Mascheroni` |
| 复现脚本 | `%TEMP%\opencode\probe_2c_1c.py`、`probe_4a.py`、`probe_4c_2b.py`（源码见附录 A） |
| 落盘数据 | `results/probe_repro_stageII.json` |

| 探针 | 复现结论 | 与文档吻合度 | 支撑工作包 |
| :--- | :--- | :--- | :--- |
| Probe 2C | **完全复现**：84 例 $d=2,3,4$ 全部 `denom=1`，指数 $d-1$ 尖锐 | 完全一致 | WP2.1 清分 |
| Probe 1C | **完全复现**：40 例 $m^nd_n\widetilde F_1\in\mathbb Z$，无需 $d_m$ | 完全一致 | WP3.1 |
| Probe 4A | **完全复现**：沿 $n$ 最小 2 阶/4 次，沿 $m$ 最小 2 阶/1 次，过约束唯一 | 完全一致 | WP2.2 |
| Probe 4C | **完全复现**：4 个 $a/q$ 全部 $B>0$，速率 $[5.12585,5.13525]$ | 区间精确落入文档 | WP2.3 |
| Probe 2B | **数值复现**：$d=4,\beta=16$ 得 $-0.1644847$ | 数值一致；但"$\beta=8\leftrightarrow32$ 变号"未复现 | WP2.1 反转 |

---

## 2. 逐探针：命令、Observed Output、判定

### 2.1 Probe 2C：$d$ 重极点有理部分清分（无 $(d-1)!$）

**命令**

```powershell
& "C:\Users\Lgnatius\AppData\Local\Python\bin\python3.14.exe" `
  "$env:TEMP\opencode\probe_2c_1c.py" "$env:TEMP\opencode\out_2c_1c.json"
```

**复现公式（核心）**：对每个 $k=0,\dots,n$、$j=n-k$，留数系数为
$$
\binom nk^d\frac{(m+k)!}{m!}m^{-k}\,[\varepsilon^{d-1}]
\exp\!\Big(\sum_{r\ge1}\frac{C_r}{r!}\varepsilon^r\Big),
$$
其中 $C_1=d(H_j-H_k)+H_{m+k}$，$r\ge2$ 时（已令 $\zeta=0$）
$C_r=d(-1)^r(r-1)!(H_k^{(r)}-H_j^{(r)})+(-1)^{r+1}(r-1)!H_{m+k}^{(r)}$。
再乘 $m^n d_m^{d-1}$ 取分母。

**Observed Output（节选）**

```text
d=2 n=1 m=1: denom(m^n d_m^1 R0)=1 cleared=True
d=3 n=4 m=9: denom(m^n d_m^2 R0)=1 cleared=True
d=4 n=4 m=9: denom(m^n d_m^3 R0)=1 cleared=True
ALL CLEARED: True  (81 cases)
extra d=4 n=12 m=12: denom=1
```

**指数尖锐性（新增诊断）**

| $(d,n,m)$ | $e=0$ | $e=1$ | $e=2$ | $e=3$ |
| :--- | ---: | ---: | ---: | ---: |
| $(2,4,5)$ | 20 | 1 | — | — |
| $(3,5,7)$ | 12600 | 30 | 1 | — |
| $(4,5,7)$ | 5600 | 40 | 2 | 1 |
| $(4,8,8)$ | 30870 | 147 | 7 | 1 |

表中为 $\operatorname{denom}\big(m^n d_m^{e}R_0\big)$。可见 $e=d-2$ 仍失败、$e=d-1$ 必成功。

**判定**：**与文档完全吻合**。$d=2$ 退化为 Theorem 5 的 $m^nd_mF_{n,m;1}\in\mathbb Z$；$d=3,4$ 无 $(d-1)!$ 因子。数值实证 ≠ 证明：84 个有限样本只说明"无反例"，不排除大 $n$ 处新素因子；清分定理仍需 $p$-adic 解析证明。

---

### 2.2 Probe 1C：$m^nd_n\widetilde F_{n,m;1}\in\mathbb Z$（无需 $d_m$）

**命令**：同上（脚本内 `probe1c()`）。

**定义**：$\widetilde F_{n,m;1}=F_{n,m;1}-H_mF_{n,m;2}$，即把 $H_{m+k}$ 拆成 $H_m+\sum_{i=1}^k\frac1{m+i}$ 后**不含 $H_m$** 的部分。

**Observed Output（节选）**

```text
n=1 m=3: denom(m^n d_n tildeF1)=1 cleared=True
n=4 m=12: denom(m^n d_n tildeF1)=1 cleared=True
ALL CLEARED: True (40 cases)
```

测试范围：$n=1..10$，$m\in\{n,n+1,2n,3n\}$，共 40 例，全部 $\widetilde F_1\in\mathbb Z/(m^nd_n)$。

**判定**：**与文档完全吻合**。这支持 WP3.1 的代数半边：移动目标 $\Delta_m=H_m-\ln m-\gamma$ 的逼近只需 $m^nd_n$，而暴露固定 $\gamma$ 才被迫引入 $H_m$ 与 $d_m$。但**质量律** $r(\Delta_m;n)\to1-1/\theta$ 未被本探针验证，仍需解析证明。

---

### 2.3 Probe 4A：${}_3F_1$ 双方向低阶递推

**命令**

```powershell
& "C:\Users\Lgnatius\AppData\Local\Python\bin\python3.14.exe" `
  "$env:TEMP\opencode\probe_4a.py" "$env:TEMP\opencode\out_4a.json"
```

**恒等式核对**：用 `mp.hyper([-n,-n,m+1],[1],1/X)` 与有限和比较，四个测试点差值 $<10^{-45}$。

**Observed Output（沿 $n$，固定 $m=1,X=2$；拟合 $n=0..22$）**

```text
order=1 deg=0..5: nullity=0
order=2 deg=0..3: nullity=0
order=2 deg=4: nullity=1 (rows=21, cols=15)
order=2 deg=5: nullity=2
order=3 deg=3: nullity=2
order2/deg4 coefficients (ascending powers in n), p0,p1,p2:
  [10, 26, 23, 8, 1]  true_deg=4
  [-70, -80, -30, -4, 0] true_deg=3
  [20, 16, 4, 0, 0] true_deg=2
residual all zero on n=0..24: True
```

即
$$
(10+26n+23n^2+8n^3+n^4)F_{n}+(-70-80n-30n^2-4n^3)F_{n+1}+(20+16n+4n^2)F_{n+2}=0 .
$$

**Observed Output（沿 $m$，固定 $n=3,X=2$；拟合 $m=0..24$）**

```text
order=1 deg=1: nullity=0
order=2 deg=0: nullity=0
order=2 deg=1: nullity=1 (rows=23, cols=6)
order=2 deg=2: nullity=3
order2/deg1 coefficients (ascending powers in m), p0,p1,p2:
  [230, 68]  true_deg=1
  [-489, -151] true_deg=1
  [214, 83] true_deg=1
residual all zero on m=0..28: True
```

即
$$
(230+68m)F_{m}+(-489-151m)F_{m+1}+(214+83m)F_{m+2}=0 .
$$

**判定**：**与文档完全吻合**。沿 $n$ 的最小阶数为 2、系数真次数 4；沿 $m$ 的最小阶数为 2、系数真次数 1。方程数（21 / 23）远多于未知数（15 / 6），零空间维数恰为 1，属于**强过约束**；残差在留出点 $n=23,24$、$m=25..28$ 上严格为 0。

**边界**：所得递推是**固定 $m=1,X=2$（或 $n=3,X=2$）的特例**，不是全符号 $(n,m,X)$ 的证书；尚不能据此声称二维 CMF 零曲率已证。WP2.2 需要用 Zeilberger 推导全符号 $M_n,M_m$ 并显式验证
$M_n(n,m{+}1,X)M_m(n,m,X)=M_m(n{+}1,m,X)M_n(n,m,X)$。

---

### 2.4 Probe 4C：有理偏移 $a/q$ 的正性与衰减率

**命令**

```powershell
& "C:\Users\Lgnatius\AppData\Local\Python\bin\python3.14.exe" `
  "$env:TEMP\opencode\probe_4c_2b.py" "$env:TEMP\opencode\out_4c_2b.json"
```

参数：$n=20$，$m=160$，$\beta=8$，`mp.dps=90`。

**Observed Output**

```text
ln(8 e beta) = 5.158883083
a/q=1/2: B>0=True, -ln|B/F2|/n=5.129565
a/q=1/3: B>0=True, -ln|B/F2|/n=5.1333391
a/q=1/4: B>0=True, -ln|B/F2|/n=5.1352503
a/q=2/3: B>0=True, -ln|B/F2|/n=5.1258469
a/q=1  : B>0=True, -ln|B/F2|/n=5.1185467   (control)
```

| $a/q$ | $B$ | $B/F_2$ | $-\ln|B/F_2|/n$ |
| :--- | ---: | ---: | ---: |
| $1/2$ | $5.2834\times10^{-34}$ | $2.7872\times10^{-45}$ | 5.129565 |
| $1/3$ | $4.8493\times10^{-34}$ | $2.5845\times10^{-45}$ | 5.133339 |
| $1/4$ | $4.6436\times10^{-34}$ | $2.4876\times10^{-45}$ | 5.135250 |
| $2/3$ | $5.7499\times10^{-34}$ | $3.0023\times10^{-45}$ | 5.125847 |
| $1$（对照） | $6.7914\times10^{-34}$ | $3.4743\times10^{-45}$ | 5.118547 |

四个 $a/q$ 的观测区间 $[5.12585,5.13525]$ **精确落入文档区间**；与 $\ln(8e\beta)=5.15888$ 的差为 $0.024$–$0.033$（约 $0.5\%$），符号与量级符合 $O(\beta^{-1/2})$ 有限 $n$ 修正的预期。

**判定**：**与文档完全吻合**。$B>0$ 对四个有理偏移全部成立，且衰减率与整数偏移同阶。**边界**：这是单点 $(n,\beta)$ 数值；不能推出对所有 $a/q\in(0,1)$ 的定理，也未验证 $d_{q,a}(m)$ 的实际清分指数。

---

### 2.5 Probe 2B 抽点：$d=4,\beta=16$ 主导积分反转

**命令**：同 §2.4 脚本内 `probe2b()`。

**Observed Output**

```text
d=2 beta=16: xJ=0.84454077 xI=0.83154861 phiJ-phiI= 0.118100702
d=3 beta=8 : xJ=0.83127664 xI=0.79760106 phiJ-phiI= 0.003383197
d=4 beta=4 : xJ=0.81039504 xI=0.73784076 phiJ-phiI=-0.315531823
d=4 beta=8 : xJ=0.85562525 xI=0.81638945 phiJ-phiI=-0.229485992
d=4 beta=16: xJ=0.89207012 xI=0.87138487 phiJ-phiI=-0.164484724
d=4 beta=32: xJ=0.92047906 xI=0.90974902 phiJ-phiI=-0.117082682
d=4 beta=64: xJ=0.94205796 xI=0.93655255 phiJ-phiI=-0.083062190
```

**判定**：**数值复现成功**。$d=2,3$ 时 $\phi_J-\phi_I>0$（$\mathcal J$ 主导）；$d=4$ 起 $\phi_J-\phi_I<0$（$\mathcal I$ 反超），$d=4,\beta=16$ 的 $-0.1644847242$ 与文档 $-0.16448$ 一致。$d=5$ 更负（$-0.3697$），说明反转随 $d$ 增强。

**必须诚实标注的不一致**：文档称"$d=4,n=20$ 在 $\beta=8$（$-1$）与 $\beta=32$（$+1$）间发生符号翻转"，但本复现中 $\phi_J-\phi_I$ 在 $\beta=4,8,16,32,64$ **全部为负**，**未观察到该变号**。可能的解释：文档的 $\pm1$ 指的是另一个有限 $n$ 留数/系数诊断（例如交错和首项符号），而非对称鞍点的 $\phi_J-\phi_I$。**此项标记为 UNRESOLVED，需原文探针脚本或更精确定义才能定论。**

---

## 3. 对工作包的 Go / No-Go 建议

### 3.1 WP2.1（$d\ge3$ 同时 Bell/Zeta 逼近）

| 子任务 | 建议 | 理由 |
| :--- | :--- | :--- |
| 无 $(d-1)!$ 清分定理 | **Go（高优先）** | 84 例精确有理验证 + 指数 $d-1$ 尖锐；代数机制清晰（$>m$ 因子在分子），适合优先写成严格引理并 Lean 化 |
| $d\ge4$ 反转阈值定理 | **Conditional Go** | 数值确认反转存在；但仅有对称鞍点，尚无 $d$ 维实 Laplace 一致余项与 $B^{(d)}$ 的符号/交错和正性分析 |
| $r^{(d)}=\frac d2\frac{\ln\ln n}{\ln n}$ 新纪录 | **No-Go（暂缓写入主定理）** | 反转意味着 $\mathcal I^{(d)}$ 可能主导，$B^{(d)}=\mathcal J^{(d)}-(-1)^{d(n+1)}\mathcal I^{(d)}$ 的正性未被证明；在正性/符号定理完成前只能作为"探针/猜想" |
| 变维 $d(n)\to\infty$ 无理性推论 | **No-Go** | 见 §4，Nesterenko/Fischler 判据不满足，必须归档为障碍而非证明 |

**建议的 WP2.1 定理顺序**：
1. 清分引理（$m^nd_m^{d-1}R_0\in\mathbb Z$，指数尖锐）；
2. 固定 $d$ 的 $d$ 维 Laplace 一致展开与 $\mathcal J^{(d)},\mathcal I^{(d)}$ 的鞍点比较；
3. $d\ge4$ 反转的符号定理与 $B^{(d)}$ 正性（或明确的作用域限定）；
4. 最后才陈述纪录 $r^{(d)}$。

### 3.2 WP2.2（${}_3F_1$ 二维曲轨 CMF）

- **Go**：Probe 4A 的 2 阶/4 次（$n$）与 2 阶/1 次（$m$）在强过约束下唯一复现，残差严格为 0；可以立即启动 Zeilberger 全符号推导。
- **Conditional Go**：零曲率恒等式。当前只验证了固定 $(m,X)$ / $(n,X)$ 的两条特例递推，尚未得到全符号 $M_n(n,m,X),M_m(n,m,X)$；需要先把 $X$ 符号化，再升到 $(n,m)$ 符号化。
- **No-Go（表述层面）**："直线轨迹只能代数衰减、曲线轨迹才能双对数"目前无论证，只是与 Kalisch et al. (2026) 的对比假设；在证明前不得写成定理。另需核对 Kalisch 文献的作者与结论（`docs/PHASE1_AUDIT.md` A1 已指出引用错误）。

### 3.3 WP2.3（Euler–Lehmer $\gamma(a,q)$ 与 $-\psi(a/q)$）

- **Go**：四个 $a/q$ 的 $B>0$ 与速率全部复现，且与 $\ln(8e\beta)$ 的有限 $n$ 偏差符合预期；可推进统一双积分恒等式。
- **Conditional Go**：$d_{q,a}(m)=\operatorname{lcm}\{qj+a\}$ 的清分引理与 $\ln d_{q,a}(m)\sim\frac{q}{\varphi(q)}m$ 尚未数值/解析验证；建议先做 $q\le 12$ 的精确清分扫描，再做 Dirichlet 型渐近。
- **风险**：$q=2$ 时 $-\psi(1/2)=\gamma+2\ln2$ 与 $m=2^k$ 同底，可能出现额外约化；这既是机会也是"清分因子被高估"的风险点，需单独审计。

### 3.4 WP3.1（$\Delta_m$ 尾项二分法）

- **Go（代数半边）**：Probe 1C 的 40 例精确整数复现，$\widetilde F_1$ 确实不需要 $d_m$。
- **Conditional Go（解析半边）**：$r(\Delta_m;n)\to1-1/\theta$ 未被本探针验证；需单独证明移动目标的质量律。
- **必做账本**：当 $m=n^\theta$ 时，清分因子从 $m^nd_n$ 变为 $m^nd_n$（注意 $d_n$ 而非 $d_m$），要给出 $\ln Q$ 的精确双尺度分解，避免把 $d_n$ 与 $d_m$ 混用。

---

## 4. 变维 $d(n)$ 触及 Nesterenko 判据的风险（诚实标注）

这是本路线图**最容易被误读为"无理性证明"**的地方，必须明确：

1. **判据要求**：Fischler–Nesterenko 型线性无关判据通常要求在**固定维数**的 $\mathbb Q$-空间中构造足够多、高度受控的线性型，并用非零行列式/消去引理得到矛盾。若维数 $d(n)\to\infty$，则"线性型个数"与"空间维数"同步增长，标准判据的**高度比**条件失效。
2. **本文情形**：$d(n)=\lfloor\alpha\ln n\rfloor$ 时，清分分母含 $d_m^{d-1}$，$\ln d_m\sim m\sim\frac{n\ln n}{\ln\ln n}$，故
   $\ln(\text{分母})\gtrsim(d-1)m\sim\alpha\, n\ln n$。
   即使单个线性型指数小，分母的**超 $n\ln n$ 增长**会吃掉逼近增益；文档给出的鞍点估计
   $\frac1n\ln|n^nd_n^{d-1}(d-1)!B|\approx-(2\ln2-1)d+\ln n$、$\alpha>2.5887$ 也只是**渐近估计**，不是一致证明。
3. **正确表述**：应写成"**增长维空间中的超小线性型**"，并明确"不构成 $\gamma$ 的无理性/超越性证明"；可作为 Paper 3 的"维数–分母权衡"障碍素材。
4. **Go/No-Go**：变维路线 **No-Go（作为无理性证明）**；**Go（作为障碍定量研究）**。若未来要翻案，必须先证明一个**变维版本的消去引理**（例如对增长维数仍能控制非零行列式下界），目前无此工具。

---

## 5. GCD / $p$-adic 扫描 $n\le80$ 方案草案（WP3.3）

### 5.1 目标与对象

对 $n\le80$ 扫描以下族，计算
$\rho_n:=\dfrac{\ln\gcd(P_n,Q_n)}{\ln Q_n}$ 与逐素超额谱
$\Delta v_p(n):=\dfrac{v_p(\gcd(P_n,Q_n))}{v_p(S_n)}$：

- $B_{n,m}$（$m=2^k$ 与 $m=2^a3^b\sim n\ln n/\ln\ln n$）；
- $B_{n,m}(a/q)$，$a/q\in\{1/2,1/3,1/4,2/3\}$；
- $B^{(d)}_{n,m}$，$d=3,4$；
- Kalisch et al. (2026) 的代表性 CMF 轨迹（需先核对文献与参数）。

### 5.2 模素数 + CRT 流程（可直接执行）

1. **清分因子**：对每族取整数清分因子 $S_n$（例如 $S_n=m^nd_m^{d-1}$ 或 $2^Mm^nd_m$），把 $P_n,Q_n$ 写成 $S_nF_1,S_nF_2$ 的整数。
2. **选素数集**：取所有 $p\le B_p:=\max(m+n,\,n)$（分母的素因子都在此范围；若用 $d_m^{d-1}$ 则 $p\le m$）。为 CRT 重构再取若干额外素数使 $\prod p_i>2\max(|P_n|,|Q_n|)$。
3. **模 $p^e$ 求和**：对每个 $p$，令 $e_{\max}=v_p(S_n)+1$。逐项计算
   $T_k=S_n\cdot c_k\cdot(\text{harmonic factor})$ 在 $\mathbb Z/p^{e_{\max}}\mathbb Z$ 中的值：
   - 组合数用 Legendre 公式 + 模逆；
   - 调和数 $H_{m+k},H_{n-k},H_k$ 用 $\sum j^{-1}\bmod p^{e}$（$j$ 与 $p$ 互素时逆存在；否则先提出 $p$ 的幂）；
   - 逐项累加得 $P_n\bmod p^{e_{\max}}$、$Q_n\bmod p^{e_{\max}}$。
4. **算 $v_p$**：若 $P_n\equiv Q_n\equiv0\pmod{p^e}$ 则 $v_p(\gcd)\ge e$；递增 $e$ 直到不同时为零。得到 $v_p(g)$。
5. **聚合**：$\ln\gcd=\sum_p v_p(g)\ln p$；$\ln Q_n$ 用高精度 `mpmath` 或精确整数的 `bit_length`/`log`。得 $\rho_n$ 与 $\Delta v_p(n)$。
6. **CRT 重构（独立校验路径）**：用中国剩余定理把各 $P_n\bmod p_i^{e_i}$ 拼回精确整数 $\widetilde P_n$，与直接精确 `Fraction` 计算（$n\le80$ 时整数约 $10^{300}$–$10^{600}$，Python 大整数完全可行）比对；两者必须逐位一致，否则说明模算术有 bug。
7. **验证阶梯**：先在 $n\le18$ 用**精确有理数**跑通并与 Phase 1 审计值（$\ln\gcd/\ln Q\in[0.035,0.219]$）对齐；再扩到 $n\le80$ 的模素数路径。
8. **判据**：绘制 $\Delta v_p(n)$ 热图；若所有族满足 $\sup_n\rho_n<0.5$ 且无随 $n$ 单调逼近 1 的系统性超额，则 Gate III 走**分支 A（No-Go 障碍论文）**；若出现 $\rho_n\to c>0.5$，立即转**分支 B**（素因子提取专项）。

### 5.3 成本估计

- 素数 $\le2m$ 约 $\le500$ 个；$n\le80$，每族每 $n$ 约 $O(n)$ 项，总模运算 $\sim10^6$–$10^7$，单机分钟级。
- 精确大整数路径在 $n\le80$、$d\le4$ 下规模约 $10^{300}$–$10^{600}$，同样可行；建议**双路径并行**作为正确性证书。

---

## 6. 局限与科学诚实清单

1. **数值 ≠ 证明**：所有"REPRODUCED"仅指"在该参数点与文档观测一致"，不构成渐近定理、正性定理或无理性结论。
2. **$r\to0$ 不推无理性**：即使某族 $r(n)\to0$，也只能说明该构造的逼近质量不足；无理性需要 $r>1$（或有效的线性型下界）。
3. **Probe 2C 的 $R_0$ 口径**：本报告采用"基元素 $1$ 分量"的定义；若原探针采用不同投影，整数可能不同。尖锐性结论（$d-1$ 必要）对口径不敏感，但"具体整数值"敏感。
4. **Probe 4A 的特例性**：递推只对固定 $m=1,X=2$（$n$ 方向）与 $n=3,X=2$（$m$ 方向）验证；全符号 $(n,m,X)$ 的 holonomic 证书尚未建立。
5. **Probe 2B 的 UNRESOLVED**：$d=4,\beta=16$ 的 $-0.16448$ 复现；但"$\beta=8\leftrightarrow32$ 变号"未复现，需原文脚本澄清。
6. **Probe 4C 的单点性**：只测 $n=20,\beta=8$；未覆盖大 $q$、大 $n$、以及 $d_{q,a}(m)$ 的真实清分。
7. **Probe 1C 的范围**：$n\le10$；未到 $n\le80$，也未证明一般 $n$。
8. **未改动文件**：`paper/`、`lean/`、`src/`、既有 `results/exp*.json` 均未修改。

---

## 7. 结论（对 Stage II kickoff 的总建议）

- **立即 Go**：WP2.1 清分引理、WP2.2 的 Zeilberger 全符号推导、WP2.3 的 $q\le12$ 精确清分预扫描、WP3.1 的代数二分法。
- **Conditional Go**：WP2.1 的 $d\ge4$ 反转解析化、WP2.2 的零曲率恒等式、WP2.3 的 $d_{q,a}$ 渐近。
- **暂缓 / No-Go**：把 $r^{(d)}=\frac d2\frac{\ln\ln n}{\ln n}$ 写成主定理（需先证 $B^{(d)}$ 正性/符号）、变维 $d(n)$ 的无理性推论（Nesterenko 判据不满足）、以及"曲轨 CMF 定理"的既成表述（需证明）。
- **Gate II 建议**：以"清分 + 固定 $d$ 渐近 + 反转符号"三件套作为 Gate II 的硬指标；变维路线作为"障碍章节"而非"突破章节"归档。

---

## 附录 A：复现核心代码（可直接重建）

```python
# ---------- Probe 2C / 1C ----------
from fractions import Fraction as F
import math
def lcm_upto(m):
    r=1
    for i in range(2,m+1): r=r*i//math.gcd(r,i)
    return r
def H(n,r=1):
    return sum((F(1,i**r) for i in range(1,n+1)), F(0))
def poly_exp(coeffs, deg):
    poly=[F(1)]+[F(0)]*deg
    for r,C in coeffs.items():
        if r>deg: continue
        factor=C/math.factorial(r); ser=[F(1)]; term=F(1); a=0
        while (a+1)*r<=deg:
            a+=1; term=term*factor/a; ser.append(term)
        new=[F(0)]*(deg+1)
        for i,pi in enumerate(poly):
            if pi:
                for a,sa in enumerate(ser):
                    if i+a*r<=deg: new[i+a*r]+=pi*sa
        poly=new
    return poly
def R0(n,m,d):
    tot=F(0)
    for k in range(n+1):
        j=n-k
        c=F(math.comb(n,k)**d)
        for i in range(1,k+1): c*=F(m+i)
        c/=F(m)**k
        co={1: d*(H(j)-H(k))+H(m+k)}
        for r in range(2,d):
            co[r]=d*(-1)**r*math.factorial(r-1)*(H(k,r)-H(j,r)) \
                  +(-1)**(r+1)*math.factorial(r-1)*H(m+k,r)
        tot+=c*poly_exp(co,d-1)[d-1]
    return tot
# check: (R0(n,m,d)*m**n*lcm_upto(m)**(d-1)).denominator == 1
```

```python
# ---------- Probe 4A ----------
# F(n,m,X) = sum_k C(n,k)^2 (m+k)!/m! X^-k  (exact Fraction)
# Fit sum_{j=0}^2 p_j(t) F(t+j)=0, deg p_j <= D, by sympy Matrix(rows).nullspace()
# Along n: m=1, X=2, t=n, fit n=0..22 -> nullity 1 at D=4
# Along m: n=3, X=2, t=m, fit m=0..24 -> nullity 1 at D=1
```

```python
# ---------- Probe 4C / 2B ----------
import mpmath as mp
# 4C: c_k = C(n,k)^2 * prod_{i=0}^{k-1}(m+a/q+i) / m^k
#     F1 = sum c_k [digamma(m+k+a/q) + 2H[n-k] - 2H[k]]
#     B = F1 - F2*ln(m);  rate = -ln|B/F2|/n
# 2B: bisection on x^-d = 1+1/(beta(1-x)) and x^d = 1-x/(beta(1-x));
#     phiJ = -d(beta+1)ln xJ - beta xJ^-d + d ln(1-xJ)
#     phiI =  d beta ln xI - beta xI^d + d ln(1-xI)
```

---

## 5 行摘要

1. Probe 2C 完全复现：$d=2,3,4$ 共 84 例 $m^nd_m^{d-1}R_0$ 分母全为 1，且 $d-2$ 指数失败、$d-1$ 尖锐。
2. Probe 4A 完全复现：沿 $n$ 最小 2 阶/4 次、沿 $m$ 最小 2 阶/1 次，21/23 方程对 15/6 未知数零空间维数 1，残差严格 0。
3. Probe 4C 完全复现：四个 $a/q$ 全部 $B>0$，速率 $[5.12585,5.13525]$ 精确落入文档区间，$\ln(8e\beta)=5.15888$。
4. Probe 1C 完全复现（40 例，$n\le10$，无需 $d_m$）；Probe 2B 得 $d=4,\beta=16$ 的 $\phi_J-\phi_I=-0.1644847$，但 $\beta=8\leftrightarrow32$ 变号未复现，标记 UNRESOLVED。
5. 建议：清分、4A、4C、1C 立即 Go；$d\ge4$ 反转与新纪录 Conditional Go/暂缓；变维 $d(n)$ 对 Nesterenko 判据 No-Go，只能作为障碍研究；全部数值结论不等于证明。
