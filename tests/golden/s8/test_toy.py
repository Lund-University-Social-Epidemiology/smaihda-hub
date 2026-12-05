"""
Hand-computed test: the toy example of S8 File of the S-MAIHDA preprint (tests/golden/s8/input/S8_File_toy_example.xlsx),
3 areas by 2 strata, every measure computed by spreadsheet formula.

The test reads the input cells of sheet 1_Data_SCE (area, stratum, n, cases), writes them as a stratum table and a spec
(profile stratum_table, one outcome, one sociodemographic dimension, B = 200), and runs the hub end to end with
run_analysis.run (every check of the run must pass). It then compares the locked results with the values the workbook
stores beside its formulas (the values Excel computed when the file was saved; nothing is recomputed in Python):
  - 5_Overview: every measure of the table, with its name in the engine;
  - 2_VPC_std: the standardised variance partition, uncorrected and corrected, and the uncorrected CCI, G and CMI;
  - 3_VPC_crude: the crude partition and the Tjur reading;
  - 4_AUC_DA: the number of high-risk cells;
  - 1_Data_SCE: the six cells, field by field (p, crude area prevalence, EAR, area ARD*, stratum ARD, shared stratum
    ARD component, expected prevalence, modification component);
  - the check cells of the workbook, which must be 0.
Agreement: absolute difference at most 1e-9 on the scale of the stored value (percent in the locked file, proportions
and variances in the workbook).
Run: python tests/golden/s8/test_toy.py [--out <folder>]
"""
import argparse
import csv
import json
import os
import sys
import tempfile
import warnings

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
import run_analysis  # noqa: E402
from hub import spec as specmod  # noqa: E402

XLSX = os.path.join(ROOT, "tests", "golden", "s8", "input", "S8_File_toy_example.xlsx")
PID = "S8-20260817-toy"
TOL = 1e-9
CODES = {"A": 1, "B": 2, "C": 3}
INCOME = {"Income: high": (1, 1), "Income: low": (0, 2)}           # label -> (income code, strata_sociodem_id)
# 5_Overview: row label (column A) -> key of the locked file (percent; counts as counts)
OVERVIEW = {"Crude prevalence": "ty.prevalence", "p* (grand mean, the reference)": "ty.pstar",
            "VPC* area": "ty.VPC_A_c", "coAUC* A-SD": "ty.AUC_s", "coAUC* area": "ty.AUC_area_s",
            "coAUC*EAR area": "ty.coAUC_EAR", "CCI": "ty.CCI", "G": "ty.G", "CMI": "ty.CMI", "coAUC A-SD": "ty.AUC",
            "coAUC area": "ty.AUC_area", "Sensitivity": "ty.sens", "Specificity": "ty.spec", "PPV": "ty.ppv",
            "False negatives": "ty.d.FN_share", "False positives": "ty.d.FP_share"}
OVERVIEW_BY_ROW = {("VPC* A-SD", "corrected"): "ty.VPC_ASD_c", ("VPC* A-SD", "uncorrected"): "ty.VPC_ASD_s",
                   ("VPC A-SD", "uncorrected"): "ty.VPC_ASD"}
# other sheets: (sheet, cell) -> (key, scale): scale 100 for a proportion compared with a percent, 1 for a variance
CELLS = {("2_VPC_std", "B17"): ("ty.comp.V_A_s", 1), ("2_VPC_std", "B18"): ("ty.comp.V_SD_s", 1),
         ("2_VPC_std", "B19"): ("ty.comp.V_I_s", 1), ("2_VPC_std", "B23"): ("ty.VPC_A_s", 100),
         ("2_VPC_std", "B24"): ("ty.VPC_ASD_s", 100), ("2_VPC_std", "B31"): ("ty.d.std_unc_cci", 100),
         ("2_VPC_std", "B32"): ("ty.d.std_unc_g", 100), ("2_VPC_std", "B33"): ("ty.d.std_unc_cmi", 100),
         ("2_VPC_std", "B41"): ("ty.comp.V_A_c", 1), ("2_VPC_std", "B42"): ("ty.comp.V_SD_c", 1),
         ("2_VPC_std", "B44"): ("ty.VPC_A_c", 100), ("2_VPC_std", "B45"): ("ty.VPC_ASD_c", 100),
         ("2_VPC_std", "B48"): ("ty.CCI", 100), ("2_VPC_std", "B49"): ("ty.G", 100), ("2_VPC_std", "B50"): ("ty.CMI", 100),
         ("3_VPC_crude", "B15"): ("ty.comp.V_A", 1), ("3_VPC_crude", "B16"): ("ty.comp.V_SD", 1),
         ("3_VPC_crude", "B17"): ("ty.comp.V_I", 1), ("3_VPC_crude", "B20"): ("ty.VPC_A", 100),
         ("3_VPC_crude", "B21"): ("ty.VPC_ASD", 100), ("3_VPC_crude", "B25"): ("ty.d.tjur_crude_cases", 100),
         ("3_VPC_crude", "B26"): ("ty.d.tjur_crude_noncases", 100), ("3_VPC_crude", "B27"): ("ty.d.tjur_crude_diff", 100),
         ("4_AUC_DA", "B31"): ("ty.n_flag", 1)}
# 1_Data_SCE columns -> field of the cells array (the area ARD* is a field of the areas array)
CELL_FIELDS = {"E": "p", "F": "crude", "G": "EAR", "J": "Delta", "K": "delta", "L": "expected", "M": "gamma"}
CHECKS = [("1_Data_SCE", f"O{r}") for r in range(5, 11)] + [("1b_Figure_SCE", f"G{r}") for r in range(8, 11)] + \
         [("2_VPC_std", "B22"), ("2_VPC_std", "B30"), ("3_VPC_crude", "B19"), ("3_VPC_crude", "B28"), ("4_AUC_DA", "B37")]


