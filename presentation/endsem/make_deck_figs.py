# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "matplotlib", "pillow"]
# ///
"""Plots for the end-sem deck, drawn in the deck's colours from the data in the repository.

Run from the repo root:  uv run presentation/endsem/make_deck_figs.py
Writes transparent PNGs to presentation/endsem/assets/plots/.
Data: paper2/data/*.s2p (CST, two-port antenna), exports/*_directivity_digitized.csv (CST plots digitised),
simulation/results/gap_sweep/*.csv and simulation/results/gain/*.json (openEMS air-gap check).
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "presentation" / "endsem" / "assets" / "plots"
OUT.mkdir(parents=True, exist_ok=True)

INK, MUTED, GRID, BLUE, ACCENT = "#1B1F2A", "#6B6458", "#D9D1C3", "#2B5BA8", "#D9531E"
fams = {f.name for f in font_manager.fontManager.ttflist}
SANS = "Inter" if "Inter" in fams else "DejaVu Sans"
MONO = "JetBrains Mono" if "JetBrains Mono" in fams else "DejaVu Sans Mono"
plt.rcParams.update({
    "font.family": SANS, "font.size": 17, "axes.edgecolor": INK, "axes.labelcolor": INK,
    "axes.linewidth": 1.1, "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "legend.frameon": False, "savefig.transparent": True, "savefig.dpi": 150, "mathtext.fontset": "stixsans",
})


def mono_ticks(ax) -> None:
    for t in ax.get_xticklabels() + ax.get_yticklabels():
        t.set_fontfamily(MONO)
        t.set_fontsize(15)


def save(fig, name: str) -> None:
    fig.savefig(OUT / name, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    print("wrote", (OUT / name).relative_to(ROOT))


# ----------------------------------------------------------------------------- two-port antenna (CST .s2p)
def read_s2p(path: Path):
    rows = [[float(v) for v in ln.split()] for ln in path.read_text().splitlines()
            if ln.strip() and ln.strip()[0] not in "!#"]
    a = np.array(rows)
    f = a[:, 0]
    s11, s21, s12, s22 = (a[:, 1 + 2 * k] + 1j * a[:, 2 + 2 * k] for k in range(4))
    return f, s11, s21, s12, s22


def db(x):
    return 20 * np.log10(np.abs(x))


def ecc(s11, s21, s12, s22):
    num = np.abs(np.conj(s11) * s12 + np.conj(s21) * s22) ** 2
    den = (1 - abs(s11) ** 2 - abs(s21) ** 2) * (1 - abs(s22) ** 2 - abs(s12) ** 2)
    return num / den


NO = read_s2p(ROOT / "paper2/data/without_metasurface.s2p")
MS = read_s2p(ROOT / "paper2/data/with_metasurface.s2p")


def s11_split() -> None:
    """Same axes, side by side: without | with."""
    fig, axs = plt.subplots(1, 2, figsize=(15, 5.2), sharey=True)
    for ax, d, title, col in ((axs[0], NO, "without metasurface", INK), (axs[1], MS, "with metasurface", ACCENT)):
        f, s11, _, _, s22 = d
        ax.axhspan(-40, -10, color=BLUE, alpha=0.06, lw=0)
        ax.plot(f, db(s11), color=col, lw=2.4, label="$S_{11}$")
        ax.plot(f, db(s22), color=col, lw=1.6, ls=(0, (4, 2)), alpha=0.75, label="$S_{22}$")
        ax.axhline(-10, color=BLUE, lw=1.2, ls=(0, (2, 2)))
        ax.set_xlim(1.5, 15)
        ax.set_ylim(-35, 0)
        ax.set_xlabel("Frequency (GHz)")
        ax.set_title(title, fontsize=17, color=MUTED, loc="left", fontfamily=MONO)
        ax.legend(loc="lower right", fontsize=15)
        mono_ticks(ax)
    axs[1].axvspan(5.47, 5.76, color=ACCENT, alpha=0.18, lw=0)
    axs[1].annotate("5.47–5.76 GHz\nmisses by < 0.5 dB", (5.6, -9.6), (7.0, -3.5), fontsize=14, color=ACCENT,
                    fontfamily=MONO, arrowprops=dict(arrowstyle="-", color=ACCENT, lw=1))
    axs[0].set_ylabel("|S| (dB)")
    fig.tight_layout()
    save(fig, "mimo_s11_split.png")


def s21() -> None:
    fig, ax = plt.subplots(figsize=(15, 5.6))
    f0, _, a0, _, _ = NO
    f1, _, a1, _, _ = MS
    ax.fill_between(f1, db(a0), db(a1), where=db(a1) < db(a0), color=BLUE, alpha=0.12, lw=0,
                    interpolate=True, label="coupling lower with metasurface")
    ax.plot(f0, db(a0), color=INK, lw=1.8, ls=(0, (4, 2)), label="without")
    ax.plot(f1, db(a1), color=ACCENT, lw=2.4, label="with metasurface")
    ax.axhline(-15, color=BLUE, lw=1.1, ls=(0, (2, 2)))
    ax.axvspan(6, 10.6, color=BLUE, alpha=0.05, lw=0)
    ax.text(8.3, -3.2, "6–10.6 GHz: mean coupled power −15.9 → −21.8 dB", ha="center", fontsize=14,
            color=BLUE, fontfamily=MONO)
    ax.set_xlim(1.5, 15)
    ax.set_ylim(-55, 0)
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("$S_{21}$ (dB)")
    ax.legend(loc="lower right", fontsize=15, ncol=3)
    mono_ticks(ax)
    fig.tight_layout()
    save(fig, "mimo_s21.png")


def ecc_plot() -> None:
    fig, ax = plt.subplots(figsize=(11, 5.6))
    for d, col, ls, lab in ((NO, INK, (0, (4, 2)), "without"), (MS, ACCENT, "-", "with metasurface")):
        f, s11, s21_, s12, s22 = d
        ok = (db(s11) <= -10) & (db(s22) <= -10)
        e = np.where(ok, ecc(s11, s21_, s12, s22), np.nan)
        ax.semilogy(f, e, color=col, lw=2.0 if ls == "-" else 1.6, ls=ls, label=lab)
    ax.axhline(0.5, color=BLUE, lw=1.2, ls=(0, (2, 2)))
    ax.text(14.9, 0.6, "usual limit 0.5", ha="right", fontsize=14, color=BLUE, fontfamily=MONO)
    ax.set_xlim(1.5, 15)
    ax.set_ylim(1e-7, 30)
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("ECC (both ports matched)")
    ax.legend(loc="upper center", fontsize=15, ncol=2, bbox_to_anchor=(0.45, 1.0))
    mono_ticks(ax)
    fig.tight_layout()
    save(fig, "mimo_ecc.png")


# ----------------------------------------------------------------------------- single antenna directivity (digitised CST)
def read_csv(path: Path):
    rows = [ln.split(",") for ln in path.read_text().splitlines() if ln and not ln.startswith("#")]
    hdr, data = rows[0], np.array(rows[1:], float)
    return hdr, data


def directivity() -> None:
    _, a = read_csv(ROOT / "exports/single_final_directivity_digitized.csv")
    _, m = read_csv(ROOT / "exports/single_ms_directivity_digitized.csv")
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.axvspan(1, 2, color=MUTED, alpha=0.08, lw=0)
    ax.text(1.5, 9.3, "below the\nmatched band", ha="center", va="top", fontsize=13, color=MUTED, fontfamily=MONO)
    fm = np.linspace(max(a[0, 0], m[0, 0]), min(a[-1, 0], m[-1, 0]), 800)
    ya, ym = np.interp(fm, a[:, 0], a[:, 1]), np.interp(fm, m[:, 0], m[:, 1])
    ax.fill_between(fm, ya, ym, where=ym >= ya, color=ACCENT, alpha=0.16, lw=0, interpolate=True)
    ax.fill_between(fm, ya, ym, where=ym < ya, color=INK, alpha=0.14, lw=0, interpolate=True)
    ax.plot(a[:, 0], a[:, 1], color=INK, lw=1.8, ls=(0, (4, 2)), label="antenna alone")
    ax.plot(m[:, 0], m[:, 1], color=ACCENT, lw=2.6, label="with split-ring metasurface (2 mm)")
    k = np.argmax(m[:, 1])
    ax.plot(m[k, 0], m[k, 1], "o", color=ACCENT, ms=8)
    ax.annotate("8.8 dBi", (m[k, 0], m[k, 1]), (-80, -4), textcoords="offset points", fontsize=16,
                color=ACCENT, fontfamily=MONO, weight="bold")
    ax.annotate("3.7 dBi", (4.0, 3.7), (-95, 40), textcoords="offset points", fontsize=16, color=INK,
                fontfamily=MONO, arrowprops=dict(arrowstyle="-", color=INK, lw=1))
    ax.set_xlim(1, 6)
    ax.set_ylim(-4, 10)
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("Highest directivity, φ = 0° plane (dBi)")
    ax.legend(loc="lower right", fontsize=15)
    mono_ticks(ax)
    fig.tight_layout()
    save(fig, "single_directivity.png")


# ----------------------------------------------------------------------------- single antenna S11 (CST screenshots, traced)
def trace_cst(fn: str, y_top: float, y_bot: float):
    """Trace the red S11 curve of a CST screenshot (2288 x 959 px; plot box x 71..2168 px = 0..18 GHz,
    y 96..889 px = y_top..y_bot dB). One point per pixel column (about 8.6 MHz), about +/-0.05 dB.
    The CST marker table below the plot and the legend on the right are masked out."""
    a = np.asarray(Image.open(ROOT / fn).convert("RGB")).astype(int)
    red = (a[..., 0] > 180) & (a[..., 1] < 90) & (a[..., 2] < 90)
    red[:, 2170:] = False
    red[887:, :] = False
    red[:94, :] = False
    red[850:, 440:610] = False
    xs, ys = [], []
    for x in range(72, 2168):
        yy = np.nonzero(red[:, x])[0]
        if len(yy):
            xs.append(x)
            ys.append(np.median(yy))
    xs, ys = np.array(xs), np.array(ys)
    return (xs - 71) / (2168 - 71) * 18, y_top + (ys - 96) / (889 - 96) * (y_bot - y_top)


def single_s11() -> None:
    fa, da = trace_cst("figures/cst_single_final_s11_markers.png", 0, -35)
    fm, dm = trace_cst("figures/cst_single_ms_s11.png", 5, -30)
    # alone, with markers
    fig, ax = plt.subplots(figsize=(15, 5.8))
    ax.axvspan(2.16, 15.73, color=BLUE, alpha=0.07, lw=0)
    ax.plot(fa, da, color=INK, lw=2.6)
    ax.axhline(-10, color=BLUE, lw=1.2, ls=(0, (2, 2)))
    for k, (f0, v) in enumerate([(2.7275, -32.65), (4.7824, -21.182), (9.2265, -22.556), (14.32, -27.068)], 1):
        ax.plot(f0, v, "o", color=ACCENT, ms=9)
        ax.annotate(f"{f0:.2f} GHz\n{v:.2f} dB", (f0, v), (12, 22 if k == 1 else -6), textcoords="offset points",
                    fontsize=14, color=ACCENT, fontfamily=MONO, va="bottom" if k == 1 else "top")
    ax.set_xlim(0, 18)
    ax.set_ylim(-36, 1)
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("$S_{11}$ (dB)")
    mono_ticks(ax)
    fig.tight_layout()
    save(fig, "single_s11.png")
    # alone vs with the split-ring metasurface, same axes
    fig, axs = plt.subplots(1, 2, figsize=(15, 5.0), sharey=True)
    for ax, (f, d, title, col) in zip(axs, ((fa, da, "antenna alone", INK),
                                            (fm, dm, "with split rings, 2 mm, copper back", ACCENT))):
        ax.axhspan(-36, -10, color=BLUE, alpha=0.05, lw=0)
        ax.plot(f, d, color=col, lw=2.4)
        ax.axhline(-10, color=BLUE, lw=1.2, ls=(0, (2, 2)))
        ax.set_xlim(1, 18)
        ax.set_ylim(-36, 1)
        ax.set_xlabel("Frequency (GHz)")
        ax.set_title(title, fontsize=17, color=MUTED, loc="left", fontfamily=MONO)
        mono_ticks(ax)
    for lo, hi in ((3.0, 3.4), (4.5, 4.7), (5.1, 5.6)):
        axs[1].axvspan(lo, hi, color=ACCENT, alpha=0.22, lw=0)
    axs[1].text(6.0, -3.5, "3 mismatch bands\n3.0–3.4 · 4.5–4.7 · 5.1–5.6 GHz", fontsize=14, color=ACCENT,
                fontfamily=MONO, va="top")
    axs[0].set_ylabel("$S_{11}$ (dB)")
    fig.tight_layout()
    save(fig, "single_s11_split.png")


# ----------------------------------------------------------------------------- reflection phase needed at a 2 mm gap
def phase() -> None:
    f = np.linspace(1, 16, 400)
    req = np.degrees(2 * 2 * np.pi * f * 1e9 / 3e8 * 2e-3)          # 2 k0 h, h = 2 mm
    fig, ax = plt.subplots(figsize=(9, 5.6))
    ax.fill_between(f, req - 90, req + 90, color=BLUE, alpha=0.10, lw=0, label="±90° window: adds forward")
    ax.plot(f, req, color=BLUE, lw=2.4, label="phase needed, 2k₀h (h = 2 mm)")
    ax.axhline(180, color=ACCENT, lw=2, ls=(0, (5, 3)), label="metal plate, 180°")
    ax.set_xlim(1, 16)
    ax.set_ylim(-100, 270)
    ax.set_yticks([-90, 0, 90, 180, 270])
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("Reflection phase (deg)")
    ax.legend(loc="upper left", fontsize=14)
    mono_ticks(ax)
    fig.tight_layout()
    save(fig, "phase_window.png")


# ----------------------------------------------------------------------------- air-gap check (openEMS)
def gap_s11() -> None:
    g = ROOT / "simulation/results/gap_sweep"
    cases = [("half_bare_exact.csv", "antenna alone", INK, (0, (4, 2)), 1.8),
             ("half_ms_h03.90.csv", "split rings, h = 3.9 mm", ACCENT, "-", 2.4),
             ("half_ms_h30.00.csv", "split rings, h = 30 mm", BLUE, "-", 2.2),
             ("half_plate_h30.00.csv", "plain copper board, h = 30 mm", MUTED, (0, (1, 1.5)), 2.2)]
    fig, ax = plt.subplots(figsize=(14, 5.8))
    ax.axhspan(-40, -10, color=BLUE, alpha=0.05, lw=0)
    for fn, lab, col, ls, lw in cases:
        _, d = read_csv(g / fn)
        ax.plot(d[:, 0], d[:, 1], color=col, ls=ls, lw=lw, label=lab)
    ax.axhline(-10, color=BLUE, lw=1.1, ls=(0, (2, 2)))
    ax.annotate("low band lost\n(−1.5 dB at 2 GHz)", (2.0, -1.5), (3.6, -3.0), fontsize=14, color=ACCENT,
                fontfamily=MONO, arrowprops=dict(arrowstyle="-", color=ACCENT, lw=1))
    ax.set_xlim(1.5, 15)
    ax.set_ylim(-35, 0)
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("$S_{11}$ (dB), openEMS")
    ax.legend(loc="lower right", fontsize=14, ncol=2)
    mono_ticks(ax)
    fig.tight_layout()
    save(fig, "gap_s11.png")


def gap_gain() -> None:
    gdir = ROOT / "simulation/results/gain"
    fig, ax = plt.subplots(figsize=(9, 5.6))
    for fn, lab, col, ls in (("gain_bare.json", "antenna alone", INK, (0, (4, 2))),
                             ("gain_ms_h30.00.json", "split rings, h = 30 mm", BLUE, "-")):
        rows = json.loads((gdir / fn).read_text())["gain"]
        f = [r["f_GHz"] for r in rows]
        g = [r["G_broadside_dBi"] for r in rows]
        ax.plot(f, g, color=col, ls=ls, lw=2.2, marker="o", ms=5, label=lab)
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("Realised gain, front (dBi)")
    ax.legend(loc="lower left", fontsize=14)
    mono_ticks(ax)
    fig.tight_layout()
    save(fig, "gap_gain.png")


# ----------------------------------------------------------------------------- literature map (bands on a frequency ruler)
def lit_map() -> None:
    works = [  # name, lo, hi, isolation label, kind  (values from report Table 3)
        ("Yin 2021", 3, 20, "> 17 dB", "4 ports, no surface"),
        ("Wu 2022", 3.1, 13.1, "> 17 dB", "4 ports, no surface"),
        ("Zhang 2022", 2.9, 10.86, "> 22 dB", "4 ports, no surface"),
        ("Ahmad 2022", 3, 11, "> 20 dB", "4 ports, no surface"),
        ("Hasan 2022", 3.08, 7.75, "> 15.5 dB", "4 ports, copper-backed rings"),
        ("Alekya 2026", 2, 12, "> 25 dB", "4 ports, split-ring AMC"),
        ("This work", 1.74, 15, "> 12.8 dB", "2 parallel ports, patch grid, no copper back"),
    ]
    fig, ax = plt.subplots(figsize=(15, 6.2))
    ax.axvspan(3.1, 10.6, color=BLUE, alpha=0.06, lw=0)
    ax.text(6.85, len(works) - 0.35, "UWB 3.1–10.6 GHz", ha="center", fontsize=13, color=BLUE, fontfamily=MONO)
    for i, (n, lo, hi, iso, kind) in enumerate(works[::-1]):
        ours = n == "This work"
        col = ACCENT if ours else (BLUE if "surface" not in kind or "no surface" in kind else INK)
        ax.plot([lo, hi], [i, i], color=col, lw=9 if ours else 7, solid_capstyle="round",
                alpha=1 if ours else 0.85)
        ax.text(0.8, i, n, ha="right", va="center", fontsize=16, color=INK, weight="bold" if ours else "normal")
        ax.text(hi + 0.35, i, f"{iso} · {kind}", va="center", fontsize=13, color=MUTED, fontfamily=MONO)
    ax.set_xlim(0, 30)
    ax.set_xticks([1, 2, 3, 5, 10, 15, 20])
    ax.set_ylim(-0.8, len(works) - 0.1)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Frequency (GHz)")
    mono_ticks(ax)
    fig.tight_layout()
    save(fig, "lit_map.png")


def copy_images() -> None:
    """Copy the repo figures the deck uses into assets/img (crops CST sweep screenshots to the plot box)."""
    dst = ROOT / "presentation" / "endsem" / "assets" / "img"
    dst.mkdir(parents=True, exist_ok=True)
    for n in ("nits_logo.png", "cst_initial_antenna.png", "cst_final_antenna.png", "cst_metasurface_cell.png",
              "cst_metasurface_top.png", "cst_ms_array.png", "fig_stackup.png", "endsem_design_flow.png",
              "concept_pattern.png"):
        Image.open(ROOT / "figures" / n).save(dst / n)
    for n in ("cst_single_Lg_best.png", "cst_single_R_best.png"):
        Image.open(ROOT / "figures" / n).crop((0, 80, 2180, 930)).save(dst / n)
    # Paper 2 draft pictures (CST): model, both boards, 8 GHz patterns, realised gain vs frequency
    import zipfile
    with zipfile.ZipFile(ROOT / "paper2/Paper2_Decagonal_MIMO_PatchMetasurface.docx") as z:
        for i in (9, 10, 11, 15, 16, 17, 18, 20):
            (dst / f"p2_image{i}.png").write_bytes(z.read(f"word/media/image{i}.png"))
    print("copied images to", dst.relative_to(ROOT))


if __name__ == "__main__":
    copy_images()
    single_s11()
    s11_split()
    s21()
    ecc_plot()
    directivity()
    phase()
    gap_s11()
    gap_gain()
    lit_map()
