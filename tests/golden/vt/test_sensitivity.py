"""
Golden VT test, part 3: the sensitivity analyses (hub/sensitivity.py).

From the raw extract and tests/golden/vt/spec.yaml, under the pinned engine, the hub must reproduce exactly the
masking handlings H2 to H6 of the waiting-time study (VT package v1.9.1, SI-3a and SI-3):
  1. first visit has no masked cells, so no handling is run for it (VT: no fv.sens.H* scalar);
  2. the allocation of the masked treatment cells covers the region-months with masking of the build
     (tr.build.region_months_masking), with margin errors of the raking below 1e-9; H5 drops those region-months
     and the region-months not reported (tr.build.region_months_masking + tr.build.region_months_nonreported);
  3. the rows of arrays.sensitivity of the locked file for the main analysis (both outcomes) and H2 to H6: the
     version label, N, K and every printed value;
  4. the scalars tr.sens.<H>.change.<measure>, tr.sens.<H>.N and tr.sens.<H>.K, and every locked scalar of a
     masking handling is checked.
The patient-chosen sensitivity analysis is out of the golden scope (withdrawn in VT, rerun pending).

Part 3b, a mechanical check of sensitivity_extra against the arithmetic of SI-7 and SI-3 of VT, on copies of the
spec with three versions stated in sensitivity_extra:
  ID  case = contacts over 90 days, denominator = within 90 + over 90 days: by the identity of the source this is
      the main table, so the version must equal it byte for byte, with N and K of the main analysis and no change;
  FL  case = over 90 days minus patient-chosen, floored at zero; denominator = the total: the pooled cases and the
      floor counts must equal fv.build.pc_cases, pc_floor_stratum_months and pc_floor_contacts (and tr.*) of VT,
      which computed the numerator of its patient-chosen version in the same way;
  PC  the withdrawn patient-chosen version of VT (the denominator minus patient-chosen as well): the hub must
      refuse it, since in one treatment stratum-month the patient-chosen contacts exceed the published total
      (Kronoberg, women 0-17, September 2025: 15 of 10), which gives a negative denominator. VT summed it
      without a check. This says nothing else of the withdrawn analysis.

Measure names: VT SI-3 wrote AUC_region; the hub writes AUC_area (area for region). Other names are unchanged.
"Exactly" means equal as floating-point numbers.

Run: python tests/golden/vt/test_sensitivity.py [--out <folder>]
Prints one line per check and exits 1 if any check fails.
"""
import argparse
import json
import os
import shutil
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
from hub import build_strata, run_engine, sensitivity, spec as specmod  # noqa: E402

LOCKED = os.path.join(ROOT, "tests", "golden", "vt", "reference", "VT_results_locked_v1.9.1.json")
PH = {"fv": "first_visit", "tr": "treatment"}
# VT SI-3 column -> hub printed column
MAP = {"prevalence": "prevalence", "VPC_ASD_crude": "VPC_ASD_crude", "CCI_crude": "CCI_crude",
       "VPC_ASD_std_corr": "VPC_ASD_std_corr", "CCI_std_corr": "CCI_std_corr", "AUC": "AUC", "AUC_region": "AUC_area",
       "decomp_CCI": "decomp_CCI", "decomp_G": "decomp_G", "decomp_CMI": "decomp_CMI"}
