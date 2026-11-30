"""Regenerate the paired historical outage experiment from the pinned UCI input."""

import csv
import json
from collections import Counter, defaultdict
from itertools import groupby
from math import ceil
from pathlib import Path
from statistics import fmean

from experiment import (HOUR, LENGTHS, SEED, SPLIT, START, calibrate, candidate_starts,
                        mae, observed, reconstruct, select_starts, select_stations)
from station_coverage import load_year


def stamp(index):
    return (START + index * HOUR).isoformat(timespec="hours")


def table(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def summarize(rows):
    return dict(episodes=len(rows),
                interpolation_mae=fmean(r["interpolation_mae"] for r in rows),
                donor_mae=fmean(r["donor_mae"] for r in rows),
                difference=fmean(r["difference"] for r in rows))


def audit_missing(target, donor, candidates, starts, out):
    by_month = defaultdict(Counter)
    for i in range(SPLIT, len(target)):
        counts = by_month[stamp(i)[:7]]
        counts["hours"] += 1
        counts["missing_target"] += not observed(target[i])
        counts["missing_donor"] += not observed(donor[i])
        counts["both_missing"] += not observed(target[i]) and not observed(donor[i])
    for i, valid in candidates:
        counts = by_month[stamp(i)[:7]]
        counts["possible_starts"] += 1
        counts["eligible_starts"] += valid
        counts["ineligible_starts"] += not valid
    for i in starts:
        by_month[stamp(i)[:7]]["sampled"] += 1
    table(out / "monthly_coverage.csv", [dict(month=m, **c) for m, c in by_month.items()])
    gaps = []
    for missing, run in groupby(range(SPLIT, len(target)), key=lambda i: not observed(target[i])):
        if missing:
            indices = list(run)
            gaps.append(dict(start=stamp(indices[0]), hours=len(indices),
                             donor_visible_hours=sum(observed(donor[i]) for i in indices),
                             touches_evaluation_edge=indices[0] == SPLIT or indices[-1] == len(target)-1))
    table(out / "natural_target_gaps.csv", gaps)


def period_summaries(rows, width):
    grouped = defaultdict(list)
    for row in rows:
        grouped[(row["hours"], row["week"] // width)].append(row)
    return [dict(hours=length, period=period, **summarize(group))
            for (length, period), group in sorted(grouped.items())]


def run(archive, out):
    out.mkdir(exist_ok=True, parents=True)
    data = load_year(archive, 2015)
    training = {s: series[:SPLIT] for s, series in data.items()}
    target, donors = select_stations(training)
    models = {d: calibrate(training[target], training[d]) for d in donors}
    train_values = sorted(x for x in training[target] if observed(x))
    threshold = train_values[ceil(0.9 * len(train_values)) - 1]
    y = data[target]
    primary, backup = donors
    candidates = list(candidate_starts(y, data[primary], SPLIT))
    starts = select_starts(candidates, SPLIT)
    audit_missing(y, data[primary], candidates, starts, out)
    manifest = dict(seed=SEED, train_start=stamp(0), test_start=stamp(SPLIT),
                    test_end_exclusive=stamp(len(y)), target=target, primary=primary, backup=backup,
                    model_intercept_slope=models, high_pollution_threshold=threshold,
                    units="µg/m³", parent_blocks=len(starts))
    (out / "run.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    rows = []
    for s in starts:
        common = all(map(observed, data[backup][s:s+24]))
        for d in donors if common else [primary]:
            for n in LENGTHS:
                a, b = reconstruct(y[s-1], y[s+n], data[d][s:s+n], models[d])
                truth = y[s:s+n]
                baseline, transfer = mae(a, truth), mae(b, truth)
                rows.append(dict(start=stamp(s), index=s, week=(s-SPLIT)//168, hours=n,
                                 left_boundary=stamp(s-1), right_boundary=stamp(s+n),
                                 donor=d, common_support=common, high=max(y[s:s+24]) >= threshold,
                                 interpolation_mae=baseline, donor_mae=transfer,
                                 difference=transfer-baseline))
    table(out / "episode_errors.csv", rows)
    principal = [r for r in rows if r["donor"] == primary]
    table(out / "main_table.csv", [dict(hours=n, **summarize([r for r in principal if r["hours"] == n]))
                                   for n in LENGTHS])
    common_rows = [r for r in rows if r["common_support"]]
    table(out / "donor_sensitivity.csv",
          [dict(donor=d, hours=n, **summarize([r for r in common_rows if r["donor"] == d and r["hours"] == n]))
           for d in donors for n in LENGTHS])
    for width in (1, 2):
        table(out / f"period_{width}w.csv", period_summaries(principal, width))
    weeks = sorted({r["week"] for r in principal})
    table(out / "week_omission.csv",
          [dict(omitted_week=w, hours=n, **summarize([r for r in principal if r["week"] != w and r["hours"] == n]))
           for w in weeks for n in LENGTHS])
    episodes = [r for r in principal if r["hours"] == 12]
    traces = []
    for key, row in [("donor_win", min(episodes, key=lambda r:r["difference"])),
                     ("baseline_win", max(episodes, key=lambda r:r["difference"]))]:
        s = row["index"]
        a,b = reconstruct(y[s-1], y[s+12], data[primary][s:s+12], models[primary])
        for offset in range(12):
            traces.append(dict(example=key, start=stamp(s), offset=offset, target=y[s+offset],
                               interpolation=a[offset], donor_prediction=b[offset]))
    table(out / "examples.csv", traces)


if __name__ == "__main__":
    run(Path("data/uci-501.zip"), Path("results"))
