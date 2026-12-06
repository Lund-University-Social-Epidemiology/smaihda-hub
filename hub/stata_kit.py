"""
hub/stata_kit.py: the kit for an independent validation in Stata (level publication).

Writes the folder <ID>_stata_kit/ in the output folder:
  <ID>_stratum_table_<alias>.csv   the stratum tables of the analysis, as read by the Python and R engines
  smaihda.ado, smaihda.sthlp        the Stata command of the pinned engine (CC BY 4.0, see LICENSE_smaihda.txt)
  <ID>_stata_validation.do          the analysis in Stata, with the expected values in its header
  <ID>_rebuild_check.do             a rebuild of the stratum tables from the source file, compared stratum by stratum
                                    (for sources read with the wide_xlsx reader; otherwise not written, and the guide
                                    says so)
  README.md                         the validation guide: what to run, what to compare, what to report back

Starts from SI-1_Stata/make_SI-1_do_VT.py, VALIDATION_GUIDE_Stata.md and hub_extras/RPV_rebuild_check_reconstructed.do
(VT package v1.9.1; the last is the rebuild check in Stata of 2026-10-20 of the waiting-time study, Öberg J,
Perez Vicente R, Midlöv P, Merlo J, reconstructed from its log).

Adaptations (each change from the VT programs):
  T1. The expected values are read from <ID>_results_locked.json and written with hub/keys.py (no number typed by
      hand), for every outcome of the spec, in place of the two VT phases. The lines are those of make_SI-1_do_VT.py.
  T2. The do-file calls smaihda with minn(), bootstrap() and seed() of the locked spec, and with the outcome alias;
      `which smaihda` must report the engine version of the locked file. The note [STATA VALIDATION PENDING] becomes
      the statement that the do-file is for an independent check.
  T3. The rebuild do-file is generated from the source profile and the spec: the cell range from the first data row,
      the variable names of the index columns (ASCII, lower case), the column range from the number of periods and
      measures, the positions of the case and denominator measures, the identities of the spec as assertions, the
      periods of the spec, the margin labels, the area codes, the category positions and the formula of
      strata_sociodem_id of hub/spec.py, and one comparison per outcome with its filter. The comparison of that
      rebuild check (merge 1:1 on area and strata_sociodem_id, count of differences, sums) is kept.
  T4. The guide (README.md) is generated with the totals of the locked file; the VT-specific notes (Gävleborg,
      patient-chosen columns, version history of 1.8.x) are left out.
  T5. The comment of the do-file names the rows "<area>-by-sociodemographic" where the area label is a single word,
      else "area-by-sociodemographic" (V8 of hub/spec.py; Johan's review of f447220, 2026-11-22).
  T6. v1.3.0, A4 (review of STOP A of 2026-11-24): the rebuild do-file takes the number of index columns that the reader
      found (layout.index_columns of the profile, or the columns before the year row), where v1.2.0 took the count of
      the spec, so that its check against the index columns of the spec can fail.
  T7. v1.3.0, Q4: the rebuild do-file drops the area-periods left out on the user's decision.
  T8. v1.5.0 (task item c; D2 and D3 of the plan): with one grouping the expected values are the measures of the groups,
      which smaihda reports as its A-SD strata (VPC crude and standardised and corrected, coAUC and coAUC*), and the
      header says which measures of the log are not results of the analysis; the rebuild do-file is written for two_level
      only.
  T9. v1.5.0 (D15): for an outcome with case_from complement the rebuild do-file forms the analysed case as the
      denominator minus the published count, as hub/ingest.py does, before the comparison with the stratum table.
Unchanged: the import of the stratum table, `drop if n == 0` before the call (the Python engine skips those cells),
the optional `compare` call, and what to report back.

Run: python -m hub.stata_kit --spec <spec.yaml> --out <folder>   (after hub/build_results.py)
"""
import argparse
import os
import re
import shutil
import sys
import unicodedata

from hub import build_strata, keys as keysmod, spec as specmod

HUB_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE_STATA = os.path.join(HUB_ROOT, "engine", "stata")


