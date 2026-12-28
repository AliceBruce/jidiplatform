# Ranking checks for Section 4

From the root of the unpacked analysis package, run

```sh
python3 ranking/run.py
```

The script needs NumPy and SciPy. It runs offline, prints its results and reads only package files. The tested versions are Python 3.12.7, NumPy 1.26.4 and SciPy 1.13.1. The reference run took about eight seconds with single-threaded BLAS. See [expected.txt](expected.txt) for the output.

## Design and scope

The six designs follow paper Table 2 in order. The two GRF designs share eight targets but differ in pool membership and size. Each design in [ranking.json](../data/ranking.json) contains the older, recent and held-out matrices. Targets are rows and opponents are columns. The three matrices share the same target order *within a design*. The released arrays sort rows by their score profiles and sort columns separately within each pool. Positions convey no submission dates. Use `python3 run.py` at the package root for direct and reference agreement (Table 2), strict reversals and ties (Table S2) and small-cohort deletion tests (Table 3).

Here, agreement is a Spearman correlation of target ranks with midranks for ties. Round scores to 12 decimal places before ranking. Subtract older-pool agreement from recent-pool agreement against the same reference. A positive difference favors the recent pool. The matrices fix which versions and matchups enter each comparison. The analysis starts from those observed scores and cannot reconstruct missing matches or a live leaderboard.

## Uncertainty and alternative pools

- **Target bootstrap.** For designs 1–4, resample the original number of targets with replacement 10,000 times. Each draw uses the same resampled rows in all three matrices. Compute midranks again and discard draws with any constant score vector. On the sorted valid differences use the nearest index to `q × (count − 1)` at q = .025 and .975, counting from zero. Each interval conditions on the selected opponents.
- **Snake 3v3.** Within each candidate pool enumerate all 184,756 subsets of ten opponents from twenty. Compute each agreement on the fixed target and reference sets. Round correlations to twelve decimals, sort and count all 34,134,779,536 pairwise differences by binary search. The reported quantiles are the smallest values reaching their specified cumulative proportions. These overlapping subsets describe the available choices within the two recorded pools.
- **Reversi and Olympics Football.** Drop one target at a time from all three matrices and rank the rest again. For Football, [football_extra.json](football_extra.json) supplies three additional opponent columns in the same target order. This allows all 165 choices of eight out of eleven recent candidates with older and reference pools held fixed.

## Ranking rules

**Elo.** Start all ratings at 1,000 separately for each pool. Visit each aggregate cell once in a random order. The target's expected score is `1 / (1 + 10^((opponent − target)/400))`. Add `K × (score − expectation)` to the target rating and subtract the same amount from the opponent rating. At each K, pair each older and recent ranking with the same reference ranking. Report the median of 2,000 paired differences. The script also checks the 2.5% and 97.5% quantiles and the counts of recent leads, ties and older leads against [archive_reference.csv](archive_reference.csv). A difference within 1e−10 of zero counts as a tie.

**Two-population α-Rank.** Row payoffs are the matrix entries W and column payoffs are 1−W. A state is a target–opponent pair. Propose each unilateral change with probability `1 / (rows + columns − 2)`. For a payoff increase d in the mutating role, the substitution probability conditional on the proposal is `expm1(−αd) / expm1(−50αd)`. It equals 1/50 at d = 0. The remaining probability stays at the current state. Normalize the joint stationary distribution and sum over opponent strategies to obtain target scores. Check the stationary residual and total mass after solving.

**Changing the reference rule.** In the output M denotes the uniform mean score and A denotes α-Rank. The first letter specifies the candidate rule for both pools and the second specifies the reference rule. Paper Table 2 reports MM. Appendix Table S10 reports additional scoring comparisons. AM changes only the candidate rule, MA changes only the reference rule and AA changes both. In Snake 3v3 at α = 1, the new-minus-old difference in agreement is +.077 (MM), −.088 (AM) and +.064 (AA). The older pool leads when only the candidate rule changes. The recent pool leads again when the reference also uses α-Rank. [crossed_reference.csv](crossed_reference.csv) contains all four comparisons for each design and intensity. The script checks these 72 differences to tolerance 1e−10.

## Preserving the archived draws

[draws.npz](draws.npz) contains integer arrays relative to the released matrices. Design indices in this file start at 0.

- Each `bootstrap<i>` row holds the multiplicity of every target in a distinct draw, followed by the frequency of the draw. The bootstrap used Python's random.Random with seed 810, processing designs 2, 4, 3 and 1 in the printed table numbering. Aggregating identical draw multisets preserves paired resampling and all valid bootstrap quantiles after target reordering.
- Each row of `elo<i>_<pool>` is one permutation of the released matrix's zero-based, row-major cell positions. Trial order has been shuffled jointly across the three pools. These arrays preserve the original update sequences after reordering the published data. They contain neither source identifiers nor timestamps. All K values use the same sequences.

**Why two Elo columns appear in the script output.** The first uses archived orders. The second regenerates traversal orders directly on the reordered matrices using NumPy's default_rng with seed `810000 + 10i + j` where i is the zero-based design index and j is 0, 1 or 2 for older, recent or reference. The fixed seed chooses positions. After row and column reordering, the same positions now refer to different scores. This gives a sensitivity check using the same payoffs. These draws are related to the archived draws.

At K = 32, the two runs give the same median difference for all six designs. For Olympics Integrated the older pool leads in 1,048 of 2,000 archived draws and 1,045 of the regenerated draws. At K = 16 in Reversi and K = 64 in Olympics Integrated, small median differences in the archived orders become ties in the second run. The reference tables check the archived draws. The second column documents sensitivity to the realized update order.
