"""Generate 4 publication-grade vector PDF figures directly from results/*.json
and results/*.csv into figures/.
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from common import FIGURES_DIR, RESULTS_DIR


plt.rcParams.update(
    {
        "font.family": "serif",
        "font.size": 10,
        "axes.labelsize": 11,
        "axes.titlesize": 11,
        "legend.fontsize": 8.5,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "figure.dpi": 300,
        "savefig.bbox": "tight",
    }
)


def make_fig1() -> None:
    """Fig 1: Refutation of Wolfs-Van Assche (2025) Sec 5 for p >= 2."""
    with open(RESULTS_DIR / "exp1_wva_correction.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    rows = data["asymptotics"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0))
    colors = {0: "#1f77b4", 1: "#2ca02c", 2: "#d62728", 3: "#9467bd", 4: "#ff7f0e", 5: "#8c564b"}

    for p in [0, 1, 2, 3, 4, 5]:
        a = p + 3
        sub = [r for r in rows if r["p"] == p]
        ns = [r["n"] for r in sub]
        vals = [r["ln_F_norm"] for r in sub]
        th = a * math.cos(2 * math.pi / a)
        ax1.plot(ns, vals, marker="o", ms=4, lw=1.6, color=colors[p], label=f"p={p} (lim={th:+.2f})")
        ax1.axhline(th, ls="--", lw=0.9, color=colors[p], alpha=0.55)

    ax1.axhline(0.0, color="black", lw=0.8, ls=":")
    ax1.set_xscale("log")
    ax1.set_xlabel(r"Index $n$ (log scale)")
    ax1.set_ylabel(r"$\ln|F_n^{(I|p)}(1)| \,/\, n^{(p+2)/(p+3)}$")
    ax1.set_title(r"(a) Sub-exponential growth of $|F_n^{(I|p)}(1)|$ for $p \geq 2$")
    ax1.legend(loc="upper left", ncol=2, frameon=True)
    ax1.grid(alpha=0.25)

    # Panel (b): True quality prefactor vs WVA Section 5 claim
    ps = np.arange(0, 10)
    a_vals = ps + 3.0
    wva_claim = a_vals
    true_pref = a_vals * (1.0 - np.cos(2.0 * np.pi / a_vals))
    ax2.plot(ps, wva_claim, "s--", color="#7f7f7f", lw=1.6, ms=5, label=r"WVA (2025, §5) claim: $p+3$")
    ax2.plot(ps, true_pref, "o-", color="#d62728", lw=2.0, ms=5, label=r"True limit: $(p+3)(1-\cos\frac{2\pi}{p+3})$")
    # Overlay n=400 observed points for p=0..6
    obs_ps = list(range(7))
    obs_vals = [
        [r for r in rows if r["p"] == p and r["n"] == 400][0]["neg_ln_dist_norm"]
        for p in obs_ps
    ]
    ax2.scatter(obs_ps, obs_vals, color="black", zorder=5, s=28, label=r"Observed ($n=400$)")
    ax2.set_xlabel(r"Iteration order $p$")
    ax2.set_ylabel(r"Decay prefactor in $n^{(p+2)/(p+3)}$")
    ax2.set_title(r"(b) Decay prefactor: WVA §5 claim vs. true saddle limit")
    ax2.legend(loc="upper left", frameon=True)
    ax2.grid(alpha=0.25)

    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "fig1_wva_correction.pdf")
    plt.close(fig)


def make_fig2() -> None:
    """Fig 2: Theorem 2 phase transition at alpha_c = 1/ln(2) and Theorem 3 convergence."""
    with open(RESULTS_DIR / "exp2_polylog_scaling.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0))

    alpha_c = data["alpha_c"]
    alphas = np.linspace(0.05, alpha_c - 0.005, 300)
    c_vals = []
    for al in alphas:
        u = np.exp(1.0 / al)
        c_vals.append(2.0 * np.pi**2 * u / (al * (u - 1.0) ** 2 * (2.0 - al * np.log(u - 1.0))))
    ax1.plot(alphas, c_vals, lw=2.2, color="#1f77b4", label=r"Exact $C(\alpha)$ on $(0, 1/\ln 2)$")
    ax1.axvline(alpha_c, ls="--", color="#d62728", lw=1.4, label=rf"Phase boundary $\alpha_c = 1/\ln 2 \approx {alpha_c:.3f}$")
    ax1.axhline(data["C_sup"], ls=":", color="#2ca02c", lw=1.3, label=rf"$\sup C(\alpha) = 2\pi^2\ln 2 \approx {data['C_sup']:.2f}$")

    # Overlay saddle n=10^25 points
    sad_pts = [r for r in data["thm2_saddle"] if r["log10_n"] == 25 and r["alpha"] < alpha_c]
    ax1.scatter([r["alpha"] for r in sad_pts], [r["r_ln2"] for r in sad_pts], color="black", s=28, zorder=5, label=r"Saddle ($n=10^{25}$)")
    ax1.set_xlabel(r"Scaling parameter $\alpha = p/\ln n$")
    ax1.set_ylabel(r"Quality coefficient $r(n)\,(\ln n)^2$")
    ax1.set_title(r"(a) Theorem 2 phase transition at $\alpha_c = 1/\ln 2$")
    ax1.set_xlim(0, 1.75)
    ax1.set_ylim(0, 15.5)
    ax1.legend(loc="lower right", frameon=True)
    ax1.grid(alpha=0.25)

    # Panel (b): Theorem 3 convergence of r*(ln n)^2 / ln(ln n) to 2*pi^2
    s_mp = data["thm3_saddle_mp"]
    ln_ns = [r["ln_n"] for r in s_mp]
    vals = [r["r_ln2_over_lnln"] for r in s_mp]
    ax2.plot(ln_ns, vals, "o-", color="#9467bd", lw=2.0, ms=6, label=r"$G_{n,m,p}(1)$ mpmath saddle")
    # Also plot direct mpmath points
    d_rows = data["thm3_direct"]
    ax2.scatter([math.log(r["n"]) for r in d_rows], [r["r_ln2_over_lnln"] for r in d_rows], color="#1f77b4", s=30, zorder=5, label=r"Direct evaluation ($n\leq 600$)")
    ax2.axhline(2 * math.pi**2, ls="--", color="#d62728", lw=1.4, label=rf"Limit $2\pi^2 \approx {2*math.pi**2:.2f}$")
    ax2.set_xscale("log")
    ax2.set_xlabel(r"$\ln n$ (log scale)")
    ax2.set_ylabel(r"$r(n)\,(\ln n)^2 \,/\, \ln\ln n$")
    ax2.set_title(r"(b) Theorem 3 two-scale family $G_{n,m,p}(1)$ at $x=1$")
    ax2.set_ylim(0, 22)
    ax2.legend(loc="lower right", frameon=True)
    ax2.grid(alpha=0.25)

    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "fig2_phase_transition.pdf")
    plt.close(fig)


def make_fig3() -> None:
    """Fig 3: Theorem 5 2D integrand landscape J_{n,m} and Laplace convergence to ln(8e)."""
    with open(RESULTS_DIR / "exp4_gaussian_peaked_record.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.0))

    # Panel (a): Normalized log-density of J_{n,m} integrand on [0.4, 0.999]^2 for n=20, m=160 (beta=8)
    n0, m0 = 20, 160
    grid = np.linspace(0.45, 0.996, 220)
    X, Y = np.meshgrid(grid, grid)
    U = X * Y
    log_dens = -(m0 + n0 + 2) * np.log(U) - m0 / U + n0 * np.log(1.0 - X) + n0 * np.log(1.0 - Y)
    log_dens -= np.max(log_dens)
    levels = np.linspace(-18, 0, 13)
    cf = ax1.contourf(X, Y, np.clip(log_dens, -18, 0), levels=levels, cmap="viridis")
    fig.colorbar(cf, ax=ax1, label=r"$\ln(\mathrm{integrand} / \max)$")
    # Mark exact saddle
    s_sad = 1.0 / math.sqrt(2 * (m0 / n0))
    ax1.plot(1 - s_sad, 1 - s_sad, "r*", ms=10, label=rf"Peak $\approx 1 - 1/\sqrt{{2\beta}}$")
    ax1.set_xlabel(r"$x$")
    ax1.set_ylabel(r"$y$")
    ax1.set_title(r"(a) Positive integrand $\mathcal{J}_{n,m}$ ($n=20, m=160$)")
    ax1.legend(loc="lower left", frameon=True)

    # Panel (b): c0_obs = -ln(B/F2)/n - ln(beta) vs beta for n=40, 80, 120
    lap = data["laplace_checks"]
    for n, col, mk in [(40, "#1f77b4", "s"), (80, "#ff7f0e", "^"), (120, "#2ca02c", "o")]:
        sub = [r for r in lap if r["n"] == n]
        ax2.plot([r["beta"] for r in sub], [r["c0_obs"] for r in sub], marker=mk, lw=1.6, ms=5, color=col, label=f"$n={n}$")
    ln8e = math.log(8.0 * math.e)
    ax2.axhline(ln8e, ls="--", color="#d62728", lw=1.5, label=rf"Limit $\ln(8e) \approx {ln8e:.4f}$")
    ax2.set_xscale("log", base=2)
    ax2.set_xlabel(r"Aspect ratio $\beta = m/n$")
    ax2.set_ylabel(r"$-\frac{1}{n}\ln\left(\frac{F_1}{F_2} - \gamma - \ln m\right) - \ln\beta$")
    ax2.set_title(r"(b) Laplace convergence to $\ln(8e) \approx 3.0794$")
    ax2.legend(loc="lower right", frameon=True)
    ax2.grid(alpha=0.25)

    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "fig3_double_integral_landscape.pdf")
    plt.close(fig)


def make_fig4() -> None:
    """Fig 4: Unified 7-method quality hierarchy r(Q) vs ln(Q)."""
    fig, ax = plt.subplots(figsize=(8.6, 4.6))

    Ls = np.logspace(2.3, 20.0, 200)
    curves = {
        "Aptekarev (2007): $\\sqrt{2}/(n^{1/2}\\ln n)$": [],
        "Rivoal (2009): $9/(2 n^{1/3}\\ln n)$": [],
        "Wolfs–Van Assche (2025, Thm 1.2): $4/(n^{1/4}\\ln n)$": [],
        "Theorem 2 ($x=1$, $p\\sim\\alpha\\ln n$): $C/(\\ln n)^2$": [],
        "Theorem 3 ($G_{n,m,p}(1)$): $2\\pi^2\\ln\\ln n/(\\ln n)^2$": [],
        "Theorem 4 (Scaled $F_n^{(I|0)}(X_n)$): $3\\ln(1+\\sqrt{3})/\\ln n$": [],
        "Theorem 5 (Double Integral $B_{n,m}(m)$): $\\ln\\ln n/\\ln n$": [],
    }
    for L in Ls:
        lnL = math.log(L)
        llnL = math.log(lnL)
        n1 = L / max(lnL - llnL, 0.5)
        ln_n1 = math.log(n1)
        lln_n1 = math.log(max(ln_n1, 1.05))
        n_apt = (0.5 * L) / max(math.log(0.5 * L) - math.log(max(math.log(0.5 * L), 1.1)), 0.5)
        curves["Aptekarev (2007): $\\sqrt{2}/(n^{1/2}\\ln n)$"].append(math.sqrt(2.0) / ((n_apt**0.5) * math.log(n_apt)))
        curves["Rivoal (2009): $9/(2 n^{1/3}\\ln n)$"].append(4.5 / ((n1 ** (1.0 / 3.0)) * ln_n1))
        curves["Wolfs–Van Assche (2025, Thm 1.2): $4/(n^{1/4}\\ln n)$"].append(4.0 / ((n1**0.25) * ln_n1))
        curves["Theorem 2 ($x=1$, $p\\sim\\alpha\\ln n$): $C/(\\ln n)^2$"].append((2.0 * math.pi**2 * math.log(2.0)) / (ln_n1**2))
        curves["Theorem 3 ($G_{n,m,p}(1)$): $2\\pi^2\\ln\\ln n/(\\ln n)^2$"].append((2.0 * math.pi**2 * lln_n1) / (ln_n1**2))
        curves["Theorem 4 (Scaled $F_n^{(I|0)}(X_n)$): $3\\ln(1+\\sqrt{3})/\\ln n$"].append((3.0 * math.log(1.0 + math.sqrt(3.0))) / ln_n1)
        curves["Theorem 5 (Double Integral $B_{n,m}(m)$): $\\ln\\ln n/\\ln n$"].append(lln_n1 / ln_n1)

    styles = [
        ("#7f7f7f", ":", 1.5),
        ("#8c564b", "-.", 1.6),
        ("#1f77b4", "--", 1.8),
        ("#2ca02c", "-", 1.8),
        ("#9467bd", "-", 1.8),
        ("#ff7f0e", "-", 2.1),
        ("#d62728", "-", 2.5),
    ]
    for (label, ys), (col, ls, lw) in zip(curves.items(), styles):
        ax.loglog(Ls, ys, color=col, ls=ls, lw=lw, label=label)

    ax.axhline(1.0, color="black", lw=1.4, ls="--", label="Irrationality threshold $r = 1$")
    ax.set_xlabel(r"Denominator scale $\ln Q$ (log scale)")
    ax.set_ylabel(r"Diophantine approximation quality $r(Q) = -\ln|\gamma - P/Q| / \ln Q$")
    ax.set_title(r"Hierarchy of Constructive Rational Approximations to Euler's Constant $\gamma$")
    ax.set_ylim(1e-7, 2.5)
    ax.legend(loc="lower left", frameon=True, fontsize=8.0)
    ax.grid(True, which="both", alpha=0.22)

    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "fig4_quality_hierarchy.pdf")
    plt.close(fig)


def main() -> None:
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    print(f"Generated 4 PDF figures in {FIGURES_DIR}")


if __name__ == "__main__":
    main()
