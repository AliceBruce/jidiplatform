"""Outcome rule sensitivity. The alternate field serves only as a diagnostic."""
import argparse
import csv
from pathlib import Path
import numpy as np
from run import tau, removal, write
root=Path(__file__).resolve().parent
def matrix(a):
    i,j,n,w,d=a.astype(np.int64).T
    m=np.full((max(max(i),max(j))+1,)*2,.5)
    assert len(set(zip(np.minimum(i,j),np.maximum(i,j))))==len(m)*(len(m)-1)//2
    assert np.all((n>0)&(w>=0)&(d>=0)&(w+d<=n)&(i!=j))
    m[i,j]=(w+.5*d)/n
    m[j,i]=1-m[i,j]
    return m
def audit():
    with (root/'outcome_audit.csv').open() as f:
        for row in csv.DictReader(f):
            z={k:int(v) for k,v in row.items()}
            g=z['catalog']
            assert z['unique_labeled']+z['duplicate_groups']+z['unresolved_singletons']==z['task_pairings']
            assert z['opposite_winner']+z['decisive_draw']+z['draw_decisive']==z['labels_vs_total_disagreements']==z['disagreements_2021']
            assert z['readable_logs']==z['returns_match_labels'] and z['returns_match_total']==0
            data=np.load(root/f'data/game_{g}.npz')
            alt=np.load(root/f'data/alternative_{g}.npz')['depth_pairs']
            prim=data['depth_pairs']
            assert int(prim[:,2].sum())==z['unique_labeled'] and int(alt[:,2].sum())==z['total_order_retained']
            new=matrix(prim)
            np.testing.assert_allclose(new,data['scores'],atol=1e-12,rtol=0)
            other=matrix(alt)
            i,j,n,_,_=alt.astype(np.int64).T
            same=data['match_counts'][i,j]==n
            diff=abs(other[i,j]-new[i,j])>1e-10
            assert [sum(~same),sum(diff),sum(same&diff)]=={2:[9,9,0],6:[827,1339,699]}[g]
            print('Catalog',g,'tau with recorded labels and alternate field',tau(new),tau(other))
            if g==6:
                for w,expected in [(new,(.085158,-.009466,.082238,'above')),(other,(.055404,-.006675,.081191,'inside'))]:
                    x=removal(w,data['in_event'],data['excluding_end'],g)
                    vals=tuple(round(x[t],6) for t in ('delta','q025','q975'))+(x['position'],)
                    assert vals==expected,vals
                    print('Snake 3v3 event exclusions (delta, lo, hi, position)',vals)
def matrix_bridge():
    """Check for an exact row/column relabeling between each replay and S7."""
    import json
    with (root/'data/metadata.csv').open() as f:
        keys={row['game']:row['catalog'] for row in csv.DictReader(f)}
    games=json.loads((root.parent/'replay/inputs/games.json').read_text())['games']
    assert len(games)==8
    for row in games:
        key=keys[row['game'].removeprefix('Olympics ')]
        w=np.asarray(row['W'])
        m=np.load(root/f'data/game_{key}.npz')['scores']
        comp=(np.sort(w,axis=1)[:,None,:]==np.sort(m,axis=1)[None,:,:]).all(axis=2)
        assert np.all(comp.sum(axis=1)==1) and np.all(comp.sum(axis=0)==1)
        idx=comp.argmax(axis=1)
        assert np.array_equal(w,m[np.ix_(idx,idx)])
    print("All eight replay matrices equal the S7 matrices after local index permutations.")


def all_cells():
    with (root/'data/coverage_audit.csv').open() as f:
        rows=[{k:int(v) for k,v in row.items()} for row in csv.DictReader(f)]
    assert len(rows)==len({r['catalog'] for r in rows})==13
    for r in rows:
        d=np.load(root/f"data/game_{r['catalog']}.npz")
        n=d['match_counts']
        x,y=np.triu_indices(len(n),1)
        assert len(x)==r['pairs'] and n[x,y].sum()==r['task_occurrences']
        pts=2*d['scores'][x,y]*n[x,y]
        np.testing.assert_allclose(pts,np.round(pts),atol=1e-8,rtol=0)
        assert r['mismatched_n']==r['mismatched_points']==r['noncomplementary']==0
    assert sum(r['pairs'] for r in rows)==34917
    print('Recovered counts for 34,917 pairs in 13 matrices. Raw-record comparisons are reported aggregates.')

