"""Reproduce the ranking comparisons and robustness checks in Section 4."""
import csv
from itertools import combinations, islice
import json
import os
from pathlib import Path

# Keep small sparse solves from starting many BLAS threads on an idle laptop.
# Explicit user settings always take precedence.
if __name__ == '__main__':
    for variable in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'):
        os.environ.setdefault(variable, '1')

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data/ranking'
EXPECTED = ROOT / 'tests/expected/ranking'
POOLS = ('old', 'recent', 'reference')
K_VALUES = (32, 16, 64)
ALPHAS = (.1, .5, 1.)
EPS = 1e-10
ORDERS = 2000


def read_table(name, key):
    with (EXPECTED / name).open(encoding='ascii') as f:
        return {(int(r['design']), float(r[key])): r for r in csv.DictReader(f)}


def ranks(scores):
    """Standardize midranks along the last dimension. Higher scores rank first."""
    x = rankdata(-np.round(scores, 12), method='average', axis=-1)
    x -= x.mean(axis=-1, keepdims=True)
    norm = np.linalg.norm(x, axis=-1, keepdims=True)
    return np.divide(x, norm, out=np.full_like(x, np.nan), where=norm > 0)


def delta(old, recent, ref):
    """Subtract two Spearman correlations using a paired reference ranking."""
    return ((ranks(recent) - ranks(old)) * ranks(ref)).sum(axis=-1)


def signed(x):
    return f'{x:+.6f}' if abs(x) > EPS else ' 0.000000'


def tally(x):
    x = np.asarray(x)
    if not np.isfinite(x).all():
        raise ValueError('Unexpected undefined correlation')
    return np.array([(x > EPS).sum(), (abs(x) <= EPS).sum(), (x < -EPS).sum()])


def stationary(w, alpha, m=50):
    """Target marginals from the two-population finite-intensity alpha-Rank chain."""
    n, k = w.shape
    index = np.arange(n*k).reshape(n, k)
    src, dst = [], []
    for grid in (index, index.T):
        # Mutate a single role, holding the other role's action fixed.
        i, j = np.nonzero(~np.eye(len(grid), dtype=bool))
        src.append(grid[i].ravel())
        dst.append(grid[j].ravel())
    # Row utility is W and column utility is 1-W.
    u = w.ravel()
    gain = alpha * np.r_[u[dst[0]] - u[src[0]], u[src[1]] - u[dst[1]]]
    fixation = np.full_like(gain, 1. / m)
    np.divide(np.expm1(-gain), np.expm1(-m * gain), out=fixation, where=gain != 0)
    q = sparse.coo_matrix((fixation / (n+k-2), (np.concatenate(src), np.concatenate(dst))),
                          shape=(n*k, n*k)).tocsc()
    # Fill in the self-loop probabilities implicitly and impose unit total mass.
    outgoing = np.asarray(q.sum(axis=1)).ravel()
    if outgoing.max() > 1 or q.data.min() <= 0:
        raise ValueError('Invalid transition rates')
    kernel = (q - sparse.diags(outgoing)).T.tocsc()
    system = sparse.vstack([kernel[:-1], sparse.csr_matrix(np.ones((1, n*k)))], format='csc')
    pi = spsolve(system, np.r_[np.zeros(n*k-1), 1.])
    np.testing.assert_allclose(kernel @ pi, 0, atol=1e-11, rtol=0)
    np.testing.assert_allclose(pi.sum(), 1, atol=1e-10, rtol=0)
    if pi.min() < -1e-11:
        raise ValueError('Negative stationary mass')
    return pi.reshape(n, k).sum(axis=1)


def elo(w, orders, k):
    """One simultaneous two-sided rating update per recorded aggregate score."""
    n, p = w.shape
    trials = np.arange(len(orders))
    a = np.full((len(trials), n), 1000.)
    b = np.full((len(trials), p), 1000.)
    for cells in orders.T:
        i, j = np.divmod(cells, p)
        expect = 1 / (1 + 10 ** ((b[trials, j] - a[trials, i]) / 400))
        change = k * (w[i, j] - expect)
        a[trials, i] += change
        b[trials, j] -= change
    np.testing.assert_allclose(a.sum(1) + b.sum(1), 1000 * (n+p), atol=1e-7, rtol=0)
    return a


