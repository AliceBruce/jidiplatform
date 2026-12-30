"""Aggregate checks from pooled sums, rank sums and sorted replicate means."""
from pathlib import Path
import csv

DATA = Path(__file__).resolve().parents[2] / 'data/progress'

def rows(name):
    with (DATA/name).open() as f:
        return list(csv.DictReader(f))
def exact(n,small):
    counts=[1]+[0]*small
    for r in range(1,n+1):
        for t in range(small,r-1,-1):
            counts[t]+=counts[t-r]
    return 2*sum(counts)/2**n
def check_directions(main_set):
    """Recover the two conditional breakdowns and cross-check two existing aggregates."""
    table = rows('directions.csv')
    values = {(r['encountered'], r['fixed'], r['gap_sign']): int(r['users']) for r in table}
    assert len(values) == len(table) == 6 and all(n > 0 for n in values.values())
    def count(enc=None, fixed=None, gap=None):
        return sum(n for (e, f, g), n in values.items()
                   if (enc is None or e == enc) and (fixed is None or f == fixed)
                   and (gap is None or g == gap))
    assert count() == int(main_set['users']) == 19
    assert count(gap='positive') == int(main_set['higher_fixed']) == 15
    assert count(fixed='up') == int(main_set['fixed_gains']) == 11
    assert count(enc='up') == int(main_set['observed_gains']) == 10
    with (DATA/'revision_totals.csv').open() as src:
        summaries = {r['direction']: r for r in csv.DictReader(src)}
    for direction, gap in [('fixed_higher','positive'), ('encountered_higher','negative')]:
        row = summaries[direction]
        assert count(gap=gap) == int(row['users'])
        assert count(None,'up',gap) == int(row['fixed_gains'])
        assert count('up',None,gap) == int(row['encountered_gains'])
        assert count('down','up',gap) == int(row['fixed_up_encountered_down'])
        assert count('up','down',gap) == int(row['fixed_down_encountered_up'])
    down = (count('down','up'),count('down','down','positive'),count('down','down','negative'))
    up = (count('up','up','positive'),count('up','up','negative'),count('up','down'))
    assert down == (2,5,2) and sum(down) == count('down') == 9
    assert up == (8,1,1) and sum(up) == count('up') == 10
    same = count('up','up') + count('down','down')
    switches = count('down','up') + count('up','down')
    assert same == 16 and switches == 3 and same + switches == count()
    print(f"Figure 5. Same direction for {same} of {count()} revisions, different for {switches}.")
    print(f"Encountered decline (n={sum(down)}): {down[0]} gains, {down[1]} smaller losses, "
          f"{down[2]} larger losses on fixed panels.")
    print(f"Encountered gain (n={sum(up)}): {up[0]} larger gains, {up[1]} smaller gain, "
          f"{up[2]} loss on fixed panels.")
    return values


def check_panel_comparison(main_set, directions):
    """Reconcile grouped direction changes with the two panel summaries."""
    table = rows('panel_transitions.csv')
    fields = ('encountered', 'registered', 'all_shared')
    cells = {tuple(r[k] for k in fields): int(r['users']) for r in table}
    assert len(cells) == len(table) and all(v > 0 for v in cells.values())
    assert all(set(key) <= {'down', 'up'} for key in cells)
    n = sum(cells.values())
    assert n == int(main_set['users']) == 19
    for e in ('down', 'up'):
        for f in ('down', 'up'):
            old = sum(v for (a, b, _), v in directions.items() if (a, b) == (e, f))
            assert old == sum(v for (a, b, _), v in cells.items() if (a, b) == (e, f))

    switches = {key: v for key, v in cells.items() if key[1] != key[2]}
    assert switches == {('down', 'up', 'down'): 1, ('up', 'down', 'up'): 1}
    # This archived count lets us carry gap signs across panels, also within
    # the nine declines. A switch in panel direction need not switch the gap.
    assert int(main_set['gap_sign_switches']) == 0
    positive = sum(v for (_, _, g), v in directions.items() if g == 'positive')
    positive_in_declines = sum(v for (e, _, g), v in directions.items()
                               if e == 'down' and g == 'positive')
    declines = sum(v for (e, _, _), v in cells.items() if e == 'down')
    assert declines == 9 and positive == 15 and positive_in_declines == 7
    summaries = rows('panel_comparison.csv')
    by_panel = {r['panel']: r for r in summaries}
    assert len(summaries) == 2 and set(by_panel) == {'registered', 'all_shared'}
    encountered = float(main_set['observed_total_pp']) / n
    for panel, total in [('registered', 'fixed_total_pp'), ('all_shared', 'shared_total_pp')]:
        i = fields.index(panel)
        gains = sum(v for key, v in cells.items() if key[i] == 'up')
        same = sum(v for key, v in cells.items() if key[i] == key[0])
        reversed_down = sum(v for key, v in cells.items() if key[0] == 'down' and key[i] == 'up')
        # A decline that becomes a gain always has a positive paired gap.
        split = (reversed_down, positive_in_declines - reversed_down, declines - positive_in_declines)
        summary = by_panel[panel]
        counts = ('n_users', 'decline_n', 'became_gain', 'smaller_loss', 'larger_loss',
                  'sign_agrees_all', 'positive_gap_all', 'fixed_gains_all')
        assert tuple(int(summary[k]) for k in counts) == (n, declines, *split, same, positive, gains)
        fixed = float(main_set[total]) / n
        assert round(fixed, 5) == float(summary['mean_fixed_change_pp'])
        assert round(encountered, 5) == float(summary['mean_encountered_change_pp'])
        print(f"{panel}: {declines} declines -> gains / smaller / larger losses {split}. "
              f"Same direction {same}/{n}, gains {gains}/{n}, positive gaps {positive}/{n}. "
              f"Panel {fixed:+.2f}, encountered {encountered:+.2f}, mean gap {fixed-encountered:+.2f} pp.")
    print("Panel switches: one gain to loss among the nine encountered declines, "
          "one loss to gain among the ten encountered gains. No paired gap changed sign.")


