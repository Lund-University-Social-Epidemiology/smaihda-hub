"""
Stress case of the scope of v1.0.0 (Johan, 2026-11-21, item D): many areas and strata, rendered at level publication.

The script generates a synthetic stratum table (seed 2026; written to the output folder, not committed): 60 areas,
three sociodemographic dimensions (sex 2, age group 4, education 3: 24 strata), three outcomes, individuals per
stratum drawn from 10 to 400 so that some strata fall below the small-stratum size (30) but none below settings.minn
(10), and cases from a logistic model with
an area term, a stratum term and modification in a few area-strata. It runs the hub end to end with run_analysis.run
(level publication, B 200, the report sheet as PDF) and checks:
  - the run passes the three checks of the reports (full report, figures, report sheet) and builds the package;
  - the analysis log holds the three scope warnings (areas, strata, outcomes beyond the tested ranges), each with its
    question for the user (V5);
  - the same table with individuals drawn from 8 (strata below minn; P7, Johan, 2026-11-21) runs to the end with every
    check passed (full report, figures, report sheet with the layout of its labels), its derived quantities apply the
    engine's minn rule (K_std and the individuals below minn equal the engine's K_std and N_excl, every stratum below
    minn has a null decomposition and every other a value), the figures record each stratum below minn by the rule,
    and the full report states their number and the measures that leave them out. hub/derived.py asserts the
    identities of the Tjur readings, p*, the uncorrected decomposition and the coAUC*EAR with the engine on the way.
The layout at this size is judged by eye beyond the check of the labels (Figures 3b and S2 and page 1 of the sheet are
sent to Johan). Before P7, the variant from 8 stopped with the question of hub/derived.py D9.
Run: python tests/stress/test_stress.py [--out <folder>] [--no-pdf]
"""
import argparse
import collections
import csv
import json
import math
import os
import re
import sys
import tempfile

import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
import run_analysis  # noqa: E402
from hub import spec as specmod  # noqa: E402

PID = "SYN-20261121-stress"
N_AREAS = 60
SEX, AGE, EDU = ["Men", "Women"], ["16-29", "30-49", "50-64", "65+"], ["Basic", "Secondary", "Higher"]
OUTCOMES = [("aa", "First outcome", -2.2), ("bb", "Second outcome", -1.5), ("cc", "Third outcome", -2.8)]


