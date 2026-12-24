"""Figures 2 to 9, from results/ and cases.toml."""

import numpy as np
import polars as pl
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter

from hand_check import source_mva_at
from network import CONFIG
from run_study import RESULTS
from style import BLUE, CRITICAL, GRAY, GRID, INK, LIGHT, ORANGE, SURFACE, clean, save, titled
from tcc import band, hkd_band, hnd_band, pxr_band

DEVICES, CONFIGS, CURVES = CONFIG["devices"], CONFIG["configs"], CONFIG["curves"]


def source_strength():
    df = pl.read_csv(RESULTS / "source_sweep.csv")
    x, y = df["source_mva"], df["close_in_ka"]
    pj = CONFIGS["S1"]["branch_limit_ka"]
    cross = source_mva_at(pj, "F2")
    fig, ax = titled((10, 6.2), "Figure 2. A stronger utility outgrows the PJ, but not the RJ or PDG6",
                     "Close-in branch fault current against each published feeder-to-branch "
                     "selectivity limit",
                     "Limits: Schneider 0100DB0501 (2016) and Eaton IA01200002E (2024). Current: "
                     "calculated every 5 MVA. Above a limit, selectivity is unproven.")
    pdg5 = CONFIGS["E2"]["branch_limit_ka"]
    ax.plot(x, y, color=INK, lw=2.4, zorder=4)
    ax.text(205, 34.0, "Close-in fault current", color=INK, fontsize=10, fontweight="bold",
            ha="left", va="top")
    for limit, label, color, x0, ha, dy, va in (
            (18.0, "Eaton HND to HKD · 18 kA", ORANGE, 102, "left", 0.8, "bottom"),
            (pdg5, f"Eaton PDG5 to PDG2 · 30 kA, reached at {source_mva_at(pdg5, 'F2'):.0f} MVA",
             ORANGE, 348, "right", -0.8, "top"),
            (pj, "Schneider PJ to JJ · 36.3 kA", BLUE, 102, "left", 0.8, "bottom"),
            (65.0, "Schneider RJ to JJ and Eaton PDG6 to PDG2 · 65 kA", BLUE, 102, "left", 0.8,
             "bottom")):
        ax.axhline(limit, color=color, lw=2, zorder=3)
        ax.text(x0, limit + dy, label, fontsize=9.5, color=INK, ha=ha, va=va)
    ax.axhline(65, color=ORANGE, lw=2, ls=(0, (6, 6)), zorder=3)
    ax.plot([cross], [pj], "o", ms=9, color=CRITICAL, mec=SURFACE, mew=2, zorder=5)
    ax.annotate(f"PJ limit reached\nat {cross:.0f} MVA", (cross, pj), (cross + 4, 44),
                fontsize=10, color=INK, fontweight="bold", va="center",
                arrowprops={"arrowstyle": "-", "color": LIGHT, "shrinkB": 6})
    ax.set(xlim=(100, 350), ylim=(0, 72), xlabel="Utility short-circuit strength, MVA",
           ylabel="Fault current, kA rms symmetrical")
    ax.yaxis.grid(True, color=GRID, lw=0.8)
    clean(ax)
    save(fig, "fig2_source_strength.png")


def _tcc_axes(ax, faults):
    ax.set(xscale="log", yscale="log", xlim=(900, 9e4), ylim=(0.01, 100),
           xlabel="Current at 480 V, A")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.grid(True, which="major", color=GRID, lw=0.8)
    ax.axvspan(*faults, color="#eceae4", zorder=0)
    clean(ax)


def _draw_band(ax, settings, delay, color, override=None, end_ka=65.0):
    i = np.geomspace(900, end_ka * 1e3, 4000)
    low, high = band(i, settings, delay, override)
    seen = np.isfinite(low)
    ax.fill_between(i[seen], np.maximum(low[seen], 0.001), np.minimum(high[seen], 1e4), color=color,
                    alpha=0.28, lw=0, zorder=2)
    for t in (low, high):
        ok = np.isfinite(t)
        ax.plot(i[ok], np.maximum(t[ok], 0.001), color=color, lw=1.6, zorder=3)


def _fault_range(fault):
    df = pl.read_csv(RESULTS / "fault_currents.csv").filter(pl.col("fault") == fault)
    return df["dss_ka"].min() * 1e3, df["dss_ka"].max() * 1e3


