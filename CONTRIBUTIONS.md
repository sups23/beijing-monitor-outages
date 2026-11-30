# Contributions and assistance

| Contributor | Contribution | Verification or remaining review |
|---|---|---|
| Suprav Kandel | Supplied the research interests and selected the project. Requested autonomous implementation and reproducibility. | Independent code review and interpretation by Suprav remain open. |
| Codex | Drafted the plans, selected the retrospective split, station-ranking rule, seeded masks, model choices, high-pollution threshold and sensitivity analyses. Froze the protocol before inspecting reconstruction scores. | The protocol commit precedes the evaluation implementation in Git history. |
| Codex | Implemented acquisition, coverage audit, calibration, outage masking, scoring, visualization, fixture tests and CI workflow. Ran the empirical analysis and wrote the interpretation. Chose MIT for original code, separately from UCI data terms. | A fresh clone regenerated the checked-in tables and figures. Nine synthetic tests passed locally. Hosted CI awaits GitHub publication. |

For an independent walkthrough, trace one episode’s boundary readings and check its score by hand. Explain how conditioning on uninterrupted coverage changes the population being evaluated, and how the design would change for live monitoring.
