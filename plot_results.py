"""Create figures using the published analysis tables."""

import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path("results")
CREDIT = "Data: Song Chen, Beijing Multi-Site Air Quality (UCI), CC BY 4.0"


def read(name):
    with (OUT / name).open() as stream:
        return list(csv.DictReader(stream))


def main():
    totals = read("main_table.csv")
    weekly = read("period_1w.csv")
    scores = read("episode_errors.csv")
    import json
    primary = json.loads((OUT / "run.json").read_text())["primary"]
    scores = [r for r in scores if r["donor"] == primary]
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.8), layout="constrained")
    for i, total in enumerate(totals):
        n = total["hours"]
        group = [r for r in weekly if r["hours"] == n]
        left.scatter([i + (int(r["period"]) % 7 - 3) * .025 for r in group],
                     [float(r["difference"]) for r in group], color="#88a8c0", alpha=.8,
                     s=14, label="Weekly mean" if i == 0 else None)
    left.plot(range(len(totals)), [float(r["difference"]) for r in totals], "o-",
              color="#122c45", label="All outages")
    for flag, color, label in [("True","#a74325","High-pollution episode"),
                                ("False","#2c7371","Other episode")]:
        means = []
        for row in totals:
            vals = [float(r["difference"]) for r in scores if r["hours"] == row["hours"] and r["high"] == flag]
            means.append(sum(vals)/len(vals))
        right.plot(range(len(totals)), means, "o-", color=color, label=f"{label} (n={len(vals)})")
    for ax in (left, right):
        ax.axhline(0, color="#666666", linestyle="--", linewidth=1)
        ax.set_xticks(range(len(totals)), [r["hours"] for r in totals])
        ax.set_xlabel("Hidden hours")
        ax.legend(frameon=False, fontsize=8)
    left.set_title("Variation across 27 test weeks")
    right.set_title("Mean by 24-hour peak")
    left.set_ylabel("Donor MAE − interpolation MAE (µg/m³)")
    fig.suptitle("Reconstructing Dingling PM₂.₅ with Shunyi, July–December 2015")
    fig.supxlabel("Positive values favor interpolation.   " + CREDIT, fontsize=8)
    fig.savefig(OUT / "outage-errors.png", dpi=150)
    plt.close(fig)

    traces = read("examples.csv")
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), sharey=True, layout="constrained")
    for ax, key in zip(axes, ("donor_win","baseline_win")):
        group = [r for r in traces if r["example"] == key]
        for field, label in [("target","Revealed target"), ("interpolation","Interpolation"),
                             ("donor_prediction","Calibrated donor")]:
            ax.plot(range(12), [float(r[field]) for r in group], label=label)
        ax.set_title(group[0]["start"].replace("T"," at ") + ":00")
        ax.set_xlabel("Hour within outage")
    axes[0].set_ylabel("PM₂.₅ (µg/m³)")
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("Largest opposing 12-hour model differences")
    fig.supxlabel(CREDIT, fontsize=8)
    fig.savefig(OUT / "examples.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
