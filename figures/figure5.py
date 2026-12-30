"""Figure 5. Within-user changes against encountered and fixed opponents."""

if __package__:
    from . import common as fig
else:
    import common as fig


def draw(points):
    with fig.paper_style():
        f = fig.canvas(235, 218)
        ax = fig.axes(f, 12, 28, 211, 169)
        ticks = range(-80, 61, 20)
        ax.set(xlim=(-89, 64), ylim=(-0.65, 21.5), yticks=[], xticks=list(ticks))
        ax.set_xlabel("Change in mean score (percentage points)", labelpad=2.5)
        ax.tick_params(axis="x", labelsize=8.3)
        for x in ticks:
            for ymin, ymax in [(-0.46, 3.46), (5.44, 20.48)]:
                ax.plot(
                    [x, x],
                    [ymin, ymax],
                    color=fig.GRAY if x == 0 else fig.FAINT,
                    lw=0.86 if x == 0 else 0.43,
                    zorder=0,
                )
        higher = sum(fx > o for o, fx in points)
        assert higher == 15
        for j, (obs, fix) in enumerate(points):
            y = 20 - j if j < higher else 18 - j
            ax.plot([obs, fix], [y, y], lw=0.98, color=fig.GRAY, zorder=1)
            ax.plot(
                obs,
                y,
                "o",
                mfc="white",
                mec=fig.ORANGE,
                mew=1.05,
                ms=5.45,
                zorder=2,
                label="Encountered opponents" if j == 0 else None,
            )
            ax.plot(
                fix,
                y,
                "D",
                mfc=fig.BLUE,
                mec="white",
                mew=0.34,
                ms=3.8,
                zorder=3,
                label="Fixed reference opponents" if j == 0 else None,
            )
        for y, s, c in [
            (21.2, "Higher against fixed reference opponents  (15 users)", fig.NAVY),
            (4.5, "Higher against encountered opponents  (4 users)", fig.RUST),
        ]:
            fig.label(ax, -88, y, s, 8.75, c, "bold", "left")
        ax.legend(
            ncol=2,
            loc="lower center",
            bbox_to_anchor=(0.5, 1.038),
            borderpad=0,
            handlelength=1,
            handletextpad=0.35,
            columnspacing=1.0,
            fontsize=8.1,
        )
        fig.finish(
            f, 5, "data/progress/paired/changes.csv", "Rounded paired changes from Figure 5."
        )


if __name__ == "__main__":
    # Recompute the plotted values from the same inputs as the full analysis.
    import subprocess
    import sys
    from pathlib import Path

    driver = Path(__file__).resolve().parents[1] / "experiments" / "progress/paired/rebuild.py"
    subprocess.run([sys.executable, "-B", str(driver)], check=True)
