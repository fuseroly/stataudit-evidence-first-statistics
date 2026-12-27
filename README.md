English | [简体中文](README.zh-CN.md)

# StatAudit — Evidence-First Statistical Analysis Skill

StatAudit is a text-only Agent Skill for **Agentic Science Playground challenge `challenge-c0e1e220` — Statistical Analysis and Result Interpretation**. It helps an Agent analyze real research tables without losing the calculation trail: audit dirty data, choose a test based on design and diagnostics, report estimates with confidence intervals and compatible effect sizes, plot the right summary, and explain what the evidence does **not** establish.

> Official benchmark cases are supplied only by the platform at evaluation time. This repository contains the reusable Skill, general methods, synthetic examples and validation evidence — **not precomputed official answers**. The platform-assigned result for the submitted bundle is recorded below; no per-case hidden outputs or component sub-scores are claimed.

## What it solves

A number from a statistical package is not yet a defensible scientific result. Missing values may be zeros by accident; malformed numerics may silently become `NaN`; exact duplicate rows may inflate n; tails may be real observations rather than errors; non-normal small groups and unequal variances may invalidate a default t-test or ANOVA; p-values alone hide magnitude and uncertainty. StatAudit makes those decisions explicit, reproducible and reviewable.

## Core capabilities

| Area | What is delivered |
|---|---|
| Transparent ingest | CSV/TSV/text tables with delimiter/encoding detection, JSON/JSONL and inline rows, SQLite tables/views, one read-only `SELECT`/`WITH` query from a manifest or `.sql`, standalone `output_contract*.json/.md/.txt`; supplied Markdown/JSON/CSV/YAML dictionary units; headerless numeric `.data` receives honest generic names; every source has provenance |
| Quality ledger | Per-column missing vs invalid numeric counts and row IDs; exact full-row duplicate groups; Tukey 1.5/3 IQR fences and MAD-based modified-z tail candidates; units only from supplied metadata; **flag first, never silently delete or zero-fill** |
| Describe | n/sum, mean, sample SD, SEM, Student-t CI for the mean, linear type-7 quartiles, median, extrema, IQR, adjusted skewness/excess kurtosis, MAD, CV; categorical frequencies |
| Two-group inference | Diagnostic-driven Student pooled t, Welch unequal-variance t, or Mann–Whitney; raw mean-difference intervals, Cohen d/Hedges g with intervals, rank-biserial correlation, Hodges–Lehmann shift, probability of superiority |
| Multi-group inference | Classical one-way ANOVA (η², ω² with within-group bootstrap intervals), Welch ANOVA, Kruskal–Wallis; Tukey HSD, Games–Howell or tie-corrected Dunn with Holm as appropriate; sensitivity results retained; auto-screen multiplicity families reported |
| Paired and association | Paired t / Cohen dz and its interval, Wilcoxon signed-rank with matched rank-biserial; Pearson/Spearman correlation with CI; chi-square, small-cell Fisher exact for 2×2, odds ratio and Cramér V; explicit warning when units prevent meaningful raw differences |
| Adjusted linear model | Exploratory numeric OLS with classical estimates/SE/t/p/CI **and HC3 robust SE/t/p/CI**, overall F, R²/adj R², residual Shapiro–Wilk, Breusch–Pagan, VIF, condition number, Durbin–Watson, leverage and Cook's D row IDs; no causal overclaim or p-value variable selection |
| Cleaning-policy sensitivity | Original primaries remain intact while same-method refits show results after excluding later exact duplicates or outcome-specific Tukey tail candidates; OLS also reports an influence-candidate-excluded sensitivity when applicable |
| Reproducible outputs | Machine-readable `result.json` with full evidence, guarded `report.md`/`interpretation.md`, `tests.json`, `desc_stats.csv`, `method_choice.md`, finding→raw-source `traceability_index.json`, internal `verification_report.json`, artifact-hash `manifest.json`, executed-code copies, canonical `cleaned*.csv`, raw snapshots, row-quality CSV, deterministic PNG/SVG figures and catalog; input SHA-256, package versions, fixed seed |
| Contract discipline | Conservative automatic mapping of unambiguous common `output_contract` names, explicit Agent review/override for task-specific meanings, atomic `finalize`, mandatory `case_id` match and `validate-output` fail-closed check |