def feeder_tcc():
    faults = _fault_range("F2")
    fig, axes = titled((11, 7), "Figure 3. The RJ holds on where the PJ trips on its override",
                       "Feeder A trip bands with the same settings. Shaded column: close-in branch "
                       "or PDU A fault, 100 to 350 MVA source",
                       "Bands: published MicroLogic 6.0 A tolerances at assumed settings (Ir 1,200 A, "
                       "4 s at 6 x Ir, short-time 6,000 A at delay 0, instantaneous off).\n"
                       "Dashed lines: published JJ magnetic hold and trip currents. Its time curve "
                       "was not available, so none is drawn.", ncols=2, sharey=True, bottom=0.18)
    fig.subplots_adjust(wspace=0.07)
    for ax, f, note in ((axes[0], "PJ", "Override 10 kA ±10 %:\nclears within 25 ms"),
                        (axes[1], "RJ", "Override 48 kA ±15 %:\nnot reached, so the\nfault clears by 80 ms")):
        _tcc_axes(ax, faults)
        _draw_band(ax, CURVES["feeder"], "0", BLUE, DEVICES[f])
        for a in CURVES["jj_magnetic_a"]:
            ax.axvline(a, color=GRAY, lw=1.2, ls=(0, (4, 3)), zorder=1)
        ax.text(1590, 0.0125, "JJ magnetic\nhold / trip", fontsize=8.5, color=GRAY, ha="center")
        ax.set_title(f"{f} feeder", fontsize=11, fontweight="bold", loc="left", color=INK)
        ax.text(11500, 0.6, note, fontsize=9.5, color=INK, va="bottom")
    axes[0].set_ylabel("Time, s")
    save(fig, "fig3_feeder_tcc.png")


def main_retiming():
    faults = _fault_range("F2")
    fig, axes = titled((11, 7), "Figure 4. Retiming the main restores a gap above the RJ",
                       "Main and feeder A trip bands. Shaded column: PDU A fault, 100 to 350 MVA "
                       "source",
                       "Assumed settings: main Ir 3,200 A, 8 s at 6 x Ir, short-time 12,800 A; feeder "
                       "as Figure 3. The main's 6.0 X times are assumed equal to the published\n"
                       "6.0 A times. A gap between bands is a calculated margin, not a manufacturer "
                       "selectivity result.", ncols=2, sharey=True, bottom=0.18)
    fig.subplots_adjust(wspace=0.07)
    for ax, name in zip(axes, ("S2", "S3"), strict=True):
        c = CONFIGS[name]
        _tcc_axes(ax, faults)
        _draw_band(ax, CURVES["feeder"], c["feeder_delay"], BLUE, DEVICES["RJ"])
        _draw_band(ax, CURVES["main"], c["main_delay"], ORANGE)
        hold = CONFIG["short_time"][c["main_delay"]][0]
        gap = hold - CONFIG["short_time"][c["feeder_delay"]][1]
        ax.set_title(f"{name}: main delay {c['main_delay']} s, margin {gap:.0f} ms", fontsize=11,
                     fontweight="bold", loc="left", color=INK)
        ax.text(1330, 0.9, "RJ feeder", fontsize=10, fontweight="bold", color=INK)
        ax.text(16000, 3.2, "Main", fontsize=10, fontweight="bold", color=INK)
    axes[0].set_ylabel("Time, s")
    axes[0].legend(handles=[Patch(color=BLUE, alpha=0.5, label="Feeder A"),
                            Patch(color=ORANGE, alpha=0.5, label="Main")],
                   loc="upper right", frameon=False, fontsize=9)
    save(fig, "fig4_main_retiming.png")


