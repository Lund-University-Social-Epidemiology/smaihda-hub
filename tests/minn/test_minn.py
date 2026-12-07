"""
Hand-computed test of the strata below settings.minn (P7, Johan, 2026-11-21), in the manner of the S8 toy
(tests/golden/s8/test_toy.py): a small stratum table whose every value is computed here by hand, with exact fractions and
the definitions of SI-B and of the engine's rule, and compared with the locked results of a run of the hub.

The table: 3 areas (A, B, C) by 3 sociodemographic strata (groups 1 to 3), one outcome.
      area  group  n   cases   share
      A     1      20  2       0.10
      A     2      30  6       0.20
      A     3      20  8       0.40
      B     1      40  8       0.20
      B     2      20  6       0.30
      B     3      10  5       0.50     n = minn: in every measure; below small_stratum (15)
      C     1      20  6       0.30
      C     2      40  12      0.30
      C     3      5   4       0.80     n < minn (10): left out of the measures that give every stratum the same weight
The engine's rule (note of v1.6.2): a measure that counts cells applies minn, a measure that counts individuals uses
every cell. By hand, with the strata of n >= minn: p* = 2.3/8; EAR A = 0.7/3, B = 1.0/3, C = 0.6/2 (not 1.4/3); the
stratum ARD, the shared components and the modification components of the eight strata; the uncorrected
size-standardised partition and its shares; the standardised Tjur reading; coAUC*, coAUC* of the areas (area shares
from their strata of n >= minn) and coAUC*EAR. With every stratum: the crude shares of the areas (C = 22/65) and of the
groups (group 3 = 17/35), the crude partition and Tjur reading, the coAUC of the strata and of the areas, the
classification at the overall share (six strata flagged, the stratum below minn among them) and the Wilson interval of
the stratum below minn. Its fields of the decomposition are null.

Checks:
  1. the run, at level publication so that Figures 3b, 3c and S2 and the random-effects and bootstrap comparisons are
     drawn, passes every check of the full report, the figures and the report sheet (run_analysis.run, no PDF);
  2. every value above, from the locked file, within 1e-9 on the scale of the locked file (percent);
  3. the identities between the derived quantities and the engine: p*, the Tjur readings (crude and standardised)
     against the crude and uncorrected VPC* of the engine, the uncorrected decomposition (CCI, G and CMI shares)
     against V_A_s and V_SD_s of decompose(), the coAUC*EAR of the derived EARs against the engine's, K_std and
     N_below_minn against K_std and N_excl, the classification and Step 4 against the engine, CCI + G + CMI = 100;
  4. the figures record the stratum below minn by the rule (hatched in Figures 3b and 3c, left out of Figure S2), and the
     full report holds the sentences on the strata below minn and below small_stratum;
  5. minn = 1 puts every stratum in every measure (the same hand computation on all nine strata);
  6. example areas whose stratum of Figure 2 is below minn stop the run with the question (hub/build_results.py R14);
  7. minn = 25 leaves group 3 with no stratum of minn or more: the build stops with the question (hub/build_strata.py
     B11, the case of hub/derived.py D9), before the engine runs.
8 (v1.5.0, task item c): a group below minn in design areas and in design strata (tests/synthetic/make_one.py): the
run passes, the coAUC* equals the hand-computed AUC over the groups with n >= minn and the coAUC that over every group, and
the full report names the rule.
Run: python tests/minn/test_minn.py [--out <folder>]
"""
import argparse
import csv
import json
import math
import os
import sys
import tempfile
from fractions import Fraction as Fr

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
import run_analysis  # noqa: E402
from hub import spec as specmod  # noqa: E402

PID = "MINN-20261121-hand"
TOL = 1e-9
CELLS = [("A", 1, 20, 2), ("A", 2, 30, 6), ("A", 3, 20, 8), ("B", 1, 40, 8), ("B", 2, 20, 6), ("B", 3, 10, 5),
         ("C", 1, 20, 6), ("C", 2, 40, 12), ("C", 3, 5, 4)]
CODE = {"A": 1, "B": 2, "C": 3}


def mean(xs):
    xs = list(xs)
    return sum(xs, Fr(0)) / len(xs)


