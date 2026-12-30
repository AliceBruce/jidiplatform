# Evidence by figure and table

Use this index to trace a result to its source. The [data dictionary](../data/README.md) describes the file formats and units. The [replication guide](reproduction.md) explains how to run individual checks. The full run verifies the inputs, recalculates results and exports the figures. The paper’s LaTeX tables are typeset separately.

## What each item uses

| Paper | Calculation and check | Starting point or limit |
|---|---|---|
| Figure 1, Table 1 | `figures/figure1.py`, `tests/interpretation.py`, `data/ranking/framework.json` | The schematic and two study examples. Movements and set sizes are checkable. Tracking one version across studies requires restricted version mappings. Table 1 is a protocol. |
| Figure 2, S1 | [Service checks](../tests/service.py), [weekly counts](../experiments/platform/README.md), `figures/figure2.py` | Totals from 15 service strata and 23 dated snapshots. The author audit matched all 69 shares to the latest submission per account and environment. Recreating individual delays, deduplication and delay quantiles requires the private logs. |
| Tables 2–3, S2, S10 | [Mean scores](../experiments/comparisons.py), [reference deletions](../experiments/ranking/README.md#held-out-reference-deletions), [ranking rules](../experiments/ranking/run.py) | Six selected sets of matrices, stored draw orders and the two middle order statistics of dates in each pool. Both pools have the same arbitrary time origin within a design. An odd-size pool repeats the central day. S2 drops one held-out column in each of 136 comparisons while holding both candidates and all targets fixed. |
| Figure 3, S11 | [Block updates](../experiments/non_transitivity/elo/README.md), [structure](../experiments/non_transitivity/README.md) | Net Elo changes rebuild shared-version rankings in two blocks. The 12 points use K=32. The restricted audit reprocessed all 60,000 match outcomes. The public files do not include schedules. |
| Table 4, Figure 4, S3–S4 | [Replay](../experiments/aging/README.md), [checks](../tests/evidence.py) | Eight matrices, arrival order, 33 baselines, 77 overlapping windows and six draw plans. The entire replay runs from these inputs. The primary plan retains 37,087 of 38,500 draws. The selection of policies and windows from raw submissions is upstream. |
| Figure 5, S5–S6 | [Panel summaries](../experiments/progress/README.md), [paired changes](../experiments/progress/paired/README.md) | Figure 5 uses 19 rounded pairs. Group sums, signs by absolute rank and omitted sums recover the main and extended analyses. No link between individual changes and environment keys is required. The registry is the starting population. |
| S7–S8 | [Matrices and catalog](../experiments/non_transitivity/README.md), [outcome audit](outcomes.md) | Recompute cyclic shares, two calendar-specific matched controls, split-sample estimates and Snake replay target contrasts. The public inputs begin after the coverage search and event linkage. S8 is a classification of environments. |
| S9 | [Historical cohort comparison](../experiments/ranking/periods/README.md) | Coverage masks and centered period means give the eligible pools, tied and reversed pairs, and agreement for opponent weights, equal period weights and exclusion of the tested cohort. In Integrated, each of 20 target deletions retains all 19 selected opponents. The service audit starts from submissions. The public calculation begins after selection of one version per account. |

## Worked examples in Sections 4, 6 and 7

Run [`python check_examples.py`](../check_examples.py) from the repository root. The controlled Integrated tie and GRF deletions use `data/ranking/ranking.json`, with eight targets per design. GRF removes one of six candidate or ten held-out opponents, then separately removes one target at a time. The historical Integrated sample in S9 uses a different cohort.

The median and alert comparison use `data/progress/paired/changes.csv`. The illustrative threshold is a change of −10 percentage points or less. The closest released change is 1.99 points from this threshold, so rounding to 0.01 point cannot change a decision. These comparisons measure sensitivity to the scoring population. They do not identify false alarms.

## Which outcome is used?

The primary outcome for a successful task is the recorded result. Score a win as 1, draw as 0.5 and loss as 0. For the matrix, depth and period studies, retain one row per side with complementary standard labels. The number of matches required and the opponents compared depend on the study. For instance, the first four controlled comparisons use ten games per cell, while the complete matrices use all eligible observations. Choosing the same outcome field need not imply identical samples.

`experiments/non_transitivity/outcome_check.py` reproduces the sensitivity to the older cumulative-score extraction, which also had different duplicate and missing-label filters. The combined difference cannot be attributed solely to a change in the scoring rule. In the controlled Snake example, team returns and both fields agreed for all 34,435 valid candidate tasks. For the three GRF and Integrated designs, the two fields agreed on all 8,491 eligible tasks. An audit ordered by database update time then task ID recovered all 376 reported cell means. The original order used end time then task ID. Equal cell means do not establish identical individual task lists.

## Historical estimates

The [correction log](changes.md) compares the reconstructed Figure 3 and S9 with the earlier estimates. It also records the revised GRF comparison and the time span used to qualify reference opponents. The archive does not provide individual identities or historical service access.
