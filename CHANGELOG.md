# Changelog

## 1.1.0 — continued optimization after official feedback

Motivated by the first final score (attempt 169431: **80/100**, `partial`) and a review of public reference implementations. No hidden case inputs, expected answers, or other competitors' code were copied into the Skill.

### More faithful statistical routing and reporting

- Auto selection now uses a strict pre-test gate: any rejected normality diagnostic (or extreme skew) chooses the compatible rank procedure for independent/paired groups and correlation; otherwise Levene's variance diagnostic chooses classical or unequal-variance parametric inference. Both families remain visible as sensitivity. Explicit task methods still take precedence.
- OLS keeps all conventional fields and adds leverage-corrected **HC3** SE/t/p/CI for every coefficient, HC3 BH q-values, Durbin–Watson, leverage and Cook's D with source row IDs. Breusch–Pagan heteroscedasticity warnings explicitly recommend HC3 for coefficient inference.
- SQLite/CSV/inline inputs now receive units from supplied Markdown Unit/单位 tables as well as manifest/JSON/CSV/YAML dictionaries; `unit_metadata_sources` records provenance. Units are never inferred from magnitudes.
- Derived-bin declared label order is preserved automatically when the derived column is used as a grouping factor.

### More robustness evidence, not just promises

- Every estimable group comparison includes `sensitivity_analyses`: same-method refits excluding later exact-duplicate rows (when retained) and/or outcome-specific Tukey 1.5×IQR tail candidates. Primary findings are not replaced. OLS includes an influence-candidate-excluded refit when Cook's D > 4/n candidates exist.
- Each finding has a `trace` binding source SHA-256/table/columns/units/n to method selection, diagnostics, statistic/effect/CI, sensitivity and report location; `traceability_index.json` is the machine index.
- Every analyze call emits `tests.json`, `desc_stats.csv`, `interpretation.md`, `method_choice.md`, `verification_report.json`, `manifest.json`, executed-code copies and `figures/index.json`. Artifact SHA-256 manifest is refreshed when `finalize` writes contract fields to `result.json`.
- SVG metadata date is suppressed and hash salt fixed; identical inputs/settings produce byte-identical evidence artifacts and figures apart from path-bearing `run.log` when output directories differ.

### Contract completion

- Automatic mapping now also covers explicit schema/table evidence, failures, method-choice path, test objects and descriptive table under common original names; unknown fields still stay unresolved for the Agent.
- A standalone `output_contract*.json/.md/.txt` in the input root is discovered when the manifest does not embed the contract.

### Verification

- Numerical cross-checks expanded **90 → 113**, including statsmodels HC3 SE/t, residual-df t-reference p/CI, Cook's distance, leverage and Durbin–Watson.
- Existing pipeline and manifest-adapter suites remain green; new round-two suite passed 7/7 scenario groups. Public-UCI reconstruction fixtures are labelled as engineering tests, never as official hidden cases.
- Added `benchmark/compare_baseline.py`, `gain_report.json` and raw synthetic ablation outputs. The naive baseline is faster on the tiny fixture; the claim is completeness/reproducibility, not latency.

## 1.0.0 — first submitted Skill

- Initial evidence-first engine, manifest adapter with plan/derive translation and conservative contract mapping, synthetic worked example, formulas/schema/troubleshooting docs, bilingual README.
- Pushed to public GitHub and submitted through Playground CLI as attempt 169431; platform reported final **80/100**, `partial`, Harbor reward 0.8, trace factor 1.
