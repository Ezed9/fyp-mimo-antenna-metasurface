from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon, Rectangle

FIG = Path(__file__).resolve().parent / "figures"

# Paper 2, Table I (mm). Feed, ground, spacing and patch sizes are approximate (about +/-0.3 mm) in the paper.
R, WF, G, LG, WG, P, D, LB, WB = 13, 3.0, 0.25, 20.5, 23.2, 1.1, 50, 100, 50
PX, PY, SX, SY, AX, AY, H = 8.1, 4.1, 0.7, 0.8, 8.8, 4.9, 3.4
COPPER, SUB = "#9a9a9a", "#e9eef5"
BOX = dict(fc="white", ec="none", pad=1)


def dim(ax: plt.Axes, a: tuple[float, float], b: tuple[float, float], text: str, off: tuple[float, float] = (0, 0),
        size: float = 12, **kw: object) -> None:
    ax.annotate("", a, b, arrowprops=dict(arrowstyle="<->", lw=1.1, color="k", shrinkA=0, shrinkB=0))
    ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], text, ha="center", va="center", fontsize=size, **kw)


def note(ax: plt.Axes, text: str, at: tuple[float, float], where: tuple[float, float]) -> None:
    ax.annotate(text, at, where, fontsize=12, bbox=BOX, arrowprops=dict(arrowstyle="->", lw=0.9))


def mimo() -> None:
    fig, ax = plt.subplots(figsize=(9, 5.4), dpi=220)
    ax.imshow(plt.imread(FIG / "cst_mimo_top.jpeg"), extent=(0, LB, 0, WB))
    ax.add_patch(Rectangle((0, 0), LB, WB, fc="none", ec="k", lw=1))
    cy = LG + P + R * np.cos(np.pi / 10)
    ang = np.pi / 2 + np.pi / 10 + np.arange(10) * np.pi / 5
    xs = (LB - D) / 2, (LB + D) / 2
    edges = [0.0]
    for xc in xs:
        edges += [xc - WF / 2 - G, xc + WF / 2 + G]
    edges.append(LB)

    dim(ax, (0, WB + 3), (LB, WB + 3), "Lb = 100 mm", (0, 2))
    dim(ax, (LB + 3, 0), (LB + 3, WB), "Wb = 50 mm", (2.6, 0), rotation=90)
    dim(ax, (xs[0], WB - 1.5), (xs[1], WB - 1.5), "D = 50 mm", (0, -2.2), size=11.5, bbox=BOX)
    dim(ax, (-3, 0), (-3, LG), "Lg = 20.5 mm", (-2.6, 0), rotation=90)
    dim(ax, (0, -3), (edges[1], -3), "Wg = 23.2 mm", (0, -2))
    ax.plot([xs[0], xs[0] + R * np.cos(ang[2])], [cy, cy + R * np.sin(ang[2])], "w--", lw=1.1)
    ax.text(xs[0] - 9, cy + 1.6, "R = 13 mm", fontsize=12, bbox=BOX)
    note(ax, f"p = {P} mm", (xs[1] + 4, LG + P / 2), (xs[1] + 10, LG + 6))
    note(ax, f"Wf = {WF:g} mm", (xs[1], 12), (xs[1] + 6, 11))
    note(ax, f"g = {G} mm", (xs[1] + WF / 2 + G / 2, 5), (xs[1] + 6, 3.5))
    ax.text(xs[0], 9, "Port 1", ha="center", fontsize=11, bbox=BOX)
    ax.text(xs[1] - 9, 9, "Port 2", ha="center", fontsize=11, bbox=BOX)
    ax.set(xlim=(-9, LB + 9), ylim=(-8, WB + 8), aspect="equal")
    ax.axis("off")
    fig.savefig(FIG / "mimo_geometry_dims.png", bbox_inches="tight")


def metasurface() -> None:
    fig, ax = plt.subplots(figsize=(9, 5.4), dpi=220)
    ax.imshow(plt.imread(FIG / "cst_metasurface_top.jpeg"), extent=(0, LB, 0, WB))
    ax.add_patch(Rectangle((0, 0), LB, WB, fc="none", ec="k", lw=1))
    x0, y0 = (LB - 11 * AX + SX) / 2, (WB - 10 * AY + SY) / 2
    dim(ax, (0, WB + 3), (LB, WB + 3), "100 mm (11 patches)", (0, 2))
    dim(ax, (LB + 3, 0), (LB + 3, WB), "50 mm (10 patches)", (2.6, 0), rotation=90)
    cx, cy = x0 + 10 * AX, y0  # bottom-right patch for the detail labels
    dim(ax, (x0, -2.5), (x0 + PX, -2.5), f"Px = {PX}", (0, -2), size=11)
    dim(ax, (x0, -9), (x0 + AX, -9), f"ax = {AX}", (0, -2), size=11)
    dim(ax, (-2.5, y0), (-2.5, y0 + PY), f"Py = {PY}", (-1.9, 5), size=11, rotation=90)
    dim(ax, (-8, y0), (-8, y0 + AY), f"ay = {AY}", (-1.9, 5), size=11, rotation=90)
    note(ax, f"sx = {SX} mm", (x0 + PX + SX / 2, y0 + PY / 2), (x0 + PX + 8, y0 - 9))
    note(ax, f"sy = {SY} mm", (cx + PX / 2, y0 + PY + SY / 2), (cx - 12, y0 - 9))
    ax.text(LB / 2, -17, f"All sizes in mm.  FR-4, t = 1.6 mm, placed h = {H} mm from the antenna board, no copper on the back.",
            ha="center", fontsize=10.5, style="italic")
    ax.set(xlim=(-13, LB + 9), ylim=(-20, WB + 8), aspect="equal")
    ax.axis("off")
    fig.savefig(FIG / "metasurface_dims.png", bbox_inches="tight")


def main() -> None:
    plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"]})
    FIG.mkdir(parents=True, exist_ok=True)
    mimo()
    metasurface()


if __name__ == "__main__":
    main()
