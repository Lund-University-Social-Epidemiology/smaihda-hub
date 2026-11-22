"""
hub/run_engine.py: the Python engine on the stratum table of each outcome, with the check of coAUC*EAR.

Starts from SI-2_smaihda_python_VT.py (VT package v1.9.1), itself an adaptation of
SI-2_smaihda_python_ESS.py, and takes in SI-2b_coAUC_EAR_VT.py as the check of coAUC*EAR
(step 1 mapping, section 5.1). The engine is imported verbatim; nothing in it is modified.

Adaptations of SI-2 (each change from the VT program):
  E1. The engine is the pinned submodule, engine/python/S2_File_smaihda_python.py, in place of the
      copy in the SI folder or SMAIHDA_ENGINE_DIR. The run stops if the commit of engine/ differs
      from the engine commit recorded when the spec was locked. Another engine folder can be given
      for the comparison of engine versions (test 4 of the build prompt); the provenance then names
      it, and the commit check is not made.
  E2. minn, B and seed come from the locked spec (settings) and are set on the engine module before
      any call, in place of the engine's defaults, which equal the hub's defaults. The run stops if
      the spec asks for a bootstrap, interval or threshold other than those of the engine.
  E3. One stratum table per outcome of the spec, <ID>_stratum_table_<alias>.csv written by
      hub/build_strata.py, with the outcome alias in the column outcome, in place of the two phase
      tables with the outcome over90.
  E4. The words of the output lines: the area label and its plural from the spec for "region" and
      "regions", the outcome alias for the phase, and "individuals" for "contacts" (the word of the
      ESS program and of the engine).
  E5. Output: <ID>_engine_output.txt (the printed lines of SI-2) and <ID>_engine_estimates.json (the
      same estimates at full precision, keyed by outcome alias in place of phase), with the
      provenance: engine version read from its header, SHA-256 of the engine file, engine commit,
      settings, Python and numpy versions, and the SHA-256 of each stratum table.
  E6. The run stops if the spec is not locked or was changed after locking (hub/spec.check_lock).
Unchanged: the calls to the engine and their order, the printed lines and their formats, and the
estimates written at full precision.

Adaptations of SI-2b (the check of coAUC*EAR):
  C1. Runs in this module after SI-2, on the cells of the same outcome, with the engine module and
      the settings already loaded, in place of a separate program with its own engine import.
  C2. The result is written into the estimates file under coauc_ear_check, and its printed lines
      are appended to the output file. The run stops if SI-2b and the engine differ by 1e-12 or
      more on coAUC*EAR or on the area coAUC* (the assertions of build_results_VT.py).
  C3. "region" replaced by the area label of the spec.
Unchanged: auc_area_ear() and interval() of SI-2b, the replicate loop and its random stream.

Run: python -m hub.run_engine --spec <spec.yaml> --out <folder>
     (after hub/build_strata.py has written the stratum tables to <folder> and the spec is locked)
"""
import argparse
import csv
import importlib.util
import json
import os
import platform
import re
import sys

import numpy as np

from hub import spec as specmod

HUB_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE_FILE = "S2_File_smaihda_python.py"
PINNED_ENGINE_DIR = os.path.join(HUB_ROOT, "engine", "python")
CHECK_TOL = 1e-12          # build_results_VT.py: SI-2b and the engine agree on coAUC*EAR


class EngineError(Exception):
    pass


# ---- the engine (E1) -------------------------------------------------------------------------------
def load_engine(engine_dir=None):
    """Imports the engine verbatim. The engine parses sys.argv at import, so argv is emptied for the
    import and restored afterwards."""
    edir = os.path.abspath(engine_dir or PINNED_ENGINE_DIR)
    path = os.path.join(edir, ENGINE_FILE)
    if not os.path.exists(path):
        raise EngineError(f"engine not found: {path}")
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("smaihda_engine", path)
    sm = importlib.util.module_from_spec(spec)
    argv = sys.argv
    sys.argv = [argv[0]]
    try:
        spec.loader.exec_module(sm)
    finally:
        sys.argv = argv
    with open(path, encoding="utf8") as f:
        m = re.search(r"v(\d+\.\d+\.\d+)", f.read(4000))
    info = dict(version=m.group(1) if m else "unknown", file=os.path.relpath(path, HUB_ROOT) if path.startswith(HUB_ROOT) else path,
                sha256=specmod.sha256_file(path), commit=specmod.git_commit(os.path.dirname(edir)),
                pinned=engine_dir is None)
    return sm, info


