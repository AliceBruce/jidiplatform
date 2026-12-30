"""Recompute Figure 5 and resample three opponents per registered panel."""
from collections import Counter
from pathlib import Path
from random import Random
from statistics import mean, median
from math import fsum
import argparse
import csv
import json
import os
import sys

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / 'data/progress/paired'

def read(p):
    with p.open(newline='') as f:
        return list(csv.DictReader(f))

def signed(gaps):
    """Exact two-sided Wilcoxon signed-rank test for nonzero, untied gaps."""
    ranks = sorted(gaps,key=abs)
    n = len(ranks)
    assert 0 not in ranks and len(set(map(abs,ranks))) == n
    w = sum(j for j,x in enumerate(ranks,1) if x < 0)
    lower = min(w,n*(n+1)//2-w)
    counts = [1]+[0]*lower
    for r in range(1,n+1):
        for k in range(lower,r-1,-1):
            counts[k] += counts[k-r]
    return lower,2*sum(counts)/2**n

def changes():
    # Integer hundredths of a percentage point avoid floating-point ties.
    points = [(round(100*float(r['encountered_pp'])),round(100*float(r['fixed_pp'])))
              for r in read(DATA/'changes.csv')]
    assert len(points)==19 and all(o*f*(f-o)!=0 for o,f in points)
    order = sorted(points,key=lambda r:r[0]-r[1])
    observed,fixed = zip(*order)
    gaps = [f-o for o,f in order]
    counts = Counter(('up' if o>0 else 'down','up' if f>0 else 'down',
                     'positive' if f>o else 'negative') for o,f in points)
    expected = {(r['encountered'],r['fixed'],r['gap_sign']):int(r['users'])
                for r in read(DATA.parent/'directions.csv')}
    assert counts==expected
    w,p = signed(gaps)
    assert w==26 and round(p,5)==.00392
    estimates = [round(mean(x)/100,2) for x in [fixed,observed,gaps]]
    assert estimates==[9.08,-5.01,14.09] and median(observed)==459
    print('Figure 5. Fixed, encountered, paired gap (pp):', *estimates)
    print(f'All six direction counts agree. Signed-rank W={w}, p={p:.8f}.')
    print('Declines (n=9): two gains, five smaller losses, two larger losses.')
    for name,values in zip(['fixed','encountered','gap'],[fixed,observed,gaps]):
        drop=[(sum(values)-v)/(100*(len(values)-1)) for v in values]
        r,=[r for r in read(DATA.parent/'deletions.csv') if r['unit']=='user' and r['measure']==name]
        # The original changes were rounded to 0.01 pp for each plotted coordinate.
        tol=.010001 if name=='gap' else .005001
        assert abs(min(drop)-float(r['min_mean_pp']))<tol
        assert abs(max(drop)-float(r['max_mean_pp']))<tol
        assert sum(v>0 for v in drop)==int(r['positive_means'])
    return [(o/100,f/100) for o,f in order]

def resample(seed):
    """Resampling needs the pooled level and the variation within each panel."""
    series=json.loads((DATA/'centered.json').read_text())
    assert all(abs(mean(z))<=.005001 for z in series)
    hist={int(r['registered_opponents']):int(r['revisions']) for r in read(DATA/'sizes.csv')}
    assert min(hist)==3 and sum(hist.values())==36
    assert Counter(map(len,series))=={m:n for m,n in hist.items() if m>=5}
    assert len(series)==19 and sum(map(len,series))==181
    print('Registered panel sizes: 3 opponents for 6 revisions, 4 for 11, 5 or more for 19.')
    main,=[r for r in read(DATA.parent/'sets.csv') if r['set']=='main']
    pooled=float(main['fixed_total_pp'])/len(series)
    rng=Random(810 if seed is None else seed)
    if seed is None:
        # The original run used one stream for four target bootstraps first.
        for _ in range(10000*(8+8+8+15)):
            rng.random()
    vals=sorted(pooled + fsum(fsum(rng.sample(v,3)) for v in series)/(3*len(series))
                for _ in range(10000))
    lo,hi=[vals[round(q*(len(vals)-1))] for q in (.025,.975)]
    print(f'Three registered opponents per panel, 10,000 draws: [{lo:+.2f}, {hi:+.2f}] pp.')
    if seed is None:
        ref=[float(r['mean_pp']) for r in read(DATA.parent/'panel_means.csv')]
        assert len(ref)==len(vals)
        # Deviation rounding contributes <=0.005 pp. Stored means are rounded
        # to 0.00001 pp and the stored pooled total to 0.0000001 pp.
        err=max(abs(a-b) for a,b in zip(vals,ref))
        assert err<=.005006 and [round(lo,2),round(hi,2)]==[5.92,12.19]
        print(f'Maximum difference from the 10,000 sorted archived means: {err:.6f} pp.')

if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--no-figure',action='store_true',help='Run only standard-library numerical checks')
    arg.add_argument('--fresh-seed',type=int,help='Use a fresh random stream for panel draws')
    args=arg.parse_args()
    if not __debug__:
        raise RuntimeError('Enable Python assertions.')
    points=changes()
    resample(args.fresh_seed)
    if not args.no_figure:
        os.environ.setdefault('MPLCONFIGDIR', str(ROOT / 'outputs/font-cache'))
        sys.path.insert(0, str(ROOT))
        from figures.figure5 import draw
        draw(points)