def compare_targets(dated, game, primary, alternate):
    """Explain why two different complete matrices can yield the same replay."""
    # Opponent-wise shifts common to every target cancel in pairwise differences.
    # For each column the range of the shifts is the largest such discrepancy.
    changed = np.abs(primary - alternate) > 1e-10
    assert np.array_equal(changed, changed.T)
    targets_seen = np.zeros(len(primary), dtype=bool)
    cells_seen = np.zeros_like(changed)
    half_shift = dated.half_amplitude(primary) - dated.half_amplitude(alternate)
    windows = 0
    full_error = window_error = 0.
    for base in game['baselines']:
        for window in base['windows']:
            windows += 1
            targets, stage, keep, _ = dated.members(base, window, len(primary))
            opponents = np.flatnonzero(stage <= 4)
            assert np.array_equal(keep, np.sort(np.r_[targets, opponents]))
            targets_seen[targets] = True
            ix = np.ix_(targets, opponents)
            cells_seen[ix] = True
            full_error = max(full_error, float(np.ptp(half_shift[ix], axis=0).max()))
            subset = np.ix_(keep, keep)
            shift = (dated.half_amplitude(primary[subset])
                     - dated.half_amplitude(alternate[subset]))
            local = np.ix_(np.searchsorted(keep, targets), np.searchsorted(keep, opponents))
            window_error = max(window_error, float(np.ptp(shift[local], axis=0).max()))

    row = dict(windows=windows, changed_pairs=int(np.triu(changed, 1).sum()),
               targets=int(targets_seen.sum()),
               changed_target_rows=int(changed[targets_seen].any(axis=1).sum()),
               candidate_cells=int(cells_seen.sum()),
               changed_cells=int(changed[cells_seen].sum()),
               max_half_contrast_change=full_error,
               max_window_half_contrast_change=window_error)
    assert row['windows'] == 14 and row['changed_pairs'] == 1339
    assert row['targets'] == 29 and row['changed_target_rows'] == 0
    assert row['candidate_cells'] == 2948 and row['changed_cells'] == 0
    assert max(full_error, window_error) < 1e-12
    print(f"Snake 3v3 | {row['changed_pairs']} unordered payoffs changed. "
          f"All {windows} windows, {row['targets']} target rows and "
          f"{row['candidate_cells']} distinct target-opponent cells checked.")
    print(f"Maximum change in pairwise target contrasts at half amplitude "
          f"(full history, through window end): {full_error:.2e}, {window_error:.2e}")
    return row


def replay_check(out):
    import json, importlib.util
    spec=importlib.util.spec_from_file_location('dated',root.parent/'replay/run.py')
    dated=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dated)
    data=json.loads((dated.ROOT/'inputs/games.json').read_text())
    x,=[g for g in data['games'] if g['game']=='Snake 3v3']
    w=np.array(x['W'])
    m=np.load(root/'data/game_6.npz')['scores']
    idx=(np.sort(w,axis=1)[:,None,:]==np.sort(m,axis=1)[None,:,:]).all(axis=2).argmax(axis=1)
    assert np.array_equal(w,m[np.ix_(idx,idx)])
    other=matrix(np.load(root/'data/alternative_6.npz')['depth_pairs'])[np.ix_(idx,idx)]
    comparison = compare_targets(dated, x, w, other)
    with np.load(dated.ROOT/'inputs/draws.npz') as draws:
        for plan in range(1,7):
            results=[]
            plans=[]
            for W in (w,other):
                half=dated.half_amplitude(W)
                rows=[]
                for base in x['baselines']:
                    z=dated.draw_plan(base,len(W),data['draws'],plan,draws,None)
                    for window in base['windows']:
                        rows.append(dated.run_window(W,half,base,window,z,archived=True))
                assert len(rows)==14
                plans.append(rows)
                v=dated.game_result(plan,x['game'],rows,dated.SCOPES[0],'all')
                results.append([v[k] for k in ('L0','Lh','A','growth_cyclic','growth_arrivals','growth_interaction')])
            for a, b in zip(*plans):
                assert a['valid'] == b['valid']
                np.testing.assert_allclose(a['loss'], b['loss'], atol=5e-7, rtol=0)
            np.testing.assert_allclose(results[0],results[1],atol=5e-7,rtol=0)
    out.mkdir(parents=True, exist_ok=True)
    write(out / 'snake_replay.csv', [comparison])
    print('Snake 3v3 | Six plans checked with both matrices. Primary lag and effect estimates agree to reporting precision.')

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=root.parent/'output'/'structure',
                        help='Directory for snake_replay.csv')
    args = parser.parse_args()
    all_cells()
    audit()
    matrix_bridge()
    replay_check(args.out)
