# Platform activity and submission counts

For Figure 2, `python figures/figure2.py` plots the age of submissions in the platform snapshots. The [timing audit](../../tests/service.py) and [coverage checks](../../tests/evidence.py) cover service feedback. The weekly comparison below uses a separate series of submission counts.

## Weekly counts

From the repository root, run `python experiments/platform/run.py` with the Python standard library. Each row in [weeks.csv](../../data/platform/weeks.csv) covers one full calendar week.

* `week` numbers the consecutive weeks starting on Monday, March 1, 2021 and ending on Sunday, July 26, 2026 in local time (UTC+8).
* `event_days` counts days covered by at least one interval on the archived competition calendar. The calendar has 55 intervals. The first and last days count. Overlaps count once per day. We use calendar coverage across the service, irrespective of environment.
* `submissions` counts regular submission records by creation date, across the service. Separate tournament tables are excluded. Weeks without submissions or registrations remain in the sample.

The first and last partial weeks of the regular submission history contain nine and one submissions, respectively. The 282 full weeks include 34,379 of 34,389 submissions. Forty-four full weeks have no submissions.

The main comparison groups weeks by whether they overlap at least one competition day. Average weekly counts are 174.7 in 182 overlapping weeks and 25.8 in the other 100. The script repeats the comparison using at least four or seven covered days and tabulates the original contrast by the year in which the Monday falls. This is a fresh calculation using explicit calendar boundaries. It supersedes an earlier weekly aggregate whose grouping rules could not be fully recovered.

The weekly totals permit recalculation of the means, ratios and sensitivity checks. Recreating the inputs from individual uploads and the event schedule requires the underlying source records. An event on the calendar does not establish a submission's participation. Platform activity and the distribution of competitions vary by year. There were no nonoverlapping weeks starting in 2022, and mean counts were lower in overlapping weeks in the partial 2026 sample. The pooled difference is descriptive.
