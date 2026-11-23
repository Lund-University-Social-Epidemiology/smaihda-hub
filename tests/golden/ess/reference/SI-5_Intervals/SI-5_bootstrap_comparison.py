"""
SI-5 - The interval of the summary measures, ESS.
Engine: S2_File_smaihda_python.py v1.10.0 (v1.9.0 of the S-MAIHDA preprint, S2 File, with an option for survey weights that is not used here), shipped in
SI-2_Python and imported verbatim. No function is modified. Data: the published
stratum table, ESS_tabla_estratos_n_casos.csv (SI\\SI-7_Data), read by the engine directly.

Three intervals are computed for every measure, so that the reader can see what the
choice of resampling unit does.

1. Within-context, recentred and truncated. This is the interval used throughout the
   article and the default of the engine. The countries and the strata are the observed
   set, not a sample of exchangeable contexts, so they are held fixed and only the
   individuals are resampled: each replicate redraws the cases of every one of the 384
   cells from Binomial(n, p). A replicate is drawn from proportions that already carry
   one dose of binomial noise, so it carries two, and every measure that depends on the
   dispersion of the proportions is centred above the estimate by one dose while its
   spread is the sampling spread. The reported interval is the percentile interval
   recentred on the estimate and truncated to the admissible range of the measure.

2. Within-context, raw percentile. The same replicates without the recentring, printed
   for transparency. The shift between the two is the noise term and is reported.

3. Cluster, countries resampled with replacement. This treats the countries as
   exchangeable draws from a wider set of countries, which is the assumption
   Simple-Means MAIHDA declines in the estimation. It answers a different question, the
   variability expected over other sets of countries like these. It is not used in the
   article and is shown here for comparison only.

B = 2000, seed 2026.
Output: SI-5_bootstrap_comparison.txt and SI-5_bootstrap_comparison.csv
Run: python SI-5_bootstrap_comparison.py > SI-5_bootstrap_comparison.txt
"""
import sys, csv, os, re
sys.dont_write_bytecode = True   # no __pycache__ inside the SI folders
import numpy as np

# ---- locate the engine -------------------------------------------------
# The engine is the implementation published with the methodological paper,
# shipped in SI-2_Python and imported verbatim; nothing here modifies it.
# The environment variable SMAIHDA_ENGINE_DIR points to another copy.
def _find_engine(fname="S2_File_smaihda_python.py"):
    env = os.environ.get("SMAIHDA_ENGINE_DIR")
    if env:
        return env
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (here, os.path.join(here, "..", "SI-2_Python")):
        if os.path.exists(os.path.join(cand, fname)):
            return os.path.abspath(cand)
    raise SystemExit("S-MAIHDA engine not found. Set SMAIHDA_ENGINE_DIR to the "
                     "folder that contains " + fname + ".")

ENGINE = _find_engine()
# The version printed in the output is read from the engine just loaded.
_m = re.search(r"v(\d+\.\d+\.\d+)",
               open(os.path.join(ENGINE, "S2_File_smaihda_python.py"), encoding="utf8").read(4000))
_ENGINE_VER = _m.group(1) if _m else "unknown"

import importlib.util
spec = importlib.util.spec_from_file_location("smaihda_engine", os.path.join(ENGINE, "S2_File_smaihda_python.py"))
sm = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]]
spec.loader.exec_module(sm)

# The stratum table is looked for relative to this file, so the script runs from any
# working directory. SMAIHDA_ESS_CSV overrides it.
def _find_csv(name):
    env = os.environ.get("SMAIHDA_ESS_CSV")
    if env:
        return env
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(here, name),
                 os.path.join(here, "..", "SI-7_Data", name),
                 os.path.join(here, "SI-7_Data", name),
                 name):
        if os.path.exists(cand):
            return cand
    raise SystemExit("Dataset " + name + " not found. Set SMAIHDA_ESS_CSV.")

CSV = _find_csv("ESS_tabla_estratos_n_casos.csv")
OUTCOMES = ["salud_mala", "salud_regular_mala", "limitacion"]
SEED, B = 2026, 2000

