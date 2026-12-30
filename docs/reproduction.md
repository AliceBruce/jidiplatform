# Reproducing the Jidi results

Start with the [installation steps](../README.md#quick-start). Run every command below from the extracted repository root. On Windows, use `py -3.12 -m venv .venv` and replace `python` with `.venv\Scripts\python.exe` in the remaining commands. The analysis needs no database credentials.

| Command | Purpose |
|---|---|
| `python check_examples.py` | Inspect the Integrated tie, GRF omissions and the paired alerts from the public inputs. |
| `python reproduce.py --check-files` | Verify the release file digests in SHA256SUMS. |
| `python reproduce.py --quick` | Check the examples, ranking summaries, period weights, anchor comparisons and archived replay contrasts with the standard library. |
| `python reproduce.py --no-figures` | Recompute the numerical analyses including the replay draw plans. |
| `python reproduce.py` | Run the full study, render five figures and independently compare the results with the paper. |

The main runner uses a fresh directory for every run. It checks the distribution before copying its inputs and saves generated tables and figures in `outputs/` for the last two commands. For a new study, use separate input files and call the relevant module directly. The checks in [tests/expected](../tests/expected/) describe the published inputs.

## Find a result

| Paper | Run a component | Where to look |
|---|---|---|
| Fig. 1, Table 1 | `python figures/figure1.py` | The [workflow inputs](../data/ranking/framework.json) illustrate two distinct comparisons. Table 1 describes the [decision protocol](protocol.md). |
| Fig. 2, Tables S1 and S8 | `python figures/figure2.py`, `python tests/service.py`, `python experiments/platform/run.py` | Submission ages, service summaries and weekly counts. The [catalog](../data/non_transitivity/catalog.csv) lists all environments. |
| Tables 2–3, S2 and S10 | `python experiments/comparisons.py`, `python experiments/ranking/reference_deletions.py`, `python experiments/ranking/run.py` | Check the printed rank comparisons and `outputs/ranking/reference_deletions.csv` for the six designs. |
| Table S9 | `python experiments/ranking/periods/periods.py` | Compare the pooled and equal-period columns of `outputs/periods/s9.csv`. See `coverage.csv` in that directory for unavailable comparisons. |
| Fig. 3, Tables S7 and S11 | `python figures/figure3.py`, `python experiments/non_transitivity/outcome_check.py` | Inspect `outputs/structure/` and `outputs/elo/across_environments.csv`. The two axes use different cohorts. |
| Table 4, Fig. 4 and Tables S3–S4 | `python experiments/aging/run.py`, `python figures/figure4.py` | Compare `outputs/replay/games.csv` with the archived contrasts. The full runner checks the figure inputs against regenerated rows. |
| Fig. 5, Tables S5–S6 | `python figures/figure5.py`, `python experiments/progress/run.py` | Compare [rounded paired changes](../data/progress/paired/changes.csv) with the aggregate and resampling summaries. |

Individual commands expose intermediate results. For the full comparison, [tests/verify.py](../tests/verify.py) connects the analyses and [tests/published.py](../tests/published.py) independently checks the paper's values from the inputs and regenerated tables. The [data dictionary](../data/README.md) gives the unit of analysis. The [evidence index](data-sources.md) explains which upstream selection steps require restricted records.

The five standalone scripts in [figures](../figures/) export to `outputs/figures/`. The manifest in that directory records each input and its SHA-256 digest. For the paper's typography set `LIBERTINE_DIR` to the directory containing `LinLibertine_R.otf` and `LinLibertine_RB.otf`. The fallback is STIXGeneral. PDF metadata and fonts may vary by system.

## Interpreting the comparisons

### 1. Would another pool rank the same policies differently?

Paper Table 2 distinguishes whether a ranking changes from whether it agrees more closely with a held-out population. Table 3 checks whether selections depend on individual targets or opponents. The [ranking module](../experiments/ranking/README.md) covers uncertainty and alternative scoring rules (Table S10).

`data/ranking/ranking.json` contains one object per design. Each has an environment name and three rectangular matrices called `old`, `recent` and `reference`. A row represents a target policy. Row positions correspond only within a design. Columns are opponents in the indicated pool. Every cell is the historical mean win score for one matchup, using 1 for a win, 0.5 for a draw and 0 for a loss. Snake 3v3, both GRF designs and Olympics Integrated use samples selected separately from the complete matrices in Table S7, with the first ten retained matches per matchup. The two GRF designs share target policies. For Reversi and Olympics Football, the candidate pools and references were drawn from the corresponding complete matrices. The [structure checks](../experiments/non_transitivity/README.md) verify these matches.

To prepare the portable tables, we retained the scores, permuted target rows together within each design and ordered columns separately for each pool by their score vectors. There are no identity or date fields. The source ordering cannot be read as chronology from this file.

The script weights opponents equally. It rounds each target mean to 12 decimal places and assigns midranks to ties. Spearman correlation is the Pearson correlation of the resulting ranks. In the output, O and N denote the two candidate pools, R the separate reference and T the target set. The columns k, T and R give the corresponding pool and set sizes.

* **Direct agreement.** Compare O with N. A strict reversal means a pair of targets exchanged order. The denominator counts pairs untied in both pools. Pairs tied in exactly one pool and pairs tied in both are reported separately.
* **Reference agreement.** Subtract the O versus R correlation from the N versus R correlation. A positive value favors the recent pool for this reference. A different order alone does not identify which ranking is preferable.
* **Sensitivity.** For the three-opponent designs, remove one opponent from one candidate, one from each candidate, or one target from all rankings. For GRF with five opponents per pool, run the balanced opponent deletion. Rerank after each deletion, retaining the reference opponents. Differences below 1e-10 in absolute value count as ties. The reported ranges span the tested deletions.
* **Reference membership.** Run `python experiments/ranking/reference_deletions.py` to vary the held-out opponents in all six designs (Table S2). Keep both candidates and all target rows fixed. See the [results and column definitions](../experiments/ranking/README.md#held-out-reference-deletions).

For example, with five opponents per GRF pool, the older pool has slightly higher reference agreement, yet the recent pool leads in 19 of 25 balanced deletions. These overlapping cases describe sensitivity within a fixed sample.

### 2. Was disagreement present from the start?

Paper Table 4 shows direct change under empirical payoffs when all new opponents are eligible. Use `python tests/interpretation.py` for these rows. Figure 4 shows how much the measurements change when cyclic payoffs and admission vary.

`data/aging/replay.csv` holds the primary replay summaries for eight environments. Each row represents one environment, cyclic residual amplitude a and admission probability q. Each factor takes values 0.5 and 1. For each condition we averaged paired draws within windows and then averaged windows equally within each environment. The file stores these means to 12 decimal places. Each of the four rows for an environment uses the same windows. Count the 77 windows once.

Initial and final loss are each one minus the Spearman agreement between the frozen pool ranking and the reference ranking at that endpoint. Turnover is the fraction of final reference opponents absent at the start. Increasing q changes eligibility for admission. The realized turnover also depends on which eligible versions enter the reference.

For each condition compute growth A as final loss minus initial loss. For the main effect of a, subtract half amplitude from full amplitude at each q and average the two differences. Compute the effect of q analogously. For the interaction, subtract the effect of q at half amplitude from the effect of q at full amplitude. The last row averages environments equally.

A positive contrast on A can reflect faster divergence or less convergence. Use the signs of A itself to tell the two situations apart. Results describe the specified retrospective replay. The supplied summaries start after the simulation and exclude the individual draws, calendar windows and original payoff records.

### 3. Did the same policy revision look different under two references?

`data/progress/revision_totals.csv` pools the same 19 users across six environments by the sign of their paired gap. Each user contributes one earlier and later policy pair. Compute the later score minus the earlier score once against that user's shared registered opponent versions and once against the opponents encountered by each version. Both changes are in percentage points. The paired gap is the first change minus the second.

For each direction, the two change totals are rounded to four decimals after aggregation. To recover the user-weighted means, add the totals across rows and divide by the total number of users. The counts distinguish a higher change on the fixed panel from a positive change on that panel. A smaller loss is also a higher change.

The [direction counts](../data/progress/directions.csv) break down the nine observed declines and ten observed gains in Figure 5. Sixteen first-to-last comparisons retained their direction, two declines became gains and one gain became a decline. Run `python experiments/progress/run.py` to cross-check them against these totals.

The absolute gaps in the source sample are nonzero and untied. The table stores the sum of their ranks in each direction. The exact two-sided signed-rank calculation enumerates subset-sum counts for ranks 1 through 19. It uses the smaller rank sum, 26, and the symmetry of the null sign distribution. This is the unadjusted paired-gap test. It assumes independent, symmetric differences under the null. Some users share opponents, which limits the independence assumption.

### Scope and reuse

The files contain no user, submission or task identifiers, personal endpoints, individual timestamps or credentials. They retain matchup matrices, paired ranks, rounded within-user changes and centered panel deviations. The first and last submissions in a pair need not be consecutive. See the paper for sample selection and interpretation. For alternative ranking rules and bootstrap checks, see the ranking module. The replay module starts with the historical matrices and reconstructs all four conditions. Service log extraction and user selection remain outside the package.

For use on another benchmark, supply matched rectangular score matrices to `midranks`, `rho` and `difference` in `experiments/comparisons.py`. Choose the reference population and ranking rule before comparing candidate pools. Retain missing-match information separately and restrict these matrix calculations to fully observed comparisons. The bundled reference output applies only to the supplied examples.