def selectivity_limits():
    close = _fault_range("F2")
    lo, hi = close[0] / 1e3, close[1] / 1e3
    fig, ax = titled((10, 5.8), "Figure 5. Only the RJ and PDG6 feeders cover the whole fault range",
                     "Published feeder-to-branch selectivity limits, against the close-in fault "
                     "current at 100 to 350 MVA",
                     "Limits: Schneider 0100DB0501 (2016) and Eaton IA01200002E (2024). Every breaker "
                     "shown has a 65 kA interrupting rating at 480 V.",
                     top=0.74, bottom=0.17, left=0.24)
    ax.axvspan(lo, hi, color="#e2e0d9", zorder=0)
    ax.text((lo + hi) / 2, 4.6, f"Close-in fault\n{lo:.1f}–{hi:.1f} kA", ha="center", va="bottom",
            fontsize=9, color=INK)
    rows = ("E1", "E2", "E3", "S1", "S2")
    for k, name in enumerate(rows):
        c, y = CONFIGS[name], 4 - k
        limit = c["branch_limit_ka"]
        ax.barh(y, limit, height=0.5, color=BLUE if c["maker"] == "Schneider" else ORANGE, zorder=2)
        verdict = ("covers the whole range" if limit >= hi else
                   "covers part of the range" if limit >= lo else "covers none of the range")
        inside = limit >= hi
        ax.text(limit - 1 if inside else max(limit, hi) + 1, y,
                f"{limit:g} kA · {verdict}", va="center", ha="right" if inside else "left",
                fontsize=9.5, fontweight="bold", color=INK, zorder=4)
    names = {"E3": "E3, E4, E4b", "S2": "S2, S3"}
    ax.set_yticks([4 - k for k in range(5)], [
        f"{names.get(n, n)} · {CONFIGS[n]['feeder']} to {CONFIGS[n]['branch']}" for n in rows])
    ax.set(xlim=(0, 72), ylim=(-0.5, 4.5), xlabel="Selective up to, kA rms symmetrical")
    clean(ax)
    ax.tick_params(axis="y", length=0, labelsize=10, labelcolor=INK)
    ax.legend(handles=[Patch(color=ORANGE, label="Eaton"), Patch(color=BLUE, label="Schneider")],
              ncols=2, loc="lower left", bbox_to_anchor=(-0.01, 1.0), frameon=False, fontsize=9)
    save(fig, "fig5_selectivity_limits.png")


def _fill(ax, i, low, high, color):
    seen = np.isfinite(low)
    ax.fill_between(i[seen], np.maximum(low[seen], 1e-3), np.minimum(high[seen], 1e5),
                    color=color, alpha=0.28, lw=0, zorder=2)
    for t in (low, high):
        ok = np.isfinite(t)
        ax.plot(i[ok], np.maximum(t[ok], 1e-3), color=color, lw=1.6, zorder=3)


def eaton_tcc():
    c = CONFIGS["E1"]
    fig, ax = titled((10, 7.6), "Figure 6b. In E1, the main stands clear, but feeder and branch overlap",
                     "Eaton E1 trip bands from the published curves. Shaded column: close-in branch "
                     "or PDU A fault, 100 to 350 MVA source",
                     "Main: Magnum PXR, TD013172EN, 12,800 A at 0.1 s. Feeder: HND, SC-5376-92A, 6,000 A "
                     "at its fastest delay. Branch: HKD, SC-4118-87B, envelope for 5 to 10 x In\n"
                     "before setting tolerance. Current limiting by the HKD is not included. Main "
                     "pickups are assumed. Its trip unit is a PXR 25 with instantaneous off.",
                     bottom=0.17)
    _tcc_axes(ax, _fault_range("F2"))
    ax.set(xlim=(200, 9e4), ylim=(0.003, 1000), ylabel="Time, s")
    i = np.geomspace(200, 49e3, 6000)
    _fill(ax, i, *hkd_band(i), GRAY)
    _fill(ax, i, *hnd_band(i, c["feeder_delay"]), BLUE)
    _fill(ax, i, *pxr_band(i, CURVES["main"], c["main_delay"], "MPS"), ORANGE)
    ax.text(450, 14, "HKD branch", fontsize=10, fontweight="bold", color=INK, ha="right")
    ax.text(1650, 330, "HND feeder", fontsize=10, fontweight="bold", color=INK)
    ax.text(7600, 60, "Magnum PXR main", fontsize=10, fontweight="bold", color=INK)
    ax.annotate("HND override 14 kA ±15 %:\nacts for every study fault,\nwhatever its delay setting",
                (22000, 0.032), (16000, 0.6), fontsize=9.5, color=INK, va="bottom",
                arrowprops={"arrowstyle": "-", "color": GRAY, "lw": 1})
    ax.legend(handles=[Patch(color=k, alpha=0.5, label=n) for k, n in (
        (ORANGE, "Main"), (BLUE, "Feeder"), (GRAY, "Branch"))],
        loc="upper right", frameon=False, fontsize=9)
    save(fig, "fig6b_eaton_tcc.png")