def auc(w, p):
    """The AUC of scores p with weights w (cases w p, non-cases w (1 - p)), ties counted half: by pairs, by hand."""
    cases = [wi * pi for wi, pi in zip(w, p)]
    non = [wi * (1 - pi) for wi, pi in zip(w, p)]
    conc = sum(cases[i] * sum(non[j] for j in range(len(p)) if p[j] < p[i]) for i in range(len(p)))
    ties = sum(cases[i] * sum(non[j] for j in range(len(p)) if p[j] == p[i]) for i in range(len(p)))
    return (conc + Fr(1, 2) * ties) / (sum(cases) * sum(non))


def hand(minn):
    """Every value of the case by hand, as exact fractions (shares as proportions)."""
    p = {(a, s): Fr(c, n) for a, s, n, c in CELLS}
    n = {(a, s): n_ for a, s, n_, _ in CELLS}
    ev = {(a, s): c for a, s, _, c in CELLS}
    keep = [k for k in p if n[k] >= minn]
    areas, groups = sorted({a for a, _ in p}), sorted({s for _, s in p})
    N, C = sum(n.values()), sum(ev.values())
    prev = Fr(C, N)
    H = dict(N=N, cases=C, prev=prev, K=len(p), K_std=len(keep), n_below=len(p) - len(keep),
             N_below=sum(n[k] for k in p if k not in keep))
    pstar = mean(p[k] for k in keep)
    EAR = {a: mean(p[k] for k in keep if k[0] == a) for a in areas}
    crude = {a: Fr(sum(ev[k] for k in p if k[0] == a), sum(n[k] for k in p if k[0] == a)) for a in areas}
    Delta = {k: p[k] - EAR[k[0]] for k in keep}
    delta = {s: mean(Delta[k] for k in keep if k[1] == s) for s in groups}
    gamma = {k: Delta[k] - delta[k[1]] for k in keep}
    expected = {k: EAR[k[0]] + delta[k[1]] for k in keep}
    sdp = {s: Fr(sum(ev[k] for k in p if k[1] == s), sum(n[k] for k in p if k[1] == s)) for s in groups}
    # uncorrected size-standardised partition (decompose(), the block of n >= minn) and the shares of SI-B B.1
    VA_s = mean((EAR[k[0]] - pstar) ** 2 for k in keep)
    VSD_s = mean(Delta[k] ** 2 for k in keep)
    VI_s = mean(p[k] * (1 - p[k]) for k in keep)
    Vb = mean((p[k] - pstar) ** 2 for k in keep)
    den_s = pstar * (1 - pstar)
    H.update(pstar=pstar, EAR=EAR, crude=crude, Delta=Delta, delta=delta, gamma=gamma, expected=expected, sdp=sdp, p=p,
             V_A_s=VA_s, V_SD_s=VSD_s, V_I_s=VI_s, VPC_A_s=VA_s / den_s, VPC_ASD_s=(VA_s + VSD_s) / den_s,
             std_unc_cci=VA_s / Vb, std_unc_g=mean(delta[k[1]] ** 2 for k in keep) / Vb,
             std_unc_cmi=mean(gamma[k] ** 2 for k in keep) / Vb)
    # standardised Tjur reading (equal weights, n >= minn) and crude Tjur reading (every stratum, weights n)
    rc = sum(p[k] ** 2 for k in keep) / sum(p[k] for k in keep)
    rn = sum(p[k] * (1 - p[k]) for k in keep) / sum(1 - p[k] for k in keep)
    H["tjur_std_diff"] = rc - rn
    rc = sum(n[k] * p[k] ** 2 for k in p) / sum(n[k] * p[k] for k in p)
    rn = sum(n[k] * p[k] * (1 - p[k]) for k in p) / sum(n[k] * (1 - p[k]) for k in p)
    H["tjur_crude_diff"] = rc - rn
    # crude partition (every stratum)
    na = {a: sum(n[k] for k in p if k[0] == a) for a in areas}
    VA = sum(na[a] * (crude[a] - prev) ** 2 for a in areas) / N
    VSD = sum(n[k] * (p[k] - crude[k[0]]) ** 2 for k in p) / N
    H.update(VPC_A=VA / (prev * (1 - prev)), VPC_ASD=(VA + VSD) / (prev * (1 - prev)))
    # discrimination: coAUC (individuals, every stratum), coAUC* (strata of n >= minn, equal weight)
    allk = list(p)
    H["AUC"] = auc([n[k] for k in allk], [p[k] for k in allk])
    H["AUC_area"] = auc([na[a] for a in areas], [crude[a] for a in areas])
    H["AUC_s"] = auc([1] * len(keep), [p[k] for k in keep])
    ka = [a for a in areas if any(k[0] == a for k in keep)]
    H["AUC_area_s"] = auc([1] * len(ka), [Fr(sum(ev[k] for k in keep if k[0] == a), sum(n[k] for k in keep if k[0] == a))
                                          for a in ka])
    H["coAUC_EAR"] = auc([1] * len(areas), [EAR[a] for a in areas])
    # classification at the overall share (every stratum)
    hr = [k for k in p if p[k] >= prev]
    TP = sum(ev[k] for k in hr); FP = sum(n[k] - ev[k] for k in hr)
    FN = C - TP; TN = (N - C) - FP
    H.update(n_flag=len(hr), sens=Fr(TP, TP + FN), spec=Fr(TN, TN + FP), ppv=Fr(TP, TP + FP), hr=hr)
    return H


