# Jidi · A living benchmark for continuous MARL evaluation

**AAMAS 2027 Findings** · [Technical appendix](appendix.pdf) · [Study protocol](PROTOCOL.md) · [Analysis guide](analysis/README.md) · [Data terms](DATA-LICENSE.md)

Changing opponents can change a policy's rank even when the policy stays fixed. A falling score can also hide a gain against shared opponents. This repository lets you test these two questions separately with derived data from Jidi.

This release accompanies *Jidi: A Living Benchmark for Continuous Multi-Agent Reinforcement Learning Evaluation* by Ruizhi Zhang, Sa Wu, Qirui Mi, Chen Wang, Shu Lin and Haifeng Zhang. Download the [v1.3.0 source ZIP](https://github.com/AliceBruce/jidiplatform/archive/refs/tags/v1.3.0.zip) to reproduce the paper. The published study uses different subsets of the 109 environments in the [catalog](analysis/structure/data/catalog.csv).

## Version 1.3.0

This release checks how much a pool choice depends on the opponents that define the reference. The [protocol](PROTOCOL.md) shows how to choose a population, set the weights and test the composition of the reference sample. [Table S2](appendix.pdf) now covers all 136 single-reference deletions. Table S9 checks whether the change in pool choice under equal period weights survives removal of each target with the opponent lists held fixed.

See [changes and corrections](CHANGES.md) for the relationship to the earlier analysis. This release uses the same consecutive blocks for Figure 3 and S11. Table S9 tests how the reference is weighted, and S7 matches random exclusions separately under each event calendar rule. Reference [20] identifies version 1.3.0. The [release notes](https://github.com/AliceBruce/jidiplatform/releases/tag/v1.3.0) give its commit ID. The source ZIP contains the release files without earlier Git history.

Read the [figure and table index](analysis/EVIDENCE.md) for input provenance, weighting, exclusions, and the difference between public calculations and restricted service checks. This version uses the recorded result as the common match outcome. A [scoring audit](analysis/structure/outcome_audit.md) explains why cumulative scores are only a diagnostic.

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

The last checks compare results with the numbers in the paper. Look for **PASS Jidi reproduction including five figures.** Find Figures 1, 2, 4 and 5 in `analysis/output/figures/` and Figure 3 in `analysis/output/structure/`, each as PDF and SVG. The runner writes regenerated tables and checks under `analysis/output/`. Other modules print numerical summaries.

| Output relative to that directory | What to inspect |
|---|---|
| `periods/s9.csv`, `periods/coverage.csv` | Compare `rho_pooled` with `rho_equal_period` in the two Integrated rows. The preferred pool switches on the same matches. Coverage includes both unavailable designs. |
| `structure/event_removal.csv` | Compare `position` with `position_end_exclusive` under the two endpoint rules. Only Snake 3v3 changes classification. |
| `structure/snake_replay.csv` | Changes in the full matrix and the target rows used for replay. |
| `elo/across_environments.csv` | All three Elo steps and 36 single omissions. Blank omission means all 12 environments. |
| `replay/games.csv` | Direct aging and paired effects for each replay plan and scope. |

The full run checks the published results against these generated files. To save them, redirect the command's output to a log file.

| Command | What it checks |
|---|---|
| `python reproduce.py --check-files` | SHA-256 digests of release files |
| `python reproduce.py --quick` | Selected comparisons, leave-one-out checks in S2 and S9, paired changes, timing totals and archived replay checks using the standard library |
| `python reproduce.py --no-figures` | All numeric modules, including regeneration of the six replay plans |
| `python reproduce.py` | Full numeric run, five vector figures and independent [paper checks](published_checks.py) |

Each run validates the manifest and uses a fresh temporary workspace. For a new experiment, modify a separate copy and call its module directly using the [analysis guide](analysis/README.md). The release runner checks the original snapshot.

## Check the worked examples

From the repository root, run `python check_examples.py` with the standard library. Both the quick and full runs include this check. The [script](check_examples.py) uses the public ranking matrices and the 19 paired changes.

* **Section 4.** In the controlled Integrated comparison, the two rankings differ on one pair. The older pool ties that pair and the recent pool ranks it against the held-out order.
* **Sections 6–7.** The median change against encountered opponents is +4.59 percentage points. With an illustrative alert at a drop of at least ten points, eight revisions trigger an alert against encountered opponents. Four of these also trigger one on fixed sets.
* **Section 7.** In GRF with three opponents per candidate pool, the recent pool still leads after each of 16 single-opponent deletions. Two of eight target deletions reverse the choice.

## How sensitive is the choice of pool?

From the repository root, use these two standalone commands with Python 3.12. They need only the standard library.

```sh
python analysis/reference_deletions.py
python analysis/periods/periods.py
```

* `analysis/output/ranking/reference_deletions.csv` reports the six controlled comparisons. See `reference_deletion_details.csv` in the same directory for each omission. Positive differences favor the recent pool.
* `analysis/output/periods/integrated_target_deletions.csv` checks the two period weighting schemes on the 20 targets in the historical comparison. These targets differ from those in the controlled comparison.

## What can I reproduce?

| Question | Inputs and calculation | Paper |
|---|---|---|
| Which opponents were available and how quickly did the service respond? | [Weekly counts](analysis/weeks/README.md), [recency snapshots](analysis/data/recency.csv) and [timing counts](analysis/data/timing_summary.csv). Recalculate pooled totals and plot the archived time series. | Fig. 2, S1, S8 |
| How much does changing opponents alter fixed targets' rankings? | [Six controlled designs](analysis/ranking/README.md). Recompute rank agreement, strict reversals, target and candidate deletions, [reference deletions](analysis/reference_deletions.py), bootstrap intervals, Elo and crossed scoring rules. Recompute [period rankings](analysis/periods/README.md) at two coverage thresholds. | F1–F2, Tables 2–3, S2, S9–S10 |
| What does the cyclic share measure? | [13 payoff matrices](analysis/structure/README.md). Recompute Hodge shares, sampling sensitivity, event exclusions and the relation to [two-block Elo agreement](analysis/elo/README.md) from paired net updates. | Fig. 3, S7, S11 |
| Did a frozen pool lose agreement after selection? | [Eight-environment replay](analysis/replay/README.md). Rerun 77 overlapping windows under four paired conditions using stored draws, test equal durations, end-date restrictions and repeated populations. | F3, Table 4, Fig. 4, S3–S4 |
| Did a policy revision help against the same opponents? | [19 paired revisions](analysis/panels/paired/README.md). Check direction counts and paired changes from rounded differences, reproduce three-opponent resampling from centered values and compare [eligibility rules](analysis/panels/README.md) using grouped summaries. | F4, Fig. 5, S5–S6 |

**Reading the results.** Figure 1 illustrates the protocol using two examples. Table 2 compares each candidate pool against a separate reference. In the six designs the newer pool leads twice under mean scoring. Table 4 measures change since selection. Figure 4 varies cyclic amplitude and admission in the same populations. The average initial gap grows in all eight environments when the full cyclic component is restored. Its subsequent increase is larger in four. In Figure 5, the shared-opponent estimate is higher in 15 of 19 pairs, while the two estimates agree in direction for 16. Overlapping windows and shared opponents preclude treating all rows as independent observations.

## Scope and reuse

The release starts with selected cohorts, payoff matrices, draw plans, rounded changes and aggregated service records. It excludes account and submission identifiers, credentials, individual game logs and historical match schedules. Rebuilding the candidate population, individual delays and complete per-user matchup lists requires restricted records. Figure 3 and S11 use the same rebuilt comparison. The K=32 ranks come from paired Elo changes. The release does not contain the individual match schedule. No claim of access to 11 million raw records is implied. These limits apply to this release tree. Earlier commits precede this release and fall outside its licensing and data scope.

Random inputs and numeric tolerances are documented by module. For the paper's typography set `LIBERTINE_DIR` to a directory with `LinLibertine_R.otf` and `LinLibertine_RB.otf`. The Matplotlib fallback is STIXGeneral. Fonts and PDF metadata can vary across systems. Checks use numerical agreement and valid figure exports.

Please cite the paper and the version of the companion you used. For an untagged revision, record the commit ID. See [citation metadata](CITATION.cff), [MIT code license](LICENSE), [CC BY 4.0 data attribution and exclusions](DATA-LICENSE.md) and [research tool disclosure](analysis/AI-METHODS.md).
