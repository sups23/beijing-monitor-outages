# When does a second Beijing monitor help reconstruct a PM₂.₅ outage?

![Weekly and pollution-stratified differences in mean absolute error by outage duration](results/outage-errors.png)

At Dingling, interpolating between the two readings bordering an artificial outage gave lower mean absolute error than using a calibrated Shunyi monitor at every duration tested. Across 113 paired episodes from July–December 2015, interpolation’s advantage fell from **18.75 µg/m³ at one hour to 2.23 µg/m³ at 24 hours**. For the 25 episodes containing high pollution, the donor had lower average error at 24 hours. That subgroup uses measurements revealed after evaluation and would be unknown to an analyst repairing an actual outage. [Main table](results/main_table.csv) · [Episode scores](results/episode_errors.csv)

| Hidden hours | Interpolation MAE (µg/m³) | Donor MAE (µg/m³) | Donor minus interpolation |
|---:|---:|---:|---:|
| 1 | 4.99 | 23.74 | +18.75 |
| 3 | 6.81 | 23.89 | +17.08 |
| 6 | 9.73 | 25.59 | +15.86 |
| 12 | 13.44 | 25.65 | +12.21 |
| 24 | 22.35 | 24.59 | +2.23 |

## What was measured

Song Chen’s UCI release contains hourly air-pollution readings from 12 sites. For calendar 2015 these files contain all 105,120 expected station-hour rows. Of them, 2,127 have missing PM₂.₅ and 102,993 report a concentration. A monitor measures local ambient concentration. Personal exposure would require additional measurements. [Data source, checksum and licence](SOURCE.md)

January–June target coverage selected Dingling. Paired coverage selected Shunyi, followed by Tiantan. Fit a separate straight-line calibration on available training pairs for each donor. During evaluation, the baseline uses the target’s visible readings immediately before and after each hidden interval. That last reading is available in the retrospective archive-repair setting. [Frozen protocol](PROTOCOL.md) · [Fitted parameters and dates](results/run.json)

Of 4,391 possible July–December starts, 3,138 had sufficient continuous target and donor coverage. Seeded sampling yielded 113 non-overlapping parent blocks. Each start was reused for all five durations. Within each outage, score absolute error per hour and average over its hidden hours. Give each episode equal weight and compare the two estimates on the identical hidden observations. The plotted weekly points aggregate related episodes by start week. The last weekly bin is partial. [Monthly eligibility](results/monthly_coverage.csv)

## Where the result changes

- Across the 27 test weeks, the donor had lower mean error at 24 hours in nine weeks and in five of 14 two-week blocks. Dropping any single week kept the mean 24-hour donor disadvantage between 1.55 and 4.08 µg/m³. These descriptive sensitivity checks preserve the pairing of durations within episodes. [Weekly estimates](results/period_1w.csv) · [Two-week estimates](results/period_2w.csv) · [Leave-one-week-out table](results/week_omission.csv)
- On the 100 episodes with continuous readings at both donors, the 24-hour disadvantage was 2.72 µg/m³ for Shunyi and 2.82 µg/m³ for Tiantan. Coverage-based selection tests a practical donor rule. Other locations or donor-selection criteria may yield different results. [Matched donor comparison](results/donor_sensitivity.csv)
- During 25 episodes with a 24-hour peak at or above the training target’s 90th percentile (164 µg/m³), the donor reduced mean 24-hour error by 5.83 µg/m³. It increased error by 4.53 µg/m³ in the other 88. This contrast describes errors conditional on the revealed target.
- During the evaluation months Dingling actually missed 69 readings across 32 gaps, with lengths from one to 15 hours. Shunyi also missed 18 of those hours. Those target values have unknown reconstruction errors. The 24-hour masks are stress tests extending beyond the longest observed target gap. [Natural gaps](results/natural_target_gaps.csv) · [Monthly joint availability](results/monthly_coverage.csv)

![Revealed target, interpolation and donor estimates for the largest opposing twelve-hour errors](results/examples.png)

On September 22, interpolation smoothed away a short-lived high concentration and the donor reduced error by 19.53 µg/m³. On December 26, the first hidden target reading was 564 µg/m³ while the donor predicted about 214. The donor’s 12-hour average error exceeded interpolation’s by 81.05 µg/m³. Both episodes met the high-pollution rule, illustrating the variation within that subgroup. [Plotted readings and predictions](results/examples.csv)

## Reproduce

Use Python 3.11.2 with venv support, GNU Make, curl and sha256sum. From a fresh clone run:

```sh
make test reproduce
```

This command downloads the UCI archive, verifies its pinned SHA-256, audits station coverage, installs the locked plotting dependencies in a local virtual environment, and rebuilds the results and both figures. A clean Linux checkout completed in 25 seconds with package installation and source retrieval. Disk use was about 200 MiB for the environment, 8 MiB for the source, and 392 KiB for results. Network and package-cache conditions affect runtime. For a quick offline check run `make test` using only the Python standard library. [Dependencies](requirements.lock) · [Pipeline](Makefile)

Original code uses the MIT licence. Data-derived tables and figures credit Song Chen’s Beijing Multi-Site Air Quality dataset under CC BY 4.0. [Original-code licence](LICENSE) · [Data attribution](SOURCE.md) · [Contributions and AI assistance](CONTRIBUTIONS.md)
