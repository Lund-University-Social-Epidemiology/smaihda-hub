"""
hub/r_twin/compare.py: reproducibility check of the two engines.

Starts from SI-4c_compare_python_R.py (VT package v1.9.1). Compares the point estimates of the
Python engine (<ID>_engine_estimates.json, full precision) with those of the R twin
(<ID>_R_point_estimates.csv, full precision, computed with the engine's own functions after its
main() had run). The engine header states that point estimates must agree to 8 decimals. Shares
(CCI, G, CMI) are compared on their reported scale, percent; every other measure on the proportion
scale. The bootstrap intervals are compared as printed (two decimals), since the two languages draw
from different random streams.

Adaptations (each change from the VT program):
  K1. The files are those of the analysis in the output folder, named with the analysis ID, in
      place of the fixed files of the SI folders. Outcomes are keyed by the alias of the spec in place
      of the two phases; the R file has the column outcome in place of phase.
  K2. The printed outputs are split into blocks at the lines "######## <alias>", and a block is
      assigned by its alias in place of the words first and treatment. The Python output is read up
      to the section of the coAUC*EAR check, which hub/run_engine.py appends to it. The labels of the
      R engine name the area "area"; they are mapped to the area label of the spec, which the Python
      output uses (VT: "region").
  K3. Output: <ID>_R_compare.txt (the printed lines) and <ID>_R_compare.json. The run stops if any
      point estimate of any outcome does not agree to 8 decimals (project instructions, stage 2: a
      failed check stops the run).
  K4. v1.5.0 (task item c; D2 of the plan): with one grouping the point estimates and the intervals compared are those of
      the groups, the cells of both engines (VPC crude, standardised and corrected, with their identities, coAUC and
      coAUC*, the classification, the share, p* and the counts of the cells); the measures of the level held at one
      value and of the decomposition are not results of the analysis, and R writes NA where they divide by zero.
Unchanged: the measures compared, the rule of agreement (both values round to the same 8 decimals),
the largest absolute difference, and the comparison of the printed interval limits.

Run: python -m hub.r_twin.compare --spec <spec.yaml> --out <folder>
"""
import argparse
import csv
import json
import os
import re
import sys

from hub import spec as specmod

KEYS = ["VPC_A", "VPC_SD", "VPC_ASD", "GCCI", "VPC_A_s", "VPC_SD_s", "VPC_ASD_s", "GCCI_s",
        "VPC_A_c", "VPC_SD_c", "VPC_ASD_c", "GCCI_c", "ident_w", "ident_s", "den_w", "den_s",
        "AUC", "AUC_area", "AUC_s", "AUC_area_s", "AUC_area_ear", "CCI", "G", "CMI"]
CL = ["threshold", "n_flag", "TP", "FP", "FN", "TN", "sens", "spec", "ppv"]
KEYS_ONE = ["VPC_ASD", "VPC_ASD_s", "VPC_ASD_c", "ident_w", "ident_s", "den_w", "den_s", "AUC", "AUC_s"]   # K4 (v1.5.0)
LABELS_ONE = ("VPC/ICC_A+SD, crude", "VPC/ICC_A+SD std, uncorr", "VPC/ICC_A+SD std, corrected", "coAUC (A-SD strata)",
              "coAUC* (A-SD strata)")
SI2B_START = "\ncoAUC*EAR |"


class CompareError(Exception):
    pass


def parse(txt, aliases, label_map):
    """Interval lines of each outcome block: label -> (estimate, lo, hi), in percent."""
    blocks = re.split(r"########\s+", txt)[1:]
    out = {}
    for b in blocks:
        al = b.split()[0]
        if al not in aliases:
            raise CompareError(f"block {al!r} is not an outcome of the spec")
        out[al] = {}
        for line in b.splitlines():
            m = re.match(r"\s+(.+?)\s+(-?\d+\.\d+)%\s+\((-?\d+\.\d+) to (-?\d+\.\d+)\)", line)
            if m:
                out[al][label_map(m.group(1).strip())] = tuple(float(x) for x in m.groups()[1:])
            m = re.match(r"\s+(CCI|G|CMI)\s+\w+\s+=\s+(-?\d+\.\d+)%\s+\((-?\d+\.\d+) to (-?\d+\.\d+)\)", line)
            if m:
                out[al][m.group(1)] = tuple(float(x) for x in m.groups()[1:])
    return out


