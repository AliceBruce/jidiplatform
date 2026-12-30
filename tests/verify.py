"""Offline checks of the material accompanying Jidi."""
import argparse, csv, os, sys, subprocess
from pathlib import Path
from math import isclose

ROOT=Path(__file__).resolve().parents[1]
def call(name,*args):
    env=os.environ.copy()
    for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
        env[key]='1'
    env.setdefault('MPLCONFIGDIR',str(ROOT/'outputs/font-cache'))
    print('\n===',name,'===',flush=True)
    subprocess.run([sys.executable,'-B',name,*args],cwd=ROOT,env=env,check=True)

def read(name):
    with (ROOT/name).open() as f:return list(csv.DictReader(f))

def crosscheck():
    # Compare the short examples and plotted inputs to the regenerated game rows.
    rows=read('outputs/replay/games.csv')
    cells=read('data/aging/replay.csv')
    chart=read('data/aging/ablation.csv')
    mapping={'cyclic_amplitude_marginal':'growth_cyclic','arrival_retention_marginal':'growth_arrivals',
             'interaction':'growth_interaction','baseline_loss_cyclic_amplitude_marginal':'baseline_cyclic',
             'end_loss_cyclic_amplitude_marginal':'endpoint_cyclic','turnover_q_half':'turnover_half',
             'turnover_q_full':'turnover_full','arrival_effect_at_half_amplitude':'admission_half_amplitude',
             'arrival_effect_at_full_amplitude':'admission_full_amplitude'}
    main={r['game']:r for r in rows if r['plan']=='1' and r['sample']=='all' and r['decomposition']=='full_history'}
    assert len(main)==len(chart)==8
    for s in chart:
        game=next(g for g in main if g.removeprefix('Olympics ')==s['game'])
        r=main[game]
        for col,field in mapping.items():
            assert isclose(float(s[col]),float(r[field]),abs_tol=1.e-9), (game,col)
        direct,=[v for v in cells if v['game']==game and float(v['amplitude'])==float(v['admission'])==1.]
        assert int(direct['windows'])==int(s['windows'])==int(r['windows'])
        assert abs(float(direct['initial_loss'])-float(r['L0']))<1.e-9
        assert abs(float(direct['final_loss'])-float(r['Lh']))<1.e-9
    print('All direct replay means and plotted ablation effects agree.')
if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--no-figures',action='store_true',help='Skip all plot exports')
    args=arg.parse_args()
    if not __debug__: raise RuntimeError('Run without Python optimization so that assertions stay enabled.')
    (ROOT/'outputs').mkdir(exist_ok=True)
    call('experiments/comparisons.py')
    call('experiments/ranking/reference_deletions.py')
    call('experiments/platform/run.py')
    call('experiments/progress/run.py')
    call('experiments/progress/paired/rebuild.py', *(['--no-figure'] if args.no_figures else []))
    call('experiments/ranking/run.py')
    # Replay also checks the horizon strata and window effects on regenerated cells.
    call('experiments/aging/run.py','--output','outputs/replay')
    call('experiments/aging/matched_durations.py','outputs/replay/cells.csv')
    call('experiments/non_transitivity/run.py','--out','outputs/structure',*(['--no-figure'] if args.no_figures else []))
    call('experiments/non_transitivity/period_check.py')
    call('tests/evidence.py','--fresh')
    call('experiments/ranking/periods/periods.py')
    call('experiments/non_transitivity/outcome_check.py')
    crosscheck()
    call("tests/interpretation.py")
    call("tests/service.py")
    if not args.no_figures:
        for index in (1, 2, 4):
            call(f'figures/figure{index}.py')
    print('All selected checks passed.')