def main():
    sets={r["set"]:r for r in rows("sets.csv")}
    directions = check_directions(sets['main'])
    check_panel_comparison(sets['main'], directions)
    totals,=rows('reference_totals.csv')
    assert int(totals['users']) == int(sets['main']['users']) == 19
    e,l = [float(totals[k+'_difference_total_pp']) for k in ('earlier','later')]
    assert abs(l-e - (float(sets['main']['fixed_total_pp'])-float(sets['main']['observed_total_pp']))) < .00011
    assert [round(x/19,2) for x in (e,l,l-e)] == [2.04,16.13,14.09]
    print(f"Fixed minus encountered: earlier {e/19:+.2f}, later {l/19:+.2f}, gap {(l-e)/19:+.2f} pp.")
    results={}
    for key,r in sets.items():
        n=int(r["users"])
        f,o,c=[float(r[field+"_total_pp"])/n for field in ("fixed","observed","shared")]
        print(f"{key:12} n={n}  fixed={f:+.4f}  encountered={o:+.4f}  gap={f-o:+.4f}  all-shared={c:+.4f}")
        results[key]=[round(z,2) for z in [f,o,f-o]]
    assert results=={"main":[9.08,-5.01,14.09],"relaxed":[11.77,-1.65,13.42],"additional":[14.77,2.11,12.67]}
    for field in ('users','panel_memberships','shared_memberships','higher_fixed','fixed_gains','observed_gains'):
        assert int(sets['relaxed'][field])==int(sets['main'][field])+int(sets['additional'][field])
    restriction, = rows("competitive.csv")
    n, games, positive = (int(restriction[k]) for k in ('users', 'games', 'positive_gaps'))
    assert (restriction['category'], n, games, positive) == ('CP', 35, 10, 29)
    assert n == int(sets['relaxed']['users']) - 1
    total = float(restriction['rounded_gap_total_pp'])
    # A sum rounded to tenths suffices to report the mean to two decimal places.
    assert round((total - .05)/n, 2) == round((total + .05)/n, 2) == 13.85
    print(f"Three anchors, CP only: {positive}/{n} positive gaps in {games} games, "
          f"mean gap {total/n:+.2f} pp (rounded aggregate)")
    # Four comparisons, with 60- and 90-day results identical at each minimum.
    raw={k:exact(int(sets[k]['users']),int(sets[k]['smaller_rank_sum'])) for k in ('main','relaxed')}
    high=0
    for i,k in enumerate(sorted(['main','relaxed']*2,key=lambda key:raw[key])):
        high=max(high,(4-i)*raw[k])
        if i%2==0:print(f"{k:12} signed-rank p={raw[k]:.8f}   Holm p={min(1,high):.8f}")
    means=sorted(float(row['mean_pp']) for row in rows('panel_means.csv'))
    assert len(means)==10000
    low,high=[means[round(q*(len(means)-1))] for q in (.025,.975)]
    assert round(low,2)==5.92 and round(high,2)==12.19
    print(f"Central 95% of 10,000 three-anchor means [{low:+.2f}, {high:+.2f}] pp")
    for r in rows("deletions.csv"):
        if r["measure"]=="gap":
            assert float(r["min_mean_pp"])>0 and r["cases"]==r["positive_means"]
            print(f"Omitting one {r['unit']}: {r['positive_means']}/{r['cases']} positive gaps, "
                  f"range [{float(r['min_mean_pp']):+.2f}, {float(r['max_mean_pp']):+.2f}] pp")
if __name__=="__main__":
    main()
