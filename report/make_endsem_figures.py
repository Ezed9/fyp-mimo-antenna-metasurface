# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=1.26", "matplotlib>=3.8"]
# ///
"""Report-sized MIMO plots for the end-semester report, drawn from the CST Touchstone exports of paper 2.

Reads paper2/data/without_metasurface.s2p and paper2/data/with_metasurface.s2p and writes
figures/endsem_mimo_s11_s22.png, figures/endsem_mimo_s21.png and figures/endsem_mimo_ecc.png. The plots use
large fonts so that the tick labels stay readable when the figure is printed at the full text width.

It also prints the numbers quoted in the report (band edges, isolation, ECC), so they can be checked against the
paper draft. The ECC formula is the S-parameter one used in the paper (Blanch et al.):
    ECC = |S11* S12 + S21* S22|^2 / ((1 - |S11|^2 - |S21|^2)(1 - |S22|^2 - |S12|^2)).

Run:  uv run report/make_endsem_figures.py
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "paper2" / "data"
FIGS = ROOT / "figures"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
    "font.size": 15,
    "axes.labelsize": 16,
    "legend.fontsize": 14,
    "xtick.labelsize": 14,
    "ytick.labelsize": 14,
    "axes.linewidth": 1.0,
    "savefig.dpi": 200,
})
C_NO, C_MS = "#555555", "#1f5fa8"


def read_s2p(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Frequency (GHz) and S (F, 2, 2) from a 2-port Touchstone file in RI format, N11 N21 N12 N22 order."""
    rows = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line[0] in "!#":
            continue
        rows.append([float(v) for v in line.split()])
    a = np.array(rows)
    f = a[:, 0]
    s11, s21, s12, s22 = (a[:, 1 + 2 * k] + 1j * a[:, 2 + 2 * k] for k in range(4))
    S = np.empty((len(f), 2, 2), complex)
    S[:, 0, 0], S[:, 1, 0], S[:, 0, 1], S[:, 1, 1] = s11, s21, s12, s22
    return f, S


def db(x: np.ndarray) -> np.ndarray:
    return 20 * np.log10(np.abs(x))


def ecc(S: np.ndarray) -> np.ndarray:
    s11, s12, s21, s22 = S[:, 0, 0], S[:, 0, 1], S[:, 1, 0], S[:, 1, 1]
    num = np.abs(np.conj(s11) * s12 + np.conj(s21) * s22) ** 2
    den = (1 - abs(s11) ** 2 - abs(s21) ** 2) * (1 - abs(s22) ** 2 - abs(s12) ** 2)
    return num / den


def ccl(S: np.ndarray) -> np.ndarray:
    """Channel capacity loss, -log2 det(I - S^H S), bit/s/Hz."""
    psi = np.eye(2)[None] - np.conj(np.transpose(S, (0, 2, 1))) @ S
    return -np.log2(np.real(np.linalg.det(psi)))


def ranges(f: np.ndarray, ok: np.ndarray) -> list[tuple[float, float]]:
    out, start = [], None
    for k, v in enumerate(ok):
        if v and start is None:
            start = k
        if not v and start is not None:
            out.append((f[start], f[k - 1]))
            start = None
    if start is not None:
        out.append((f[start], f[-1]))
    return [(round(float(a), 2), round(float(b), 2)) for a, b in out]


