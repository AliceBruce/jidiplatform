"""Recompute the mean-score, replay and progress contrasts. Python 3.9+, standard library."""
from collections import defaultdict
from itertools import combinations, product
from math import fsum, isfinite, sqrt
from pathlib import Path
import csv
import difflib
import json

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
EXPECTED = ROOT / 'tests/expected/comparisons.txt'


def read_csv(name):
    with (DATA / name).open(encoding='utf8', newline='') as f:
        yield from csv.DictReader(f)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def average(values):
    values = list(values)
    return fsum(values) / len(values)


def midranks(table, omit_column=None, omit_target=None):
    """Higher scores come first. Rerank after removing a target or opponent."""
    scores = [round(average(v for j, v in enumerate(row) if j != omit_column), 12)
              for i, row in enumerate(table) if i != omit_target]
    return [1 + sum(v > s for v in scores) + (scores.count(s) - 1) / 2 for s in scores]


def rho(left, right):
    """Spearman correlation as Pearson correlation of the two midrank vectors."""
    require(len(left) == len(right), 'Unmatched targets')
    a, b = average(left), average(right)
    x, y = [v - a for v in left], [v - b for v in right]
    norm = sqrt(fsum(v*v for v in x) * fsum(v*v for v in y))
    require(norm > 0, 'Undefined correlation with a constant ranking')
    return fsum(u*v for u, v in zip(x, y)) / norm


def difference(old, recent, reference):
    d = rho(recent, reference) - rho(old, reference)
    return 0.0 if abs(d) < 1e-10 else d


def deletion_counts(old, recent, reference):
    """Keep the reference pool fixed. Use all applicable deletions."""
    k = len(old[0])
    a, b, r = map(midranks, [old, recent, reference])
    aa = [midranks(old, j) for j in range(k)]
    bb = [midranks(recent, j) for j in range(k)]
    one = [difference(x, b, r) for x in aa] + [difference(a, y, r) for y in bb]
    both = [difference(x, y, r) for x, y in product(aa, bb)]
    targets = [difference(*(midranks(p, omit_target=i) for p in (old, recent, reference)))
               for i in range(len(old))]
    for kind, values in [('one opponent', one), ('one per pool', both), ('one target', targets)]:
        if k == 5 and kind != 'one per pool':
            continue
        plus, tie, minus = sum(x > 0 for x in values), values.count(0), sum(x < 0 for x in values)
        yield f'    {kind:<14} {plus}/{tie}/{minus}   [{min(values):+.3f}, {max(values):+.3f}]'


