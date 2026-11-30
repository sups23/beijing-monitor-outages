# Frozen before reconstruction scores

Use 2015 observations as recorded in the source clock. Fit on January–June and evaluate July–December. Select the target by training coverage, two donors by paired training coverage, and break ties alphabetically. Fit intercept and slope by ordinary least squares on observed training pairs.

Use seed 501. Make a fixed pool of test starts with complete target hours from one hour before through 24 hours after onset and complete primary donor hours at offsets 0–23. Shuffle eligible starts within each seven-day block anchored at July 1. Visit blocks in round-robin order, retaining a start only when its complete 26-hour span is disjoint from previously accepted spans. Stop when all eligible starts have been visited. Start times are sampled without reference to concentration values.

Score both methods at lengths 1, 3, 6, 12 and 24 on the same starts. For the backup comparison, keep starts with both donors visible throughout the 24-hour period. Main summaries weight each outage equally. Show per-week differences, two-week averages and leave-one-week-out changes, keeping nested masks together. Select the largest positive and negative 12-hour differences for trace inspection. Mark high-pollution episodes when any of the 24 revealed target values reaches the 90th percentile of January–June target values (nearest rank). Use this definition only to describe errors after scoring.

This protocol was specified by Codex before running model scores. Suprav has yet to independently review or interpret the results.