def summary(name: str, f: np.ndarray, S: np.ndarray) -> dict:
    s11, s22, s21 = db(S[:, 0, 0]), db(S[:, 1, 1]), db(S[:, 1, 0])
    matched = (s11 <= -10) & (s22 <= -10)
    e = ecc(S)
    above45 = f >= 4.5
    band = (f >= 6) & (f <= 10.6)
    mean_coupled = 10 * np.log10(np.mean(np.abs(S[band, 1, 0]) ** 2))
    iso_m = -s21[matched]
    out = {
        "S11<=-10": ranges(f, s11 <= -10),
        "S22<=-10": ranges(f, s22 <= -10),
        "both matched": ranges(f, matched),
        "max |S21| (dB) and f": (round(float(s21.max()), 1), round(float(f[s21.argmax()]), 2)),
        "min isolation above 4.5 GHz (dB)": round(float(-s21[above45].max()), 1),
        "min isolation above 3.1 GHz (dB)": round(float(-s21[f >= 3.1].max()), 1),
        "mean coupled power 6-10.6 GHz (dB)": round(float(mean_coupled), 1),
        "share of matched range with isolation >= 15 dB (%)": round(100 * float(np.mean(iso_m >= 15))),
        "share of matched range with isolation >= 20 dB (%)": round(100 * float(np.mean(iso_m >= 20))),
        "max ECC over matched range": round(float(e[matched].max()), 4),
        "max ECC over 3.1-10.6 GHz": round(float(e[(f >= 3.1) & (f <= 10.6)].max()), 4),
        "share of matched range with ECC < 0.01 (%)": round(100 * float(np.mean(e[matched] < 0.01))),
        "min diversity gain 10*sqrt(1-ECC) over matched range (dB)": round(float(np.min(10 * np.sqrt(1 - e[matched]))), 2),
        "max CCL over matched range (bit/s/Hz)": round(float(ccl(S)[matched].max()), 2),
        "share of matched range with CCL < 0.4 (%)": round(100 * float(np.mean(ccl(S)[matched] < 0.4))),
    }
    print(f"--- {name}")
    for k, v in out.items():
        print(f"  {k}: {v}")
    return out


def design_flow() -> None:
    """Whole-project design flow: two rows of steps, done steps filled, the remaining one dashed."""
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    steps = [
        "1. Initial antenna\nR = 15 mm, L$_g$ = \u221220 mm", "2. Ground position\nsweep (L$_g$)",
        "3. Patch size\nsweep (R)", "4. Optimised\nsingle antenna", "5. Split-ring\nmetasurface (6 \u00d7 5)",
        "6. Directivity with and\nwithout metasurface", "7. Air-gap check\n(second solver)",
        "8. Two-port MIMO\n(R = 13 mm)", "9. Rectangular-patch\nmetasurface, 3.4 mm gap",
        "10. S-parameters, ECC,\npatterns and gain", "11. Fabrication and\nmeasurement",
    ]
    state = ["done"] * 7 + ["wip"] * 3 + ["todo"]  # 8-10 are still being refined
    fill = {"done": "#1f4e79", "wip": "#d6e4f0", "todo": "white"}
    fig, ax = plt.subplots(figsize=(12, 5.4))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.6)
    ax.axis("off")
    w, h = 2.05, 1.15
    pos = []
    for k in range(11):
        row, col = divmod(k, 4)
        x = 0.35 + col * 2.95 if row % 2 == 0 else 0.35 + (3 - col) * 2.95
        y = 5.0 - row * 2.05
        pos.append((x, y))
    for k, ((x, y), text, s) in enumerate(zip(pos, steps, state)):
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.12",
                             fc=fill[s], ec="#1f4e79", lw=1.6, ls="--" if s == "todo" else "-")
        ax.add_patch(box)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=12.5,
                color="white" if s == "done" else "#1f4e79")
        if s == "wip":
            ax.text(x + w - 0.08, y + h - 0.1, "in progress", ha="right", va="top", fontsize=9, style="italic",
                    color="#1f4e79")
        if k:
            (x0, y0), (x1, y1) = pos[k - 1], (x, y)
            if abs(y0 - y1) < 1e-6:
                a, b = ((x0 + w, y0 + h / 2), (x1, y1 + h / 2)) if x1 > x0 else ((x0, y0 + h / 2), (x1 + w, y1 + h / 2))
            else:
                a, b = (x0 + w / 2, y0), (x1 + w / 2, y1 + h)
            ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=16, color="#333333", lw=1.4))
    ax.text(6.0, 0.55, "Dark: done.    Light: in progress (refining the design).    Dashed: not started.", ha="center", fontsize=12.5,
            color="#333333")
    fig.tight_layout()
    fig.savefig(FIGS / "endsem_design_flow.png")
    plt.close(fig)


EQUATIONS = {
    "phase": r"$\varphi_R - 2k_0h = 2n\pi$",
    "fl": r"$f_L = \dfrac{7.2}{(l + r + p)\,k}\ \mathrm{GHz}$",
    "ecc": r"$\rho_e = \dfrac{|\overline{S_{11}}\,S_{12} + \overline{S_{21}}\,S_{22}|^2}"
           r"{(1 - |S_{11}|^2 - |S_{21}|^2)\,(1 - |S_{22}|^2 - |S_{12}|^2)}$",
    "dg": r"$\mathrm{DG} = 10\sqrt{1 - \rho_e}\ \mathrm{dB}$",
    "ccl": r"$\mathrm{CCL} = -\log_2 \det\,(\mathbf{I} - \mathbf{S}^{H}\mathbf{S})$",
    "fbw": r"$\mathrm{FBW} = \dfrac{2\,(f_H - f_L)}{f_H + f_L}$",
}


