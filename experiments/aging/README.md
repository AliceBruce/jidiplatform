# Frozen-pool disagreement over time

This module reproduces the paired replay in Section 5. It starts with complete historical payoff matrices for eight environments, 77 eligible windows and six stored random draw plans. It recalculates direct changes in disagreement under empirical payoffs (paper Table 4) and the contrasts between the four intervention conditions (Figure 4). Tables S3–S4 examine sensitivity to the decomposition population, repeated windows and comparisons at equal durations.

## Running the replay

From the repository root, run

```sh
python experiments/aging/run.py
```

The script runs all six plans and verifies the three result tables against [archived values](../../tests/expected/aging/). It prints the main contrasts, counts the environments with positive effects and saves the tables in `outputs/replay/`. See the [pinned dependencies](../../requirements.txt) for the tested environment.

For a quick check of the primary plan, run `python experiments/aging/duration.py` from the same directory. This standard-library script uses the 308 archived condition rows and the population memberships in `data/aging/games.json`. The full replay repeats the check using freshly computed rows.

For the matched Delivery and Olympics Integrated example, run `python experiments/aging/matched_durations.py` separately. It checks the primary plan's mean final gap and change since selection within each duration in Table S3. To check regenerated cells, pass their file path as the argument.

To assess variation with a new random plan, run

```sh
python experiments/aging/run.py --fresh-seed 101 --output outputs/replay-new
```

The new plan draws its own frozen pools, priorities and admission coins. Different draws can change the estimated effects. This mode skips the comparison against stored results.

## Inputs and units

- `data/aging/games.json` contains eight square matrices `W` of mean win scores for pairs of policy versions. A win is worth 1, a draw 0.5 and a loss 0. Each row and the matching column use the same zero-based local index. We independently permuted the indices within each environment. These coordinates cannot be used as chronological ranks or as keys into another component of the analysis package.
- The file groups windows under 33 environment-specific baselines. Baselines are listed chronologically within each environment. The list `old` contains versions available by the baseline. Each window supplies its duration in days and four lists of arrivals, one for each successive quarter of the window. Concatenating the lists recovers arrival order. Ties in the original submission time were resolved before export. The dates and original identifiers are omitted.
- `data/aging/draws.npz` stores the outcomes of random sampling for each baseline and plan. Names combine the baseline key, plan number and array label. Each array has 500 rows. The `frozen` array contains a uniform sample without replacement of baseline opponents in draw order. The `rank` array gives the priority rank for every matrix coordinate within each draw. The `coin` array packs one independent fair admission bit per coordinate using NumPy's default big-endian bit order. The column order in both arrays matches the permuted matrix. The last byte may include zero padding. These numerical arrays load with object deserialization disabled.
- Plans 1 through 6 preserve the six random realizations used in the study. The original random stream initialization depended on private calendar metadata. Storing the draws preserves the paired experiment without including those metadata. Plan 1 gives the primary results. Each plan shares its random draws across conditions and all horizons of a baseline.

The input begins after coverage selection and calendar-window construction. It supports independent calculation of rankings and effects from those selected data. Reconstruction of the platform population, the original timestamps and the underlying match-level scores requires additional records.

## Comparison and interventions

1. The last eight arrivals in a window are fixed targets at every snapshot. At least four other newcomers must be available. Each pool has size `min(10, floor(len(old)/2))`. The frozen pool contains baseline versions only. The reference contains the eligible versions with the lowest priority ranks, excluding the targets and frozen opponents.
2. Admission probability `q` is either 0.5 or 1. Baseline candidates are always admitted. At fixed cyclic amplitude, changing admission therefore leaves initial disagreement unchanged. The duration check verifies this identity for each of 77 primary windows at both amplitudes. The factorial interaction measures how changing amplitude modifies the effect of admission on the subsequent change in disagreement. Under half admission the same coin for a newcomer applies from its arrival onward. Under full admission every newcomer can compete for a place. Turnover is the fraction of final reference members absent from its initial membership.
3. Decompose the score margins `M = W - W.T` using the row means `p`, strength differences `D[i,j] = p[i] - p[j]` and residual `C = M - D`. The ranking score for amplitude `a` is `(1 + D + a*C)/2`. Full amplitude gives the empirical scores. Half amplitude retains strength differences and halves the residual. Transformed values are used for rankings without clipping. They may lie outside the range of probabilities.
4. At five equally spaced snapshots, average each target's scores equally across opponents. Round the means to 12 decimals and use midranks for ties. Disagreement `L` is one minus the Spearman rank correlation between the frozen and reference rankings. A paired draw must yield defined correlations for all five snapshots in all four conditions. The two decompositions retain identical draws in the stored plans. A fresh plan uses the intersection if the masks differ.
5. The direct change `A = Lh - L0` measures growth in disagreement over the window. A positive value indicates divergence and a negative value indicates convergence. It is a change over the specified duration, without division by elapsed days. For each main effect subtract the half condition from the full condition at each value of the other factor and average these two contrasts. The interaction is the admission effect on growth at full amplitude minus the corresponding effect at half amplitude.

