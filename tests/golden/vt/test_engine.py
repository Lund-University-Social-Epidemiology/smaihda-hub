"""
Golden VT test, part 2: the engine, its R twin and the derived quantities.

From the raw extract and tests/golden/vt/spec.yaml, under the pinned engine (smaihda v1.10.0), the
hub must reproduce exactly the main analysis of the waiting-time study (VT package v1.9.1, engine
v1.9.0; step 1.6 found v1.10.0 identical to v1.9.0 without weights):
  1. hub/run_engine.py: every value of tests/golden/vt/reference/SI-2_VT_estimates.json, point estimates and
     interval limits, and the printed lines of tests/golden/vt/reference/SI-2_VT_output.txt;
  2. hub/r_twin/: the printed lines of tests/golden/vt/reference/SI-4_VT_output.txt, and Python and R agreeing
     to 8 decimals on every point estimate of both outcomes (hub/r_twin/compare.py);
  3. the scalars of tests/golden/vt/reference/VT_results_locked_v1.9.1.json that build_results_VT.py took from
     SI-2, SI-2b, SI-2c and SI-4c, with their intervals, recomputed with the rules of
     build_results_VT.py (scale, names of the areas);
  4. hub/derived.py: the arrays regions, sd, cells and top_modifications of the locked file, field
     by field (the fields that build_results_VT.py added later, norra and region_name, are left to
     part 5).
"Exactly" means equal as floating-point numbers; the largest absolute difference is printed.
The derived scalars new in P7 (hub/derived.py D10: K_std, n_below_minn, N_below_minn) have no VT counterpart; they are
checked against the engine (K_std and N_excl) and against no stratum below minn in VT (n_below_minn 0).
The scalars that build_results_VT.py computes itself (bands, differences, crude_ratio,
flag_share_cases) are checked in part 5, with hub/build_results.py.

Normalisation of the printed lines before they are compared (adaptations E4 of run_engine.py and R4
of run_r.R): the engine version, the outcome alias for the phase name and for over90 in the R
output, the file names of the stratum tables, "individuals" for "contacts", and the first line of
the R output.

Run: python tests/golden/vt/test_engine.py [--out <folder>]
Prints one line per check and exits 1 if any check fails.
"""
import argparse
import csv
import json
import math
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
from hub import build_strata, derived, run_engine, spec as specmod  # noqa: E402
from hub.r_twin import compare as rcompare, run as rrun  # noqa: E402

GOLD = os.path.join(ROOT, "tests", "golden", "vt", "reference")
LOCKED = os.path.join(GOLD, "VT_results_locked_v1.9.1.json")
PH = {"fv": "first_visit", "tr": "treatment"}
# build_results_VT.py: the SI-2 measures with their intervals, and their scale
LAB = ["VPC_A", "VPC_SD", "VPC_ASD", "GCCI", "VPC_A_s", "VPC_A_c", "VPC_SD_s", "VPC_SD_c", "VPC_ASD_s", "VPC_ASD_c",
       "GCCI_s", "GCCI_c", "AUC", "AUC_area", "AUC_s", "AUC_area_s", "CCI", "G", "CMI"]
COUNTS = ["N", "cases", "K_all", "K_std", "N_excl", "median_n", "min_n", "n_lt10", "n_lt30", "cells_p0", "step4_sig", "grid"]
PCT_KEYS = {"prevalence", "pstar", "pstar_mean_of_ears", "crude_min", "crude_max", "sd_pooled_min", "sd_pooled_max", "cell_ge30_min",
            "cell_ge30_max", "cell_min", "cell_min_lo", "cell_min_hi", "raised_max", "lowered_max", "mean_gap", "ear_min", "ear_max",
            "ard_min", "ard_max", "delta_min", "delta_max", "Delta_topsd_min", "Delta_topsd_max", "gamma_min", "gamma_max",
            "floor_share_Vcmi", "gamma_rowmean_absmax", "gamma_colmean_absmax", "gamma_msq_top", "crude_chain_country",
            "crude_chain_common", "crude_chain_mod", "crude_chain_sum", "std_unc_cci", "std_unc_g", "std_unc_cmi", "std_unc_sum",
            "mean_deltaprime", "tjur_crude_cases", "tjur_crude_noncases", "tjur_crude_diff", "tjur_std_cases", "tjur_std_noncases",
            "tjur_std_diff", "VPC_ASD_noise", "VPC_A_crude", "VPC_ASD_crude", "VPC_A_std_unc", "VPC_ASD_std_unc", "VPC_A_std_c",
            "VPC_ASD_std_c", "VPC_SD_std_c", "flag_share_individuals", "sens", "spec", "ppv", "FN_share", "FP_share"}