def ranking():
    yield '4. Mean-score ranking on equal-sized candidate pools'
    yield 'O = older, N = recent, R = held-out reference. Delta = rho(N,R) - rho(O,R).'
    yield 'Reversals exclude ties. Deletions report recent leads / ties / older leads and range.'
    yield 'Game                  k   T   R   rho(O,N) rho(O,R) rho(N,R)  Delta   Reversed/strict Tied-one Tied-both'
    cases = json.loads((DATA/'ranking/ranking.json').read_text(encoding='utf8'))
    for case in cases:
        old, new, ref = (case[k] for k in ('old', 'recent', 'reference'))
        n, k = len(old), len(old[0])
        require(len(new[0]) == k, 'Unequal candidate pool sizes')
        for pool in (old, new, ref):
            require(len(pool) == n and all(len(r) == len(pool[0]) for r in pool), 'Invalid dimensions')
            require(all(0 <= v <= 1 for r in pool for v in r), 'Invalid mean win score')
        a, b, r = map(midranks, (old, new, ref))
        strict = reversed_pairs = tied_one = tied_both = 0
        for i, j in combinations(range(n), 2):
            x, y = a[i] - a[j], b[i] - b[j]
            strict += x*y != 0
            reversed_pairs += x*y < 0
            tied_one += (x == 0) != (y == 0)
            tied_both += x == y == 0
        require(strict + tied_one + tied_both == n*(n-1)//2, 'Missing target pairs')
        yield (f"{case['game']:<20} {k:2}  {n:2}  {len(ref[0]):2}   {rho(a,b):.3f}    "
               f"{rho(a,r):.3f}    {rho(b,r):.3f}     {difference(a,b,r):+.3f}   "
               f"{reversed_pairs:2}/{strict:<3}          {tied_one:2}        {tied_both:2}")
        if k in (3, 5):
            yield from deletion_counts(old, new, ref)


def replay():
    """Read equal-window averages. Contrasts commute with this linear averaging."""
    yield '5. Sensitivity of initial loss L0, final loss Lh and their difference A'
    yield 'a = cyclic amplitude, q = admission. Each contrast switches 0.5 to 1.'
    yield 'Game                 windows   a on L0    a on Lh     a on A     q on A    interaction   q on A at full a'
    groups = defaultdict(dict)
    windows = {}
    for r in read_csv('aging/replay.csv'):
        g = r['game']
        a, q = float(r['amplitude']), float(r['admission'])
        count = int(r['windows'])
        require(windows.setdefault(g, count) == count, 'Mismatched window counts')
        require((a,q) not in groups[g], 'Duplicate cell')
        v = tuple(float(r[k]) for k in ('initial_loss', 'final_loss', 'turnover'))
        require(all(isfinite(x) and 0 <= x <= 2 for x in v) and v[2] <= 1, 'Invalid cell')
        groups[g][a,q] = v

    stats = []
    for game, cells in groups.items():
        levels = (0.5, 1.0)
        require(set(cells) == set(product(levels, repeat=2)), 'Incomplete factorial design')
        for level in levels:
            require(cells[level,.5][0] == cells[level,1][0], 'Admission changed the starting point')
            require(cells[.5,level][2] == cells[1,level][2], 'Amplitude changed turnover')
        def effect_a(index):
            return average(cells[1,q][index] - cells[.5,q][index] for q in levels)
        growth = {key: v[1] - v[0] for key, v in cells.items()}
        q_half, q_full = (growth[a,1] - growth[a,.5] for a in levels)
        initial, final = effect_a(0), effect_a(1)
        stats.append([initial, final, final-initial, average([q_half,q_full]), q_full-q_half,
                      q_full, cells[1,.5][2], cells[1,1][2]])
        yield f'{game:<20} {windows[game]:4}   ' + '  '.join(f'{x:+.6f}' for x in stats[-1][:6])
    grand = list(map(average, zip(*stats)))
    yield f'{"Equal game mean":<20} {sum(windows.values()):4}   ' + '  '.join(f'{x:+.6f}' for x in grand[:6])
    yield 'Positive games for first five contrasts: ' + ', '.join(
        f'{sum(row[i] > 0 for row in stats)}/{len(stats)}' for i in range(5))
    yield f'Mean turnover for q = 0.5 and q = 1: {grand[6]:.1%}, {grand[7]:.1%}'


def signed_rank_p(n, lower_sum):
    """Two-sided exact signed-rank tail for distinct, nonzero absolute differences."""
    total = n * (n+1) // 2
    require(0 <= lower_sum <= total/2, 'Invalid rank sum')
    counts = [1] + [0] * lower_sum
    for rank in range(1,n+1):
        for y in range(lower_sum, rank-1, -1):
            counts[y] += counts[y-rank]
    return min(1.0, 2 * sum(counts) / 2**n)


def progress():
    yield '6. Changes between versions of the same user, all games pooled'
    r = list(read_csv('progress/revision_totals.csv'))
    require({x['direction'] for x in r} == {'fixed_higher', 'encountered_higher'} and len(r) == 2,
            'Missing direction totals')
    def count(field):
        return sum(int(x[field]) for x in r)
    n = count('users')
    means = [fsum(float(x[field]) for x in r) / n for field in ('fixed_total_pp', 'encountered_total_pp')]
    higher = next(int(x['users']) for x in r if x['direction']=='fixed_higher')
    require(count('absolute_gap_rank_sum') == n * (n+1) // 2, 'Incorrect rank totals')
    w = min(int(x['absolute_gap_rank_sum']) for x in r)
    yield f'Fixed panel: {means[0]:+.2f} pp. Encountered opponents: {means[1]:+.2f} pp.'
    yield f'Mean paired difference: {means[0]-means[1]:+.2f} pp. Fixed-panel change higher: {higher}/{n}.'
    yield f"Users gaining on fixed panels: {count('fixed_gains')}/{n}. On encountered opponents: {count('encountered_gains')}/{n}."
    yield f"Fixed up and encountered down: {count('fixed_up_encountered_down')}. Reverse: {count('fixed_down_encountered_up')}."
    yield f'Paired difference only: W = {w}, two-sided exact p = {signed_rank_p(n,w):.8f}.'


if __name__ == '__main__':
    result = '\n\n'.join('\n'.join(section()) for section in (ranking,replay,progress)) + '\n'
    print(result, end='')
    expected = EXPECTED.read_text(encoding='utf8')
    if result != expected:
        print(''.join(difflib.unified_diff(expected.splitlines(True), result.splitlines(True),
                                          fromfile='tests/expected/comparisons.txt', tofile='computed')))
        raise SystemExit('Difference from the reference output.')
    print('All displayed quantities match tests/expected/comparisons.txt.')
