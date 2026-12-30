"""Cross-check reported results directly from the inputs and generated CSV files.

Run after python analysis/verify.py. Python 3.9+, standard library only.
The reference values below are transcribed from the paper at its displayed
precision. We never parse console messages or load the saved expected outputs.
"""
import argparse
import csv
from collections import Counter, defaultdict
from itertools import combinations
import json
from math import fsum, isclose, isfinite, sqrt
from pathlib import Path
from statistics import fmean, median
import sys
import xml.etree.ElementTree as ET


def check(label, actual, expected):
    if actual != expected:
        raise ValueError(f"{label}: received {actual!r}, expected {expected!r}")


def check_gap(label, actual, expected):
    if not isclose(float(actual), expected, rel_tol=0, abs_tol=1e-12):
        raise ValueError(f"{label}: received {actual!r}, expected {expected!r}")


def rows(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def index(records, key):
    result = {r[key]: r for r in records}
    check(f"unique rows by {key}", len(result), len(records))
    return result


def ranks(values):
    # Rank 1 for the highest value. Midranks preserve ties.
    return [sum(x > v for x in values) + (1 + values.count(v)) / 2 for v in values]


def spearman(x, y):
    check("paired sample sizes", len(x), len(y))
    m = (len(x) + 1) / 2
    u = [a - m for a in ranks(x)]
    v = [b - m for b in ranks(y)]
    return fsum(a*b for a, b in zip(u, v)) / sqrt(fsum(a*a for a in u)*fsum(b*b for b in v))


# Table 2. Key = (environment, opponents per candidate pool).
# T, R, rho(old,new), reversals, strict pairs, rho(old,ref), rho(new,ref), delta.
TABLE2 = {
    ("Snake 3v3", 20): (15, 81, .800, 19, 103, .856, .933, .077),
    ("GRF 11v11", 3): (8, 10, .864, 0, 17, .873, .922, .049),
    ("GRF 11v11", 5): (8, 5, .945, 0, 23, .970, .958, -.012),
    ("Olympics Integrated", 3): (8, 10, .993, 0, 21, .899, .868, -.032),
    ("Reversi", 23): (9, 25, .917, 3, 36, .633, .600, -.033),
    ("Olympics Football", 8): (8, 5, .643, 7, 28, .833, .714, -.119),
}


def table2(root):
    cases = json.loads((root/"data/ranking.json").read_text(encoding="utf-8"))
    out = root/"output/ranking"
    designs = rows(out/"reference_deletions.csv")
    details = rows(out/"reference_deletion_details.csv")
    def design(row):
        return row["environment"], int(row["k"])
    check("S2 designs", sorted(map(design, designs)), sorted(TABLE2))
    check("S2 reference omissions", len(details), sum(r[1] for r in TABLE2.values()))
    seen = []
    for case in cases:
        n, k, ref = len(case["old"]), len(case["old"][0]), len(case["reference"][0])
        key = case["game"], k
        seen.append(key)
        scores = []
        for name, width in (("old", k), ("recent", k), ("reference", ref)):
            matrix = case[name]
            check(f"{key} {name} dimensions", [len(row) for row in matrix], [width]*n)
            check(f"{key} {name} scores", all(0 <= x <= 1 for row in matrix for x in row), True)
            scores.append([round(fmean(row), 12) for row in matrix])
        old, new, reference = scores
        products = [(old[i]-old[j])*(new[i]-new[j]) for i, j in combinations(range(n), 2)]
        a, b = spearman(old, reference), spearman(new, reference)
        actual = (n, ref, round(spearman(old, new), 3), sum(p < 0 for p in products),
                  sum(p != 0 for p in products), round(a, 3), round(b, 3), round(b-a, 3))
        check(f"Table 2 {key}", actual, TABLE2[key])

        # Regenerate all held-out rankings from the unmodified reference rows.
        summary, = [r for r in designs if design(r) == key]
        deleted = index([r for r in details if design(r) == key], "omitted_reference")
        check(f"S2 {key} reference columns", set(deleted), {str(j+1) for j in range(ref)})
        for row in [summary, *deleted.values()]:
            check(f"S2 {key} dimensions", (int(row["targets"]), int(row["reference_size"])), (n, ref))
        values = []
        for j in range(ref):
            reranked = [round(fmean(row[:j] + row[j+1:]), 12) for row in case["reference"]]
            d = spearman(new, reranked) - spearman(old, reranked)
            d = 0. if abs(d) < 1e-10 else d
            values.append(d)
            check_gap(f"S2 {key} deletion {j+1}", deleted[str(j+1)]["delta"], d)
        for field, value in (("delta_full", b-a), ("delta_min", min(values)), ("delta_max", max(values))):
            check_gap(f"S2 {key} {field}", summary[field], value)
        counts = sum(x>0 for x in values), values.count(0), sum(x<0 for x in values)
        check(f"S2 {key} counts", tuple(int(summary[c]) for c in
              ("recent_leads", "ties", "older_leads")), counts)
    check("Table 2 designs", sorted(seen), sorted(TABLE2))
    print("PASS Table 2: six designs, pool sizes, strict reversals, rank correlations and leads.")
    print("PASS S2: verified the full lead, each of 136 reference omissions, counts and ranges.")


# Table 4. Windows, observed sizes, turnover (%), initial gap, final gap, change.
TABLE4 = {
    "Wrestling": (3, [10], 10.4, .074, .076, .002),
    "Snake 3v3": (14, [10], 18.8, .147, .145, -.002),
    "GRF 11v11": (4, [6], 39.8, .149, .123, -.026),
    "Running": (8, [9, 10], 58.0, .063, .071, .008),
    "Football": (6, [4, 9], 60.5, .332, .360, .027),
    "Gobang": (17, [9, 10], 61.8, .464, .608, .144),
    "Integrated": (4, [5], 62.3, .170, .252, .082),
    "Delivery": (21, [4], 63.1, .405, .302, -.103),
}


def table4(root):
    out = root/"output/replay"
    cells = rows(out/"cells.csv")
    check("replay factorial rows", len(cells), 308)
    windows = defaultdict(dict)
    for row in cells:
        key = row["game"], row["baseline"], row["days"]
        scenario = float(row["a"]), float(row["q"])
        windows[key][scenario] = row
    check("replay windows", len(windows), 77)
    grouped = defaultdict(list)
    for key, grid in windows.items():
        check(f"{key} factorial cells", set(grid), {(.5,.5), (.5,1), (1,.5), (1,1)})
        for a in (.5, 1):
            check(f"{key} admission at baseline a={a}",
                  float(grid[a, .5]["L0"]), float(grid[a, 1]["L0"]))
        grouped[key[0]].append(grid[1, 1])
    games = index([r for r in rows(out/"games.csv") if
                   (r["plan"], r["sample"], r["decomposition"]) == ("1", "all", "full_history")], "game")
    check("Table 4 replay cohorts", set(grouped), set(games))
    check("Table 4 environments", sorted(g.removeprefix("Olympics ") for g in grouped), sorted(TABLE4))
    for game, group in grouped.items():
        record = games[game]
        check(f"{game} windows", len(group), int(record["windows"]))
        means = {col: fmean(float(r[col]) for r in group) for col in ("turnover", "L0", "Lh", "A")}
        for col, value in means.items():
            field = "turnover_full" if col == "turnover" else col
            check(f"{game} {field} vs. window average",
                  isclose(value, float(record[field]), abs_tol=1e-10, rel_tol=0), True)
        # Subtract before rounding. Each eligible window carries the same weight.
        delta = means["Lh"] - means["L0"]
        check(f"{game} change", isclose(delta, means["A"], abs_tol=1e-10, rel_tol=0), True)
        actual = (len(group), sorted({int(r["k"]) for r in group}), round(100*means["turnover"], 1),
                  round(means["L0"], 3), round(means["Lh"], 3), round(delta, 3))
        check(f"Table 4 {game}", actual, TABLE4[game.removeprefix("Olympics ")])
    print("PASS Table 4: all eight rows from 77 windows. Admission leaves 154 initial comparisons unchanged.")


# Figure 3. Matrix size, shared versions, cyclic share and two-block Elo agreement.
FIGURE3 = {
    "Reversi": (83,84,.483,.179), "Wrestling": (108,195,.269,.902),
    "Football": (37,42,.262,.187), "Gobang": (55,59,.239,.912),
    "Delivery": (23,33,.216,.956), "GRF 5v5": (26,27,.209,.939),
    "Table Hockey": (20,19,.200,.595), "Running": (65,66,.185,.577),
    "GRF 11v11": (25,26,.175,.946), "Integrated": (38,62,.165,.916),
    "Snake 3v3": (121,191,.125,.904), "Snake 1v1": (148,286,.125,.638),
}


def figure3(root):
    out = root/"output/structure"
    points = index(rows(out/"structure.csv"), "game")
    omitted = index(rows(out/"leave_one_game.csv"), "omitted")
    check("Figure 3 environments", set(points), set(FIGURE3))
    check("Figure 3 single omissions", set(omitted), set(points))
    for game, row in points.items():
        actual = (int(row["n"]), int(row["m"]), round(float(row["tau"]), 3), round(float(row["elo"]), 3))
        check(f"Figure 3 {game}", actual, FIGURE3[game])

    def correlation(exclude=None):
        sample = [r for g, r in points.items() if g != exclude]
        return spearman([float(r["tau"]) for r in sample], [float(r["elo"]) for r in sample])

    check("Figure 3 Spearman", round(correlation(), 3), -.294)
    leave = {g: correlation(g) for g in points}
    for game, value in leave.items():
        check(f"Figure 3 omit {game}", round(value, 10), round(float(omitted[game]["rho"]), 10))
    check("Appendix 2.3 minimum omission", min(leave, key=leave.get), "Snake 1v1")
    check("Appendix 2.3 range", (round(min(leave.values()), 3), round(max(leave.values()), 3)), (-.418, -.082))
    check("Appendix 2.3 sign reversals", [g for g, rho in leave.items() if rho > 0], [])
    print("PASS Figure 3: 12 environments, Spearman correlation and every single omission.")


def sensitivity(root):
    """Check the published comparisons against the newly generated output files."""
    out = root / "output"
    events = index(rows(out / "structure/event_removal.csv"), "game")
    check("S7 matrices", len(events), 13)
    for col, n, direction, expected in [
            ("", 9, "above", (.085, -.009, .082)),
            ("_end_exclusive", 12, "inside", (.046, -.011, .066))]:
        key = "delta" + col
        valid = {g:r for g,r in events.items() if r[key]}
        check("S7 comparisons and drops " + col,
              (len(valid), sum(float(r[key]) > 0 for r in valid.values())), (9, 7))
        outside = {"Gobang", "Table Hockey", "Football"}
        if not col:
            outside.add("Snake 3v3")
        check("S7 matched controls " + col,
              {g for g,r in valid.items() if r["position"+col] in ("above","below")}, outside)
        r = valid["Snake 3v3"]
        check("S7 dated sample " + col, int(r["n_end_exclusive" if col else "kept"]), n)
        check("S7 position " + col, r["position"+col], direction)
        check("S7 Snake ranges " + col, tuple(round(float(r[k+col]), 3)
              for k in ("delta", "q025", "q975")), expected)
    bridge, = rows(out / "structure/snake_replay.csv")
    check("Appendix Snake coverage", tuple(int(bridge[k]) for k in
          ("windows","changed_pairs","targets","changed_target_rows","candidate_cells","changed_cells")),
          (14,1339,29,0,2948,0))
    for k in ("max_half_contrast_change", "max_window_half_contrast_change"):
        check("Snake paired contrasts " + k, 0 <= float(bridge[k]) < 1e-12, True)
    print("PASS S7: both calendar rules, matched intervals and Snake target contrasts.")

    records = rows(out / "periods/s9.csv")
    key = lambda r: (int(r["catalog"]), int(r["min_matches"]), int(r["period"]))
    scores = {key(r):r for r in records}
    expected = {
        (6,1,0): (.992,.974,.977), (6,1,1): (.992,.985,.985), (6,1,2): (.979,.976,.994),
        (34,10,0): (.803,.803,.803), (34,10,1): (1.,.803,1.),
        (34,1,0): (.785,.785,.785), (34,1,1): (1.,.785,1.),
        (88,1,0): (.968,.694,.884), (88,1,1): (.809,.694,.927)}
    check("S9 comparisons", len(records), 9)
    check("S9 agreement by reference", {k: tuple(round(float(r[f]),3) for f in
          ("rho_pooled","rho_excluding","rho_equal_period")) for k,r in scores.items()}, expected)
    for minimum, counts in [(1,(36,78,1)),(10,(28,66,1))]:
        row = scores[34,minimum,0]
        check("S9 GRF ties and reversals", tuple(int(row[f]) for f in
              ("local_ties","target_pairs","strict_reversals")), counts)
    coverage = rows(out / "periods/coverage.csv")
    check("S9 coverage designs", len(coverage), 6)
    failed = {(int(r["catalog"]),int(r["min_matches"])): (int(r["covered_cells"]),
              int(r["candidate_cells"]),int(r["eligible_targets"]),r["pool_sizes"])
              for r in coverage if r["status"]=="insufficient"}
    check("S9 losses of coverage", failed, {(6,10):(605,4560,13,"0;0;0"),(88,10):(1,1240,0,"0;0")})
    omissions = index(rows(out / "periods/integrated_target_deletions.csv"), "omitted_target")
    check("S9 Integrated omissions", set(omissions), {str(i) for i in range(1, 21)})
    periods = json.loads((root / "periods/periods.json").read_text(encoding="utf-8"))
    cohort, = [d["contrasts"]["1"] for d in periods if d["catalog"] == 88]
    for i, record in omissions.items():
        sample = cohort[:int(i)-1] + cohort[int(i):]
        older, newer = map(list, zip(*sample))
        check("S9 fixed lists", tuple(int(record[c]) for c in
              ("targets", "old_opponents", "recent_opponents")), (19, 15, 4))
        # Constant scale factors on the two weighted means leave midranks unchanged.
        for field, a, b in (("delta_pooled", 15, 4), ("delta_equal_period", 1, 1)):
            ref = [round(a*x + b*y, 12) for x,y in sample]
            gap = spearman(newer, ref) - spearman(older, ref)
            check_gap(f"S9 omit target {i} {field}", record[field], gap)
        check(f"S9 switch after omitting {i}", (int(record["old_to_recent"]),
              float(record["delta_pooled"]) < 0 < float(record["delta_equal_period"])), (1, True))
    print("PASS S9: 27 correlations, Integrated switch and 20 target deletions, GRF ties and coverage failures.")

    cases = rows(out / "elo/across_environments.csv")
    check("S11 full and leave-one-out", len(cases), 39)
    for k, complete in [(16,-.245),(32,-.294),(64,-.210)]:
        sample = index([r for r in cases if int(r["K"]) == k], "omitted")
        check("S11 omission labels", set(sample), set(FIGURE3) | {""})
        check("S11 complete coefficient", round(float(sample[""]["rho"]), 3), complete)
        if k == 64:
            check("S11 sensitivity to step and sample", round(float(sample["Reversi"]["rho"]), 3), .009)
    print("PASS S11: three Elo steps and all single omissions, including K=64 without Reversi.")


def figure5(root):
    points = rows(root/"panels/paired/changes.csv")
    obs = [float(r["encountered_pp"]) for r in points]
    fixed = [float(r["fixed_pp"]) for r in points]
    check("Figure 5 revisions", len(points), 19)
    check("Figure 5 finite coordinates", all(isfinite(x) and abs(x) <= 100 for x in obs+fixed), True)
    gap = [b-a for a, b in zip(obs, fixed)]
    # Each key records an observed gain, a fixed-set gain and a positive paired gap.
    directions = Counter((a > 0, b > 0, b > a) for a, b in zip(obs, fixed))
    check("Figure 5 six directions", dict(directions),
          {(False, True, True): 2, (False, False, True): 5, (False, False, False): 2,
           (True, True, True): 8, (True, True, False): 1, (True, False, False): 1})
    check("Figure 5 positive gaps and fixed gains", (sum(x > 0 for x in gap), sum(x > 0 for x in fixed)), (15, 11))
    same = [abs(b-a) for a, b in zip(obs, fixed) if a*b > 0]
    check("Figure 5 same sign, median absolute gap", (len(same), round(median(same), 2)), (16, 10.96))
    check("Figure 5 rounded means in points", [round(fmean(v), 2) for v in (fixed, obs, gap)], [9.08, -5.01, 14.09])
    print("PASS Figure 5: 19 rounded pairs, direction counts, means and same-sign median gap.")


def figures(root):
    for n in range(1, 6):
        directory = root/"output"/("structure" if n == 3 else "figures")
        pdf = (directory/f"fig{n}.pdf").read_bytes()
        check(f"Figure {n} PDF signature", pdf.startswith(b"%PDF-") and pdf.rstrip().endswith(b"%%EOF"), True)
        svg = ET.parse(directory/f"fig{n}.svg").getroot()
        check(f"Figure {n} SVG root", svg.tag.split("}")[-1], "svg")
        check(f"Figure {n} SVG paths", any(e.tag.endswith("}path") for e in svg.iter()), True)
    print("PASS Exports: five PDF signatures and five parseable SVG files with paths.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--analysis-dir", type=Path, default=Path(__file__).resolve().parent/"analysis")
    parser.add_argument("--no-figures", action="store_true", help="Skip only PDF/SVG file checks.")
    args = parser.parse_args()
    for test in (table2, table4, figure3, sensitivity, figure5):
        test(args.analysis_dir)
    if not args.no_figures:
        figures(args.analysis_dir)


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError, IndexError, ET.ParseError, ArithmeticError) as exc:
        sys.exit(f"FAIL: {exc}")
