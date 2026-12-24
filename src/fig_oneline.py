"""Figure 1: one-line diagram with fault locations and both manufacturers' equipment."""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Polygon, Rectangle

from style import CRITICAL, GRAY, INK, SURFACE, save

LW = 1.6


def draw():
    fig, ax = plt.subplots(figsize=(10, 9))
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set(xlim=(0, 100), ylim=(0, 90))
    ax.axis("off")

    def text(x, y, s, size=9, color=INK, weight="normal", **kw):
        ax.text(x, y, s, fontsize=size, color=color, fontweight=weight, zorder=6, **kw)

    def line(xs, ys, lw=LW):
        ax.plot(xs, ys, color=INK, lw=lw, solid_capstyle="butt", zorder=2)

    def breaker(x, y, name, detail, side=1):
        ax.add_patch(Rectangle((x - 0.9, y - 0.9), 1.8, 1.8, fc=SURFACE, ec=INK, lw=LW, zorder=3))
        ha = "left" if side > 0 else "right"
        text(x + 2.2 * side, y + 0.5, name, 10, weight="bold", ha=ha, va="center")
        text(x + 2.2 * side, y - 1.5, detail, 8.5, GRAY, ha=ha, va="center")

    def fault(x, y, name, label, dx=2.2, ha="left"):
        ax.add_patch(Polygon([(x - 0.4, y + 1.5), (x + 0.8, y + 0.2), (x + 0.1, y + 0.2),
                              (x + 0.5, y - 1.5), (x - 0.8, y - 0.1), (x - 0.1, y - 0.1)],
                             closed=True, fc=CRITICAL, ec=CRITICAL, zorder=5))
        text(x + dx, y, f"{name} · {label}", 9, CRITICAL, "bold", ha=ha, va="center")

    text(3, 86.5, "Figure 1. One supply path, four fault locations", 14, weight="bold")
    text(3, 84, "The same network is studied with Schneider and Eaton breakers. "
         "Fault currents: 100 / 350 MVA source.", 9.5, GRAY)

    x = 32
    ax.add_patch(Circle((x, 78), 2.4, fc=SURFACE, ec=INK, lw=LW, zorder=3))
    t = np.linspace(-1, 1, 60)
    ax.plot(x + 1.4 * t, 78 + 0.85 * np.sin(np.pi * t), color=INK, lw=1.2, zorder=4)
    text(x + 4, 78.6, "13.8 kV utility", 10, weight="bold", va="center")
    text(x + 4, 76.6, "100 to 350 MVA, X/R = 10", 8.5, GRAY, va="center")
    line([x, x], [75.6, 66.4])
    breaker(x, 71, "MV recloser", "Viper-ST, SEL-651R")
    for dy in (1.6, -1.6):
        ax.add_patch(Circle((x, 62.4 + dy), 2.4, fc="none", ec=INK, lw=LW, zorder=3))
    text(x + 4, 63.2, "T1 · 2,500 kVA", 10, weight="bold", va="center")
    text(x + 4, 61.2, "13.8 kV delta / 480Y/277 V, Z = 5.75 %", 8.5, GRAY, va="center")
    line([x, x], [58.4, 48])
    breaker(x, 53.5, "M · main", "3,200 A")
    line([8, 62], [48, 48], 5)
    text(63.5, 48, "480 V switchboard", 9.5, weight="bold", va="center")
    text(63.5, 46, "42 kA existing SCCR", 8.5, GRAY, va="center")
    fault(24, 48, "F1", "36.5 / 46.5 kA", dx=-1.6, ha="right")
    ax.texts[-1].set_y(50.4)

    for bx, name in ((22, "A"), (54, "B")):
        line([bx, bx], [48, 30])
        breaker(bx, 41.5, f"{name} · feeder", "1,200 A")
        line([6, 40] if name == "A" else [47, 61], [30, 30], 4)
    text(6, 31.6, "PDU A", 9.5, weight="bold")
    text(47, 27.2, "PDU B", 9.5, weight="bold")
    fault(22, 34, "F2", "30.7 / 37.3 kA")
    fault(54, 34, "F4", "same as F2")

    line([10, 10], [30, 11.5])
    breaker(10, 25, "A1 · branch", "225 A")
    fault(10, 20.2, "Close-in", "30.7 / 37.3 kA")
    fault(10, 15, "F3 branch end", "23.5 / 26.7 kA")
    line([37.5, 37.5], [30, 11.5])
    line([54, 54], [30, 11.5])
    for lx, s, sub in ((10, "100 kW", "branch load"), (37.5, "500 kW", "other PDU A"),
                       (54, "600 kW", "healthy block B")):
        ax.add_patch(Polygon([(lx - 1.3, 11.5), (lx + 1.3, 11.5), (lx, 9.4)], closed=True, fc=INK,
                             zorder=4))
        text(lx, 7.6, s, 9.5, weight="bold", ha="center", va="center")
        text(lx, 5.7, sub, 8.5, GRAY, ha="center", va="center")

    ax.add_patch(Rectangle((69, 8), 28, 34, fc="#f3f2ee", ec="none", zorder=1))
    rows = [("Schneider", None), ("Main", "MTZ2-32 H1"), ("Feeder", "PJ, then RJ"),
            ("Branch", "JJ, thermal-magnetic"), None,
            ("Eaton", None), ("Main", "Magnum PXR MPS-8XX"), ("Feeder", "HND, then PDG5, PDG6"),
            ("Branch", "HKD, then PDG2")]
    y = 39
    for r in rows:
        if r is None:
            y -= 1.6
            continue
        if r[1] is None:
            text(71, y, r[0], 10.5, weight="bold", va="center")
        else:
            text(71, y, r[0], 8.5, GRAY, va="center")
            text(77.5, y, r[1], 9, va="center")
        y -= 3.4
    text(3, 1.8, "UPS on maintenance bypass. The close-in fault is at the branch breaker's load "
         "terminals and is taken as the PDU A bus current.", 8, GRAY)
    save(fig, "fig1_oneline.png")


if __name__ == "__main__":
    draw()
