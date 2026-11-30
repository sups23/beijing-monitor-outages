"""Frozen protocol for Beijing's 2015 retrospective outage experiment."""

from datetime import datetime
from statistics import fmean

from station_coverage import ABSENT, HOUR

START = datetime(2015, 1, 1)
SPLIT = (datetime(2015, 7, 1) - START) // HOUR
LENGTHS = (1, 3, 6, 12, 24)
SEED = 501


def observed(value):
    return value is not ABSENT and value is not None


def select_stations(training):
    """Input series contain calibration hours only."""
    target = min(training, key=lambda s: (-sum(map(observed, training[s])), s))
    donors = {}
    for name, values in training.items():
        if name != target:
            donors[name] = sum(observed(t) and observed(d)
                               for t, d in zip(training[target], values, strict=True))
    ranked = sorted(donors, key=lambda s: (-donors[s], s))
    return target, ranked[:2]


def calibrate(target, donor):
    pairs = [(t, d) for t, d in zip(target, donor, strict=True) if observed(t) and observed(d)]
    t_mean = fmean(t for t, _ in pairs)
    d_mean = fmean(d for _, d in pairs)
    slope = sum((t - t_mean) * (d - d_mean) for t, d in pairs) / sum((d - d_mean)**2 for _, d in pairs)
    return t_mean - slope * d_mean, slope


def candidate_starts(target, donor, split):
    """Yield every possible onset and its coverage eligibility."""
    for start in range(split + 1, len(target) - 24):
        valid = (all(map(observed, target[start - 1:start + 25])) and
                 all(map(observed, donor[start:start + 24])))
        yield start, valid


def select_starts(candidates, split, seed=SEED):
    from collections import defaultdict
    from random import Random

    blocks = defaultdict(list)
    for start, valid in candidates:
        if valid:
            blocks[(start - split) // 168].append(start)
    rng = Random(seed)
    for block in blocks.values():
        rng.shuffle(block)
    used = set()
    starts = []
    while blocks:
        for week in list(blocks):
            block = blocks[week]
            start = block.pop()
            span = range(start - 1, start + 25)
            if used.isdisjoint(span):
                starts.append(start)
                used.update(span)
            if not block:
                del blocks[week]
    return sorted(starts)


def reconstruct(left, right, donors, calibration):
    intercept, slope = calibration
    length = len(donors)
    interpolated = [left + (right - left) * step / (length + 1) for step in range(1, length + 1)]
    transferred = [intercept + slope * d for d in donors]
    return interpolated, transferred


def mae(predictions, truths):
    return fmean(abs(p - y) for p, y in zip(predictions, truths, strict=True))