def eaton_retiming():
    fig, axes = titled((13, 7), "Figure 6c. A 0.11 s main delay just clears the PDG6, and 0.16 s leaves real room",
                       "Main and PDG6 feeder trip bands. Shaded column: PDU A fault, 100 to 350 MVA "
                       "source",
                       "Bands: TD012068EN and TD013172EN. Assumed settings: feeder Ir 1,200 A, 4 s, "
                       "short-time 6,000 A at 0.05 s; main Ir 3,200 A, 8 s, short-time 12,800 A.\n"
                       "Main instantaneous off. A gap between bands is a calculated margin, not a "
                       "manufacturer selectivity result.", ncols=3, sharey=True, top=0.80,
                       bottom=0.18)
    fig.subplots_adjust(wspace=0.07)
    df = pl.read_csv(RESULTS / "configurations.csv").filter(pl.col("source_mva") == 350)
    i = np.geomspace(900, 65e3, 6000)
    for ax, name in zip(axes, ("E3", "E4", "E4b"), strict=True):
        c, r = CONFIGS[name], df.row(by_predicate=pl.col("config") == name, named=True)
        _tcc_axes(ax, _fault_range("F2"))
        _fill(ax, i, *pxr_band(i, CURVES["feeder"], c["feeder_delay"], "PDG6"), BLUE)
        _fill(ax, i, *pxr_band(i, CURVES["main"], c["main_delay"], "MPS"), ORANGE)
        ax.set_title(f"{name}: main delay {c['main_delay']} s\n{r['margin_ms']:.0f} ms at the fault, "
                     f"{r['smallest_margin_ms']:.0f} ms at worst", fontsize=11, fontweight="bold",
                     loc="left", color=INK)
        ax.text(1330, 0.9, "PDG6 feeder", fontsize=10, fontweight="bold", color=INK)
        ax.text(16000, 3.2, "Main", fontsize=10, fontweight="bold", color=INK)
        ax.annotate("Smallest margin,\n12 to 20 kA", (15500, 0.062), (17500, 0.4), fontsize=9.5,
                    color=INK, va="bottom", arrowprops={"arrowstyle": "-", "color": GRAY, "lw": 1})
    axes[0].set_ylabel("Time, s")
    axes[0].legend(handles=[Patch(color=BLUE, alpha=0.5, label="Feeder A"),
                            Patch(color=ORANGE, alpha=0.5, label="Main")],
                   loc="upper right", frameon=False, fontsize=9)
    save(fig, "fig6c_eaton_retiming.png")


def timeline():
    df = pl.read_csv(RESULTS / "configurations.csv").filter(pl.col("source_mva") == 350)
    fig, ax = titled((10, 11), "Figure 6a. In every case but S2, the feeder clears before the main can trip",
                     "Bolted PDU A fault, 350 MVA source. Time from fault inception",
                     "Worst-case published times. The main's orange window applies only if the fault "
                     "persists, for example if feeder A sticks; block B is then lost.\n"
                     "At lower currents, E2 and E3 have no positive margin (Figure 7).",
                     top=0.88, bottom=0.12, left=0.21)
    ticks, labels = [], []
    for k, r in enumerate(df.iter_rows(named=True)):
        y = -k * 1.5
        hold, clear = r["feeder_clear_ms"] + r["margin_ms"], r["main_clear_ms"]
        ax.barh(y, r["feeder_clear_ms"], height=0.42, color=BLUE, zorder=2)
        ax.barh(y - 0.5, clear - hold, left=hold, height=0.42, color=ORANGE, zorder=2)
        ax.text(r["feeder_clear_ms"] + 2, y, f"cleared by {r['feeder_clear_ms']:.0f} ms",
                va="center", fontsize=9, color=INK)
        ax.text(clear + 2, y - 0.5, f"cleared by {clear:.0f} ms", va="center", fontsize=9, color=INK)
        m = r["margin_ms"]
        if m > 0:
            ax.annotate("", (hold, y - 0.5), (r["feeder_clear_ms"], y - 0.5),
                        arrowprops={"arrowstyle": "<->", "color": GRAY, "lw": 1})
        ax.text(hold - m / 2 if m > 0 else hold - 2, y - 0.56, f"{m:.0f} ms margin",
                ha="center" if m > 0 else "right", va="top" if m > 0 else "center", fontsize=9,
                color=INK, fontweight="bold")
        ticks.append(y - 0.25)
        labels.append(f"{r['config']} · {r['feeder']} feeder\nmain delay "
                      f"{CONFIGS[r['config']]['main_delay']} s")
    ax.set_yticks(ticks, labels)
    ax.set(xlim=(0, 235), ylim=(-11.5, 0.45), xlabel="Milliseconds")
    ax.xaxis.grid(True, color=GRID, lw=0.8)
    clean(ax)
    ax.tick_params(axis="y", length=0, labelsize=10, labelcolor=INK)
    ax.legend(handles=[Patch(color=BLUE, label="Feeder A clearing"),
                       Patch(color=ORANGE, label="Main may trip and clear")], ncols=2,
              loc="lower left", bbox_to_anchor=(-0.01, 1.0), frameon=False, fontsize=9)
    save(fig, "fig6a_timeline.png")


