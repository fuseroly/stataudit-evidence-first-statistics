# Known limits and responsible-use notes

StatAudit improves the traceability and default discipline of routine statistical analysis. It does not remove the need for statistical judgement or study-design expertise.

## Inference scope

- Built-ins cover descriptive statistics, independent two/k-group comparisons, paired comparisons on two aligned numeric columns, correlation, contingency associations and single-equation OLS. Survival, mixed/longitudinal, clustered/robust multilevel models, measurement-error models, causal identification, mediation, multiple imputation, formal equivalence/non-inferiority and high-dimensional selection are outside the built-ins. Do not rename a simpler test as one of these analyses.
- The declared auto gate chooses a rank method for a normality rejection in a small sample (n<30) or extreme skew, and otherwise allows normal-theory inference for larger groups under the stated sample-size/skew rule. This leaves large-sample checks as diagnostics rather than automatic switches; `sensitivity` always retains the parametric/rank alternative. Researchers may explicitly request another method with justification.
- Rank tests address exchangeability/stochastic ordering; they are not automatically pure median tests. Bootstrap intervals are percentile intervals from fixed-seed resampling, not Bayesian credible intervals or finite-population guarantees. Heavy tails or tiny groups can make intervals unstable or unavailable.
- OLS classical and HC3 inference both require a correctly specified mean model and suitable independent sampling (or another justified dependence treatment). HC3 does not fix omitted-variable bias, non-linearity, measurement error, selection, clustering or serial correlation. VIF, Cook's D, leverage and residual normality flags are diagnostic prompts, not automatic deletion criteria.
- Multiple testing adjustments apply to declared/auto-disclosed families. Auto screens are exploratory; a custom contrast or multi-outcome confirmatory family defined by the task still needs the Agent to apply the correct adjustment.

## Data quality and provenance

- Missingness mechanisms are not identifiable from the observed table. The engine reports available-case n/exclusions and does not assume MCAR/MAR or silently impute/drop.
- Exact duplicates may be genuine repeated observations. Default retention is intentional; duplicate-exclusion sensitivity is not a licence to delete without provenance. Tail flags can include genuine extreme science; primary results retain them.
- Units are taken only from supplied metadata. Missing units remain unresolved. A unit dictionary with a different column-name spelling may require explicit mapping; no magnitude-based guess is made.
- SQLite access is read-only and each manifest/SQL-file query is limited to one SELECT/WITH statement. Query errors and unsupported optional formats are recorded; conversion of a supplied material must be documented and verified by the Agent.

## Engineering and evaluation

- Runtime dependencies are Python ≥3.10, NumPy and SciPy; optional matplotlib adds figures. Exact installed versions are recorded. Platform results may vary slightly across library versions at floating-point precision.
- `verification_report.json` checks internal invariants, not correctness of a study design or external grading. The developer reference tests and public-UCI fixtures are separate engineering evidence. Local ablation in `gain_report.json` uses a deliberately naive programmatic baseline, not raw output from the base Agent and not an official hidden-case score.
- The official evaluator alone controls fixed cases, baseline comparison and final score. README/SUBMISSION score records are transcriptions of platform status responses, not self-awarded points.
