# Jidi | Living benchmark analysis examples

This quick check reproduces selected comparisons from *Jidi: A Living Benchmark for Continuous Multi-Agent Reinforcement Learning Evaluation*. The three decisions in Table 1 call for different comparisons. The first two keep the evaluated policies fixed. The third holds opponents fixed while comparing a user's submissions.

## Run the checks

Use Python 3.9 or newer. All dependencies are in the Python standard library. From this directory, run

```sh
python3 run.py
```

The command runs offline and reads only local files. It prints the results and compares the displayed values with `expected.txt`. A successful run ends with `All displayed quantities match expected.txt.` A difference produces a line-by-line comparison and a nonzero exit code. To run from another directory, pass the path to `run.py`.

| Paper section | Supplied inputs | What the script recalculates |
|---|---|---|
| 4. Opponent choice | Six sets of three score matrices | Rank agreement under mean scoring, strict reversals, ties and small-pool deletion checks |
| 5. Disagreement over time | Four aggregate replay conditions per environment | Initial and final contrasts, effects on growth, interaction and mean turnover |
| 6. Within-user progress | Two pooled rows of sums and counts | Fixed and encountered mean changes, their paired difference, direction counts and exact signed-rank probability from rank sums |

## 1. Would another pool rank the same policies differently?

Paper Table 2 distinguishes whether a ranking changes from whether it agrees more closely with a held-out population. Table 3 checks whether selections depend on individual targets or opponents. The [ranking module](ranking/README.md) covers uncertainty and alternative scoring rules (Table S10).

`data/ranking.json` contains one object per design. Each has an environment name and three rectangular matrices called `old`, `recent` and `reference`. A row represents a target policy. Row positions correspond only within a design. Columns are opponents in the indicated pool. Every cell is the historical mean win score for one matchup, using 1 for a win, 0.5 for a draw and 0 for a loss. Snake 3v3, both GRF designs and Olympics Integrated use samples selected separately from the complete matrices in Table S7, with the first ten retained matches per matchup. The two GRF designs share target policies. For Reversi and Olympics Football, the candidate pools and references were drawn from the corresponding complete matrices. The [structure checks](structure/README.md) verify these matches.

To prepare the portable tables, we retained the scores, permuted target rows together within each design and ordered columns separately for each pool by their score vectors. There are no identity or date fields. The source ordering cannot be read as chronology from this file.

The script weights opponents equally. It rounds each target mean to 12 decimal places and assigns midranks to ties. Spearman correlation is the Pearson correlation of the resulting ranks. In the output, O and N denote the two candidate pools, R the separate reference and T the target set. The columns k, T and R give the corresponding pool and set sizes.

* **Direct agreement.** Compare O with N. A strict reversal means a pair of targets exchanged order. The denominator counts pairs untied in both pools. Pairs tied in exactly one pool and pairs tied in both are reported separately.
* **Reference agreement.** Subtract the O versus R correlation from the N versus R correlation. A positive value favors the recent pool for this reference. A different order alone does not identify which ranking is preferable.
* **Sensitivity.** For the three-opponent designs, remove one opponent from one candidate, one from each candidate, or one target from all rankings. For GRF with five opponents per pool, run the balanced opponent deletion. Rerank after each deletion, retaining the reference opponents. Differences below 1e-10 in absolute value count as ties. The reported ranges span the tested deletions.
* **Reference membership.** Run `python3 reference_deletions.py` to vary the held-out opponents in all six designs (Table S2). Keep both candidates and all target rows fixed. See the [results and column definitions](ranking/README.md#held-out-reference-deletions).

For example, with five opponents per GRF pool, the older pool has slightly higher reference agreement, yet the recent pool leads in 19 of 25 balanced deletions. These overlapping cases describe sensitivity within a fixed sample.

## 2. Was disagreement present from the start?

Paper Table 4 shows direct change under empirical payoffs when all new opponents are eligible. Use `python3 reading_checks.py` for these rows. Figure 4 shows how much the measurements change when cyclic payoffs and admission vary.

`data/replay.csv` holds the primary replay summaries for eight environments. Each row represents one environment, cyclic residual amplitude a and admission probability q. Each factor takes values 0.5 and 1. For each condition we averaged paired draws within windows and then averaged windows equally within each environment. The file stores these means to 12 decimal places. Each of the four rows for an environment uses the same windows. Count the 77 windows once.

Initial and final loss are each one minus the Spearman agreement between the frozen pool ranking and the reference ranking at that endpoint. Turnover is the fraction of final reference opponents absent at the start. Increasing q changes eligibility for admission. The realized turnover also depends on which eligible versions enter the reference.

For each condition compute growth A as final loss minus initial loss. For the main effect of a, subtract half amplitude from full amplitude at each q and average the two differences. Compute the effect of q analogously. For the interaction, subtract the effect of q at half amplitude from the effect of q at full amplitude. The last row averages environments equally.

A positive contrast on A can reflect faster divergence or less convergence. Use the signs of A itself to tell the two situations apart. Results describe the specified retrospective replay. The supplied summaries start after the simulation and exclude the individual draws, calendar windows and original payoff records.

## 3. Did the same policy revision look different under two references?

`data/revision_totals.csv` pools the same 19 users across six environments by the sign of their paired gap. Each user contributes one earlier and later policy pair. Compute the later score minus the earlier score once against that user's shared registered opponent versions and once against the opponents encountered by each version. Both changes are in percentage points. The paired gap is the first change minus the second.

For each direction, the two change totals are rounded to four decimals after aggregation. To recover the user-weighted means, add the totals across rows and divide by the total number of users. The counts distinguish a higher change on the fixed panel from a positive change on that panel. A smaller loss is also a higher change.

The [direction counts](panels/directions.csv) break down the nine observed declines and ten observed gains in Figure 5. Sixteen first-to-last comparisons retained their direction, two declines became gains and one gain became a decline. Run `python3 panels/run.py` to cross-check them against these totals.

The absolute gaps in the source sample are nonzero and untied. The table stores the sum of their ranks in each direction. The exact two-sided signed-rank calculation enumerates subset-sum counts for ranks 1 through 19. It uses the smaller rank sum, 26, and the symmetry of the null sign distribution. This is the unadjusted paired-gap test. It assumes independent, symmetric differences under the null. Some users share opponents, which limits the independence assumption.

## Scope and reuse

The files contain no user, submission or task identifiers, personal endpoints, individual timestamps or credentials. They retain matchup matrices, paired ranks, rounded within-user changes and centered panel deviations. The first and last submissions in a pair need not be consecutive. See the paper for sample selection and interpretation. For alternative ranking rules and bootstrap checks, see the ranking module. The replay module starts with the historical matrices and reconstructs all four conditions. Service log extraction and user selection remain outside the package.

For use on another benchmark, supply matched rectangular score matrices to `midranks`, `rho` and `difference` in `run.py`. Choose the reference population and ranking rule before comparing candidate pools. Retain missing-match information separately and restrict these matrix calculations to fully observed comparisons. The bundled reference output applies only to the supplied examples.
