# Changes in the 1.3.0 paper companion

This version extends [1.2.0](https://github.com/AliceBruce/jidiplatform/tree/24b402ace7d6b0c8740a56ad9bb127b443092fcb) using the same derived data. The [protocol](PROTOCOL.md) now links the reference population, its weights and its membership to the choice of pool.

* **Table S2 and Appendix Section 6.1.** Under mean scoring, remove one held-out opponent at a time. We report the range of the recent pool's lead and counts of recent leads, ties and older leads in each design. The release includes all 136 checks across six designs.
* **Table S9.** With the two opponent lists fixed, the preferred cohort in Integrated switches from older to recent under equal period weights in all 20 leave-one-target-out comparisons. The [period analysis](analysis/periods/README.md) preserves the original S9 and coverage outputs.
* **Verification.** Both checks run in quick and full modes. The full run additionally checks the results against public scores using a separate implementation. Only calculated outputs are written to the ignored output directory.

### From the working snapshot to the v1.3.0 tag

The [earlier snapshot](https://github.com/AliceBruce/jidiplatform/tree/e41028dcba063c3fd6e6b83ab3c49cc12a72e977) already reported version 1.3.0 but had no release tag. The formal release adds [worked examples](check_examples.py) for Sections 4, 6 and 7, runs them in both quick and full checks, and updates the replication guide in Appendix Section 5. The data and original estimates are unchanged. Use the v1.3.0 tag to identify the complete package.

## Earlier changes in 1.2.0

Version 1.2.0 superseded [the public 1.0.0 snapshot](https://github.com/AliceBruce/jidiplatform/tree/21891cf8030d3f09d0ab3ed7b654319dde63c7e2). Version 1.1.0 was an intermediate local build. The current [appendix](appendix.pdf) and [evidence index](analysis/EVIDENCE.md) describe each calculation and its starting data.

## Reconstructed comparisons

* **Figure 3 and S11.** The earlier summary gave a cross-environment rank correlation of −.196. The original membership, time split and match order could not be reconstructed from that summary. We use the consecutive-block check previously reported in S11. Its coefficient is −.294 at K = 32. The samples differ. This change does not measure a time trend. At K = 64, omitting Reversi gives +.009.
* **Original period table, now S9.** The archived correlations lacked recoverable membership and missing-pair rules. We rebuilt the comparison using explicit eligibility and coverage conditions. For later GRF targets the previous older/recent correlations with the pooled ranking were .918/.693. With the new selection and at least one match per pair they are .785/1.000. Membership, coverage and reference weights can all affect agreement. These descriptive comparisons motivated the separate, equal-sized candidate pools and held-out reference in Table 2.
* **New check on reference weights.** In Integrated the two cohorts contribute 15 and four opponents. Giving every opponent the same weight favors the older cohort (.968/.809). Giving each period half the weight favors the recent cohort (.884/.927) on the same matches. S9 reports both plus exclusion of the tested cohort. The ten-match comparison is unavailable in Integrated and Snake 3v3.

## Corrections and scope

* **Original controlled Table 3, now Table 2.** In GRF with five opponents per pool the newer pool's agreement was corrected from .976 to .958. The older pool gives .970. The original six- and twelve-month labels for GRF designate designs with actual median submission gaps of 456 and 495 days. The time gap does not vary in isolation. S10 shows that changing the ranking rule can change the preferred pool.
* **Paired changes.** The 90-day interval describes an anchor's first to last recorded match. Only two of the 19 main users and three of the 36 in the expanded sample had at least 90 days between submissions. We correct the earlier description of the sample. The analysis compares revisions against the same reference opponents for each user.
* **S7 and outcome checks.** The main outcome is the recorded result. The legacy extraction also used different record filters. For each event boundary rule we now recompute the equal-size random comparison at its own retained size. Excluding the final day changes the number outside the matched range from four to three of nine, with the same seven drops and two increases. Only Snake 3v3 changes its classification. The Snake replay check separately compares the target rows and half-amplitude contrasts under both extraction procedures.
* **Availability.** This snapshot adds coverage masks, centered period scores and paired Elo changes. These are derived inputs. The archive begins after policy selection. It excludes service credentials, individual tasks and their full ordering. Historical commits have a different scope. Use a source archive of the current revision for replication.