We average valid draws within each window, windows within each environment and environments equally. Window counts and valid-draw counts describe coverage. Overlapping windows share versions, so they cannot be treated as independent replications.

## Why Table 4 and Figure 4 give different counts

Run `python tests/interpretation.py` from the repository root to reproduce these calculations from the 308 primary [window and condition rows](../../tests/expected/aging/cells.csv). Each window contributes the same weight within an environment. The script checks the results against the [figure inputs](../../data/aging/ablation.csv) before rounding for display.

In the main replay, five environments have a positive mean change in disagreement at full amplitude and full admission. Four environments have a positive marginal effect of amplitude on that change. Olympics Football illustrates the distinction. With empirical payoffs and all newcomers eligible, the mean gap grew by 0.02720 over the windows. With all arrivals eligible, compare the mean initial and final gaps under half amplitude (0.131 to 0.175) and full amplitude (0.332 to 0.360). Both endpoints are higher at full amplitude, while the change between them is smaller. Raising amplitude from half to full, averaged over both admission settings, widened the initial gap by 0.20106 and the final gap by 0.18883. The effect on growth was therefore negative (−0.01222). Compute the difference before rounding each term. These contrasts describe the paired replay conditions. They cannot assign a causal share of historical aging to either factor.

## Output tables

| File | Rows | Interpretation |
|---|---:|---|
| `outputs/replay/cells.csv` | 308 | Plan 1 with the full-history decomposition. Each row is one window and one of four conditions. The last column recomputes cyclic share on baseline versions after transforming the full matrix. |
| `outputs/replay/games.csv` | 104 | Eight environments under both decomposition choices for all six plans, plus eight primary-plan rows for the distinct-population check. |
| `outputs/replay/summary.csv` | 13 | Twelve summaries that weight environments equally for the six paired plans, plus the primary distinct-population summary. Counts of positive effects use a threshold of 1e-12. |

Expected values are recorded to 12 decimal places. Every numerical field is checked within an absolute tolerance of 1e-9.

In the environment and summary tables, `L0`, `Lh` and `A` refer to full amplitude and full admission. Columns ending in `cyclic` give the amplitude effects on initial disagreement, final disagreement and growth. The arrival and interaction columns give contrasts on growth. The last two admission effects in the environment table condition on half and full amplitude. For example, in Gobang the primary change in disagreement is +0.144. The admission effect at full amplitude is +0.047. The former compares times in one condition. The latter compares growth across two conditions.

## Using the protocol prospectively

The replay can use targets submitted later in a window and scores aggregated from the historical archive. A live audit would select targets and a separate frozen pool at baseline and exclude both from the evolving reference. Define admission rules, minimum coverage and checkpoints in advance. At each checkpoint, use only outcomes recorded by that time. Score the frozen pool and both reference rosters on the same targets with one set of matchup estimates. Compare their agreements to isolate changes in reference membership. Keep the originally published agreement separately. Flag insufficient coverage and undefined correlations. This proposed procedure has not been tested as a live deployment.

## Sensitivity checks

- **Window duration.** At full cyclic amplitude and full admission, average the direct changes in disagreement across windows of the same duration within each environment. In order of 30, 90, 180 and 365 days the means in Gobang are −.019, +.022, +.131 and +.231 (1, 3, 6 and 7 windows). Delivery gives −.105, −.103, −.102 and −.104 (1, 3, 6 and 11 windows). Populations can change with duration, and the 30-day comparison uses only one window per environment. These strata cannot isolate the effect of elapsed time.
- **Equal-duration comparisons.** At all four durations Delivery had a larger final gap than Olympics Integrated. Its gap shrank while the Integrated gap grew. The 21 Delivery windows share one population, and Integrated has one window per duration. The four comparisons reuse policies.
- **Windows and environment means.** At each endpoint, average the full-minus-half amplitude contrast over the two admission probabilities in each window. It is positive in 67 of 77 windows at baseline and in all 77 at the end. Both contrasts are positive on average within each of the eight environments. Counts refer to overlapping windows.
- **Decomposition population.** The primary decomposition uses every version in the environment's selected matrix. In 31 windows the full matrix includes versions submitted after the window ended. The `through_window_end` check re-estimates the strength and residual components using only versions submitted by that endpoint. The empirical scores are historical aggregates under both choices. Later matches have not been censored, and some targets were unavailable at baseline. The exercise is retrospective.
- **Interpretation of the cutoff.** At full amplitude the original score is recovered by construction. With the paired draws unchanged, the direct change at full amplitude is identical under either decomposition. The restriction tests the sensitivity of contrasts involving half amplitude.
- **Repeated populations.** The `distinct` sample groups windows within each environment by their sets of baseline versions, non-target entrants and targets. Keep the shortest window in each group, breaking ties by earliest baseline. This leaves 36 combinations. All 21 Delivery windows represent one such combination.
- **Random plans.** Compare the directional counts across the six plans to see how random pool selection and arrival thinning affect contrasts. Directional counts do not establish statistical significance or a universal refresh interval.
