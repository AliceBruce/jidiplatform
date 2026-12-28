"""Check the examples in the paper, including the decisions in Section 7."""
from pathlib import Path
import json,csv
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import combinations
from statistics import mean, median
from run import midranks, average, difference
root = Path(__file__).resolve().parent

def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))

def common_opponent_identity():
    """Check Eq. (5) on the replay inputs, then illustrate the additive limit."""
    games=json.loads((root/'replay/inputs/games.json').read_text())['games']
    assert len(games)==8
    for entry in games:
        w=entry['W']
        ids=range(len(w))
        p=[mean(w[i][j]-w[j][i] for j in ids) for i in ids]
        c=[[w[i][k]-w[k][i]-(p[i]-p[k]) for k in ids] for i in ids]
        # Equality for each opponent implies equality for any common pool
        # by averaging. Comparing all rows to row 0 suffices by subtraction.
        for i in ids:
            for k in ids:
                assert abs(w[i][k]+w[k][i]-1)<1e-12
                assert abs(2*(w[i][k]-w[0][k])-(p[i]-p[0])-(c[i][k]-c[0][k]))<1e-12
    print('Eq. (5) checked with common opponents in all eight replay matrices.')

    # Constructed example. Rows 0 and 1 are two versions. The last three
    # are opponents. Centering the strengths makes them the row-mean margins.
    p=[Fraction(x,10) for x in (-1,0,-1,-1,3)]
    w=[[(1+x-y)/2 for y in p] for x in p]
    assert sum(p)==0 and all(0<=v<=1 for row in w for v in row)
    assert all(w[i][j]-w[j][i]==p[i]-p[j] for i in range(5) for j in range(5))
    def score(i,pool):
        return mean(w[i][k] for k in pool)
    for size in range(1,4):
        for pool in combinations((2,3,4),size):
            assert 2*(score(1,pool)-score(0,pool))==p[1]-p[0]>0
    early,late=(2,3),(2,4)
    delta=score(1,late)-score(0,early)
    drift=mean(p[k] for k in late)-mean(p[k] for k in early)
    assert 2*delta==p[1]-p[0]-drift
    assert score(1,(2,))-score(0,(2,))==Fraction(1,20)==-delta
    print('Constructed example only (C = 0). Change on any common pool +5 pp, '
          'on the two different pools of equal size -5 pp.')


def panel_stability():
    """Check which conclusions survive the two sensitivity checks in Section 6."""
    main,=[r for r in rows(root/'panels/sets.csv') if r['set']=='main']
    summaries=rows(root/'panels/panel_comparison.csv')
    transitions=rows(root/'panels/panel_transitions.csv')
    # Zero paired-gap sign switches is a separate archived check. The
    # marginal counts alone would not establish that the same 15 benefited.
    assert int(main['gap_sign_switches'])==0
    assert len(summaries)==2 and sum(int(t['users']) for t in transitions)==19
    for row in summaries:
        key=row['panel']
        assert int(row['positive_gap_all'])==int(main['higher_fixed'])==15
        gains=sum(int(t['users']) for t in transitions if t[key]=='up')
        assert gains==int(row['fixed_gains_all'])==11
        reversals=sum(int(t['users']) for t in transitions if t[key]!=t['encountered'])
        assert reversals==19-int(row['sign_agrees_all'])=={'registered':3,'all_shared':1}[key]
    switches=sum(int(t['users']) for t in transitions if t['registered']!=t['all_shared'])
    assert switches==2
    print('Both definitions favor the fixed panel for the same 15 of 19. '
          'Each gives 11 gains, but two users change direction when panels expand. '
          'Relative to encountered opponents, 3 signs differ with registered anchors and 1 with all shared opponents.')

    fixed,encountered=(Decimal(main[k])/19 for k in ('fixed_total_pp','observed_total_pp'))
    assert [round(v,2) for v in (fixed,encountered,fixed-encountered)]==list(map(Decimal,('9.08','-5.01','14.09')))
    omitted={r['measure']:r for r in rows(root/'panels/deletions.csv') if r['unit']=='game'}
    assert all(int(r['cases'])==6 for r in omitted.values())
    assert [int(omitted[m]['positive_means']) for m in ('fixed','encountered','gap')]==[5,0,6]
    assert Decimal(omitted['fixed']['min_mean_pp'])<0 and Decimal(omitted['encountered']['max_mean_pp'])<0
    low,high=[Decimal(omitted['gap'][k]) for k in ('min_mean_pp','max_mean_pp')]
    assert (round(low,2),round(high,2))==(Decimal('8.74'),Decimal('17.97'))
    print(f'Archived one-environment omissions (Table S6). The mean paired gap stays '
          f'positive in 6/6 ({low:+.2f} to {high:+.2f} pp). The panel mean is positive in 5/6.')


