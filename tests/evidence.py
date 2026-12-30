"""Cross-check the reported dates, service denominators, replay attrition and panel summaries."""
import csv
from collections import Counter
from pathlib import Path
from statistics import mean
import sys

root=Path(__file__).resolve().parents[1]
def data(name):
    with (root/name).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))
def dates():
    rows=data('data/ranking/date_centers.csv')
    assert len(rows)==12
    for key,n,expected in zip(('Snake','A','C','B','Reversi','Football'),(20,3,5,3,23,8),(139.5,495,456,374,10,71)):
        rec=[x for x in rows if x['design']==key]
        assert [x['pool']for x in rec]==['older','recent']
        assert all(int(x['n'])==n for x in rec)
        center=[mean(int(x[f'{q}_middle_day']) for q in ('lower','upper')) for x in rec]
        assert center[1]-center[0]==expected
        print('Table 2 |',key,'median day difference',expected)
def service():
    rows=data('data/platform/timing_summary.csv')
    for x in rows:
        p,r,c,b=[int(x[k]) for k in ('passed','regular','recorded_success','passed_and_recorded_success')]
        assert b<=min(c,p)<=max(c,p)<=r and c+p-b<=r
        assert int(x['passed_hour'])<=b and int(x['any_hour'])<=c
    v=[sum(int(x[k]) for x in rows) for k in ('regular','passed','recorded_success','passed_and_recorded_success')]
    assert v==[16696,10982,10380,10160]
    print('Table S1 | audited, passed, scored, both',v)
def panels():
    bins=data('data/progress/eligibility.csv')
    assert [x['anchor_count'] for x in bins]==['3-4','5-9','10-25']
    groups={r['set']:r for r in data('data/progress/sets.csv')}
    for key,z in [('main',bins[1:]),('additional',bins[:1]),('relaxed',bins)]:
        g=groups[key]
        for a,b in zip(('users','registered_memberships','shared_memberships','fixed_sum_pp','encountered_sum_pp','positive_gaps'),
                       ('users','panel_memberships','shared_memberships','fixed_total_pp','observed_total_pp','higher_fixed')):
            assert abs(sum(float(row[a]) for row in z)-float(g[b]))<2e-7
        print('Table S5 |',key, g['users'],'users, positive gaps',g['higher_fixed'])
        if key=='additional': continue
        sig=[r for r in data('data/progress/signs.csv') if r['group']==key]
        n=int(g['users'])
        assert [int(x['absolute_gap_rank']) for x in sig]==list(range(1,n+1))
        sums=Counter()
        for x in sig:sums[int(x['sign'])]+=int(x['absolute_gap_rank'])
        assert set(sums)=={-1,1} and min(sums.values())==int(g['smaller_rank_sum'])
        assert sum(x['sign']=='1' for x in sig)==int(g['higher_fixed'])
    g=groups['main']
    f,o=(float(g[k]) for k in ('fixed_total_pp','observed_total_pp'))
    estimates=data('data/progress/omission_totals.csv')
    expected={(x['unit'],x['measure']):x for x in data('data/progress/deletions.csv')}
    pairs=data('data/progress/paired/changes.csv')
    for name,total in zip(('fixed','encountered','gap'),(f,o,f-o)):
        omit=[(int(x['omitted_users']),float(x['omitted_sum_pp'])) for x in estimates if x['measure']==name]
        assert len(omit)==6 and sum(n for n,_ in omit)==19 and abs(sum(x for _,x in omit)-total)<=.03
        by_user=[]
        for x in pairs:
            a,b=float(x['fixed_pp']),float(x['encountered_pp'])
            by_user.append((1,{'fixed':a,'encountered':b,'gap':a-b}[name]))
        for unit,col in [('user',by_user),('game',omit)]:
            res=[(total-x)/(19-n) for n,x in col]
            t=expected[unit,name]
            assert len(res)==int(t['cases']) and sum(x>0 for x in res)==int(t['positive_means'])
            for k,v in zip(('min_mean_pp','max_mean_pp'),(min(res),max(res))):
                assert abs(float(t[k])-v)<.0007
            print('Table S6 |',name,unit, 'range from rounded inputs',round(min(res),5),round(max(res),5))
def valid():
    rows=data('outputs/replay/cells.csv' if '--fresh' in sys.argv else 'tests/expected/aging/cells.csv')
    keep=Counter()
    assert len(rows)==308
    for r in rows:
        if float(r['a'])==float(r['q'])==1:
            keep[r['game']]+=500-int(r['valid_draws'])
    print('Undefined paired draws |',dict(keep))
    assert len(keep)==8 and keep['Gobang']==8 and keep['Delivery']==1405 and sum(keep.values())==1413
    assert sum(float(r['a'])==float(r['q'])==1 for r in rows)==77
if __name__=='__main__':
    dates();service();panels();valid()
