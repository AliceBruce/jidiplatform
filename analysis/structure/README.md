# Opponent structure and sampling sensitivity

This module covers the environment catalog, Figure 3, Table S7 and the checks in Section 5.2. It works offline. Run the following command from the root of the analysis package.

```sh
python3 structure/run.py
```

The script writes CSV files and two vector versions of Figure 3 to `structure/output/`. Use `--out DIR` to change the destination. The numerical checks require NumPy and SciPy. Add `--no-figure` to skip the graphics dependencies. The full run was checked with Python 3.12.7, NumPy 1.26.4, SciPy 1.13.1, Matplotlib 3.9.2 and fontTools 4.51.0. Use the tested NumPy version to reproduce pseudo-random draws.

## What the inputs represent

- `data/catalog.csv` lists all 109 catalog entries, including map and task variants. The labels follow the platform's interaction classification and slot counts. SA denotes single-agent, CP competitive, CO cooperative and ST small-team. S marks the service audit, H historical comparisons, C equal-sized pools, T the cyclic-share analysis, E the cross-period Elo comparison and R the replay. A marks an environment in the five-anchor sample and lowercase a marks an additional environment admitted by the three-anchor criterion.
- `data/metadata.csv` supplies each environment's catalog number, display name, latest-version count with results, and, when available, its archived cross-period Elo rank agreement and corresponding sample size. A catalog number identifies an environment.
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

## Cross-period Elo agreement and Figure 3

`structure.csv` contains the 12 environments with both a cyclic share and archived Elo agreement. Leduc hold'em lacks the latter. The Elo cohorts and matrix samples differ. Across the 12 environments, Spearman correlation is −0.196. `leave_one_game.csv` gives correlations when each environment is omitted in turn, ranging from −0.300 without Delivery to +0.027 without Reversi. Only the latter omission changes the sign. Each of the 12 rows is a new Spearman correlation computed over the other 11 environments, using unrounded inputs. This range describes sensitivity to environment selection. It is not a confidence interval. These are the archived per-environment Elo comparisons in Figure 3 and appendix Section 2.3. Table S11 uses a separate sample for its consecutive blocks. The original period boundaries, individual ranks and update sequences are unavailable. The separate ranking module evaluates Elo on the controlled matrices in Section 4.

`figure3.py` uses a 479 × 163 point canvas and writes `fig3.pdf` and `fig3.svg`. Set `LIBERTINE_DIR` to a directory containing `LinLibertine_R.otf` and `LinLibertine_RB.otf` to match the paper's labels. The script also searches standard Tectonic caches and falls back to Matplotlib's STIXGeneral. A different font can change text extents. All plotted points come from the recomputed shares and supplied Elo summaries.

## A separate check using consecutive task blocks (S11)

Run `python3 structure/period_check.py`. Each environment uses 5,000 eligible tasks in task-number order, with 2,500 in each block. We use the last such tasks in the snapshot. Only submissions before August 2026 qualify. We require two distinct versions, a successful regular task in the environment with a matching two-version roster and one scored record per version. The extraction read the last 12,000 score records per match, extending to 35,000 in Integrated to find enough eligible tasks. Task-number order specifies the update sequence. It need not equal the order in which matches finished.

Initialize both blocks independently at 1,000. Use 1, 0.5 and 0 for higher, tied and lower scores. For ratings x and y and score r, update x by K times (r − 1/(1 + 10^((y − x)/400))) and subtract the same change from y. Update on all matches before retaining versions common to both blocks. Rank those versions within each block. The main check uses K = 32. We repeat it with 16 and 64. [Rank pairs](data/rank_pairs.csv) are sorted independently for each environment and K, with no link to the matrix indices. They support reproducing all correlations in Table S11. Recreating ratings from individual matches requires restricted service data.

Across the 12 environments, the association with cyclic share is −0.294 at K = 32. Wrestling and Football have respective Elo agreements of 0.902 and 0.187 in this check, compared with 0.862 and 0.354 in the archived summaries. The two other choices give −0.245 and −0.210. This explicitly defined check cannot recover the undocumented historical periods used in Figure 3. Neither comparison measures frozen-pool aging.

## Excluding competition-window submissions

`in_event` marks a selected version when its submission day fell in any competition interval linked to that environment by recorded tasks. The primary rule includes both boundary days in local calendar time. A version matching overlapping intervals counts once. The second mask, `excluding_end`, omits the end day from each interval. The package starts from these two masks. Recreating them requires the underlying calendar, submission dates and competition-to-environment records.

The script deletes marked rows and columns together and recomputes τ on the remaining principal submatrix. The difference is full τ minus retained τ. A positive value indicates a decrease after exclusion. Reversi and Leduc hold'em have no overlap. Delivery and Integrated retain fewer than three versions. In the nine remaining environments, τ decreases in seven and increases in two. Excluding end days preserves all nine signs but changes two magnitudes.

For each eligible environment, keep the same number of versions as survived the calendar exclusion. Select a uniform subset without replacement on every draw. For GRF 5v5 the script enumerates all 2,600 triples. The other eight environments use 10,000 draws each with NumPy's default random generator seeded by 81,000 plus catalog number. The central 95% range in `event_removal.csv` describes these conditional differences. Gobang and Snake 3v3 are above their respective ranges. Table Hockey and Football are below. The result describes sensitivity within the selected population. Submission dates alone cannot establish event participation or causation.

## Sensitivity to the number of matches

The Reversi and Snake 3v3 files also contain `depth_pairs`. Each row holds two zero-based matrix offsets, the match count, wins for the first role and draws. This secondary extract aggregates distinct successful tasks and excludes conflicting duplicated outcomes. It is used only for the depth check. Table S7, Figure 3 and the replay use the frozen payoff matrices.

For each pair, allocate half of its outcomes to the first group, randomly assigning the odd outcome when needed. Draw wins and then ties without replacement using two hypergeometric draws. The complement forms the second group. Repeat 1,000 times with seed 810 plus catalog number. The central 95% range pools both halves of each split.

`depth.csv` reports the recovered full-sample τ and split quantiles. Reversi has 3,403 pairs with a median of 45 matches. Its recovered τ is 0.4831 and the median half-sample τ is 0.644, with a central range from 0.629 to 0.660. For Snake 3v3 the secondary extract yields τ = 0.1350 compared with 0.1249 in the frozen matrix. The two extracts have different coverage even when the policy pairs are held fixed.
