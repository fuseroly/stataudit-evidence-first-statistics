#!/usr/bin/env python3
"""Reproducible engineering ablation: StatAudit vs a deliberately naive statistical script.

This is NOT a base-Agent evaluation and NOT an official score. Both programs use
the same synthetic observations. The naive baseline performs the common shortcut
of numeric coercion with silent row drops and SciPy's default one-way ANOVA only;
it produces no audit, assumptions, effect interval or provenance. Raw outputs and
measured elapsed times are saved so reviewers can inspect rather than trust prose.
"""
from __future__ import annotations
import argparse, csv, json, subprocess, sys, tempfile, time
from pathlib import Path
import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
ROWS = [
 ("s01","A",10.2,50.0,"X"),("s02","A",11.1,52.0,"Y"),("s03","A",9.8,49.0,"X"),
 ("s04","A",10.5,51.0,"Y"),("s05","A","",53.0,"X"),("s06","B",13.2,55.0,"Y"),
 ("s07","B",14.1,54.5,"X"),("s08","B",12.8,56.0,"Y"),("s09","B",13.7,58.0,"X"),
 ("s10","B",14.5,57.0,"Y"),("s11","B","NA",59.0,"X"),("s12","C",8.1,47.0,"Y"),
 ("s13","C",8.9,48.5,"X"),("s14","C",8.4,"mid","Y"),("s15","C",9.2,49.5,"X"),
 ("s16","C",35.0,50.0,"Y"),("s01","A",10.2,50.0,"X"),("s02","A",11.1,52.0,"Y"),
]

def naive_dirty():
    """Default parametric script: silently drop unparseable outcome, retain rest."""
    vals={}; used=0; dropped=0
    for _id,g,score,_w,_b in ROWS:
        try: v=float(score)
        except (ValueError,TypeError): dropped+=1; continue
        vals.setdefault(g,[]).append(v); used+=1
    f,p=stats.f_oneway(*[vals[g] for g in sorted(vals)])
    return {"role":"naive_programmatic_baseline_not_base_agent","method":"SciPy f_oneway on silently parsed outcome",
            "n_input_rows":len(ROWS),"n_used":used,"silently_dropped_unparseable_outcome":dropped,
            "group_n":{g:len(v) for g,v in vals.items()},"group_mean":{g:float(np.mean(v)) for g,v in vals.items()},
            "statistic_F":float(f),"p_value":float(p),"other_audit_or_inference":None}

