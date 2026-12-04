"""
Golden VT test, part 4: the locked results file (hub/build_results.py) and the key catalogue.

From the raw extract and tests/golden/vt/spec.yaml the whole chain runs (build, lock, Python engine, R twin and
comparison, derived quantities, sensitivity analyses, results), and <ID>_results_locked.json must reproduce
tests/golden/vt/reference/VT_results_locked_v1.9.1.json:
  1. every scalar of the VT file whose key is kept or renamed in the hub (tests/golden/vt/key_map.py): value and
     interval limits identical as floating-point numbers, texts identical; the values of the glmer fits of the
     random-effects comparison under the rule of re_tolerance.py instead (Johan, 2026-11-21, decision a): identical
     at the precision at which the reports print them, and within a relative difference of 1e-5 (floor 1e-12);
  2. the arrays, field by field with the renames of the map: areas (VT regions), sd, cells, top_modifications,
     examples, table1, tableA, sensitivity (main analysis and H2 to H6), series (VT monthly), bootstrap and re;
  3. every key of the hub file matches an entry of the key catalogue (hub/catalogue.py), and KEYS.md and
     tests/golden/vt/key_map.md are those generated from the code.
The golden VT spec is of level publication, so the chain includes the bootstrap comparison (SI-5) and the
random-effects comparison (SI-4b), and the Stata kit is checked: its expected values equal those that
make_SI-1_do_VT.py writes from the VT file, and its rebuild do-file has the structure of the rebuild check in Stata of
the waiting-time study (Öberg J, Perez Vicente R, Midlöv P, Merlo J). Keys removed from the hub (patient-chosen,
league table) are counted, not compared.

Run: python tests/golden/vt/test_results.py [--out <folder>]
Prints one line per check and exits 1 if any check fails.
"""
import argparse
import json
import math
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
from hub import (bootstrap_compare, build_results, build_strata, catalogue, derived, re_compare, run_engine,  # noqa: E402
                 sensitivity, spec as specmod, stata_kit)
from hub.r_twin import compare as rcompare, run as rrun  # noqa: E402
import key_map  # noqa: E402
import re_tolerance as RT  # noqa: E402

LOCKED = os.path.join(ROOT, "tests", "golden", "vt", "reference", "VT_results_locked_v1.9.1.json")
PH = {"fv": "first_visit", "tr": "treatment"}
FIELD = {"region": "area_name", "norra": "group", "n_regions": "n_areas", "n_Delta_neg_ge30": "n_Delta_neg_large",
         "n_Delta_pos_ge30": "n_Delta_pos_large", "n_ge30": "n_large", "region_name": "area_name", "ym": "period",
         "over90": "cases", "months": "periods"}
SENS = {"prevalence": "prevalence", "VPC_ASD_crude": "VPC_ASD_crude", "CCI_crude": "CCI_crude", "VPC_ASD_std_corr": "VPC_ASD_std_corr",
        "CCI_std_corr": "CCI_std_corr", "AUC": "AUC", "AUC_region": "AUC_area", "decomp_CCI": "decomp_CCI",
        "decomp_G": "decomp_G", "decomp_CMI": "decomp_CMI"}


def same(a, b):
    if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
        return True
    return a == b


def walk(a, b, path, out, rename=FIELD):
    """Every leaf of b (VT) compared with the leaf of a (hub) under the renamed field; returns the leaves compared."""
    if isinstance(b, dict):
        n = 0
        for k in b:
            ka = rename.get(k, k)
            if ka not in a:
                out.append((path + k, "missing", b[k])); n += 1
            else:
                n += walk(a[ka], b[k], path + k + ".", out, rename)
        return n
    if isinstance(b, list):
        if len(a) != len(b):
            out.append((path, f"length {len(a)}", f"length {len(b)}"))
        return sum(walk(x, y, f"{path}{i}.", out, rename) for i, (x, y) in enumerate(zip(a, b)))
    if not same(a, b):
        out.append((path.rstrip("."), a, b))
    return 1


