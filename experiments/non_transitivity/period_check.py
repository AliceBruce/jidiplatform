"""Two-block Elo analysis based on shared-version rank pairs."""
import csv
from pathlib import Path
from collections import defaultdict
from scipy.stats import spearmanr
import numpy as np

DATA = Path(__file__).resolve().parents[2] / 'data/non_transitivity'

def read(name):return list(csv.DictReader((DATA/name).open()))
pairs=defaultdict(list)
for row in read('rank_pairs.csv'):
    pairs[int(row['K']), row['catalog']].append([float(row[x]) for x in ('earlier_rank','later_rank')])
summary=[]
print('Table S11, consecutive blocks. The following estimates at K=32 also supply Figure 3.')
for k in [16,32,64]:
    tau=[];rho=[]
    for r in read('metadata.csv'):
        game=r['catalog']
        if not r['elo_rho']:continue
        scores=np.load(DATA/('game_'+game+'.npz'))['scores']
        m=scores-scores.T
        p=m.mean(axis=1)
        c=m-(p[:,None]-p[None,:])
        t=(c*c).sum()/(m*m).sum()
        a,b=np.array(pairs[k,game]).T
        assert min(len(a),len(b))>=2 and len(a)==len(b)
        for x in (a,b):assert np.allclose(np.sort(x),np.arange(1,len(x)+1))
        corr=spearmanr(a,b).statistic
        tau.append(t);rho.append(corr)
        summary.append((int(game),r['game'],k,len(a),t,corr))
        if k==32: print(r['game'], len(a),round(corr,6))
    assert len(rho)==12
    omit=[spearmanr(np.delete(tau,i),np.delete(rho,i)).statistic for i in range(12)]
    assert round(spearmanr(tau,rho).statistic,3)=={16:-.245,32:-.294,64:-.210}[k]
    print(k, 'across environments',round(spearmanr(tau,rho).statistic,6),'omit range',min(omit),max(omit))
# Verify S11 at table precision
rows = {(r['game'],int(r['K'])): r for r in read('block_expected.csv')}
assert len(rows)==len(summary)==36 and len(pairs)==36
for identifier,game,k,n,t,corr in summary:
    expected=rows[game,k]
    assert int(expected['shared'])==n
    assert round(corr,3)==float(expected['rho'])
contrast={game:corr for _,game,k,_,_,corr in summary if k==32}
assert [round(contrast[g],3) for g in ('Wrestling','Football')]==[.902,.187]
print('Table S11, K=32. Wrestling .902, Football .187.')
print('All 36 block comparisons verified.')