ARRAYS = ["regions", "sd", "cells", "top_modifications"]
# derived scalars new in P7 (hub/derived.py D10), without a VT counterpart
NEW_P7 = {"K_std", "n_below_minn", "N_below_minn"}
# computed by build_results_VT.py from other scalars, not taken from an output of SI-2, SI-2b, SI-2c or SI-4c
BUILD_RESULTS_ONLY = {"AUC_added_by_SD", "AUC_s_minus_AUC", "AUC_area_s_minus_EAR", "decomp_sum", "VPC_ASD_share_region",
                      "d.crude_ratio", "d.flag_share_cases"}


def same(a, b):
    if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
        return True
    return a == b


def absdiff(a, b):
    try:
        return abs(float(a) - float(b))
    except (TypeError, ValueError):
        return 0.0


def walk(a, b, path, out):
    """Every leaf of b compared with the same leaf of a: appends (path, a, b) of each difference;
    returns the number of leaves."""
    if isinstance(b, dict):
        n = 0
        for k in b:
            if k not in a:
                out.append((path + k, "missing", b[k])); n += 1
            else:
                n += walk(a[k], b[k], path + k + ".", out)
        return n
    if isinstance(b, list):
        if len(a) != len(b):
            out.append((path, f"length {len(a)}", f"length {len(b)}"))
        return sum(walk(x, y, f"{path}{i}.", out) for i, (x, y) in enumerate(zip(a, b)))
    if not same(a, b):
        out.append((path.rstrip("."), a, b))
    return 1


def normalise_py(txt, pid):
    txt = txt.split(rcompare.SI2B_START)[0].rstrip("\n") + "\n"     # the SI-2 part, without the coAUC*EAR check
    return re.sub(r"v\d+\.\d+\.\d+", "vX", txt, count=1)


def normalise_vt_py(txt, pid):
    txt = re.sub(r"v\d+\.\d+\.\d+", "vX", txt, count=1)
    for al, ph in PH.items():
        txt = txt.replace(f"######## {ph} (VT_stratum_table_{ph}.csv)", f"######## {al} ({pid}_stratum_table_{al}.csv)")
        txt = txt.replace(f"===== {ph}  (", f"===== {al}  (")
    txt = txt.replace("contacts excluded", "individuals excluded").replace("(contacts) =", "(indiv.)  =")
    return txt.rstrip("\n") + "\n"


def normalise_r(txt):
    txt = txt.replace("R twin (R ", "SI-4 (R ", 1)
    return re.sub(r"smaihda R v\d+\.\d+\.\d+", "smaihda R vX", txt)


