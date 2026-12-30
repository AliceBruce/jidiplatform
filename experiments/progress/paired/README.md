# Reconstructing Figure 5 and resampling registered panels

Run from the repository root. The first command needs only the Python standard library. The second also exports Figure 5 in PDF and SVG under `outputs/figures/`.

```sh
python experiments/progress/paired/rebuild.py --no-figure
python experiments/progress/paired/rebuild.py
python experiments/progress/paired/rebuild.py --no-figure --fresh-seed 32
```

[changes.csv](../../../data/progress/paired/changes.csv) contains the two coordinates shown for each revision in Figure 5, in percentage points, rounded to 0.01. The script reconstructs the means, six direction counts, signed-rank test and leave-one-revision-out ranges. Rounding preserves the direction counts, absolute-gap rank order and reported two-decimal means. The overview in [sizes.csv](../../../data/progress/paired/sizes.csv) counts registered opponents for the 36 revisions in the archived registry. Applying the five-opponent minimum gives the 19 main pairs.

To reproduce the comparison for users whose changes agreed in direction, run `python tests/interpretation.py` from the repository root. Keep each row of [changes.csv](../../../data/progress/paired/changes.csv) where the product of the encountered and registered-panel changes is positive. For 13 of the 16 retained users the registered panel shows a larger gain (eight) or a smaller loss (five). These counts agree with the [archived direction counts](../../../data/progress/directions.csv). For each retained user take the absolute difference between the two changes. The eighth and ninth sorted differences are 10.46 and 11.46 percentage points, giving a median of 10.96 from the rounded coordinates. The result describes users selected by the observed signs of both changes. The signed-rank test uses all 19 pairs.

[centered.json](../../../data/progress/paired/centered.json) contains 19 lists of within-panel deviations. Each value is the change against one registered opponent minus the mean change on that panel, rounded to 0.01 percentage points. The lists follow the sampling order, independent of the figure's sort by paired gap. They omit the panel means. There are no keys joining the two files.

For each draw, sample three distinct entries from each list. Average the three deviations and then average those quantities over all 19 panels. Adding the overall mean panel change from [the pooled sums](../../../data/progress/sets.csv) gives the replicate mean. This works because each revision has equal weight, whatever its panel size. The original run used the same Python random stream for four preceding bootstrap analyses, so the script advances the stream before drawing. A fresh seed starts an independent stream.

The original two limits use the nearest order statistics in [10,000 archived means](../../../data/progress/panel_means.csv). The centered calculation reproduces both limits at the paper's precision. Rounded deviations can change individual means by up to 0.005 percentage points, plus rounding of the archived totals and comparison values. The resampling conditions on the original revision pairs and eligible registered opponents.

The release includes no dates, account names, environment membership for individual revisions, version keys, absolute scores or match histories. It supports recalculation from rounded score changes and within-panel deviations. Verifying original matches, eligibility, common-opponent membership or environment-specific reanalyses requires additional source data. Treat distinctive numerical patterns with care.
