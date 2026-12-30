"""Figure 1. A submission as a target policy and as an opponent."""

import json
import numpy as np

from common import ROOT, INK, TEAL, DARK, NAVY, RUST, finish, surface, label, paper_style


def overview():
    """A submission in two roles. A rank comparison and a matched revision pair."""
    source = "data/ranking/framework.json"
    d = json.loads((ROOT / source).read_text())
    f, ax = surface(490, 166)
    from matplotlib.path import Path as MPath
    from matplotlib.patches import PathPatch, FancyBboxPatch

    orange = "#BF500F"
    blue = "#006DA4"
    steel = "#3A5061"
    muted = "#637786"

    def arrow(x, y, X, Y, c=muted, w=1.1):
        ax.annotate(
            "",
            (X, Y),
            (x, y),
            arrowprops=dict(
                arrowstyle="-|>", lw=w, mutation_scale=9, shrinkA=0, shrinkB=0, color=c
            ),
        )

    def line(x, y, X, Y, c=muted, w=0.8, **kw):
        ax.plot([x, X], [y, Y], color=c, lw=w, solid_capstyle="round", **kw)

    def mark(x, y, c, shape="o", sz=4.3, hollow=False, edge=0.78, z=5):
        ax.plot(
            x,
            y,
            marker=shape,
            ms=sz,
            mec=c,
            mfc="white" if hollow else c,
            mew=edge,
            ls="none",
            zorder=z,
        )

    def star(x, y, size):
        mark(x, y, "white", "*", size + 0.9, edge=1.45, z=6)
        mark(x, y, TEAL, "*", size, edge=0.65, z=7)

    def tile(x, y, t, w=12, h=11, c=steel, light=False, sz=8.6):
        ax.add_patch(
            FancyBboxPatch(
                (x - w / 2, y - h / 2),
                w,
                h,
                boxstyle="round,pad=0,rounding_size=1.65",
                fc="white" if light else c,
                ec=c,
                lw=0.86,
                zorder=3,
            )
        )
        label(ax, x, y, t, sz, c if light else "white", "bold", zorder=5)

    def grid(x, y, n, c, shape="o", width=5, dx=7.5, dy=7.5, sz=4.55, hollow=False, withstar=False):
        nr = int(np.ceil(n / width))
        for i in range(n):
            xx = x + dx * ((i % width) - (width - 1) / 2)
            yy = y + dy * ((nr - 1) / 2 - (i // width))
            if withstar and i == width + 2:
                star(xx, yy, 9.45)
            else:
                mark(xx, yy, c, shape, sz, hollow, edge=0.72 if hollow else 0.38)

    # A real policy version from the December replay reappears in the recent pool.
    label(ax, 53, 156, "A new submission", 10.9, INK, "bold")
    label(ax, 53, 137, "As a target", 9.45, TEAL, "bold")
    star(27, 118, 19)
    label(ax, 47, 118, "vs", 9.1, DARK)
    grid(76, 118, d["replay_pool"], muted, hollow=True, dx=6.7, dy=6.7, sz=4.05)
    ax.add_patch(
        PathPatch(
            MPath([(27, 106), (27, 87), (76, 92), (76, 73)], [MPath.MOVETO] + [MPath.CURVE4] * 3),
            fc="none",
            ec=TEAL,
            lw=1.2,
        )
    )
    arrow(76, 74, 76, 67, TEAL, 1.2)
    tile(27, 55, "A", 15, 14, sz=10)
    label(ax, 47, 55, "vs", 9.1, DARK)
    star(76, 55, 19)
    label(ax, 53, 34, "As an opponent", 9.45, TEAL, "bold")
    # Two uses of the versioned match archive.
    for y, c in [(123, orange), (53, blue)]:
        ax.add_patch(
            PathPatch(
                MPath(
                    [(103, 87), (115, 87), (111, y), (127, y)], [MPath.MOVETO] + [MPath.CURVE4] * 3
                ),
                fc="none",
                ec=c,
                lw=1.25,
            )
        )
        arrow(126, y, 135, y, c, 1.25)
    mark(103, 87, steel, sz=3.35)
    line(140, 91, 470, 91, "#CBD6DC", 0.6)
    label(ax, 243, 156, "Evolving ranking pool", 10.6, RUST, "bold")
    label(ax, 433, 156, "Relative order", 10.6, RUST, "bold")
    label(ax, 243, 80, "One user's progress", 11.5, NAVY, "bold")
    label(ax, 426, 80, "Fixed reference opponents", 9.0, NAVY, "bold")
    for j, x in enumerate([179, 307]):
        # Three labelled targets keep their identities in both pools.
        for k, name in enumerate("ABC"):
            tile(x - 26, 124 + (1 - k) * 13, name, w=12, h=10.5)
        label(ax, x - 10, 123, "vs", 9.1, DARK)
        grid(
            x + 18,
            123,
            d["recent_pool" if j else "old_pool"],
            orange,
            hollow=not j,
            withstar=bool(j),
            dx=8,
            dy=8,
        )
        label(ax, x + 6, 99, ["Older pool", "Recent pool"][j], 9.6, INK)
        # Same panel from observed matches, with all non-panel opponents in grey.
        tile(x - 26, 53, "v" + str(j + 1), 19.5, 16, light=not j, sz=10.2)
        label(ax, x - 8, 53, "vs", 9.1, DARK)
        grid(x + 19, 61, d["panel"], blue, "D", dx=7.8, dy=7, sz=4.55)
        grid(
            x + 19,
            44 if j else 49.8,
            d["late_only" if j else "early_only"],
            "#929EA6",
            dx=7.8,
            dy=5.8,
            sz=3.55,
            hollow=True,
        )
        label(ax, x + 2, 28, ["Earlier version", "Later version"][j], 9.6, INK)
    for y, c in [(123, orange), (53, blue)]:
        arrow(225, y, 257, y, c, 1.25)
        arrow(353, y, 380, y, c, 1.25)
    # Only the relative order within the displayed triplet is drawn.
    ranks = np.asarray(d["rank_pairs"])
    positions = np.argsort(np.argsort(ranks, axis=0), axis=0)
    for k, s in enumerate("ABC"):
        ya, yb = 123 + 15 * (1 - positions[k])
        line(411, ya, 455, yb, orange, 1.28)
        tile(403, ya, s, 12, 11, steel, True)
        tile(463, yb, s, 12, 11, steel, True)
    # No selected user's score trajectory is presented as a general result.
    grid(433, 58, d["panel"], blue, "D", dx=8.1, dy=7.7, sz=5)
    label(ax, 433, 36, "score(v2) − score(v1)", 9.8, NAVY)
    # Feedback is a possible action, not a causal inference from a timestamp.
    fb = MPath(
        [
            (475, 123),
            (486, 123),
            (486, 116),
            (486, 19),
            (486, 8),
            (476, 8),
            (14, 8),
            (4, 8),
            (4, 18),
            (4, 109),
            (4, 118),
            (12, 118),
        ],
        [1, 3, 3, 2, 3, 3, 2, 3, 3, 2, 3, 3],
    )
    ax.add_patch(PathPatch(fb, fc="none", ec=muted, lw=0.9, ls=(0, (4, 2.7))))
    line(475, 53, 486, 53, muted, 0.9, ls=(0, (4, 2.7)))
    arrow(11, 118, 15.5, 118, muted, 0.95)
    label(
        ax,
        252,
        8,
        "Revise and resubmit",
        9.65,
        DARK,
        "bold",
        bbox=dict(fc="white", ec="none", pad=3),
    )
    finish(
        f,
        1,
        source,
        "Same Snake version as a replay target and recent opponent. Relative order of three untied targets under two pools. Separate example of two revisions matched on ten opponent versions. Dashed return path is optional.",
    )


if __name__ == "__main__":
    with paper_style():
        overview()
