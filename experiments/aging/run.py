"""Replay the paired interventions from de-identified historical score matrices.

Run python3 experiments/aging/run.py from the repository root. Requires NumPy and SciPy.
No network access, platform credentials or private logs are needed.
"""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data/aging'
EXPECTED = ROOT / 'tests/expected/aging'
EFFECTS = ('baseline_cyclic', 'endpoint_cyclic', 'growth_cyclic',
           'growth_arrivals', 'growth_interaction')
SCOPES = ('full_history', 'through_window_end')


def half_amplitude(W):
    """Project margins onto pairwise strength differences and halve the residual."""
    M = W - W.T
    p = M.mean(axis=1)
    D = p[:, None] - p[None, :]
    C = M - D
    np.testing.assert_allclose(np.sum(C * D), 0., atol=1e-9)
    return .5 + .5 * (D + .5 * C)


def cyclic_share(W):
    """Decompose again on the baseline restriction of the transformed payoff."""
    margin = W - W.T
    p = margin.mean(axis=1)
    residual = margin - p[:, None] + p[None, :]
    return np.square(residual).sum() / np.square(margin).sum()


def centered_ranks(W, targets, pools):
    """Rows are draws. Unit-length centered midranks turn Spearman into a dot product."""
    means = W[targets[:, None, None], pools[None, :, :]].mean(axis=2).T
    mid = rankdata(np.round(means, 12), axis=1, method='average')
    mid -= mid.mean(axis=1, keepdims=True)
    with np.errstate(invalid='ignore'):
        return mid / np.linalg.norm(mid, axis=1, keepdims=True)


