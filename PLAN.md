# Reconstructing a Beijing monitor outage

When does a second station recover historical PM₂.₅ more accurately than interpolation between the two readings bordering an outage? The user is repairing an archive after service resumes.

## Implementation milestones

1. **Load and audit.** Download the 7.6 MB station archive from [UCI](https://doi.org/10.24432/C5RK5G). The release covers 12 Beijing stations from March 2013 through February 2017. Start with 2015. Parse station, hourly timestamps and PM₂.₅ in µg/m³. Expand to a complete hourly index and distinguish absent rows from reported zeros. Test a duplicate and a missing hour. Credit Song Chen and retain CC BY 4.0 attribution.
2. **Freeze the experiment.** Use January–June for calibration. Select the target with greatest training coverage and the donor with greatest paired coverage, breaking ties alphabetically. Reserve July–December for scoring. Record the runner-up donor before looking at errors.
3. **Build paired masks.** Sample disjoint complete stretches with visible boundaries and donor readings, using a fixed seed and starts spread across weeks and hours. From each start mask 1, 3, 6, 12 and 24 target hours in separate copies. Store episode IDs, boundary times and eligibility counts. Test a gap crossing midnight.
4. **Implement estimators.** Interpolate linearly between visible target boundaries. Compare with a linear donor calibration fitted on paired training hours. Perturb hidden labels in a fixture and assert predictions stay fixed while scores change.
5. **Score and explain.** Compute mean absolute error per outage. Plot donor minus interpolation error by gap length with weekly summaries and episode counts. Keep nested masks together. Inspect the biggest win and loss at 12 hours. Repeat with two-week aggregation, the runner-up donor and leave-one-week-out summaries.
6. **Assess selection.** Report natural outage lengths, simultaneous failures and excluded blocks by month. If one week drives the apparent crossover, report an episode-specific result. State that errors on real missing values remain unknown.

**Suprav’s decisions.** Own the station rule, masking implementation and interpretation of the two error episodes. Explain why both boundary readings exist for this application.

## Git workflow and definition of done

- Start with `git init -b main` in this project folder and commit this plan. The initial planning commit completes that step.
- Before analysis, commit a pinned Python setup, ignore rules for local environments and raw downloads, and a source manifest with retrieval date, release, checksum and reuse terms.
- Commit **each completed change**, including each feature implementation, fix, test, documentation edit and protocol revision. For each cohesive change, run the relevant check, review `git diff`, stage the intended paths with `git add`, inspect `git diff --cached`, then run `git commit -m "<specific description>"`. Use `git status --short` to check for leftovers. A milestone may require several feature commits. Record when and why a protocol changed relative to inspecting results.
- Implement `make reproduce` to validate pinned inputs and rebuild the main figure and its underlying results table. Document setup, data acquisition, measured runtime and storage. Verify from a clean checkout. Run lightweight fixture checks in CI.
- Open the README with the question, main figure and a plain-language finding. Include units, sample counts, baseline, exclusions, sensitivity analysis and limits. License original code separately and credit the data on published outputs.
- Maintain a short `CONTRIBUTIONS.md` with Suprav’s decisions, implementation and interpretation, substantial AI assistance and verification. Record AI assistance with this initial plan. Prepare application language after checking results. Suprav handles GitHub publication.