def apply_settings(sm, settings):
    """E2: the settings of the locked spec on the engine module."""
    if settings.get("bootstrap") != "within-context":
        raise EngineError(f"bootstrap {settings.get('bootstrap')!r}: only the within-context bootstrap of the engine is supported")
    if settings.get("interval") != "recentred and truncated percentile":
        raise EngineError(f"interval {settings.get('interval')!r}: only the engine's recentred and truncated percentile interval is supported")
    if settings.get("threshold") != "crude overall share":
        raise EngineError(f"threshold {settings.get('threshold')!r}: only the crude overall share is supported")
    sm.MINN, sm.B, sm.SEED = int(settings["minn"]), int(settings["B"]), int(settings["seed"])


def table_path(spec, outdir, alias):
    return os.path.join(outdir, f"{spec['id']}_stratum_table_{alias}.csv")


# ---- SI-2b: coAUC*EAR computed with its own function (C1 to C3) -------------------------------------
def auc_area_ear(sm, area, n, p, minn=None):
    """Country-level contextual AUC with every stratum given the same size: each
    country is scored by the plain mean of the proportions of its strata (EAR)
    and counted once. Strata with n < minn are excluded, as in the engine."""
    minn = sm.MINN if minn is None else minn
    keep = np.asarray(n, float) >= minn
    a_, p_ = np.asarray(area)[keep], np.asarray(p, float)[keep]
    areas = np.unique(a_)
    ear = np.array([p_[a_ == a].mean() for a in areas])
    return sm.auc(np.ones(len(areas)), ear)


def interval(est, rep):
    rep = np.asarray(rep, float); m = np.nanmean(rep)
    lo = est + (np.nanpercentile(rep, 2.5) - m); hi = est + (np.nanpercentile(rep, 97.5) - m)
    return max(lo, 0.0), min(hi, 1.0)


def coauc_ear_check(sm, area, n, p):
    rng = np.random.default_rng(sm.SEED); ni = np.rint(n).astype(int)
    r_ear, r_std = [], []
    for _ in range(sm.B):
        pp = rng.binomial(ni, p) / ni
        r_ear.append(auc_area_ear(sm, area, n, pp)); r_std.append(sm.auc_area_std(area, n, pp))
    e_ear, e_std = auc_area_ear(sm, area, n, p), sm.auc_area_std(area, n, p)
    l1, h1 = interval(e_ear, r_ear); l2, h2 = interval(e_std, r_std)
    e_eng = sm.auc_area_ear(area, n, p)
    return dict(coAUC_EAR=float(e_ear), coAUC_EAR_ci=[float(l1), float(h1)],
                coAUC_area_std=float(e_std), coAUC_area_std_ci=[float(l2), float(h2)], engine_auc_area_ear=float(e_eng))


