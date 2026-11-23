"""
SI-2 (ESS adaptation) - Simple-Means MAIHDA in Python.

Engine: S2_File_smaihda_python.py v1.10.0, shipped in this folder and imported
verbatim. It is v1.9.0 of the S-MAIHDA preprint (S2 File) with one addition, the
option of survey weights, which this program does not use; without weights it
gives the v1.9.0 numbers. No function is modified here.

Data: the published stratum table, ESS_tabla_estratos_n_casos.csv (SI\\SI-7_Data),
one row per stratum and outcome with the number of individuals (n) and the
number with the outcome (cases). Every measure of the article is computed from
these two numbers per stratum, and the engine reads the table directly.

Adaptations, all outside the engine:
  1. one stratum design: EU-27 (24 countries), sex x age4 x income difficulty,
     384 country-sociodemographic strata
  2. outcome names (three binary outcomes)
  3. the output lines of this study

Run: python SI-2_smaihda_python_ESS.py > SI-2_ESS_output.txt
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

sys.path.insert(0, ENGINE)
import importlib.util
spec = importlib.util.spec_from_file_location(
    "smaihda_engine", os.path.join(ENGINE, "S2_File_smaihda_python.py"))
sm = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]]          # the engine parses argv at import; keep it quiet
spec.loader.exec_module(sm)

# The version printed in the output is read from the header of the engine just
# loaded, so that the label names the code that produced the numbers.
_m = re.search(r"v(\d+\.\d+\.\d+)", open(os.path.join(ENGINE, "S2_File_smaihda_python.py"),
                                            encoding="utf8").read(4000))
_ENGINE_VER = _m.group(1) if _m else "unknown"

# ---- locate the dataset -------------------------------------------------
# Searched relative to this file, so the script runs from any directory.
# SMAIHDA_ESS_CSV overrides it.
def _find_csv(name):
    env = os.environ.get("SMAIHDA_ESS_CSV")
    if env:
        return env
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(here, name),
                 os.path.join(here, "..", "SI-7_Data", name),
                 os.path.join(here, "..", "..", "SI-7_Data", name),
                 os.path.join(here, "SI-7_Data", name),
                 name):
        if os.path.exists(cand):
            return cand
    raise SystemExit("Dataset " + name + " not found. Set SMAIHDA_ESS_CSV.")

CSV = _find_csv("ESS_tabla_estratos_n_casos.csv")

OUTCOMES = ["salud_mala", "salud_regular_mala", "limitacion"]

# The stratum table. The engine forms the cells from it (per_cell). N is the
# number of individuals: the largest n of each stratum across the outcomes,
# since the outcomes differ only by their missing values.
rows = list(csv.DictReader(open(CSV, encoding="utf-8")))
_nmax = {}
for r in rows:
    _nmax[r["strata_global_id"]] = max(_nmax.get(r["strata_global_id"], 0), int(float(r["n"])))

print(f"smaihda Python v{_ENGINE_VER} | minn = {sm.MINN} | B = {sm.B} | seed = {sm.SEED} | "
      f"within-context bootstrap (contexts fixed)")
print(f"N={sum(_nmax.values())}  countries={len({r['area'] for r in rows})}  "
      f"SD={len({r['strata_sociodem_id'] for r in rows})}  "
      f"C-SD strata={len({r['strata_global_id'] for r in rows})}")

f = lambda x: x * 100

for out in OUTCOMES:
    area, sd, n, ev, p = sm.per_cell(rows, out)
    d = sm.decompose(area, n, p)
    c = sm.coefficients(d)
    ci = sm.bootstrap(area, sd, n, p)

    print(f"\n===== {out}  (prevalence {d['grand']*100:.1f}%) =====  N={int(n.sum())}")
    print(f"  cells: {d['K_all']} occupied; {d['K_std']} with n >= {sm.MINN} "
          f"({d['N_excl']:.0f} individuals excluded from the standardised block)")
    print(f"  median n = {np.median(n):.0f}, min n = {n.min():.0f}")
    print(f"  identity weighted : {c['ident_w']:.8f} vs {c['den_w']:.8f}")
    print(f"  identity standard.: {c['ident_s']:.8f} vs {c['den_s']:.8f}")

    dev, dlo, dhi, dsig = sm.deviations(area, n, ev)
    print(f"  STEP 4 deviations (Wilson shift): {int(dsig.sum())} of {d['K_all']} "
          f"significant; range {dev.min():.3f} to {dev.max():.3f}")

    def line(name, val, key):
        lo, hi = ci[key]
        print(f"  {name:28} {f(val):6.2f}%  ({f(lo):.2f} to {f(hi):.2f})")

    line("VPC_A, crude", c["VPC_A"], "VPC_A")
    line("VPC_SD, crude", c["VPC_SD"], "VPC_SD")
    line("VPC/ICC_A+SD, crude", c["VPC_ASD"], "VPC_ASD")
    line("CCI, crude", c["GCCI"], "GCCI")
    line("VPC_A std, uncorrected", c["VPC_A_s"], "VPC_A_s")
    line("VPC_A std, corrected", c["VPC_A_c"], "VPC_A_c")
    line("VPC_SD std, uncorrected", c["VPC_SD_s"], "VPC_SD_s")
    line("VPC_SD std, corrected", c["VPC_SD_c"], "VPC_SD_c")
    line("VPC/ICC_A+SD std, uncorr", c["VPC_ASD_s"], "VPC_ASD_s")
    line("VPC/ICC_A+SD std, corrected", c["VPC_ASD_c"], "VPC_ASD_c")
    line("CCI, std, uncorrected", c["GCCI_s"], "GCCI_s")
    line("CCI, std, corrected", c["GCCI_c"], "GCCI_c")
    line("coAUC (C-SD strata)", sm.auc(n, p), "AUC")
    line("coAUC (country level)", sm.auc_area(area, n, p), "AUC_area")
    line("coAUC* (C-SD strata)", sm.auc_std(n, p), "AUC_s")
    line("coAUC* (country, size)", sm.auc_area_std(area, n, p), "AUC_area_s")
    line("coAUC*EAR (country)", sm.auc_area_ear(area, n, p), "AUC_area_ear")

    cl = sm.classify(n, p, threshold=d["grand"])
    print(f"  threshold (pop. prevalence) = {cl['threshold']*100:.2f}%")
    print(f"  strata flagged high-risk    = {cl['n_flag']}")
    print(f"  sensitivity / specificity   = {cl['sens']*100:.1f}% / {cl['spec']*100:.1f}%")
    print(f"  positive predictive value   = {cl['ppv']*100:.1f}%")
    print(f"  TP / FP / FN / TN (indiv.)  = {cl['TP']:.0f} / {cl['FP']:.0f} / "
          f"{cl['FN']:.0f} / {cl['TN']:.0f}")

    cci, g, cmi = sm.three_way(area, sd, n, p)
    print("  contextual decomposition (standardised; CMI noise-corrected):")
    for nm, val, key in (("CCI  clustering  ", cci, "CCI"),
                         ("G    additive    ", g, "G"),
                         ("CMI  modification", cmi, "CMI")):
        lo, hi = ci[key]
        print(f"    {nm} = {val:5.1f}%  ({lo:.1f} to {hi:.1f})")
