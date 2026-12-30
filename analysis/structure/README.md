# Opponent structure and sampling sensitivity

This module covers the environment catalog, Figure 3, Table S7 and the checks in Section 5.2. It works offline. Run the following commands from the analysis directory.

```sh
python3 structure/run.py --out output/structure
python3 structure/outcome_check.py --out output/structure
```

Both commands above write to `analysis/output/structure/` as does the full repository runner. Use `--out DIR` to change the destination. Without that flag, `structure/run.py` writes to `structure/output/` and `structure/outcome_check.py` to `output/structure/`, relative to the analysis directory. The numerical checks require NumPy and SciPy. Add `--no-figure` to skip the graphics dependencies. The full run was checked with Python 3.12.7, NumPy 1.26.4, SciPy 1.13.1, Matplotlib 3.9.2 and fontTools 4.51.0. Use the tested NumPy version to reproduce pseudo-random draws.

## What the inputs represent

- `data/catalog.csv` lists all 109 catalog entries, including map and task variants. The labels follow the platform's interaction classification and slot counts. SA denotes single-agent, CP competitive, CO cooperative and ST small-team. S marks the service audit, H historical comparisons, C equal-sized pools, T the cyclic-share analysis, E the cross-period Elo comparison and R the replay. A marks an environment in the five-anchor sample and lowercase a marks an additional environment admitted by the three-anchor criterion.
- `data/metadata.csv` provides the environment index, latest-version count, and expected number of shared versions and rank agreement at K=32. The plot uses correlations rebuilt from anonymous per-block changes.
- `data/game_*.npz` contains only numeric arrays. In each environment, the same row and column positions index the two roles of a complete payoff matrix. The diagonal is 0.5 for scores and zero for match counts. Calendar masks use the same positions. Pair indices are local array offsets. No account, version or task identifiers, timestamps or individual match records are needed.
- `data/activity.csv` provides the group sizes and median task counts across all versions for retained and other users with match history in two environments. These are supplied aggregates. Individual task histories remain outside the package.
- `data/expected.csv` holds comparison values for the matrix sizes, cyclic shares and event checks. The script calculates these measures from the arrays before comparing with the stored values.

An outcome-blind multistart greedy search selected complete matrices with one version per user and at least ten matches per pair. These files start with the retained matrices. Reconstructing the candidate population and the original search requires the submission and match archive.

## Which Table 2 comparisons use the complete matrices?

The first four designs in [the six comparisons](../data/ranking.json) use separately selected samples. Reversi and Olympics Football draw their targets and opponents from the complete matrices used to estimate cyclic share in Table S7. The script matches all three sets of opponents in each design, including the held-out reference. For Reversi the 9 by 71 score array is contained in the matrix of 83 policies. For Football the 8 by 21 array is contained in the matrix of 37 policies.

Target and opponent positions were permuted for release. To verify the two subsets, the script first finds a unique target row for each multiset of scores, rounding inputs to ten decimal places. It then matches all opponent columns jointly in that target order and checks multiplicities. The printed results give dimensions only. The submission dates used to select these opponents remain in restricted records.

## Coverage and cyclic share

For a payoff matrix W, set M = W − Wᵀ and let p be the vector of row means of M. The residual for a pair is Cᵢⱼ = Mᵢⱼ − (pᵢ − pⱼ). The cyclic share τ is the sum of squared residuals divided by the sum of squared margins. An environment with zero total squared margin has undefined τ.

`coverage.csv` reports τ for 13 environments, the number of selected policies, median matches per unordered pair, and the size ratio relative to the number of latest versions with results. The ratios range from 45.8% to 98.8%. The numerator can include older versions, so this ratio does not measure retention from a single set of latest submissions.

The script also counts directed win cycles among triples with no tied pair. It uses the trace of the cubed strict-win adjacency matrix divided by three. For the denominator it counts all triangles in the corresponding undirected graph. The across-environment Spearman correlation of τ and this fraction is 0.275.

## Figure 3 and Table S11

The plot calls the [block calculation](../elo/README.md) and uses the K=32 outputs. Each environment supplies one point. The horizontal coordinate is τ from the complete matrix. The vertical coordinate is Spearman agreement on shared versions between two successive blocks. The samples for the axes differ. Using unrounded inputs, the across-environment association is −0.294. Omitting one environment gives −0.418 without Snake 1v1 to −0.082 without Reversi. This is a sensitivity range. It does not measure sampling uncertainty. The plot uses K=32. At K=64, omitting Reversi gives +0.009. The sign can change when the update rate and environment set both vary. See `analysis/output/elo/across_environments.csv` for all combinations.

`structure.csv` contains the 12 points and `leave_one_game.csv` all 12 omissions. The vector outputs are `fig3.pdf` and `fig3.svg`. Run `python3 structure/period_check.py` for a separate arithmetic check from paired ranks. The mean-score cohorts in Table 2 and the random cell orders for Elo in Table S10 serve a different comparison.

## Excluding competition-window submissions