def ascii_name(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_") or "v"


def col_letter(i):
    """1-based column number to the Excel letters (1 -> A, 27 -> AA)."""
    s = ""
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def q(s):
    return '"' + str(s).replace('"', "'") + '"'


def validation_do(spec, R, kitname):
    pid = spec["id"]
    A, Ap = spec["area"]["label"], spec["area"]["plural"]
    st = spec["settings"]
    meta = R.res["meta"]

    def l(name, key, d=2):
        x = R.S[key]
        return f"*     {name:32} {x['value']:6.{d}f}%  ({x['lo']:.{d}f} to {x['hi']:.{d}f})"
    exp = []
    one = specmod.one_grouping(spec)                                                                    # T8
    G = specmod.group_words(spec)[1]
    for o in spec["outcomes"]:
        al = o["alias"]
        v = lambda k: R.S[f"{al}.{k}"]["value"]
        if one:                                         # T8: the measures of the groups, the cells of smaihda
            exp += [f"*   {al}: {o['label']} (prevalence {v('prevalence'):.2f}%, N = {keysmod.n0(v('N'))}, cases = {keysmod.n0(v('cases'))})",
                    l(f"VPC {G}, crude (VPC/ICC_A+SD)", f"{al}.VPC_ASD"),
                    l(f"VPC* {G} (A+SD std, corrected)", f"{al}.VPC_ASD_c"),
                    l(f"coAUC {G} (A-SD strata)", f"{al}.AUC"), l(f"coAUC* {G} (A-SD strata, size-std)", f"{al}.AUC_s"), "*"]
            continue
        exp += [f"*   {al}: {o['label']} (prevalence {v('prevalence'):.2f}%, N = {keysmod.n0(v('N'))}, cases = {keysmod.n0(v('cases'))})",
                l("VPC/ICC_A+SD, crude", f"{al}.VPC_ASD"), l("VPC/ICC_A+SD std, corrected", f"{al}.VPC_ASD_c"),
                l("VPC_A std, corrected", f"{al}.VPC_A_c"), l("CCI, std, corrected", f"{al}.GCCI_c"),
                l("AUC (A-SD strata)", f"{al}.AUC"), l(f"AUC ({A} level)", f"{al}.AUC_area"),
                l("AUC* (A-SD strata, size-std)", f"{al}.AUC_s"), l(f"AUC* ({A} level, size-std)", f"{al}.AUC_area_s"),
                l(f"coAUC*EAR ({A} level)", f"{al}.coAUC_EAR"),
                f"*     {'CCI / G / CMI (%)':32} {v('CCI'):5.1f} / {v('G'):.1f} / {v('CMI'):.1f}", "*"]
    loops = []
    for o in spec["outcomes"]:
        al = o["alias"]
        loops += [f'import delimited using "{pid}_stratum_table_{al}.csv", clear encoding(utf8)',
                  "count", "drop if n == 0", "quietly tab area", f'display "areas ({Ap}) = " r(r)',
                  "quietly tab strata_sociodem_id", 'display "SD strata = " r(r)',
                  "tabstat n cases, statistics(sum) format(%12.0fc)",
                  f'smaihda cases if outcome == "{al}", area(area) ///',
                  f"    sdstratum(strata_sociodem_id) n(n) minn({st['minn']}) bootstrap({st['B']}) seed({st['seed']})", ""]
    al0 = spec["outcomes"][0]["alias"]
    rows_ = (f"{A if ' ' not in A.strip() else 'area'}-by-sociodemographic" if not one else
             f"{specmod.group_words(spec)[0]} ({'each area is one cell, strata_sociodem_id 1' if specmod.design(spec) == 'areas' else 'one area, area 1'})")
    note_ = ("" if not one else
             f"\n* The analysis has one grouping, the {G}: smaihda reports them as its A-SD strata,\n"
             f"* and its measures of the {'sociodemographic strata' if specmod.design(spec) == 'areas' else 'area'}, of the "
             f"decomposition (CCI, G, CMI) and of\n* the EAR are not results of this analysis.\n*")
    return f"""* ==================================================================
* {pid}: Simple-Means MAIHDA in Stata, an independent check
* ==================================================================
* Written by hub/stata_kit.py (smaihda-hub {meta['toolkit']['version']}, commit {meta['toolkit']['commit']})
* from {pid}_results_locked.json. Run it in Stata from this folder and compare the log
* with the expected values below. Report back as README.md says.
*
* The analysis runs with the smaihda command v{meta['engine']['version']}, unchanged, from the
* stratum tables of the analysis, one row per {rows_}
* stratum with the number of individuals (n) and of cases (cases). The command
* reads the table with the option n(). Rows with n = 0 are dropped before the
* call, as the Python engine skips them.
*{note_}
* Requires: smaihda.ado and smaihda.sthlp of this folder. -which smaihda- must
* report version {meta['engine']['version']}.
* ==================================================================

capture log close
clear all
set more off
log using "{pid}_stata_validation.log", replace text
which smaihda

* Expected values. The point estimates are those of the Python and R
* programs. The interval limits agree with theirs within Monte Carlo
* error only (different random number generators). The limits below are
* those of the Python program.
*
{chr(10).join(exp)}

{chr(10).join(loops)}
* ------------------------------------------------------------------
* Optional: comparison with random-effects MAIHDA (melogit). Uncomment.
* ------------------------------------------------------------------
* import delimited using "{pid}_stratum_table_{al0}.csv", clear encoding(utf8)
* drop if n == 0
* smaihda cases if outcome == "{al0}", area(area) ///
*     sdstratum(strata_sociodem_id) n(n) minn({st['minn']}) bootstrap({st['B']}) seed({st['seed']}) compare

log close
"""


def rebuild_do(spec, profile, periods_in_source, index_columns_found=None):
    """T3: the rebuild of the stratum tables from a wide export, after the rebuild check of the waiting-time study. T6 (v1.3.0, A4): the number
    of index columns is the one the reader found (the data report, checks.index_columns_found), which the profile gives or
    the year row counts, and the index columns that the spec names must equal it. T7 (v1.3.0, Q4): the area-periods left
    out on the user's decision are dropped, as the build drops them."""
    pid = spec["id"]
    lay = profile["layout"]
    measures = list(spec["source"]["measures"])
    nmeas, nper = len(measures), len(periods_in_source)
    # index column names, in the order of the measure row: the area, the dimensions and the outcome filters
    idx_names = [spec["area"]["variable"]] + [d["variable"] for d in spec["sociodemographic"]]
    for o in spec["outcomes"]:
        for k in (o.get("filter") or {}):
            if k not in idx_names:
                idx_names.append(k)
    nidx = lay.get("index_columns") or index_columns_found                                # T6 (A4)
    if nidx is None:
        return None, "the number of index columns of the source is not known (no layout.index_columns, no count of the reader)"
    if len(idx_names) != nidx:
        return None, (f"the spec names {len(idx_names)} index columns, and the source has {nidx} "
                      f"({'the profile' if lay.get('index_columns') else 'counted from the year row'})")
    v = {n: ascii_name(n) for n in idx_names}
    first, last = col_letter(nidx + 1), col_letter(nidx + nmeas * nper)
    src = os.path.basename(spec["source"]["files"][0]["path"])
    keep = [periods_in_source.index(str(p)) + 1 for p in spec["period"]["periods"]]
    L = [f"* {pid}: rebuild of the stratum tables from the source file, compared stratum by stratum.",
         "* Written by hub/stata_kit.py, after the rebuild check in Stata of the waiting-time study.",
         "* Put the source file in this folder (or change the local source), and run from this folder.", "",
         "capture log close", "clear all", "set more off", f'log using "{pid}_rebuild_check.log", replace text', "",
         f'local source "{src}"',
         f'import excel using "`source\'", cellrange(A{lay["first_data_row"]}) allstring clear',
         f"rename ({' '.join(col_letter(i + 1) for i in range(nidx))}) ({' '.join(v[n] for n in idx_names)})",
         f"drop if {v[idx_names[1]]} == \"\"                      // the footer and empty rows", "",
         "local i = 0", f"foreach x of varlist {first}-{last} {{", "    local ++i", f"    local m = ceil(`i'/{nmeas})",
         f"    local k = mod(`i'-1, {nmeas}) + 1          // " + ", ".join(f"{j + 1} {mm}" for j, mm in enumerate(measures)),
         "    rename `x' x`k'_`m'", "}",
         f"reshape long {' '.join(f'x{j + 1}_' for j in range(nmeas))}, i({' '.join(v[n] for n in idx_names)}) j(period)",
         f"keep if inlist(period, {', '.join(str(k) for k in keep)})   // the periods of the spec, by position in the source"]
    for (alab, per), (i_, x_) in sorted(specmod.left_out(spec).items(), key=lambda kv: kv[1][0]):    # T7 (Q4)
        L.append(f"drop if {v[spec['area']['variable']]} == {q(alab)} & period == {periods_in_source.index(per) + 1}"
                 f"   // left out on the user's decision (exclude_area_periods)")
    L.append("")
    marg = [f'{v[spec["area"]["variable"]]} == {q(spec["area"]["margin"])}'] + \
           [f'{v[d["variable"]]} == {q(d["margin"])}' for d in spec["sociodemographic"]]
    L.append("drop if " + " | ".join(marg) + "   // the published margins")
    if profile.get("label_normalisation", {}).get("dash_to_hyphen"):
        for n in idx_names:
            L.append(f'replace {v[n]} = ustrregexra({v[n]}, "[–—]", "-")')
    L += [f"tab {v[n]}" for n in idx_names] + [""]
    den = measures.index(spec["outcomes"][0]["denominator"]) + 1
    L += [f"gen n     = real(x{den}_)                 // {measures[den - 1]}"]
    cases_by = {}
    for o in spec["outcomes"]:                                                                          # T9 (V27)
        k = measures.index(o["case"]) + 1
        if specmod.case_from(o) == "complement":
            d_ = measures.index(o["denominator"]) + 1
            cases_by.setdefault(specmod.case_measure(o), (f"real(x{d_}_) - real(x{k}_)",
                                                          f"{o['denominator']} minus {o['case']}, the analysed case"))
        else:
            cases_by.setdefault(o["case"], (f"real(x{k}_)", o["case"]))
    for j, (m, (expr, what)) in enumerate(cases_by.items()):
        L.append(f"gen cases{'' if j == 0 else j + 1} = {expr} if !missing(n)   // {what}")
    for t in spec["source"].get("identities", []):
        parts, total = build_strata.parse_identity(t)
        lhs = " + ".join(f"real(x{measures.index(p) + 1}_)" for p in parts)
        L.append(f"assert {lhs} == real(x{measures.index(total) + 1}_) if !missing(n)   // {t}")
    L += ["", "gen area = ."]
    av = v[spec["area"]["variable"]]
    for a in specmod.area_codes(spec):
        L.append(f"replace area = {a['code']:<3} if {av} == {q(a['label'])}")
    sizes = [len(d["categories"]) for d in spec["sociodemographic"]]
    terms = []
    for i, d in enumerate(spec["sociodemographic"]):
        L.append(f"gen {ascii_name(d['name'])}_i = .")
        for j, c in enumerate(d["categories"]):
            L.append(f"replace {ascii_name(d['name'])}_i = {j} if {v[d['variable']]} == {q(c['label'])}")
        mult = 1
        for s in sizes[i + 1:]:
            mult *= s
        terms.append(f"{ascii_name(d['name'])}_i*{mult}" if mult > 1 else f"{ascii_name(d['name'])}_i")
    L += [f"gen strata_sociodem_id = 1 + {' + '.join(terms)}", "assert !missing(area) & !missing(strata_sociodem_id)", ""]
    for j, o in enumerate(spec["outcomes"]):
        ix_ = list(cases_by).index(specmod.case_measure(o))
        cv = "cases" if ix_ == 0 else f"cases{ix_ + 1}"
        cond = " & ".join(f"{v[k]} == {q(val)}" for k, val in (o.get("filter") or {}).items()) or "1"
        L += [f"* outcome {o['alias']}: {o['label']}", "preserve",
              f"    keep if {cond}",
              f"    collapse (sum) n_mine = n cases_mine = {cv}, by(area strata_sociodem_id)",
              "    tempfile mine", "    save `mine'",
              f'    import delimited using "{pid}_stratum_table_{o["alias"]}.csv", clear encoding(utf8)',
              "    merge 1:1 area strata_sociodem_id using `mine'",
              "    tab _merge                       // every row must be 3 (matched)",
              "    count if n != n_mine | cases != cases_mine",
              "    list area strata_sociodem_id n n_mine cases cases_mine if n != n_mine | cases != cases_mine",
              "    tabstat n_mine cases_mine, stat(sum) format(%12.0fc)", "restore", ""]
    L.append("log close")
    return "\n".join(L) + "\n", None


def guide(spec, R, rebuild_note):
    pid = spec["id"]
    A, Ap = spec["area"]["label"], spec["area"]["plural"]
    meta = R.res["meta"]
    rows = []
    for o in spec["outcomes"]:
        al = o["alias"]
        rows.append(f"| {al}: {o['label']} | {R.render(f'{al}.build.K_n_gt_0', 'n')[0]} | {R.render(f'{al}.build.N', 'n')[0]} | "
                    f"{R.render(f'{al}.build.cases', 'n')[0]} |")
    return f"""# Validation guide: independent check in Stata ({pid})

This kit is for an independent validation of the analysis {pid} in Stata. It has two parts: (A) the S-MAIHDA
estimates computed from the stratum tables, and (B) the handling of the source file. Written by `hub/stata_kit.py`
(smaihda-hub {meta['toolkit']['version']}) from `{pid}_results_locked.json`.

## Files

| What | File |
|---|---|
| Stratum tables, one row per {A + " by sociodemographic stratum" if not specmod.one_grouping(spec) else specmod.group_words(spec)[0]}, with `n` and `cases` | `{pid}_stratum_table_<alias>.csv` |
| Do-file of the analysis, with the expected values in its header | `{pid}_stata_validation.do` |
| Do-file of the rebuild from the source file | `{pid}_rebuild_check.do` {"" if not rebuild_note else "(not written: " + rebuild_note + ")"} |
| smaihda v{meta['engine']['version']} | `smaihda.ado`, `smaihda.sthlp` (licence in `LICENSE_smaihda.txt`) |
| Every result of the Python and R analysis, flat (key, value, lo, hi) | `{pid}_results_long.csv` in the package |

## A. The estimates

1. Run `{pid}_stata_validation.do` from this folder. It reads each stratum table with `import delimited`, drops the
   rows with `n == 0`, and calls `smaihda` with `minn()`, `bootstrap()` and `seed()` of the analysis for each outcome.
2. `which smaihda` must report version {meta['engine']['version']}. Use the copy in this folder.
3. Compare the log with the expected values in the header of the do-file and with `{pid}_results_long.csv`. Point
   estimates should agree with the Python and R values to rounding. Bootstrap interval limits should agree within
   Monte Carlo error only, since Stata and Python use different random number generators.
4. Optional: the `compare` option at the end of the do-file runs the random-effects comparison.

## B. The source file

Run `{pid}_rebuild_check.do` with the source file `{os.path.basename(spec['source']['files'][0]['path'])}` in this
folder. It applies the rules of the build (source profile `{spec['source']['profile']}`) and compares the result with
the stratum tables, stratum by stratum. The build must reproduce these totals:

| Outcome | Strata with n > 0 | n | cases |
|---|---|---|---|
{chr(10).join(rows)}

## What to report back

The Stata logs, any estimate that differs from the expected values beyond rounding, and any stratum where the
rebuilt `n` or `cases` differs from the stratum tables.
"""


def run(spec_path, outdir):
    spec = specmod.load(spec_path)
    specmod.check_lock(spec_path, outdir if os.path.exists(specmod.lock_path(spec_path, outdir)) else None)
    pid = spec["id"]
    R = keysmod.load(os.path.join(outdir, f"{pid}_results_locked.json"))
    kit = os.path.join(outdir, f"{pid}_stata_kit")
    os.makedirs(kit, exist_ok=True)
    for o in spec["outcomes"]:
        shutil.copy(os.path.join(outdir, f"{pid}_stratum_table_{o['alias']}.csv"), kit)
    for f in ("smaihda.ado", "smaihda.sthlp"):
        shutil.copy(os.path.join(ENGINE_STATA, f), kit)
    with open(os.path.join(kit, "LICENSE_smaihda.txt"), "w", encoding="utf-8") as f:
        f.write("smaihda.ado and smaihda.sthlp are the Stata command of smaihda "
                f"v{R.res['meta']['engine']['version']} (https://github.com/Lund-University-Social-Epidemiology/smaihda, "
                f"commit {R.res['meta']['engine']['commit']}), licensed under CC BY 4.0 by its authors, Merlo et al. Cite the "
                "S-MAIHDA preprint (medRxiv, doi:10.64898/2026.08.17.26360592) and the Zenodo DOI of the version.\n")
    files = {"validation_do": os.path.join(kit, f"{pid}_stata_validation.do")}
    with open(files["validation_do"], "w", encoding="utf-8") as f:
        f.write(validation_do(spec, R, kit))
    profile = build_strata.load_profile(spec["source"]["profile"], os.path.dirname(os.path.abspath(spec_path)))
    note = None
    if specmod.one_grouping(spec):                                                                      # T8
        note = "the rebuild do-file is written for the design two_level only"
    elif profile["reader"] == "wide_xlsx":
        with open(os.path.join(outdir, f"{pid}_data_report.json"), encoding="utf-8") as f:
            ch_ = __import__("json").load(f)["checks"]
        txt, note = rebuild_do(spec, profile, ch_["periods_in_source"], ch_.get("index_columns_found"))   # T6 (A4)
        if txt:
            files["rebuild_do"] = os.path.join(kit, f"{pid}_rebuild_check.do")
            with open(files["rebuild_do"], "w", encoding="utf-8") as f:
                f.write(txt)
    else:
        note = f"the source is read with the {profile['reader']} reader; the rebuild do-file is written for wide_xlsx only"
    files["guide"] = os.path.join(kit, "README.md")
    with open(files["guide"], "w", encoding="utf-8") as f:
        f.write(guide(spec, R, note))
    return spec, files


def main(argv=None):
    ap = argparse.ArgumentParser(description="Kit for an independent validation in Stata (level publication)")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        _, files = run(a.spec, a.out)
    except specmod.SpecError as e:
        print(f"STOP: {e}", file=sys.stderr)
        return 1
    for k, v in files.items():
        print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