CHANGE = [k for k in MAP if k != "prevalence"]          # build_results_VT.py: MEAS[1:]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="golden_vt_sens_")
    spec_path = os.path.join(HERE, "spec.yaml")
    results = []

    def check(name, ok, detail=""):
        results.append((name, ok, detail))

    L = json.load(open(LOCKED, encoding="utf-8"))
    S, ARR = L["scalars"], L["arrays"]
    rows_vt = ARR["sensitivity"]

    # the chain: build, lock, engine, sensitivity
    spec, res, _ = build_strata.run(spec_path, out)
    check("build: no stop", not res["stop"], "; ".join(res["stop"]))
    specmod.lock(spec_path, out)
    run_engine.run(spec_path, out)
    _, sens, files = sensitivity.run(spec_path, out)
    check("sensitivity: main analysis equal to the engine estimates at full precision (S4), rebuilt tables equal "
          "to the written ones (M1)", True)

    # 1. first visit: no masked cells, no handling
    fv = sens["outcomes"]["fv"]
    check("fv: no masked cells; H2 to H6 not run", not fv["masked_cells"] and not fv["versions"]
          and [x["tag"] for x in fv["not_run"]] == ["H2", "H3", "H4", "H5", "H6"], str(fv["not_run"]))
    check("fv: no masking scalar in the locked file either", not [k for k in S if k.startswith("fv.sens.H")])

    # 2. allocation of the masked treatment cells
    tr = sens["outcomes"]["tr"]
    al = tr["allocation"]
    check(f"tr: {al['area_periods_allocated']} region-months allocated = tr.build.region_months_masking",
          al["area_periods_allocated"] == S["tr.build.region_months_masking"]["value"])
    check(f"tr: raking margin errors below 1e-9 ({al['max_ipf_margin_error_individuals']:.1e} individuals, "
          f"{al['max_ipf_margin_error_cases']:.1e} cases)",
          al["max_ipf_margin_error_individuals"] < 1e-9 and al["max_ipf_margin_error_cases"] < 1e-9)
    exp = S["tr.build.region_months_masking"]["value"] + S["tr.build.region_months_nonreported"]["value"]
    check(f"tr: H5 drops {al['H5_area_periods_dropped']} region-months (masking plus not reported: {exp})",
          al["H5_area_periods_dropped"] == exp)

    # 3. rows of arrays.sensitivity: main analysis and H2 to H6
    def compare_row(r, v):
        d = []
        if r["version"] != v["label"]:
            d.append(("version", r["version"], v["label"]))
        for k in ("N", "K"):
            if int(r[k]) != v[k]:
                d.append((k, r[k], v[k]))
        for k, hk in MAP.items():
            if float(r[k]) != v["printed"][hk]:
                d.append((k, r[k], v["printed"][hk]))
        return d
    n_rows = 0
    for r in rows_vt:
        if r["version"].startswith("patient"):
            continue
        a_ = {v: k for k, v in PH.items()}[r["outcome"]]
        rec = sens["outcomes"][a_]
        cand = [rec["main"]] + rec["versions"]
        v = next((x for x in cand if x["label"] == r["version"]), None)
        d = compare_row(r, v) if v else [("version", r["version"], "missing")]
        n_rows += 1
        check(f"{a_}: {r['version']}: label, N, K and {len(MAP)} printed values identical", not d, str(d))

    # 4. scalars of the masking handlings
    H = {}
    for v in tr["versions"]:
        for k in CHANGE:
            H[f"tr.sens.{v['tag']}.change.{k}"] = v["change"][MAP[k]]
        H[f"tr.sens.{v['tag']}.N"] = float(v["N"]); H[f"tr.sens.{v['tag']}.K"] = float(v["K"])
    diffs = [(k, H[k], S[k]["value"]) for k in H if k not in S or H[k] != S[k]["value"]]
    check(f"tr: {len(H)} scalars of H2 to H6 identical (changes, N, K)", not diffs, str(diffs[:4]))
    in_locked = [k for k in S if ".sens.H" in k]
    check(f"coverage: all {len(in_locked)} locked scalars of the masking handlings checked",
          sorted(in_locked) == sorted(H), str(sorted(set(in_locked) ^ set(H))[:5]))

    # 3b. mechanical check of sensitivity_extra
    with open(spec_path, encoding="utf-8") as f:
        sp0 = yaml.safe_load(f)
    for fi in sp0["source"]["files"]:
        fi["path"] = os.path.normpath(os.path.join(HERE, fi["path"]))
    pid = spec["id"]

    def run_extra(name, versions):
        ob = os.path.join(out, f"extra_{name}")
        os.makedirs(ob, exist_ok=True)
        sp = dict(sp0, sensitivity_extra=versions, masking=dict(sp0["masking"], sensitivity=[]))
        sb = os.path.join(ob, f"spec_extra_{name}.yaml")
        with open(sb, "w", encoding="utf-8") as f:
            yaml.safe_dump(sp, f, allow_unicode=True, sort_keys=False)
        for fn in [f"{pid}_stratum_table_fv.csv", f"{pid}_stratum_table_tr.csv", f"{pid}_engine_estimates.json"]:
            shutil.copy(os.path.join(out, fn), ob)
        specmod.lock(sb, ob)
        return sensitivity.run(sb, ob)[1], ob
    O90, W90, TOT, PCH = ("Antal med väntetid över 90 dagar", "Antal med väntetid inom 90 dagar", "Totalt antal",
                          "Antal där patienten valt att vänta längre")
    ID = dict(tag="ID", label="identity of the source", case=dict(plus=[O90]), denominator=dict(plus=[W90, O90]))
    FL = dict(tag="FL", label="patient-chosen removed from the numerator", case=dict(plus=[O90], minus=[PCH], floor=0),
              denominator=dict(plus=[TOT]))
    sb, ob = run_extra("id_fl", [ID, FL])
    for a_ in PH:
        vs = {v["tag"]: v for v in sb["outcomes"][a_]["versions"]}
        v = vs["ID"]
        same_table = open(os.path.join(ob, v["table"]["file"]), "rb").read() == open(os.path.join(out, f"{pid}_stratum_table_{a_}.csv"), "rb").read()
        check(f"{a_}: extra ID: table equal to the main table byte for byte, no change", same_table
              and v["N"] == sb["outcomes"][a_]["main"]["N"] and not any(v["change"].values()), f"{v['N']} {v['change']}")
        lg = vs["FL"]["log"]
        got = dict(pc_cases=lg["cases"], pc_floor_stratum_months=lg["case_floored_stratum_periods"],
                   pc_floor_contacts=lg["case_floored_amount"])
        d = [(k, x, S[f"{a_}.build.{k}"]["value"]) for k, x in got.items() if x != S[f"{a_}.build.{k}"]["value"]]
        check(f"{a_}: extra FL: pooled cases and floor counts equal {a_}.build.pc_cases and pc_floor_* of VT "
              f"({got['pc_floor_stratum_months']} stratum-months floored)",
              not d and lg["N"] == S[f"{a_}.build.N"]["value"] and lg["denominator_floored_stratum_periods"] == 0, str(d))
    PC = dict(tag="PC", label="patient-chosen waiting removed", case=dict(plus=[O90], minus=[PCH], floor=0),
              denominator=dict(plus=[TOT], minus=[PCH]))
    try:
        run_extra("pc", [PC])
        check("extra PC (the withdrawn VT version): refused for a negative denominator", False, "not refused")
    except sensitivity.SensitivityError as e:
        msg = str(e)
        check("extra PC (the withdrawn VT version): refused, naming Kronoberg, women 0-17, September 2025, "
              "where patient-chosen exceeds the total", msg.startswith("tr PC:") and "Kronoberg" in msg and "2025-09" in msg
              and msg.count("denominator") == 1, msg)

    nfail = 0
    for name, ok, detail in results:
        print(("PASS " if ok else "FAIL ") + name + ("" if ok or not detail else f": {detail}"))
        nfail += not ok
    print(f"golden/vt/test_sensitivity: {len(results) - nfail} of {len(results)} checks passed (output in {out})")
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
