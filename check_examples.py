"""Recompute the paper's worked examples from the public inputs (standard library only).

Run python check_examples.py, optionally followed by a different repository path.
The 10 percentage point alert threshold is illustrative.
"""
import argparse
import csv
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
import json
from math import sqrt
from pathlib import Path
from statistics import mean, median


POOLS = ("old", "recent", "reference")


def check(label, actual, expected):
    if actual != expected:
        raise ValueError(f"{label}: received {actual!r}, expected {expected!r}")


def design(cases, name):
    matches = [c for c in cases if c["game"] == name and len(c["old"][0]) == 3]
    check(f"{name} designs with k=3", len(matches), 1)
    case = matches[0]
    for key, width in zip(POOLS, (3, 3, 10)):
        check(f"{name} {key} row widths", list(map(len, case[key])), [width] * 8)
    return case


def scores(case, omit=None):
    """Remove an opponent column from one pool for all targets, then take row means."""
    def kept(key, row):
        return [v for j, v in enumerate(row) if (key, j) != omit]
    return [[round(mean(kept(key, row)), 12) for row in case[key]] for key in POOLS]


def spearman(x, y):
    def centered(values):
        center = (len(values) + 1) / 2
        return [sum(w > v for w in values) + (values.count(v) + 1) / 2 - center
                for v in values]
    a, b = centered(x), centered(y)
    return sum(i*j for i, j in zip(a, b)) / sqrt(sum(i*i for i in a) * sum(j*j for j in b))


def lead(old, recent, reference):
    difference = spearman(recent, reference) - spearman(old, reference)
    return 0.0 if abs(difference) < 1e-10 else difference


def check_grf(case):
    full = scores(case)
    check("GRF baseline recent lead", lead(*full) > 0, True)
    opponents = [lead(*scores(case, (key, j))) for key in POOLS
                 for j in range(len(case[key][0]))]
    # Removing a target deletes its row from all three pools, changing the ranks.
    targets = [lead(*(row[:i] + row[i+1:] for row in full)) for i in range(len(full[0]))]
    leads = sum(d > 0 for d in opponents)
    reversals = sum(d < 0 for d in targets)
    check("GRF deletions", (leads, len(opponents), reversals, len(targets)), (16, 16, 2, 8))
    print(f"GRF k=3: recent leads after {leads}/{len(opponents)} opponent deletions across O, N and R. "
          f"Removing targets reverses {reversals}/{len(targets)} decisions.")


def check_integrated(case):
    old, recent, reference = scores(case)
    disagreements = []
    for i, j in combinations(range(len(old)), 2):
        def order(row):
            return (row[i] > row[j]) - (row[i] < row[j])
        if order(old) != order(recent):
            disagreements.append((order(old), order(recent) * order(reference)))
    check("Integrated (older order, recent × reference order)", disagreements, [(0, -1)])
    print("Integrated: the only disagreement is an older-pool tie. "
          "The recent order for that pair opposes the reference.")


def check_alerts(path):
    with path.open(encoding="utf-8", newline="") as handle:
        pairs = [(Decimal(r["encountered_pp"]), Decimal(r["fixed_pp"]))
                 for r in csv.DictReader(handle)]
    check("Paired users", len(pairs), 19)
    change = median(x for x, _ in pairs)
    check("Encountered median", change, Decimal("4.59"))
    threshold = -10
    alerts = [(x <= threshold, y <= threshold) for x, y in pairs]
    counts = [alerts.count(pair) for pair in
              ((True, True), (True, False), (False, True), (False, False))]
    check("Alert counts (both, encountered only, fixed only, neither)", counts, [4, 4, 0, 11])
    margin = min(abs(v - threshold) for pair in pairs for v in pair)
    check("Minimum distance to threshold", margin, Decimal("1.99"))
    print("Encountered median change:", change, "percentage points")
    print(f"At a drop of at least {-threshold} points: both {counts[0]}, encountered only {counts[1]}, "
          f"fixed only {counts[2]}, neither {counts[3]}.")
    print("Thresholds are applied to archived changes rounded to .01 point.")
    print("Smallest distance to threshold:", margin, "points")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path, nargs="?", default=Path(__file__).resolve().parent)
    root = parser.parse_args().repository
    cases = json.loads((root / "data/ranking/ranking.json").read_text(encoding="utf-8"), parse_float=Fraction)
    check_grf(design(cases, "GRF 11v11"))
    check_integrated(design(cases, "Olympics Integrated"))
    check_alerts(root / "data/progress/paired/changes.csv")


if __name__ == "__main__":
    main()
