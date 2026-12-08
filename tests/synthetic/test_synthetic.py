"""
Synthetic tests (build prompt, step 3): known structure and second structure, each run end to end with
run_analysis.py from data made by tests/synthetic/make_synthetic.py (tests/synthetic/data/, SHA-256 in the specs).

Known structure, 8 areas by 8 strata, 10,000 individuals per cell, cases drawn binomially (seed 2026). The tolerances
are set here, before the run:
  (a) known_equal     the same share, 0.20, in every cell: |coAUC* - 50| <= 1.5 and |coAUC - 50| <= 1.5 points, and
                      |VPC* of the A-SD strata, corrected| <= 0.1 points
  (b) known_additive  shares that are the sum of an area term and a stratum term: CMI <= 1.0%
  (c) known_modified  the additive table with modification placed in area A3, stratum 5 (+0.10) and area A6,
                      stratum 2 (-0.08): these two A-SD strata have the largest |stratum ARD modification component|,
                      with the sign placed, and stratum 5 has the largest mean squared component
Second structure:
  second_long         a long table with 7 areas, 3 dimensions, 4 quarters, masked cells and an area-quarter not
                      reported, level publication: the run passes every check, the build finds the masked cells and
                      the area-quarter, the national total reconciles, and H2 to H6, the bootstrap and random-effects
                      comparisons and the Stata kit are made
  second_long without its margins  the same table with every published margin removed (strata only, cells still
                      masked): the build stops with a message that names the question of the margins (B10), before
                      the masking handlings
  second_microdata    respondent records with missing outcomes, a record outside the spec and a survey weight: the
                      stratum table of the hub equals the table the records were drawn to, the records left out are
                      counted, and the weighted version is made
The benchmark (spec V6; Johan, 2026-11-21): second_long carries one stated for the analysed case (at most 20% events),
second_microdata one stated for the published direction and converted (at least 65% in fair or good health, so at most
35% in poor health). For each: the locked keys equal the spec and the comparisons recomputed from the arrays (overall
share, areas by crude share and by EAR, A-SD strata); the full report states the benchmark, its source, the statement
for the published direction where given, and the comparisons of Question 1; the report sheet draws one benchmark line,
names it in the legend and in the answer to Question 1; the analysis log records it (with the stated value and its
conversion); and, both runs being rendered as PDF, the labels of the report sheet lie inside their column and the page.
v1.5.0 (task item c): the known structure (a) in each design with one grouping, the areas and the strata of known_equal
(tests/synthetic/make_one.py), with the tolerances of (a) for the coAUC*, the coAUC and the VPC* of the groups.
v1.6.0 (task item 1.3): the full report writes the benchmark as "..., met at or below it. Source of the benchmark:
<source>", with a full stop added only where the source lacks one.
Run: python tests/synthetic/test_synthetic.py [--out <folder>]
"""
import argparse
import copy
import csv
import json
import os
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
import run_analysis  # noqa: E402
from hub import spec as specmod  # noqa: E402

DATA = os.path.join(ROOT, "tests", "synthetic", "data")
KNOWN = {"area": {"variable": "area", "label": "area", "plural": "areas", "margin": "All areas",
                  "categories": [{"label": f"A{i}", "code": i, "short": f"A{i}"} for i in range(1, 9)]},
         "sociodemographic": [
             {"variable": "sex", "name": "sex", "label": "sex", "margin": "All",
              "categories": [{"label": "Men", "text": "men"}, {"label": "Women", "text": "women"}]},
             {"variable": "age", "name": "age", "label": "age group", "margin": "All",
              "categories": [{"label": x, "display": x.replace("-", "–"), "text": "aged " + x.replace("-", "–")}
                             for x in ("18-34", "35-49", "50-64", "65+")]}],
         "period": {"variable": "year", "label": "year", "plural": "years", "periods": ["2026"], "pooled": True},
         "settings": {"B": 200}, "masking": {"primary": "complete_case", "sensitivity": []}, "sensitivity_extra": [],
         "design_constants": [], "figures": {"examples": ["A1", "A4", "A8"]}, "units": {"singular": "person", "plural": "persons"},
         "outcomes": [{"alias": "kn", "label": "Known", "case": "cases", "denominator": "total",
                       "direction": "A case is a person with the outcome. A higher share is worse.", "higher_is_worse": True,
                       "case_words": {"singular": "case", "plural": "cases"}}],
         "report": {"title": "Known structure (synthetic)"}, "level": "standard", "report_language": "en", "toolkit": {}}


