# AI assistance and analysis decisions

## Scope

OpenAI Codex assisted with study design, programming, inspection of historical summaries, drafting, translation, typesetting and plot code. This included suggesting how to separate initial ranking disagreement from subsequent change, varying cyclic amplitude and admission jointly, checking deletion sensitivity, resampling fixed opponents and comparing full-history and window-specific decompositions. The current revision used the GPT-6-based Codex assistant. A build-level identifier for the earlier sessions was not retained. The tool did not play the matches or supply observed match outcomes.

The plots were constructed in Python from study records and numerical summaries. Figure 1 uses drawing primitives and two examples from the archive. Figure 3 uses matrix estimates and reconstructed two-block rankings from paired Elo changes. All five figures use code and study data. No AI image generator supplied the illustrations.

## Study decisions and verification

This public note summarizes the decisions that affected the reported analyses. Private correspondence and review exchanges are omitted.

### Distinguishing two factors

An initial five-environment comparison concerned the response to changing a pool. A subsequent temporal design measures change from baseline on fixed targets. The eight replay environments follow the eligibility conditions in the appendix. The two factors are the amplitude of the estimated cyclic residual and the admission probability for dated arrivals. A replay simulates choices on recorded payoff matrices. It cannot identify causal shares in the operation of the service.

### Small comparison sets

The implementation deletes targets across all rankings together. It also deletes a candidate opponent from one or both pools, retaining the reference opponents. Target bootstrap intervals are conditional on the selected pools. The analysis records ties and reversals separately.

### Panel choice and population coverage

The panel diagnostic fixes the same revision pairs while drawing three registered opponents per user. The competition-window calculation excludes versions submitted during linked events and compares the result with removing the same number of versions without using event dates.

### Direct change and decomposition sensitivity

The direct comparison uses empirical payoffs and full newcomer eligibility. The sensitivity calculation recomputes the decomposition using only versions submitted by the end of the window. Both calculations use historical match aggregates. The time restriction concerns policy membership in the decomposition.

### Additional sensitivity checks

The additional checks group direct changes by window length in the two examples and restrict the three-anchor comparison to environments labeled competitive in the platform catalog. The duration check uses the existing paired conditions. The panel check was recomputed from the restricted registry and endpoint data. The package reports a rounded pooled gap and counts for that restriction.

### Interpreting score declines

We grouped the main revision pairs by the sign of the change against encountered opponents. For each group we compared that change with the change on the registered panel. We checked all 19 change pairs against the endpoint data used for Figure 5. This descriptive breakdown reuses the original matches and introduces no subgroup test. The package includes six counts and the rounded changes underlying the plot.

For the same pairs we also checked how the breakdown changes when all shared opponents qualify. Codex assisted with reconciling the grouped counts from the restricted records, the pooled score changes and the archived count of paired gaps that changed sign. The offline check uses a table of direction counts and two panel summaries. These aggregates allow readers to check how many panel gains became losses or vice versa in each group. Checking individual histories or reconstructing the lists of shared opponents requires restricted records.

### Choosing evidence for the main text

The revision uses the largest absolute rank movement in Snake to illustrate how scores and ranks can move in opposite directions. The same policy versions were compared under both pools. The direct replay table uses all eight eligible environments. Gobang and Delivery illustrate the extremes of the observed mean change, chosen after inspection. For revision pairs we also report the same contrast rearranged by endpoint. These summaries reuse existing data.

### Rankings and within-user progress

Codex helped connect the common-opponent identity to comparisons of revisions. The verification script checks the identity on the archived replay matrices and illustrates the additive limit with a constructed example. For the empirical results, it cross-checks the released panel transitions and summaries of environment omissions. The illustration uses no user data and makes no causal attribution for the observed gaps.

### Explaining the reference ranking

Codex helped articulate the comparison that holds candidate rankings fixed and changes the reference rule. The paper and appendix use the existing Snake 3v3 estimates.

### References and document layout

Codex assisted with checking author lists and publication metadata, matching claims to their sources, and preparing the cross-page introduction. The references to this archive point readers to the coverage audit and the code for comparing ranking rules. These edits did not change the experimental inputs or results.

### Comparing agreement over equal durations

Codex assisted with revising the account of the framework, separating retrospective comparisons from planned deployment, and preparing a check of the Delivery and Olympics Integrated example. The check in `experiments/aging/matched_durations.py` uses existing replay windows and groups them by duration. It compares final disagreement with change since selection. Windows can reuse policies.

### Reconstructing the evidence for this release

Codex assisted in translating the eligibility rules into analysis code, checking the recorded outcome field and designing sensitivity checks. The reconstruction replaced two historical summaries for which original sample membership could not be recovered. See [changes and corrections](changes.md). The two-block analysis was already a secondary comparison before its use in Figure 3.

* Figure 3 combines a matrix projection with shared-version ranks from two consecutive blocks. Checks cover three update rates and each single-environment omission.
* The period analysis compares rankings under equal weights per opponent, equal weights per period and exclusion of the tested cohort. The Integrated example was selected after examining the results. All environments and both thresholds are reported.
* In the event analysis, the control sample size is recomputed for each boundary rule. The Snake replay check separately tests whether changes to the full matrix reach comparisons of target policies.
* The fixed-opponent analysis holds selected versions and opponents fixed when checking the scoring field. The methods assess agreement within the observed samples.

### Reference sensitivity and worked examples

Codex suggested checking the membership of the held-out reference separately from the candidate pools during a retrospective review. The analysis fixes the targets and both candidate pools, omits each reference opponent once and recomputes the reference ranking and both correlations. It reports all six designs. A separate check omits one target at a time from the period comparison while holding the lists of 15 older and four recent opponents in Integrated fixed. The choice of Integrated followed inspection of the original results. Both checks use the same archived scores as the original comparisons. Independent rank calculations and release tests verify the deletion counts, ranges and signs.

Codex also helped organize the repository, integrate the worked examples and separate the inputs, experimental code, figure scripts and tests. The examples recompute a tie in Integrated, deletions in GRF and alerts triggered by a drop of at least ten percentage points. The threshold is illustrative. The outputs can be checked with the published matrices and rounded paired changes.

These analyses are retrospective. Human decisions about study design and interpretation remain the authors' responsibility. The software did not supply observed outcomes. This public methods note describes the tool, its role and validation procedures. It excludes private conversations.