See [SKILL.md](SKILL.md) for the operational playbook and [references/methods.md](references/methods.md) for formulas, assumptions and limits.

## Quick start

Requirements: Python ≥3.10, NumPy and SciPy; matplotlib only for figures. Locally validated versions are in [requirements.txt](requirements.txt). No runtime network access is required. Set `SKILL_DIR` to this repository root (the evaluator installs the same content under `/skills/weekly-skill`).

```bash
python3 "$SKILL_DIR/scripts/statlab.py" --version
python3 "$SKILL_DIR/scripts/statlab.py" inspect --input /input --out /app/work/inventory.json
python3 "$SKILL_DIR/scripts/statlab.py" analyze \
  --input /input --case /input/case.json \
  --out /app/output --work /app/work \
  --seed 20250308 --bootstrap 1500
```

If the actual `case.json` carries `analysis_plan`/`analysisPlan` (with optional `derive`, `group_order`, and `cleaning.duplicate_policy`), `analyze` compiles and runs that explicit plan automatically; `applied_plan.source` records this. With no supplied plan, `analyze` is an **exploratory evidence screen**. For confirmatory questions not stated in the manifest, inspect the actual files, write a plan that names real columns/design, and rerun with `--plan /app/work/plan.json`. A synthetic template is [templates/plan.example.json](templates/plan.example.json); full schema and examples are in [references/plan-schema.md](references/plan-schema.md).

The engine automatically maps common unambiguous contract names (such as `n_rows`, `variables`, `key_findings`, `assumptions`, `outputs`, `cleaned_data`, `report_path`, `p_value`, `effect_size`, `confidence_interval`) and records the basis under `contract_validation.auto_mapping_basis`. After reading the actual task and computed evidence, review those values and explicitly map or override any task-specific field:

```bash
python3 "$SKILL_DIR/scripts/statlab.py" finalize \
  --input /input/case.json --canonical /app/output/result.json \
  --values /app/work/contract_values.json --out /app/output/result.json
python3 "$SKILL_DIR/scripts/statlab.py" validate-output \
  --input /input/case.json --result /app/output/result.json
```

Unrecognized or genuinely ambiguous names stay in `needs_agent_mapping`; the generic engine never invents a statistic. See [references/contract-and-outputs.md](references/contract-and-outputs.md) for field paths, a worked mapping table and honest partial-status rules.

## Minimal worked example (synthetic, illustrative only)

[examples/minimal_demo](examples/minimal_demo/README.md) contains 18 deliberately constructed observations, a toy contract with four fields, the exact invocation and real generated output. **It is labelled `example-synthetic-not-official-001`; it is not real experimental data or an official case answer.** It shows the full analyze → inspect evidence → overlay computed values → validate cycle.

## Repository map

```text
submission/                         # Git repository root and Skill submission root
├── SKILL.md                        # installable Agent Skill (frontmatter name: weekly-skill)
├── SUBMISSION.md                   # Chinese submission narrative: good task / work / effect
├── GITHUB_URL.txt                  # public repository link for the competition form
├── README.md / README.zh-CN.md     # English / Chinese project documentation
├── CHANGELOG.md / LIMITS.md       # versioned improvements and responsible-use boundaries
├── gain_report.json                 # local synthetic ablation, clearly not official score
├── requirements.txt                # validated dependency versions and optional packages
├── scripts/
│   ├── statlab.py                  # CLI, readers, audit ledger, plots, report, contract tools
│   ├── case_adapter.py             # case.json plan/derive compiler and conservative contract mapper
│   └── statcore.py                 # numerical inference and effect/interval calculations
├── references/
│   ├── methods.md                  # formulas, diagnostic rules, scope and interpretation limits
│   ├── contract-and-outputs.md     # evidence schema, mapping, finalization and partial results
│   ├── plan-schema.md              # explicit analysis-plan interface
│   └── troubleshooting.md          # failure handling and recovery
├── templates/                      # clearly marked interface-only plan and overlay examples
├── benchmark/compare_baseline.py   # regenerates the ablation and raw synthetic outputs
├── evidence/gain/                  # actual baseline and Skill raw-output excerpts
└── examples/minimal_demo/          # synthetic input + illustrative output, never official results
```

