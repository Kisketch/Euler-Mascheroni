/-
  Formal Verification of the Universal Diophantine Clearing Lemmas
  for Euler-Mascheroni Rational Approximants (Theorems 1, 2, 3, and 5),
  plus the Stage-V Tier-1 extensions:

    * a minimal rational layer (`Frac`, `Frac.IsInt`) and the full integrality
      theorems for the finite sums of Theorem 5 / Lemma 5.2:
        `S_{n,m,M} · F_{n,m;2} ∈ ℤ`,
        `S_{n,m,M} · F_{n,m;1} ∈ ℤ`,
        `S_{n,m,M} · (F_{n,m;1} − κ L_M F_{n,m;2}) ∈ ℤ`,
      with `S_{n,m,M} = 2^M m^n d_m`, `L_M = Σ_{j=1}^M 1/(j 2^j)`;
    * the irrationality-free algebraic core of Theorem 4 (`c*`, `z₀*`, Vieta,
      `Im(z₁*)²`, `(1+√3)³ = 10+6√3`) inside the ring `ℤ[√3]`.

  Zero external dependencies (Core Lean 4 Init only), zero `sorry`, zero custom axioms.

  AXIOM DISCLOSURE.  Every theorem in this file is proved from Core Lean 4 alone.
  The only axioms that can occur are the ones shipped with Lean's kernel and core
  library, never project-specific assumptions:
    - `propext`          — propositional extensionality, reached through `omega`/`simp`;
    - `Quot.sound`       — quotient soundness, reached through `omega`/`decide`;
    - `Classical.choice` — only via `Classical.byContradiction` in `exists_prime_factor`.
  The exact footprint of every exported theorem is printed at the end of the file
  with `#print axioms`; no `sorryAx` occurs in any of them.

  Toolchain: Lean 4.36.0 (commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9), win32 x86_64.
  Check with:  lean.exe lean/EulerApproximants.lean
-/

namespace EulerApproximants

/-- Primality predicate in Core Lean 4. -/
def IsPrime (p : Nat) : Prop :=
  2 ≤ p ∧ ∀ d : Nat, d ∣ p → d = 1 ∨ d = p

/-- Factorial function. -/
def fact : Nat → Nat
  | 0 => 1
  | n + 1 => (n + 1) * fact n

/-- Binomial coefficient C(n, k). -/
def binom : Nat → Nat → Nat
  | _, 0 => 1
  | 0, _ + 1 => 0
  | n + 1, k + 1 => binom n k + binom n (k + 1)

/-- Falling product n * (n - 1) * ... * (n - k + 1). -/
def fallingProd (n : Nat) : Nat → Nat
  | 0 => 1
  | k + 1 => (n - k) * fallingProd n k

/-- Least common multiple d_m = lcm(1, 2, ..., m). -/
def lcmUpto : Nat → Nat
  | 0 => 1
  | m + 1 => Nat.lcm (lcmUpto m) (m + 1)

/-- Elementary strong induction on Nat in Core Lean 4. -/
theorem strong_nat (P : Nat → Prop) (h : ∀ n, (∀ m, m < n → P m) → P n) : ∀ n, P n := by
  have haux : ∀ B n, n ≤ B → P n := by
    intro B
    induction B with
    | zero =>
      intro n hn
      have hn0 : n = 0 := by omega
      subst hn0
      exact h 0 (fun m hm => by omega)
    | succ B ih =>
      intro n hn
      exact h n (fun m hm => ih m (by omega))
  intro n
  exact haux n n (Nat.le_refl n)

theorem fact_pos (n : Nat) : 0 < fact n := by
  induction n with
  | zero => exact Nat.zero_lt_one
  | succ n ih => exact Nat.mul_pos (Nat.succ_pos n) ih

theorem fact_dvd_fact {k n : Nat} (hkn : k ≤ n) : fact k ∣ fact n := by
  induction n with
  | zero =>
    have hk0 : k = 0 := by omega
    subst hk0
    exact Nat.dvd_refl 1
  | succ n ih =>
    by_cases h : k = n + 1
    · subst h; exact Nat.dvd_refl _
    · have hk_le : k ≤ n := by omega
      exact Nat.dvd_trans (ih hk_le) (Nat.dvd_mul_left (fact n) (n + 1))

