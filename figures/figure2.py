"""Figure 2. Age of the latest submissions at the recorded snapshots."""

from datetime import datetime
from common import read, canvas, axes, FAINT, BLUE, DARK, NAVY, finish, paper_style
from matplotlib.ticker import PercentFormatter


def recency():
    rr = read("data/platform/recency.csv")
    dates = [datetime.fromisoformat(r["quarter_end"]) for r in rr]
    f = canvas(235, 134)
    ax = axes(f, 26, 16, 205, 100)
    ax.set(xlim=(datetime(2021, 2, 1), datetime(2026, 11, 1)), ylim=(0, 1.04))
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1])
    ax.yaxis.set_major_formatter(PercentFormatter(1, 0))
    ax.set_xticks([datetime(y, 4, 1) for y in range(2021, 2027)], range(2021, 2027))
    ax.grid(axis="y", lw=0.45, color=FAINT)
    for d, style, col, mark, wide in [
        (365, "-", BLUE, "o", 1.55),
        (180, (0, (5, 2)), DARK, "s", 0.95),
        (90, (0, (1, 1.6)), "#807264", "^", 1),
    ]:
        vals = [float(r[f"fresh_{d}d"]) for r in rr]
        ax.plot(
            dates,
            vals,
            ls=style,
            marker=mark,
            ms=3 if d == 365 else 2.7,
            lw=wide,
            color=col,
            mfc=col if d == 365 else "white",
            mew=0.65,
            zorder=4 if d == 365 else 2,
            markevery=1 if d == 365 else 2,
            label=f"{d} days",
        )
        if d == 365:
            assert round(vals[-1] * 100, 2) == 4.83
            ax.annotate(
                f"{vals[-1]:.2%}",
                xy=(dates[-1], vals[-1]),
                xytext=(-3, 24),
                textcoords="offset points",
                ha="right",
                color=NAVY,
                fontsize=10,
                weight="bold",
                arrowprops=dict(arrowstyle="-", lw=0.75, color=BLUE, shrinkB=3),
            )
    ax.legend(
        loc="lower center",
        bbox_to_anchor=(0.46, 1.0),
        ncol=3,
        handlelength=1.85,
        borderpad=0.15,
        borderaxespad=0.4,
        handletextpad=0.45,
        columnspacing=1.2,
    )
    finish(
        f,
        2,
        "data/platform/recency.csv",
        "Share within each age cutoff at every recorded snapshot, no smoothing.",
    )


if __name__ == "__main__":
    with paper_style():
        recency()
