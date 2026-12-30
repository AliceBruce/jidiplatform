"""Rebuild paired Elo rankings from block-level updates. Optionally replay authorized match inputs."""
from pathlib import Path
import argparse
import csv
import json
from collections import defaultdict
from math import isclose
import numpy as np
from scipy.stats import rankdata, spearmanr

ROOT = Path(__file__).resolve().parents[3]
RATES = (16, 32, 64)


def read(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def save(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(fields.split(","))
        writer.writerows(rows)


def block_ratings(layers, k):
    # Updates within a layer involve disjoint versions, so their order is immaterial.
    rating = defaultdict(lambda: 1000.0)
    n = 0
    for layer in layers:
        active = set()
        for i, j, w in layer:
            assert i != j and w in (-1, 0, 1)
            assert i not in active and j not in active
            active.update([i, j])
            score = (w + 1) / 2
            expected = 1 / (1 + 10 ** ((rating[j] - rating[i]) / 400))
            change = k * (score - expected)
            rating[i] += change
            rating[j] -= change
            n += 1
    assert n == 2500
    assert abs(sum(v - 1000 for v in rating.values())) < 1e-7
    return rating


def authorized_updates(blocks, k):
    first, second = [block_ratings(b, k) for b in blocks]
    common = first.keys() & second.keys()
    return sorted((round(first[v] - 1000, 6), round(second[v] - 1000, 6)) for v in common)


def calculate(data, out, restricted=None):
    """The returned K=32 values can be used directly by the figure generator."""
    if out:
        out.mkdir(parents=True, exist_ok=True)
    totals = defaultdict(list)
    for x in read(data/"elo/updates.csv"):
        totals[int(x["catalog"]), int(x["K"])].append((float(x["earlier_delta"]), float(x["later_delta"])))
    metadata = read(data/"metadata.csv")
    estimates = []
    ranks = []
    main = {}
    expected = {(r["game"], int(r["K"])): r for r in read(data/"block_expected.csv")}
    for item in metadata:
        key = int(item["catalog"])
        if (key, 32) not in totals:
            assert not item["elo_n"] and not item["elo_rho"]
            continue
        name = item["game"]
        with np.load(data/f"game_{key}.npz", allow_pickle=False) as matrix:
            w = matrix["scores"]
        margin = w - w.T
        p = margin.mean(axis=1)
        residual = margin - (p[:, None] - p[None, :])
        tau = (residual**2).sum() / (margin**2).sum()
        if restricted:
            blocks = json.loads((restricted/f"run_{key}.json").read_text())["blocks"]
        for k in RATES:
            pairs = sorted(totals[key, k])
            if restricted:
                assert pairs == authorized_updates(blocks, k), (name, k)
            ratings = 1000 + np.asarray(pairs)
            n = len(ratings)
            assert np.isfinite(ratings).all() and n >= 2
            first, second = rankdata(ratings, axis=0, method="average").T
            ranks.extend((key, k, a, b) for a, b in sorted(zip(first, second)))
            rho = float(spearmanr(first, second).statistic)
            estimates.append((key, name, k, n, tau, rho))
            exp = expected[name, k]
            assert int(exp["shared"]) == n and float(exp["rho"]) == round(rho, 3)
            if k == 32:
                main[key] = (n, rho)
                assert int(item["elo_n"]) == n and isclose(float(item["elo_rho"]), rho, abs_tol=1e-12)
    assert len(main) == 12 and len(totals) == len(expected) == len(estimates) == 36
    archive = sorted((int(x["catalog"]), int(x["K"]), float(x["earlier_rank"]), float(x["later_rank"]))
                     for x in read(data/"rank_pairs.csv"))
    assert sorted(ranks) == archive
    alltests = []
    for k in RATES:
        subset = [z for z in estimates if z[2] == k]
        for omitted in ["all"] + [z[1] for z in subset]:
            keep = [(z[4], z[5]) for z in subset if z[1] != omitted]
            rho = float(spearmanr(*zip(*keep)).statistic)
            alltests.append((k, "" if omitted == "all" else omitted, len(keep), rho))
        local = [x for x in alltests if x[0] == k]
        vals = [x[3] for x in local[1:]]
        print(f"K={k}, across 12 environments {local[0][3]:+.6f}, single omissions [{min(vals):+.6f}, {max(vals):+.6f}]")
    if out:
        save(out/"rank_pairs.csv", "catalog,K,earlier_rank,later_rank", ranks)
        save(out/"block_estimates.csv", "catalog,game,K,shared,tau,rho", estimates)
        save(out/"across_environments.csv", "K,omitted,n,rho", alltests)
    print("Verified all 36 paired rankings and 12 primary estimates.")
    if restricted:
        print("Verified aggregate inputs against the authorized 60,000-task replay.")
    return main


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, default=ROOT/"data/non_transitivity")
    ap.add_argument("--out", type=Path, default=ROOT/"outputs/elo")
    ap.add_argument("--restricted", type=Path, help="optional local directory of authorized replay layers")
    args = ap.parse_args()
    calculate(args.data, args.out, args.restricted)