`in_event` marks a selected version when its submission day fell in any competition interval linked to that environment by recorded tasks. The primary rule includes both boundary days in local calendar time. A version matching overlapping intervals counts once. The second mask, `excluding_end`, omits the end day from each interval. The package starts from these two masks. Recreating them requires the underlying calendar, submission dates and competition-to-environment records.

The script deletes marked rows and columns together and recomputes τ on the remaining principal submatrix. The difference is full τ minus retained τ. A positive value indicates a decrease after exclusion. Reversi and Leduc hold'em have no overlap. Delivery and Integrated retain fewer than three versions. In the nine remaining environments, τ decreases in seven and increases in two. Excluding end days preserves all nine signs but changes two magnitudes.

For each endpoint rule and eligible environment, match the number of retained versions k. For each draw choose k versions uniformly without replacement from the full matrix. For GRF 5v5 the script enumerates all 2,600 triples. For each other environment and distinct k, it draws 10,000 subsets with NumPy's default random generator seeded by 81,000 plus catalog number. If k stays the same, both rules use the same control distribution. The random range describes the middle 95% of these conditional differences. Submission dates alone cannot establish event participation or causation.

`event_removal.csv` reports both tests for all 13 environments. The primary columns include both boundary dates. Columns ending in `_end_exclusive` drop the final day from each calendar interval. Compare `kept` with `n_end_exclusive` for k, and compare each Δτ with its own `q025` and `q975`. The position uses unrounded values. Empty estimates correspond to no overlap or fewer than three retained versions.

| Snake 3v3 calendar rule | Retained k | Δτ | Matched central 95% range | Position |
|---|---:|---:|---|---|
| Include both dates | 9 | +0.085158 | [−0.009466, +0.082238] | Above |
| Omit the end date | 12 | +0.046117 | [−0.011128, +0.066071] | Inside |

The number outside the matched range falls from four of nine to three of nine. Only Snake 3v3 changes position. Under both rules Gobang lies above the range, Table Hockey and Football below. Snake 1v1 also changes its retained size, from 11 to 12, and remains inside.

## Sensitivity to the number of matches

The Reversi and Snake 3v3 archives contain `depth_pairs`. Each row holds two local matrix positions, match count, wins for the first role and draws. The code verifies counts and scores against every frozen cell before splitting. The separate `alternative_*.npz` files preserve the earlier cumulative-score extraction solely for the [outcome sensitivity check](outcome_audit.md).

For each pair, allocate half of its outcomes to the first group, randomly assigning the odd outcome when needed. Draw wins and then ties without replacement using two hypergeometric draws. The complement forms the second group. Repeat 1,000 times with seed 810 plus catalog number. The central 95% range pools both halves of each split.

`depth.csv` reports full and half-sample estimates. Reversi has 3,403 pairs, median 45 matches. The full τ is 0.4830. Across 2,000 halves the median is 0.644 (central 95% range 0.628 to 0.660). Snake 3v3 has 7,260 pairs, median 27 matches. Its full τ is 0.1249 and the half-sample median is 0.142 (0.140 to 0.143).


## Auditing the inputs

The restricted record check in `data/coverage_audit.csv` began with the frozen set of versions. For all 34,917 unordered pairs in 13 environments, counts and recorded points agreed with the frozen archive. These pairs represent 1,818,079 task occurrences. Duplicate groups, unresolved single records and disagreement counts are summary outputs. A task may appear in more than one pairing. Counts do not establish representativeness.

Run `python3 structure/outcome_check.py` from the analysis directory. It checks the match totals in the supplied arrays, verifies the same matrices under row and column permutations across all eight replay environments, and recalculates the alternative Snake event contrast and six replay plans. The alternative retains score comparisons even for some pending outcomes or duplicated histories. With both endpoint dates included, this alternative puts the Snake 3v3 contrast inside its matched range, leaving three of nine outside. This changes the scores and filters while holding dates fixed. The calendar comparison above changes only the endpoint rule.

### Why the Snake 3v3 replay is stable

`snake_replay.csv` reports an independent comparison across both outcome extractions. The script first aligns the replay matrix with the complete matrix by comparing row multisets and checking the resulting simultaneous permutation of rows and columns. It uses the replay's membership rule in every window. Candidate opponents include all baseline versions and arrivals other than the final eight targets, before random sampling or admission.

In the full matrix, 1,339 unordered pairs have different payoffs across extractions. None of the 29 target rows used across 14 replay windows changes. All 2,948 distinct ordered target–candidate cells agree. A change here means an absolute score difference greater than 10⁻¹⁰. The original margin row and row mean for each replay target agree across extractions. At half cyclic amplitude, a change in an opponent's row mean shifts the score against that opponent equally for every target. Such shifts cancel in common-pool comparisons.

The last two columns give the maximum absolute change in any pairwise target score difference against one candidate, first for the full-history decomposition and then for the decomposition through the window end. The script takes the range of the score shifts down each opponent column and checks that both maxima are below 10⁻¹². It also recomputes the six replay plans under both extractions and compares the retained draw counts and mean disagreements by window, checkpoint, decomposition and admission level. This explains the stability of the replay rankings. The complete matrix's cyclic share and its event contrast can still change.