def margin_heatmap():
    df = pl.read_csv(RESULTS / "timing_margins.csv", schema_overrides={
        "feeder_delay": pl.String, "main_delay": pl.String})
    fig, axes = titled((11, 9.6), "Figure 7. The Eaton main can stay faster than S3, at 0.11 s (E4) or 0.16 s (E4b)",
                       "Smallest margin at any current from the main's short-time pickup to 37.3 kA, "
                       "ms",
                       "Main's minimum trip time less feeder A's maximum clearing time, from published "
                       "bands. Positive (blue) meets the study criterion. Schneider: MicroLogic 6.0 A\n"
                       "times, assumed for the 6.0 X. Eaton: PXR 25 main. Its tolerance tightens from −40 % to −30 % at 0.16 s.",
                       top=0.87, bottom=0.12, left=0.18, nrows=2, height_ratios=(6, 4))
    fig.subplots_adjust(hspace=0.42)
    delays = list(CONFIG["short_time"])
    limit = df["smallest_margin_ms"].abs().max()
    _margin_grid(axes[0], df, "Schneider MTZ2 main", "MTZ2", delays, limit,
                 [("PJ", "0", "PJ, any delay\n(override acts)")]
                 + [("RJ", d, f"RJ, delay {d} s") for d in delays],
                 {(0, 1): "S1", (1, 1): "S2", (1, 2): "S3"})
    _margin_grid(axes[1], df, "Eaton Magnum PXR main", "MPS",
                 list(CONFIG["eaton_curves"]["MPS"]["short"]), limit,
                 [("HND", "I", "HND, fastest delay"), ("PDG5", "0.05", "PDG5, delay 0.05 s"),
                  ("PDG6", "0.05", "PDG6, delay 0.05 s"), ("PDG6", "0.1", "PDG6, delay 0.1 s")],
                 {(0, 1): "E1", (1, 1): "E2", (2, 1): "E3", (2, 2): "E4", (2, 4): "E4b"})
    axes[1].set_xlabel("Main short-time delay setting")
    save(fig, "fig7_margin_heatmap.png")


def _margin_grid(ax, df, title, main, delays, limit, rows, named):
    cell = {(r["feeder"], r["feeder_delay"], r["main_delay"]): r
            for r in df.filter(pl.col("main") == main).iter_rows(named=True)}
    z = np.array([[cell[f, fd, md]["smallest_margin_ms"] for md in delays] for f, fd, _ in rows])
    cmap = LinearSegmentedColormap.from_list("margin", [CRITICAL, "#f0efec", BLUE])
    ax.imshow(z, cmap=cmap, norm=TwoSlopeNorm(0, -limit, limit), aspect="auto")
    for (r, c), v in np.ndenumerate(z):
        label = f"{v:+.0f}".replace("-", "−") if v else "0"
        tag = named.get((r, c))
        ax.text(c, r, f"{tag}: {label}" if tag else label, ha="center", va="center", fontsize=11,
                color=SURFACE if abs(v) > 0.6 * limit else INK,
                fontweight="bold" if tag else "normal")
    ax.set_title(title, fontsize=11, fontweight="bold", loc="left", color=INK)
    ax.set_xticks(range(len(delays)), [
        f"{d} s\nclears F1{chr(10) if len(delays) > 5 else ' '}by {cell[rows[0][0], rows[0][1], d]['main_clear_ms']:.0f} ms"
        for d in delays])
    ax.set_yticks(range(len(rows)), [r[2] for r in rows])
    ax.set_xticks(np.arange(-0.5, len(delays)), minor=True)
    ax.set_yticks(np.arange(-0.5, len(rows)), minor=True)
    ax.grid(which="minor", color=SURFACE, lw=2)
    ax.tick_params(which="both", length=0, labelsize=9 if len(delays) > 5 else 9.5, colors=INK)
    ax.spines[:].set_visible(False)


