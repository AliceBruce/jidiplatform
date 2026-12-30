"""Recalculate pooled summaries from the public, aggregate service checks."""
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def rows(path):
    with (ROOT/path).open(encoding='utf-8',newline='') as stream:
        return list(csv.DictReader(stream))

def service():
    s=rows('data/platform/timing_summary.csv')
    assert len(s)==len({r['catalog'] for r in s})==15
    for r in s:
        assert 0<=int(r['passed_hour'])<=int(r['passed'])<=int(r['regular'])
        assert int(r['passed_hour'])<=int(r['any_hour'])<=int(r['regular'])
        assert 0<=int(r['passed_hour_by_end'])<=int(r['passed'])
    n,passed,first,all_first,end=[sum(int(r[k]) for r in s) for k in
        ('regular','passed','passed_hour','any_hour','passed_hour_by_end')]
    assert (n,passed,first,all_first,end)==(16696,10982,9644,9851,9641)
    assert round(100*first/passed,1)==round(100*end/passed,1)==87.8
    print('Table S1. Within 1 h, all:',all_first,'/',n,'passed:',first,'/',passed,'by end time:',end,'/',passed)

def activity():
    """Check the archived group summaries cited in Appendix Sections 2 and 6."""
    obs = rows("data/non_transitivity/activity.csv")
    observed = {(r["game"], r["group"]): (int(r["users"]), int(r["median_tasks"]))
                for r in obs}
    assert len(obs) == 4 and observed == {
        ("Snake 3v3", "retained"): (121, 13489), ("Snake 3v3", "other"): (96, 2153),
        ("Integrated", "retained"): (38, 2844), ("Integrated", "other"): (49, 415),
    }
    print("PASS Archived activity counts and medians for Snake 3v3 and Integrated.")


def paired():
    r,=rows('data/progress/task_check.csv')
    n=int(r['users'])
    f,o=[float(r[k])/n for k in ['fixed_sum_pp','encountered_sum_pp']]
    counts=[int(r[k]) for k in ('advantage','observed_declines','gains_from_declines',
            'smaller_declines','larger_declines','direction_agrees')]
    assert n==19 and [round(a,2)for a in [f,o,f-o]]==[9.31,-4.72,14.03]
    assert counts==[15,9,2,5,2,17] and sum(counts[2:5])==counts[1]
    c=rows('data/progress/recount.csv')
    assert len(c)==3
    for a in c:
        assert int(a['label_count_and_score_matches'])==int(a['pairings'])
        assert int(a['matched_counts_and_scores'])<=int(a['matched_counts'])<=int(a['pairings'])
    tot=[sum(int(a[k]) for a in c) for k in
          ('pairings','matched_counts','matched_counts_and_scores','additional_occurrences')]
    assert tot==[5297,4909,3905,423]
    print('Appendix Section 8. Archived audit reports agreement with outcome labels. Recomputed aggregate totals for',tot[0],'pairings. Mean changes and paired gap (pp):',
          *(f'{a:+.2f}'for a in (f,o,f-o)), 'Declines split:',*counts[2:5])

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without optimization to keep assertions enabled.')
    service()
    activity()
    paired()