def elo_comparisons(design, tables, draws, expected):
    archived, redraw = [], []
    for j, (role, w) in enumerate(zip(POOLS, tables)):
        orders = draws[f'elo{design-1}_{role}']
        if orders.shape != (ORDERS, w.size) or not np.all(np.sort(orders, axis=1) == np.arange(w.size)):
            raise ValueError('Each trial must visit every target-opponent cell once')
        archived.append(np.asfortranarray(orders, dtype=np.int32))
        rng = np.random.default_rng(810000 + 10 * (design-1) + j)
        redraw.append(np.array([rng.permutation(w.size) for _ in range(ORDERS)], dtype=np.int32, order='F'))
    for k in K_VALUES:
        row = expected[design, k]
        results = []
        for orders in (archived, redraw):
            d = delta(*(elo(w, o, k) for w, o in zip(tables, orders)))
            results.append(np.r_[np.median(d), np.quantile(d, [.025, .975]), tally(d)])
        values = ['median_delta', 'q025', 'q975', 'recent_leads', 'ties', 'older_leads']
        np.testing.assert_allclose(results[0], [float(row[c]) for c in values], atol=EPS, rtol=0)
        fields = [signed(v[0]) + '  ' + '/'.join(str(int(x)) for x in v[3:]) for v in results]
        print(f'  Elo K={k:2}     ' + '    '.join(fields))


def bootstrap(rows, mu, expected):
    """Replay joint target draws. The last column is the frequency of each multiset."""
    n = len(mu[0])
    freq = rows[:, -1].astype(int)
    if freq.sum() != 10000 or not np.all(rows[:, :-1].sum(1) == n):
        raise ValueError('Invalid bootstrap schedule')
    ids = np.repeat(np.tile(np.arange(n), len(rows)), rows[:, :-1].ravel()).reshape(-1, n)
    d = delta(*(scores[ids] for scores in mu))
    valid = np.isfinite(d)
    x = np.sort(np.repeat(d[valid], freq[valid]))
    low, high = [x[round(q*(len(x)-1))] for q in (.025, .975)]
    np.testing.assert_allclose([len(x), low, high], expected, atol=5.01e-7, rtol=0)
    print(f'  Target bootstrap  {len(x)}/10000 valid  [{signed(low)}, {signed(high)}]')


def subsets_snake(tables):
    """Enumerate 10 of 20 in each pool, then count paired differences by bisection."""
    scale = 10**12
    ref = ranks(tables[2].mean(1))
    agreements = []
    for w in tables[:2]:
        # Ten games per cell with half-credit for a tie.
        points = np.rint(w.T * 20).astype(np.int32)
        np.testing.assert_allclose(points, w.T * 20, atol=1e-10, rtol=0)
        subsets = combinations(range(20), 10)
        batches = []
        while True:
            batch = list(islice(subsets, 4096))
            if not batch:
                break
            normalized = ranks(points[np.asarray(batch)].sum(axis=1))
            rho = (normalized * ref).sum(1)
            if not np.all(np.isfinite(rho)):
                raise ValueError('Non-finite subset correlation')
            batches.append(np.rint(rho * scale).astype(np.int64))
        agreements.append(np.sort(np.concatenate(batches)))
    old, recent = agreements
    total = len(recent)*len(old)

    def count_at_most(bound):
        return np.searchsorted(recent, old + bound, side='right').sum()

    def quantile(q):
        lo, hi = -2*scale, 2*scale
        threshold = int(np.ceil(q*total))
        while lo < hi:
            mid = (lo+hi)//2
            if count_at_most(mid) >= threshold:
                hi = mid
            else:
                lo = mid+1
        return lo/scale

    pct = (total-count_at_most(0))/total
    values = [quantile(p) for p in (.025, .5, .975)]
    np.testing.assert_allclose([pct, *values], [.897758543, -.042238, .078477, .180881],
                               atol=5.01e-7, rtol=0)
    quantiles = ' '.join(signed(v) for v in values)
    print(f'  Snake 10-of-20 pairs  {total}  recent leads {pct:.2%}  q025/median/q975  {quantiles}')