def strategies():
    close = _fault_range("F2")[1] / 1e3
    rows = (("S1", "S2", "Replace the feeder", ("Fixes the branch pair. PDU fault clears by 80 ms,\n"
             "not 25 ms, so no margin to the main")),
            ("S2", "S3", "Then retime the main", ("Restores 60 ms of margin. Switchboard fault\n"
             "clears by 200 ms, not 140 ms")),
            ("E1", "E2", "Replace both with\ncurrent models", ("Still not covered. The limit rises from 18\n"
             "to 30 kA, below every close-in fault")),
            ("E2", "E3", "Use a larger\nfeeder frame", ("Fixes the branch pair. Margin to the main is\n"
             "zero for faults between 12 and 20 kA")),
            ("E3", "E4", "Then retime the main", ("Smallest margin becomes 6 ms. Switchboard\n"
             "fault clears by 110 ms, not 100 ms")),
            ("E4", "E4b", "Or retime it further", ("Smallest margin becomes 52 ms. Switchboard\n"
             "fault clears by 160 ms, not 110 ms")))
    fig, ax = titled((12, 7.6), "Figure 8. Both makers need the same two steps: a new feeder, "
                     "then a retimed main",
                     f"Published selectivity limit minus the {close:.1f} kA close-in fault at 350 MVA, "
                     "before and after each step",
                     "Kiloampere values: published limits less calculated fault current. Times: "
                     "calculated from published bands. Main-to-feeder evidence is calculated, not "
                     "manufacturer\nverified, for S1–S3 and E2–E4b.", top=0.79, bottom=0.18, left=0.19, right=0.62)
    for k, (a, b, step, effect) in enumerate(rows):
        y, color = -k, BLUE if a[0] == "S" else ORANGE
        x0, x1 = (CONFIGS[n]["branch_limit_ka"] - close for n in (a, b))
        if x0 != x1:
            ax.annotate("", (x1, y), (x0, y), zorder=3, arrowprops={
                "arrowstyle": "-|>", "color": color, "lw": 2.4, "shrinkA": 5, "shrinkB": 5})
            ax.plot(x0, y, "o", ms=9, mfc=SURFACE, mec=color, mew=2, zorder=4)
            ax.text(x0 - 0.6, y + 0.2, f"{x0:+.1f}".replace("-", "−"), va="bottom",
                    ha="right" if -2 < x0 < 0 else "center",
                    fontsize=9.5, color=INK)
        ax.plot(x1, y, "o", ms=9, color=color, mec=SURFACE, mew=1.5, zorder=5)
        ax.text(x1, y + 0.2, f"{x1:+.1f}".replace("-", "−") + ("" if x0 != x1 else "\n(no change)"),
                ha="center", va="bottom", fontsize=9.5, color=INK, fontweight="bold")
        ax.text(1.03, y, effect, transform=ax.get_yaxis_transform(), fontsize=9.5, color=INK,
                va="center")
    ax.axvline(0, color=CRITICAL, lw=1.6, zorder=1)
    ax.text(0, 0.62, "Limit equals fault", fontsize=9, color=INK, ha="center", va="bottom")
    ax.text(1.03, 0.62, "Effect", transform=ax.get_yaxis_transform(), fontsize=9.5,
            fontweight="bold", color=INK, va="bottom")
    ax.set_yticks([-k for k in range(len(rows))], [f"{a} to {b}\n{step}" for a, b, step, _ in rows])
    ax.set(xlim=(-24, 34), ylim=(-5.5, 0.55), xlabel="Selectivity margin, kA")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace("-", "−")))
    ax.xaxis.grid(True, color=GRID, lw=0.8)
    clean(ax)
    ax.tick_params(axis="y", length=0, labelsize=9.5, labelcolor=INK)
    ax.legend(handles=[Patch(color=BLUE, label="Schneider"), Patch(color=ORANGE, label="Eaton")],
              loc="lower left", bbox_to_anchor=(-0.38, 1.01), ncols=2, frameon=False, fontsize=9)
    save(fig, "fig8_strategies.png")