def wilson(c, n, z=1.96):
    ph = c / n
    d = 1 + z * z / n
    m = (ph + z * z / (2 * n)) / d
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return m - h, m + h


def write_inputs(out, minn=10, examples=None, tag="", level="publication"):
    table = os.path.join(out, "minn_stratum_table.csv")
    if not os.path.exists(table):
        with open(table, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["area", "strata_sociodem_id", "strata_global_id", "grp", "outcome", "n", "cases"])
            w.writeheader()
            for a, s, n, c in CELLS:
                w.writerow(dict(area=CODE[a], strata_sociodem_id=s, strata_global_id=CODE[a] * 10 + s, grp=s, outcome="hc",
                                n=n, cases=c))
    spec = dict(
        id=PID, purpose="Hand-computed test of the strata below settings.minn.", level=level, report_language="en",
        source=dict(profile="stratum_table", dataset="Invented stratum table of the test of minn",
                    url="https://github.com/Lund-University-Social-Epidemiology/smaihda-hub", extract_date="2026-11-21",
                    legal_status="Invented counts made by the code of the repository", licence="MIT",
                    files=[dict(path=table, sha256=specmod.sha256_file(table))], measures=["n", "cases"]),
        units=dict(singular="individual", plural="individuals"),
        outcomes=[dict(alias="ty", label="Test outcome", filter=dict(outcome="hc"), case="cases", denominator="n",
                       direction="A case is an individual with the outcome. A higher share is worse.", higher_is_worse=True,
                       case_words=dict(singular="case", plural="cases"))],
        area=dict(variable="area", label="area", plural="areas", margin="All areas",
                  categories=[dict(label=f"Area {x}", code=CODE[x], short=x) for x in "ABC"]),
        sociodemographic=[dict(variable="grp", name="grp", label="group", margin="All",
                               categories=[dict(label=f"Group {i}", text=f"in group {i}", code=i) for i in (1, 2, 3)])],
        period=dict(variable="none", label="table", plural="tables", periods=["cross-section"], pooled=True),
        settings=dict(B=200, minn=minn, small_stratum=15), masking=dict(primary="complete_case", sensitivity=[]),
        sensitivity_extra=[], design_constants=[], figures=dict(examples=examples) if examples else {},
        report=dict(title="Hand-computed test of minn"), toolkit={})
    sp = os.path.join(out, f"spec{tag}.yaml")
    with open(sp, "w", encoding="utf-8") as f:
        yaml.safe_dump(spec, f, sort_keys=False, allow_unicode=True)
    return sp


