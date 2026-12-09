"""Redraw Fig. 9 (S-parameter ECC, with and without the patch board) from the CST Touchstone files."""
from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))
import mimo_metrics as mm  # noqa: E402

DATA = ROOT / "paper2/data"
OUT = ROOT / "report/figures_endsem/fig9_ecc.png"
CASES = (
    ("without_metasurface.s2p", "Without patch board", "#4d4d4d", "--"),
    ("with_metasurface.s2p", "With patch board", "#1f5fbf", "-"),
)


def read_s2p(path: Path) -> tuple[np.ndarray, np.ndarray]:
    rows = [line.split() for line in path.read_text().splitlines()
            if line.strip() and line[0] not in "!#"]
    a = np.array(rows, dtype=float)
    s = (a[:, 1::2] + 1j * a[:, 2::2]).reshape(-1, 2, 2)
    # Touchstone 2-port order is S11 S21 S12 S22, i.e. column-major.
    return a[:, 0], s.transpose(0, 2, 1)


def main() -> None:
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
                         "mathtext.fontset": "stix", "font.size": 12})
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for name, label, color, style in CASES:
        f, s = read_s2p(DATA / name)
        ecc = mm.ecc_from_s(s, 0, 1)
        s11 = 20 * np.log10(np.abs(s[:, 0, 0]))
        s22 = 20 * np.log10(np.abs(s[:, 1, 1]))
        matched = (s11 <= -10) & (s22 <= -10)
        start = f[np.argmax(matched)]
        shown = np.where(matched & (f >= start), ecc, np.nan)
        peak = np.nanmax(shown)
        print(f"{label}: matched from {start:.2f} GHz, peak ECC {peak:.3f} "
              f"at {f[np.nanargmax(shown)]:.2f} GHz")
        ax.plot(f, shown, color=color, ls=style, lw=1.8, label=f"{label} (peak {peak:.3f})")
    ax.axvspan(5.47, 5.76, color="#f0b429", alpha=0.25, lw=0,
               label="With board: ports not matched (5.47–5.76 GHz)")
    ax.set_xlim(1, 15)
    ax.set_ylim(0, 0.05)
    ax.set_xticks(range(1, 16))
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("ECC")
    ax.grid(color="#dddddd", lw=0.6)
    ax.text(14.9, 0.0485, "Usual limit ECC < 0.5 (far above this axis)", ha="right", va="top",
            fontsize=10, color="#555555")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.2), ncol=2, frameon=False, fontsize=10.5)
    fig.tight_layout()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=300)
    print(OUT)


if __name__ == "__main__":
    main()
