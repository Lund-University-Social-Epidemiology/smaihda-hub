"""
Golden ESS test, the weighting path of hub/sensitivity.py (engine v1.10.0, option weights).

The ESS stratum table carries the four weight sums per stratum for two weights (w_post, w_anweight). From it,
hub/sensitivity.run_weighted_table() must reproduce every value of the published ESS SI-3 output,
tests/golden/ess/reference/SI-3_Weights/SI-3_weighted_sensitivity.csv: for each of the three outcomes, the unweighted
row and the two weighted rows, point estimates and interval limits as printed (ESS S1 File, SI-3).

The ESS stratum table is derived from ESS data licensed CC BY-NC-SA 4.0. The ESS authors did not publish it,
and it is never committed. It is read from the path in the environment variable SMAIHDA_ESS_TABLE (or given
with --table); it can be rebuilt from the ESS files with the SI-7 program (tests/golden/ess/README.md). Without it the
test is skipped and says why. Its SHA-256 is checked before use.

Run: SMAIHDA_ESS_TABLE=<path> python tests/golden/ess/test_weighted.py
     (B = 2000 per outcome and version; about ten minutes)
Exit status: 0 passed, 1 failed, 77 skipped (the table was not supplied).
"""
import argparse
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
from hub import sensitivity, spec as specmod  # noqa: E402

ESS_TABLE_SHA256 = "e55ee0abd45db660ced8b46f1144689a78d73343af79026159b4c9c29cffd3e2"
PUBLISHED = os.path.join(ROOT, "tests", "golden", "ess", "reference", "SI-3_Weights", "SI-3_weighted_sensitivity.csv")
OUTCOMES = ["salud_mala", "salud_regular_mala", "limitacion"]
WEIGHTS = [dict(prefix="w_post", label="post-stratification (within country-round)"),
           dict(prefix="w_anweight", label="anweight (population-weighted)")]
VERSIONS = ["unweighted"] + [w["label"] for w in WEIGHTS]
# ESS SI-3 column -> hub printed column (hub/sensitivity.PRINTED)
COLS = {"VPC_CSD_crude": "VPC_ASD_crude", "CCI_crude": "CCI_crude", "VPC_CSD_std_uncorr": "VPC_ASD_std_uncorr",
        "VPC_CSD_std_corr": "VPC_ASD_std_corr", "VPC_country_std_corr": "VPC_A_std_corr", "CCI_std_corr": "CCI_std_corr",
        "coAUC": "AUC", "coAUC_country": "AUC_area", "coAUC_star": "AUC_s", "coAUC_star_EAR_country": "AUC_area_ear",
        "decomp_CCI": "decomp_CCI", "decomp_G": "decomp_G", "decomp_CMI": "decomp_CMI"}
PLAIN = ["deff_mean", "neff_min", "K_std", "neff_below_minn", "sensitivity", "false_negatives"]
SKIP = 77
SKIP_REASON = ("the ESS stratum table was not supplied (SMAIHDA_ESS_TABLE). It is derived from ESS data licensed "
               "CC BY-NC-SA 4.0, the ESS authors did not publish it, and it can be rebuilt from the ESS files with the "
               "SI-7 program of the ESS supplement")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", default=os.environ.get("SMAIHDA_ESS_TABLE"))
    a = ap.parse_args(argv)
    if not a.table or not os.path.exists(a.table):
        print(f"SKIP golden/ess/test_weighted: {SKIP_REASON}")
        return SKIP
    sha = specmod.sha256_file(a.table)
    if sha != ESS_TABLE_SHA256:
        print(f"FAIL the ESS stratum table has SHA-256 {sha}, not that of the table of the preprint {ESS_TABLE_SHA256}")
        return 1
    hub = sensitivity.run_weighted_table(a.table, OUTCOMES, WEIGHTS)
    pub = list(csv.DictReader(open(PUBLISHED, encoding="utf-8")))
    results = []
    for r in pub:
        v = hub[r["outcome"]][VERSIONS.index(r["version"])]
        diffs, n = [], 0
        checks = [("prevalence", float(r["prevalence"]), v["printed"]["prevalence"])]
        checks += [(k, float(r[k]), float(v[k])) for k in PLAIN]
        for ek, hk in COLS.items():
            checks += [(ek, float(r[ek]), v["printed"][hk]),
                       (ek + "_lo", float(r[ek + "_lo"]), v["printed_lo"][hk]),
                       (ek + "_hi", float(r[ek + "_hi"]), v["printed_hi"][hk])]
        for name, x, y in checks:
            n += 1
            if x != y:
                diffs.append((name, x, y))
        results.append((f"{r['outcome']}, {r['version']}: {n} values identical to the published SI-3", not diffs, f"{diffs[:4]}"))
    nfail = 0
    for name, ok, detail in results:
        print(("PASS " if ok else "FAIL ") + name + ("" if ok else f": {detail}"))
        nfail += not ok
    print(f"golden/ess/test_weighted: {len(results) - nfail} of {len(results)} checks passed")
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
