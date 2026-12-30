# Jidi · Analysis package

This package accompanies *Jidi: Technical Appendix and Replication Guide* and the paper *Jidi: A Living Benchmark for Continuous Multi-Agent Reinforcement Learning Evaluation*. Read the [technical appendix](../appendix.pdf) and the [repository guide](../README.md) for the scope of the release.

## Three decisions in Table 1

The evolving ranking pool serves current rankings. Fixed reference opponents are shared opponent versions held constant within one user's comparison. The code and data retain the term `panel` for this set to preserve reproducibility.

New submissions expand the set of eligible opponents. To decide whether to change the ranking pool, hold target policies fixed and compare the candidate rankings against a specified reference. To check for aging, follow the same frozen pool and targets as the reference changes. To assess a revision, hold shared opponent versions fixed within a user. The examples below reconstruct these comparisons from historical data.

## Start here

Run commands from this directory. Files are local and no service login is needed. A quick check requires Python 3.9 or newer and the standard library.

```sh
python3 run.py
python3 reference_deletions.py
python3 periods/periods.py
python3 panels/run.py
python3 panels/paired/rebuild.py --no-figure
python3 reading_checks.py
python3 replay/duration.py
```

The extended checks use Python 3.12, NumPy and SciPy. Include Matplotlib and fontTools for vector plots. The tested versions are in [requirements.txt](requirements.txt). Once these packages are installed, one command runs the analysis and figure exports offline.

```sh
python3 verify.py
```

The final line should read `All selected checks passed.` Use `python3 verify.py --no-figures` to skip plotting. Leave assertions enabled. Generated outputs go in `output/`. On systems with Linux Libertine O installed outside the Tectonic cache, set `LIBERTINE_DIR` to the directory containing LinLibertine_R.otf and LinLibertine_RB.otf. STIXGeneral is the fallback.

## Comparisons to reproduce

Run `python3 reading_checks.py` to check the examples below with the standard library. The full command `python3 verify.py` also checks the structure and Elo samples, then reruns the replay comparisons on regenerated cells.

**Which pool better matches the reference?** Under mean scoring, the newer pool led in Snake 3v3 and in GRF 11v11 with three opponents per pool. The older pool led in the other four designs (Table 2). Both GRF designs share targets. The [structure checks](structure/README.md) match Reversi and Olympics Football to the complete matrices that supply their cyclic shares in Table S7. The first four designs use separately selected samples.

