# Method choices — example-synthetic-not-official-001

Each choice is made from the actual estimand, design information in the supplied task/plan, and diagnostics computed before inspecting the primary p-value. Sensitivity results never replace the primary method.

## `group__response_time_ms__by__group` — group_comparison
- **Dataset:** `ds_example_study_d161728f`; source `example_study.csv`.
- **Selected:** Student independent-samples t-test (pooled variance).
- **Rule/reason:** No material non-normality was detected under the sample-size/skew rule and equal variances were not rejected; pooled-variance t selected.
- **Statistic:** t=4.413; df=16; p=0.000435151.
- **Effect:** Cohen's d (pooled SD) = 2.08, 95% CI [0.892, 3.228] (large by conventional heuristic only)
- **Effect:** Hedges' g (small-sample bias corrected) = 1.981, 95% CI [0.8495, 3.075] (large by conventional heuristic only)
- **Alternative-method sensitivity:** Welch independent-samples t-test (unequal variances); Mann-Whitney U two-sided rank test.
- **Trace:** {"path": "examples\\minimal_demo\\input\\example_study.csv", "relative_path": "example_study.csv", "format": "csv", "sha256": "d161728f043b156edfbdcdc6f2be06289f4d7a5dd4f9654fe9a1951380426cdb", "sqlite_table": null, "read_only_sql": null, "columns_used": ["response_time_ms", "group"], "column_units": {"response_time_ms": "not specified", "group": "not specified"}, "input_rows": 18, "rows_in_primary_view": 18, "analysis_n": 18, "row_ids": "Use audit/row_quality_*.csv; source row IDs are stable r00001... order (SQLite/CSV)."}

## `group__baseline_score__by__group` — group_comparison
- **Dataset:** `ds_example_study_d161728f`; source `example_study.csv`.
- **Selected:** Student independent-samples t-test (pooled variance).
- **Rule/reason:** No material non-normality was detected under the sample-size/skew rule and equal variances were not rejected; pooled-variance t selected.
- **Statistic:** t=1.603; df=16; p=0.128583.
- **Effect:** Cohen's d (pooled SD) = 0.7555, 95% CI [-0.2151, 1.704] (large by conventional heuristic only)
- **Effect:** Hedges' g (small-sample bias corrected) = 0.7195, 95% CI [-0.2049, 1.623] (large by conventional heuristic only)
- **Alternative-method sensitivity:** Welch independent-samples t-test (unequal variances); Mann-Whitney U two-sided rank test.
- **Trace:** {"path": "examples\\minimal_demo\\input\\example_study.csv", "relative_path": "example_study.csv", "format": "csv", "sha256": "d161728f043b156edfbdcdc6f2be06289f4d7a5dd4f9654fe9a1951380426cdb", "sqlite_table": null, "read_only_sql": null, "columns_used": ["baseline_score", "group"], "column_units": {"baseline_score": "not specified", "group": "not specified"}, "input_rows": 18, "rows_in_primary_view": 18, "analysis_n": 18, "row_ids": "Use audit/row_quality_*.csv; source row IDs are stable r00001... order (SQLite/CSV)."}

## `auto_ols__response_time_ms` — ols_regression
- **Dataset:** `ds_example_study_d161728f`; source `example_study.csv`.
- **Selected:** none (analysis not estimable).
- **Rule/reason:** See result evidence.
- **Cleaning sensitivity — exclude_influence_candidates_cooks_d_gt_4_over_n:** removed 1 row(s); status=ok; p=4.106e-07. Primary unchanged.
- **Warnings:** 1 observation(s) exceed Cook's D > 4/n; inspect them as influence candidates, do not automatically delete.
- **Trace:** {"path": "examples\\minimal_demo\\input\\example_study.csv", "relative_path": "example_study.csv", "format": "csv", "sha256": "d161728f043b156edfbdcdc6f2be06289f4d7a5dd4f9654fe9a1951380426cdb", "sqlite_table": null, "read_only_sql": null, "columns_used": ["response_time_ms", "baseline_score"], "column_units": {"response_time_ms": "not specified", "baseline_score": "not specified"}, "input_rows": 18, "rows_in_primary_view": 18, "analysis_n": 18, "row_ids": "Use audit/row_quality_*.csv; source row IDs are stable r00001... order (SQLite/CSV)."}
