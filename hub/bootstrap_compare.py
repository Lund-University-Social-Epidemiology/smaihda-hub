"""
hub/bootstrap_compare.py: three intervals of the summary measures, so that the reader can see what the choice of
resampling unit does (level publication).

Starts from SI-5_bootstrap_comparison_VT.py (VT package v1.9.1), an adaptation of SI-5_bootstrap_comparison.py of
the ESS application. The engine is the pinned submodule, imported verbatim; no function is modified.

1. Within-context, recentred and truncated. The interval used throughout and the default of the engine. The areas
   and the strata are the observed set, not a sample of exchangeable contexts, so they are held fixed and only the
   individuals are resampled: each replicate redraws the cases of every cell from Binomial(n, p). A replicate is
   drawn from proportions that already carry one dose of binomial noise, so it carries two, and every measure that
   depends on the dispersion of the proportions is centred above the estimate by one dose while its spread is the
   sampling spread. The reported interval is the percentile interval recentred on the estimate and truncated to
   the admissible range of the measure.
2. Within-context, raw percentile. The same replicates without the recentring. The shift between the two is the
   noise term and is reported.
3. Cluster, areas resampled with replacement. This treats the areas as exchangeable draws from a wider set of
   areas, the assumption that Simple-Means MAIHDA declines in the estimation. It answers a different question and
   is shown for comparison only.

Adaptations (each change from the VT program):
  I1. The engine is the pinned submodule with minn, B and seed of the locked spec (hub/run_engine.load_engine and
      apply_settings), in place of the copy in SI-2_Python and the constants SEED and B; the run stops if the spec
      is not locked or the engine commit differs from the one recorded at locking.
  I2. One stratum table per outcome of the spec, with the outcome alias, in place of the two phase tables with the
      outcome over90.
  I3. The labels name the area of the spec ("VPC region, crude" for VT); the CSV carries the engine's key of each
      measure in a column key.
  I4. Output: <ID>_bootstrap_comparison.txt and <ID>_bootstrap_comparison.csv in the output folder.
  I5. v1.5.0 (task item c; D2 of the plan): with one grouping the measures are those of the groups (VPC crude and
      standardised and corrected, coAUC), labelled with the groups ("VPC regions, crude"); the cluster bootstrap
      resamples the areas in design areas, where they are the groups, and is not run in design strata, where Table SI-5
      states that there is one area (its columns are empty, and the text says "not run").
Unchanged: measures(), the replicate loop and its random stream, the recentring and truncation, the cluster
bootstrap of the engine (bootstrap_cluster), the printed lines and the rounding of the CSV.

Run: python -m hub.bootstrap_compare --spec <spec.yaml> --out <folder>
"""
import argparse
import csv
import os
import sys

import numpy as np

from hub import run_engine, spec as specmod

KEYS = ["VPC_ASD", "VPC_ASD_c", "VPC_A", "VPC_A_c", "GCCI", "GCCI_c", "AUC", "AUC_area", "CCI", "G", "CMI"]
KEYS_ONE = ["VPC_ASD", "VPC_ASD_c", "AUC"]          # I5 (v1.5.0, D2): the measures of the groups with one grouping
SHARE = {"CCI", "G", "CMI"}          # reported in percent; the rest as proportions


def labels(A, G="A-SD strata"):
    return {"VPC_ASD": f"VPC {G}, crude",
            "VPC_ASD_c": f"VPC {G}, standardised, corrected",
            "VPC_A": f"VPC {A}, crude",
            "VPC_A_c": f"VPC {A}, standardised, corrected",
            "GCCI": "CCI, crude",
            "GCCI_c": "CCI, standardised, corrected",
            "AUC": f"AUC, {G}",
            "AUC_area": f"AUC, {A} level",
            "CCI": "CCI (decomposition)",
            "G": "G (decomposition)",
            "CMI": "CMI (decomposition)"}