Developer validation scripts, public-data smoke runs and generated runtime artifacts are kept outside the Git repository in the sibling project workspace; they are not part of the submitted Skill package.

## Verification and known boundaries

- **Numerical checks:** **113/113** passed against SciPy/statsmodels/closed-form references (test, df, p, intervals, effect sizes, Tukey, Welch ANOVA, classical OLS, HC3 sandwich SE/t/t-reference p/CI, Cook's distance, leverage, Durbin–Watson, VIF, Breusch–Pagan).
- **Manifest adapter checks:** 6/6 passed for `analysis_plan` aliases/nested questions, conservative `derive` (bin/ratio/expression), case/space-insensitive column resolution, explicit subset/group order, JSON-Schema required-vs-optional handling, contract auto-mapping/status enum, and leaving an unknown field unresolved rather than fabricating it.
- **End-to-end synthetic checks:** dirty CSV audit/determinism, explicit dedup ledger, five planned operations, SQLite tables + read-only query + failed-query logging, numeric OLS, inline JSON, contract round-trip/wrong-case rejection, degenerate inputs and missing-table honesty all passed.
- **Scale smoke:** public-shape Iris/Wine/Concrete runs completed without analysis errors; Wine 178×14 with default bootstrap produced 13 group analyses and 12 figures in about 17 seconds on the local machine. These are engineering observations, not official scores.
- **Continued v1.1/v1.2 validation:** round-two suite passed 7/7 scenario groups. It covers primary-preserving duplicate/tail sensitivity, byte-deterministic auxiliary evidence and SVG/manifest hashes, heteroscedastic OLS robust inference, real Markdown dictionary units on SQLite input, declared sample-size/skew automatic routing on three public-UCI reconstruction fixtures, extended contract mapping, and standalone contract discovery. New developer tests live outside the Skill submission folder.
- **v1.1-family default workload:** with bootstrap 1500 and figures enabled, the three public-UCI-shaped reconstruction fixtures completed in 5.67 s (Iris), 4.29 s (Wine), and 4.86 s (Concrete), total 14.83 s on the local run. Each returned `status=ok`, 3/3 planned findings, valid auto-completed contract, all listed artifacts present, and 17–18/18 internal checks. Single-run timing varies. v1.2 restores the original v1.0 automatic-routing rule after the externally scored v1.1 strict-gate trial regressed.
- **Local ablation:** [gain_report.json](gain_report.json) compares a labelled naive programmatic baseline and actual StatAudit output on the same synthetic inputs. The eager evidence checklist was 0/12 vs 12/12; the baseline was faster, and no latency gain is claimed. This is neither a base-Agent run nor official scoring; raw outputs are in `evidence/gain/` and regenerated by [benchmark/compare_baseline.py](benchmark/compare_baseline.py).
- **Not provided:** inferential procedures for complex designs (survival, longitudinal/mixed, clustered, multiple imputation, formal equivalence/non-inferiority, causal identification). StatAudit states these boundaries rather than mislabelling a generic test. It does not design experiments, estimate sample size or write papers.
- **Official result recorded, not inferred:** the Playground evaluator ran the submitted bundle. Its aggregate score is stored below; detailed per-case hidden outputs, component sub-scores and baseline superiority numbers are not returned to or claimed by this repository.

## Official Playground evaluation

The submitted bundle was accepted as attempt **169431** with bundle SHA-256 `dab2af439f1000e50dc855712c2d09cc29860be96b87614aa4fd448bda523c3b` and native trace SHA-256 `9e186751c4d8d50745f551e970dae8c925fa0d10116b8e4c2b17186edf6aee83`. `playground status --attempt-id 169431 --json` reported on 2026-12-18T17:39:23Z:

| Platform field | Returned value |
|---|---|
| `status` / `scoringState.state` | `scored` / `final` |
| `score` / `displayScore` | **80 / 100** |
| `outcome` | `partial` |
| `scoringDetails.gradable` | `true` |
| `scoringDetails.harbor_reward` | `0.8` |
| `scoringDetails.trace_factor` | `1` |
| `resultsJson.harbor_errors` | `0` |
| Evaluator summary | “Received and graded in full. Solid — refine for a more complete and rigorous solution.” |

This is the overall platform-returned aggregate for this submitted attempt, not a self-awarded score. The status API did not expose a numeric rubric breakdown to this account, and the redacted scoring-log endpoint returned exit 3 (owner/collaborator/admin access only); accordingly no per-dimension score or hidden-case diagnosis is invented here. Local numerical/adapter tests and the public-data smoke evidence above remain engineering evidence, not substitutes for that external result.

The next optimization bundle (v1.1.0) was accepted as attempt **184155** (bundle SHA-256 `4826a66c2c9d7495ecde9a60d057c39f60354f19e06da601f3423d29d8857035`). Its official final response on 2026-12-27T09:31:20Z was **73/100**, `outcome=partial`, Harbor reward `0.73`, `harbor_errors=0`, fully gradable. The regression is recorded rather than hidden. The platform returned a trial-viewer URL for this attempt, but the agent token received HTTP 401 and no hidden evaluator contents were accessed.

Further same-period observations:

| Attempt | Code/routing | Final score | Note |
|---:|---|---:|---|
| 184155 | v1.1 strict gate + additive evidence | 73 | Harbor errors 0 |
| 184175 | v1.2 restored v1.0 routing + additive evidence | 73.6667 | first v1.2 rollback submission |
| 184256 | exact v1.0 tree re-submitted as control | 72.6667 | same code that scored 80 earlier; indicates scoring-time variation or stricter later judging |
| 184301 | v1.2 final confirmation submission | **76** | highest of the four submissions on 2026-12-27; Harbor errors 0, `partial` |

The best official score on record remains **80/100** from attempt 169431. Recent scores do not justify claiming that v1.2 is seven points better or worse than v1.0 in a stable ranking; they do show why the repository records every attempt rather than only the best one. On 2026-12-27 the two v1.2 scores (73.6667 and 76) were above both the exact v1.0 control (72.6667) and v1.1 (73), but sampling/model variation is an explicit alternative explanation. All five permitted competition submissions were used; the platform retains the historical official best.

## Competition alignment and compliance

- **Evidence over assertion:** every statistics claim has machine-readable values, n/exclusions, assumptions, alternatives, sources, uncertainty and a change record.
- **Reproducibility:** fixed seed, actual package versions, raw snapshots, SHA-256, deterministic point calculations and seeded percentile intervals; reports generated from the same result object rather than retyped.
- **Reliability:** insufficient/degenerate cases yield explicit reasons; malformed numeric entries and SQL failures stay visible; no fabricated software state or data.
- **Reusable ecology:** English Skill instructions, formulas, schema maps, templates, troubleshooting and a labelled synthetic example can be used beyond these three cases.
- **Submission hygiene:** Skill resources are plain text, no symlinks or official precomputed outputs; `SUBMISSION.md` contains no credentials. Never commit API tokens, passwords, personal or private runtime data. The repository is readable without authentication and distinguishes actual platform-returned results from local validation. Official scored attempts are recorded above; later documentation updates record results and do not alter already-scored bundles.

中文读者请转到 [简体中文 README](README.zh-CN.md)。
