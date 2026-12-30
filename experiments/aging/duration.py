"""Check the two horizon breakdowns and the window-level cyclic effects.

This standard-library entry point uses the archived plan-1 cells by default.
The full verification calls the same calculation on regenerated cell rows.
"""
from collections import defaultdict
import csv
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data/aging'
EXPECTED = ROOT / 'tests/expected/aging'
HORIZONS = (30, 90, 180, 365)
# Counts and mean changes in order of horizon. All values are window means.
EXAMPLES = {
    "Gobang": [(1, -.019), (3, .022), (6, .131), (7, .231)],
    "Delivery": [(1, -.105), (3, -.103), (6, -.102), (11, -.104)],
}


def selected_windows():
    """Choose the shortest window per population. Break ties by earliest baseline."""
    data = json.loads((DATA/"games.json").read_text())
    keep = {}
    for game in data["games"]:
        name = game["game"]
        for b in game["baselines"]:  # Chronological within game.
            for w in b["windows"]:
                arrivals = [i for stage in w["arrivals"] for i in stage]
                signature = (name, frozenset(b["old"]), frozenset(arrivals[:-8]),
                             frozenset(arrivals[-8:]))
                key = (name, b["key"], int(w["days"]))
                if signature not in keep or key[2] < keep[signature][2]:
                    keep[signature] = key
    return set(keep.values())


def check(cells, games):
    windows = defaultdict(dict)
    for r in cells:
        key = r["game"], r["baseline"], int(r["days"])
        cond = float(r["a"]), float(r["q"])
        assert cond not in windows[key]
        windows[key][cond] = r
    assert len(cells) == 308 and len(windows) == 77
    direct = {}
    contrasts = defaultdict(list)
    baseline_checks = 0
    for key, block in windows.items():
        assert set(block) == {(.5,.5), (.5,1), (1,.5), (1,1)}
        # Admission changes only the treatment of post-baseline arrivals.
        for a in (.5, 1):
            half_q = float(block[a, .5]["L0"])
            full_q = float(block[a, 1]["L0"])
            assert half_q == full_q, (key, a, half_q, full_q)
            baseline_checks += 1
        empirical = block[1,1]
        direct[key] = float(empirical["Lh"]) - float(empirical["L0"])
        assert abs(direct[key] - float(empirical["A"])) < 1e-9
        for endpoint in ("L0", "Lh"):
            effect = mean(float(block[1,q][endpoint]) - float(block[.5,q][endpoint])
                          for q in (.5, 1))
            contrasts[endpoint].append(effect)

    assert baseline_checks == 154
    print("Changing q leaves L0 unchanged in 154/154 checks (77 windows, two amplitudes).")
    counts = [sum(x > 1e-12 for x in contrasts[k]) for k in ("L0", "Lh")]
    assert counts == [67, 77]
    print(f"Positive cyclic contrasts per window: {counts[0]}/77 at baseline, "
          f"{counts[1]}/77 at the end. Windows overlap.")

    selected = selected_windows()
    assert len(selected) == 36 and selected <= windows.keys()
    for sample, keys in (("all", list(windows)), ("distinct", sorted(selected))):
        rows = [r for r in games if str(r["plan"]) == "1" and r["sample"] == sample
                and r["decomposition"] == "full_history"]
        assert len(rows) == 8
        for r in rows:
            changes = [direct[k] for k in keys if k[0] == r["game"]]
            assert len(changes) == int(r["windows"])
            assert abs(mean(changes) - float(r["A"])) < 1e-9
    print("Empirical A by duration with all newcomers eligible (a = q = 1)")
    for game, expected in EXAMPLES.items():
        for days, (n, target) in zip(HORIZONS, expected):
            values = [v for (g, _, h), v in direct.items() if g == game and h == days]
            assert len(values) == n and round(mean(values), 3) == target
            print(f"{game:10} {days:3} days  windows={n:2}  mean A={mean(values):+.3f}")
        unique = [direct[k] for k in selected if k[0] == game]
        assert round(mean(unique), 3) == {"Gobang": .098, "Delivery": -.105}[game]
        print(f"{game:10} distinct  sets={len(unique):2}     mean A={mean(unique):+.3f}")


if __name__ == "__main__":
    def load(name):
        with (EXPECTED/name).open(newline="") as f:
            return list(csv.DictReader(f))
    check(load("cells.csv"), load("games.csv"))