# ---- SI-2: the engine on each outcome ----------------------------------------------------------------
def run(spec_path, outdir, engine_dir=None):
    spec = specmod.load(spec_path)
    lock = specmod.check_lock(spec_path, outdir if os.path.exists(specmod.lock_path(spec_path, outdir)) else None)   # E6
    sm, einfo = load_engine(engine_dir)
    if engine_dir is None and einfo["commit"] != lock.get("engine_commit"):
        raise EngineError(f"engine/ is at {einfo['commit']}, the spec was locked with engine {lock.get('engine_commit')}")
    apply_settings(sm, spec["settings"])
    A, Ap = spec["area"]["label"], spec["area"]["plural"]
    f = lambda x: x * 100
    L = []
    out = L.append
    estimates = {"engine": einfo, "minn": sm.MINN, "B": sm.B, "seed": sm.SEED,
                 "python": platform.python_version(), "numpy": np.__version__,
                 "spec_sha256": lock["spec_sha256"], "tables": {}, "outcomes": {}}

    out(f"smaihda Python v{einfo['version']} | minn = {sm.MINN} | B = {sm.B} | seed = {sm.SEED} | "
        f"within-context bootstrap (contexts fixed)")

    for o in spec["outcomes"]:
        al = o["alias"]
        CSV = table_path(spec, outdir, al)
        if not os.path.exists(CSV):
            raise EngineError(f"stratum table not found: {CSV} (run hub/build_strata.py first)")
        estimates["tables"][al] = dict(file=os.path.basename(CSV), sha256=specmod.sha256_file(CSV))
        # The stratum table. The engine forms the cells from it (per_cell). N is the
        # number of individuals: the largest n of each stratum across the outcomes (one here).
        with open(CSV, encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        _nmax = {}
        for r in rows:
            _nmax[r["strata_global_id"]] = max(_nmax.get(r["strata_global_id"], 0), int(float(r["n"])))
        out(f"\n######## {al} ({os.path.basename(CSV)})")
        out(f"N={sum(_nmax.values())}  {Ap}={len({r['area'] for r in rows})}  "
            f"SD={len({r['strata_sociodem_id'] for r in rows})}  "
            f"A-SD strata={len({r['strata_global_id'] for r in rows})}")

        area, sd, n, ev, p = sm.per_cell(rows, al)
        d = sm.decompose(area, n, p)
        c = sm.coefficients(d)
        ci = sm.bootstrap(area, sd, n, p)

        out(f"\n===== {al}  (prevalence {d['grand']*100:.1f}%) =====  N={int(n.sum())}")
        out(f"  cells: {d['K_all']} occupied; {d['K_std']} with n >= {sm.MINN} "
            f"({d['N_excl']:.0f} individuals excluded from the standardised block)")
        out(f"  median n = {np.median(n):.0f}, min n = {n.min():.0f}")
        out(f"  identity weighted : {c['ident_w']:.8f} vs {c['den_w']:.8f}")
        out(f"  identity standard.: {c['ident_s']:.8f} vs {c['den_s']:.8f}")

        dev, dlo, dhi, dsig = sm.deviations(area, n, ev)
        out(f"  STEP 4 deviations (Wilson shift): {int(dsig.sum())} of {d['K_all']} "
            f"significant; range {dev.min():.3f} to {dev.max():.3f}")

        def line(name, val, key):
            lo, hi = ci[key]
            out(f"  {name:28} {f(val):6.2f}%  ({f(lo):.2f} to {f(hi):.2f})")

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
        line("coAUC (A-SD strata)", sm.auc(n, p), "AUC")
        line(f"coAUC ({A} level)", sm.auc_area(area, n, p), "AUC_area")
        line("coAUC* (A-SD strata)", sm.auc_std(n, p), "AUC_s")
        line(f"coAUC* ({A}, size)", sm.auc_area_std(area, n, p), "AUC_area_s")
        line(f"coAUC*EAR ({A})", sm.auc_area_ear(area, n, p), "AUC_area_ear")

        cl = sm.classify(n, p, threshold=d["grand"])
        out(f"  threshold (pop. prevalence) = {cl['threshold']*100:.2f}%")
        out(f"  strata flagged high-risk    = {cl['n_flag']}")
        out(f"  sensitivity / specificity   = {cl['sens']*100:.1f}% / {cl['spec']*100:.1f}%")
        out(f"  positive predictive value   = {cl['ppv']*100:.1f}%")
        out(f"  TP / FP / FN / TN (indiv.)  = {cl['TP']:.0f} / {cl['FP']:.0f} / "
            f"{cl['FN']:.0f} / {cl['TN']:.0f}")

        cci, g, cmi = sm.three_way(area, sd, n, p)
        out("  contextual decomposition (standardised; CMI noise-corrected):")
        for nm, val, key in (("CCI  clustering  ", cci, "CCI"),
                             ("G    additive    ", g, "G"),
                             ("CMI  modification", cmi, "CMI")):
            lo, hi = ci[key]
            out(f"    {nm} = {val:5.1f}%  ({lo:.1f} to {hi:.1f})")

        # E5: the same estimates at full precision
        est = {k: float(c[k]) for k in c}
        est.update(AUC=float(sm.auc(n, p)), AUC_area=float(sm.auc_area(area, n, p)),
                   AUC_s=float(sm.auc_std(n, p)), AUC_area_s=float(sm.auc_area_std(area, n, p)),
                   AUC_area_ear=float(sm.auc_area_ear(area, n, p)),
                   CCI=float(cci), G=float(g), CMI=float(cmi))
        estimates["outcomes"][al] = dict(
            N=int(n.sum()), cases=int(ev.sum()), prevalence=float(d["grand"]), pbar_s=float(d["pbar_s"]),
            K_all=int(d["K_all"]), K_std=int(d["K_std"]), N_excl=float(d["N_excl"]),
            grid=int(len(np.unique(area)) * len(np.unique(sd))), median_n=float(np.median(n)), min_n=float(n.min()),
            n_lt5=int((n < 5).sum()), n_lt10=int((n < 10).sum()), n_lt30=int((n < 30).sum()),
            N_lt30=float(n[n < 30].sum()), cells_p0=int((ev == 0).sum()), N_p0=float(n[ev == 0].sum()),
            components={k: float(d[k]) for k in ("V_A", "V_SD", "V_I", "V_A_s", "V_SD_s", "V_I_s", "V_A_c", "V_SD_c")},
            step4_sig=int(dsig.sum()), step4_min=float(dev.min()), step4_max=float(dev.max()),
            estimates=est, ci={k: [float(v[0]), float(v[1])] for k, v in ci.items()},
            classification={k: (float(v) if not isinstance(v, int) else v) for k, v in cl.items()})

    # ---- SI-2b: the check of coAUC*EAR ----
    out("")
    out(f"coAUC*EAR | engine v{einfo['version']} | minn = {sm.MINN} | B = {sm.B} | seed = {sm.SEED} | within-context bootstrap")
    for o in spec["outcomes"]:
        al = o["alias"]
        with open(table_path(spec, outdir, al), encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        area, sd, n, ev, p = sm.per_cell(rows, al)
        b = coauc_ear_check(sm, area, n, p)
        e_ear, e_std = b["coAUC_EAR"], b["coAUC_area_std"]
        (l1, h1), (l2, h2) = b["coAUC_EAR_ci"], b["coAUC_area_std_ci"]
        out(f"\n===== {al} =====")
        out(f"  coAUC*EAR ({A}, size and composition)   {100*e_ear:6.2f}%  ({100*l1:.2f} to {100*h1:.2f})")
        out(f"  coAUC*    ({A}, size; check vs SI-2)     {100*e_std:6.2f}%  ({100*l2:.2f} to {100*h2:.2f})")
        out(f"  composition, coAUC* minus coAUC*EAR         {100*(e_std-e_ear):+6.2f} points")
        out(f"  check: engine auc_area_ear                  {100*b['engine_auc_area_ear']:6.2f}%  "
            f"(|difference| {abs(b['engine_auc_area_ear'] - e_ear):.1e})")
        eo = estimates["outcomes"][al]
        b["agree"] = bool(abs(e_ear - eo["estimates"]["AUC_area_ear"]) < CHECK_TOL and
                          abs(e_std - eo["estimates"]["AUC_area_s"]) < CHECK_TOL)
        eo["coauc_ear_check"] = b

    os.makedirs(outdir, exist_ok=True)
    pid = spec["id"]
    files = dict(output=os.path.join(outdir, f"{pid}_engine_output.txt"),
                 estimates=os.path.join(outdir, f"{pid}_engine_estimates.json"))
    with open(files["output"], "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    with open(files["estimates"], "w", encoding="utf-8") as fh:
        json.dump(estimates, fh, indent=1)
    bad = [al for al, eo in estimates["outcomes"].items() if not eo["coauc_ear_check"]["agree"]]
    if bad:
        raise EngineError(f"SI-2b and the engine disagree on coAUC*EAR or the {A} coAUC* for {', '.join(bad)}")
    return spec, estimates, files


def main(argv=None):
    ap = argparse.ArgumentParser(description="Python engine on the stratum table of each outcome, with the check of coAUC*EAR")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        _, _, files = run(a.spec, a.out)
    except (EngineError, specmod.SpecError) as e:
        print(f"STOP: {e}", file=sys.stderr)
        return 1
    for k, v in files.items():
        print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
