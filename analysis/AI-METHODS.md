# AI assistance and analysis decisions

## Scope

OpenAI Codex assisted with study design, programming, inspection of historical summaries, drafting, translation, typesetting and plot code. This included suggesting how to separate initial ranking disagreement from subsequent change, varying cyclic amplitude and admission jointly, checking deletion sensitivity, resampling fixed opponents and comparing full-history and window-specific decompositions. The current revision used the GPT-6-based Codex assistant. A build-level identifier for the earlier sessions was not retained. The tool did not play the matches or supply observed match outcomes.

The plots were constructed in Python from study records and numerical summaries. Figure 1 uses drawing primitives and two examples from the archive. Figure 3 uses the precomputed cross-period Elo summaries and the matrix estimates. The publication files contain no generated image assets.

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

### Connecting pool choice to aging

We clarified the two comparisons by specifying what stays fixed in each. We selected Delivery and Olympics Integrated after inspecting the replay table to illustrate how a larger final gap can coincide with convergence. We calculated coverage for the existing example in Figure 1 and checked the aggregate results with all shared opponents. These examples draw on the same study data.

### Revisiting the archival comparisons

Assistance included checking recorded match scores, distinguishing a first-to-last comparison from a single update, and developing a separate Elo check. The archived inputs report a sample size and a correlation per environment but give no reproducible time split. For the new check, the most recent 5,000 eligible matches were divided into equal blocks in task-number order. Ratings restart in each block. The analysis uses three update constants and is explicitly separate from the archived correlations. We also reconstructed Figure 5 from rounded score changes and the resampling distribution from centered within-panel changes.

The timing check for competitions uses complete calendar weeks and includes inactive weeks. Earlier records lacked a fully specified global week selection rule. The updated comparison uses only the explicit week definition and reports the variation by calendar year in the corresponding module.

The check against the database was developed after inspecting discrepancies. Requiring standard outcome labels on both sides reproduces the recorded counts and scores on the registered matchups. A second calculation uses match totals even when the labels are nonstandard. We report the count discrepancies and their impact on the aggregate comparisons in Section 8 of the appendix.

### Reporting sensitivity to environment selection

We checked the existing Figure 3 calculation and identified the omitted environments at the endpoints of its range. The script now verifies both endpoints and the direction of all twelve estimates. This reporting change leaves the inputs and the separate two-block Elo check unchanged.

### Interpreting the replay and paired changes

After reviewing the existing results, Codex helped select Olympics Football to illustrate the distinction between a change over time and the response of that change to cyclic amplitude. We compared the direct and marginal contrasts on the same windows. Codex also helped calculate the median absolute difference between two estimates of progress for revisions with the same direction of change. We used the rounded changes from Figure 5 and checked the group sizes against the archived counts. This descriptive subset was selected after inspecting the results. The two checks use existing data and add no new hypothesis tests.

### Describing non-transitivity

Codex helped clarify the difference between non-additive payoff margins and cycles of wins, standardize the names of the evaluation environments, and check the two endpoints for Olympics Football at full admission. These examples use the existing paired replay. The plotted label in Figure 3 was updated by the analysis code.

### Rankings and within-user progress

Codex helped connect the common-opponent identity to comparisons of revisions. The verification script checks the identity on the archived replay matrices and illustrates the additive limit with a constructed example. For the empirical results, it cross-checks the released panel transitions and summaries of environment omissions. The illustration uses no user data and makes no causal attribution for the observed gaps.

### Checking the evidence behind the contributions

Codex assisted with cross-checking the text against the six candidate-pool comparisons, the eight environment means and the 19 pairs of revisions. The structure script checks that the last two comparisons in Table 2 use subsets of the matrices in Table S7. The archived Elo summaries and the consecutive-block rank pairs are checked separately. These checks use existing inputs. No new matches or statistical tests were added.

### Connecting the protocol to the findings

Codex helped revise the paper and replication guide to explain which comparisons support each decision in Table 1. It distinguished the protocol for future use from the retrospective studies on Jidi. The analysis uses the same archived inputs. No new experimental observations were collected.

### Explaining the reference ranking

Codex helped articulate the comparison that holds candidate rankings fixed and changes the reference rule. The paper and appendix use the existing Snake 3v3 estimates.

### The two requirements of continuous evaluation

Codex helped compare drafts and revise the description of community renewal, ranking relevance and comparisons across policy versions. The illustrative change of ranking rules remains in the controlled study. All analyses use the same archived inputs.

### References and document layout

Codex assisted with checking author lists and publication metadata, matching claims to their sources, and preparing the cross-page introduction. The references to this archive point readers to the coverage audit and the code for comparing ranking rules. These edits did not change the experimental inputs or results.

### Comparing agreement over equal durations

Codex assisted with revising the account of the framework, separating retrospective comparisons from planned deployment, and preparing a check of the Delivery and Olympics Integrated example. The check in `replay/matched_durations.py` uses existing replay windows and groups them by duration. It compares final disagreement with change since selection. Windows can reuse policies.

### Checking the baseline and the selection of the opening example

Codex assisted with explaining the distinction between the cross-environment comparison and the within-cohort replay. It added checks for the unchanged baseline across admission levels and for the absolute rank displacement of the opening example. These checks use the same archived data and draw plans.

## Checks and limits

The numerical checks use aligned targets across candidate and reference pools, verify the stored cell counts and the joint validity of all paired conditions, and compare computed results with frozen outputs. A separate calculation on the archived inputs checked the end-of-window submatrix intervention across six plans. Plot code and numerical inputs for all five figures are included. Figure 5 uses rounded changes. The package excludes absolute endpoint scores and personal histories.

These records document the use of assistance. Responsibility for scientific interpretation, provenance, permission to share the data and final publication rests with the authors.
