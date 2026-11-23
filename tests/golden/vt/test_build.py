"""
Golden VT test, part 1: the stratum tables and the build checks.

From the raw extract and tests/golden/vt/spec.yaml, hub/build_strata.py must reproduce, exactly,
  - n and cases of every cell (area by sociodemographic stratum) of both outcomes, as locked in
    arrays.cells of tests/golden/vt/reference/VT_results_locked_v1.9.1.json;
  - every build scalar of the locked file except the patient-chosen ones (pc_*, chosen_*), which
    belong to the withdrawn sensitivity analysis;
and the data report must flag the region-months of the record-system changes that Socialstyrelsen
confirmed (build prompt 2.2, step 3.1).

Run: python tests/golden/vt/test_build.py [--out <folder>]
Prints one line per check and exits 1 if any check fails.
"""
import argparse
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
from hub import build_strata  # noqa: E402

LOCKED = os.path.join(ROOT, "tests", "golden", "vt", "reference", "VT_results_locked_v1.9.1.json")
EXPECTED_FLAGS = [  # (outcome, region, period): confirmed by Socialstyrelsen (Johan, 2026-11-20)
    ("fv", "Södermanland", "2025-09"), ("tr", "Södermanland", "2025-09"),
    ("tr", "Blekinge", "2026-02"), ("tr", "Blekinge", "2026-03")]
# VT key (after the outcome prefix) -> hub data-report key
BUILD_MAP = {"K_n_gt_0": "K_n_gt_0", "N": "N", "over90": "cases",
             "published_national_total": "published_national_total",
             "published_national_over90": "published_national_cases",
             "region_months": "area_periods", "region_months_nonreported": "area_periods_nonreported",
             "region_months_masking": "area_periods_masking", "stratum_months_masked": "stratum_periods_masked",
             "masked_contacts": "masked_n", "masked_over90": "masked_cases",
             "n_months_in_analysis": "n_periods_in_analysis", "region_months_reported": "area_periods_reported",
             "masked_share": "masked_share_pct"}
OUT_OF_SCOPE = ("pc_floor_stratum_months", "pc_floor_contacts", "pc_N", "pc_cases", "pc_share",
                "chosen_total", "chosen_share")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="golden_vt_build_")
    spec, res, files = build_strata.run(os.path.join(HERE, "spec.yaml"), out)
    with open(LOCKED, encoding="utf-8") as f:
        L = json.load(f)
    S, A = L["scalars"], L["arrays"]
    results = []

    def check(name, ok, detail=""):
        results.append((name, ok, detail))

    check("no stop", not res["stop"], "; ".join(res["stop"]))
    ch = res["checks"]
    # cells
    for al in ("fv", "tr"):
        hub = {(int(r["area"]), int(r["strata_sociodem_id"])): (r["n"], r["cases"]) for r in res["tables"][al]}
        vt = {(int(c["area"]), int(c["sd"])): (c["n"], c["cases"]) for c in A["cells"][al]}
        diff = [k for k in vt if k not in hub or hub[k][0] != vt[k][0] or hub[k][1] != vt[k][1]]
        check(f"{al}: n and cases of every locked cell ({len(vt)} cells)", not diff and len(vt) > 0, f"{len(diff)} differ: {diff[:5]}")
    # global build scalars
    per = spec["period"]["periods"]
    check("months.n", S["months.n"]["value"] == len(ch["periods_in_source"]) == len(per))
    check("months.first / months.last", S["months.first"]["value"] == str(per[0]) and S["months.last"]["value"] == str(per[-1]))
    check("build.cells_int / X / dash",
          (S["build.cells_int"]["value"], S["build.cells_X"]["value"], S["build.cells_dash"]["value"]) ==
          (ch["symbols_all_cells"].get("int"), ch["symbols_all_cells"].get("X"), ch["symbols_all_cells"].get("--")))
    check("build.workbook_title", S["build.workbook_title"]["value"] == ch["workbook"]["title"])
    check("build.extract_date", S["build.extract_date"]["value"] == ch["workbook"]["footer"].split()[-1] == str(spec["source"]["extract_date"]))
    check("build.month_count_test_pass", S["build.month_count_test_pass"]["value"] == int(ch["period_count_test"]["passed"]))
    # per-outcome build scalars
    for al in ("fv", "tr"):
        c = ch[al]
        for vk, hk in BUILD_MAP.items():
            v, h = S[f"{al}.build.{vk}"]["value"], c[hk]
            ok = (abs(v - h) < 1e-12) if isinstance(v, float) else (v == h)
            check(f"{al}.build.{vk}", ok, f"locked {v}, hub {h}")
        check(f"{al}.build.checksum_pass", S[f"{al}.build.checksum_pass"]["value"] == int(c["checksum_pass"]))
        nl = ", ".join(f"{a} {p}" for a, p in c["area_periods_nonreported_list"])
        check(f"{al}.build.nonreported_list", S[f"{al}.build.nonreported_list"]["value"] == nl, nl)
        check(f"{al}.build.empty_strata", S[f"{al}.build.empty_strata"]["value"] == len(c["empty_strata"]))
        check(f"{al}.build.table_rows", S[f"{al}.build.table_rows"]["value"] == len(res["tables"][al]))
    covered = {f"{al}.build.{k}" for al in ("fv", "tr") for k in list(BUILD_MAP) + ["checksum_pass", "nonreported_list", "empty_strata", "table_rows"]}
    rest = [k for k in S if k.startswith(("fv.build.", "tr.build.")) and k not in covered and k.split(".")[-1] not in OUT_OF_SCOPE]
    check("every in-scope build scalar compared", not rest, f"not compared: {rest}")
    # expected anomaly flags
    got = {(f["outcome"], f["area_label"], f["period"]) for f in res["flags"]}
    miss = [e for e in EXPECTED_FLAGS if e not in got]
    check(f"confirmed record-system changes flagged ({len(res['flags'])} flags in all)", not miss, f"missing {miss}")

    nfail = 0
    for name, ok, detail in results:
        print(("PASS " if ok else "FAIL ") + name + ("" if ok or not detail else f": {detail}"))
        nfail += not ok
    print(f"golden/vt/test_build: {len(results) - nfail} of {len(results)} checks passed")
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