def protocol_examples():
    # Keep strict reversals (F1) separate from reference agreement (F2).
    designs=json.loads((root/'data/ranking.json').read_text())
    grf, = [r for r in designs if 'GRF' in r['game'] and len(r['old'][0]) == 3]
    a,b = [midranks(grf[key]) for key in ('old','recent')]
    assert len(a)==len(b)==8
    diffs=[(a[i]-a[j],b[i]-b[j]) for i in range(len(a)) for j in range(i)]
    assert sum((x==0)!=(y==0) for x,y in diffs)==11
    assert sum(x*y!=0 for x,y in diffs)==17 and not any(x*y<0 for x,y in diffs)
    print('GRF with three opponents per pool: 0/17 strict reversals, 11 changes involving ties.')
    leads={(r['game'],len(r['old'][0])):difference(*(midranks(r[k]) for k in ('old','recent','reference')))
           for r in designs}
    assert len(leads)==len(designs)==6 and all(leads.values())
    assert {design for design,d in leads.items() if d>0}=={('Snake 3v3',20),('GRF 11v11',3)}
    print('Table 2, mean scores. Recent pool closer in Snake and GRF with three opponents. '
          'Older pool closer in the other four designs. The two GRF designs share targets.')

    # Figure 5 orders rows by decreasing paired gap. Coordinates are in pp.
    pairs=[(Decimal(r['encountered_pp']),Decimal(r['fixed_pp']))
           for r in rows(root/'panels/paired/changes.csv')]
    assert len(pairs)==19 and pairs==sorted(pairs,key=lambda x:x[0]-x[1])
    assert tuple(map(round,pairs[0]))==(-18,33)
    assert tuple(map(round,pairs[5]))==(-30,-4)
    assert sum(x<y for x,y in pairs)==15
    assert sum(x*y>0 for x,y in pairs)==16 and sum(y>0 for x,y in pairs)==11
    assert (sum(0<x<y for x,y in pairs),sum(x<y<0 for x,y in pairs),
            sum(x<0<y for x,y in pairs))==(8,5,2)
    print('Figure 5 rows 1 and 6: a reversal and a smaller loss. Higher changes on 15 panels: 8 larger gains, 5 smaller losses, 2 reversals from loss to gain.')
    # F4. Retain same-sign changes on the registered panel. This is descriptive.
    same=[(x,y) for x,y in pairs if x*y>0]
    assert len(same)==16 and all(x*y!=0 for x,y in pairs)
    larger_gains=sum(0<x<y for x,y in same)
    smaller_losses=sum(x<y<0 for x,y in same)
    favorable=sum(y>x for x,y in same)
    assert (larger_gains, smaller_losses, favorable)==(8,5,13)
    # Validate the grouping against counts tabulated before coordinate rounding.
    groups=[r for r in rows(root/'panels/directions.csv') if r['fixed']==r['encountered']]
    assert sum(int(r['users']) for r in groups)==len(same)
    assert sum(int(r['users']) for r in groups if r['gap_sign']=='positive')==favorable
    absolute=sorted(abs(y-x) for x,y in same)
    middle=median(absolute)
    assert absolute[7:9]==[Decimal('10.46'),Decimal('11.46')] and middle==Decimal('10.96')
    print(f'Figure 5, same direction for {len(same)} users. More favorable on the panel for {favorable} '
          f'({larger_gains} larger gains and {smaller_losses} smaller losses). '
          f'Median absolute difference from rounded changes: {middle:.2f} pp.')
    summaries=rows(root/'panels/panel_comparison.csv')
    assert all(int(d['positive_gap_all'])==15 for d in summaries)
    assert {d['panel']:int(d['sign_agrees_all']) for d in summaries}=={'registered':16,'all_shared':18}
    print('Direction agreement: 16/19 on registered panels, 18/19 on all shared opponents.')
    switched=[(float(x),float(y)) for x,y in pairs if x*y<0]
    assert switched==[(-17.54,32.82),(-13.71,1.03),(17.95,-.12)]
    print('Figure 5, changes of sign in pp (encountered, registered), rounded:',switched)

