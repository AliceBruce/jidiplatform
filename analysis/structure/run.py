"""Check Table S7 and Section 5.2, then export the vector scatterplot in Figure 3."""
import argparse
from collections import Counter
import csv
import json
from itertools import combinations
from math import comb
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'


def read(name):
    with (DATA/name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(path, rows):
    with path.open('w', encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def tau(scores):
    m = scores - scores.T
    p = m.mean(axis=1)
    c = m - (p[:, None] - p[None, :])
    energy = (m*m).sum()
    if len(m) < 3 or energy == 0:
        raise ValueError('Undefined cyclic share')
    return float((c*c).sum()/energy)


def strict_cycles(w):
    # The trace counts ordered walks of length three. With strict edges
    # a directed cycle contributes three walks, an untied triangle six.
    a = (w > w.T).astype(np.int64)
    b = a + a.T
    cycles = int(np.trace(a @ a @ a)) // 3
    strict = int(np.trace(b @ b @ b)) // 6
    return cycles, strict


def check_pool_source(w, design):
    """Match the permuted score vectors in the last two Table 2 designs to S7."""
    chart = np.column_stack([design[key] for key in ('old', 'recent', 'reference')])
    # Target and opponent positions differ between the two releases.
    # First match score multisets, then require a single target permutation
    # to match every complete column, preserving multiplicities.
    matrix = np.round(w, 10)
    chart = np.round(chart, 10)
    score_counts = [Counter(row) for row in matrix]
    targets = []
    for row in chart:
        counts = Counter(row)
        matches = [i for i, available in enumerate(score_counts) if not (counts - available)]
        assert len(matches) == 1
        targets.append(matches[0])
    assert len(set(targets)) == len(targets)
    candidates = np.delete(matrix[targets], targets, axis=1)
    assert not (Counter(map(tuple, chart.T)) - Counter(map(tuple, candidates.T)))
    print(f"Table 2 | {design['game']} | {chart.shape[0]} targets x {chart.shape[1]} opponents "
          f"including the reference matched to the {len(w)}-policy matrix in Table S7.")


def control(w, k, game):
    """Draw random principal submatrices retaining the observed number of rows."""
    n = len(w)
    t = tau(w)
    rng = np.random.default_rng(81000+game)
    if comb(n, k) <= 10000:
        samples = combinations(range(n), k)
    else:
        samples = (rng.choice(n, k, replace=False) for _ in range(10000))
    differences = []
    for idx in samples:
        block = w[np.ix_(idx, idx)]
        if (block != block.T).any():
            differences.append(t - tau(block))
    lo, mid, hi = np.quantile(differences, [.025, .5, .975])
    return len(differences), lo, mid, hi


def removal(w, event, exclusive, game):
    t = tau(w)
    def after(mask):
        k = int((~mask).sum())
        if k == len(mask) or k < 3:
            return k, '', ''
        new = tau(w[np.ix_(~mask, ~mask)])
        return k, new, t - new

    k, new, delta = after(event)
    ke, _, de = after(exclusive)
    draws = lo = mid = hi = ''
    if k == len(w):
        position = 'no overlap'
    elif k < 3:
        position = 'insufficient'
    else:
        draws, lo, mid, hi = control(w, k, game)
        position = 'below' if delta < lo else 'above' if delta > hi else 'inside'
    return dict(total=len(w), tau_full=t, kept=k, tau_kept=new, delta=delta,
                n_end_exclusive=ke, delta_end_exclusive=de,
                draws=draws, q025=lo, q50=mid, q975=hi, position=position)


def depth(n, pairs, game):
    """Within each pair, partition the recovered outcomes into near-equal halves."""
    i, j, counts, wins, draws = pairs.astype(np.int64).T
    assert len(pairs) == comb(n, 2)
    assert np.all(i != j) and np.all(counts >= 2)
    assert len(set(zip(np.minimum(i, j), np.maximum(i, j)))) == len(i)
    assert np.all((wins >= 0) & (draws >= 0) & (counts >= wins+draws))
    scores = np.full((n, n), .5)
    def estimate(win_score):
        scores[i, j] = win_score
        scores[j, i] = 1 - win_score
        return tau(scores)
    points = wins + draws/2
    full = estimate(points/counts)
    rng = np.random.default_rng(810+game)
    halves = []
    for _ in range(1000):
        k = counts//2 + (counts % 2)*rng.integers(0, 2, len(counts))
        h = rng.hypergeometric(wins, counts - wins, k)
        d = rng.hypergeometric(draws, counts - wins - draws, k - h)
        pts = h + d/2
        halves += [estimate(pts/k), estimate((points - pts)/(counts - k))]
    lo, mid, hi = np.quantile(halves, [.025, .5, .975])
    return dict(pairs=len(counts), median_matches=np.median(counts),
                recovered_tau=full, q025=lo, q50=mid, q975=hi)


def check_catalog():
    catalog = read('catalog.csv')
    assert len(catalog) == len(set(row['catalog'] for row in catalog)) == 109
    assert Counter(r['category'] for r in catalog) == dict(SA=59, CP=33, CO=12, ST=5)
    tags = Counter(t for r in catalog for t in r['analyses'].split())
    assert tags == dict(S=15, H=3, C=5, T=13, E=12, R=8, A=6, a=5)
    return {int(r['catalog']):r['analyses'].split() for r in catalog}


def main(out, plot):
    out.mkdir(exist_ok=True, parents=True)
    tags = check_catalog()
    expected = {r['game']:r for r in read('expected.csv')}
    designs = json.loads((ROOT.parent/'data/ranking.json').read_text(encoding='utf8'))
    linked = {r['game'].removeprefix('Olympics '):r for r in designs[4:]}
    assert set(linked) == {'Reversi','Football'} and len(designs)==6
    estimates, depth_results, coverage, fig = [], [], [], []
    for r in read('metadata.csv'):
        game, name = int(r['catalog']), r['game']
        with np.load(DATA/f'game_{game}.npz', allow_pickle=False) as d:
            w = d['scores']
            if name in linked:
                check_pool_source(w, linked.pop(name))
            counts = d['match_counts']
            assert 'T' in tags[game] and ('E' in tags[game]) == bool(r['elo_n'])
            assert np.allclose(w + w.T, 1) and np.array_equal(counts, counts.T)
            offdiag = counts[np.triu_indices(len(w), 1)]
            assert offdiag.min() >= 10
            t = tau(w)
            n_latest = int(r['latest_with_results'])
            num, den = strict_cycles(w)
            coverage.append(dict(game=name, n=len(w), latest=n_latest, size_ratio=len(w)/n_latest,
                                 median_matches=np.median(offdiag), tau=t, strict_triples=den,
                                 directed_cycles=num, cycle_fraction=num/den,
                                 elo_n=r['elo_n'], elo_rho=r['elo_rho']))
            if r['elo_n']:
                fig.append(dict(game=name, n=len(w), tau=t, elo=float(r['elo_rho']), m=int(r['elo_n'])))
            res = removal(w, d['in_event'], d['excluding_end'], game)
            for key, val in res.items():
                want = expected[name][key]
                if isinstance(val, str):
                    assert want == val, (name, key, want, val)
                else:
                    np.testing.assert_allclose(val, float(want), rtol=0, atol=1e-10,
                                               err_msg=f'{name}, {key}')
            estimates.append(dict(game=name, **res))
            if 'depth_pairs' in d:
                dep = depth(len(w), d['depth_pairs'], game)
                assert round(dep['recovered_tau'], 4) == {2:.4831, 6:.1350}[game]
                if game == 2:
                    assert [round(dep[s], 3) for s in ['q025','q50','q975']] == [.629,.644,.660]
                depth_results.append(dict(game=name, **dep))

    assert not linked
    assert len(fig) == 12 and len(coverage) == 13 and len(depth_results) == 2
    coverage.sort(key=lambda r:-r['tau'])
    fig.sort(key=lambda r:-r['tau'])
    def rank_correlation(points, y):
        return float(spearmanr([r['tau'] for r in points], [r[y] for r in points]).statistic)
    rho = rank_correlation(fig, 'elo')
    contrast = {r['game']: r['elo'] for r in fig}
    assert [round(contrast[g],3) for g in ('Wrestling','Football')] == [.862,.354]
    cyc = rank_correlation(coverage, 'cycle_fraction')
    leave = [dict(omitted=r['game'], rho=rank_correlation(fig[:j]+fig[j+1:], 'elo'))
             for j,r in enumerate(fig)]
    omitted = [r['rho'] for r in leave]
    assert [round(x, 3) for x in (rho, min(omitted), max(omitted), cyc)] == [-.196,-.300,.027,.275]
    lo = min(leave, key=lambda row: row['rho'])
    hi = max(leave, key=lambda row: row['rho'])
    assert (lo['omitted'], hi['omitted']) == ('Delivery', 'Reversi')
    flips = [row['omitted'] for row in leave if row['rho'] * rho < 0]
    assert flips == ['Reversi'] and len(leave) == 12
    print(f"Appendix 2.3 | omitted {lo['omitted']}: {lo['rho']:+.6f}, omitted {hi['omitted']}: {hi['rho']:+.6f}. Sign changes only without {flips[0]}.")
    print(f"Figure 3 | {len(fig)} environments | Spearman {rho:.6f} | omit one [{min(omitted):.6f}, {max(omitted):.6f}]")
    print("Figure 3, archived Elo agreement. Wrestling .862, Football .354.")
    print(f"Strict triples | {len(coverage)} environments | Spearman {cyc:.6f}")
    ratios = [r['size_ratio'] for r in coverage]
    print(f"Matrix sizes relative to latest counts | {min(ratios):.1%} to {max(ratios):.1%}")
    valid = [r for r in estimates if r['delta'] != '']
    assert len(valid) == 9 and sum(r['delta']>0 for r in valid) == 7
    assert all(r['delta'] * r['delta_end_exclusive'] > 0 for r in valid)
    print('Event removal | 7 decreases and 2 increases in cyclic share')
    for row in valid:
        if row['position'] != 'inside':
            print(f"{row['game']} | {row['delta']:+.6f} | {row['position']} the matched-size range")
    for row in depth_results:
        print(f"{row['game']} | recovered {row['recovered_tau']:.6f} | halves {row['q50']:.6f} "
              f"[{row['q025']:.6f}, {row['q975']:.6f}]")
    write(out/'coverage.csv', coverage)
    write(out/'event_removal.csv', estimates)
    write(out/'depth.csv', depth_results)
    write(out/'structure.csv', fig)
    write(out/'leave_one_game.csv', leave)
    if plot:
        from importlib.util import module_from_spec, spec_from_file_location
        spec = spec_from_file_location('figure3', ROOT/'figure3.py')
        figure = module_from_spec(spec)
        spec.loader.exec_module(figure)
        figure.draw(fig, out)
    print('Structure checks passed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT/'output', help='Output directory')
    parser.add_argument('--no-figure', action='store_true', help='Run numerical checks only')
    args = parser.parse_args()
    main(args.out, not args.no_figure)