def decision():
    """Smallest margin against main clearing time for the retimed designs."""
    df = pl.read_csv(RESULTS / "configurations.csv").filter(pl.col("source_mva") == 350)
    m = pl.read_csv(RESULTS / "timing_margins.csv", schema_overrides={
        "feeder_delay": pl.String, "main_delay": pl.String})
    fig, ax = titled((10, 6.6), "Figure 9. E4b buys 46 ms of margin for 50 ms of clearing time",
                     "Smallest main-to-feeder margin against the main's maximum clearing time for a "
                     "switchboard fault, 350 MVA source",
                     "Margins are calculated from published trip bands, not manufacturer verified. "
                     "Relative arc energy: clearing time divided by E4's, at the same arcing current.\n"
                     "Small points: other main delays with the same feeder. S3 assumes MicroLogic "
                     "6.0 X times match the published 6.0 A times.", top=0.85, bottom=0.17)
    ax.axhspan(-20, 0, color="#f7e4e4", zorder=0)
    ax.axhline(0, color=CRITICAL, lw=1.6, zorder=1)
    ax.text(250, -2, "Fails the criterion: margin must be above 0", fontsize=9, color=INK,
            ha="right", va="top")
    for feeder, delay, color in (("PDG6", "0.05", ORANGE), ("RJ", "0", BLUE)):
        d = m.filter((pl.col("feeder") == feeder) & (pl.col("feeder_delay") == delay)
                     & pl.col("main_clear_ms").is_between(90, 210)).sort("main_clear_ms")
        x, y = d["main_clear_ms"].to_list(), d["smallest_margin_ms"].to_list()
        ax.plot(x, y, color=color, lw=1.4, alpha=0.6, zorder=2)
        ax.plot(x, y, "o", ms=6, color=color, mec=SURFACE, mew=1, zorder=3)
    for x, y, text, ha, dx, dy in ((100, 0, "E3 · 0.1 s", "center", 0, -5),
                                   (150, 30, "0.15 s", "left", 3, -4),
                                   (200, 90, "0.2 s", "left", 3, 0),
                                   (140, 0, "S2 · 0.1 s", "center", 0, -5)):
        ax.text(x + dx, y + dy, text, fontsize=9, color=GRAY, ha=ha, va="center")
    for name, note, dx, dy, ha in (
            ("E4", "fastest feasible", 2, 19, "right"),
            ("E4b", "preferred candidate", -4, 15, "right"),
            ("S3", "Schneider alternative", 4, -12, "left")):
        r = df.row(by_predicate=pl.col("config") == name, named=True)
        x, y = r["main_clear_ms"], r["smallest_margin_ms"]
        ax.plot(x, y, "o", ms=13, color=BLUE if name[0] == "S" else ORANGE, mec=SURFACE, mew=2,
                zorder=5)
        ax.text(x + dx, y + dy, f"{name}, {note}\n{y:.0f} ms margin, clears by {x:.0f} ms\n"
                f"relative arc energy {r['relative_arc_energy']:.2f}", fontsize=9.5, color=INK,
                ha=ha, va="center", fontweight="bold", linespacing=1.35)
    ax.set(xlim=(60, 252), ylim=(-12, 105), xlabel="Main clears a switchboard fault by, ms",
           ylabel="Smallest margin at any current, ms")
    ax.grid(True, color=GRID, lw=0.8)
    clean(ax)
    ax.legend(handles=[Patch(color=ORANGE, label="Eaton Magnum with PDG6"),
                       Patch(color=BLUE, label="Schneider MTZ2 with RJ")],
              loc="upper left", frameon=False, fontsize=9)
    save(fig, "fig9_decision.png")


def draw_all():
    for f in (source_strength, feeder_tcc, main_retiming, selectivity_limits, timeline,
              eaton_tcc, eaton_retiming, margin_heatmap, strategies,
              decision):
        f()


if __name__ == "__main__":
    draw_all()