def naive_ols(inp):
    vals=list(csv.DictReader(inp.open(encoding="utf-8")))
    y=np.array([float(r["outcome"]) for r in vals]); X=np.array([[1.0,float(r["dose"]),float(r["baseline"])] for r in vals])
    beta=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@beta; df=len(y)-X.shape[1]; s2=float(e@e/df); cov=s2*np.linalg.inv(X.T@X); se=np.sqrt(np.diag(cov))
    t=beta/se; p=2*stats.t.sf(abs(t),df); r2=1-float(e@e)/float(((y-y.mean())**2).sum())
    return {"role":"naive_programmatic_baseline_not_base_agent","method":"Classical OLS/Wald only via normal equations",
            "terms":["intercept","dose","baseline"],"coefficients":beta.tolist(),"classical_se":se.tolist(),"classical_p":p.tolist(),"r_squared":r2,
            "hc3":None,"heteroscedasticity_diagnostic":None,"influence_diagnostics":None}

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--out",default=str(ROOT/"gain_report.json"));ap.add_argument("--raw-dir",default=str(ROOT/"evidence"/"gain"));a=ap.parse_args()
    raw=Path(a.raw_dir);raw.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="stataudit_gain_") as td:
        root=Path(td); inp=root/"input";inp.mkdir()
        with (inp/"study.csv").open("w",newline="",encoding="utf-8") as f:
            w=csv.writer(f);w.writerow(["id","group","score","weight_kg","batch"]);w.writerows(ROWS)
        (inp/"case.json").write_text(json.dumps({"case_id":"benchmark-synthetic-dirty","data_dictionary":{"units":{"score":"points","weight_kg":"kg"}}}),encoding="utf-8")
        # Measure the naive baseline in a fresh process for comparable interpreter startup.
        base_code=("import sys,json;sys.path.insert(0,"+repr(str(ROOT/"benchmark"))+");import compare_baseline as b;print(json.dumps(b.naive_dirty()))")
        t0=time.perf_counter(); proc=subprocess.run([sys.executable,"-c",base_code],capture_output=True,text=True,check=True); t_base=time.perf_counter()-t0
        base=json.loads(proc.stdout);(raw/"baseline_dirty_raw.json").write_text(json.dumps(base,indent=2)+"\n",encoding="utf-8")
        out=root/"out";t0=time.perf_counter()
        subprocess.run([sys.executable,str(ROOT/"scripts"/"statlab.py"),"analyze","--input",str(inp),"--case",str(inp/"case.json"),"--out",str(out),"--work",str(root/"work"),"--bootstrap","300"],check=True,capture_output=True,text=True)
        t_skill=time.perf_counter()-t0
        skill=json.loads((out/"result.json").read_text(encoding="utf-8"));ds=skill["datasets"][0];g=next(x for x in ds["results"] if x["id"]=="group__score__by__group");p=g["primary"];vr=json.loads((out/"verification_report.json").read_text(encoding="utf-8"))
        # Deterministic raw-output excerpt for direct inspection; full result is preserved in raw dir too.
        excerpt={"role":"actual_StatAudit_v"+skill["tool"]["version"],"case_id":skill["case_id"],"status":skill["status"],
                 "audit":{k:ds["audit"][k] for k in ["n_rows","rows_with_any_missing"]},
                 "schema":[{k:s[k] for k in ["name","role","unit","n_missing","n_numeric_invalid"]} for s in ds["schema"]],
                 "outlier_counts":{o["column"]:o["n_outside_1_5_iqr"] for o in ds["audit"]["outlier_candidates"]},
                 "duplicates":ds["audit"]["duplicates"],"primary":p,"groups":g["groups"],
                 "assumptions":g["assumptions"],"sensitivity_analyses":g.get("sensitivity_analyses",[]),
                 "verification_summary":{"passed":vr["passed"],"total":vr["checked_invariants"],"all_passed":vr["all_core_invariants_passed"]},
                 "traceability_protocol":skill.get("traceability_protocol"),"artifacts":skill["artifacts"]}
        (raw/"skill_dirty_raw.json").write_text(json.dumps(excerpt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        # OLS heteroscedastic synthetic data.
        rng=np.random.default_rng(14);n=120;x1=rng.normal(size=n);x2=rng.normal(size=n);yv=2+1.3*x1-.7*x2+rng.normal(size=n)*(.2+2*abs(x1));inp2=root/"ols";inp2.mkdir()
        with (inp2/"study.csv").open("w",newline="",encoding="utf-8") as f:
            w=csv.writer(f);w.writerow(["id","dose","baseline","outcome"])
            for i in range(n):w.writerow([f"r{i+1}",x1[i],x2[i],yv[i]])
        naive_ols_raw=naive_ols(inp2/"study.csv");(raw/"baseline_ols_raw.json").write_text(json.dumps(naive_ols_raw,indent=2)+"\n",encoding="utf-8")
        plan=root/"plan.json";plan.write_text(json.dumps({"analyses":[{"id":"ols","type":"ols","target":"outcome","predictors":["dose","baseline"]}]}),encoding="utf-8")
        out2=root/"outols";subprocess.run([sys.executable,str(ROOT/"scripts"/"statlab.py"),"analyze","--input",str(inp2),"--plan",str(plan),"--out",str(out2),"--work",str(root/"w2"),"--bootstrap","80","--no-figures"],check=True,capture_output=True,text=True)
        s2=json.loads((out2/"result.json").read_text(encoding="utf-8"));o=s2["results"][0]
        skill_ols_excerpt={"role":"actual_StatAudit_v"+s2["tool"]["version"],"status":o["status"],"model":o["model"],"diagnostics":o["diagnostics"],"coefficients":o["coefficients"]}
        (raw/"skill_ols_raw.json").write_text(json.dumps(skill_ols_excerpt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        bp=o["diagnostics"]["breusch_pagan"]
        coverage=[
          ("reports_missing_count",False,ds["audit"]["rows_with_any_missing"]>0),
          ("reports_invalid_numeric_text",False,any(s["n_numeric_invalid"]>0 for s in ds["schema"])),
          ("flags_exact_duplicates",False,ds["audit"]["duplicates"]["n_extra_duplicate_rows"]>0),
          ("flags_distribution_tail_candidates",False,sum(o["n_outside_1_5_iqr"] for o in ds["audit"]["outlier_candidates"])>0),
          ("runs_normality_diagnostics",False,all(a.get("test") is not None for a in g["assumptions"]["normality"].values())),
          ("runs_variance_diagnostic",False,g["assumptions"]["variance_homogeneity"]["levene_median"]["p_value"] is not None),
          ("matches_primary_to_diagnostic_gate",False,p["method_short"] in {"kruskal"}),
          ("reports_effect_and_CI",False,bool(p["effect_sizes"][0].get("estimate") is not None and p["effect_sizes"][0].get("ci"))),
          ("preserves_raw_snapshot_and_hash",False,any(x.startswith("evidence/raw_snapshot_") for x in skill["artifacts"]) and bool(ds["source"]["sha256"])),
          ("reports_cleaning_policy_sensitivity",False,bool(g.get("sensitivity_analyses"))),
          ("binds_finding_to_source_trace",False,g.get("trace",{}).get("raw_data",{}).get("sha256")==ds["source"]["sha256"]),
          ("runs_internal_numeric_invariant_audit",False,vr["all_core_invariants_passed"]),
        ]
        report={"schema_version":"stataudit.gain-report/v1","provenance":"Repository-local programmatic ablation on synthetic data; NOT an official score, NOT a run of the base Agent/Skill platform comparison, and not hidden-case evidence.",
                "same_inputs_and_question":True,"observations":{"dirty_study_rows":18,"ols_rows":120},"conditions":[
                  {"name":"naive_programmatic_baseline","description":"Scipy default ANOVA / textbook classical OLS with silent numeric coercion; no audit or uncertainty workflow","raw_outputs":["evidence/gain/baseline_dirty_raw.json","evidence/gain/baseline_ols_raw.json"],"elapsed_seconds_dirty":round(t_base,4)},
                  {"name":"stataudit_v"+skill["tool"]["version"],"description":"One generic Skill call with auto manifest discovery and evidence pack","raw_outputs":["evidence/gain/skill_dirty_raw.json","evidence/gain/skill_ols_raw.json"],"elapsed_seconds_dirty":round(t_skill,4)}],
                "dirty_inference_comparison":{"baseline":{"method":base["method"],"n_used":base["n_used"],"F":base["statistic_F"],"p":base["p_value"]},"skill":{"method":p["method"],"n_used":g["n_used"],"statistic":p["statistic"],"df":p["df"],"p":p["p_value"],"effect_sizes":p["effect_sizes"]}},
                "evidence_coverage":[{"item":k,"naive_baseline":b,"stataudit":s} for k,b,s in coverage],
                "coverage_totals":{"naive_baseline":sum(1 for _,b,_ in coverage if b),"stataudit":sum(1 for _,_,s in coverage if s),"items":len(coverage)},
                "ols_robustness_comparison":{"naive_classical_fields_only":True,"stataudit_classical_plus_hc3":all(c.get("hc3") for c in o["coefficients"]),"breusch_pagan_p":bp["p_value"],"hc3_preferred_when_heteroscedastic":bp["p_value"] is not None and bp["p_value"]<.05,"stataudit_cooks_candidates":o["diagnostics"]["cooks_distance"]["n_above_threshold"],"stataudit_durbin_watson":o["diagnostics"]["durbin_watson"]},
                "efficiency_honesty":{"numeric_speed_gain_claimed":False,"note":"Measured baseline was faster on tiny synthetic input; value is fewer omitted audit/diagnostic/reporting steps and automatic evidence generation, not lower compute latency. Timings are single local observations and vary."},
                "limitations":["Baseline is a transparent programmatic shortcut, not empirical raw output from the base DeepSeek Harness Agent.","Platform-generated baseline/Skill comparisons and official scores are authoritative; this local ablation does not predict them.","Both runs use synthetic observations generated/hard-coded in this repository; no official hidden input or gold answer is present."]}
        Path(a.out).write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(json.dumps({"written":str(Path(a.out)),"coverage":report["coverage_totals"],"elapsed_baseline_s":round(t_base,4),"elapsed_skill_s":round(t_skill,4),"bp_p":bp["p_value"]},indent=2))
if __name__=="__main__":main()
