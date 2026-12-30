"""Leave out one held-out opponent at a time in each mean-score design in Table 2."""
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comparisons import DATA, ROOT, difference, midranks, require


def omit_each(case):
    """Change only R. Remove the same opponent column from every target row."""
    old, recent, reference = (case[key] for key in ("old", "recent", "reference"))
    n, k, m = len(old), len(old[0]), len(reference[0])
    require(m > 1, "Need at least two reference opponents")
    for matrix, width in ((old, k), (recent, k), (reference, m)):
        require(len(matrix) == n and all(len(row) == width for row in matrix),
                "Invalid target or opponent count")
    a, b = midranks(old), midranks(recent)
    full = difference(a, b, midranks(reference))
    gaps = [difference(a, b, midranks(reference, omit_column=j)) for j in range(m)]
    design = dict(environment=case["game"], k=k, targets=n, reference_size=m)
    summary = dict(**design, delta_full=full, delta_min=min(gaps), delta_max=max(gaps),
                   recent_leads=sum(d > 0 for d in gaps), ties=gaps.count(0),
                   older_leads=sum(d < 0 for d in gaps))
    details = [dict(**design, omitted_reference=j, delta=d) for j, d in enumerate(gaps, 1)]
    return summary, details


def write(path, rows):
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


# Regression targets from the independent calculation on the six published matrices.
# Columns give recent leads, ties, older leads, and endpoints of the deletion range.
EXPECTED = {
    ("Snake 3v3", 20): (81, 0, 0, .064534, .098478),
    ("GRF 11v11", 3): (10, 0, 0, .049301, .073693),
    ("GRF 11v11", 5): (1, 0, 4, -.011681, .063551),
    ("Olympics Integrated", 3): (0, 0, 10, -.038096, -.019118),
    ("Reversi", 23): (9, 6, 10, -.033333, .050000),
    ("Olympics Football", 8): (0, 0, 5, -.119048, -.071429),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "outputs/ranking")
    args = parser.parse_args()
    cases = json.loads((DATA / "ranking/ranking.json").read_text(encoding="utf8"))
    summaries, details = [], []
    results = {}
    for case in cases:
        row, deletions = omit_each(case)
        key = row["environment"], row["k"]
        require(key not in results, f"Duplicate Table 2 design {key}")
        counts = tuple(row[c] for c in ("recent_leads", "ties", "older_leads"))
        bounds = tuple(round(row[c], 6) for c in ("delta_min", "delta_max"))
        results[key] = counts + bounds
        summaries.append(row)
        details.extend(deletions)
        print(f"{key[0]}, k={key[1]}. Recent / tie / older: {counts}. Range: {bounds}.")
    require(results == EXPECTED, "Mismatch in held-out reference deletions")
    args.out.mkdir(parents=True, exist_ok=True)
    write(args.out / "reference_deletions.csv", summaries)
    write(args.out / "reference_deletion_details.csv", details)
    print(f"PASS Held-out reference: {len(details)} deletions across {len(summaries)} designs.")


if __name__ == "__main__":
    main()