def draw_plan(b, n, draws, plan, archive, rng):
    """Random priorities and admission coins are reused across all horizons of a baseline."""
    old = np.asarray(b['old'])
    k = min(10, len(old) // 2)
    if rng is None:
        name = b['key'] + '_p' + str(plan)
        frozen = archive[name + '_frozen'].astype(int)
        priority = archive[name + '_rank'].astype(int)
        coins = np.unpackbits(archive[name + '_coin'], count=n, axis=1).astype(bool)
    else:
        frozen = np.array([rng.permutation(old)[:k] for _ in range(draws)])
        priority = rng.random((draws, n)).argsort(axis=1).argsort(axis=1)
        coins = rng.random((draws, n)) < .5
    assert len(old) >= 8 and len(np.unique(old)) == len(old)
    assert frozen.shape == (draws, k) and coins.shape == priority.shape == (draws, n)
    assert np.isin(frozen, old).all() and np.all(np.diff(np.sort(frozen, axis=1), axis=1) > 0)
    assert np.all(np.sort(priority, axis=1) == np.arange(n))
    np.put_along_axis(priority, frozen, n, axis=1)
    return frozen, priority, coins


def members(base, window, size):
    # Each arrivals list holds versions in chronology order within a quarter-window.
    assert len(window['arrivals']) == 4
    old = np.asarray(base['old'])
    incoming = np.array([j for batch in window['arrivals'] for j in batch])
    keep = np.sort(np.r_[old, incoming])
    assert len(incoming) >= 12 and len(np.unique(keep)) == len(keep)
    assert keep[0] >= 0 and keep[-1] < size
    targets, new = incoming[-8:], incoming[:-8]
    stage = np.full(size, 5, dtype=int)
    stage[old] = 0
    for i, batch in enumerate(window['arrivals'], 1):
        stage[batch] = i
    stage[targets] = 5
    signature = (tuple(sorted(old)), tuple(sorted(new)), tuple(sorted(targets)))
    return targets, stage, keep, signature


def run_window(W, primary_half, base, window, draws, archived):
    frozen, priority, coins = draws
    n, k = len(W), frozen.shape[1]
    targets, stage, keep, signature = members(base, window, n)
    # An unavailable policy cannot contribute to the restricted decomposition.
    limited_half = np.full_like(W, np.nan)
    ix = np.ix_(keep, keep)
    limited_half[ix] = half_amplitude(W[ix])
    matrices = (primary_half, limited_half, W)
    fixed = [centered_ranks(m, targets, frozen) for m in matrices]
    loss = np.empty((3, 2, 5, len(frozen)))
    replacements = np.empty((2, len(frozen)))
    for j, q in enumerate((.5, 1.)):
        admitted = (stage == 0) | coins if q == .5 else np.ones_like(coins)
        for t in range(5):
            available = admitted & (stage <= t)
            keys = np.where(available, priority, n)
            pool = keys.argsort(axis=1)[:, :k]
            assert np.all(np.take_along_axis(keys, pool, axis=1) < n)
            if t == 0:
                first = pool
            for i, m in enumerate(matrices):
                z = centered_ranks(m, targets, pool)
                loss[i, j, t] = 1. - (fixed[i] * z).sum(axis=1)
        replacements[j] = (pool[:, :, None] != first[:, None, :]).all(axis=2).mean(axis=1)
    np.testing.assert_allclose(loss[:, 0, 0], loss[:, 1, 0], equal_nan=True)
    # A draw must give defined correlations in all four cells and at all five snapshots.
    mask = np.isfinite(loss[[0, 2]]).all(axis=(0, 1, 2))
    check = np.isfinite(loss[[1, 2]]).all(axis=(0, 1, 2))
    if archived and not np.array_equal(mask, check):
        raise ValueError('Archived decomposition checks disagree on valid draws.')
    if not mask.any() or not np.array_equal(mask, check):
        if not mask.any() or not check.any():
            raise ValueError('A window had no valid paired draws.')
        # The stored plans retain exactly the same draws in both decompositions.
        # Use their intersection if a fresh random plan yields different masks.
        mask &= check
        if not mask.any():
            raise ValueError('No common valid draws.')
    means = loss[..., mask].mean(axis=-1)
    baseline_ix = np.ix_(base['old'], base['old'])
    tau = {i:cyclic_share(matrices[i][baseline_ix]) for i in (0,2)}
    return dict(signature=signature, valid=int(mask.sum()), later=int(len(keep)<n), tau=tau,
                loss=means, turnover=replacements[:, mask].mean(axis=1), k=k,
                key=base['key'], days=window['days'])


def cells_for(name, row):
    for i, a in ((0,.5), (2,1.)):
        for j, q in enumerate((.5,1.)):
            x, y = row['loss'][i, j, [0, -1]]
            yield dict(game=name, baseline=row['key'], days=row['days'], k=row['k'],
                       valid_draws=row['valid'], a=a, q=q, L0=x, Lh=y, A=y-x,
                       turnover=row['turnover'][j], tau_baseline=row['tau'][i])


def game_result(plan, name, rows, scope, sample):
    means = np.mean([r['loss'] for r in rows], axis=0)
    # The empirical condition is shared by both definitions of half amplitude.
    z = means[[SCOPES.index(scope), 2]]
    cyclic = (z[1] - z[0]).mean(axis=0)
    growth = z[:, :, -1] - z[:, :, 0]
    admission = growth[:, 1] - growth[:, 0]
    turn = np.mean([r['turnover'] for r in rows], axis=0)
    return dict(plan=plan, sample=sample, decomposition=scope, game=name,
                windows=len(rows), later_versions_windows=sum(r['later'] for r in rows),
                valid_draws=sum(r['valid'] for r in rows),
                L0=z[1,1,0], Lh=z[1,1,-1], A=growth[1,1],
                baseline_cyclic=cyclic[0], endpoint_cyclic=cyclic[-1],
                growth_cyclic=cyclic[-1]-cyclic[0],
                growth_arrivals=admission.mean(), growth_interaction=admission[1]-admission[0],
                turnover_half=turn[0], turnover_full=turn[1],
                admission_half_amplitude=admission[0], admission_full_amplitude=admission[1])


def grand_mean(rows):
    first = rows[0]
    counts = ('windows', 'later_versions_windows', 'valid_draws')
    out = {k:first[k] for k in ('plan','sample','decomposition')}
    out.update({k:sum(r[k] for r in rows) for k in counts})
    for k in first:
        if k not in out and k != 'game':
            out[k] = np.mean([r[k] for r in rows])
    for k in EFFECTS:
        out['n_positive_'+k] = sum(int(r[k] > 1e-12) for r in rows)
    return out


def compute(fresh_seed=None):
    data = json.loads((DATA/'games.json').read_text())
    rng = None if fresh_seed is None else np.random.default_rng(fresh_seed)
    labels = range(1, data['plans']+1) if rng is None else [f'fresh_{fresh_seed}']
    cells, results, summary = [], [], []
    with np.load(DATA/'draws.npz', allow_pickle=False) as archive:
        for plan in labels:
            primary = plan == 1 or rng is not None
            samples = [('all',s) for s in SCOPES]
            if primary:
                samples.append(('distinct', SCOPES[0]))
            grouped = {pair:[] for pair in samples}
            for game in data['games']:
                name, W = game['game'], np.array(game['W'], dtype=float)
                np.testing.assert_allclose(W+W.T, 1., atol=1e-12, rtol=0)
                half = half_amplitude(W)
                rows, distinct = [], {}
                for base in game['baselines']:
                    draws = draw_plan(base, len(W), data['draws'], plan, archive, rng)
                    for window in base['windows']:
                        row = run_window(W, half, base, window, draws, archived=rng is None)
                        rows.append(row)
                        if primary:
                            cells.extend(cells_for(name, row))
                # Python's stable sort preserves baseline order when durations tie.
                for r in sorted(rows, key=lambda r:r['days']):
                    distinct.setdefault(r['signature'], r)
                for sample, scope in samples:
                    chosen = rows if sample == 'all' else list(distinct.values())
                    grouped[sample,scope].append(game_result(plan,name,chosen,scope,sample))
            for series in grouped.values():
                results.extend(series)
                summary.append(grand_mean(series))
    return dict(cells=cells, games=results, summary=summary)


def write_tables(tables, directory):
    directory.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        with (directory / (name+'.csv')).open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            for row in rows:
                writer.writerow({k:round(float(v),12) if isinstance(v,(float,np.floating)) else v
                                 for k,v in row.items()})


def compare(tables):
    for name, rows in tables.items():
        with (EXPECTED/(name+'.csv')).open() as f:
            expected = list(csv.DictReader(f))
        if len(rows) != len(expected):
            raise ValueError(f'{name}: unexpected row count.')
        for j, (x, y) in enumerate(zip(rows, expected), 1):
            if set(x) != set(y):
                raise ValueError(f'{name}: unexpected columns.')
            for k, v in x.items():
                if isinstance(v, str):
                    ok = v == y[k]
                else:
                    ok = bool(abs(v - float(y[k])) < 1e-9)
                if not ok:
                    raise ValueError(f'{name} row {j}, {k}: {v} disagrees with {y[k]}')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, default=ROOT/'outputs/replay',
                   help='Directory for regenerated tables (default: outputs/replay).')
    p.add_argument('--fresh-seed', type=int, help='Generate one new draw plan in place of the six archived plans.')
    args = p.parse_args()
    if args.output.resolve() in (EXPECTED.resolve(), DATA.resolve()):
        p.error('Choose an output directory outside tests/expected/aging and data/aging.')
    tables = compute(args.fresh_seed)
    if args.fresh_seed is None:
        compare(tables)
        print('All 308 condition rows, 104 game rows and 13 aggregate rows match.')
        from duration import check as check_durations
        check_durations(tables['cells'], tables['games'])
    else:
        print('Fresh random draws. Archived numerical checks are skipped.')
    tau = [c['tau_baseline'] for c in tables['cells'] if c['q'] == 1.]
    n_increases = sum(int(y > x) for x, y in zip(tau[::2], tau[1::2]))
    print(f'Baseline cyclic share increased in {n_increases}/{len(tau)//2} windows.')
    print('Empirical payoffs with all arrivals eligible')
    print('Game                      Windows     L0     Lh       A')
    for row in tables['games'][:8]:
        print('{game:<26} {windows:>4}  {L0:.3f}  {Lh:.3f}  {A:+.3f}'.format(**row))
    print('Positive game counts for the cyclic contrast at baseline, at the end, and on growth')
    for r in tables['summary']:
        print('{plan} {sample:<8} {decomposition:<19} {n_positive_baseline_cyclic} '
              '{n_positive_endpoint_cyclic} {n_positive_growth_cyclic}'.format(**r))
    write_tables(tables, args.output)


if __name__ == '__main__':
    main()
