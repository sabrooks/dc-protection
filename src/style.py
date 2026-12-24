"""Shared figure colors and helpers."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from network import REPO

INK = "#0b0b0b"
GRAY = "#52514e"
LIGHT = "#9a9994"
GRID = "#e4e3df"
SURFACE = "#ffffff"
BLUE = "#257de0"        # Schneider, and feeder breakers
ORANGE = "#f47230"      # Eaton, and main breakers
CRITICAL = "#c62f30"
FIGURES = REPO / "figures"


def titled(figsize, title, subtitle, note, top=0.84, bottom=0.17, left=0.09, right=0.97, **kw):
    """Figure with a left-aligned title, subtitle and footnote."""
    fig, axes = plt.subplots(figsize=figsize, **kw)
    fig.subplots_adjust(top=top, bottom=bottom, left=left, right=right)
    h = figsize[1]
    fig.text(0.03, 1 - 0.36 / h, title, fontsize=14, fontweight="bold", color=INK, va="center")
    fig.text(0.03, 1 - 0.66 / h, subtitle, fontsize=9.5, color=GRAY, va="center")
    fig.text(0.03, 0.14 / h, note, fontsize=8, color=GRAY, va="bottom")
    return fig, axes


def clean(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(LIGHT)
    ax.tick_params(colors=GRAY, labelsize=9)
    ax.set_axisbelow(True)


def save(fig, name):
    FIGURES.mkdir(exist_ok=True)
    out = FIGURES / name
    fig.savefig(out, dpi=170, facecolor=SURFACE)
    plt.close(fig)
    print(out.relative_to(REPO))
