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
    ("without_metasurface.s2p", "without the metasurface", "#4d4d4d", "--"),
    ("with_metasurface.s2p", "with the metasurface", "#1f5fbf", "-"),
)


def read_s2p(path: Path) -> tuple[np.ndarray, np.ndarray]:
    rows = [line.split() for line in path.read_text().splitlines()
            if line.strip() and line[0] not in "!#"]
    a = np.array(rows, dtype=float)
    s = (a[:, 1::2] + 1j * a[:, 2::2]).reshape(-1, 2, 2)
    # Touchstone 2-port order is S11 S21 S12 S22, i.e. column-major.
    return a[:, 0], s.transpose(0, 2, 1)


def main() -> None:
    # Same look as the paper-2 figures (Figs. 7 and 8): Times, legend on top, log ECC axis.
    plt.rcParams.update({"font.family": "serif",
                         "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
                         "mathtext.fontset": "stix", "font.size": 15})
    fig, ax = plt.subplots(figsize=(9.9, 4.8))
    for name, label, color, style in CASES:
        f, s = read_s2p(DATA / name)
        ecc = mm.ecc_from_s(s, 0, 1)
        s11 = 20 * np.log10(np.abs(s[:, 0, 0]))
        s22 = 20 * np.log10(np.abs(s[:, 1, 1]))
        matched = (s11 <= -10) & (s22 <= -10)
        shown = np.where(matched, ecc, np.nan)
        print(f"{label}: matched from {f[np.argmax(matched)]:.2f} GHz, peak ECC "
              f"{np.nanmax(shown):.3f} at {f[np.nanargmax(shown)]:.2f} GHz")
        ax.semilogy(f, shown, color=color, ls=style, lw=1.8, label=label)
    # The 5.47-5.76 GHz band is left out because the ports are not matched there.
    ax.axvspan(5.47, 5.76, color="#cccccc", alpha=0.6, lw=0)
    ax.text(5.615, 0.15, "not\nmatched", ha="center", va="top", fontsize=11, color="#444444")
    ax.axhline(0.5, color="#b03030", lw=1.2, ls=":")
    ax.text(14.9, 0.42, "ECC = 0.5 limit", ha="right", va="top", fontsize=13, color="#b03030")
    # Below 1e-4 the dips are only numerical nulls, so the axis stops there.
    ax.set_ylim(1e-4, 1)
    ax.set_xlim(1, 15)
    ax.set_xticks(range(1, 16))
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("ECC")
    ax.grid(which="major", color="#dddddd", lw=0.6)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False)
    fig.tight_layout()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=400)
    print(OUT)


if __name__ == "__main__":
    main()
