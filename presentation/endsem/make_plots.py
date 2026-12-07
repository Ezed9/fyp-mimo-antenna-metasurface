# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "matplotlib"]
# ///
"""Plots for the end-sem deck, drawn in the deck's colours.

Run from the repo root:  uv run presentation/endsem/make_plots.py
Writes PNGs to presentation/endsem/plots/.
Data used (nothing is typed in by hand):
  paper2/data/{with,without}_metasurface.s2p          CST, 1-15 GHz, 2 ports
  simulation/results/reference/cst_bare_s11_digitized.csv   CST single antenna S11 (digitised)
  simulation/results/gap_sweep/*.csv                 openEMS air-gap sweep (single antenna)
  exports/single_*_directivity_digitized.csv         CST directivity, 1-6 GHz (digitised)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "plots"
OUT.mkdir(exist_ok=True)
FONTS = Path(__file__).resolve().parent / "fonts"
for f in FONTS.glob("*.ttf"):
    font_manager.fontManager.addfont(str(f))

PAPER = "#F3F1EA"
INK = "#15171C"
MUTED = "#5E6472"
GRID = "#D9D5C9"
BLUE = "#2340D9"     # with metasurface (lead series)
GREY = "#7A7F8C"     # without / baseline (quiet series, dashed)
ORANGE = "#E4572E"   # accent: limits, problem regions

plt.rcParams.update({
    "font.family": "Inter",
    "font.size": 15,
    "axes.edgecolor": MUTED,
    "axes.labelcolor": INK,
    "axes.linewidth": 1.0,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.facecolor": PAPER,
    "figure.facecolor": PAPER,
    "savefig.facecolor": PAPER,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "legend.frameon": False,
})


def read_s2p(name):
    d = np.loadtxt(ROOT / "paper2" / "data" / f"{name}_metasurface.s2p", comments=("!", "#"))
    f = d[:, 0]
    s = [d[:, 1 + 2 * i] + 1j * d[:, 2 + 2 * i] for i in range(4)]
    return f, s[0], s[1], s[2], s[3]   # S11, S21, S12, S22 (Touchstone 2-port order)


def db(x):
    return 20 * np.log10(np.abs(x))


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print("wrote", OUT / name)


def ecc(s11, s21, s12, s22):
    num = np.abs(np.conj(s11) * s12 + np.conj(s21) * s22) ** 2
    den = (1 - np.abs(s11) ** 2 - np.abs(s21) ** 2) * (1 - np.abs(s22) ** 2 - np.abs(s12) ** 2)
    return num / den


fw, s11w, s21w, s12w, s22w = read_s2p("with")
fo, s11o, s21o, s12o, s22o = read_s2p("without")
NOTCH = (5.47, 5.76)  # paper 2: both ports above -10 dB here with the metasurface

# ---------- paper 2: |S11| ----------
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.axvspan(*NOTCH, color=ORANGE, alpha=0.18, lw=0)
ax.plot(fo, db(s11o), color=GREY, lw=2, ls=(0, (5, 3)), label="without metasurface")
ax.plot(fw, db(s11w), color=BLUE, lw=2.4, label="with metasurface")
ax.axhline(-10, color=ORANGE, lw=1.2, ls=":")
ax.text(14.9, -9.2, "−10 dB", color=ORANGE, ha="right", va="bottom", fontsize=13)
ax.annotate("5.47–5.76 GHz\nmisses by < 0.5 dB", xy=(5.6, -9.6), xytext=(6.6, -3.2),
            fontsize=13, color=INK, arrowprops=dict(arrowstyle="-", color=INK, lw=1))
ax.set_xlim(1, 15); ax.set_ylim(-32, 0)
ax.set_xlabel("Frequency (GHz)"); ax.set_ylabel("|S11| (dB)")
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=3, fontsize=13, handlelength=2.4, borderaxespad=0)
save(fig, "p2_s11.png")

# ---------- paper 2: |S21| ----------
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.axvspan(6, 10.6, color=BLUE, alpha=0.07, lw=0)
ax.plot(fo, db(s21o), color=GREY, lw=2, ls=(0, (5, 3)), label="without metasurface")
ax.plot(fw, db(s21w), color=BLUE, lw=2.4, label="with metasurface")
ax.text(8.3, -51.5, "6–10.6 GHz: 5.8 dB less coupling", ha="center", va="bottom", fontsize=13, color=INK)
ax.annotate("low end: −6.7 dB with, −7.7 dB without", xy=(1.76, db(s21w)[np.argmin(np.abs(fw - 1.76))]),
            xytext=(3.0, -4.5), va="center", fontsize=13, color=INK, arrowprops=dict(arrowstyle="-", color=INK, lw=1))
ax.set_xlim(1, 15); ax.set_ylim(-53, 0)
ax.set_xlabel("Frequency (GHz)"); ax.set_ylabel("|S21| (dB)")
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=3, fontsize=13, handlelength=2.4, borderaxespad=0)
save(fig, "p2_s21.png")

# ---------- paper 2: ECC (log scale) ----------
def matched(f, a, b):
    return (db(a) <= -10) & (db(b) <= -10)

fig, ax = plt.subplots(figsize=(9, 4.4))
mo = matched(fo, s11o, s22o); mw = matched(fw, s11w, s22w)
eo = np.where(mo, ecc(s11o, s21o, s12o, s22o), np.nan)
ew = np.where(mw, ecc(s11w, s21w, s12w, s22w), np.nan)
ax.semilogy(fo, eo, color=GREY, lw=2, ls=(0, (5, 3)), label="without metasurface")
ax.semilogy(fw, ew, color=BLUE, lw=2.4, label="with metasurface")
ax.axhline(0.5, color=ORANGE, lw=1.4, ls=":")
ax.text(14.9, 0.56, "usual limit 0.5", color=ORANGE, ha="right", va="bottom", fontsize=13)
ax.set_xlim(1, 15); ax.set_ylim(1e-5, 1.5)
ax.set_xlabel("Frequency (GHz)"); ax.set_ylabel("ECC (from S-parameters)")
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=3, fontsize=13, handlelength=2.4, borderaxespad=0)
save(fig, "p2_ecc.png")
ecc_w, ecc_o = np.nanmax(ew), np.nanmax(eo)
print(f"max ECC over matched range: with {ecc_w:.4f}, without {ecc_o:.4f}")
print(f"min DG = 10*sqrt(1-ECC): with {10*np.sqrt(1-ecc_w):.2f} dB, without {10*np.sqrt(1-ecc_o):.2f} dB")

# ---------- single antenna: CST S11 (digitised) ----------
d = np.loadtxt(ROOT / "simulation/results/reference/cst_bare_s11_digitized.csv", delimiter=",", comments="#")
f, s = d[:, 0], d[:, 1]
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.axvspan(2.16, 15.73, color=BLUE, alpha=0.08, lw=0)
ax.plot(f, s, color=BLUE, lw=2.4)
ax.axhline(-10, color=ORANGE, lw=1.2, ls=":")
ax.text(17.8, -9.2, "−10 dB", color=ORANGE, ha="right", va="bottom", fontsize=13)
ax.text(8.95, -36.5, "2.16 – 15.73 GHz   ·   13.6 GHz below −10 dB", ha="center", fontsize=14, color=INK)
ax.set_xlim(1, 18); ax.set_ylim(-40, 0)
ax.set_xlabel("Frequency (GHz)"); ax.set_ylabel("|S11| (dB)")
save(fig, "single_s11.png")

# ---------- single antenna: air-gap sweep (openEMS) ----------
GS = ROOT / "simulation/results/gap_sweep"
def gs(name):
    a = np.loadtxt(GS / name, delimiter=",", skiprows=1)
    return a[:, 0], a[:, 1]
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.axvspan(2.0, 4.3, color=ORANGE, alpha=0.12, lw=0)
for name, lab, col, ls, lw in [
    ("half_bare_exact.csv", "antenna alone", GREY, (0, (5, 3)), 2),
    ("half_ms_h03.90.csv", "SRR metasurface, h = 3.9 mm", ORANGE, "-", 2.2),
    ("half_ms_h30.00.csv", "SRR metasurface, h = 30 mm", BLUE, "-", 2.4),
]:
    x, y = gs(name)
    ax.plot(x, y, color=col, ls=ls, lw=lw, label=lab)
ax.axhline(-10, color=INK, lw=1, ls=":")
ax.text(4.5, -2.5, "h = 3.9 mm: unmatched 2.0–4.3 GHz", ha="left", va="top", fontsize=13, color=INK)
ax.set_xlim(1.5, 15); ax.set_ylim(-35, 0)
ax.set_xlabel("Frequency (GHz)"); ax.set_ylabel("|S11| (dB)")
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=3, fontsize=13, handlelength=2.4, borderaxespad=0)
save(fig, "gap_sweep.png")

# ---------- single antenna: directivity 1-6 GHz (CST, digitised) ----------
def dcsv(name):
    a = np.genfromtxt(ROOT / "exports" / name, delimiter=",", comments="#", skip_header=6)
    return a[:, 0], a[:, 1]
fa, da = dcsv("single_final_directivity_digitized.csv")
fm, dm = dcsv("single_ms_directivity_digitized.csv")
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.axvspan(1, 2, color=GRID, alpha=0.6, lw=0)
ax.text(1.5, 9.3, "not\nmatched", ha="center", va="top", fontsize=12, color=MUTED)
ax.plot(fa, da, color=GREY, lw=2, ls=(0, (5, 3)), label="antenna alone")
ax.plot(fm, dm, color=BLUE, lw=2.4, label="with SRR metasurface, 2 mm")
i = np.argmax(dm)
ax.plot(fm[i], dm[i], "o", ms=9, color=BLUE, mec=PAPER, mew=2)
ax.text(fm[i] - 0.08, dm[i] + 0.2, "8.8 dBi", ha="right", va="bottom", fontsize=14, color=INK, weight=600)
ax.set_xlim(1, 6); ax.set_ylim(-4, 10)
ax.set_xlabel("Frequency (GHz)"); ax.set_ylabel("Directivity, φ = 0° (dBi)")
ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=3, fontsize=13, handlelength=2.4, borderaxespad=0)
save(fig, "single_directivity.png")