theorem dvd_fact_of_le {i n : Nat} (hi1 : 1 ≤ i) (hin : i ≤ n) : i ∣ fact n := by
  induction n with
  | zero => omega
  | succ n ih =>
    by_cases h : i = n + 1
    · subst h; exact Nat.dvd_mul_right (n + 1) (fact n)
    · have hin' : i ≤ n := by omega
      exact Nat.dvd_trans (ih hin') (Nat.dvd_mul_left (fact n) (n + 1))

theorem dvd_lcmUpto {i m : Nat} (hi1 : 1 ≤ i) (him : i ≤ m) : i ∣ lcmUpto m := by
  induction m with
  | zero => omega
  | succ m ih =>
    by_cases h : i = m + 1
    · subst h; exact Nat.dvd_lcm_right (lcmUpto m) (m + 1)
    · exact Nat.dvd_trans (ih (by omega)) (Nat.dvd_lcm_left (lcmUpto m) (m + 1))

theorem binom_eq_zero_of_lt {n k : Nat} (h : n < k) : binom n k = 0 := by
  induction n generalizing k with
  | zero =>
    cases k with
    | zero => omega
    | succ k => rfl
  | succ n ih =>
    cases k with
    | zero => omega
    | succ k =>
      simp only [binom]
      rw [ih (by omega), ih (by omega)]

theorem succ_mul_binom (n k : Nat) : (k + 1) * binom n (k + 1) = (n - k) * binom n k := by
  induction n generalizing k with
  | zero =>
    simp [binom]
  | succ n ih =>
    cases k with
    | zero =>
      simp only [binom]
      have ih0 := ih 0
      simp only [Nat.sub_zero] at ih0
      have h0 : binom n 0 = 1 := by cases n <;> rfl
      rw [h0] at ih0
      omega
    | succ k =>
      simp only [binom]
      by_cases hnk : n < k + 1
      · have hb1 : binom n (k + 1) = 0 := binom_eq_zero_of_lt hnk
        have hb2 : binom n (k + 2) = 0 := binom_eq_zero_of_lt (by omega)
        rw [hb1, hb2]
        have hsub : n + 1 - (k + 1) = 0 := by omega
        rw [hsub]
        simp
      · have ihk := ih k
        have ihk1 := ih (k + 1)
        have hl1 : k + 1 + 1 = k + 2 := rfl
        have hsum1 : k + 2 + (n - (k + 1)) = n + 1 := by omega
        have hsum2 : k + 1 + (n - k) = n + 1 := by omega
        have hsub : n + 1 - (k + 1) = n - k := by omega
        calc
          (k + 1 + 1) * (binom n (k + 1) + binom n (k + 2))
            = (k + 2) * binom n (k + 1) + (k + 1 + 1) * binom n (k + 1 + 1) := by
                rw [Nat.mul_add]
          _ = (k + 2) * binom n (k + 1) + (n - (k + 1)) * binom n (k + 1) := by
                rw [ihk1]
          _ = (k + 2 + (n - (k + 1))) * binom n (k + 1) := by
                rw [← Nat.add_mul]
          _ = (n + 1) * binom n (k + 1) := by
                rw [hsum1]
          _ = (k + 1 + (n - k)) * binom n (k + 1) := by
                rw [← hsum2]
          _ = (k + 1) * binom n (k + 1) + (n - k) * binom n (k + 1) := by
                rw [Nat.add_mul]
          _ = (n - k) * binom n k + (n - k) * binom n (k + 1) := by
                rw [ihk]
          _ = (n + 1 - (k + 1)) * (binom n k + binom n (k + 1)) := by
                rw [hsub, Nat.mul_add]

theorem fact_mul_binom (n k : Nat) : fact k * binom n k = fallingProd n k := by
  induction k with
  | zero =>
    have hb : binom n 0 = 1 := by cases n <;> rfl
    simp [fact, hb, fallingProd]
  | succ k ih =>
    calc
      fact (k + 1) * binom n (k + 1)
        = (k + 1) * fact k * binom n (k + 1) := rfl
      _ = fact k * ((k + 1) * binom n (k + 1)) := by rw [Nat.mul_comm (k + 1) (fact k), Nat.mul_assoc]
      _ = fact k * ((n - k) * binom n k) := by rw [succ_mul_binom]
      _ = (n - k) * (fact k * binom n k) := by rw [Nat.mul_left_comm]
      _ = (n - k) * fallingProd n k := by rw [ih]
      _ = fallingProd n (k + 1) := rfl

theorem dvd_fallingProd_of_mem {d m k : Nat} (h1 : m < d) (h2 : d ≤ m + k) :
    d ∣ fallingProd (m + k) k := by
  induction k generalizing m with
  | zero => omega
  | succ k ih =>
    have hadd : m + (k + 1) = (m + 1) + k := by omega
    have hsub : (m + 1 + k) - k = m + 1 := by omega
    have hstep : fallingProd (m + (k + 1)) (k + 1) = (m + 1) * fallingProd ((m + 1) + k) k := by
      have h0 : fallingProd (m + (k + 1)) (k + 1) = (m + (k + 1) - k) * fallingProd (m + (k + 1)) k := rfl
      rw [h0, hadd]
      have hsub2 : m + 1 + k - k = m + 1 := by omega
      rw [hsub2]
    rw [hstep]
    by_cases hd : d = m + 1
    · subst hd
      exact Nat.dvd_mul_right (m + 1) (fallingProd (m + 1 + k) k)
    · have h1' : m + 1 < d := by omega
      have h2' : d ≤ (m + 1) + k := by omega
      exact Nat.dvd_trans (ih h1' h2') (Nat.dvd_mul_left (fallingProd (m + 1 + k) k) (m + 1))

theorem IsPrime.coprime_of_lt {p j : Nat} (hp : IsPrime p) (hj1 : 1 ≤ j) (hjp : j < p) :
    Nat.Coprime p j := by
  rw [Nat.Coprime]
  have hdvd_p : Nat.gcd p j ∣ p := Nat.gcd_dvd_left p j
  have hdvd_j : Nat.gcd p j ∣ j := Nat.gcd_dvd_right p j
  rcases hp.2 _ hdvd_p with h1 | heq
  · exact h1
  · exfalso
    rw [heq] at hdvd_j
    have hle : p ≤ j := Nat.le_of_dvd hj1 hdvd_j
    omega

theorem IsPrime.pow_coprime_fact {p a k : Nat} (hp : IsPrime p) (hkp : k < p) :
    Nat.Coprime (p ^ a) (fact k) := by
  induction k with
  | zero =>
    simp [fact, Nat.Coprime]
  | succ k ih =>
    have hcp : Nat.Coprime p (k + 1) := hp.coprime_of_lt (Nat.succ_pos k) hkp
    have hcp_pow : Nat.Coprime (p ^ a) (k + 1) := hcp.pow_left a
    have ih' : Nat.Coprime (p ^ a) (fact k) := ih (by omega)
    exact hcp_pow.mul_right ih'

/-- Lemma L1 (Large Prime-Power Absorption):
    If p is prime, k < p, and m < p^a ≤ m + k, then p^a ∣ C(m + k, k). -/
theorem prime_pow_dvd_binom {p a m k : Nat} (hp : IsPrime p) (hkp : k < p)
    (hm1 : m < p ^ a) (hm2 : p ^ a ≤ m + k) :
    p ^ a ∣ binom (m + k) k := by
  have hdvd_prod : p ^ a ∣ fallingProd (m + k) k := dvd_fallingProd_of_mem hm1 hm2
  rw [← fact_mul_binom (m + k) k] at hdvd_prod
  have hcop : Nat.Coprime (p ^ a) (fact k) := hp.pow_coprime_fact hkp
  exact hcop.dvd_of_dvd_mul_left hdvd_prod

/-- Lemma L2 (Small Prime-Power Absorption):
    If p is prime, p ≤ k ≤ m, a ≥ 1, and m < p^a ≤ m + k, then p^a ∣ k! * d_m. -/
theorem prime_pow_dvd_fact_lcm {p a m k : Nat} (hp : IsPrime p) (ha : 1 ≤ a)
    (hpk : p ≤ k) (hkm : k ≤ m) (hm2 : p ^ a ≤ m + k) :
    p ^ a ∣ fact k * lcmUpto m := by
  have hp2 : 2 ≤ p := hp.1
  cases a with
  | zero => omega
  | succ a' =>
    have ha_sub : p ^ (a' + 1) = p * p ^ a' := by
      rw [Nat.pow_succ, Nat.mul_comm]
    have hp_pow_pos : 1 ≤ p ^ a' := Nat.one_le_pow a' p (by omega)
    have hle_pm : p * p ^ a' ≤ p * m := by
      have h2m : m + k ≤ 2 * m := by omega
      have hpm : 2 * m ≤ p * m := Nat.mul_le_mul_right m hp2
      omega
    have hle_m : p ^ a' ≤ m := Nat.le_of_mul_le_mul_left hle_pm (by omega)
    have hd1 : p ∣ fact k := dvd_fact_of_le (by omega) hpk
    have hd2 : p ^ a' ∣ lcmUpto m := dvd_lcmUpto hp_pow_pos hle_m
    rw [ha_sub]
    exact Nat.mul_dvd_mul hd1 hd2

/-- Unified prime-power clearing lemma for 1 ≤ p^a ≤ m + k. -/
theorem prime_pow_dvd_clearing {p a k n m : Nat} (hp : IsPrime p) (ha : 1 ≤ a)
    (hkn : k ≤ n) (hnm : n ≤ m) (hpa : p ^ a ≤ m + k) :
    p ^ a ∣ binom (m + k) k * fact k * lcmUpto m := by
  have hpa_pos : 1 ≤ p ^ a := Nat.one_le_pow a p (by have := hp.1; omega)
  by_cases hm : p ^ a ≤ m
  · have hd : p ^ a ∣ lcmUpto m := dvd_lcmUpto hpa_pos hm
    exact Nat.dvd_trans hd (Nat.dvd_mul_left (lcmUpto m) (binom (m + k) k * fact k))
  · have hm1 : m < p ^ a := by omega
    by_cases hkp : k < p
    · have hd : p ^ a ∣ binom (m + k) k := prime_pow_dvd_binom hp hkp hm1 hpa
      have h1 : binom (m + k) k ∣ binom (m + k) k * fact k * lcmUpto m := by
        rw [Nat.mul_assoc]
        exact Nat.dvd_mul_right (binom (m + k) k) (fact k * lcmUpto m)
      exact Nat.dvd_trans hd h1
    · have hpk : p ≤ k := by omega
      have hkm : k ≤ m := by omega
      have hd : p ^ a ∣ fact k * lcmUpto m := prime_pow_dvd_fact_lcm hp ha hpk hkm hpa
      rw [Nat.mul_assoc]
      exact Nat.dvd_trans hd (Nat.dvd_mul_left (fact k * lcmUpto m) (binom (m + k) k))

/-- Extract a prime factor of any n ≥ 2. -/
private theorem exists_prime_factor {n : Nat} (hn : 2 ≤ n) :
    ∃ p : Nat, IsPrime p ∧ p ∣ n := by
  have hP : ∀ m, 2 ≤ m → ∃ p : Nat, IsPrime p ∧ p ∣ m := by
    apply strong_nat (fun m => 2 ≤ m → ∃ p : Nat, IsPrime p ∧ p ∣ m)
    intro m ih hm2
    by_cases hpr : IsPrime m
    · exact ⟨m, hpr, Nat.dvd_refl m⟩
    · unfold IsPrime at hpr
      have hex : ∃ d : Nat, d ∣ m ∧ d ≠ 1 ∧ d ≠ m := by
        exact Classical.byContradiction (fun hno => hpr ⟨hm2, fun d hd => by
          by_cases h1 : d = 1
          · exact Or.inl h1
          · by_cases hm' : d = m
            · exact Or.inr hm'
            · exact False.elim (hno ⟨d, hd, h1, hm'⟩)⟩)
      rcases hex with ⟨d, hd_dvd, hd1, hdm⟩
      have hd_pos : 0 < d := Nat.pos_of_ne_zero (fun h0 => by
        rw [h0, Nat.zero_dvd] at hd_dvd
        omega)
      have hd_le : d ≤ m := Nat.le_of_dvd (by omega) hd_dvd
      have hd_lt : d < m := by omega
      have hd2 : 2 ≤ d := by omega
      rcases ih d hd_lt hd2 with ⟨p, hp, hpd⟩
      exact ⟨p, hp, Nat.dvd_trans hpd hd_dvd⟩
  exact hP n hn

/-- Split n ≥ 1 by prime p ∣ n into n = p^a * r with a ≥ 1, Coprime (p^a) r, r < n. -/
private theorem split_prime_pow {p n : Nat} (hp : IsPrime p) (hpn : p ∣ n) (hn : 1 ≤ n) :
    ∃ a r : Nat, 1 ≤ a ∧ r < n ∧ 1 ≤ r ∧ n = p ^ a * r ∧ Nat.Coprime (p ^ a) r := by
  have hP : ∀ m, p ∣ m → 1 ≤ m →
      ∃ a r : Nat, 1 ≤ a ∧ r < m ∧ 1 ≤ r ∧ m = p ^ a * r ∧ Nat.Coprime (p ^ a) r := by
    apply strong_nat (fun m => p ∣ m → 1 ≤ m →
      ∃ a r : Nat, 1 ≤ a ∧ r < m ∧ 1 ≤ r ∧ m = p ^ a * r ∧ Nat.Coprime (p ^ a) r)
    intro m ih hpm hm1
    rcases hpm with ⟨q, rfl⟩
    have hq_pos : 1 ≤ q := by
      rcases Nat.eq_zero_or_pos q with h0 | hpos
      · subst h0; simp at hm1
      · exact hpos
    have hp2 : 2 ≤ p := hp.1
    have hq_lt : q < p * q := by
      calc q = 1 * q := (Nat.one_mul q).symm
      _ < p * q := Nat.mul_lt_mul_of_pos_right (by omega) hq_pos
    by_cases hpq : p ∣ q
    · rcases ih q hq_lt hpq hq_pos with ⟨a, r, ha, hr_lt, hr_pos, hq_eq, hcop⟩
      refine ⟨a + 1, r, by omega, by omega, hr_pos, ?_, ?_⟩
      · calc p * q = p * (p ^ a * r) := by rw [hq_eq]
        _ = (p ^ a * p) * r := by rw [← Nat.mul_assoc, Nat.mul_comm p (p ^ a)]
        _ = p ^ (a + 1) * r := by rw [← Nat.pow_succ]
      · have hdvd_pa_p : p ∣ p ^ a := by
          cases a with
          | zero => omega
          | succ a' => exact ⟨p ^ a', by rw [Nat.pow_succ, Nat.mul_comm]⟩
        have hcp_pr : Nat.Coprime p r :=
          Nat.Coprime.coprime_dvd_left hdvd_pa_p hcop
        rw [Nat.pow_succ]
        exact hcop.mul_left hcp_pr
    · refine ⟨1, q, by omega, hq_lt, hq_pos, by simp, ?_⟩
      simp only [Nat.pow_one]
      rw [Nat.Coprime]
      rcases hp.2 _ (Nat.gcd_dvd_left p q) with h1 | heq
      · exact h1
      · exfalso
        have hdvd := Nat.gcd_dvd_right p q
        rw [heq] at hdvd
        exact hpq hdvd
  exact hP n hpn hn

/-- Theorem L3a (Universal Clearing Theorem for Theorem 5 / B_{n,m}):
    For all 0 ≤ k ≤ n ≤ m and every 1 ≤ j ≤ m + k, j divides C(m + k, k) * k! * d_m. -/
theorem universal_clearing_Bnm {k n m j : Nat} (hkn : k ≤ n) (hnm : n ≤ m)
    (hj1 : 1 ≤ j) (hj2 : j ≤ m + k) :
    j ∣ binom (m + k) k * fact k * lcmUpto m := by
  have hP : ∀ t, 1 ≤ t → t ≤ m + k → t ∣ binom (m + k) k * fact k * lcmUpto m := by
    apply strong_nat (fun t => 1 ≤ t → t ≤ m + k → t ∣ binom (m + k) k * fact k * lcmUpto m)
    intro t ih ht1 ht2
    by_cases ht_one : t = 1
    · subst ht_one; exact Nat.one_dvd _
    · have ht_ge2 : 2 ≤ t := by omega
      rcases exists_prime_factor ht_ge2 with ⟨p, hp, hpt⟩
      rcases split_prime_pow hp hpt ht1 with ⟨a, r, ha, hr_lt, hr_pos, ht_eq, hcop⟩
      have hpa_le : p ^ a ≤ t := by
        rw [ht_eq]
        exact Nat.le_mul_of_pos_right (p ^ a) hr_pos
      have hr_le : r ≤ t := by
        rw [ht_eq]
        exact Nat.le_mul_of_pos_left r (Nat.one_le_pow a p (by have := hp.1; omega))
      have hdvd_pa : p ^ a ∣ binom (m + k) k * fact k * lcmUpto m :=
        prime_pow_dvd_clearing hp ha hkn hnm (Nat.le_trans hpa_le ht2)
      have hdvd_r : r ∣ binom (m + k) k * fact k * lcmUpto m :=
        ih r hr_lt hr_pos (Nat.le_trans hr_le ht2)
      rw [ht_eq]
      exact hcop.mul_dvd_of_dvd_of_dvd hdvd_pa hdvd_r
  exact hP j hj1 hj2

/-- Theorem L3b (Universal Clearing Theorem for Theorems 1, 2, and 3 / G_{n,m,p} and F^{(I|p)}):
    For all 0 ≤ k ≤ n ≤ m and every 1 ≤ j ≤ m + k, j divides C(m + k, k) * n! * d_m. -/
theorem universal_clearing_Gnmp {k n m j : Nat} (hkn : k ≤ n) (hnm : n ≤ m)
    (hj1 : 1 ≤ j) (hj2 : j ≤ m + k) :
    j ∣ binom (m + k) k * fact n * lcmUpto m := by
  have hd_B := universal_clearing_Bnm hkn hnm hj1 hj2
  have hfact : fact k ∣ fact n := fact_dvd_fact hkn
  have hmul : binom (m + k) k * fact k * lcmUpto m ∣ binom (m + k) k * fact n * lcmUpto m :=
    Nat.mul_dvd_mul (Nat.mul_dvd_mul_left (binom (m + k) k) hfact) (Nat.dvd_refl (lcmUpto m))
  exact Nat.dvd_trans hd_B hmul

/-! ## A minimal rational layer (Stage V / Tier 1)

A rational number is a pair `num / den` with `den > 0`, kept *unnormalised*; two
presentations of the same rational number are compared by cross-multiplication,
and "is an integer" is the divisibility statement `den ∣ num`.  This is exactly
the data needed to say that the paper's finite sums, after multiplication by the
clearing factor `S_{n,m,M} = 2^M m^n d_m`, are integers — no analysis, no reals. -/

/-- A rational number `num / den` with strictly positive denominator. -/
structure Frac where
  num : Int
  den : Nat
  den_pos : 0 < den

namespace Frac

/-- `n / 1`. -/
def ofNat (n : Nat) : Frac := ⟨(n : Int), 1, Nat.one_pos⟩

/-- `0`. -/
def zero : Frac := ⟨0, 1, Nat.one_pos⟩

/-- The fraction `a / b` (`b > 0`). -/
def natOver (a b : Nat) (hb : 0 < b) : Frac := ⟨(a : Int), b, hb⟩

/-- `1 / j` for `j > 0`. -/
def invNat (j : Nat) (hj : 0 < j) : Frac := ⟨1, j, hj⟩

/-- Sum of rationals, by cross-multiplication (denominators multiply). -/
def add (x y : Frac) : Frac :=
  ⟨x.num * (y.den : Int) + y.num * (x.den : Int), x.den * y.den,
    Nat.mul_pos x.den_pos y.den_pos⟩

def neg (x : Frac) : Frac := ⟨-x.num, x.den, x.den_pos⟩

def sub (x y : Frac) : Frac := add x (neg y)

/-- Multiplication by an integer. -/
def smul (k : Int) (x : Frac) : Frac := ⟨k * x.num, x.den, x.den_pos⟩

/-- Multiplication by a natural number. -/
def scale (c : Nat) (x : Frac) : Frac := smul (c : Int) x

/-- Product of rationals. -/
def mul (x y : Frac) : Frac :=
  ⟨x.num * y.num, x.den * y.den, Nat.mul_pos x.den_pos y.den_pos⟩

/-- `x` is an integer: its denominator divides its numerator. -/
def IsInt (x : Frac) : Prop := ∃ z : Int, x.num = (x.den : Int) * z

theorem isInt_zero : IsInt zero := ⟨0, rfl⟩

theorem isInt_ofNat (n : Nat) : IsInt (ofNat n) :=
  ⟨(n : Int), (Int.one_mul (n : Int)).symm⟩

theorem isInt_smul {x : Frac} (hx : IsInt x) (k : Int) : IsInt (smul k x) := by
  rcases hx with ⟨z, hz⟩
  refine ⟨k * z, ?_⟩
  show k * x.num = (x.den : Int) * (k * z)
  rw [hz]
  ac_rfl

theorem isInt_add {x y : Frac} (hx : IsInt x) (hy : IsInt y) : IsInt (add x y) := by
  rcases hx with ⟨zx, hx⟩
  rcases hy with ⟨zy, hy⟩
  refine ⟨zx + zy, ?_⟩
  have hden : ((x.den * y.den : Nat) : Int) = (x.den : Int) * (y.den : Int) := rfl
  show x.num * (y.den : Int) + y.num * (x.den : Int)
      = ((x.den * y.den : Nat) : Int) * (zx + zy)
  rw [hx, hy, hden, Int.mul_add]
  have e1 : (x.den : Int) * zx * (y.den : Int) = (x.den : Int) * (y.den : Int) * zx := by
    ac_rfl
  have e2 : (y.den : Int) * zy * (x.den : Int) = (x.den : Int) * (y.den : Int) * zy := by
    ac_rfl
  rw [e1, e2]

theorem isInt_neg {x : Frac} (hx : IsInt x) : IsInt (neg x) := by
  rcases hx with ⟨z, hz⟩
  refine ⟨-z, ?_⟩
  show -x.num = (x.den : Int) * -z
  rw [hz, Int.mul_neg]

theorem isInt_mul {x y : Frac} (hx : IsInt x) (hy : IsInt y) : IsInt (mul x y) := by
  rcases hx with ⟨zx, hx⟩
  rcases hy with ⟨zy, hy⟩
  refine ⟨zx * zy, ?_⟩
  have hden : ((x.den * y.den : Nat) : Int) = (x.den : Int) * (y.den : Int) := rfl
  show x.num * y.num = ((x.den * y.den : Nat) : Int) * (zx * zy)
  rw [hx, hy, hden]
  ac_rfl

/-- Scaling by `c'` and then by `c` is scaling by `c' * c`. -/
theorem isInt_scale_scale {x : Frac} {c c' : Nat} (h : IsInt (scale c x)) :
    IsInt (scale (c' * c) x) := by
  rcases h with ⟨z, hz⟩
  have hz' : (c : Int) * x.num = (x.den : Int) * z := hz
  refine ⟨(c' : Int) * z, ?_⟩
  have hcast : ((c' * c : Nat) : Int) = (c' : Int) * (c : Int) := rfl
  calc ((c' * c : Nat) : Int) * x.num
      = ((c' : Int) * (c : Int)) * x.num := by rw [hcast]
    _ = (c' : Int) * ((c : Int) * x.num) := by rw [Int.mul_assoc]
    _ = (c' : Int) * ((x.den : Int) * z) := by rw [hz']
    _ = (x.den : Int) * ((c' : Int) * z) := by ac_rfl

/-- Transport integrality across an equal scalar. -/
theorem isInt_scale_congr {x : Frac} {c c' : Nat} (h : c = c') (hx : IsInt (scale c x)) :
    IsInt (scale c' x) := by subst h; exact hx

/-- `c * (x + y)` is integral when `c * x` and `c * y` are. -/
theorem isInt_scale_add {x y : Frac} {c : Nat}
    (hx : IsInt (scale c x)) (hy : IsInt (scale c y)) : IsInt (scale c (add x y)) := by
  rcases hx with ⟨zx, hx⟩
  rcases hy with ⟨zy, hy⟩
  have hx' : (c : Int) * x.num = (x.den : Int) * zx := hx
  have hy' : (c : Int) * y.num = (y.den : Int) * zy := hy
  refine ⟨zx + zy, ?_⟩
  have hden : ((x.den * y.den : Nat) : Int) = (x.den : Int) * (y.den : Int) := rfl
  show (c : Int) * (x.num * (y.den : Int) + y.num * (x.den : Int))
      = ((x.den * y.den : Nat) : Int) * (zx + zy)
  have s1 : (c : Int) * (x.num * (y.den : Int)) = (x.den : Int) * zx * (y.den : Int) := by
    rw [← Int.mul_assoc, hx']
  have s2 : (c : Int) * (y.num * (x.den : Int)) = (y.den : Int) * zy * (x.den : Int) := by
    rw [← Int.mul_assoc, hy']
  rw [Int.mul_add, s1, s2, hden, Int.mul_add]
  have e1 : (x.den : Int) * zx * (y.den : Int) = (x.den : Int) * (y.den : Int) * zx := by
    ac_rfl
  have e2 : (y.den : Int) * zy * (x.den : Int) = (x.den : Int) * (y.den : Int) * zy := by
    ac_rfl
  rw [e1, e2]

/-- `c * (k * x)` is integral when `c * x` is. -/
theorem isInt_scale_smul {x : Frac} {c : Nat} (hx : IsInt (scale c x)) (k : Int) :
    IsInt (scale c (smul k x)) := by
  rcases hx with ⟨z, hz⟩
  have hz' : (c : Int) * x.num = (x.den : Int) * z := hz
  refine ⟨k * z, ?_⟩
  calc (c : Int) * (k * x.num) = k * ((c : Int) * x.num) := by ac_rfl
    _ = k * ((x.den : Int) * z) := by rw [hz']
    _ = (x.den : Int) * (k * z) := by ac_rfl

/-- `(c₁ c₂) * (x y)` is integral when `c₁ x` and `c₂ y` are. -/
theorem isInt_scale_mul {x y : Frac} {c₁ c₂ : Nat}
    (hx : IsInt (scale c₁ x)) (hy : IsInt (scale c₂ y)) :
    IsInt (scale (c₁ * c₂) (mul x y)) := by
  rcases hx with ⟨zx, hx⟩
  rcases hy with ⟨zy, hy⟩
  have hx' : (c₁ : Int) * x.num = (x.den : Int) * zx := hx
  have hy' : (c₂ : Int) * y.num = (y.den : Int) * zy := hy
  refine ⟨zx * zy, ?_⟩
  have hc : ((c₁ * c₂ : Nat) : Int) = (c₁ : Int) * (c₂ : Int) := rfl
  have hden : ((x.den * y.den : Nat) : Int) = (x.den : Int) * (y.den : Int) := rfl
  show ((c₁ * c₂ : Nat) : Int) * (x.num * y.num) = ((x.den * y.den : Nat) : Int) * (zx * zy)
  rw [hc, hden]
  calc (c₁ : Int) * (c₂ : Int) * (x.num * y.num)
      = ((c₁ : Int) * x.num) * ((c₂ : Int) * y.num) := by ac_rfl
    _ = ((x.den : Int) * zx) * ((y.den : Int) * zy) := by rw [hx', hy']
    _ = ((x.den : Int) * (y.den : Int)) * (zx * zy) := by ac_rfl

/-- A finite sum `Σ_{k<N} f k`, accumulated by cross-multiplication. -/
def sumTo : Nat → (Nat → Frac) → Frac
  | 0, _ => zero
  | k + 1, f => add (sumTo k f) (f k)

theorem isInt_scale_sumTo (c : Nat) (f : Nat → Frac) :
    ∀ N, (∀ k, k < N → IsInt (scale c (f k))) → IsInt (scale c (sumTo N f))
  | 0, _ => isInt_smul isInt_zero (c : Int)
  | N + 1, h => by
      have ih := isInt_scale_sumTo c f N
        (fun k hk => h k (Nat.lt_trans hk (Nat.lt_succ_self N)))
      exact isInt_scale_add ih (h N (Nat.lt_succ_self N))

/-! ### Naturality: the `Q ∈ ℕ` refinement

`IsNat x` says the numerator of `x` is a *natural* multiple of its denominator.  It is
stronger than `IsInt`.  Every closure below carries an explicit `Nat` witness, so no
order theory on `Int` is needed (only `Nat` arithmetic and casts). -/

/-- `x` is a natural number: `x.num = x.den · q` for some `q : Nat`. -/
def IsNat (x : Frac) : Prop := ∃ q : Nat, x.num = (x.den : Int) * (q : Int)

/-- Naturality implies integrality. -/
theorem IsNat.toIsInt {x : Frac} (h : IsNat x) : IsInt x := by
  rcases h with ⟨q, hq⟩
  exact ⟨(q : Int), hq⟩

theorem isNat_zero : IsNat zero := ⟨0, rfl⟩

theorem isNat_ofNat (n : Nat) : IsNat (ofNat n) :=
  ⟨n, (Int.one_mul (n : Int)).symm⟩

theorem isNat_add {x y : Frac} (hx : IsNat x) (hy : IsNat y) : IsNat (add x y) := by
  rcases hx with ⟨qx, hx⟩
  rcases hy with ⟨qy, hy⟩
  refine ⟨qx + qy, ?_⟩
  have hq : ((qx + qy : Nat) : Int) = (qx : Int) + (qy : Int) := rfl
  have hden : ((x.den * y.den : Nat) : Int) = (x.den : Int) * (y.den : Int) := rfl
  show x.num * (y.den : Int) + y.num * (x.den : Int)
      = ((x.den * y.den : Nat) : Int) * ((qx + qy : Nat) : Int)
  rw [hx, hy, hden, hq, Int.mul_add]
  have e1 : (x.den : Int) * (qx : Int) * (y.den : Int)
      = (x.den : Int) * (y.den : Int) * (qx : Int) := by ac_rfl
  have e2 : (y.den : Int) * (qy : Int) * (x.den : Int)
      = (x.den : Int) * (y.den : Int) * (qy : Int) := by ac_rfl
  rw [e1, e2]

theorem isNat_mul {x y : Frac} (hx : IsNat x) (hy : IsNat y) : IsNat (mul x y) := by
  rcases hx with ⟨qx, hx⟩
  rcases hy with ⟨qy, hy⟩
  refine ⟨qx * qy, ?_⟩
  have hq : ((qx * qy : Nat) : Int) = (qx : Int) * (qy : Int) := rfl
  have hden : ((x.den * y.den : Nat) : Int) = (x.den : Int) * (y.den : Int) := rfl
  show x.num * y.num = ((x.den * y.den : Nat) : Int) * ((qx * qy : Nat) : Int)
  rw [hx, hy, hden, hq]
  ac_rfl

theorem isNat_scale {x : Frac} (hx : IsNat x) (c : Nat) : IsNat (scale c x) := by
  rcases hx with ⟨q, hq⟩
  refine ⟨c * q, ?_⟩
  have hcq : ((c * q : Nat) : Int) = (c : Int) * (q : Int) := rfl
  show (c : Int) * x.num = (x.den : Int) * ((c * q : Nat) : Int)
  rw [hq, hcq]
  ac_rfl

/-- Scaling by `c'` and then by `c` is scaling by `c' * c`. -/
theorem isNat_scale_scale {x : Frac} {c c' : Nat} (h : IsNat (scale c x)) :
    IsNat (scale (c' * c) x) := by
  rcases h with ⟨q, hq⟩
  refine ⟨c' * q, ?_⟩
  have hq' : (c : Int) * x.num = (x.den : Int) * (q : Int) := hq
  have hcq : ((c' * q : Nat) : Int) = (c' : Int) * (q : Int) := rfl
  rw [hcq]
  calc ((c' * c : Nat) : Int) * x.num
      = ((c' : Int) * (c : Int)) * x.num := rfl
    _ = (c' : Int) * ((c : Int) * x.num) := by rw [Int.mul_assoc]
    _ = (c' : Int) * ((x.den : Int) * (q : Int)) := by rw [hq']
    _ = (x.den : Int) * ((c' : Int) * (q : Int)) := by ac_rfl

/-- Transport naturality across an equal scalar. -/
theorem isNat_scale_congr {x : Frac} {c c' : Nat} (h : c = c') (hx : IsNat (scale c x)) :
    IsNat (scale c' x) := by subst h; exact hx

/-- `c * (x + y)` is natural when `c * x` and `c * y` are. -/
theorem isNat_scale_add {x y : Frac} {c : Nat}
    (hx : IsNat (scale c x)) (hy : IsNat (scale c y)) : IsNat (scale c (add x y)) := by
  rcases hx with ⟨qx, hx⟩
  rcases hy with ⟨qy, hy⟩
  have hx' : (c : Int) * x.num = (x.den : Int) * (qx : Int) := hx
  have hy' : (c : Int) * y.num = (y.den : Int) * (qy : Int) := hy
  refine ⟨qx + qy, ?_⟩
  have hq : ((qx + qy : Nat) : Int) = (qx : Int) + (qy : Int) := rfl
  have hden : ((x.den * y.den : Nat) : Int) = (x.den : Int) * (y.den : Int) := rfl
  show (c : Int) * (x.num * (y.den : Int) + y.num * (x.den : Int))
      = ((x.den * y.den : Nat) : Int) * ((qx + qy : Nat) : Int)
  have s1 : (c : Int) * (x.num * (y.den : Int)) = (x.den : Int) * (qx : Int) * (y.den : Int) := by
    rw [← Int.mul_assoc, hx']
  have s2 : (c : Int) * (y.num * (x.den : Int)) = (y.den : Int) * (qy : Int) * (x.den : Int) := by
    rw [← Int.mul_assoc, hy']
  rw [Int.mul_add, s1, s2, hden, hq, Int.mul_add]
  have e1 : (x.den : Int) * (qx : Int) * (y.den : Int)
      = (x.den : Int) * (y.den : Int) * (qx : Int) := by ac_rfl
  have e2 : (y.den : Int) * (qy : Int) * (x.den : Int)
      = (x.den : Int) * (y.den : Int) * (qy : Int) := by ac_rfl
  rw [e1, e2]

theorem isNat_scale_sumTo (c : Nat) (f : Nat → Frac) :
    ∀ N, (∀ k, k < N → IsNat (scale c (f k))) → IsNat (scale c (sumTo N f))
  | 0, _ => isNat_scale isNat_zero c
  | N + 1, h => by
      have ih := isNat_scale_sumTo c f N
        (fun k hk => h k (Nat.lt_trans hk (Nat.lt_succ_self N)))
      exact isNat_scale_add ih (h N (Nat.lt_succ_self N))

/-- `1 / b` scaled by `c` is an integer as soon as `b ∣ c`. -/
theorem natOver_cleared {a b c : Nat} (hb : 0 < b) (hbc : b ∣ c) :
    IsInt (scale c (natOver a b hb)) := by
  refine ⟨((c / b : Nat) : Int) * (a : Int), ?_⟩
  have h := Nat.div_mul_cancel hbc
  have hc : ((c / b : Nat) : Int) * (b : Int) = (c : Int) :=
    congrArg (fun t : Nat => (t : Int)) h
  show (c : Int) * (a : Int) = (b : Int) * (((c / b : Nat) : Int) * (a : Int))
  rw [← hc]
  ac_rfl

/-- `b * (a / b)` is an integer (trivially): the harmonic-factor clearing. -/
theorem natOver_scale_self {a b : Nat} (hb : 0 < b) : IsInt (scale b (natOver a b hb)) :=
  ⟨(a : Int), rfl⟩

/-- **Natural version of `natOver_cleared`**: `c · (a / b) ∈ ℕ` when `b ∣ c`. -/
theorem natOver_cleared_nat {a b c : Nat} (hb : 0 < b) (hbc : b ∣ c) :
    IsNat (scale c (natOver a b hb)) := by
  refine ⟨(c / b) * a, ?_⟩
  have h := Nat.div_mul_cancel hbc
  have hc : ((c / b : Nat) : Int) * (b : Int) = (c : Int) :=
    congrArg (fun t : Nat => (t : Int)) h
  have hca : (((c / b) * a : Nat) : Int) = ((c / b : Nat) : Int) * (a : Int) := rfl
  show (c : Int) * (a : Int) = (b : Int) * (((c / b) * a : Nat) : Int)
  rw [hca, ← hc]
  ac_rfl

/-- **Natural version of `natOver_scale_self`**: `b · (a / b) ∈ ℕ`. -/
theorem natOver_scale_self_nat {a b : Nat} (hb : 0 < b) : IsNat (scale b (natOver a b hb)) :=
  ⟨a, rfl⟩

theorem lcmUpto_pos (m : Nat) : 0 < lcmUpto m := by
  induction m with
  | zero => exact Nat.zero_lt_one
  | succ m ih => exact Nat.lcm_pos ih (Nat.succ_pos m)

theorem one_le_lcmUpto (m : Nat) : 1 ≤ lcmUpto m := lcmUpto_pos m

end Frac

/-! ## The cleared harmonic number `H_N`

`harmNum D N = Σ_{j<N} D/(j+1)` is the value of `D · H_N` computed over the common
denominator `D`. Theorem `harmNum_consistent` shows this value does not depend on
the chosen clearing denominator: it is the explicit integer model of `D · H_N`. -/

/-- `D · H_N = Σ_{j<N} D/(j+1)`, computed in `Nat` (divisions are exact under the
hypotheses of `harmNum_consistent`). -/
def harmNum (D : Nat) : Nat → Nat
  | 0 => 0
  | N + 1 => harmNum D N + D / (N + 1)

/-- **Clearing is canonical**: if every `j ≤ N` divides both `D` and `D'`, then
`D' · (D · H_N) = D · (D' · H_N)`, i.e. `harmNum D N / D = harmNum D' N / D'`. -/
theorem harmNum_consistent {D D' : Nat} :
    ∀ N, (∀ j, j < N → (j + 1) ∣ D) → (∀ j, j < N → (j + 1) ∣ D') →
      D' * harmNum D N = D * harmNum D' N
  | 0, _, _ => by simp [harmNum]
  | N + 1, hD, hD' => by
      have hDN : (N + 1) ∣ D := hD N (Nat.lt_succ_self N)
      have hD'N : (N + 1) ∣ D' := hD' N (Nat.lt_succ_self N)
      have ih := harmNum_consistent (D := D) (D' := D') N
        (fun j hj => hD j (Nat.lt_trans hj (Nat.lt_succ_self N)))
        (fun j hj => hD' j (Nat.lt_trans hj (Nat.lt_succ_self N)))
      show D' * (harmNum D N + D / (N + 1)) = D * (harmNum D' N + D' / (N + 1))
      rw [Nat.mul_add, Nat.mul_add, ih]
      have h1 : (D' / (N + 1)) * (N + 1) = D' := Nat.div_mul_cancel hD'N
      have h2 : (D / (N + 1)) * (N + 1) = D := Nat.div_mul_cancel hDN
      have hcross : D' * (D / (N + 1)) = D * (D' / (N + 1)) := by
        calc D' * (D / (N + 1)) = ((D' / (N + 1)) * (N + 1)) * (D / (N + 1)) := by rw [h1]
          _ = ((D / (N + 1)) * (N + 1)) * (D' / (N + 1)) := by ac_rfl
          _ = D * (D' / (N + 1)) := by rw [h2]
      rw [hcross]

/-- The finite harmonic sum `H_N = Σ_{j=1}^{N} 1/j` as a rational number. -/
def HFrac (N : Nat) : Frac := Frac.sumTo N (fun j => Frac.invNat (j + 1) (Nat.succ_pos j))

/-- **`D · H_N ∈ ℤ`**: if every `j ≤ N` divides `D`, then the product of `D` with the
finite harmonic sum is an integer. -/
theorem harmonic_cleared {D N : Nat} (h : ∀ j, j < N → (j + 1) ∣ D) :
    Frac.IsInt (Frac.scale D (HFrac N)) := by
  refine Frac.isInt_scale_sumTo D (fun j => Frac.invNat (j + 1) (Nat.succ_pos j)) N ?_
  intro j hj
  refine ⟨((D / (j + 1) : Nat) : Int), ?_⟩
  have hdj : ((D / (j + 1) : Nat) : Int) * ((j + 1 : Nat) : Int) = (D : Int) :=
    congrArg (fun t : Nat => (t : Int)) (Nat.div_mul_cancel (h j hj))
  show (D : Int) * 1 = ((j + 1 : Nat) : Int) * ((D / (j + 1) : Nat) : Int)
  rw [Int.mul_one, Int.mul_comm, hdj]

/-- Classical instance: `N! · H_N ∈ ℤ` (since every `j ≤ N` divides `N!`). -/
theorem factorial_harmonic_isInt (N : Nat) :
    Frac.IsInt (Frac.scale (fact N) (HFrac N)) :=
  harmonic_cleared (fun j hj => dvd_fact_of_le (by omega) (by omega))

/-! ## Clearing the approximants `F_{n,m;2}` and `F_{n,m;1}`

Paper definitions (Section 5):
`F_{n,m;2} = Σ_{k=0}^n C(n,k)² C(m+k,k) k! / m^k`,
`F_{n,m;1} = Σ_{k=0}^n C(n,k)² C(m+k,k) k! / m^k · (H_{m+k} + 2H_{n-k} - 2H_k)`,
`S_{n,m,M} = 2^M m^n d_m`. -/

/-- The integer weight `W_k = C(n,k)² · C(m+k,k) · k!` of the `k`-th term. -/
def fWeight (n m k : Nat) : Nat :=
  binom n k * binom n k * (binom (m + k) k * fact k)

/-- The `k`-th summand of `F_{n,m;2}`: `W_k / m^k`. -/
def f2Term (n m k : Nat) (hm : 0 < m) : Frac :=
  Frac.natOver (fWeight n m k) (m ^ k)
    (Nat.lt_of_lt_of_le Nat.zero_lt_one (Nat.one_le_pow k m hm))

/-- `F_{n,m;2}` as a rational number. -/
def Fnm2 (n m : Nat) (hm : 0 < m) : Frac :=
  Frac.sumTo (n + 1) (fun k => f2Term n m k hm)

/-- Each `F_{n,m;2}` summand is cleared by `m^n` when `k ≤ n`. -/
theorem f2Term_cleared {n m k : Nat} (hm : 0 < m) (hkn : k ≤ n) :
    Frac.IsInt (Frac.scale (m ^ n) (f2Term n m k hm)) :=
  Frac.natOver_cleared _ (Nat.pow_dvd_pow m hkn)

/-- `m^n · F_{n,m;2} ∈ ℤ`. -/
theorem Fnm2_cleared_m {n m : Nat} (hm : 0 < m) :
    Frac.IsInt (Frac.scale (m ^ n) (Fnm2 n m hm)) := by
  refine Frac.isInt_scale_sumTo (m ^ n) (fun k => f2Term n m k hm) (n + 1) ?_
  intro k hk
  exact f2Term_cleared hm (by omega)

/-- The paper's clearing factor `S_{n,m,M} = 2^M m^n d_m`. -/
def Sfac (n m M : Nat) : Nat := 2 ^ M * m ^ n * lcmUpto m

/-- **Theorem (clearing of `F_{n,m;2}`)**: `S_{n,m,M} · F_{n,m;2} ∈ ℤ`. -/
theorem Fnm2_cleared {n m M : Nat} (hm : 0 < m) :
    Frac.IsInt (Frac.scale (Sfac n m M) (Fnm2 n m hm)) := by
  refine Frac.isInt_scale_congr (x := Fnm2 n m hm) ?_
    (Frac.isInt_scale_scale (c' := 2 ^ M * lcmUpto m) (Fnm2_cleared_m hm))
  unfold Sfac
  ac_rfl

/-- Each `F_{n,m;2}` summand, cleared by `m^n`, is a natural number. -/
theorem f2Term_cleared_nat {n m k : Nat} (hm : 0 < m) (hkn : k ≤ n) :
    Frac.IsNat (Frac.scale (m ^ n) (f2Term n m k hm)) :=
  Frac.natOver_cleared_nat _ (Nat.pow_dvd_pow m hkn)

/-- `m^n · F_{n,m;2} ∈ ℕ`. -/
theorem Fnm2_cleared_m_nat {n m : Nat} (hm : 0 < m) :
    Frac.IsNat (Frac.scale (m ^ n) (Fnm2 n m hm)) := by
  refine Frac.isNat_scale_sumTo (m ^ n) (fun k => f2Term n m k hm) (n + 1) ?_
  intro k hk
  exact f2Term_cleared_nat hm (by omega)

/-- **Theorem (naturality of `F_{n,m;2}`)**: `S_{n,m,M} · F_{n,m;2} ∈ ℕ`. -/
theorem Fnm2_cleared_nat {n m M : Nat} (hm : 0 < m) :
    Frac.IsNat (Frac.scale (Sfac n m M) (Fnm2 n m hm)) := by
  refine Frac.isNat_scale_congr (x := Fnm2 n m hm) ?_
    (Frac.isNat_scale_scale (c' := 2 ^ M * lcmUpto m) (Fnm2_cleared_m_nat hm))
  unfold Sfac
  ac_rfl

/-- The harmonic factor of the `k`-th `F_{n,m;1}` summand: `C(m+k,k) k! · d_m · H_N`,
presented with explicit numerator `harmNum (C(m+k,k) k! d_m) N`. -/
def f1Harm (_n m k N : Nat) : Frac :=
  Frac.natOver (harmNum (binom (m + k) k * fact k * lcmUpto m) N) (lcmUpto m)
    (Frac.lcmUpto_pos m)

/-- The `k`-th summand of `F_{n,m;1}`: `C(n,k)²/m^k` times the harmonic factor. -/
def f1Term (n m k N : Nat) (hm : 0 < m) : Frac :=
  Frac.mul
    (Frac.natOver (binom n k * binom n k) (m ^ k)
      (Nat.lt_of_lt_of_le Nat.zero_lt_one (Nat.one_le_pow k m hm)))
    (f1Harm n m k N)

/-- **Legitimacy of the harmonic clearing**: for `k ≤ n ≤ m` the universal clearing
theorem shows `j ∣ C(m+k,k) k! d_m` for every `j ≤ m + k`; hence `harmNum` at that
denominator really computes `C(m+k,k) k! d_m · H_N`. -/
theorem f1Harm_legit {n m k N : Nat} (hkn : k ≤ n) (hnm : n ≤ m) (hN : N ≤ m + k) :
    ∀ j, j < N → (j + 1) ∣ binom (m + k) k * fact k * lcmUpto m := by
  intro j hj
  exact universal_clearing_Bnm hkn hnm (by omega) (by omega)

/-- **Theorem (clearing of one `F_{n,m;1}` summand)**: the `S_{n,m,M}`-multiple of
each summand is an integer. -/
theorem f1Term_cleared {n m M k N : Nat} (hm : 0 < m) (hkn : k ≤ n) :
    Frac.IsInt (Frac.scale (Sfac n m M) (f1Term n m k N hm)) := by
  unfold f1Term
  have hx : Frac.IsInt (Frac.scale (m ^ n)
      (Frac.natOver (binom n k * binom n k) (m ^ k)
        (Nat.lt_of_lt_of_le Nat.zero_lt_one (Nat.one_le_pow k m hm)))) :=
    Frac.natOver_cleared _ (Nat.pow_dvd_pow m hkn)
  have hy : Frac.IsInt (Frac.scale (lcmUpto m) (f1Harm n m k N)) :=
    Frac.natOver_scale_self _
  have hmul := Frac.isInt_scale_mul (c₁ := m ^ n) (c₂ := lcmUpto m) hx hy
  have hsc := Frac.isInt_scale_scale (c' := 2 ^ M) hmul
  refine Frac.isInt_scale_congr ?_ hsc
  show 2 ^ M * (m ^ n * lcmUpto m) = Sfac n m M
  unfold Sfac
  ac_rfl

/-- `F_{n,m;1}` as a rational number: `Σ_k W_k/m^k · (H_{m+k} + 2H_{n-k} - 2H_k)`. -/
def Fnm1 (n m : Nat) (hm : 0 < m) : Frac :=
  Frac.add
    (Frac.add (Frac.sumTo (n + 1) (fun k => f1Term n m k (m + k) hm))
      (Frac.smul 2 (Frac.sumTo (n + 1) (fun k => f1Term n m k (n - k) hm))))
    (Frac.smul (-2) (Frac.sumTo (n + 1) (fun k => f1Term n m k k hm)))

/-- **Theorem (clearing of `F_{n,m;1}`)**: `S_{n,m,M} · F_{n,m;1} ∈ ℤ`.

The hypothesis `n ≤ m` is *not* needed for integrality; it is needed for the
faithfulness lemma `f1Harm_legit`, which identifies the harmonic numerators with
`C(m+k,k) k! d_m · H_N`. -/
theorem Fnm1_cleared {n m M : Nat} (hm : 0 < m) (_hnm : n ≤ m) :
    Frac.IsInt (Frac.scale (Sfac n m M) (Fnm1 n m hm)) := by
  unfold Fnm1
  have hS : ∀ f : Nat → Frac, (∀ k, k < n + 1 → Frac.IsInt (Frac.scale (Sfac n m M) (f k))) →
      Frac.IsInt (Frac.scale (Sfac n m M) (Frac.sumTo (n + 1) f)) :=
    fun f => Frac.isInt_scale_sumTo (Sfac n m M) f (n + 1)
  have hA : Frac.IsInt (Frac.scale (Sfac n m M)
      (Frac.sumTo (n + 1) (fun k => f1Term n m k (m + k) hm))) :=
    hS _ (fun k hk => f1Term_cleared hm (by omega))
  have hB : Frac.IsInt (Frac.scale (Sfac n m M)
      (Frac.sumTo (n + 1) (fun k => f1Term n m k (n - k) hm))) :=
    hS _ (fun k hk => f1Term_cleared hm (by omega))
  have hC : Frac.IsInt (Frac.scale (Sfac n m M)
      (Frac.sumTo (n + 1) (fun k => f1Term n m k k hm))) :=
    hS _ (fun k hk => f1Term_cleared hm (by omega))
  exact Frac.isInt_scale_add
    (Frac.isInt_scale_add hA (Frac.isInt_scale_smul hB 2))
    (Frac.isInt_scale_smul hC (-2))

/-! ## The logarithmic partial sum `L_M = Σ_{j=1}^{M} 1/(j 2^j)` -/

/-- The `j`-th term `1/((j+1) 2^{j+1})` of `L_M`. -/
def lTerm (j : Nat) : Frac :=
  Frac.natOver 1 ((j + 1) * 2 ^ (j + 1))
    (Nat.mul_pos (Nat.succ_pos j)
      (Nat.lt_of_lt_of_le Nat.zero_lt_one (Nat.one_le_pow (j + 1) 2 (by decide))))

/-- `L_M` as a rational number. -/
def Lfrac (M : Nat) : Frac := Frac.sumTo M lTerm

/-- **Theorem (clearing of `L_M`)**: `2^M d_m · L_M ∈ ℤ` for `M ≤ m`. -/
theorem Lfrac_cleared {M m : Nat} (hMm : M ≤ m) :
    Frac.IsInt (Frac.scale (2 ^ M * lcmUpto m) (Lfrac M)) := by
  refine Frac.isInt_scale_sumTo (2 ^ M * lcmUpto m) lTerm M ?_
  intro j hj
  have h1 : 2 ^ (j + 1) ∣ 2 ^ M := Nat.pow_dvd_pow 2 (by omega)
  have h2 : (j + 1) ∣ lcmUpto m := dvd_lcmUpto (by omega) (by omega)
  refine ⟨((2 ^ M / 2 ^ (j + 1) : Nat) : Int) * ((lcmUpto m / (j + 1) : Nat) : Int), ?_⟩
  have e1 : ((2 ^ M / 2 ^ (j + 1) : Nat) : Int) * ((2 ^ (j + 1) : Nat) : Int) = ((2 ^ M : Nat) : Int) :=
    congrArg (fun t : Nat => (t : Int)) (Nat.div_mul_cancel h1)
  have e2 : ((lcmUpto m / (j + 1) : Nat) : Int) * ((j + 1 : Nat) : Int) = ((lcmUpto m : Nat) : Int) :=
    congrArg (fun t : Nat => (t : Int)) (Nat.div_mul_cancel h2)
  show ((2 ^ M * lcmUpto m : Nat) : Int) * 1
      = (((j + 1) * 2 ^ (j + 1) : Nat) : Int)
        * (((2 ^ M / 2 ^ (j + 1) : Nat) : Int) * ((lcmUpto m / (j + 1) : Nat) : Int))
  rw [Int.mul_one,
    show ((2 ^ M * lcmUpto m : Nat) : Int) = ((2 ^ M : Nat) : Int) * ((lcmUpto m : Nat) : Int) from rfl,
    show (((j + 1) * 2 ^ (j + 1) : Nat) : Int)
        = ((j + 1 : Nat) : Int) * ((2 ^ (j + 1) : Nat) : Int) from rfl]
  calc ((2 ^ M : Nat) : Int) * ((lcmUpto m : Nat) : Int)
      = (((2 ^ M / 2 ^ (j + 1) : Nat) : Int) * ((2 ^ (j + 1) : Nat) : Int))
        * (((lcmUpto m / (j + 1) : Nat) : Int) * ((j + 1 : Nat) : Int)) := by
        rw [e1, e2]
    _ = (((j + 1 : Nat) : Int) * ((2 ^ (j + 1) : Nat) : Int))
        * (((2 ^ M / 2 ^ (j + 1) : Nat) : Int) * ((lcmUpto m / (j + 1) : Nat) : Int)) := by
        ac_rfl

/-! ## The cleared approximant `P_{n,m} = S_{n,m,M}(F_{n,m;1} − κ L_M F_{n,m;2})` -/
/-- `P_{n,m}` (up to the integer coefficient `κ`) as a rational number. -/
def Pnm (n m M : Nat) (hm : 0 < m) (κ : Int) : Frac :=
  Frac.add (Fnm1 n m hm) (Frac.smul (-κ) (Frac.mul (Lfrac M) (Fnm2 n m hm)))

/-- **Theorem (integrality of the approximant)**: for `n ≤ m` and `M ≤ m`, the paper's
clearing factor `S_{n,m,M}` sends `F_{n,m;1} − κ L_M F_{n,m;2}` to an integer. -/
theorem Pnm_cleared {n m M : Nat} (hm : 0 < m) (_hnm : n ≤ m) (hMm : M ≤ m) (κ : Int) :
    Frac.IsInt (Frac.scale (Sfac n m M) (Pnm n m M hm κ)) := by
  unfold Pnm
  have hF1 := Fnm1_cleared (M := M) hm _hnm
  have hL : Frac.IsInt (Frac.scale (2 ^ M * lcmUpto m) (Lfrac M)) := Lfrac_cleared hMm
  have hF2 : Frac.IsInt (Frac.scale (m ^ n) (Fnm2 n m hm)) := Fnm2_cleared_m hm
  have hLF : Frac.IsInt (Frac.scale (Sfac n m M) (Frac.mul (Lfrac M) (Fnm2 n m hm))) := by
    refine Frac.isInt_scale_congr (x := Frac.mul (Lfrac M) (Fnm2 n m hm)) ?_
      (Frac.isInt_scale_mul (c₁ := 2 ^ M * lcmUpto m) (c₂ := m ^ n) hL hF2)
    unfold Sfac
    ac_rfl
  exact Frac.isInt_scale_add hF1 (Frac.isInt_scale_smul hLF (-κ))

/-! ## The natural number `Q_{n,m} = S_{n,m,M} · F_{n,m;2}`

The paper's `Q_{n,m}` is not merely integral but a natural number; `Qnm_isNat` records
this in the `Frac` layer, with an explicit `Nat` witness (no Mathlib). -/

/-- `Q_{n,m} = S_{n,m,M} · F_{n,m;2}` as a rational number. -/
def Qnm (n m M : Nat) (hm : 0 < m) : Frac :=
  Frac.scale (Sfac n m M) (Fnm2 n m hm)

/-- **Theorem (`Q ∈ ℕ`)**: `Q_{n,m} = S_{n,m,M} · F_{n,m;2}` is a natural number. -/
theorem Qnm_isNat {n m M : Nat} (hm : 0 < m) : Frac.IsNat (Qnm n m M hm) :=
  Fnm2_cleared_nat hm

/-! ### Sanity checks of the definitions against the paper's numbers

`F_{n,m;2}` is presented by cross-multiplication accumulation, so its `num`/`den`
are not reduced.  These checks evaluate the definitions at small parameters. -/

/-- `F_{1,2;2} = 1 + 3/2 = 5/2`, presented as `5/2`. -/
example : (Fnm2 1 2 (by decide)).num = 5 := by decide

example : (Fnm2 1 2 (by decide)).den = 2 := by decide

/-- `F_{2,2;2} = 1 + 12/2 + 12/4 = 10 = 80/8`. -/
example : (Fnm2 2 2 (by decide)).num = 80 := by decide

example : (Fnm2 2 2 (by decide)).den = 8 := by decide

/-- `H_2 = 3/2` is presented as `3/2`. -/
example : (HFrac 2).num = 3 := by decide

example : (HFrac 2).den = 2 := by decide

/-- `D · H_2` for `D = 2` is `3`, and for `D = 6` it is `9`: the two presentations of
`harmNum_consistent` agree (`6 · 3 = 2 · 9`). -/
example : harmNum 2 2 = 3 := by decide

example : harmNum 6 2 = 9 := by decide

/-- `Q_{1,2,0} = 2^0 · 2^1 · d_2 · (1 + 3/2) = 4 · 5/2 = 10`, presented as `20/2`:
the denominator is not `1`, so `Qnm_isNat` is a genuine statement. -/
example : (Qnm 1 2 0 (by decide)).num = 20 := by decide

example : (Qnm 1 2 0 (by decide)).den = 2 := by decide

/-! ## Theorem 4: the irrationality-free algebraic core of `c*` and `κ*`

Everything here is an identity in the ring `ℤ[√3]` realised as pairs `(a,b)`
standing for `a + b√3`.  The analytic inputs (envelope theorem, Vieta, and the
logarithm in `κ* = ln(10+6√3)`) are *not* formalised here; see
`docs/wp1_3_lean_notes.md` for the Tier-2 plan.  No axioms are introduced: the
statements below are decidable identities between integer pairs, closed by
`decide`. -/

/-- Elements `a + b√3` of `ℤ[√3]`, as pairs `(a, b)`. -/
structure ZS3 where
  re : Int
  im : Int
deriving DecidableEq, Repr

namespace ZS3

/-- Ring addition. -/
def add (x y : ZS3) : ZS3 := ⟨x.re + y.re, x.im + y.im⟩

/-- Ring subtraction. -/
def sub (x y : ZS3) : ZS3 := ⟨x.re - y.re, x.im - y.im⟩

/-- Ring multiplication: `(a + b√3)(c + d√3) = (ac + 3bd) + (ad + bc)√3`. -/
def mul (x y : ZS3) : ZS3 := ⟨x.re * y.re + 3 * (x.im * y.im), x.re * y.im + x.im * y.re⟩

/-- `√3`. -/
def s3 : ZS3 := ⟨0, 1⟩

/-- Multiplication in `ℤ[√3]` is commutative. -/
theorem mul_comm' (x y : ZS3) : mul x y = mul y x := by
  unfold mul
  have h1 : x.re * y.re = y.re * x.re := Int.mul_comm _ _
  have h2 : x.im * y.im = y.im * x.im := Int.mul_comm _ _
  have h3 : x.re * y.im + x.im * y.re = y.re * x.im + y.im * x.re := by
    rw [Int.mul_comm x.re y.im, Int.mul_comm x.im y.re, Int.mul_comm y.re x.im,
      Int.mul_comm y.im x.re, Int.add_comm]
  rw [h1, h2, h3]

/-- `2z₀* = 3 − √3`. -/
def u : ZS3 := ⟨3, -1⟩

/-- `2c* = 9 − 3√3`. -/
def cstar2 : ZS3 := ⟨9, -3⟩

/-- `(2z₀*)² = 12 − 6√3`. -/
theorem u_sq : mul u u = ⟨12, -6⟩ := by decide

/-- `(2z₀*)² − 6·(2z₀*) + 6 = 0`, i.e. `z₀*² − 3z₀* + 3/2 = 0`. -/
theorem u_quadratic : add (sub (mul u u) (mul ⟨6, 0⟩ u)) ⟨6, 0⟩ = ⟨0, 0⟩ := by decide

/-- `(2c*)² = 108 − 54√3`. -/
theorem cstar2_sq : mul cstar2 cstar2 = ⟨108, -54⟩ := by decide

/-- `(2c*)² − 18·(2c*) + 54 = 0`, i.e. `2c*² − 18c* + 27 = 0`. -/
theorem cstar2_quadratic :
    add (sub (mul cstar2 cstar2) (mul ⟨18, 0⟩ cstar2)) ⟨54, 0⟩ = ⟨0, 0⟩ := by decide

/-- `c* = 3z₀*`: the algebraic content of Vieta's formula plus the optimality
condition `Re z₁ = z₀`. -/
theorem cstar_eq_three_u : mul ⟨3, 0⟩ u = cstar2 := by decide

/-- Vieta product: `z₀* · |z₁*|² = c*` with `|z₁*|² = 3`, i.e. `3·(2z₀*) = 2c*`. -/
theorem vieta_norm : mul u ⟨3, 0⟩ = cstar2 := by decide

/-- The cubic relation `z³ = c(1−z)²` at `c = 3z₀*`, `z = z₀*`: `(2z₀*)³ = 3(2z₀*)(2−2z₀*)²`. -/
theorem cubic_at_optimum :
    mul (mul u u) u = mul (mul ⟨3, 0⟩ u) (mul ⟨-1, 1⟩ ⟨-1, 1⟩) := by decide

/-- `(2−√3)(2+√3) = 1`. -/
theorem norm_pair : mul ⟨2, -1⟩ ⟨2, 1⟩ = ⟨1, 0⟩ := by decide

/-- `2z₀*(1+√3) = 2√3`, i.e. `z₀* = √3/(1+√3)`. -/
theorem u_ratio : mul u ⟨1, 1⟩ = ⟨0, 2⟩ := by decide

/-- `(1−z₀*)² = (2−√3)/2`, in doubled form `(2−2z₀*)² = 2(2−√3)`. -/
theorem one_minus_z_sq : mul ⟨-1, 1⟩ ⟨-1, 1⟩ = mul ⟨2, 0⟩ ⟨2, -1⟩ := by decide

/-- `4 − 2z₀* = 1 + √3`. -/
theorem four_minus_two_z : sub ⟨4, 0⟩ u = ⟨1, 1⟩ := by decide

/-- `4·Im(z₁*)² = 12 − (2z₀*)² = 6√3`. -/
theorem four_im_sq : sub ⟨12, 0⟩ (mul u u) = ⟨0, 6⟩ := by decide

/-- `(1+√3)³ = 10 + 6√3`: the algebraic core of `κ* = ln(10+6√3) = 3 ln(1+√3)`. -/
theorem kappa_algebraic : mul (mul ⟨1, 1⟩ ⟨1, 1⟩) ⟨1, 1⟩ = ⟨10, 6⟩ := by decide

/-- `2(1+√3)(2+√3) = (1+√3)³`, the rationalised form of
`κ* = ln[(4−2z₀*)/(1−z₀*)²] = ln[2(5+3√3)]`. -/
theorem kappa_ratio :
    mul (mul ⟨2, 0⟩ ⟨1, 1⟩) ⟨2, 1⟩ = mul (mul ⟨1, 1⟩ ⟨1, 1⟩) ⟨1, 1⟩ := by decide

end ZS3

end EulerApproximants

#print axioms EulerApproximants.prime_pow_dvd_binom
#print axioms EulerApproximants.prime_pow_dvd_fact_lcm
#print axioms EulerApproximants.universal_clearing_Bnm
#print axioms EulerApproximants.universal_clearing_Gnmp
#print axioms EulerApproximants.harmNum_consistent
#print axioms EulerApproximants.harmonic_cleared
#print axioms EulerApproximants.factorial_harmonic_isInt
#print axioms EulerApproximants.f2Term_cleared
#print axioms EulerApproximants.Fnm2_cleared_m
#print axioms EulerApproximants.Fnm2_cleared
#print axioms EulerApproximants.f1Harm_legit
#print axioms EulerApproximants.f1Term_cleared
#print axioms EulerApproximants.Fnm1_cleared
#print axioms EulerApproximants.Lfrac_cleared
#print axioms EulerApproximants.Pnm_cleared
#print axioms EulerApproximants.Frac.isNat_add
#print axioms EulerApproximants.Frac.isNat_mul
#print axioms EulerApproximants.Frac.isNat_scale_sumTo
#print axioms EulerApproximants.Frac.natOver_cleared_nat
#print axioms EulerApproximants.Fnm2_cleared_nat
#print axioms EulerApproximants.Qnm_isNat
#print axioms EulerApproximants.ZS3.mul_comm'
#print axioms EulerApproximants.ZS3.u_quadratic
#print axioms EulerApproximants.ZS3.cstar2_quadratic
#print axioms EulerApproximants.ZS3.vieta_norm
#print axioms EulerApproximants.ZS3.cubic_at_optimum
#print axioms EulerApproximants.ZS3.four_im_sq
#print axioms EulerApproximants.ZS3.kappa_algebraic
#print axioms EulerApproximants.ZS3.kappa_ratio
