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
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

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
              for r in read(HERE/'changes.csv')]
    assert len(points)==19 and all(o*f*(f-o)!=0 for o,f in points)
    order = sorted(points,key=lambda r:r[0]-r[1])
    observed,fixed = zip(*order)
    gaps = [f-o for o,f in order]
    counts = Counter(('up' if o>0 else 'down','up' if f>0 else 'down',
                     'positive' if f>o else 'negative') for o,f in points)
    expected = {(r['encountered'],r['fixed'],r['gap_sign']):int(r['users'])
                for r in read(HERE.parent/'directions.csv')}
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
        r,=[r for r in read(HERE.parent/'deletions.csv') if r['unit']=='user' and r['measure']==name]
        # The original changes were rounded to 0.01 pp for each plotted coordinate.
        tol=.010001 if name=='gap' else .005001
        assert abs(min(drop)-float(r['min_mean_pp']))<tol
        assert abs(max(drop)-float(r['max_mean_pp']))<tol
        assert sum(v>0 for v in drop)==int(r['positive_means'])
    return [(o/100,f/100) for o,f in order]

def resample(seed):
    """Resampling needs the pooled level and the variation within each panel."""
    series=json.loads((HERE/'centered.json').read_text())
    assert all(abs(mean(z))<=.005001 for z in series)
    hist={int(r['registered_opponents']):int(r['revisions']) for r in read(HERE/'sizes.csv')}
    assert min(hist)==3 and sum(hist.values())==36
    assert Counter(map(len,series))=={m:n for m,n in hist.items() if m>=5}
    assert len(series)==19 and sum(map(len,series))==181
    print('Registered panel sizes: 3 opponents for 6 revisions, 4 for 11, 5 or more for 19.')
    main,=[r for r in read(HERE.parent/'sets.csv') if r['set']=='main']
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
        ref=[float(r['mean_pp']) for r in read(HERE.parent/'panel_means.csv')]
        assert len(ref)==len(vals)
        # Deviation rounding contributes <=0.005 pp. Stored means are rounded
        # to 0.00001 pp and the stored pooled total to 0.0000001 pp.
        err=max(abs(a-b) for a,b in zip(vals,ref))
        assert err<=.005006 and [round(lo,2),round(hi,2)]==[5.92,12.19]
        print(f'Maximum difference from the 10,000 sorted archived means: {err:.6f} pp.')

def draw(points):
    os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'output/font-cache'))
    sys.path.insert(0,str(ROOT))
    import figures as fig
    with tempfile.TemporaryDirectory() as tmp, fig.mpl.rc_context():
        fig.FAMILY=fig.serif(tmp)
        f=fig.canvas(235,218)
        ax=fig.axes(f,12,28,211,169)
        ticks=range(-80,61,20)
        ax.set(xlim=(-89,64),ylim=(-.65,21.5),yticks=[],xticks=list(ticks))
        ax.set_xlabel('Change in mean score (percentage points)',labelpad=2.5)
        ax.tick_params(axis='x',labelsize=8.3)
        for x in ticks:
            for ymin,ymax in [(-.46,3.46),(5.44,20.48)]:
                ax.plot([x,x],[ymin,ymax],color=fig.GRAY if x==0 else fig.FAINT,
                        lw=.86 if x==0 else .43,zorder=0)
        higher=sum(fx>o for o,fx in points)
        assert higher==15
        for j,(obs,fix) in enumerate(points):
            y=20-j if j<higher else 18-j
            ax.plot([obs,fix],[y,y],lw=.98,color=fig.GRAY,zorder=1)
            ax.plot(obs,y,'o',mfc='white',mec=fig.ORANGE,mew=1.05,ms=5.45,zorder=2,
                    label='Encountered opponents' if j==0 else None)
            ax.plot(fix,y,'D',mfc=fig.BLUE,mec='white',mew=.34,ms=3.8,zorder=3,
                    label='Fixed reference opponents' if j==0 else None)
        for y,s,c in [(21.2,'Higher against fixed reference opponents  (15 users)',fig.NAVY),
                      (4.5,'Higher against encountered opponents  (4 users)',fig.RUST)]:
            fig.label(ax,-88,y,s,8.75,c,'bold','left')
        ax.legend(ncol=2,loc='lower center',bbox_to_anchor=(.5,1.038),borderpad=0,
                  handlelength=1,handletextpad=.35,columnspacing=1.0,fontsize=8.1)
        fig.finish(f,5,'../panels/paired/changes.csv','Rounded paired changes from Figure 5.')
    print('Figure 5 written as PDF and SVG in output/figures.')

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
        draw(points)
