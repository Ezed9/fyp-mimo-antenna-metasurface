from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon, Rectangle

OUT = Path(__file__).resolve().parent / "figures" / "single_geometry_dims.png"

# Values from the submitted mid-sem (R, Lg, p, Wf, g, board, patch centre) and the long report (ground 18 x 23 mm).
B, R, LG, P, WF, G = 50.0, 15.0, -7.0, 0.73, 3.0, 0.5
WG = (B - WF - 2 * G) / 2
CY = LG + P + R * np.cos(np.pi / 10)  # decagon with a flat bottom edge


def dim(ax: plt.Axes, a: tuple[float, float], b: tuple[float, float], text: str, off: tuple[float, float] = (0, 0),
        **kw: object) -> None:
    ax.annotate("", a, b, arrowprops=dict(arrowstyle="<->", lw=1.1, color="k", shrinkA=0, shrinkB=0))
    ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], text, ha="center", va="center", fontsize=12, **kw)


def main() -> None:
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"]})
    fig, ax = plt.subplots(figsize=(5.2, 5.4), dpi=220)
    copper, sub = "#9a9a9a", "#e9eef5"
    ax.imshow(plt.imread(OUT.parent / "cst_single_top.png"), extent=(-B / 2, B / 2, -B / 2, B / 2))
    ax.add_patch(Rectangle((-B / 2, -B / 2), B, B, fc="none", ec="k", lw=1))
    ang = np.pi / 2 + np.pi / 10 + np.arange(10) * np.pi / 5

    dim(ax, (-B / 2, B / 2 + 3), (B / 2, B / 2 + 3), "W = 50 mm", (0, 1.8))
    dim(ax, (B / 2 + 3, -B / 2), (B / 2 + 3, B / 2), "L = 50 mm", (2.2, 0), rotation=90)
    ax.plot([0, R * np.cos(ang[2])], [CY, CY + R * np.sin(ang[2])], "k--", lw=0.9)
    ax.plot(0, CY, "k.", ms=4)
    ax.text(-8.5, CY + 1.4, "R = 15 mm", fontsize=12, bbox=dict(fc="white", ec="none", pad=1))
    dim(ax, (-B / 2 - 3, -B / 2), (-B / 2 - 3, LG), "18 mm", (-2.2, 0), rotation=90)
    dim(ax, (-B / 2, -B / 2 - 3), (-WF / 2 - G, -B / 2 - 3), "23 mm", (0, -1.8))
    ax.annotate(f"p = {P} mm", (6, LG + P / 2), (9, LG + 5), fontsize=12, bbox=dict(fc="white", ec="none", pad=1),
                arrowprops=dict(arrowstyle="->", lw=0.9))
    ax.annotate(f"Wf = {WF:g} mm", (0, -13), (5, -13.8), fontsize=12, bbox=dict(fc="white", ec="none", pad=1), arrowprops=dict(arrowstyle="->", lw=0.9))
    ax.annotate(f"g = {G} mm", (WF / 2 + G / 2, -21), (5, -21.8), fontsize=12, bbox=dict(fc="white", ec="none", pad=1),
                arrowprops=dict(arrowstyle="->", lw=0.9))
    ax.text(-B / 2 + 1, B / 2 - 3, "FR-4, 1.6 mm", fontsize=11, style="italic", bbox=dict(fc="white", ec="none", pad=1))
    ax.text(-B / 2 + 1, LG + 1.2, "Lg = \u22127 mm", fontsize=10.5, style="italic", bbox=dict(fc="white", ec="none", pad=1))
    ax.set(xlim=(-B / 2 - 8, B / 2 + 8), ylim=(-B / 2 - 7, B / 2 + 7), aspect="equal")
    ax.axis("off")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight")


if __name__ == "__main__":
    main()
