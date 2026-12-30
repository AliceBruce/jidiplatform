"""Rebuild Table S9 and the reference-weight sensitivity from de-identified summaries."""
import argparse
import csv
from fractions import Fraction
from itertools import combinations
import json
from math import comb, sqrt
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / 'data/ranking/periods'


def midranks(values):
    """Use descending scores, rounding to 12 places before assigning average ranks."""
    scores = [round(v, 12) for v in values]
    return [sum(w > v for w in scores) + (1 + scores.count(v)) / 2 for v in scores]


def rho(x, y):
    """Pearson correlation of two midrank vectors."""
    u = [z - mean(x) for z in x]
    v = [z - mean(y) for z in y]
    den = sqrt(sum(z*z for z in u) * sum(z*z for z in v))
    if not den:
        raise ValueError("Rank correlation is undefined for a constant vector.")
    return sum(i*j for i, j in zip(u, v)) / den


def drop_targets(scores, old_n, recent_n):
    """Re-rank Integrated after each target deletion, retaining both opponent lists."""
    for i in range(len(scores)):
        kept = scores[:i] + scores[i+1:]
        left, right = map(midranks, zip(*kept))
        ref = midranks([(x*old_n + y*recent_n)/(old_n + recent_n) for x,y in kept])
        balanced = midranks([mean(row) for row in kept])
        d = rho(right, ref) - rho(left, ref)
        e = rho(right, balanced) - rho(left, balanced)
        yield dict(omitted_target=i+1, targets=len(scores)-1,
                   old_opponents=old_n, recent_opponents=recent_n,
                   delta_pooled=d, delta_equal_period=e, old_to_recent=int(d < 0 < e))