def compare(res, chk, S, A, H, label):
    """Every hand value against the locked file (percent for shares and measures, as stored)."""
    def val(name, key, want, scale=100):
        got = S[key]["value"]
        res_ok = got is not None and abs(got - scale * float(want)) <= TOL * max(1, scale)
        return res_ok, f"{name}: hand {scale * float(want)!r}, hub {got!r} ({key})"
    rows = [("p*", "ty.pstar", H["pstar"]), ("p* (derived)", "ty.d.pstar", H["pstar"]),
            ("overall share", "ty.prevalence", H["prev"]),
            ("V_A_s", "ty.comp.V_A_s", H["V_A_s"], 1), ("V_SD_s", "ty.comp.V_SD_s", H["V_SD_s"], 1),
            ("V_I_s", "ty.comp.V_I_s", H["V_I_s"], 1),
            ("VPC* area, uncorrected", "ty.VPC_A_s", H["VPC_A_s"]), ("VPC* A-SD, uncorrected", "ty.VPC_ASD_s", H["VPC_ASD_s"]),
            ("CCI share, uncorrected", "ty.d.std_unc_cci", H["std_unc_cci"]), ("G share, uncorrected", "ty.d.std_unc_g", H["std_unc_g"]),
            ("CMI share, uncorrected", "ty.d.std_unc_cmi", H["std_unc_cmi"]),
            ("Tjur reading, standardised", "ty.d.tjur_std_diff", H["tjur_std_diff"]),
            ("Tjur reading, crude", "ty.d.tjur_crude_diff", H["tjur_crude_diff"]),
            ("VPC area, crude", "ty.VPC_A", H["VPC_A"]), ("VPC A-SD, crude", "ty.VPC_ASD", H["VPC_ASD"]),
            ("coAUC A-SD", "ty.AUC", H["AUC"]), ("coAUC area", "ty.AUC_area", H["AUC_area"]),
            ("coAUC* A-SD", "ty.AUC_s", H["AUC_s"]), ("coAUC* area", "ty.AUC_area_s", H["AUC_area_s"]),
            ("coAUC*EAR", "ty.coAUC_EAR", H["coAUC_EAR"]),
            ("sensitivity", "ty.sens", H["sens"]), ("specificity", "ty.spec", H["spec"]), ("PPV", "ty.ppv", H["ppv"]),
            ("strata flagged high risk", "ty.n_flag", H["n_flag"], 1),
            ("K_std (derived)", "ty.d.K_std", H["K_std"], 1), ("strata below minn", "ty.d.n_below_minn", H["n_below"], 1),
            ("individuals below minn", "ty.d.N_below_minn", H["N_below"], 1), ("K_std (engine)", "ty.K_std", H["K_std"], 1),
            ("N_excl (engine)", "ty.N_excl", H["N_below"], 1),
            ("lowest EAR", "ty.d.ear_min", min(H["EAR"].values())), ("highest EAR", "ty.d.ear_max", max(H["EAR"].values())),
            ("lowest crude share", "ty.d.crude_min", min(H["crude"].values())),
            ("highest crude share", "ty.d.crude_max", max(H["crude"].values())),
            ("lowest shared component", "ty.d.delta_min", min(H["delta"].values())),
            ("highest shared component", "ty.d.delta_max", max(H["delta"].values())),
            ("lowest modification component", "ty.d.gamma_min", min(H["gamma"].values())),
            ("highest modification component", "ty.d.gamma_max", max(H["gamma"].values())),
            ("lowest pooled group share", "ty.d.sd_pooled_min", min(H["sdp"].values())),
            ("highest pooled group share", "ty.d.sd_pooled_max", max(H["sdp"].values()))]
    bad, worst = [], 0.0
    for r in rows:
        ok, d = val(*r)
        if not ok:
            bad.append(d)
        else:
            worst = max(worst, abs(S[r[1]]["value"] - (r[3] if len(r) > 3 else 100) * float(r[2])))
    chk(f"{label}: {len(rows)} scalars equal the hand computation", not bad, "; ".join(bad[:4]) or f"largest difference {worst:.1e}")
    # arrays: every cell, every area, every group
    cells = {(c["cntry"], int(c["sd"])): c for c in A["cells"]["ty"]}
    keepset = {(a, s) for a, s, n, _ in CELLS if n >= int(S["meta_minn"]["value"])}
    bad, n_ = [], 0
    for a, s, nn, c in CELLS:
        x = cells[(a, s)]
        lo, hi = wilson(c, nn)
        want = dict(p=H["p"][(a, s)], crude=H["crude"][a], EAR=H["EAR"][a], delta=H["delta"][s])
        if (a, s) in keepset:
            want.update(Delta=H["Delta"][(a, s)], gamma=H["gamma"][(a, s)], expected=H["expected"][(a, s)])
        for f_, v in want.items():
            n_ += 1
            if abs(x[f_] - float(v)) > TOL:
                bad.append(f"{a}{s}.{f_}: hand {float(v)!r}, hub {x[f_]!r}")
        n_ += 2
        if abs(x["p_lo"] - lo) > TOL or abs(x["p_hi"] - hi) > TOL:
            bad.append(f"{a}{s} Wilson: hand {lo!r} {hi!r}, hub {x['p_lo']!r} {x['p_hi']!r}")
        if (a, s) not in keepset:
            n_ += 1
            nulls = [f_ for f_ in ("Delta", "gamma", "gamma_se", "gamma_sig", "expected", "floor", "gammaprime", "dev_std_sig",
                                   "dev_std_wald", "reading") if x[f_] is not None]
            if nulls or not x["below_minn"]:
                bad.append(f"{a}{s}: below minn {x['below_minn']}, fields not null {nulls}")
        elif x["below_minn"]:
            bad.append(f"{a}{s}: below_minn true at n {nn}")
    areas = {r["cntry"]: r for r in A["areas"]["ty"]}
    for a in "ABC":
        for f_, v in (("p", H["crude"][a]), ("EAR", H["EAR"][a]), ("ARD", H["EAR"][a] - H["pstar"])):
            n_ += 1
            if abs(areas[a][f_] - float(v)) > TOL:
                bad.append(f"area {a}.{f_}: hand {float(v)!r}, hub {areas[a][f_]!r}")
        n_ += 1
        if areas[a]["K_std"] != sum(1 for k in keepset if k[0] == a):
            bad.append(f"area {a}.K_std {areas[a]['K_std']}")
    sds = {int(r["sd"]): r for r in A["sd"]["ty"]}
    for s in (1, 2, 3):
        for f_, v in (("p", H["sdp"][s]), ("delta", H["delta"][s])):
            n_ += 1
            if abs(sds[s][f_] - float(v)) > TOL:
                bad.append(f"group {s}.{f_}: hand {float(v)!r}, hub {sds[s][f_]!r}")
    chk(f"{label}: the arrays (cells, areas, groups) equal the hand computation, and the stratum below minn has its "
        f"share, Wilson interval and null decomposition", not bad, "; ".join(bad[:4]) or f"{n_} values")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="minn_")
    os.makedirs(out, exist_ok=True)
    res = []
    chk = lambda name, ok, d="": res.append((name, bool(ok), d))

    # 1 to 4: minn = 10
    sp = write_inputs(out)
    run = os.path.join(out, "run")
    try:
        run_analysis.run(sp, run, pdf=False, package=False, skip_manifest=True)
        chk("1. the run passes every check of the full report, the figures and the report sheet", True)
    except Exception as e:                                       # noqa: BLE001
        chk("1. the run passes every check of the full report, the figures and the report sheet", False, str(e)[:400])
        return report(res, out)
    with open(os.path.join(run, f"{PID}_results_locked.json"), encoding="utf-8") as f:
        L = json.load(f)
    S, A = L["scalars"], L["arrays"]
    S["meta_minn"] = {"value": L["meta"]["settings"]["minn"]}
    H = hand(10)
    compare(res, chk, S, A, H, "2. minn = 10")
    # 3. identities between the derived quantities and the engine
    v = lambda k: S[k]["value"]
    ids = [("p* derived = engine pbar_s", abs(v("ty.d.pstar") - v("ty.pstar")) < 1e-12),
           ("standardised Tjur reading = uncorrected VPC* of the A-SD strata",
            abs(v("ty.d.tjur_std_diff") - v("ty.VPC_ASD_s")) < 1e-10),
           ("crude Tjur reading = crude VPC of the A-SD strata", abs(v("ty.d.tjur_crude_diff") - v("ty.VPC_ASD")) < 1e-10),
           ("uncorrected CCI share = V_A_s / (V_A_s + V_SD_s)",
            abs(v("ty.d.std_unc_cci") - 100 * v("ty.comp.V_A_s") / (v("ty.comp.V_A_s") + v("ty.comp.V_SD_s"))) < 1e-10),
           ("uncorrected G + CMI shares = V_SD_s / (V_A_s + V_SD_s)",
            abs(v("ty.d.std_unc_g") + v("ty.d.std_unc_cmi") - 100 * v("ty.comp.V_SD_s") / (v("ty.comp.V_A_s") + v("ty.comp.V_SD_s"))) < 1e-10),
           ("uncorrected CCI + G + CMI shares = 100", abs(v("ty.d.std_unc_sum") - 100) < 1e-10),
           ("coAUC*EAR of the derived EARs = coAUC*EAR of the engine",
            abs(100 * float(auc([1, 1, 1], [Fr(r["EAR"]) for r in A["areas"]["ty"]])) - v("ty.coAUC_EAR")) < 1e-9),
           ("K_std and individuals below minn = engine K_std and N_excl",
            v("ty.d.K_std") == v("ty.K_std") and v("ty.d.N_below_minn") == v("ty.N_excl")
            and v("ty.d.n_below_minn") == v("ty.K_all") - v("ty.K_std")),
           ("classification and Step 4 = engine", abs(v("ty.d.sens") - v("ty.sens")) < 1e-10
            and v("ty.d.dev_crude_wilson") == v("ty.step4_sig")),
           ("corrected CCI + G + CMI = 100 (engine three_way on the strata of n >= minn)", abs(v("ty.decomp_sum") - 100) < 1e-9),
           ("the stratum below minn is classified high risk with every stratum (Q6)", ("C", 3) in H["hr"] and v("ty.n_flag") == 6)]
    for name, ok in ids:
        chk(f"3. identity: {name}", ok)
    # 4. figures and full report
    with open(os.path.join(run, f"{PID}_figures_keys.csv"), encoding="utf-8") as f:
        recs = [r for r in csv.DictReader(f) if r["spec"] == "minn"]
    got = sorted((r["figure"], r["written"]) for r in recs)
    chk("4. the figures record the stratum below minn by the rule: hatched in Figures 3b and 3c, left out of Figure S2",
        got == [("fig3b_ty", "hatched"), ("fig3c_ty", "hatched"), ("figS2_ty", "left out")], str(got))
    with open(os.path.join(run, f"{PID}_full_report.md"), encoding="utf-8") as f:
        text = f.read()
    for name, s_ in (("the strata below minn and the measures that leave them out",
                      "1 of the 9 strata holds fewer individuals than the minimum size of the engine, minn = 10 (5 individuals). "
                      "As in the engine, it is left out of the measures that give every stratum the same weight"),
                     ("the measures that keep them", "It enters, with its own share and Wilson interval, every measure that "
                                                     "counts individuals"),
                     ("the strata below small_stratum and where they are not drawn",
                      "2 of the 9 strata hold fewer than 15 individuals (settings.small_stratum). They are not drawn in Figure "
                      "3a or in the strip plots of the report sheet"),
                     ("the rule of the figures", "Strata with fewer than 10 individuals, which have no stratum ARD, "
                                                 "modification component or expected share, are hatched in Figures 3b and 3c "
                                                 "and left out of Figure S2."),
                     ("the rule of the engine in the methods", "a measure that gives every stratum the same weight uses the "
                                                               "strata with at least minn individuals")):
        chk(f"4. the full report states {name}", s_ in text, s_[:80])

    # 5. minn = 1: every stratum in every measure
    sp1 = write_inputs(out, minn=1, tag="_minn1", level="standard")
    run1 = os.path.join(out, "run_minn1")
    try:
        run_analysis.run(sp1, run1, pdf=False, package=False, skip_manifest=True)
        with open(os.path.join(run1, f"{PID}_results_locked.json"), encoding="utf-8") as f:
            L1 = json.load(f)
        S1, A1 = L1["scalars"], L1["arrays"]
        S1["meta_minn"] = {"value": 1}
        compare(res, chk, S1, A1, hand(1), "5. minn = 1 (every stratum in every measure)")
    except Exception as e:                                       # noqa: BLE001
        chk("5. minn = 1: the run passes every check", False, str(e)[:300])

    # 6. example areas whose stratum of Figure 2 is below minn (group 3 has the largest shared component)
    sp2 = write_inputs(out, examples=["A", "B", "C"], tag="_examples", level="standard")
    try:
        run_analysis.run(sp2, os.path.join(out, "run_examples"), pdf=False, package=False, skip_manifest=True)
        chk("6. an example area below minn in the stratum of Figure 2 stops the run (R14)", False, "it ran")
    except Exception as e:                                       # noqa: BLE001
        m = str(e)
        chk("6. an example area below minn in the stratum of Figure 2 stops the run (R14), with its question",
            "fewer than settings.minn" in m and "Question for the user: choose example areas" in m, m[:200])

    # 7. minn = 25: group 3 reaches minn in no area (D9)
    sp3 = write_inputs(out, minn=25, tag="_minn25", level="standard")
    try:
        run_analysis.run(sp3, os.path.join(out, "run_minn25"), pdf=False, package=False, skip_manifest=True)
        chk("7. a group with no stratum of minn or more stops the build (B11, the case of D9)", False, "it ran")
    except Exception as e:                                       # noqa: BLE001
        m = str(e)
        chk("7. a group with no stratum of minn or more stops the build (B11, the case of D9), with its question",
            m.startswith("build:") and "reaches 25 individuals in no area" in m and "Question for the user: lower settings.minn" in m,
            m[:200])

    # 8 (v1.5.0, task item c): a group below minn in each design with one grouping (tests/synthetic/make_one.py) leaves
    # the coAUC* and the VPC* by the rule of the engine and enters the coAUC and the crude shares, without a stop: the
    # coAUC* equals the hand-computed AUC over the groups with n >= minn, the coAUC that over every group
    sys.path.insert(0, os.path.join(ROOT, "tests", "synthetic"))
    import make_one  # noqa: E402
    for name, sp1 in make_one.write(os.path.join(out, "one_grouping"), ["minn_areas", "minn_strata"]).items():
        o1 = os.path.join(out, name)
        try:
            run_analysis.run(sp1, o1, pdf=False, package=False, skip_manifest=True)
        except Exception as e:                                   # noqa: BLE001
            chk(f"8. {name}: the run passes every check", False, str(e)[:300])
            continue
        sx = specmod.load(sp1)
        with open(os.path.join(o1, f"{sx['id']}_results_locked.json"), encoding="utf-8") as f:
            L = json.load(f)
        S = L["scalars"]
        mn = sx["settings"]["minn"]
        rows = list(csv.DictReader(open(os.path.join(o1, f"{sx['id']}_stratum_table_ev.csv"), encoding="utf-8")))
        n = [int(r["n"]) for r in rows]
        p = [Fr(int(r["cases"]), int(r["n"])) for r in rows]
        keep = [i for i in range(len(n)) if n[i] >= mn]
        a_s = float(auc([1] * len(keep), [p[i] for i in keep])) * 100
        a_c = float(auc(n, p)) * 100
        full = open(os.path.join(o1, f"{sx['id']}_full_report.md"), encoding="utf-8").read()
        G = specmod.group_words(sx)
        chk(f"8. {name} (design {sx['design']}): one {G[0]} below minn = {mn}, left out of the coAUC* (hand-computed "
            f"over the {G[1]} with n >= minn) and kept in the coAUC (over every {G[0]}), with no stop, and the full report "
            f"says so",
            S["ev.d.n_below_minn"]["value"] == 1 and S["ev.K_std"]["value"] == S["ev.K_all"]["value"] - 1
            and abs(S["ev.AUC_s"]["value"] - a_s) < 1e-9 and abs(S["ev.AUC"]["value"] - a_c) < 1e-9
            and f"left out of the measures that give every {G[0]} the same weight, the VPC* and the coAUC*" in full,
            f"{S['ev.AUC_s']['value']} {a_s} {S['ev.AUC']['value']} {a_c}")
    return report(res, out)


def report(res, out):
    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + d if d else ''}")
    print(f"minn/test_minn: {n_ok} of {len(res)} checks passed (output in {out})")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