def football_subsets(tables):
    extra = np.array(json.loads((DATA / 'football_extra.json').read_text()), dtype=float)
    choices = np.column_stack((tables[1], extra))
    if choices.shape != (8, 11) or not ((choices >= 0) & (choices <= 1)).all():
        raise ValueError('Invalid pool extension')
    old, ref = tables[0].mean(1), tables[2].mean(1)
    d = np.array([delta(old, choices[:, c].mean(1), ref) for c in combinations(range(11), 8)])
    np.testing.assert_equal([tally(d)[0], len(d)], [35, 165])
    print(f'  Football 8-of-11 pools  recent leads {tally(d)[0]}/{len(d)}')


def run():
    cases = json.loads((DATA / 'ranking.json').read_text(encoding='utf8'))
    elo_archive = read_table('archive_reference.csv', 'K')
    crossed = read_table('crossed_reference.csv', 'alpha')
    if len(cases) != 6 or len(elo_archive) != 18 or len(crossed) != 18:
        raise ValueError('Incomplete design or comparison tables')
    # Reference summaries are used exclusively to test independently computed values.
    target_reference = [(10000, -.067800, .320000), (9761, -.252287, .342481),
                        (9997, -.279817, .186267), (9960, -.231016, 0.)]
    deletion_reference = {5: (-.047619, 0.), 6: (-.214286, .035714)}
    counts = []
    print('Delta = agreement(recent, reference) - agreement(older, reference)')
    print('Elo columns: archived median and counts, redrawn median and counts.')
    print('Counts: recent leads / ties / older leads. M = mean, A = alpha-Rank.')
    print('In each pair of letters the candidate rule precedes the reference rule.')
    with np.load(DATA / 'draws.npz', allow_pickle=False) as draws:
        for i, case in enumerate(cases, start=1):
            tables = [np.asarray(case[p], dtype=float) for p in POOLS]
            mu = [w.mean(1) for w in tables]
            n, k = tables[0].shape
            print(f"\n{i}. {case['game']}   targets {n}   pool size {k}")
            if i <= 4:
                bootstrap(draws[f'bootstrap{i-1}'], mu, target_reference[i-1])
            if i in (5, 6):
                d = np.array([delta(*(np.delete(x, j) for x in mu)) for j in range(n)])
                np.testing.assert_allclose([d.min(), d.max()], deletion_reference[i], atol=5.01e-7, rtol=0)
                print(f'  Delete one target  [{signed(d.min())}, {signed(d.max())}]')
            if i == 1:
                subsets_snake(tables)
            if i == 6:
                football_subsets(tables)
            elo_comparisons(i, tables, draws, elo_archive)
            print('  Intensity      MM          AM          MA          AA')
            for a in ALPHAS:
                ar = [stationary(w, a) for w in tables]
                ds = np.array([delta(x[0], x[1], y[2]) for x, y in [(mu, mu), (ar, mu), (mu, ar), (ar, ar)]])
                truth = crossed[i, a]
                names = ('mean_mean', 'alpha_mean', 'mean_alpha', 'alpha_alpha')
                np.testing.assert_allclose(ds, [float(truth[t]) for t in names], atol=EPS, rtol=0)
                counts.append(np.sign(ds[0])*ds[1:])
                print(f'  alpha={a:3.1f}    ' + '   '.join(signed(z) for z in ds))
    for column, label in enumerate(('Candidates only', 'Reference only', 'All pools')):
        x = np.array(counts)[:, column]
        print(f'{label}: {sum(x < -EPS)} reversed choices and {sum(abs(x) <= EPS)} ties in {len(x)} comparisons.')
    print('Archived Elo and crossed-rule comparisons match the supplied tables.')


if __name__ == '__main__':
    run()
