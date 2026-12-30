"""Figure 3. Cyclic share and between-block Elo agreement."""

from scipy.stats import spearmanr

if __package__:
    from .common import ROOT, OUT, mpl, axes, canvas, DARK, FAINT, GRAY, TEAL, paper_style, finish
else:
    from common import ROOT, OUT, mpl, axes, canvas, DARK, FAINT, GRAY, TEAL, paper_style, finish


def structure(rr, out, source):
    rho = spearmanr(*[[float(r[k]) for r in rr] for k in ("tau", "elo")]).statistic
    assert len(rr) == 12 and round(rho, 3) == -0.294
    mpl.rcParams.update(
        {"ytick.direction": "in", "ytick.major.width": 0.75, "mathtext.fontset": "stix"}
    )
    f = canvas(479, 163)
    ax = axes(f, 34, 29, 441, 126)
    ax.set(
        xlim=(0.055, 0.51),
        ylim=(0.025, 1.195),
        xticks=[0.1, 0.2, 0.3, 0.4, 0.5],
        yticks=[0.1, 0.3, 0.5, 0.7, 0.9, 1.0],
    )
    ax.set_xlabel("Cyclic share of squared payoff margins  τ", labelpad=2)
    ax.set_ylabel("Between-block Elo agreement  ρ", labelpad=4)
    ax.grid(axis="y", color=FAINT, lw=0.45)
    ax.set_axisbelow(True)
    offsets = {
        "Snake 1v1": (-6, 0, "right"),
        "Snake 3v3": (-6, 0, "right"),
        "GRF 11v11": (-7, 19, "right"),
        "GRF 5v5": (-1, -20, "left"),
        "Delivery": (6, 18, "left"),
        "Gobang": (5, -11, "left"),
        "Running": (-6, -14, "right"),
        "Integrated": (-7, -13, "right"),
        "Table Hockey": (7, 0, "left"),
        "Reversi": (-6, 0, "right"),
        "Wrestling": (8, 0, "left"),
        "Football": (8, 0, "left"),
    }
    for r in rr:
        name = r["game"]
        x, y = float(r["tau"]), float(r["elo"])
        focus = name in ("Wrestling", "Football")
        dx, dy, ha = offsets[name]
        ax.plot(
            x,
            y,
            marker="D" if focus else "o",
            color=TEAL if focus else GRAY,
            ms=6.2 if focus else 4.8,
            mec="white",
            mew=0.65,
            zorder=3,
        )
        s = f"{name}   {y:.3f}" if focus else name
        ax.annotate(
            s,
            (x, y),
            xytext=(dx, dy),
            textcoords="offset points",
            ha=ha,
            va="center",
            color=TEAL if focus else DARK,
            fontsize=10.4 if focus else 9.2,
            weight="bold" if focus else "normal",
            bbox=dict(fc="white", ec="none", pad=0.32),
            arrowprops=(
                dict(arrowstyle="-", color=GRAY, lw=0.55, shrinkA=0.9, shrinkB=3.2) if dy else None
            ),
        )
    ax.text(
        0.987,
        0.965,
        f"Across {len(rr)} environments",
        ha="right",
        va="top",
        transform=ax.transAxes,
        fontsize=9.6,
        weight="bold",
        bbox=dict(fc="white", ec="none", pad=1),
    )
    ax.text(
        0.987,
        0.855,
        f"Spearman correlation   {rho:.3f}".replace("-", "−"),
        ha="right",
        va="top",
        transform=ax.transAxes,
        fontsize=9.6,
        bbox=dict(fc="white", ec="none", pad=1),
    )

    finish(
        f,
        3,
        source,
        "Cyclic share and Elo agreement in two consecutive blocks, across 12 environments.",
        out,
    )


def draw(records, out=OUT, source=ROOT / "outputs/structure/structure.csv"):
    with paper_style():
        structure(records, out, source.resolve())


if __name__ == "__main__":
    # Recompute the plotted values from the same inputs as the full analysis.
    import subprocess
    import sys
    from pathlib import Path

    driver = Path(__file__).resolve().parents[1] / "experiments" / "non_transitivity/run.py"
    subprocess.run([sys.executable, "-B", str(driver)], check=True)