**How sensitive is the choice to the reference?** The [period comparison](periods/README.md) changes reference weights on a fixed list of Integrated opponents. The older pool leads when each opponent receives equal weight. The recent pool leads when each period receives equal weight. This switch persists under all 20 single-target omissions. In separate designs with a held-out reference, [Table S2](ranking/README.md#held-out-reference-deletions) varies its membership one opponent at a time. The older pool retains the lead in all ten Integrated checks. In Reversi, nine of 25 omissions give the recent pool the lead.

**When did disagreement arise?** Table 4 measures the change from baseline with empirical payoffs and full admission. Figure 4 measures how that change responds to restoring the full cyclic component, averaging over both admission settings. In the main replay the first quantity was positive in five environments and the second in four. Giving each environment equal weight, restoring the cyclic component increased initial and final disagreement by 0.13757 and 0.13902 on average (Table S4). Subtraction before rounding gives a mean effect of +0.00146 on the change over time. [Olympics Football](replay/README.md) shows how a greater increase in the initial gap than in the final gap can produce this difference.

**How much do the estimates differ when they agree on direction?** For the 16 revisions where the two changes in Figure 5 had the same sign, the median absolute difference was about 11 percentage points. The [calculation using rounded changes](panels/paired/README.md) describes this subset of the 19 registered pairs. Including all shared opponents expands 11 panels and raises direction agreement to 18 of 19. Two of the three sign changes under the registered rule ended close to zero (+1.03 and −0.12 percentage points on the panel).

**Why compare revisions on shared opponents?** The script checks Eq. (5) on the eight complete [replay matrices](replay/inputs/games.json). The complete matrices retain one version per user. The script places two hypothetical revisions in a separate additive matrix with zero cyclic component, using exact fractions. The later policy gains five percentage points on every common pool but loses five when the two versions face different pools of equal size. These constructed scores illustrate the algebra. They do not estimate opponent strength for the users in Figure 5.

**Which results persist?** The [grouped panel transitions](panels/panel_transitions.csv) and [gap sign counts](panels/sets.csv) distinguish a positive change in score from a more favorable estimate of that change. The same 15 users fare better with either fixed panel definition. Both definitions give 11 gains, although two users switch direction. In the [archived omission summaries](panels/deletions.csv), the mean paired gap stays positive after omitting any one environment. The fixed-panel mean change stays positive in five of six omissions.

**What do the Elo summaries measure?** Figure 3 uses the K=32 column of S11. We compare rankings of shared versions in consecutive 2,500-task blocks. The inputs are anonymous changes in Elo per block. See the [block analysis](elo/README.md).

## What each module can check

| Evidence | Inputs and outputs |
|---|---|
| [Examples and direct change](reading_checks.py) | The Snake ranks, panel coverage in Figure 1, 23 snapshots for Figure 2, all of Table 4 including the Delivery and Integrated example, and the aggregate check using all shared opponents |
| [Weekly counts](weeks/README.md) | Complete calendar weeks for the submission comparison in Appendix Section 1.2, with coverage and yearly sensitivity checks |
| [Quick checks](main-comparisons.md) | Direct and reference agreement for the six designs in Table 2, strict reversals and ties (S2), small-pool deletions (Table 3), environment-level replay contrasts and the 19-user aggregate signed-rank test |
| [Ranking](ranking/README.md) | Target bootstrap ranges (Table 2), held-out reference deletions (S2), Elo and crossed scoring rules (S10), Snake subsets and the two higher-cyclic-share cases |
| [Structure](structure/README.md) | The 109-entry catalog, 13 matrices, event exclusions, match-depth checks, a [scoring audit](structure/outcome_audit.md) and the [two-block comparison](elo/README.md) for Figure 3 and S7, S8 and S11. |
| [Replay](replay/README.md) | Tables S3–S4, four paired conditions in 77 windows, eight environments, six draw plans, the window-end restriction, 36 distinct populations and the two examples by duration |
| [Panels](panels/README.md) | Tables S5–S6, the earlier and later reference differences, the six [direction counts](panels/directions.csv) for Figure 5, [expansion to all shared opponents](panels/panel_comparison.csv), the restriction to competitive catalog entries, aggregate signed-rank calculations and limits from 10,000 joint panel draws |
| [Figures](figures.py) | The workflow, recency curves and ablation contrasts in Figures 1, 2 and 4. The structure module draws Figure 3. [Figure 5](panels/paired/README.md) uses rounded changes and can be regenerated without the original scores |

The [period study](periods/README.md) supplies the coverage masks and centered means for Table S9. Run `python3 periods/periods.py` for both thresholds, three reference definitions, ties and reversals. Its three CSV files in `output/periods/` also cover single-target omissions with fixed Integrated opponent lists. See the [evidence index](EVIDENCE.md) for the inputs to all five figures and 15 tables.

The [workflow inputs](data/framework.json) store pool counts and ranks for the two examples in Figure 1. The three illustrated targets come from the same Snake comparison as the largest rank gain and exclude the policy that moved from 13th to 7th. The lower row uses a separate revision study. The ten shared opponents cover 10 of 12 earlier and 10 of 25 later opponent versions. A registered anchor must predate the earlier submission. The broader comparison using all shared opponents permits later arrivals.

For the same 19 pairs, `python3 panels/run.py` reconciles [grouped transitions](panels/panel_transitions.csv) with the registered directions and [pooled summaries](panels/sets.csv). This recovers the number of panel gains among the nine encountered declines under each panel rule. The split between smaller and larger losses uses the archived count of paired gaps that changed sign. Auditing the underlying changes or recovering individual histories requires restricted data.

Each snapshot in [recency.csv](data/recency.csv) retains the latest version per account and environment, irrespective of how often that version played.

## Interpretation and access

The service history is observational. Ranking checks start from selected matrices. Temporal runs start from recorded eligible windows and aggregated scores. They do not simulate matches or recover the live information set. Run [service_checks.py](service_checks.py) to verify the one-hour totals in Table S1 from the [15 environment summaries](data/timing_summary.csv), and to recalculate the aggregate sensitivity check in appendix Section 8. The timing counts use the first successful score update and, in the passed_hour_by_end column, the corresponding match end. Recomputing individual delays, reconstructing the original matchups and auditing individual results require restricted service records. S11 starts with block-level Elo changes and checks the resulting ranks. Individual task outcomes are excluded. Figure 5 can now be drawn from [rounded changes](panels/paired/changes.csv), and the three-anchor sensitivity check repeated with centered values. The first and last submission in each registered pair were verified using the restricted database. The panel summaries cannot identify the original set of potential contributors or recreate the selection of version pairs.

The package omits account, submission and task identifiers, per-match timestamps and raw service logs. Reordered rows, study-specific array coordinates and relative arrival stages support the calculations. Aggregate matchup patterns can still be distinctive. The modules do not provide a cross-study identity map.

[AI assistance and design decisions](AI-METHODS.md) summarize the study decisions and checks.
