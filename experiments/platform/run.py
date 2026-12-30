"""Check the paper's calendar-week comparison from aggregate weekly counts."""
from csv import DictReader
from datetime import date, timedelta
from pathlib import Path
from statistics import mean, median

DATA = Path(__file__).resolve().parents[2] / 'data/platform'

def main():
    with (DATA/'weeks.csv').open() as stream:
        rows=list(DictReader(stream))
    assert len(rows)==282
    weeks=[]
    first=date(2021,3,1)
    for n,row in enumerate(rows,1):
        assert int(row['week'])==n
        days=int(row['event_days'])
        submissions=int(row['submissions'])
        assert 0<=days<=7 and submissions>=0
        weeks.append(((first+timedelta(weeks=n-1)).year,days,submissions))
    assert first+timedelta(weeks=len(rows),days=-1)==date(2026,7,26)
    assert sum(n for _,_,n in weeks)==34379
    assert sum(n==0 for _,_,n in weeks)==44
    print('Complete calendar weeks: 282, including 44 without submissions. Regular submissions: 34,379.')
    print('Minimum event days | qualifying weeks, submissions, mean | other weeks, submissions, mean | ratio')
    expected={1:(182,31797,100,2582),4:(172,31592,110,2787),7:(164,31112,118,3267)}
    for cut,ref in expected.items():
        event=[n for _,days,n in weeks if days>=cut]
        other=[n for _,days,n in weeks if days<cut]
        assert (len(event),sum(event),len(other),sum(other))==ref
        print(f'{cut} | {len(event)}, {sum(event):,}, {mean(event):.1f} | {len(other)}, {sum(other):,}, {mean(other):.1f} | {mean(event)/mean(other):.2f}')
        if cut==1:
            assert (median(event),median(other))==(72,3)
    print('Descriptive check by year of the Monday. Groups require at least one event day or none.')
    print('Year | weeks with overlap, mean | weeks without overlap, mean')
    for year in sorted({y for y,_,_ in weeks}):
        groups=[[n for y,days,n in weeks if y==year and bool(days)==flag] for flag in [True,False]]
        print(year,'|',' | '.join(f'{len(g)}, {mean(g):.1f}' if g else '0, unavailable' for g in groups))
    print('Calendar composition and service activity vary over time. A pooled contrast does not identify an event effect.')

if __name__=='__main__':
    main()
