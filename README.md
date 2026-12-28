# Jidi · A living benchmark for continuous MARL evaluation

**AAMAS 2027 Findings** · [Technical appendix](appendix.pdf) · [Study protocol](PROTOCOL.md) · [Analysis guide](analysis/README.md) · [Data terms](DATA-LICENSE.md)

Changing opponents can change a policy's rank even when the policy stays fixed. A falling score can also hide a gain against shared opponents. This repository lets you test these two questions separately with derived data from Jidi.

This release accompanies *Jidi: A Living Benchmark for Continuous Multi-Agent Reinforcement Learning Evaluation* by Ruizhi Zhang, Sa Wu, Qirui Mi, Chen Wang, Shu Lin and Haifeng Zhang. Use the snapshot for the cited commit or download its source ZIP. The published study uses different subsets of the 109 environments in the [catalog](analysis/structure/data/catalog.csv).

## Run from the repository root

With Python 3.12 installed, unzip the snapshot, open its directory and run:

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install --only-binary=:all: -r requirements.txt
python -m pip check
python reproduce.py
```

On Windows, create the environment with `py -3.12 -m venv .venv` and use `.venv\Scripts\python.exe` in place of `python` without the activation step. Installing dependencies requires network access or a wheel cache. The full analysis then runs offline on CPU. It requires neither a Jidi account nor a database connection.

The last checks compare results with the numbers in the paper. Look for **PASS Jidi reproduction including five figures.** Find Figures 1, 2, 4 and 5 in `analysis/output/figures/` and Figure 3 in `analysis/output/structure/`, each as PDF and SVG. Regenerated tables are in `analysis/output/replay/` and `analysis/output/structure/`. The remaining checks print numerical summaries. To save them, redirect the command's output to a log file.

| Command | What it checks |
|---|---|
| `python reproduce.py --check-files` | SHA-256 digests of release files |
| `python reproduce.py --quick` | Selected comparisons, paired changes, timing totals and archived replay checks using the standard library |
| `python reproduce.py --no-figures` | All numeric modules, including regeneration of the six replay plans |
| `python reproduce.py` | Full numeric run, five vector figures and independent [paper checks](published_checks.py) |

Each run validates the manifest and uses a fresh temporary workspace. For a new experiment, modify a separate copy and call its module directly using the [analysis guide](analysis/README.md). The release runner checks the original snapshot.

## What can I reproduce?

| Question | Inputs and calculation | Paper |
|---|---|---|
| Which opponents were available and how quickly did the service respond? | [Weekly counts](analysis/weeks/README.md), [recency snapshots](analysis/data/recency.csv) and [timing counts](analysis/data/timing_summary.csv). Recalculate pooled totals and plot the archived time series. | Fig. 2, S1, S8 |
| How much does changing opponents alter fixed targets' rankings? | [Six controlled designs](analysis/ranking/README.md). Recompute rank agreement, strict reversals, deletions, bootstrap intervals, Elo and crossed scoring rules. [Historical cohorts](analysis/data/periods.csv) are summaries. | F1–F2, Tables 2–3, S2, S9–S10 |
| What does the cyclic share measure? | [13 payoff matrices](analysis/structure/README.md). Recompute Hodge shares, sampling sensitivity, event exclusions and the relation to 12 archived Elo correlations. The separate two-block check starts from rank pairs. | Fig. 3, S7, S11 |
| Did a frozen pool lose agreement after selection? | [Eight-environment replay](analysis/replay/README.md). Rerun 77 overlapping windows under four paired conditions using stored draws, test equal durations, end-date restrictions and repeated populations. | F3, Table 4, Fig. 4, S3–S4 |
| Did a policy revision help against the same opponents? | [19 paired revisions](analysis/panels/paired/README.md). Check direction counts and paired changes from rounded differences, reproduce three-opponent resampling from centered values and compare [eligibility rules](analysis/panels/README.md) using grouped summaries. | F4, Fig. 5, S5–S6 |

**Reading the results.** Figure 1 illustrates the protocol using two examples. Table 2 compares each candidate pool against a separate reference. In the six designs the newer pool leads twice under mean scoring. Table 4 measures change since selection. Figure 4 varies cyclic amplitude and admission in the same populations. The average initial gap grows in all eight environments when the full cyclic component is restored. Its subsequent increase is larger in four. In Figure 5, the shared-opponent estimate is higher in 15 of 19 pairs, while the two estimates agree in direction for 16. Overlapping windows and shared opponents preclude treating all rows as independent observations.

## Scope and reuse

The release starts with selected cohorts, payoff matrices, draw plans, rounded changes and aggregated service records. It excludes account and submission identifiers, credentials, individual game logs and historical match schedules. The original cohort selection, individual service delays, expanded per-user opponent lists and original Elo update order cannot be recovered here. Figure 3 reuses archived Elo estimates. S11 is a separate check. No claim of access to 11 million raw records is implied. These limits apply to this release tree. Earlier commits precede this release and fall outside its licensing and data scope.

Random inputs and numeric tolerances are documented by module. For the paper's typography set `LIBERTINE_DIR` to a directory with `LinLibertine_R.otf` and `LinLibertine_RB.otf`. The Matplotlib fallback is STIXGeneral. Fonts and PDF metadata can vary across systems. Checks use numerical agreement and valid figure exports.

Please cite the paper and the exact commit you used. See [citation metadata](CITATION.cff), [MIT code license](LICENSE), [CC BY 4.0 data attribution and exclusions](DATA-LICENSE.md) and [research tool disclosure](analysis/AI-METHODS.md).