KEYS = ["VPC_ASD", "VPC_ASD_c", "VPC_A", "VPC_A_c", "GCCI", "GCCI_c", "AUC", "AUC_area", "CCI", "G", "CMI"]
LABEL = {"VPC_ASD": "VPC C-SD strata, crude",
         "VPC_ASD_c": "VPC C-SD strata, standardised, corrected",
         "VPC_A": "VPC country, crude",
         "VPC_A_c": "VPC country, standardised, corrected",
         "GCCI": "CCI, crude",
         "GCCI_c": "CCI, standardised, corrected",
         "AUC": "coAUC, C-SD strata",
         "AUC_area": "coAUC, country level",
         "CCI": "CCI (decomposition)",
         "G": "G (decomposition)",
         "CMI": "CMI (decomposition)"}
SHARE = {"CCI", "G", "CMI"}          # reported in percent; the rest as proportions


def measures(area, sd, n, p):
    c = sm.coefficients(sm.decompose(area, n, p))
    cci, g, cmi = sm.three_way(area, sd, n, p)
    out = {k: c[k] for k in KEYS if k in c}
    out["AUC"] = sm.auc(n, p)
    out["AUC_area"] = sm.auc_area(area, n, p)
    out["CCI"], out["G"], out["CMI"] = cci, g, cmi
    return out


rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
report = []
out_csv = [["outcome", "measure", "estimate",
            "within_recentred_lo", "within_recentred_hi", "shift",
            "within_raw_lo", "within_raw_hi",
            "cluster_lo", "cluster_hi"]]

print(f"SI-5. Engine v{_ENGINE_VER} | B = {B} | seed = {SEED} | 384 C-SD strata")

for out in OUTCOMES:
    area, sd, n, ev, p = sm.per_cell(rows, out)
    est = measures(area, sd, n, p)

    # --- 1 and 2: within-context ---
    rng = np.random.default_rng(SEED)
    ni = np.rint(n).astype(int)
    store = {k: [] for k in KEYS}
    for _ in range(B):
        pp = rng.binomial(ni, p) / ni
        m = measures(area, sd, n, pp)
        for k in KEYS:
            store[k].append(m[k])

    # --- 3: cluster ---
    clus = sm.bootstrap_cluster(area, sd, n, p, seed=SEED, nboot=B)

    print(f"\n===== {out} =====  N = {int(n.sum())}")
    print(f"{'measure':<44}{'est':>8}{'within, recentred':>22}{'shift':>8}"
          f"{'within, raw':>20}{'cluster (declined)':>22}")
    for k in KEYS:
        rep = np.asarray(store[k], float)
        f = 1.0 if k in SHARE else 100.0
        top = 100.0 if k in SHARE else 1.0
        mn = np.nanmean(rep)
        raw_lo, raw_hi = np.nanpercentile(rep, 2.5), np.nanpercentile(rep, 97.5)
        lo = max(est[k] + (raw_lo - mn), 0.0)
        hi = min(est[k] + (raw_hi - mn), top)
        shift = (mn - est[k]) * f
        c_lo, c_hi = clus[k]
        print(f"{LABEL[k]:<44}{est[k]*f:8.2f}"
              f"{f'({lo*f:.2f} to {hi*f:.2f})':>22}{shift:8.2f}"
              f"{f'({raw_lo*f:.2f} to {raw_hi*f:.2f})':>20}"
              f"{f'({c_lo*f:.2f} to {c_hi*f:.2f})':>22}")
        out_csv.append([out, LABEL[k], round(est[k]*f, 2),
                        round(lo*f, 2), round(hi*f, 2), round(shift, 2),
                        round(raw_lo*f, 2), round(raw_hi*f, 2),
                        round(c_lo*f, 2), round(c_hi*f, 2)])

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "SI-5_bootstrap_comparison.csv"),
          "w", newline="") as fh:
    csv.writer(fh).writerows(out_csv)
print("\nTable written to SI-5_bootstrap_comparison.csv")
