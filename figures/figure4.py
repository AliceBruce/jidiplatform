"""Figure 4. Cyclic effects, newcomer admission and growth in disagreement."""

import numpy as np
from common import (
    read,
    INK,
    FAINT,
    BLUE,
    GRAY,
    DARK,
    NAVY,
    ORANGE,
    RUST,
    surface,
    label,
    finish,
    paper_style,
)


def ablation():
    key = "cyclic_amplitude_marginal"
    rr = sorted(read("data/aging/ablation.csv"), key=lambda r: -float(r[key]))
    v = lambda k: np.array([float(r[k]) for r in rr])
    start, end = v("baseline_loss_" + key), v("end_loss_" + key)
    cyc, arr, interaction = v(key), v("arrival_retention_marginal"), v("interaction")
    assert np.allclose(end - start, cyc) and len(rr) == 8
    assert [sum(x > 0) for x in (start, end, cyc, arr, interaction)] == [8, 8, 4, 5, 4]
    half = v("arrival_effect_at_half_amplitude")
    full = v("arrival_effect_at_full_amplitude")
    assert np.allclose(full - half, interaction) and np.allclose((full + half) / 2, arr)
    f, ax = surface(488, 240)
    # Panels a and b share one row per game. Keep the separate x scales labelled.
    ax.set_ylim(-74, 166)
    ys = 117 - 13.3 * np.arange(8)
    segments = [(58, 173), (195, 286), (309, 380), (405, 476)]

    def rule(x0, x1, y, color=FAINT, lw=0.55):
        ax.plot([x0, x1], [y, y], color=color, lw=lw, zorder=0, solid_capstyle="butt")

    label(ax, 115, 158, "(a)  Effect on disagreement", 10.3, INK, "bold")
    label(ax, 336, 158, "(b)  Effects on growth in disagreement", 10.3, INK, "bold")
    rule(51, 181, 150, GRAY)
    rule(188, 486, 150, GRAY)
    label(ax, 115, 141, "Cyclic amplitude", 9.4, INK, "bold")
    for xx, c, m, txt in ((76, INK, "o", "Start"), (124, BLUE, "D", "End")):
        ax.plot(xx, 130, marker=m, mfc="white" if m == "o" else c, mec=c, mew=0.95, ms=4.4)
        label(ax, xx + 6, 130, txt, 8.4, DARK, "normal", "left")
    for y, r in zip(ys, rr):
        label(
            ax,
            49,
            y,
            r["game"],
            9,
            INK,
            "bold" if r["game"] in ("Gobang", "Delivery") else "normal",
            "right",
        )
        for left, right in segments:
            rule(left, right, y)
    for j, ((left, right), vals, name, lim) in enumerate(
        zip(
            segments[1:],
            [cyc, arr, interaction],
            ["Cyclic amplitude", "Newcomers", "Interaction"],
            [0.12, 0.04, 0.04],
        )
    ):
        z = (left + right) / 2
        label(ax, z, 141, name, 9.4, INK, "bold")
        label(ax, z, 130, f"{sum(vals>0)} of 8 positive", 8.4, DARK)
        ax.plot([z, z], [ys[-1] - 6, ys[0] + 6], color=GRAY, lw=0.7, zorder=1)
        assert np.max(abs(vals)) < lim
        for y, d in zip(ys, vals):
            col = BLUE if d > 0 else ORANGE
            pos = z + d / lim * (right - z)
            ax.plot([z, pos], [y, y], color=col, lw=1.7, zorder=2, solid_capstyle="butt")
            ax.plot(
                pos,
                y,
                marker=">" if d > 0 else "<",
                ms=5.8,
                mew=0.35,
                mec="white",
                mfc=col,
                zorder=3,
            )
        for x, s in [(left, f"−{lim:.2f}"), (z, "0"), (right, f"+{lim:.2f}")]:
            label(ax, x, 5, s, 8.0, DARK, align="center")
    left, right = segments[0]
    assert min(start) > 0 and min(end) > 0 and max(max(end), max(start)) < 0.4
    for v_ in (0, 0.2, 0.4):
        x = left + v_ / 0.4 * (right - left)
        label(ax, x, 5, f"{v_:g}", 8.4, DARK)
        ax.plot([x, x], [ys[-1] - 6, ys[0] + 5], lw=0.5, color=GRAY if v_ == 0 else FAINT, zorder=0)
    for y, a, b in zip(ys, start, end):
        u, w = left + a / 0.4 * (right - left), left + b / 0.4 * (right - left)
        ax.plot([u, w], [y, y], lw=1.35, color=GRAY, zorder=1)
        ax.plot(u, y, marker="o", ms=6.4, mec=INK, mfc="white", mew=0.85, zorder=2)
        ax.plot(w, y, marker="D", ms=3.95, mew=0.3, mec="white", mfc=BLUE, zorder=3)
    # Panel c opens the admission contrast into its two components. Both
    # rows share x = 0 and use exactly the same linear conversion in A.
    label(
        ax, 1, -12, "(c)  Similar turnover, opposite effects on growth", 10.3, INK, "bold", "left"
    )
    for x, symbol, color, name in (
        (290, "o", INK, "Half amplitude"),
        (394, "D", DARK, "Full amplitude"),
    ):
        ax.plot(
            x,
            -12,
            marker=symbol,
            ms=5.0,
            mfc="white" if symbol == "o" else color,
            mec=color,
            mew=0.9,
        )
        label(ax, x + 7, -12, name, 9, DARK, "normal", "left")
    rule(1, 486, -20, GRAY)
    label(ax, 103, -29, "Reference turnover", 9, INK, "bold")
    label(
        ax, 321, -29, "Effect on growth as newcomer admission rises from 0.5 to 1", 9, INK, "bold"
    )
    zero = 274
    label(ax, zero, -69, "0", 8.4, DARK)
    ax.plot([zero] * 2, [-64, -36], lw=0.72, color=GRAY, zorder=1)
    for name, y in (("Gobang", -42.5), ("Delivery", -58.5)):
        i = next(j for j, r in enumerate(rr) if r["game"] == name)
        label(ax, 49, y, name, 9, INK, "bold", "right")
        lo, hi = [float(rr[i]["turnover_q_" + lvl]) for lvl in ("half", "full")]
        label(ax, 103, y, f"{lo:.1%}  to  {hi:.1%}", 9, INK)
        rule(160, 482, y, FAINT, 0.50)
        x0, x1 = zero + half[i] * 3520, zero + full[i] * 3520
        right = x1 > x0
        color = BLUE if full[i] > 0 else ORANGE
        rule(x0, x1, y, GRAY, 1.3)
        ax.plot(x0, y, marker="o", ms=5.3, mew=0.9, mec=INK, mfc="white", zorder=4)
        ax.plot(x1, y, marker="D", ms=5.2, mew=0.55, mec="white", mfc=color, zorder=4)
        for is_full, x, val in ((False, x0, half[i]), (True, x1, full[i])):
            sign = 1 if right == is_full else -1
            txt = (f"{val:+.3f}" if abs(val) >= 0.001 else f"{val:+.4f}").replace("-", "−")
            fg = (NAVY if val > 0 else RUST) if is_full else DARK
            label(
                ax,
                x + 6 * sign,
                y,
                txt,
                8.9,
                fg,
                "bold" if is_full else "normal",
                "left" if sign > 0 else "right",
                bbox=dict(boxstyle="square,pad=.08", fc="white", ec="none"),
            )
    finish(
        f,
        4,
        "data/aging/ablation.csv",
        "Primary seed 20261125. All 77 windows, 500 paired draws/window before exclusions. "
        "a: half-to-full cyclic contrast on initial and final loss. b: marginal effects on A and their interaction. "
        "c: reference turnover and q effects on A at a=.5 and a=1. Both rows use a common linear scale across amplitudes.",
    )


if __name__ == "__main__":
    with paper_style():
        ablation()