def make(out, n_min=10, tag=""):
    rng = np.random.default_rng(2026)
    rows = []
    area_eff = rng.normal(0, 0.25, N_AREAS)
    for oi, (al, _, b0) in enumerate(OUTCOMES):
        for a in range(1, N_AREAS + 1):
            for si, s in enumerate(SEX):
                for ai, ag in enumerate(AGE):
                    for ei, ed in enumerate(EDU):
                        sd = si * 12 + ai * 3 + ei + 1
                        n = int(rng.integers(n_min, 401))
                        eta = b0 + area_eff[a - 1] + 0.25 * si + 0.35 * ai - 0.3 * ei + 0.1 * oi
                        if (a % 17 == 0 and sd in (5, 20)) or (a % 23 == 0 and sd == 11):
                            eta += 0.9                                     # modification in a few area-strata
                        p = 1 / (1 + math.exp(-eta))
                        rows.append(dict(area=a, strata_sociodem_id=sd, strata_global_id=a * 100 + sd, sex=si + 1,
                                         age=ai + 1, edu=ei + 1, outcome=al, n=n, cases=int(rng.binomial(n, p))))
    table = os.path.join(out, f"stress_stratum_table{tag}.csv")
    with open(table, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    spec = dict(
        id=PID, purpose="Stress case of the hub: many areas, strata and outcomes.", level="publication",
        report_language="en",
        source=dict(profile="stratum_table", dataset="Synthetic stratum table of the stress case",
                    url="https://github.com/Lund-University-Social-Epidemiology/smaihda-hub", extract_date="2026-11-21",
                    legal_status="Synthetic data made by the code of the repository", licence="MIT",
                    files=[dict(path=table, sha256=specmod.sha256_file(table))], measures=["n", "cases"]),
        units=dict(singular="person", plural="persons"),
        outcomes=[dict(alias=al, label=lab, filter=dict(outcome=al), case="cases", denominator="n",
                       direction="A case is a person with the outcome. A higher share is worse.", higher_is_worse=True,
                       case_words=dict(singular="case", plural="cases")) for al, lab, _ in OUTCOMES],
        area=dict(variable="area", label="area", plural="areas", margin="All areas",
                  categories=[dict(label=f"Area {a:02d}", code=a, short=f"A{a:02d}") for a in range(1, N_AREAS + 1)]),
        sociodemographic=[
            dict(variable="sex", name="sex", label="sex", margin="All",
                 categories=[dict(label=x, text=x.lower(), code=i + 1) for i, x in enumerate(SEX)]),
            dict(variable="age", name="age", label="age group", margin="All",
                 categories=[dict(label=x, display=x.replace("-", "–"), text="aged " + x.replace("-", "–"), code=i + 1)
                             for i, x in enumerate(AGE)]),
            dict(variable="edu", name="edu", label="education", margin="All",
                 categories=[dict(label=x, text=f"with {x.lower()} education", code=i + 1) for i, x in enumerate(EDU)])],
        period=dict(variable="none", label="table", plural="tables", periods=["cross-section"], pooled=True),
        settings=dict(B=200), masking=dict(primary="complete_case", sensitivity=[]), sensitivity_extra=[],
        design_constants=[], figures=dict(examples=["A17", "A30", "A46"]), report=dict(title="Stress case"), toolkit={})
    sp = os.path.join(out, f"stress_spec{tag}.yaml")
    with open(sp, "w", encoding="utf-8") as f:
        yaml.safe_dump(spec, f, sort_keys=False, allow_unicode=True)
    return sp


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    ap.add_argument("--no-pdf", action="store_true")
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="stress_")
    os.makedirs(out, exist_ok=True)
    sp = make(out)
    run = os.path.join(out, "run")
    res = []
    chk = lambda name, ok, d="": res.append((name, bool(ok), d))
    try:
        run_analysis.run(sp, run, pdf=not a.no_pdf, skip_manifest=True)
        chk("the run passes the checks of the full report, the figures and the report sheet, and builds the package", True)
    except Exception as e:                                       # noqa: BLE001
        chk("the run passes the checks of the full report, the figures and the report sheet, and builds the package",
            False, str(e)[:400])
    log = os.path.join(run, f"{PID}_analysis_log.md")
    txt = open(log, encoding="utf-8").read() if os.path.exists(log) else ""
    warns = re.findall(r"WARNING (\d+) (areas|strata|outcomes), outside the tested range", txt)
    chk("the analysis log holds the three scope warnings, each with its question",
        sorted(w[1] for w in warns) == ["areas", "outcomes", "strata"] and txt.count("Question for the user") >= 3,
        f"{warns}")
    ck = os.path.join(run, f"{PID}_checks.txt")
    if os.path.exists(ck):
        for line in open(ck, encoding="utf-8"):
            if re.match(r"^(1\. keys|2\. numbers|figures:|2\. plotted|7\. layout)", line):
                print("NOTE " + line.strip())
    sp8 = make(out, n_min=8, tag="_below_minn")
    run8 = os.path.join(out, "run_below_minn")
    try:
        run_analysis.run(sp8, run8, pdf=not a.no_pdf, skip_manifest=True)
        chk("strata from 8 individuals (below minn): the run passes the checks of the full report, the figures and the "
            "report sheet, and builds the package", True)
    except Exception as e:                                       # noqa: BLE001
        chk("strata from 8 individuals (below minn): the run passes the checks of the full report, the figures and the "
            "report sheet, and builds the package", False, str(e)[:400])
    lk = os.path.join(run8, f"{PID}_results_locked.json")
    if os.path.exists(lk):
        with open(lk, encoding="utf-8") as f:
            L = json.load(f)
        S, A = L["scalars"], L["arrays"]
        v = lambda k: S[k]["value"]
        nb = {al: v(f"{al}.d.n_below_minn") for al, _, _ in OUTCOMES}
        dec = ("Delta", "gamma", "gamma_se", "gamma_sig", "expected", "floor", "gammaprime", "dev_std_sig", "dev_std_wald", "reading")
        bad = []
        for al, _, _ in OUTCOMES:
            if not (v(f"{al}.d.K_std") == v(f"{al}.K_std") and v(f"{al}.d.N_below_minn") == v(f"{al}.N_excl")
                    and nb[al] == v(f"{al}.K_all") - v(f"{al}.K_std") and nb[al] > 0):
                bad.append(f"{al}: K_std or N_excl")
            for c in A["cells"][al]:
                small = c["n"] < 10
                if c["below_minn"] != small or any((c[f] is None) != small for f in dec):
                    bad.append(f"{al} {c['cntry']} {c['sd']}: n {c['n']}, below_minn {c['below_minn']}")
        chk("strata from 8: the derived quantities apply the minn rule of the engine (K_std and N_excl equal the engine's, "
            "a null decomposition exactly below minn)", not bad, "; ".join(bad[:3]) or
            f"strata below minn: {', '.join(f'{al} {n}' for al, n in nb.items())}")
        with open(os.path.join(run8, f"{PID}_figures_keys.csv"), encoding="utf-8") as f:
            recs = [r for r in csv.DictReader(f) if r["spec"] == "minn"]
        want = {(f"{w}_{al}", how) for al in nb for w, how in (("fig3b", "hatched"), ("fig3c", "hatched"), ("figS2", "left out"))}
        cnt = collections.Counter((r["figure"], r["written"]) for r in recs)
        chk("strata from 8: Figures 3b and 3c hatch, and Figure S2 leaves out, every stratum below minn",
            set(cnt) == want and all(cnt[k] == nb[k[0].split("_")[1]] for k in want),
            f"{len(recs)} records")
        with open(os.path.join(run8, f"{PID}_full_report.md"), encoding="utf-8") as f:
            text = f.read()
        chk("strata from 8: the full report states, per outcome, the strata below minn and the measures that leave them out",
            text.count("than the minimum size of the engine, minn = 10") == 3
            and text.count("left out of the measures that give every stratum the same weight") == 3, "")
        ck8 = os.path.join(run8, f"{PID}_checks.txt")
        for line in open(ck8, encoding="utf-8"):
            if re.match(r"^(2\. numbers|figures:|2\. plotted|7\. layout)", line):
                print("NOTE (from 8) " + line.strip())
    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + d if d else ''}")
    print(f"stress/test_stress: {n_ok} of {len(res)} checks passed (60 areas, 24 strata, 3 outcomes; output in {out})")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
