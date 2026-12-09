# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "matplotlib", "pillow"]
# ///
"""Regenerate end-sem plots and extract source figures from the two DOCX files."""

from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import matplotlib
import numpy as np
from PIL import Image

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.axes import Axes

ROOT = Path(__file__).resolve().parents[2]
ASSETS = Path(__file__).resolve().parent / "assets"
BLUE, GRID = "#15365b", "#dcd8ce"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 18,
    "text.color": BLUE, "axes.labelcolor": BLUE, "axes.edgecolor": BLUE,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID,
    "xtick.color": BLUE, "ytick.color": BLUE, "savefig.transparent": True,
})


def read_s2p(path: Path) -> tuple[np.ndarray, ...]:
    rows = np.loadtxt(path, comments=("!", "#"))
    return (rows[:, 0], *(rows[:, x] + 1j * rows[:, x + 1] for x in (1, 3, 5, 7)))


def db(values: np.ndarray) -> np.ndarray:
    return 20 * np.log10(np.abs(values))


def source_image(doc: ZipFile, number: int) -> Image.Image:
    return Image.open(BytesIO(doc.read(f"word/media/image{number}.png")))


def source_figures() -> tuple[np.ndarray, np.ndarray]:
    with ZipFile(ROOT / "report/EndSem_Report.docx") as report:
        for name, number in (("logo", 1), ("decagon", 2), ("cell", 6), ("rings", 7), ("assembly", 9)):
            image = source_image(report, number)
            if name == "decagon":
                image = image.crop((24, 30, 500, 446))
            image.save(ASSETS / "img" / f"{name}.png")
        # Trace the red curve from Fig. 3 in the short report. Axis box spans
        # 0–18 GHz and 0 to −35 dB. Exclude the marker box and the legend.
        image = np.asarray(source_image(report, 5).convert("RGB"))
    red = (image[..., 0] > 180) & (image[..., 1] < 90) & (image[..., 2] < 90)
    red[:94] = False
    red[887:] = False
    red[850:, 440:610] = False
    points = [(x, np.median(y)) for x in range(72, 2168) if (y := np.flatnonzero(red[:, x])).size]
    x, y = np.array(points).T

    with ZipFile(ROOT / "paper2/Paper2_Decagonal_MIMO_PatchMetasurface.docx") as paper:
        for name, number in (("ports", 10), ("patches", 11)):
            source_image(paper, number).save(ASSETS / "img" / f"{name}.png")
    return (x - 71) * 18 / (2168 - 71), -(y - 96) * 35 / (889 - 96)


def axis(ax: Axes, ylabel: str, xlim: tuple[float, float], ylim: tuple[float, float],
         ticks: list[int]) -> None:
    ax.set(xlabel="Frequency (GHz)", ylabel=ylabel, xlim=xlim, ylim=ylim, xticks=ticks)


def plot(name: str, wide: bool = False) -> Axes:
    fig = plt.figure(figsize=(10.5 if wide else 6.8, 4.2))
    fig.set_label(name)
    return fig.add_axes((0.095 if wide else 0.14, 0.17, 0.87 if wide else 0.82, 0.78))


def save(ax: Axes) -> None:
    fig = ax.figure
    fig.savefig(ASSETS / "plots" / f"{fig.get_label()}.png", dpi=180)
    plt.close(fig)


def single_plots(f: np.ndarray, reflection: np.ndarray) -> None:
    ax = plot("single_s11", wide=True)
    ax.axvspan(2.16, 15.73, color=BLUE, alpha=0.08)
    ax.plot(f, reflection, color=BLUE, lw=2.7)
    ax.axhline(-10, color=BLUE, ls="--", alpha=0.65)
    axis(ax, "S₁₁ (dB)", (0, 18), (-35, 0), list(range(0, 19, 2)))
    save(ax)
    # Digitised CST data underlying the directivity figure in both reports.
    for case in ("final", "ms"):
        with (ROOT / f"exports/single_{case}_directivity_digitized.csv").open() as data:
            rows = (line for line in data if not line.startswith(("#", "f_GHz")))
            f, d = np.loadtxt(rows, delimiter=",", unpack=True)
        ax = plot(f"directivity_{case}")
        ax.plot(f, d, color=BLUE, lw=2.7)
        axis(ax, "Directivity (dBi)", (2, 6), (-2, 10), [2, 3, 4, 5, 6])
        ax.set_yticks([-2, 0, 2, 4, 6, 8, 10])
        save(ax)


def mimo_plots() -> None:
    for case in ("without", "with"):
        f, s11, s21, s12, s22 = read_s2p(ROOT / f"paper2/data/{case}_metasurface.s2p")
        ax = plot(f"mimo_s11_{case}")
        ax.plot(f, db(s11), color=BLUE, lw=2.5, label="S₁₁")
        ax.plot(f, db(s22), color=BLUE, lw=1.9, ls="--", alpha=0.7, label="S₂₂")
        ax.axhline(-10, color=BLUE, ls=":", alpha=0.65)
        if case == "with":
            ax.axvspan(5.47, 5.76, color=BLUE, alpha=0.14)
        axis(ax, "Reflection (dB)", (1, 15), (-35, 0), [1, 3, 5, 7, 9, 11, 13, 15])
        ax.legend(loc="lower right", frameon=False)
        save(ax)

        ax = plot(f"mimo_s21_{case}")
        ax.axvspan(4.5, 15, color=BLUE, alpha=0.08)
        ax.plot(f, db(s21), color=BLUE, lw=2.5)
        axis(ax, "S₂₁ (dB)", (1, 15), (-55, 0), [1, 3, 5, 7, 9, 11, 13, 15])
        save(ax)

        matched = (db(s11) <= -10) & (db(s22) <= -10)
        numerator = abs(s11.conj() * s12 + s21.conj() * s22) ** 2
        denominator = (1 - abs(s11)**2 - abs(s21)**2) * (1 - abs(s22)**2 - abs(s12)**2)
        ax = plot(f"mimo_ecc_{case}")
        ax.semilogy(f, np.where(matched, numerator / denominator, np.nan), color=BLUE, lw=2.2)
        axis(ax, "ECC", (1, 15), (1e-7, 0.1), [1, 3, 5, 7, 9, 11, 13, 15])
        save(ax)


if __name__ == "__main__":
    single_plots(*source_figures())
    mimo_plots()
