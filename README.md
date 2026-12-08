# Composition Witness

Which new module combinations are determined by aggregate training outcomes? This independent companion to Pruthi and Jensen's CLeaR 2025 paper turns a bounded linear additive study into a certificate and counterexample explorer.

Website: https://harsh23kashyap.github.io/composition-witness/ . Exact release and hosted verification are recorded separately.

Across 1950 authored contexts, presence-only accepts 1788 targets, including 873 whose effect is ambiguous. A full-rank gate avoids false assurances but unnecessarily rejects 291 of 915 determined targets. The query-specific audit emits exact certificates for determined targets and two compatible module explanations for ambiguous targets. These are finite fixture counts, not a real-world error rate or a reproduction of the paper's neural benchmarks.

The app lets a visitor open 75 saved datasets with 26 targets each, change an illustrative compatible explanation, inspect gates and export its evidence. Cohort search, seven filters, pagination and CSV export operate on all saved records. Methods disclose the mathematical scope, selected source coverage and evidence hashes. The browser replays saved rational audits and computes only exact rational interpolation; no model runs on load.

## Reproduce

Python standard library only; the exact interpreter for the local run is recorded in results/environment.json. From this directory:

```sh
python3 research/study.py
python3 research/check_study.py
python3 research/check_controls.py
python3 build.py
python3 -m http.server 8000 --directory website
```

Open http://localhost:8000. Do not regenerate or replace the frozen seal. The input generator is provided for inspection; the evaluator verifies the prospective protocol/generator/cohort hashes before scoring. Rerunning writes deterministic saved result/check files. Independent validation uses determinants of minors, not the evaluator's RREF. Controls cover seven known answers, six mutations, five malformed inputs, five invariances ×1950 contexts and byte-identical replay. Same-interpreter replay is distinct from a fresh environment.

## Evidence

- PROTOCOL.md and inputs/seal.json: question, cohort, endpoints, budget and prospective byte identities.
- FINDINGS.md: actual counts and limits.
- SOURCES.md and NOTICE.md: full paper coverage, selected source pin and reuse boundaries.
- research/: original evaluator, independently implemented numerical checker and controls.
- results/: saved exact records, independent check, controls, environment and timed replay commands.
- src/, build.py and website/: static source and deterministic built release.
- QA.md: observed browser checks and remaining manual gaps.

No upstream implementation, paper figures/PDF, benchmark dataset, private correspondence or acquired source page is included. No real workload, causal observational inference, learning benchmark, human study or novel mathematical theorem is claimed. All module coefficients are unconstrained real effects. Witness pairs and the slider are illustrations, not confidence intervals or finite bounds.