def read_claims():
    snake, = [r for r in json.loads((root/'data/ranking.json').read_text()) if r['game']=='Snake 3v3']
    pools = [snake[k] for k in ('old','recent','reference')]
    old,new,ref = map(midranks,pools)
    u,v = [[average(row) for row in p] for p in pools[:2]]
    assert len(u)==len(v)==15 and all(x>y for x,y in zip(u,v))
    gain=[x-y for x,y in zip(old,new)]
    assert sum(d>0 for d in gain)==9 and sum(d==0 for d in gain)==2
    ix,=[j for j,d in enumerate(gain) if d==max(gain)]
    assert max(map(abs, gain)) == gain[ix] == 6 and median(map(abs, gain)) == 1
    print("Snake example: largest absolute rank change 6 places, median 1 place across 15 targets.")
    assert (old[ix],new[ix],ref[ix])==(13,7,9)
    assert (round(u[ix],6),round(v[ix],6))==(.91,.4975)
    print('Snake, 15/15 score declines, 9/15 rank gains. Largest rank gain: 13 to 7 (reference 9), scores .9100 to .4975.')
    outcomes=rows(root/'data/snake_outcomes.csv')
    for r,pool in zip(outcomes,[u,v]):
        w,d,l=(int(r[x]) for x in ('wins','draws','losses'))
        assert w+d+l==200 and abs((w+d/2)/200-pool[ix])<1e-10
    assert len(outcomes)==2
    print('Mean score with draws worth half a point verified from the two outcome totals.')
    diagram = json.loads((root/'data/framework.json').read_text())
    count = diagram['panel']
    assert (count, count+diagram['early_only'], count+diagram['late_only']) == (10,12,25)
    print('Figure 1, lower row. Shared panel covers 10/12 earlier and 10/25 later opponents.')
    main, = [r for r in rows(root/'panels/sets.csv') if r['set']=='main']
    assert [int(main[k]) for k in ('users','expanded','gap_sign_switches')]==[19,11,0]
    assert [round(float(main[k])/19,2) for k in ('fixed_total_pp','shared_total_pp')]==[9.08,9.21]
    print('All shared opponents versus registered anchors. 11 expanded panels, +9.21 vs +9.08 pp. No gap sign switches in the archived counts.')
    pairs = {tuple(pair) for pair in diagram['rank_pairs']}
    assert len(pairs) == 3 and pairs <= set(zip(old, new))
    assert (old[ix], new[ix]) not in pairs
    print('Figure 1 displays three other targets from the same Snake comparison.')
    snapshots=rows(root/'data/recency.csv')
    assert len(snapshots)==23 and all(float(s['fresh_90d'])>0 for s in snapshots)
    s=snapshots[-1]
    assert s['quarter_end']=='2026-07-31' and int(s['pool_size'])==5117
    assert abs(float(s['fresh_365d'])*5117-247)<1e-8
    print('23 snapshots with a recent submission. Final 365-day count 247/5117.')

def historical_rows():
    # Check which historical rows were selected using the archived summaries.
    history = rows(root/'data/periods.csv')
    selected = [r for r in history if r['shown_in_table_S9'] == '1']
    assert len(history) == 12 and len(selected) == 7
    latest = {}
    for row in history:
        name = row['game']
        latest[name] = max(latest.get(name, -1), int(row['late_period']))
    assert len(latest) == 3
    assert selected == [r for r in history if int(r['late_period']) == latest[r['game']]]
    print('Table S9. Seven period comparisons with the latest target cohort in each environment.')