def run(spec_path, outdir):
    spec = specmod.load(spec_path)
    pid = spec["id"]
    aliases = [o["alias"] for o in spec["outcomes"]]
    A = spec["area"]["label"]
    P = lambda name: os.path.join(outdir, f"{pid}_{name}")
    with open(P("engine_estimates.json"), encoding="utf-8") as fh:
        py = json.load(fh)
    r = {}
    with open(P("R_point_estimates.csv"), encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            r.setdefault(row["outcome"], {})[row["key"]] = float("nan") if row["value"] == "NA" else float(row["value"])

    L = []
    out = L.append
    result = {"tolerance": "agreement when both values round to the same 8 decimals", "outcomes": {}}
    all_ok = True
    one = specmod.one_grouping(spec)                    # K4: with one grouping the measures of the groups only
    for ph in aliases:
        pe = py["outcomes"][ph]
        rows = []
        for k in (KEYS_ONE if one else KEYS):
            rows.append((k, pe["estimates"][k], r[ph][k]))
        for k in CL:
            rows.append((k, float(pe["classification"][k]), r[ph][k]))
        rows.append(("prevalence", pe["prevalence"], r[ph]["prevalence"]))
        rows.append(("pbar_s", pe["pbar_s"], r[ph]["pbar_s"]))
        rows.append(("K_all", pe["K_all"], r[ph]["K_all"]))
        rows.append(("K_std", pe["K_std"], r[ph]["K_std"]))
        if not one:
            rows.append(("step4_sig", pe["step4_sig"], r[ph]["step4_sig"]))
        out(f"===== {ph} =====")
        out(f"  {'measure':12} {'Python':>22} {'R':>22} {'|diff|':>10}  8 dec.")
        maxdiff = 0.0; ok_ph = True; failed = []
        for k, a, b in rows:
            same = round(a, 8) == round(b, 8)
            ok_ph &= same; maxdiff = max(maxdiff, abs(a - b))
            if not same:
                failed.append(k)
            out(f"  {k:12} {a:22.12f} {b:22.12f} {abs(a-b):10.2e}  {'yes' if same else 'NO'}")
        out(f"  all {len(rows)} point estimates agree to 8 decimals: {ok_ph}; largest absolute difference {maxdiff:.2e}")
        result["outcomes"][ph] = dict(n_compared=len(rows), all_agree_8dp=ok_ph, max_abs_diff=maxdiff, failed=failed)
        all_ok &= ok_ph

    # intervals as printed by the two engines
    norm = lambda s: (s.replace("(area level)", f"({A} level)").replace("(area, size)", f"({A}, size)")
                       .replace("coAUC*EAR (area)", f"coAUC*EAR ({A})"))
    with open(P("engine_output.txt"), encoding="utf-8") as fh:
        ptxt = fh.read().split(SI2B_START)[0]
    with open(P("R_output.txt"), encoding="utf-8") as fh:
        rtxt = fh.read()
    PP = parse(ptxt, aliases, norm)
    RR = parse(rtxt, aliases, norm)
    out("\n===== bootstrap intervals as printed (percent; Python vs R) =====")
    maxlim = 0.0
    for ph in aliases:
        out(f"  {ph}")
        for k in PP[ph]:
            if k not in RR[ph] or (one and k not in LABELS_ONE): continue
            a, b = PP[ph][k], RR[ph][k]
            d = max(abs(a[1] - b[1]), abs(a[2] - b[2])); maxlim = max(maxlim, d)
            out(f"    {k:32} Py {a[1]:7.2f} to {a[2]:7.2f} | R {b[1]:7.2f} to {b[2]:7.2f} | max limit diff {d:.2f}")
    out(f"  largest difference between interval limits: {maxlim:.2f} points")
    result["max_interval_limit_diff_points"] = maxlim
    result["all_agree_8dp"] = all_ok
    out(f"\nOVERALL: point estimates agree to 8 decimals in every outcome: {all_ok}")
    files = dict(output=P("R_compare.txt"), compare=P("R_compare.json"))
    with open(files["output"], "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    with open(files["compare"], "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
    if not all_ok:
        bad = {ph: v["failed"] for ph, v in result["outcomes"].items() if v["failed"]}
        raise CompareError(f"Python and R disagree at 8 decimals: {bad}")
    return spec, result, files


def main(argv=None):
    ap = argparse.ArgumentParser(description="Python and R point estimates to 8 decimals")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        _, _, files = run(a.spec, a.out)
    except (CompareError, specmod.SpecError) as e:
        print(f"STOP: {e}", file=sys.stderr)
        return 1
    for k, v in files.items():
        print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
