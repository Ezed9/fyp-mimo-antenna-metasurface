from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "paper2" / "data"
OUT = ROOT / "report" / "figures" / "ecc_continuous.png"


def load_s2p(path: Path) -> tuple[np.ndarray, np.ndarray]:
    rows = [line.split() for line in path.read_text().splitlines() if line and line[0] not in "!#"]
    a = np.array(rows, dtype=float)
    s = (a[:, 1::2] + 1j * a[:, 2::2]).reshape(-1, 2, 2).transpose(0, 2, 1)  # Touchstone order: S11 S21 S12 S22
    return a[:, 0], s


def ecc(s: np.ndarray) -> np.ndarray:
    s11, s21, s12, s22 = s[:, 0, 0], s[:, 1, 0], s[:, 0, 1], s[:, 1, 1]
    num = np.abs(np.conj(s11) * s12 + np.conj(s21) * s22) ** 2
    den = (1 - np.abs(s11) ** 2 - np.abs(s21) ** 2) * (1 - np.abs(s22) ** 2 - np.abs(s12) ** 2)
    return num / den


def main() -> None:
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "font.size": 12})
    fig, ax = plt.subplots(figsize=(9, 4.2), dpi=200)
    for name, start, style in (("without_metasurface", 1.80, dict(color="#444", ls="--", lw=1.6, label="without the metasurface")),
                               ("with_metasurface", 1.74, dict(color="#2b5aa8", lw=1.8, label="with the metasurface"))):
        f, s = load_s2p(DATA / f"{name}.s2p")
        keep = f >= start
        ax.semilogy(f[keep], ecc(s)[keep], **style)
    ax.axhline(0.5, color="k", ls=":", lw=1.2)
    ax.set(xlim=(1, 15), ylim=(1e-8, 1), xlabel="Frequency (GHz)", ylabel="ECC", xticks=range(1, 16))
    ax.grid(True, color="#ddd", lw=0.8)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.13), ncol=2, frameon=False)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight")


if __name__ == "__main__":
    main()