def evaluate(d, minimum):
    bins = d["period_n"]
    assert len(bins) == 6 and sum(bins) == d["accounts"]
    earlier = [p for p, n in enumerate(bins) if n >= 5]
    target = earlier.pop()
    assert len(earlier) >= 2
    phases = [p for p in earlier for _ in range(bins[p])]
    mask = d["coverage"]
    assert len(mask) == bins[target] and all(len(x) == len(phases) for x in mask)
    assert all(set(x) <= set("012") for x in mask)
    threshold = {1: "1", 10: "2"}[minimum]
    cells = [[c >= threshold for c in row] for row in mask]
    targets = [row for row in cells if all(
        sum(ok for ok, p in zip(row, phases) if p == j) >= 3 for j in earlier)]
    retained = [p for p, col in zip(phases, zip(*targets)) if all(col)]
    size = [retained.count(p) for p in earlier]
    covered, total = sum(map(sum, cells)), len(phases)*len(mask)
    assert len(d["depth_counts"]) == 11 and sum(d["depth_counts"]) == total
    assert sum(d["depth_counts"][minimum:]) == covered
    sufficient = len(targets) >= 2 and all(size)
    key = dict(catalog=d["catalog"], environment=d["env"], min_matches=minimum)
    coverage = dict(**key, covered_cells=covered, candidate_cells=total,
                    eligible_targets=len(targets), candidate_targets=len(mask),
                    pool_sizes=";".join(map(str, size)),
                    status="ok" if sufficient else "insufficient")
    print(f"  Minimum {minimum}, covered cells {covered}/{total}, "
          f"eligible targets {len(targets)}/{len(mask)}, common opponents {size}")
    if not sufficient:
        assert str(minimum) not in d["contrasts"]
        print("  Insufficient coverage for the full comparison.")
        return coverage, []

    # The score rows are permuted independently of the coverage rows. Within
    # each score row, columns describe one target across every earlier period.
    scores = d["contrasts"][str(minimum)]
    assert len(scores) == len(targets)
    assert all(len(row) == len(earlier) for row in scores)
    weighted = [[s*n for s, n in zip(row, size)] for row in scores]
    pooled = midranks([sum(row)/len(retained) for row in weighted])
    # Change only the weights in the reference, before ranking.
    equal_period = midranks([mean(row) for row in scores])
    results = []
    for k, p in enumerate(earlier):
        local = midranks([row[k] for row in scores])
        remaining = midranks([(sum(row)-row[k])/(len(retained)-size[k]) for row in weighted])
        agreement = rho(local, pooled)
        other = rho(local, remaining)
        equal = rho(local, equal_period)
        ties, reversals = 0, 0
        for i, j in combinations(range(len(local)), 2):
            ties += local[i] == local[j]
            reversals += (local[i]-local[j]) * (pooled[i]-pooled[j]) < 0
        pairs = comb(len(local), 2)
        lag = (target - p) * (d["span_days"] // 6)
        print(f"  p{p} ({size[k]}) vs p{target} ({len(targets)}), {lag} days, "
              f"rho {agreement:+.6f}, excluding this pool {other:+.6f}, "
              f"equal periods {equal:+.6f}, local ties {ties}/{pairs}, "
              f"strict reversals vs pooled {reversals}")
        results.append(dict(**key, period=p, target_period=target, opponents=size[k],
                            targets=len(local), days=lag, rho_pooled=agreement,
                            rho_excluding=other, rho_equal_period=equal, local_ties=ties,
                            target_pairs=pairs, strict_reversals=reversals))
    return coverage, results


# Regression checks only. Each key identifies a catalog entry and minimum pair depth.
# Coverage records preserve failures even if the corresponding ranking has no rows.
COVERAGE = {
    (6, 1): (4002, 4560, 24, 24, "93;51;17", "ok"),
    (6, 10): (605, 4560, 13, 24, "0;0;0", "insufficient"),
    (34, 1): (167, 432, 13, 16, "3;8", "ok"),
    (34, 10): (133, 432, 12, 16, "3;8", "ok"),
    (88, 1): (751, 1240, 20, 20, "15;4", "ok"),
    (88, 10): (1, 1240, 0, 20, "0;0", "insufficient"),
}
# Earlier and target periods, opponents, targets, gap, three correlations, local
# ties and strict reversals vs the opponent-weighted reference.
EXPECTED = {
    (6, 1): [(0, 3, 93, 24, 789, .992, .974, .977, 0, 6),
             (1, 3, 51, 24, 526, .992, .985, .985, 0, 7),
             (2, 3, 17, 24, 263, .979, .976, .994, 0, 15)],
    (34, 1): [(0, 2, 3, 13, 586, .785, .785, .785, 36, 1),
              (1, 2, 8, 13, 293, 1., .785, 1., 0, 0)],
    (34, 10): [(0, 2, 3, 12, 586, .803, .803, .803, 28, 1),
               (1, 2, 8, 12, 293, 1., .803, 1., 0, 0)],
    (88, 1): [(0, 4, 15, 20, 968, .968, .694, .884, 0, 11),
              (1, 4, 4, 20, 726, .809, .694, .927, 8, 29)],
    (6, 10): [], (88, 10): [],
}


def save(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT/"outputs/periods",
                        help="Directory for S9, coverage and Integrated deletion CSV files")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Keep Python assertions enabled.")
    items = json.loads((DATA/"periods.json").read_text(encoding="utf-8"), parse_float=Fraction)
    assert sorted((d["catalog"], d["env"]) for d in items) == [
        (6, "Snake 3v3"), (34, "GRF 11v11"), (88, "Olympics Integrated")]
    coverage, results, omissions = [], [], []
    for d in items:
        print(f"{d['env']}: submissions {d['submissions']}, passed {d['passed']}, "
              f"accounts {d['accounts']}, period counts {d['period_n']}")
        events = d["tasks"]
        assert events["observed"] == sum(events[k] for k in ("valid", "invalid", "duplicate", "inconsistent"))
        for n in (10, 1):
            summary, rows = evaluate(d, n)
            key = d["catalog"], n
            assert COVERAGE[key] == tuple(summary[k] for k in (
                "covered_cells", "candidate_cells", "eligible_targets",
                "candidate_targets", "pool_sizes", "status")), key
            observed = [(r["period"], r["target_period"], r["opponents"], r["targets"],
                         r["days"], round(r["rho_pooled"], 3), round(r["rho_excluding"], 3),
                         round(r["rho_equal_period"], 3), r["local_ties"], r["strict_reversals"])
                        for r in rows]
            assert EXPECTED[key] == observed, key
            if key == (88, 1):
                old, recent = rows
                assert old["rho_pooled"] > recent["rho_pooled"]
                assert old["rho_equal_period"] < recent["rho_equal_period"]
                omissions = list(drop_targets(d["contrasts"][str(n)],
                                              old["opponents"], recent["opponents"]))
                assert len(omissions) == 20 and all(r["old_to_recent"] for r in omissions)
                assert round(min(r["delta_equal_period"] for r in omissions), 6) == .001424
            coverage.append(summary)
            results.extend(rows)
    args.out.mkdir(parents=True, exist_ok=True)
    save(args.out/"s9.csv", results)
    save(args.out/"coverage.csv", coverage)
    save(args.out/"integrated_target_deletions.csv", omissions)
    print("Table S9 | All 20 Integrated target deletions preserve the switch on fixed opponent lists.")
    print("Table S9 | Recovered nine pooled comparisons, nine exclusion checks and two insufficient-coverage cases.")
    print("Table S9 | Checked equal-period weights, local ties and strict reversals for all nine rows.")


if __name__ == "__main__":
    main()
