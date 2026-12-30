# Table S9 and the reference-weight check in Section 4

From the repository root run `python experiments/ranking/periods/periods.py`. The script uses the Python standard library. It writes three files under `outputs/periods/`. Pass `--out DIR` to choose another directory.

- `coverage.csv` gives six environment-by-threshold checks, including two that fail coverage. `pool_sizes` lists the numbers of common opponents in order of period, separated by semicolons. `covered_cells` counts eligible pairs **before** target filtering and the common-opponent intersection.
- `s9.csv` gives all nine estimable comparisons. It contains period indices, pool and target counts, day gaps, three Spearman correlations, local tie counts, total target pairs and strict reversals against the opponent-weighted reference. Correlations are saved before rounding for display. The regression tests run after the computation.
- `integrated_target_deletions.csv` reports one row for each omitted target in the Integrated comparison with a one-match minimum. The one-based row number indexes `contrasts["1"]` in the released input. Each delta is recent minus older agreement under the indicated reference weighting. A 1 in `old_to_recent` marks a strict change from an older lead to a recent lead.

## What changes when periods receive equal weight?

Can earlier opponents reproduce a ranking of later policies? Each period contributes opponents to the reference used to judge it. The three comparisons below keep the same target policies, opponents and recorded scores within each design. Let s[t,j] be the mean score of target t against the n[j] common opponents in earlier period j. Scores receive weights **before** we rank the targets.

| CSV column | Reference score for each target | Interpretation |
|---|---|---|
| `rho_pooled` | Sum of n[j] × s[t,j] divided by the total opponent count | Every opponent has the same weight. |
| `rho_excluding` | Same calculation after dropping the period under test | With two periods both exclusions yield the same pairwise correlation. |
| `rho_equal_period` | Arithmetic mean of s[t,j] across periods | Every period has the same weight. Each opponent within a period shares that weight equally. |

In Olympics Integrated, the older and newer pools contain 15 and 4 opponents. Their agreement with the pooled ranking is .968 and .809 when opponents receive equal weight. Giving each period half of the reference weight changes the correlations to .884 and .927. The newer pool now leads. This switch persists after each of the 20 single-target omissions. For each omission, rerank the remaining 19 targets against the same 15 and 4 opponents and recompute both reference rankings. The smallest recent lead under equal period weights is +.001424. This check conditions on the selected opponent lists. Repeating opponent selection could change those lists.