def run(spec_path, outdir, engine_dir=None):
    spec = specmod.load(spec_path)
    lock = specmod.check_lock(spec_path, outdir if os.path.exists(specmod.lock_path(spec_path, outdir)) else None)
    sm, einfo = run_engine.load_engine(engine_dir)
    if engine_dir is None and einfo["commit"] != lock.get("engine_commit"):
        raise run_engine.EngineError(f"engine/ is at {einfo['commit']}, the spec was locked with engine {lock.get('engine_commit')}")
    run_engine.apply_settings(sm, spec["settings"])
    SEED, B = sm.SEED, sm.B
    A, Ap = spec["area"]["label"], spec["area"]["plural"]
    one = specmod.one_grouping(spec)                                                                    # I5
    G = specmod.group_words(spec)[1] if one else "A-SD strata"
    LABEL = labels(A, G)
    keys = KEYS_ONE if one else KEYS
    cluster = specmod.design(spec) != "strata"          # I5: in design strata the single area cannot be resampled

    def measures(area, sd, n, p):
        c = sm.coefficients(sm.decompose(area, n, p))
        cci, g, cmi = sm.three_way(area, sd, n, p)
        out = {k: c[k] for k in KEYS if k in c}
        out["AUC"] = sm.auc(n, p)
        out["AUC_area"] = sm.auc_area(area, n, p)
        out["CCI"], out["G"], out["CMI"] = cci, g, cmi
        return {k: out[k] for k in keys}

    L = []
    pr = L.append
    out_csv = [["outcome", "measure", "key", "estimate", "within_recentred_lo", "within_recentred_hi", "shift",
                "within_raw_lo", "within_raw_hi", "cluster_lo", "cluster_hi"]]
    n_areas = len(spec["area"]["categories"])
    pr(f"SI-5. Engine v{einfo['version']} | B = {B} | seed = {SEED} | "
       + (f"A-SD strata of {n_areas} {Ap}" if not one else f"{G}, the groups of the analysis"))
    for o in spec["outcomes"]:
        al = o["alias"]
        with open(run_engine.table_path(spec, outdir, al), encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        area, sd, n, ev, p = sm.per_cell(rows, al)
        est = measures(area, sd, n, p)
        # 1 and 2: within-context
        rng = np.random.default_rng(SEED)
        ni = np.rint(n).astype(int)
        store = {k: [] for k in keys}
        for _ in range(B):
            pp = rng.binomial(ni, p) / ni
            m = measures(area, sd, n, pp)
            for k in keys:
                store[k].append(m[k])
        # 3: cluster
        clus = sm.bootstrap_cluster(area, sd, n, p, seed=SEED, nboot=B) if cluster else {}
        pr(f"\n===== {al} =====  N = {int(n.sum())}")
        pr(f"{'measure':<44}{'est':>8}{'within, recentred':>22}{'shift':>8}{'within, raw':>20}{'cluster (declined)':>22}")
        for k in keys:
            rep = np.asarray(store[k], float)
            f = 1.0 if k in SHARE else 100.0
            top = 100.0 if k in SHARE else 1.0
            mn = np.nanmean(rep)
            raw_lo, raw_hi = np.nanpercentile(rep, 2.5), np.nanpercentile(rep, 97.5)
            lo = max(est[k] + (raw_lo - mn), 0.0)
            hi = min(est[k] + (raw_hi - mn), top)
            shift = (mn - est[k]) * f
            c_lo, c_hi = clus.get(k, (None, None))
            pr(f"{LABEL[k]:<44}{est[k]*f:8.2f}"
               f"{f'({lo*f:.2f} to {hi*f:.2f})':>22}{shift:8.2f}"
               f"{f'({raw_lo*f:.2f} to {raw_hi*f:.2f})':>20}"
               + (f"{f'({c_lo*f:.2f} to {c_hi*f:.2f})':>22}" if c_lo is not None else f"{'not run':>22}"))
            out_csv.append([al, LABEL[k], k, round(est[k]*f, 2), round(lo*f, 2), round(hi*f, 2), round(shift, 2),
                            round(raw_lo*f, 2), round(raw_hi*f, 2), round(c_lo*f, 2) if c_lo is not None else "",
                            round(c_hi*f, 2) if c_hi is not None else ""])
    pid = spec["id"]
    files = dict(output=os.path.join(outdir, f"{pid}_bootstrap_comparison.txt"),
                 csv=os.path.join(outdir, f"{pid}_bootstrap_comparison.csv"))
    with open(files["csv"], "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows(out_csv)
    pr(f"\nTable written to {os.path.basename(files['csv'])}")
    with open(files["output"], "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    return spec, files


def main(argv=None):
    ap = argparse.ArgumentParser(description="Three intervals of the summary measures (level publication)")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        _, files = run(a.spec, a.out)
    except (run_engine.EngineError, specmod.SpecError) as e:
        print(f"STOP: {e}", file=sys.stderr)
        return 1
    for k, v in files.items():
        print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