def table1_vt_to_hub(r):
    """A VT Table 1 row in the layout of the hub: pct_women and pct_age<k> into pct.sex and pct.age6."""
    out = {k: v for k, v in r.items() if k not in ("pct_women", "pct_age", "pct_over90", "pct_chosen")}
    out["pct"] = {"sex": {"2": r["pct_women"]}, "age6": dict(r["pct_age"])}
    out["pct_cases"] = r["pct_over90"]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="golden_vt_results_")
    spec_path = os.path.join(HERE, "spec.yaml")
    results = []

    def check(name, ok, detail=""):
        results.append((name, ok, detail))

    # the whole chain
    spec, res, _ = build_strata.run(spec_path, out)
    check("build: no stop", not res["stop"], "; ".join(res["stop"]))
    specmod.lock(spec_path, out)
    run_engine.run(spec_path, out)
    rrun.run(spec_path, out)
    rcompare.run(spec_path, out)
    derived.run(spec_path, out)
    sensitivity.run(spec_path, out)
    bootstrap_compare.run(spec_path, out)          # level publication
    re_compare.run(spec_path, out)
    _, hub, files = build_results.run(spec_path, out)
    H, HA = hub["scalars"], hub["arrays"]
    check(f"results locked: {len(H)} scalars, every key in the catalogue", not catalogue.check(H))

    L = json.load(open(LOCKED, encoding="utf-8"))
    S, ARR = L["scalars"], L["arrays"]

    # 1. scalars
    status = {}
    diffs, missing, compared = [], [], 0
    T = RT.Tally()
    unclassified = []
    for k, v in S.items():
        hk, st, _ = key_map.hub_key(k)
        status[st] = status.get(st, 0) + 1
        if st not in ("same", "renamed"):
            continue
        if hk not in H:
            missing.append((k, hk)); continue
        h = H[hk]
        try:
            cls = RT.kind(hk)
        except KeyError as e:
            unclassified.append(str(e)); cls = None
        if cls == "glmer":                                   # rules (1) and (2) of decision a
            for f in ("value", "lo", "hi"):
                if f != "value" and h[f] is None and v[f] is None:
                    continue
                T.value(hk if f == "value" else f"{hk}.{f}", h[f], v[f],
                        RT.PRINTED.get(RT.bare(hk)) if f == "value" else None)
            continue
        compared += 1
        if not (same(h["value"], v["value"]) and same(h["lo"], v["lo"]) and same(h["hi"], v["hi"])):
            diffs.append((k, hk, (h["value"], h["lo"], h["hi"]), (v["value"], v["lo"], v["hi"])))
    check(f"scalars: {compared} of the VT file identical in the hub with == (value and interval limits; the simple "
          f"means of the random-effects comparison included; {status.get('same', 0)} same name, "
          f"{status.get('renamed', 0)} renamed in all)", not diffs and not missing and not unclassified,
          f"missing {missing[:4]}; {len(diffs)} differ: {diffs[:4]}; {unclassified[:2]}")
    check(f"scalars not compared: {status.get('removed', 0)} removed (patient-chosen, league table)", True)
    new = sorted(k for k in H if k not in {key_map.hub_key(x)[0] for x in S})
    check(f"keys new in the hub: {len(new)} (sensitivity estimates, new data-report items, stratum words, ...)", True)

    # 2. arrays
    def arr(name_vt, name_hub, transform=None, per_outcome=True):
        if per_outcome:
            for al in PH:
                vt = ARR[name_vt][al]
                vt = [transform(r) for r in vt] if transform else vt
                d = []
                n = walk(HA[name_hub][al], vt, "", d)
                check(f"{al}: array {name_hub} (VT {name_vt}), {len(vt) if isinstance(vt, list) else 1} rows, {n} values identical",
                      not d, str(d[:3]))
    arr("regions", "areas")
    arr("sd", "sd")
    arr("cells", "cells")
    arr("top_modifications", "top_modifications",
        transform=lambda t: {"cntry": t["region"], "sd": t["sd"], "gamma": t["gamma"], "se": t["se"], "n": t["n"], "area_name": t["region_name"]})
    arr("examples", "examples")
    arr("table1", "table1", transform=table1_vt_to_hub)
    arr("tableA", "tableA")
    arr("monthly", "series")
    # level publication: the bootstrap comparison (SI-5) and the random effects (SI-4b)
    d = []
    n = walk(HA["bootstrap"], [dict(r, outcome={v: k for k, v in PH.items()}[r["outcome"]]) for r in ARR["bootstrap"]], "", d)
    check(f"array bootstrap (SI-5), {len(ARR['bootstrap'])} rows, {n} values identical", not d, str(d[:3]))
    for vk, rows in ARR["re"].items():
        hk = vk.replace(".region", ".area")
        d, n = [], 0
        hrows = HA["re"][hk]
        if len(hrows) != len(rows):
            d.append(("rows", len(hrows), len(rows)))
        for i, (hr, vr) in enumerate(zip(hrows, rows)):
            for f in vr:
                if f in RT.GLMER_ARRAY_FIELDS:               # rule (2); p_re is drawn (Figure S9), not printed
                    T.value(f"arrays.re.{hk}[{i}].{f}", hr.get(f), vr[f])
                else:
                    n += 1
                    if not same(hr.get(f), vr[f]):
                        d.append((i, f, hr.get(f), vr[f]))
        check(f"array re {hk} (VT {vk}), {len(rows)} contexts: {n} values of the simple means identical with ==; p_re "
              f"under the rule for the glmer values", not d, str(d[:3]))
    check("glmer values of the random-effects comparison (decision a): " + T.summary(), T.ok(),
          f"beyond 1e-5: {T.beyond[:3]}; changed at the printed precision: {T.print_changes[:3]}")
    groups = {}
    for w in T.differing:
        g = re.sub(r"^(?:fv|tr)\.", "<o>.", re.sub(r"\[\d+\]", "[i]", w))
        groups[g] = groups.get(g, 0) + 1
    print("NOTE glmer values that differ from VT, by key: "
          + (", ".join(f"{g} {c}" for g, c in sorted(groups.items())) if groups else "none"))
    print(f"NOTE glmer scalars that differ from VT: {sum(1 for w in T.differing if not w.startswith('arrays.'))}; "
          f"array values: {sum(1 for w in T.differing if w.startswith('arrays.'))}")
    # sensitivity rows: main analysis and H2 to H6 (the patient-chosen rows are out of scope)
    rows_h = HA["sensitivity"]
    d, n = [], 0
    for r in ARR["sensitivity"]:
        if r["version"].startswith("patient"):
            continue
        al = {v: k for k, v in PH.items()}[r["outcome"]]
        h = [x for x in rows_h if x["outcome"] == al and x["version"] == r["version"]]
        if len(h) != 1:
            d.append((r["outcome"], r["version"], "missing")); continue
        for k, hk in SENS.items():
            n += 1
            if float(r[k]) != h[0][hk]:
                d.append((r["outcome"], r["version"], k))
        for k in ("N", "K"):
            n += 1
            if int(r[k]) != h[0][k]:
                d.append((r["outcome"], r["version"], k))
    check(f"array sensitivity: {n} values of the main analysis and H2 to H6 identical", not d, str(d[:4]))

    # the Stata kit (level publication): expected values as make_SI-1_do_VT.py writes them from the VT file
    _, kf = stata_kit.run(spec_path, out)
    with open(kf["validation_do"], encoding="utf-8") as f:
        do = f.read()

    def l(name, key):
        x = S[key]
        return f"*     {name:32} {x['value']:6.2f}%  ({x['lo']:.2f} to {x['hi']:.2f})"
    want = []
    for al in PH:
        A_ = "region"
        want += [l("VPC/ICC_A+SD, crude", f"{al}.VPC_ASD"), l("VPC/ICC_A+SD std, corrected", f"{al}.VPC_ASD_c"),
                 l("VPC_A std, corrected", f"{al}.VPC_A_c"), l("CCI, std, corrected", f"{al}.GCCI_c"), l("AUC (A-SD strata)", f"{al}.AUC"),
                 l(f"AUC ({A_} level)", f"{al}.AUC_area"), l("AUC* (A-SD strata, size-std)", f"{al}.AUC_s"),
                 l(f"AUC* ({A_} level, size-std)", f"{al}.AUC_area_s"), l(f"coAUC*EAR ({A_} level)", f"{al}.coAUC_EAR")]
    miss = [w for w in want if w not in do.splitlines()]
    check(f"Stata kit: the {len(want)} expected-value lines equal those written from the VT file (make_SI-1_do_VT.py)", not miss, str(miss[:2]))
    with open(kf["rebuild_do"], encoding="utf-8") as f:
        rb = f.read()
    need = ['cellrange(A5)', 'foreach x of varlist E-BQ {', 'reshape long x1_ x2_ x3_ x4_ x5_, i(region kon alder fas) j(period)',
            'gen n     = real(x4_)', 'gen cases = real(x2_) if !missing(n)', 'replace area = 21  if region == "Gävleborg"',
            'gen strata_sociodem_id = 1 + sex_i*6 + age6_i', 'keep if fas == "Behandling"', 'merge 1:1 area strata_sociodem_id using `mine\'']
    miss = [x for x in need if x not in rb]
    check("Stata kit: the rebuild do-file has the structure of the rebuild check of the waiting-time study (cell range, columns E to BQ, "
          "measures, area codes, strata coding, outcome filter, merge)", not miss, str(miss))

    # 3. generated documents
    with open(os.path.join(ROOT, "KEYS.md"), encoding="utf-8") as f:
        check("KEYS.md equals the output of hub/catalogue.py", f.read() == catalogue.keys_md())
    with open(os.path.join(ROOT, "tests", "golden", "vt", "key_map.md"), encoding="utf-8") as f:
        check("tests/golden/vt/key_map.md equals the output of tests/golden/vt/key_map.py", f.read() == key_map.markdown())

    nfail = 0
    for name, ok, detail in results:
        print(("PASS " if ok else "FAIL ") + name + ("" if ok or not detail else f": {detail}"))
        nfail += not ok
    print(f"golden/vt/test_results: {len(results) - nfail} of {len(results)} checks passed; {T.summary()} "
          f"(output in {out})")
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
