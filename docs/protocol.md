# Reusing the Jidi benchmark protocol

See the [technical appendix](../appendix.pdf) for definitions and the [installation instructions](../README.md) for the complete run.

## Apply the protocol to a historical cohort

Can a fixed pool still represent the intended opponent population as new policies arrive? Hold the targets fixed when selecting a pool (F1–F2) and tracking its agreement with an evolving reference (F3). For a contributor asking whether a revision helped, hold the opponents fixed across the two versions (F4). The paper's Table 1 and Section 7.1 connect these comparisons to the three decisions below.

Run commands from the repository root. Use [the interpretation checks](../tests/interpretation.py) to inspect the Football and Figure 5 examples and [the duration comparisons](../experiments/aging/matched_durations.py) for Table S3. Both run as part of the complete reproduction.

| Decision | Worked example | Reuse the evidence |
|---|---|---|
| Choose a ranking pool (F1, F2) | Distinguish ties from reversals in GRF. See Appendix Section 2 and Table S2. | [Rerank the same targets](../experiments/ranking/README.md) and compare each candidate pool with the same reference. Table S10 shows what changes if you rescore the reference too. |
| Reassess a frozen pool (F3) | Distinguish the final gap from the change since selection in Delivery and Olympics Integrated at each duration. See Appendix Section 3 and Tables S3–S4. | [Draw new pools](../experiments/aging/README.md) while preserving arrival order. Vary admission and cyclic amplitude separately. Compare the change in disagreement with the gap at selection. |
| Report progress (F4) | Reproduce the first and sixth rows of Figure 5 and the median absolute difference among users whose two estimates agree in sign. See Appendix Section 4 and Tables S5–S6. | [Compare rules for choosing fixed reference opponents](../experiments/progress/README.md) using grouped counts. Use the rounded changes for the registered anchors to compare decisions at a chosen loss threshold. Rebuilding expanded sets for individual users requires restricted records. |

For prospective monitoring, fix the weighting rule and keep the agreement published at selection. If the rule changes, record a new baseline. At each checkpoint, score the frozen pool, the initial reference and the current reference on the same targets with one set of payoff estimates using only results available by then. Compare both agreements to isolate changes in reference membership. The replay is retrospective and can use later matches. Appendix Sections 3.1 and 5 explain the distinction.

For worked examples from Sections 4, 6 and 7, run [`python check_examples.py`](../check_examples.py) from the repository root. Compare the effects of changing a target and changing an opponent, then check how the same loss threshold classifies the 19 revisions under the two evaluations.

## Which opponents should define the reference?

1. Specify the population before inspecting the candidates. To represent each eligible opponent equally, weight the period means by their opponent counts. To give each period the same influence, take their arithmetic mean. In both cases aggregate scores before ranking. [Table S9](../experiments/ranking/periods/README.md) gives both answers for the same matches.
2. For the controlled comparison, hold out a reference sample disjoint from both candidate pools. Keep target policies, pool sizes and scoring rules fixed. Compare the candidates with one another (F1) and each with the same reference (F2). Keep ties separate from strict reversals.
3. Remove targets, candidate opponents and reference opponents separately. Record how often the recent pool leads, the two correlations tie or the older pool leads. Reversals indicate where to collect more evidence. Treat deletions as sensitivity checks on a shared sample.
4. For Integrated, changing a candidate opponent can reverse the choice. All ten single-reference omissions preserve the older pool's lead. For Reversi, deleting a target gives the recent pool at best a tie. It leads after nine of 25 single-reference omissions. A fresh reference is especially informative in the latter case.

Run `python experiments/ranking/reference_deletions.py` for Table S2 and `python experiments/ranking/periods/periods.py` for S9. The historical Integrated comparison and the controlled study use different cohorts. The former uses all selected opponents to define the reference. The latter holds out a separate sample.

## From the observed association to the replay

Figure 3 compares environments. Figure 4 varies cyclic amplitude within the same groups of policies. The admission probability applies only to later arrivals. In the [replay cells](../tests/expected/aging/cells.csv), group rows by `game`, `baseline`, `days` and `a`. Each of the 154 groups (77 windows at two amplitudes) has identical `L0` at both values of `q`. The two factors can interact in the change from that baseline.

At the environment level, restoring the cyclic component widened all eight mean initial gaps. At the window level, 67 of 77 initial gaps widened. See Appendix Section 3.2 for the distinction and the results under other draw plans.

## Isolating the reference rule

In Snake 3v3, hold the recorded matchups and both candidate rankings fixed. Follow the comparison in Section 2.2 of the appendix. With two-population α-Rank at α = 1 for both candidates, the old pool agrees more closely with a mean-score reference. The recent pool leads with an α-Rank reference. The benchmark maintainer must specify what ranking to reproduce. The script in the [ranking module](../experiments/ranking/README.md) also checks Elo under randomized update orders.

## Scope of the checks

Section 2.3 of the appendix uses the Hodge decomposition in Section 5.2 of the paper (references [1, 7] in the paper). The quick checks verify Eq. (5) on eight replay matrices, illustrate the effect of unequal opponent strength in an additive model and reproduce the Olympics Football comparison in Appendix Section 3.2. The full suite checks Table 4 against regenerated replay output and matches the last two comparisons of Table 2 to the complete payoff matrices in Table S7. The [structure analysis](../experiments/non_transitivity/README.md) uses the same successive blocks for Figure 3 and Table S11. The [evidence index](data-sources.md) lists the data needed for each step.

The package starts from selected cohorts and derived data. It omits raw service histories and identifiers. We identify fixed reference opponents from historical matches. Maintaining seed opponents for future submissions is planned.