def equations() -> None:
    """Equations as images (figures/endsem_eq_*.png): they print the same in Word and in LibreOffice."""
    with plt.rc_context({"mathtext.fontset": "stix", "font.family": "STIXGeneral"}):
        for name, tex in EQUATIONS.items():
            fig = plt.figure(figsize=(0.01, 0.01))
            fig.text(0, 0, tex, fontsize=12)
            fig.savefig(FIGS / f"endsem_eq_{name}.png", dpi=600, bbox_inches="tight", pad_inches=0.02,
                        transparent=False, facecolor="white")
            plt.close(fig)


def main() -> None:
    equations()
    design_flow()
    f0, S0 = read_s2p(DATA / "without_metasurface.s2p")
    f1, S1 = read_s2p(DATA / "with_metasurface.s2p")
    summary("without the metasurface", f0, S0)
    summary("with the metasurface", f1, S1)

    # Reflection coefficients of both ports
    fig, axes = plt.subplots(2, 1, figsize=(10, 8.2), sharex=True)
    for ax, (i, lab) in zip(axes, ((0, "|S$_{11}$| (dB)"), (1, "|S$_{22}$| (dB)"))):
        ax.plot(f0, db(S0[:, i, i]), "--", color=C_NO, lw=1.8, label="Without metasurface")
        ax.plot(f1, db(S1[:, i, i]), "-", color=C_MS, lw=2.0, label="With metasurface")
        ax.axhline(-10, color="#b03030", lw=1.2, ls=":")
        ax.set_ylabel(lab)
        ax.set_ylim(-35, 0)
        ax.set_xlim(1, 15)
        ax.grid(alpha=0.35)
    axes[0].legend(loc="lower right", ncol=2, frameon=True)
    axes[1].set_xlabel("Frequency (GHz)")
    axes[1].set_xticks(range(1, 16))
    fig.tight_layout()
    fig.savefig(FIGS / "endsem_mimo_s11_s22.png")
    plt.close(fig)

    # Coupling between the ports
    fig, ax = plt.subplots(figsize=(10, 5.0))
    ax.plot(f0, db(S0[:, 1, 0]), "--", color=C_NO, lw=1.8, label="Without metasurface")
    ax.plot(f1, db(S1[:, 1, 0]), "-", color=C_MS, lw=2.0, label="With metasurface")
    ax.axhline(-15, color="#b03030", lw=1.2, ls=":")
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("|S$_{21}$| (dB)")
    ax.set_xlim(1, 15)
    ax.set_xticks(range(1, 16))
    ax.set_ylim(-55, 0)
    ax.grid(alpha=0.35)
    ax.legend(loc="lower left", ncol=2, frameon=True)
    fig.tight_layout()
    fig.savefig(FIGS / "endsem_mimo_s21.png")
    plt.close(fig)

    # ECC over the frequencies where both ports are matched
    fig, ax = plt.subplots(figsize=(10, 5.0))
    for f, S, style, col, lab in ((f0, S0, "--", C_NO, "Without metasurface"),
                                  (f1, S1, "-", C_MS, "With metasurface")):
        e = ecc(S)
        m = (db(S[:, 0, 0]) <= -10) & (db(S[:, 1, 1]) <= -10)
        ax.semilogy(f, np.where(m, e, np.nan), style, color=col, lw=1.8, label=lab)
    ax.axhline(0.5, color="#b03030", lw=1.2, ls=":")
    ax.text(14.9, 0.6, "ECC = 0.5", ha="right", va="bottom", fontsize=13, color="#b03030")
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("ECC")
    ax.set_xlim(1, 15)
    ax.set_xticks(range(1, 16))
    ax.set_ylim(1e-8, 2)
    ax.grid(alpha=0.35, which="major")
    ax.legend(loc="lower right", ncol=2, frameon=True)
    fig.tight_layout()
    fig.savefig(FIGS / "endsem_mimo_ecc.png")
    plt.close(fig)
    print("wrote figures/endsem_mimo_s11_s22.png, endsem_mimo_s21.png, endsem_mimo_ecc.png")


if __name__ == "__main__":
    main()