def workbook():
    import openpyxl
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return openpyxl.load_workbook(XLSX, data_only=True)


def write_inputs(wb, out):
    ws = wb["1_Data_SCE"]
    rows = []
    for r in range(5, 11):
        a, s, n, c = (ws.cell(r, k).value for k in range(1, 5))
        code, sd = INCOME[s]
        rows.append(dict(area=CODES[a], strata_sociodem_id=sd, strata_global_id=CODES[a] * 10 + sd, income=code,
                         outcome="toy", n=n, cases=c))
    table = os.path.join(out, "toy_stratum_table.csv")
    with open(table, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    spec = dict(
        id=PID, purpose="Test of the hub on the toy example of S8 File of the S-MAIHDA preprint.", level="standard",
        report_language="en",
        source=dict(profile="stratum_table", dataset="S8 File, the toy example of the S-MAIHDA preprint",
                    url="https://doi.org/10.64898/2026.08.17.26360592", extract_date="2026-08-17",
                    legal_status="Invented counts published as supporting information of a preprint", licence="CC BY 4.0",
                    files=[dict(path=table, sha256=specmod.sha256_file(table))], measures=["n", "cases"]),
        units=dict(singular="individual", plural="individuals"),
        outcomes=[dict(alias="ty", label="Toy outcome", filter=dict(outcome="toy"), case="cases", denominator="n",
                       direction="A case is an individual with the outcome. A higher share is worse.", higher_is_worse=True,
                       case_words=dict(singular="case", plural="cases"))],
        area=dict(variable="area", label="area", plural="areas", margin="All areas",
                  categories=[dict(label=f"Area {x}", code=CODES[x], short=x) for x in "ABC"]),
        sociodemographic=[dict(variable="income", name="income", label="income", margin="All",
                               categories=[dict(label="High income", text="with high income", code=1),
                                           dict(label="Low income", text="with low income", code=0)])],
        period=dict(variable="none", label="table", plural="tables", periods=["cross-section"], pooled=True),
        settings=dict(B=200), masking=dict(primary="complete_case", sensitivity=[]), sensitivity_extra=[],
        design_constants=[], figures=dict(examples=["A", "B", "C"]), report=dict(title="Toy example of S8 File"),
        toolkit={})
    sp = os.path.join(out, "spec.yaml")
    with open(sp, "w", encoding="utf-8") as f:
        yaml.safe_dump(spec, f, sort_keys=False, allow_unicode=True)
    return sp


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="s8_toy_")
    os.makedirs(out, exist_ok=True)
    wb = workbook()
    sp = write_inputs(wb, out)
    res = []
    chk = lambda name, ok, d="": res.append((name, bool(ok), d))
    try:
        run_analysis.run(sp, os.path.join(out, "run"), pdf=False, package=False, skip_manifest=True)
        chk("the hub run passes every check", True)
    except Exception as e:                                       # noqa: BLE001
        chk("the hub run passes every check", False, str(e)[:300])
        return report(res, out)
    with open(os.path.join(out, "run", f"{PID}_results_locked.json"), encoding="utf-8") as f:
        L = json.load(f)
    S, A = L["scalars"], L["arrays"]

    def cmp(name, want, key, scale):
        got = S[key]["value"]
        chk(name, abs(got - scale * want) <= TOL * max(1, scale), f"workbook {scale * want!r}, hub {got!r} ({key})")

    ov = wb["5_Overview"]
    seen = set()
    for r in range(3, ov.max_row + 1):
        lab, noise, val = ov.cell(r, 1).value, ov.cell(r, 5).value, ov.cell(r, 6).value
        key = OVERVIEW_BY_ROW.get((lab, noise)) or OVERVIEW.get(lab)
        if key and isinstance(val, (int, float)):
            cmp(f"5_Overview, {lab} ({noise})", val, key, 100)
            seen.add(key)
    chk("5_Overview: every measure of the table compared", len(seen) == len(OVERVIEW) + len(OVERVIEW_BY_ROW),
        f"{len(seen)} of {len(OVERVIEW) + len(OVERVIEW_BY_ROW)}")
    for (sheet, cell), (key, scale) in CELLS.items():
        cmp(f"{sheet}!{cell}, {wb[sheet].cell(wb[sheet][cell].row, 1).value}", wb[sheet][cell].value, key, scale)
    ws = wb["1_Data_SCE"]
    cells = {(c["cntry"], int(c["sd"])): c for c in A["cells"]["ty"]}
    areas = {r["cntry"]: r for r in A["areas"]["ty"]}
    worst, n = 0.0, 0
    for r in range(5, 11):
        a_, s = ws.cell(r, 1).value, ws.cell(r, 2).value
        c = cells[(a_, INCOME[s][1])]
        for col, field in CELL_FIELDS.items():
            worst = max(worst, abs(c[field] - ws[f"{col}{r}"].value)); n += 1
        worst = max(worst, abs(areas[a_]["ARD"] - ws[f"I{r}"].value)); n += 1
    chk("1_Data_SCE: the six cells, field by field", worst <= TOL, f"{n} values, largest difference {worst:.2e}")
    bad = [f"{s}!{c}" for s, c in CHECKS if abs(wb[s][c].value or 0) > TOL]
    chk("the check cells of the workbook are 0", not bad, f"{len(CHECKS)} cells" + (f"; not 0: {bad}" if bad else ""))
    return report(res, out)


def report(res, out):
    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + d if d else ''}")
    print(f"golden/s8/test_toy: {n_ok} of {len(res)} checks passed (output in {out})")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