Choose weights according to the population of interest. Table 2 uses separate samples with equally sized candidate pools and held-out opponents. [Table S2](../README.md#held-out-reference-deletions) varies the membership of that held-out reference.

Rank each score vector in descending order after rounding to twelve decimal places, assigning average ranks for ties. Compute Spearman agreement as Pearson correlation of these ranks. Among all unordered target pairs, `local_ties` counts equal ranks in the tested pool. A strict reversal requires opposite orders in that pool and the opponent-weighted reference. A tie in either ranking precludes a strict reversal. In GRF at a one-match minimum, the older pool ties 36 of 78 pairs, with only one strict reversal. With ten matches the corresponding counts are 28 of 66 and one.

## Retrospective sampling

The earlier archive retained cohort sizes, period numbers, gaps and historical correlations. The memberships, score vectors and missing-match rules could not be recovered. This reconstruction retains the three environments and period widths, with explicit selection and coverage rules. The earlier GRF comparison against period 2 favored period 0 over period 1 (.918 versus .693). At a one-match minimum the rebuilt comparison favors period 1 (.785 versus 1.000 in order of period). The samples and reference have changed, so this difference cannot be attributed to any one step. These estimates describe retrospective comparisons. They do not reconstruct the live leaderboard.

The following pseudocode describes the upstream steps that require service records. Period boundaries use **creation** times, passing status is observed in the snapshot, and outcome eligibility uses the task's last **update** time. No test-pass timestamp is assumed.

```text
For each environment:
    candidates = regular submissions created before 1 August 2026 with an account
    passed = candidates marked as passed in the snapshot
    start, end = earliest and latest creation times in passed
    width = floor(whole elapsed days from start to end / 6)
    for each account in passed:
        choose the version with the most history rows in the full snapshot
        break ties by earlier creation time, then smaller submission key
        period = min(5, floor(elapsed days from start to creation / width))
    keep periods with at least five chosen versions
    use the last retained period for targets and all earlier retained periods for opponents
    for each target, opponent and successful task in the same environment:
        require task last updated before 1 August 2026
        require one row for each version with complementary standard outcomes
        accumulate the target's points and the count of valid matches
```

History counts for choosing one version per account use all snapshot rows, with zero for a version without a record. This favors active versions. The recorded outcomes are scored as win 1, draw 0.5 and loss 0. Versions are disjoint across target and opponent sets. The period widths in table order are 263, 293 and 242 days. Reported gaps measure the interval between period starts.

| Environment | Regular submissions | Passed | Accounts | Versions in periods 0–5 | Candidate targets | Candidate opponents |
|---|---:|---:|---:|---|---:|---:|
| Snake 3v3 | 2,673 | 1,796 | 216 | 116, 54, 20, 24, 1, 1 | 24 | 190 |
| GRF 11v11 | 474 | 233 | 46 | 7, 20, 16, 1, 1, 1 | 16 | 27 |
| Olympics Integrated | 1,023 | 561 | 87 | 49, 13, 0, 1, 20, 4 | 20 | 62 |

## Coverage and scores

We first required ten valid matches per pair. After examining coverage, we repeated the procedure with a one-match minimum in every environment, trading match depth for coverage. A target needs at least three qualifying opponents in **each** earlier period. From each period, keep only opponents who qualify for **all** eligible targets. A comparison requires at least two eligible targets and a common opponent in each period. Average matches within each target-opponent pair, then average the pair means equally across retained opponents of a period.

At ten matches per pair, 13 Snake targets pass the initial test, but no opponent in any period qualifies for all 13. In Integrated only one of 1,240 candidate cells reaches ten matches, so no target passes. Its 20 candidate targets were submitted in 2025. The complete matrix in Table S7 comprises 2022–2023 versions, and the eight targets of the separate controlled comparison in Table 2 are from 2023–2024. The different samples have different coverage. In GRF the ten-match rule leaves 12 targets and two pools of sizes 3 and 8.

## Released inputs and limits

The file [periods.json](../../../data/ranking/periods/periods.json) contains one object per environment. It preserves the selection counts, elapsed span, binned coverage and score contrasts. Dates in the file are calendar days. Period boundaries use the exact first timestamp in the restricted service records, so use `span_days` for the whole elapsed duration.

- `coverage` has one row per candidate target. Columns group candidate opponents by increasing period, with counts from `period_n`. A 0 means no eligible match, a 1 means one to nine and a 2 means ten or more. The order within each role and period is permuted. `depth_counts` is a histogram for 0 through 9 matches and a final bin for 10 or more.
- `tasks` counts observed successful task-pair groups, valid groups, duplicate groups, inconsistent outcomes and invalid labels. `passed_has_records` counts passed submissions with at least one history row before representative selection.
- `contrasts` provides one row per eligible target and one column per earlier qualifying period. The keys 10 and 1 denote the minimum match counts. Missing keys indicate inadequate coverage. Within each threshold and environment we subtract each column's mean and divide the entire centered array by its largest absolute entry. We round to three decimals, retaining four in Snake to preserve ranks. Score rows are independently permuted relative to coverage rows, keeping the score columns aligned within each design.
- For period means s and column means m, a centered entry is (s − m)/b with one positive b shared across those columns. Each of the fixed weighting rules above therefore changes the original reference scores only by a target-independent shift and positive scaling under this transformation. We verified that the released precision preserves the ranks and ties for each period and all three reference rules against the underlying untransformed means.

The public calculation begins with the coverage masks and transformed scores. Repeating version selection, checking task eligibility and outcome labels, or recreating the untransformed means requires restricted records. No account, submission or task identifiers are included. Binned coverage can still encode distinctive patterns. Treat these as de-identified research inputs and do not attempt linkage.
