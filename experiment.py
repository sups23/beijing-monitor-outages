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