def known_spec(name, out):
    s = copy.deepcopy(KNOWN)
    path = os.path.join(DATA, f"{name}.csv")
    s.update(id=f"SYN-20261121-{name.replace('_', '-')}", purpose=f"Test of the hub on synthetic data of known structure ({name}).",
             source=dict(profile="long_table", dataset=f"Synthetic table {name}", url="https://github.com/Lund-University-Social-Epidemiology/smaihda-hub",
                         extract_date="2026-11-21", legal_status="Synthetic data made by the code of the repository", licence="MIT",
                         files=[dict(path=path, sha256=specmod.sha256_file(path))], measures=["cases", "total"]))
    p = os.path.join(out, f"{name}.yaml")
    with open(p, "w", encoding="utf-8") as f:
        yaml.safe_dump(s, f, sort_keys=False, allow_unicode=True)
    return p


def load(out, pid):
    with open(os.path.join(out, f"{pid}_results_locked.json"), encoding="utf-8") as f:
        return json.load(f)


def benchmark_checks(chk, o, pid, spec_path, sub):
    """The benchmark of the outcome (spec V6, results R15, full report F8, sheet S10, analysis log): stated for the
    analysed case in second_long, stated for the published direction and converted in second_microdata."""
    sp = specmod.load(spec_path)
    oc = sp["outcomes"][0]
    al, bm = oc["alias"], oc["benchmark"]
    L = load(o, pid)
    S, A = L["scalars"], L["arrays"]
    v = lambda k: S[k]["value"]
    prev = v(f"{al}.prevalence")
    b = float(bm["value"])
    met = lambda x: x <= b + 1e-9
    ok = (v(f"{al}.bm.value") == b and v(f"{al}.bm.met") == (1 if met(prev) else 0) and abs(v(f"{al}.bm.diff") - (prev - b)) < 1e-12
          and v(f"{al}.bm.areas_crude_met") == sum(met(100 * r["p"]) for r in A["areas"][al])
          and v(f"{al}.bm.areas_ear_met") == sum(met(100 * r["EAR"]) for r in A["areas"][al])
          and v(f"{al}.bm.strata_met") == sum(met(100 * c["p"]) for c in A["cells"][al])
          and (f"{al}.bm.published" in S) == ("published" in bm))
    chk(f"{sub}: benchmark {b:g}%: the locked keys equal the spec and the comparisons recomputed from the arrays "
        f"(overall share {prev:.1f}%, {'met' if met(prev) else 'not met'})", ok, "")
    with open(os.path.join(o, f"{pid}_full_report.md"), encoding="utf-8") as f:
        text = f.read()
    want = [f"The benchmark is a share of {oc['case_words']['plural']} of at most {b:.1f}%, met at or below it. Source of the "
            f"benchmark: {bm['source']}{specmod.full_stop(bm['source'])}",                       # v1.6.0, task item 1.3
            ("The overall share met the benchmark of" if met(prev) else "The overall share did not meet the benchmark of"),
            "met it by their crude share and"]
    if "published" in bm:
        want.append(f"It was stated for the published direction as {float(bm['published']['value']):.1f}% and is converted to "
                    f"the analysed case as 100% minus that value.")
    miss = [w for w in want if w not in text]
    chk(f"{sub}: the full report states the benchmark, its source{', its statement for the published direction' if 'published' in bm else ''} "
        f"and the comparisons of Question 1", not miss, f"missing: {miss[:2]}")
    with open(os.path.join(o, f"{pid}_report_sheet.html"), encoding="utf-8") as f:
        h = f.read()
    chk(f"{sub}: the report sheet draws one benchmark line, names it in the legend and in the answer to Question 1",
        h.count(f'data-k="{al}.bm.value"') == 1 and "Benchmark, met at or below it" in h and "The benchmark, at most" in h,
        f"{h.count(f'data-k=\"{al}.bm.value\"')} lines")
    with open(os.path.join(o, f"{pid}_analysis_log.md"), encoding="utf-8") as f:
        log = f.read()
    row = [l for l in log.splitlines() if l.startswith("| Stage 1 | Benchmark |")]
    ok = len(row) == 1 and f"at most {bm['value']}%" in row[0]
    if "published" in bm:
        ok = ok and f"Stated for the published direction as {bm['published']['value']}% ({bm['published']['wording']})" in row[0]
    chk(f"{sub}: the analysis log records the benchmark{' with the stated value and its conversion' if 'published' in bm else ''}",
        ok, row[0][:200] if row else "no row")
    with open(os.path.join(o, f"{pid}_checks.txt"), encoding="utf-8") as f:
        lay = [l.strip() for l in f if l.startswith("7. layout")]
    chk(f"{sub}: every label and every word of the text of the report sheet lie inside their column and the page",
        lay and all(l.endswith(" 0 outside") for l in lay),
        "; ".join(lay))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="synthetic_")
    os.makedirs(out, exist_ok=True)
    res = []
    chk = lambda name, ok, d="": res.append((name, bool(ok), d))

    def run(spec_path, sub, pdf=False):
        o = os.path.join(out, sub)
        try:
            r = run_analysis.run(spec_path, o, pdf=pdf, skip_manifest=True)
            chk(f"{sub}: the run passes every check and builds the package", r["package"], "")
            return o
        except Exception as e:                                       # noqa: BLE001
            chk(f"{sub}: the run passes every check and builds the package", False, str(e)[:300])
            return None

    for name in ("known_equal", "known_additive", "known_modified"):
        sp = known_spec(name, out)
        o = run(sp, name)
        if not o:
            continue
        L = load(o, f"SYN-20261121-{name.replace('_', '-')}")
        S, A = L["scalars"], L["arrays"]
        v = lambda k: S[k]["value"]
        if name == "known_equal":
            chk("(a) coAUC* within 1.5 points of 50", abs(v("kn.AUC_s") - 50) <= 1.5, f"{v('kn.AUC_s'):.3f}")
            chk("(a) coAUC within 1.5 points of 50", abs(v("kn.AUC") - 50) <= 1.5, f"{v('kn.AUC'):.3f}")
            chk("(a) VPC* of the A-SD strata, corrected, within 0.1 points of 0", abs(v("kn.VPC_ASD_c")) <= 0.1, f"{v('kn.VPC_ASD_c'):.4f}")
        elif name == "known_additive":
            chk("(b) CMI at most 1.0%", v("kn.CMI") <= 1.0, f"{v('kn.CMI'):.3f}")
        else:
            top = sorted(A["cells"]["kn"], key=lambda c: -abs(c["gamma"]))[:2]
            got = {(c["cntry"], int(c["sd"]), c["gamma"] > 0) for c in top}
            chk("(c) the two largest |modification components| are the placed ones, with their signs",
                got == {("A3", 5, True), ("A6", 2, False)}, f"{sorted(got)}")
            chk("(c) stratum 5 has the largest mean squared modification component", int(v("kn.d.gamma_msq_top_sd")) == 5,
                f"{v('kn.d.gamma_msq_top_sd')}")
    # second structure, long table
    o = run(os.path.join(HERE, "second_long.yaml"), "second_long", pdf=True)
    if o:
        benchmark_checks(chk, o, "SYN-20261121-second-long", os.path.join(HERE, "second_long.yaml"), "second_long")
    if o:
        pid = "SYN-20261121-second-long"
        with open(os.path.join(o, f"{pid}_data_report.json"), encoding="utf-8") as f:
            c = json.load(f)["checks"]["ev"]
        chk("second_long: 16 stratum-quarters masked", c["stratum_periods_masked"] == 16, f"{c['stratum_periods_masked']}")
        chk("second_long: 1 area-quarter not reported (Area E, 2026-Q2)",
            c["area_periods_nonreported_list"] == [["Area E", "2026-Q2"]], f"{c['area_periods_nonreported_list']}")
        chk("second_long: published total = analysed + masked", c["national_reconciliation_pass"])
        L = load(o, pid)
        tags = sorted({r["tag"] for r in L["arrays"]["sensitivity"]})
        chk("second_long: the sensitivity versions H1 to H6", tags == ["H1", "H2", "H3", "H4", "H5", "H6"], f"{tags}")
        chk("second_long: the bootstrap comparison (level publication)", bool(L["arrays"].get("bootstrap")))
        chk("second_long: the random-effects comparison (level publication)", "ev.re.strata.tau2" in L["scalars"])
        chk("second_long: the Stata kit", os.path.isdir(os.path.join(o, f"{pid}_stata_kit")))
    # second structure, long table without its published margins (B10)
    rows = list(csv.DictReader(open(os.path.join(DATA, "second_long.csv"), encoding="utf-8")))
    keep = [r for r in rows if "All" not in (r["sex"], r["age"], r["education"]) and r["area"] != "All areas"]
    nm = os.path.join(out, "second_long_nomargins.csv")
    with open(nm, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(keep)
    with open(os.path.join(HERE, "second_long.yaml"), encoding="utf-8") as f:
        sp = yaml.safe_load(f)
    sp["source"]["files"] = [dict(path=nm, sha256=specmod.sha256_file(nm))]
    sp["level"] = "standard"
    nm_spec = os.path.join(out, "second_long_nomargins.yaml")
    with open(nm_spec, "w", encoding="utf-8") as f:
        yaml.safe_dump(sp, f, sort_keys=False, allow_unicode=True)
    try:
        run_analysis.run(nm_spec, os.path.join(out, "second_long_nomargins"), pdf=False, package=False, skip_manifest=True)
        chk("second_long without its margins: the build stops with the question of the margins", False, "it ran")
    except Exception as e:                                       # noqa: BLE001
        chk("second_long without its margins: the build stops with the question of the margins",
            "publishes no area total" in str(e) and "Question for the user: does the source publish these margins" in str(e),
            str(e)[:200])
    # second structure, microdata
    o = run(os.path.join(HERE, "second_microdata.yaml"), "second_microdata", pdf=True)
    if o:
        benchmark_checks(chk, o, "SYN-20261121-second-micro", os.path.join(HERE, "second_microdata.yaml"), "second_microdata")
        pid = "SYN-20261121-second-micro"
        with open(os.path.join(DATA, "second_microdata_table.csv"), encoding="utf-8") as f:
            want = {(r["region"], r["sex"], r["agegroup"]): (int(r["n"]), int(r["cases"])) for r in csv.DictReader(f)}
        sp = specmod.load(os.path.join(HERE, "second_microdata.yaml"))
        names = {c["code"]: c["label"] for c in sp["area"]["categories"]}
        with open(os.path.join(o, f"{pid}_stratum_table_ph.csv"), encoding="utf-8") as f:
            got = {(r["area_label"], r["sex"], r["age4"]): (int(r["n"]), int(r["cases"])) for r in csv.DictReader(f)}
        chk("second_microdata: the stratum table equals the table the records were drawn to", got == want,
            f"{len(got)} and {len(want)} strata, {sum(got.get(k) != v for k, v in want.items())} differ")
        with open(os.path.join(o, f"{pid}_data_report.json"), encoding="utf-8") as f:
            ex = json.load(f)["checks"]["records_excluded"]
        chk("second_microdata: the record outside the spec and the missing outcomes are left out and counted",
            ex.get("area not in the spec") == 1 and ex.get("ph: outcome missing or not valid", 0) > 0, f"{ex}")
        L = load(o, pid)
        chk("second_microdata: the weighted version", any(r["tag"] == "w" for r in L["arrays"]["sensitivity"]))
    # v1.5.0 (task item c): the known structure (a), the same share everywhere, in each design with one grouping, from the
    # areas and from the strata of known_equal (tests/synthetic/make_one.py): the same tolerances as for the A-SD strata
    import make_one  # noqa: E402
    for name, sp1 in make_one.write(os.path.join(out, "one_grouping"), ["equal_areas", "equal_strata"]).items():
        o = run(sp1, name)
        if not o:
            continue
        sx = specmod.load(sp1)
        L = load(o, sx["id"])
        v = lambda k: L["scalars"][k]["value"]
        G = specmod.group_words(sx)[1]
        chk(f"{name} (design {sx['design']}): coAUC* and coAUC of the {G} within 1.5 points of 50, and the VPC* of the {G}, "
            f"corrected, within 0.1 points of 0",
            abs(v("ev.AUC_s") - 50) <= 1.5 and abs(v("ev.AUC") - 50) <= 1.5 and abs(v("ev.VPC_ASD_c")) <= 0.1,
            f"{v('ev.AUC_s'):.3f} {v('ev.AUC'):.3f} {v('ev.VPC_ASD_c'):.4f}")
        chk(f"{name}: the groups are the cells of the engine ({'8 areas, 1 stratum' if sx['design'] == 'areas' else '1 area, 8 strata'})",
            v("ev.K_all") == 8 and v("ev.grid") == 8)
    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + d if d else ''}")
    print(f"synthetic/test_synthetic: {n_ok} of {len(res)} checks passed (output in {out})")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