def normalise_vt_r(txt, pid):
    out, block = [], None
    for line in txt.splitlines():
        for al, ph in PH.items():
            if line == f"######## {ph} (VT_stratum_table_{ph}.csv)":
                line, block = f"######## {al} ({pid}_stratum_table_{al}.csv)", al
        if block and line.startswith("===== over90 "):
            line = line.replace("over90", block, 1)
        out.append(line)
    return normalise_r("\n".join(out) + ("\n" if txt.endswith("\n") else ""))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="golden_vt_engine_")
    spec_path = os.path.join(HERE, "spec.yaml")
    results = []

    def check(name, ok, detail=""):
        results.append((name, ok, detail))

    # the chain: build (part 1), lock, Python engine, R twin, comparison, derived quantities
    spec, res, _ = build_strata.run(spec_path, out)
    check("build: no stop", not res["stop"], "; ".join(res["stop"]))
    specmod.lock(spec_path, out)
    pid = spec["id"]
    _, est, ef = run_engine.run(spec_path, out)
    _, rinfo, rf = rrun.run(spec_path, out)
    try:
        _, cmp_, cf = rcompare.run(spec_path, out)
    except rcompare.CompareError as e:
        cmp_ = json.load(open(os.path.join(out, f"{pid}_R_compare.json"), encoding="utf-8"))
        check("Python and R agree to 8 decimals", False, str(e))
    _, der, df = derived.run(spec_path, out)
    check("derived: pair of the most evident modifications over sex (DEFAULT, as in VT)",
          der["twin_dimension"] == dict(name="sex", source="DEFAULT", pair_formed=True), str(der["twin_dimension"]))
    check(f"engine is the pinned submodule, v{est['engine']['version']}", est["engine"]["pinned"] and est["engine"]["commit"] == specmod.git_commit(os.path.join(ROOT, "engine")))

    # 1. SI-2: estimates file and printed lines
    vt = json.load(open(os.path.join(GOLD, "SI-2_VT_estimates.json"), encoding="utf-8"))
    for k in ("minn", "B", "seed"):
        check(f"SI-2 setting {k} = {vt[k]}", est[k] == vt[k])
    for al, ph in PH.items():
        diffs = []
        eo = {k: v for k, v in est["outcomes"][al].items() if k != "coauc_ear_check"}
        n = walk(eo, vt["phases"][ph], "", diffs)
        md = max((absdiff(x, y) for _, x, y in diffs), default=0.0)
        check(f"{al}: SI-2 estimates file, {n} values identical (estimates and interval limits)", not diffs,
              f"{len(diffs)} differ, largest {md:.2e}: {diffs[:3]}")
    with open(ef["output"], encoding="utf-8") as f1, open(os.path.join(GOLD, "SI-2_VT_output.txt"), encoding="utf-8") as f2:
        h, v = normalise_py(f1.read(), pid), normalise_vt_py(f2.read(), pid)
    hl, vl = h.splitlines(), v.splitlines()
    bad = [i for i, (x, y) in enumerate(zip(hl, vl)) if x != y]
    check(f"SI-2 printed lines identical ({len(vl)} lines)", h == v, f"{len(bad)} differ, first: {hl[bad[0]]!r} vs {vl[bad[0]]!r}" if bad else f"lengths {len(hl)} and {len(vl)}")

    # 2. R twin: printed lines, and Python and R to 8 decimals
    with open(rf["output"], encoding="utf-8") as f1, open(os.path.join(GOLD, "SI-4_VT_output.txt"), encoding="utf-8") as f2:
        h, v = normalise_r(f1.read()), normalise_vt_r(f2.read(), pid)
    hl, vl = h.splitlines(), v.splitlines()
    bad = [i for i, (x, y) in enumerate(zip(hl, vl)) if x != y]
    check(f"SI-4 printed lines identical ({len(vl)} lines)", h == v, f"{len(bad)} differ, first: {hl[bad[0]]!r} vs {vl[bad[0]]!r}" if bad else f"lengths {len(hl)} and {len(vl)}")
    for al in PH:
        c = cmp_["outcomes"][al]
        check(f"{al}: Python and R agree to 8 decimals on all {c['n_compared']} point estimates (largest difference {c['max_abs_diff']:.1e})",
              c["all_agree_8dp"])

    # 3. scalars of the locked file from SI-2, SI-2b, SI-2c and SI-4c, by the rules of build_results_VT.py
    L = json.load(open(LOCKED, encoding="utf-8"))
    S, ARR = L["scalars"], L["arrays"]
    H = {}

    def put(key, value, lo=None, hi=None):
        H[key] = (value, lo, hi)
    for al in PH:
        e = est["outcomes"][al]
        for k in LAB:
            sc = 1 if k in ("CCI", "G", "CMI") else 100
            lo, hi = e["ci"][k]
            put(f"{al}.{k}", sc * e["estimates"][k], sc * lo, sc * hi)
        for k in COUNTS:
            put(f"{al}.{k}", e[k])
        put(f"{al}.prevalence", 100 * e["prevalence"]); put(f"{al}.pstar", 100 * e["pbar_s"])
        cl = e["classification"]
        for k in ("sens", "spec", "ppv"):
            put(f"{al}.{k}", 100 * cl[k])
        for k in ("TP", "FP", "FN", "TN", "n_flag"):
            put(f"{al}.{k}", cl[k])
        for k, v in e["components"].items():
            put(f"{al}.comp.{k}", v)
        lo, hi = e["ci"]["AUC_area_ear"]
        put(f"{al}.coAUC_EAR", 100 * e["estimates"]["AUC_area_ear"], 100 * lo, 100 * hi)
        b = e["coauc_ear_check"]
        put(f"{al}.coAUC_EAR_SI2b", 100 * b["coAUC_EAR"], 100 * b["coAUC_EAR_ci"][0], 100 * b["coAUC_EAR_ci"][1])
        o = der["outcomes"][al]
        names = {r["cntry"]: r["region"] for r in o["regions"]}
        for k in NEW_P7:                                                    # P7: against the engine
            check(f"{al}: derived {k} equals the engine (K_std {e['K_std']}, N_excl {e['N_excl']})",
                  o["scalars"][k] == {"K_std": e["K_std"], "n_below_minn": e["K_all"] - e["K_std"], "N_below_minn": e["N_excl"]}[k],
                  f"{o['scalars'][k]}")
        for k, v in o["scalars"].items():
            if k in NEW_P7:
                continue
            if isinstance(v, str):
                put(f"{al}.d.{k}", names.get(v, v))
            elif k in PCT_KEYS:
                put(f"{al}.d.{k}", 100 * v)
            else:
                put(f"{al}.d.{k}", v)
        c = cmp_["outcomes"][al]
        put(f"{al}.R.n_compared", c["n_compared"]); put(f"{al}.R.max_abs_diff", c["max_abs_diff"])
    put("R.all_agree_8dp", 1 if cmp_["all_agree_8dp"] else 0)
    put("R.max_interval_limit_diff", cmp_["max_interval_limit_diff_points"])
    for al in PH:
        keys = [k for k in H if k.startswith(f"{al}.")]
        missing = [k for k in keys if k not in S]
        diffs = [(k, H[k], (S[k]["value"], S[k]["lo"], S[k]["hi"])) for k in keys if k in S and
                 not all(same(x, y) for x, y in zip(H[k], (S[k]["value"], S[k]["lo"], S[k]["hi"])))]
        md = max((absdiff(x, y) for _, hv, sv in diffs for x, y in zip(hv, sv)), default=0.0)
        nlim = sum(H[k][1] is not None for k in keys)
        check(f"{al}: {len(keys)} scalars of the locked file identical ({nlim} with interval limits)",
              not diffs and not missing, f"missing {missing[:3]}; {len(diffs)} differ, largest {md:.2e}: {diffs[:3]}")
    for k in ("R.all_agree_8dp", "R.max_interval_limit_diff"):
        check(f"{k} identical", same(H[k][0], S[k]["value"]), f"{H[k][0]} vs {S[k]['value']}")
    # coverage: every scalar of the locked file whose source is SI-2, SI-2b, SI-2c or SI-4c, apart from those that
    # build_results_VT.py computes from other scalars (checked in part 5 with hub/build_results.py)
    in_src = [k for k, v in S.items() if re.match(r"SI-(2|2b|2c|4c)\b", v["source"])]
    later = [k for k in in_src if k.split(".", 1)[-1] in BUILD_RESULTS_ONLY]
    missing = [k for k in in_src if k not in H and k not in later]
    check(f"coverage: all {len(in_src) - len(later)} locked scalars from SI-2, SI-2b, SI-2c and SI-4c checked "
          f"({len(later)} computed by build_results_VT.py left to part 5)", not missing, f"not checked: {missing[:5]}")

    # 4. arrays of the derived quantities
    for name in ARRAYS:
        for al in PH:
            hub_a, vt_a = der["outcomes"][al][name], ARR[name][al]
            later = {"norra", "region_name"}
            vt_a = [{k: v for k, v in r.items() if k not in later} for r in vt_a]
            diffs = []
            n = walk(hub_a, vt_a, "", diffs)
            check(f"{al}: array {name}, {len(vt_a)} rows, {n} values identical", not diffs and len(hub_a) == len(vt_a), f"{diffs[:3]}")

    nfail = 0
    for name, ok, detail in results:
        print(("PASS " if ok else "FAIL ") + name + ("" if ok or not detail else f": {detail}"))
        nfail += not ok
    print(f"golden/vt/test_engine: {len(results) - nfail} of {len(results)} checks passed (output in {out})")
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
