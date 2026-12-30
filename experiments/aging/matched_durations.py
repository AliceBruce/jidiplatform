"""Reproduce the duration-matched comparison in the lower half of Table S3.

With no argument, read the archived primary plan. Pass the corresponding
regenerated cells.csv as an optional argument. Each window has equal weight.
"""
import argparse
from collections import defaultdict
import csv
from pathlib import Path
from statistics import mean

EXPECTED = Path(__file__).resolve().parents[2] / 'tests/expected/aging'
HORIZONS = (30, 90, 180, 365)
# Number of windows, rounded mean final gap and rounded mean change.
PUBLISHED = {
    'Delivery': [(1, .303, -.105), (3, .304, -.103),
                 (6, .302, -.102), (11, .301, -.104)],
    'Olympics Integrated': [(1, .183, .079), (1, .295, .096),
                            (1, .295, .096), (1, .236, .056)]
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cells', nargs='?', type=Path,
                        default=EXPECTED / 'cells.csv')
    args = parser.parse_args()
    groups = defaultdict(dict)
    with args.cells.open(newline='') as stream:
        for row in csv.DictReader(stream):
            name = row['game']
            if name not in PUBLISHED or (float(row['a']), float(row['q'])) != (1, 1):
                continue
            days = int(row['days'])
            baseline = row['baseline']
            group = groups[name, days]
            if days not in HORIZONS or baseline in group:
                raise ValueError(f'Unexpected or duplicate window: {name}, {days}, {baseline}')
            end = float(row['Lh'])
            change = end - float(row['L0'])
            if abs(change - float(row['A'])) > 1e-9:
                raise ValueError(f'Change disagrees with endpoints: {name}, {days}, {baseline}')
            group[baseline] = (end, change)
    print('Table S3, empirical payoffs and full admission (a=q=1)')
    for index, days in enumerate(HORIZONS):
        contrast = {}
        for name in PUBLISHED:
            rows = groups[name, days]
            if not rows:
                raise ValueError(f'No windows for {name}, {days} days')
            end, change = [mean(values) for values in zip(*rows.values())]
            if (len(rows), round(end, 3), round(change, 3)) != PUBLISHED[name][index]:
                raise ValueError(f'Published values differ for {name}, {days} days')
            print(f'{days:3d} days  {name:19s} n={len(rows):2d}  Lh={end:.3f}  A={change:+.3f}')
            contrast[name] = (end, change)
        d, integrated = contrast['Delivery'], contrast['Olympics Integrated']
        if not (d[0] > integrated[0] and d[1] < 0 < integrated[1]):
            raise ValueError(f'Unexpected ordering at {days} days')
    print('The four duration groups reuse policies and are not independent replications.')


if __name__ == '__main__':
    main()