def aging_contrasts(cells):
    """Compare Table 4 with Figure 4 using all four paired cells per window."""
    by_game=defaultdict(lambda: defaultdict(dict))
    for row in cells:
        condition=(float(row['a']),float(row['q']))
        window=(row['baseline'],int(row['days']))
        group=by_game[row['game']][condition]
        assert window not in group
        group[window]=tuple(float(row[k]) for k in ('L0','Lh','A'))
    chart={r['game']:r for r in rows(root/'data/ablation.csv')}
    assert len(chart)==len(by_game)==8
    contrasts={}
    for game,groups in by_game.items():
        assert set(groups)=={(.5,.5),(.5,1),(1,.5),(1,1)}
        assert all(group.keys()==groups[1,1].keys() for group in groups.values())
        # Average windows equally. The full/full change and marginal effect
        # use the same windows but answer different questions.
        scores={cond:tuple(map(mean,zip(*group.values()))) for cond,group in groups.items()}
        if game=='Olympics Football':
            half, full=scores[.5,1],scores[1,1]
            assert tuple(round(v,3) for v in half[:2]+full[:2])==(.131,.175,.332,.360)
            assert 0<full[2]<half[2] and full[0]>half[0] and full[1]>half[1]
            print('Football, q=1. L0, Lh, A with half and full cyclic amplitude:',
                  *(f'{v:.5f}' for v in half+full))
        direct=scores[1,1][2]
        initial,final,growth=[mean(scores[1,q][j]-scores[.5,q][j] for q in (.5,1))
                              for j in range(3)]
        assert abs(final-initial-growth)<1e-9
        row=chart[game.removeprefix('Olympics ')]
        fields=['full_cyclic_full_arrival_aging_increment','baseline_loss_cyclic_amplitude_marginal',
                'end_loss_cyclic_amplitude_marginal','cyclic_amplitude_marginal']
        values=direct,initial,final,growth
        assert all(abs(float(row[k])-value)<1e-9 for k,value in zip(fields,values))
        contrasts[game]=values
    counts=tuple(sum(x>1e-12 for x in column) for column in zip(*contrasts.values()))
    assert counts==(5,8,8,4)
    # Average the environment contrasts equally. Subtract before rounding.
    _,initial,final,growth=map(mean,zip(*contrasts.values()))
    assert abs(final-initial-growth)<1e-9
    assert tuple(round(x,5) for x in (initial,final,growth))==(.13757,.13902,.00146)
    assert {g for g,(a,_,_,d) in contrasts.items() if a*d<0}=={'Olympics Football'}
    football=contrasts['Olympics Football']
    assert tuple(round(v,5) for v in football)==(.02720,.20106,.18883,-.01222)
    return counts,football,(initial,final,growth)


def paper_table(cells):
    by_game = {}
    for c in cells:
        if float(c['a'])==float(c['q'])==1:
            by_game.setdefault(c['game'],[]).append(c)
    assert len(by_game)==8 and sum(map(len,by_game.values()))==77
    def val(game,key):return mean(float(c[key]) for c in by_game[game])
    assert max(by_game,key=lambda g:val(g,'A'))=='Gobang'
    assert min(by_game,key=lambda g:val(g,'A'))=='Delivery'
    a,b='Delivery','Olympics Integrated'
    assert val(a,'Lh') > val(b,'Lh') and val(a,'A') < 0 < val(b,'A')
    assert [[round(val(game,k),3) for k in ('L0','Lh','A')] for game in (a,b)]==[[.405,.302,-.103],[.170,.252,.082]]
    assert sum(val(g,'A')>0 for g in by_game)==5
    for g in sorted(by_game,key=lambda g:val(g,'turnover')):
        ks=[int(c['k']) for c in by_game[g]]
        k=', '.join(map(str,sorted(set(ks))))
        l0,lh,a,t=[val(g,c) for c in ('L0','Lh','A','turnover')]
        assert abs(lh-l0-a)<1.e-9
        yield (
               f"{g.removeprefix('Olympics ')} & {len(ks)} & {k} & {100*t:.1f}\\% & "+
               f"{l0:.3f} & {lh:.3f} & ${a:+.3f}$".replace('0.','.')+r"\\")
if __name__=='__main__':
    read_claims()
    protocol_examples()
    common_opponent_identity()
    panel_stability()
    historical_rows()
    regenerated=root/'output/replay/cells.csv'
    archived=rows(root/'replay/expected/cells.csv')
    expected=list(paper_table(archived))
    counts,football,effects=aging_contrasts(archived)
    if regenerated.exists():
        fresh=rows(regenerated)
        assert list(paper_table(fresh))==expected
        fresh_counts,fresh_football,fresh_effects=aging_contrasts(fresh)
        assert counts==fresh_counts and all(abs(a-b)<1e-9 for a,b in zip(football,fresh_football))
        assert all(abs(a-b)<1e-9 for a,b in zip(effects,fresh_effects))
        print('Table 4 and Figure 4 contrasts verified on regenerated replay cells.')
    print(f'Table 4, positive A under full amplitude and admission in {counts[0]}/8 environments. '
          f'Figure 4, positive cyclic effect on A in {counts[3]}/8 environments.')
    print('Table S4, mean effects on L0, Lh and A across eight equally weighted environments:',
          *(f'{v:+.5f}' for v in effects))
    print('Olympics Football. A at full amplitude and admission, cyclic effects on L0, Lh and A:',
          *(f'{v:+.5f}' for v in football))
    print('\n'.join(expected))
