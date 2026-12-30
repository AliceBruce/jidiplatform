# Consecutive-block Elo estimates

Figure 3 and Table S11 use the same comparison. To reproduce all 36 within-environment rank correlations, the three cross-environment correlations and every leave-one-environment-out calculation, run `python experiments/non_transitivity/elo/run.py` from the repository root. The program writes to `outputs/elo/`. It checks each K = 32 result against the Figure 3 inputs in `data/non_transitivity/metadata.csv` and every rank pair against `data/non_transitivity/rank_pairs.csv`.

## What was measured

The original environment-level summary used different samples and gave −.196. Its window membership and rating history could not be recovered. The consecutive-block analysis was previously a sensitivity check. It now supplies the main figure. See [changes and corrections](../../../docs/changes.md).


For each of the 12 environments, select successful regular tasks with two distinct submitted versions in the roster. Require one matching history record for each version and complementary recorded outcomes. Count wins as 1, draws as 0.5 and losses as 0. Both versions were submitted and the task was updated before 1 August 2026. Take the last 5,000 eligible tasks in increasing task-ID order. Use the first 2,500 and the second 2,500 as separate blocks. Equal numbers of tasks can span different lengths of calendar time.

Reset every rating to 1,000 at the start of each block. For a score s by version i against j, compute p = 1 / (1 + 10^((R_j − R_i)/400)). Add K(s − p) to R_i and subtract the same increment from R_j. Include the entire block in the updates. Then compare the final ratings of versions appearing in both blocks. The main update rate is K = 32. Repeat the same calculation at 16 and 64. For each rate, correlate the two rating vectors by Spearman's rho. Store rank pairs in ascending rating order with average ranks for ties. Reversing both rankings leaves their correlation unchanged.

Across the 12 environments, correlate these within-environment agreements with cyclic shares recomputed from the complete matrices. The versions in a matrix need not be the same as those shared between the two blocks. This calculation is descriptive. It does not measure the change in a fixed pool's agreement with an evolving reference.

## What can be checked

* [updates.csv](../../../data/non_transitivity/elo/updates.csv) contains one pair of net Elo changes per shared version and K, rounded to six decimal places. Each change is the sum of all Elo increments in one block. Within each rate and environment the two columns on the same row refer to the same version. Rows have no persistent version identifiers. The rows are sorted separately at each K. Do not link rows across rates. Adding 1,000 recovers the terminal ratings to the published precision. We verified that this precision preserves every rank pair.
* The 1,090 shared versions counted across environments yield 3,270 rows at the three update rates. The published rank correlations use unrounded cyclic shares. The output files contain `rank_pairs.csv`, `block_estimates.csv` and `across_environments.csv`. In the last file an empty omission field denotes all 12 environments.
* The 60,000 task records and their eligibility histories remain restricted. The public path begins at block-level aggregates and does not identify versions, reconstruct the schedule or repeat the original task selection. The authors also ran the optional local replay against the restricted records. In these selected tasks, comparison of score totals gave the same outcomes as recorded labels. That agreement need not hold outside these blocks.

The optional `--restricted /path/to/authorized-inputs` check expects one JSON file named `run_N.json` per catalog number N. The `blocks` field contains two lists of layers. Each layer is a list of triples [i, j, z] with distinct version indices and z equal to −1, 0 or 1 for a loss, draw or win by i. A version appears at most once per layer. Assign a task to one layer beyond the last layer of either of its two versions, starting with layer one. This preserves each version's update order while allowing tasks on disjoint versions to commute. The optional check recomputes all ratings and verifies the released aggregate rows.

## Reconstructing the sample with authorized records

The selection used the September 2026 snapshot, also described in the appendix. The snapshot's task-number ceiling delimits the search, while the date restriction applies to submission creation and last task update. Task number specifies the order, which can differ from wall-clock completion time. An implementation using protected records can follow this procedure.

1. Within each environment, scan successful regular tasks in descending task-number order from the snapshot boundary. Require a two-version roster with distinct entries and a submission in the same environment, created before 1 August 2026, for each entry.
2. Match each roster entry to exactly one history row for that task. Require complementary labels (win/loss, loss/win or draw/draw). Retain tasks whose last update precedes 1 August 2026.
3. Continue until 5,000 eligible tasks have been selected. In the extraction, bounded scans for Snake 1v1, Snake 3v3 and Wrestling accelerated this search. The scan extended beyond the oldest retained task in each environment, with an incomplete boundary record excluded. Reverse the retained list and split it into two equal blocks. Reset Elo at the start of each block.
4. Compute ratings on the entire block before intersecting the versions to compare. An additional check on the selected records compared labels with the ordering of cumulative scores. This field comparison differs from inspecting detailed game returns in the targeted log audit in Appendix Section 8.

At K = 32 the 12 single omissions yield correlations from −.418 to −.082. At K = 64 omitting Reversi yields +.009. Inspect `across_environments.csv` at full precision. The omissions describe sensitivity to the environments included. They do not estimate sampling uncertainty.
