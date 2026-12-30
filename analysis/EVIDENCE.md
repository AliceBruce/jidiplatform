# Reproduction boundaries for version 1.3.0

Run `python reproduce.py` at the release root with the pinned dependencies. All paths below start in `analysis/`. The runner creates a temporary working directory and validates the inputs before computing. It checks figure data and the corresponding exports. The paper's LaTeX tables are typeset separately.

## What each item uses

| Paper | Calculation and check | Starting point or limit |
|---|---|---|
| Figure 1, Table 1 | `figures.py`, `reading_checks.py`, `data/framework.json` | The schematic and two study examples. Movements and set sizes are checkable. Tracking one version across studies requires restricted version mappings. Table 1 is a protocol. |
| Figure 2, S1 | `service_checks.py`, `evidence_checks.py`, `reading_checks.py`, `weeks/run.py` | Totals from 15 service strata and 23 dated snapshots. The author audit matched all 69 shares to the latest submission per account and environment. Recreating individual delays, deduplication and delay quantiles requires the private logs. |
| Tables 2–3, S2, S10 | `run.py`, [reference deletions](ranking/README.md#held-out-reference-deletions), `ranking/run.py`, `data/ranking.json`, `data/date_centers.csv` | Six selected sets of matrices, stored draw orders and the two middle order statistics of dates in each pool. Both pools have the same arbitrary time origin within a design. An odd-size pool repeats the central day. S2 drops one held-out column in each of 136 comparisons while holding both candidates and all targets fixed. |
| Figure 3, S11 | [Block updates](elo/README.md), [structure](structure/README.md) | Net Elo changes rebuild shared-version rankings in two blocks. The 12 points use K=32. The restricted audit reprocessed all 60,000 match outcomes. The public files do not include schedules. |
| Table 4, Figure 4, S3–S4 | [Replay](replay/README.md), `evidence_checks.py` | Eight matrices, arrival order, 33 baselines, 77 overlapping windows and six draw plans. The entire replay runs from these inputs. The primary plan retains 37,087 of 38,500 draws. The selection of policies and windows from raw submissions is upstream. |
| Figure 5, S5–S6 | [Panel summaries](panels/README.md), [paired changes](panels/paired/README.md) | Figure 5 uses 19 rounded pairs. Group sums, signs by absolute rank and omitted sums recover the main and extended analyses. No link between individual changes and environment keys is required. The registry is the starting population. |
| S7–S8 | [Matrices and catalog](structure/README.md), [outcome audit](structure/outcome_audit.md) | Recompute cyclic shares, two calendar-specific matched controls, split-sample estimates and Snake replay target contrasts. The public inputs begin after the coverage search and event linkage. S8 is a classification of environments. |
| S9 | [Historical cohort comparison](periods/README.md) | Coverage masks and centered period means give the eligible pools, tied and reversed pairs, and agreement for opponent weights, equal period weights and exclusion of the tested cohort. In Integrated, each of 20 target deletions retains all 19 selected opponents. The service audit starts from submissions. The public calculation begins after selection of one version per account. |

## Worked examples in Sections 4, 6 and 7

Run [check_examples.py](../check_examples.py) from the repository root. The controlled Integrated tie and GRF deletions use `data/ranking.json`, with eight targets per design. GRF removes one of six candidate or ten held-out opponents, then separately removes one target at a time. The historical Integrated sample in S9 uses a different cohort.

The median and alert comparison use `panels/paired/changes.csv`. The illustrative threshold is a change of −10 percentage points or less. The closest released change is 1.99 points from this threshold, so rounding to 0.01 point cannot change a decision. These comparisons measure sensitivity to the scoring population. They do not identify false alarms.

## Which outcome is used?

The primary outcome for a successful task is the recorded result. Score a win as 1, draw as 0.5 and loss as 0. For the matrix, depth and period studies, retain one row per side with complementary standard labels. The number of matches required and the opponents compared depend on the study. For instance, the first four controlled comparisons use ten games per cell, while the complete matrices use all eligible observations. Choosing the same outcome field need not imply identical samples.

`structure/outcome_check.py` reproduces the sensitivity to the older cumulative-score extraction, which also had different duplicate and missing-label filters. The combined difference cannot be attributed solely to a change in the scoring rule. In the controlled Snake example, team returns and both fields agreed for all 34,435 valid candidate tasks. For the three GRF and Integrated designs, the two fields agreed on all 8,491 eligible tasks. An audit ordered by database update time then task ID recovered all 376 reported cell means. The original order used end time then task ID. Equal cell means do not establish identical individual task lists.

## Changes since 1.0.0

[Changes and corrections](../CHANGES.md) also documents the time-span correction, the older controlled comparison and the effect of changing the ranking rule.

The former Figure 3 used archived correlations without recoverable match order. The consecutive blocks first reported as a sensitivity check now provide Figure 3 and S11. The old cross-environment value was −0.196. The current value is −0.294. A difference between these cohorts is not a time trend. S9 replaces historical summary rows lacking memberships with a documented comparison. With at least one match required, GRF now favors the more recent, larger pool against the pooled reference. The controlled held-out results in Table 2 are unchanged.

The eligibility masks and numerical transformations in this package allow the released analyses to be checked without exposing platform identifiers. Assignment of an anonymous row to its original user, raw logs, unreleased matches and historical service access are outside the release.
