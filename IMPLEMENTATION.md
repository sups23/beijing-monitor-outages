# Implementation tasks

When does a second station recover historical PM₂.₅ more accurately than interpolation between the two readings bordering an outage? The user is repairing an archive after service resumes.

## Execution and commits

This repository is already initialized on main. Work in task order. Check off a subtask only after verifying its output. Each cohesive implementation, fix or documentation change gets its own commit. Run its acceptance check, inspect git diff, stage named paths, inspect git diff --cached, run git diff --cached --check, commit with an imperative message and confirm git status --short. Include tests and the corresponding checklist update with the feature. Never stage raw downloads or private records. Keep commits local.

## 0. Establish a reproducible workspace

- [x] Record the interpreter and dependencies, ignore local data and caches, and document the first runnable command.
- [x] Start a provenance and contribution record. Distinguish provider checksums from local digests and synthetic inputs from observations. Record actual retrieval dates only after acquisition.
- [x] Verify the setup from the repository root. Suggested commit: `chore: establish research workspace`.

## 1. Load and audit

Download the 7.6 MB station archive from [UCI](https://doi.org/10.24432/C5RK5G). The release covers 12 Beijing stations from March 2013 through February 2017. Start with 2015. Parse station, hourly timestamps and PM₂.₅ in µg/m³. Expand to a complete hourly index and distinguish absent rows from reported zeros. Test a duplicate and a missing hour. Credit Song Chen and retain CC BY 4.0 attribution.

- [x] Read the main station ZIP and validate calendar fields, unique station-hours and reported missing values.
- [x] Produce a 2015 station coverage table; include a fixture with an absent hour and a true zero.
- [x] Review the output against the research question and record the command and outcome. Suggested commit subject: `load and audit`.

## 2. Freeze the experiment

Use January–June for calibration. Select the target with greatest training coverage and the donor with greatest paired coverage, breaking ties alphabetically. Reserve July–December for scoring. Record the runner-up donor before looking at errors.

- [x] Rank stations using training timestamps only and store the deterministic tie-break result.
- [x] Save train/test boundaries and runner-up donor to the run manifest; check no test hour informed selection.
- [x] Review the output against the research question and record the command and outcome. Suggested commit subject: `freeze the experiment`.

## 3. Build paired masks

Sample disjoint complete stretches with visible boundaries and donor readings, using a fixed seed and starts spread across weeks and hours. From each start mask 1, 3, 6, 12 and 24 target hours in separate copies. Store episode IDs, boundary times and eligibility counts. Test a gap crossing midnight.

- [x] Generate eligible starts with visible left and right boundaries for every length.
- [x] Persist the seed and episode IDs; test disjoint parent blocks and nested mask alignment across midnight.
- [x] Review the output against the research question and record the command and outcome. Suggested commit subject: `build paired masks`.

## 4. Implement estimators

Interpolate linearly between visible target boundaries. Compare with a linear donor calibration fitted on paired training hours. Perturb hidden labels in a fixture and assert predictions stay fixed while scores change.

- [x] Design estimator inputs so hidden target values reach scoring only.
- [x] Test interpolation against a linear sequence and calibration against two stations with a known offset.
- [x] Review the output against the research question and record the command and outcome. Suggested commit subject: `implement estimators`.

## 5. Score and explain

Compute mean absolute error per outage. Plot donor minus interpolation error by gap length with weekly summaries and episode counts. Keep nested masks together. Inspect the biggest win and loss at 12 hours. Repeat with two-week aggregation, the runner-up donor and leave-one-week-out summaries.

- [x] Export one paired MAE difference per episode and length; aggregate by week and two-week periods.
- [x] Repeat with the backup donor on common support and label the largest 12-hour differences.
- [x] Review the output against the research question and record the command and outcome. Suggested commit subject: `score and explain`.

## 6. Assess selection

Report natural outage lengths, simultaneous failures and excluded blocks by month. If one week drives the apparent crossover, report an episode-specific result. State that errors on real missing values remain unknown.

- [x] Compare actual outages against artificial mask eligibility by month.
- [x] Document which simultaneous failures cannot be evaluated and whether removing one week changes the interpretation.
- [x] Review the output against the research question and record the command and outcome. Suggested commit subject: `assess selection`.

## 7. Reproduce and release

- [x] Configure CI fixture checks, verify the same command locally, and run make reproduce from a clean checkout with pinned public inputs. Save the main figure, results table, runtime and input manifest.
- [x] Open the README with the question, empirical figure and finding. Include units, counts, exclusions and the strongest sensitivity check. Only claim results actually observed.
- [x] Update CONTRIBUTIONS.md with Suprav’s decisions and AI assistance; review attribution and code licensing before Suprav publishes. Commit the verified results and documentation.

## Verification record

- Setup and coverage: `make data coverage` verified the UCI digest and 105,120 expected station-hours. Archive fetching and fixtures are also included in `make test reproduce`.
- Protocol and estimators: the training-only station rule selected Dingling, Shunyi and Tiantan. The saved run manifest records boundaries, models and seed. Nine local fixture tests passed, including absent hours, disjoint mask boundaries and hidden truth isolation.
- Evaluation and sensitivity: the [main table](results/main_table.csv) includes 113 paired episodes per duration. [Sensitivity results and error examples](README.md) document weekly variation, common-support donors and actual missingness.
- Reproduction: `make test reproduce` in a clean clone regenerated the versioned results. `git diff --exit-code` confirmed identical outputs. The GitHub Actions workflow runs the same local fixture command; hosted execution awaits publication by Suprav.
