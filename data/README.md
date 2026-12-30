# Jidi data dictionary

Choose a question below to find the inputs for each study. The [evidence index](../docs/data-sources.md) ties figures and tables to checks. The [protocol](../docs/protocol.md) explains how to change one evaluation choice at a time.

| Research question | Data | Study population | Paper |
|---|---|---|---|
| How did the submission pool change? | [Platform](platform/) | 23 snapshots, 282 complete weeks and 15 service strata | Section 3, Figure 2, S1 |
| Which pool better represents a population? | [Ranking](ranking/) | Six controlled designs and a separate historical sample in three environments | Section 4, Tables 2–3, S2, S9–S10 |
| How does non-transitivity relate to ranking agreement? | [Non-transitivity](non_transitivity/) | 13 payoff matrices and 12 environments with consecutive Elo blocks | Section 5, Figure 3, S7–S8, S11 |
| Does disagreement grow after selection? | [Aging](aging/) | Eight environments, 33 baselines and 77 overlapping windows | Section 5, Table 4, Figure 4, S3–S4 |
| Did a policy revision improve on the same opponents? | [Progress](progress/) | 19 within-user pairs under the main rule and 36 under the relaxed rule | Section 6, Figure 5, S5–S6 |

## Reading the files

- CSV files have headers. JSON preserves nested lists and matrices. Load numeric NPZ arrays with `numpy.load(path, allow_pickle=False)`.
- Match scores use 1 for a win, 0.5 for a draw and 0 for a loss. Columns ending in `_pp` measure percentage points. A positive change means that the later version scored higher.
- The [catalog](non_transitivity/catalog.csv) identifies 109 environments. Its `analyses` flags mark inclusion in individual studies. Blank Elo fields indicate unavailable comparisons. Policy and opponent positions are local to their matrices. Avoid joins by row number across studies.
- The archive starts with selected cohorts and derived observations. It omits user identifiers, raw match schedules and service credentials. [Data reuse terms](../DATA-LICENSE.md) cover the authors’ contributions.

## Platform

The [weekly study](../experiments/platform/README.md) uses `weeks.csv`. Each row contains a week index, the number of days covered by events and the submission count. Zero-submission weeks are included.

In [recency.csv](platform/recency.csv), `pool_size` counts the latest version per account and environment at each snapshot. The three `fresh_*` columns give fractions submitted within the corresponding intervals. These counts describe available submissions. They do not measure actual match frequencies.

[timing_summary.csv](platform/timing_summary.csv) supplies one row per audited environment. Use `passed_hour / passed` for feedback within one hour among submissions that passed testing. Sum counts across rows before calculating the pooled rate. The `passed_hour_by_end` column uses the corresponding match end time.

## Ranking

- [ranking.json](ranking/ranking.json) gives `old`, `recent` and `reference` scores for each [controlled design](../experiments/ranking/README.md). Rows align across the three matrices within a design. Columns denote opponents. To distinguish the two GRF designs, use both the environment name and the candidate pool size.
- `date_centers.csv` gives the two middle relative submission days per pool. Average them to obtain the median. `football_extra.json` supplies three extra candidate columns for each of eight Football targets. `draws.npz` stores target bootstrap multiplicities and randomized Elo update orders.
- `framework.json` stores ranks and opponent counts for the examples in Figure 1. `snake_outcomes.csv` gives wins, draws and losses in each pool for the separate introductory example.
- [periods.json](ranking/periods/periods.json) supplies coverage masks, period sizes and centered score contrasts for [Table S9](../experiments/ranking/periods/README.md). The contrasts preserve the ranking comparisons. Coverage rows and score rows were independently permuted.

## Non-transitivity

The number in each `game_*.npz` filename is a catalog index. Scores, match counts and calendar masks share matrix positions. [metadata.csv](non_transitivity/metadata.csv) lists the retained environments. The [matrix guide](../experiments/non_transitivity/README.md) defines the arrays, coverage ratio, cyclic share and event comparisons.

- `activity.csv` summarizes selected and other users with recorded matches in Snake 3v3 and Integrated. `coverage_audit.csv` reports the check against restricted match records. `expected.csv` contains archived estimates for comparison with recalculated values.
- `alternative_*.npz` and `outcome_audit.csv` document the [alternative outcome extraction](../docs/outcomes.md) in Snake 3v3 and Reversi.
- [elo/updates.csv](non_transitivity/elo/updates.csv) contains paired rating changes for 1,090 shared versions at three Elo update rates, giving 3,270 rows. Rows can be paired across blocks within a rate. Ordering differs across rates. `rank_pairs.csv` and `block_expected.csv` support [separate rank checks](../experiments/non_transitivity/elo/README.md).

## Aging

[games.json](aging/games.json) contains a complete payoff matrix per environment, baseline populations and ordered arrivals for each window. [The replay](../experiments/aging/README.md) uses `draws.npz` for six plans of 500 draws per baseline. These draws specify frozen pools, reference priorities and admission coins.

[replay.csv](aging/replay.csv) gives mean initial and final disagreement and turnover for four conditions per environment. [ablation.csv](aging/ablation.csv) summarizes the contrasts between conditions. The full run regenerates the window-level results and checks these summaries. Archived window rows are in [tests/expected/aging](../tests/expected/aging/).

## Progress

Each row of [paired/changes.csv](progress/paired/changes.csv) gives the change against encountered opponents and against fixed opponents for one revision pair, rounded to 0.01 percentage points. Subtract the encountered change from the fixed change to get the paired gap. The two measurements share the same user and versions.

- `paired/sizes.csv` counts revisions by number of registered opponents. `paired/centered.json` contains deviations from each user's fixed-set mean for [resampling](../experiments/progress/paired/README.md). Its lists are ordered independently of `paired/changes.csv`.
- `sets.csv`, `eligibility.csv`, `competitive.csv`, `revision_totals.csv`, `reference_totals.csv`, `directions.csv` and `signs.csv` support the [sample and direction checks](../experiments/progress/README.md).
- `panel_means.csv` contains 10,000 sorted resampling means. `deletions.csv` and `omission_totals.csv` describe user and environment omissions. `panel_comparison.csv` and `panel_transitions.csv` summarize changes when the fixed sets expand.
- `recount.csv` covers 5,297 version–opponent pairings. `task_check.csv` summarizes the alternative outcome comparison for the main sample. Individual changes under expanded opponent sets require restricted histories.
