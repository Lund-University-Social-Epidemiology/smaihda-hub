"""
run_analysis.py: the command line of the SMAIHDA hub. It needs no Claude.

  python run_analysis.py inspect --data <file> --profile <name or path>
      lists the columns of a long table (CSV or Excel) or of microdata with their values, to draft a specification; the
      profile is a name of profiles/ or the path of a profile file (v1.1.0). A profile of a wide export (reader
      wide_xlsx) stops with a message that says so (v1.2.0).
  python run_analysis.py stage1 --spec <spec.yaml> --out <folder>
      reads the data with the source profile named in the spec, builds the stratum tables, writes the data report
      and a draft of the specification with the published totals as checksums (<ID>_spec_draft.yaml), for
      approval. No measure is estimated. For an outcome that declares units outside the stratum grid
      (outcomes[].outside_grid, v1.2.0), the draft gives their totals n and cases, which the locking requires.
  python run_analysis.py run --spec <spec.yaml> --out <folder> [--notes <notes.md>] [--decisions <decisions.md>]
                             [--no-pdf] [--no-package]
      checks the toolkit (the engine commit against the pinned commit, every file against MANIFEST.sha256), locks
      the spec in the output folder or checks its lock there, runs the pipeline (stratum tables, Python engine,
      R engine and the comparison to 8 decimals, derived quantities, sensitivity analyses, at level publication the
      bootstrap and random-effects comparisons and the Stata kit, locked results, figures, full report, report
      sheet), runs the three checks of hub/check_report.py (full report, report sheet, figures), writes the
      analysis log and HANDOFF.md, and builds <ID>_package.zip with its MANIFEST.sha256. A failed check stops the
      run with exit status 1; nothing is corrected. --decisions (v1.2.0, item 6) gives a file with the decisions taken
      in the chat; its text is placed below the table of the analysis log, with its SHA-256 in the table, before the
      package and its manifest are built, so that the packaged log holds them. A file that is missing or empty stops
      the run before the analysis.

To reproduce a published study: clone the toolkit release that the study repository pins, with its submodule, run
bash setup.sh, and run the spec of the study repository against its data:
  python run_analysis.py run --spec <study>/<ID>_spec.yaml --out <folder>
The locked results must equal those of the study repository (they carry the SHA-256 of the data and the spec).

Every command ends a refusal, a reading error of the source (hub/ingest.py IngestError) and a stop of the build
(hub/build_strata.py BuildError) with "STOP: <message>" and exit status 1, never with a traceback (v1.2.0, item 3).

v1.4.0: stage1 and run check the data report, and run the full report, with C27 of hub/check_report.py (no total
called published where the hub built it); the column Source of the registry row begins with the publisher (F3).
"""
import argparse
import csv
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from hub import build_strata, ingest, manifest, profile as profmod, spec as specmod  # noqa: E402


class RunError(Exception):
    pass


# ---- the toolkit ------------------------------------------------------------------------------------------------------
def git(*args, cwd=ROOT):
    r = subprocess.run(["git", "-C", cwd] + list(args), capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def check_pdf_tools():
    """The tools of the report sheet PDF, checked before the analysis (Johan, 2026-11-21, decision b): Playwright's
    Chromium renders the PDF, pdftoppm (poppler-utils) writes its PNG previews. Returns a line for the analysis log;
    raises RunError with what to install when either is missing. Not called with --no-pdf."""
    missing = []
    if shutil.which("pdftoppm") is None:
        missing.append("pdftoppm (poppler-utils; bash setup.sh installs it, or apt-get install poppler-utils)")
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            version = b.version
            b.close()
    except Exception as e:                                           # noqa: BLE001
        version = None
        missing.append(f"Chromium for Playwright (python -m playwright install chromium): {str(e).splitlines()[0][:200]}")
    if missing:
        raise RunError("the report sheet PDF needs tools that are missing: " + "; ".join(missing)
                       + ". Install them (bash setup.sh) or run with --no-pdf.")
    return f"pdftoppm at {shutil.which('pdftoppm')}, Chromium {version}"


def check_toolkit(skip_manifest=False, engine_dir=None, manifest_root=None, manifest_path=None):
    """The engine commit must equal the commit the repository pins, and every file must match MANIFEST.sha256.
    Returns lines for the analysis log; raises RunError on a mismatch. engine_dir, manifest_root and manifest_path
    point the check at another engine checkout or manifest; the planted errors of the tests use them, and an analysis
    leaves them unset."""
    lines = []
    head = git("rev-parse", "HEAD")
    pinned = None
    t = git("ls-tree", "HEAD", "engine")
    if t:
        pinned = t.split()[2]
    actual = git("rev-parse", "HEAD", cwd=engine_dir or os.path.join(ROOT, "engine"))
    if pinned is None or actual is None:
        lines.append("Engine commit: not a git checkout, checked through MANIFEST.sha256 only")
    elif pinned != actual:
        raise RunError(f"the engine is at commit {actual}, the toolkit pins {pinned}")
    else:
        lines.append(f"Engine commit {actual} equals the pinned commit")
    lines.append(f"Toolkit commit {head}")
    if skip_manifest:
        lines.append("MANIFEST.sha256: not checked (--no-manifest, development only)")
    else:
        n, probs = manifest.check(manifest_root or ROOT, manifest_path)
        if probs:
            raise RunError(f"{len(probs)} files differ from MANIFEST.sha256: " + "; ".join(probs[:5]))
        lines.append(f"MANIFEST.sha256: {n} of {n} files match")
    return lines


# ---- stage 1 ------------------------------------------------------------------------------------------------------------
def check_data_report(res, path, spec=None):
    """C27 (v1.4.0, B3): the data report calls no total published where the hub built the totals, also after the area
    word of the specification. C35 (v1.6.0, task item 1.3): it holds no doubled full stop. A finding stops."""
    from hub import check_report as C
    with open(path, encoding="utf-8") as f:
        text = f.read()
    n, lines = C.check_margin_words(res["checks"].get("margins_built") or "published", text, spec)
    n2, lines2 = C.doubled_stops(text)                                                     # C35 (v1.6.0)
    if n or n2:
        raise RunError("data report: " + "; ".join(x.strip() for x in lines[:-1] + lines2[:-1]))


def stage1(spec_path, out):
    from hub import build_strata
    import yaml
    os.makedirs(out, exist_ok=True)
    spec, res, files = build_strata.run(spec_path, out)
    check_data_report(res, files["data_report_md"], spec)                              # v1.4.0, B3 (C27)
    with open(spec_path, encoding="utf-8") as f:
        draft = yaml.safe_load(f)
    for o in draft["outcomes"]:
        c = res["checks"][o["alias"]]
        o["checksums"] = dict(K=c["K_n_gt_0"], N=c["N"], cases=c["cases"], share_pct=c["share_pct"])
        if isinstance(o.get("outside_grid"), dict) and c.get("outside_grid_declared"):      # v1.2.0, item 4 (V13)
            o["outside_grid"]["n"] = c["outside_grid_n"]
            o["outside_grid"]["cases"] = c["outside_grid_cases"]
    texts = specmod.text_problems(spec) + specmod.period_problems(spec)    # C1, V28 (v1.6.0): refused at locking
    if texts:
        with open(files["data_report_md"], "a", encoding="utf-8") as f:
            f.write("\n## Texts of the specification\n\nThe reports quote these texts word for word, and the locking "
                    "refuses them (docs/reporting_rules.md):\n\n" + "".join(f"- {x}\n" for x in texts))
    p = os.path.join(out, f"{spec['id']}_spec_draft.yaml")
    with open(p, "w", encoding="utf-8") as f:
        f.write("# Draft specification written by run_analysis.py stage1: the checksums are the totals of this build.\n"
                "# Check every field against the data report, then approve and lock.\n")
        for w in specmod.scope_warnings(spec):     # V5: the question is asked before the spec is locked
            print(f"WARNING {w}", file=sys.stderr)
            f.write(f"# WARNING {w}\n")
        for m in exceptions_missing(spec_path):    # v1.4.0, J5: the run refuses until the request answers it
            w = f"mode exceptions: the specification does not give {m}, which the request answers in advance"
            print(f"WARNING {w}", file=sys.stderr)
            f.write(f"# WARNING {w}\n")
        for w in texts:
            print(f"WARNING {w}", file=sys.stderr)
            f.write(f"# WARNING {w}\n")
        body = yaml.safe_dump(draft, sort_keys=False, allow_unicode=True)
        if "status" not in draft:
            # v1.3.0, S1 and A6 (review of STOP V): the status as a commented line with its question, so that the field
            # enters the specification only when the user writes it, and the source USER of the log means a decision
            q = (f"# status: {spec['status']}   # QUESTION: is the analysis preliminary or final? The user decides; write "
                 f"this line without its first '#' and with the value decided. Left as a comment, the default final "
                 f"applies and the analysis log records it as DEFAULT.")
            print("QUESTION status: is the analysis preliminary or final? The user decides (the commented line of the "
                  "draft).", file=sys.stderr)
            lines = body.split("\n")
            at = next((i + 1 for i, x in enumerate(lines) if x.startswith(("report_language:", "level:"))), 0)
            body = "\n".join(lines[:at] + [q] + lines[at:])
        if "person" not in (draft.get("units") or {}):
            # v1.4.0, W2: whether the unit is a person, as a commented line with its question, as the status
            q = ("# QUESTION units.person: is the unit of the counts a person (a patient, a respondent), or something else "
                 "(a contact, a visit)? For something else, write person: false under units (default true).")
            print("QUESTION units.person: is the unit of the counts a person? The user decides (the commented line of the "
                  "draft).", file=sys.stderr)
            lines = body.split("\n")
            at = next((i + 1 for i, x in enumerate(lines) if x.startswith("units:")), 0)
            body = "\n".join(lines[:at] + [("  " if at else "") + q] + lines[at:])
        f.write(body)
    files["spec_draft"] = p
    return spec, res, files


def inspect(data, profile_name, limit=30):
    """The columns of a long table (CSV or Excel) or of microdata with their values, read as the profile (a name of
    profiles/ or the path of a profile file) says (v1.1.0: Excel, and a profile from a path). v1.4.0 (R2): a wide export
    (reader wide_xlsx), with no specification: hub/ingest.py inspect_wide()."""
    from hub import build_strata, ingest
    try:
        prof = build_strata.load_profile(profile_name, os.getcwd())
    except build_strata.BuildError as e:
        raise RunError(str(e))
    if prof["reader"] == "wide_xlsx":                                  # v1.4.0, R2 (v1.2.0: refused, with no traceback)
        for line in ingest.inspect_wide(data, prof, limit):
            print(line)
        return
    if prof["reader"] not in ("long_csv", "microdata_csv"):
        raise RunError(f"inspect reads long tables, microdata and wide exports, and the profile {profile_name} has the "
                       f"reader {prof['reader']}")
    lay = dict(prof.get("layout", {}))
    if prof["reader"] == "microdata_csv":
        lay.setdefault("encoding", "utf-8")
    header, rows = ingest.read_table(data, lay)
    vals = {c: {} for c in header}
    n = 0
    for r in rows:
        n += 1
        for c in header:
            v, d = r.get(c), vals[c]
            if len(d) <= limit:
                d[v] = d.get(v, 0) + 1
    print(f"{os.path.basename(data)}: {n} rows, {len(vals)} columns (profile {profile_name})")
    for c, d in vals.items():
        more = " ..." if len(d) > limit else ""
        print(f"  {c}: " + ", ".join(f"{k!r} ({v})" for k, v in list(d.items())[:limit]) + more)


# ---- run ------------------------------------------------------------------------------------------------------------------
def redistributable(licence):
    """A data file is copied into the package only under CC0, MIT or CC BY without NC, ND or SA; any other file is
    referenced by its source (project instructions: a licence that allows analysis does not always allow
    redistribution)."""
    s = str(licence).upper().replace("-", " ")
    return (s.startswith("CC0") or s.startswith("MIT")
            or (s.startswith("CC BY") and not any(x in s.split() for x in ("NC", "ND", "SA"))))


def read_decisions(path):
    """v1.2.0, item 6: the decisions taken in the chat, (text, file name, SHA-256); a file that is missing or holds no
    text stops the run before the analysis."""
    if not os.path.isfile(path):
        raise RunError(f"the decisions file {path} was not found. Give the file of the decisions taken in the chat, or run "
                       f"without --decisions")
    with open(path, encoding="utf-8") as f:
        text = f.read().strip()
    if not text:
        raise RunError(f"the decisions file {path} is empty. Give the decisions taken in the chat, or run without "
                       f"--decisions")
    return text, os.path.basename(path), manifest.sha256(path)


def run(spec_path, out, notes=None, pdf=True, package=True, skip_manifest=False, decisions=None):
    chat_dec = read_decisions(decisions) if decisions else None   # v1.2.0, item 6: checked before the analysis
    from hub import (bootstrap_compare, build_results, build_strata, check_report as C, derived, figures, keys as K,
                     re_compare, report_full, report_sheet, run_engine, sensitivity, stata_kit)
    from hub.r_twin import compare as rcompare, run as rrun
    os.makedirs(out, exist_ok=True)
    log = []                                       # (stage, step, decision with source, check and result)
    L = lambda st, step, dec, chk: log.append((st, step, dec, chk))
    if pdf:                                        # before the analysis, not at the end (decision b)
        L("Toolkit", "PDF tools", "The report sheet is rendered as PDF with PNG previews (DEFAULT)", check_pdf_tools())
    for x in check_toolkit(skip_manifest):
        L("Toolkit", "Clone", "", x)
    spec = specmod.load(spec_path)
    pid = spec["id"]
    for w in specmod.scope_warnings(spec):         # V5: a warning in the analysis log, not a stop (scope D)
        print(f"WARNING {w}", file=sys.stderr)
        L("Stage 1", "Scope warning", "Outside the tested ranges of this release; the question is asked before the spec is "
          "locked, and the user's choice is recorded in this log (USER)", f"WARNING {w}")
    miss = exceptions_missing(spec_path)                                                  # v1.4.0, J5
    if miss:
        raise RunError("mode exceptions: the request answers in advance what a STOP asks, and the specification does not "
                       "give " + " or ".join(miss) + ". Question for the user: " +
                       "; ".join({"status": "is the analysis preliminary or final?",
                                  "units.person": "is the unit of the counts a person?"}[m] for m in miss))
    lp = specmod.lock_path(spec_path, out)
    if os.path.exists(lp):
        rec = specmod.check_lock(spec_path, out)
        L("Stage 1", "Lock", "The specification was locked before (USER)", f"SHA-256 {rec['spec_sha256']} unchanged since {rec['locked_at']}")
    else:
        rec = specmod.lock(spec_path, out)
        L("Stage 1", "Lock", "The approved specification is locked before any measure is estimated (USER)",
          f"SHA-256 {rec['spec_sha256']}, {rec['locked_at']}")
    import yaml as _yaml
    with open(spec_path, encoding="utf-8") as f:
        raw = _yaml.safe_load(f) or {}
    L("Stage 1", "Status", f"{spec['status']} ({'USER' if 'status' in raw else 'DEFAULT'})", "")       # v1.3.0, S1, A6
    L("Stage 1", "Mode", f"{MODE_WORDS[spec['mode']]} ({'USER' if 'mode' in raw else 'DEFAULT'})", "")    # v1.4.0, J5
    if spec["mode"] == "exceptions":
        L("Stage 1", "Rules of the request", ", ".join(f"{k_} {v_}" for k_, v_ in spec["rules"].items())
          + f" ({'USER' if raw.get('rules') else 'DEFAULT'})", "")
    elif raw.get("rules"):                         # v1.4.0, review of STOP B: the form gives the rules in either mode
        L("Stage 1", "Rules of the request", ", ".join(f"{k_} {v_}" for k_, v_ in spec["rules"].items())
          + " (USER), not applied (mode steps)", "the user decides each case at the STOP of stage 1")
    for x in spec["rules_applied"]:                                                                  # J5 (C29)
        if x["rule"] == "no_stratum_reaches_minn":
            ck = f"settings.minn {spec['settings']['minn']}"
        else:
            ck = "outside the stratum grid declared for " + ", ".join(o["alias"] for o in spec["outcomes"] if o.get("outside_grid"))
        L("Stage 1", "Rule of the request applied", f"{x['rule']}: {specmod.RULE_WORDS[x['rule']]}. The case: "
          f"{' '.join(str(x['case']).split())} (USER, a rule of the request)", ck)
    if spec.get("rerun_of"):                                                                         # v1.3.0, S2
        r_ = spec["rerun_of"]
        L("Stage 1", "Rerun", f"Run {specmod.run_number(spec)} of {pid}. It replaces run {r_['run']}, delivered "
          f"{r_['delivered']} with smaihda-hub {r_['release']} from the specification of SHA-256 {r_['spec_sha256']}. "
          f"What changed: {r_['changes']} (USER)", f"The package is {specmod.package_stem(spec)}.zip")
    _, res, bfiles = build_strata.run(spec_path, out)
    if res["stop"]:
        raise RunError("build: " + "; ".join(res["stop"]))
    check_data_report(res, bfiles["data_report_md"], spec)                             # v1.4.0, B3 (C27)
    pt_ = res["checks"].get("pdf_table")                                                  # v1.5.0, V26 (B28)
    if pt_:
        L("Stage 1", "Published table", f"Table {pt_['table']} on page {pt_['page']} of {pt_['pdf']} "
          f"(doi:{pt_['doi']}), read by hub.pdf_table and read again in this run with the same bytes (USER)",
          f"SHA-256 of the PDF {pt_['pdf_sha256']}; every share reproduces its printed percentage: "
          f"{'passed' if pt_['shares_pass'] else 'FAILED'}; the rows sum to the printed total: "
          f"{'passed' if pt_['total_pass'] else 'FAILED'}")
    for x in res["checks"].get("documents") or []:                                       # v1.4.0, R3 (V19)
        L("Stage 1", "File that describes the data", f"{x['name']}: {x['description']} Licence {x['licence']} (USER)",
          f"SHA-256 {x['sha256']}; " + ("copied into the package" if x["redistribute"] else
                                        "referenced, not copied" + (f": {x['url']}" if x["url"] else "")))
    for o in spec["outcomes"]:                                                           # v1.4.0, R3 (V20)
        c_ = res["checks"][o["alias"]]
        if "unreported_expected_pass" in c_:
            L("Stage 1", f"Expected non-reporting, {o['alias']}", f"source.unreported_expected, "
              f"{c_['unreported_expected_n']} {specmod.area_period(spec, generic=True)[1]} (USER)",
              "equal to the area-periods not reported in the source" if c_["unreported_expected_pass"] else "DIFFERENT")
    for b in res["checks"].get("breaks") or []:                                                      # v1.3.0, Q3
        at = [f"{f['area_label']} {f['period']}" for f in res["flags"] if f.get("at_break")
              and f["period"] == b["first_period"] and (b["areas"] == "all" or f["area_label"] in b["areas"])]
        L("Stage 1", "Known break", f"From {b['first_period']}, {'every ' + spec['area']['label'] if b['areas'] == 'all' else ', '.join(b['areas'])}: "
          f"{b['event'].strip()} Source: {b['source'].strip()} (USER)",
          "Reported, not acted on; anomaly flags at its first period: " + (", ".join(at) if at else "none"))
    for o in spec["outcomes"]:                                                                       # v1.3.0, Q4, A8
        c = res["checks"][o["alias"]]
        for r_ in c.get("left_out") or []:
            L("Stage 1", f"Left out {o['alias']}", f"{r_['area_label']} {r_['period']}, on the decision of the user. Reason: "
              f"{r_['reason'].strip()} Source: {r_['source'].strip()} (USER)",
              (f"{r_['n']} {spec['units']['plural'] if r_['n'] != 1 else spec['units']['singular']} and {r_['cases']} "
               f"{'case' if r_['cases'] == 1 else 'cases'} of the published total, not analysed" if r_["published"] else
               "no published total") + "; treated as not reported, so that H5, H6 and minn treat it the same way")
        if c.get("left_out"):
            L("Stage 1", f"Reconciliation {o['alias']}", "", "published total = analysed + masked"
              + (" + outside the stratum grid" if c.get("outside_grid_declared") else "") + " + left out: "
              + ("yes" if c["national_reconciliation_pass"] else "NO"))
    for o in spec["outcomes"]:
        c = res["checks"][o["alias"]]
        L("Stage 1", f"Stratum table {o['alias']}", "",
          f"K {c['K_n_gt_0']} of {c['K_grid']}, N {c['N']}, cases {c['cases']}; checksums "
          f"{('passed' if c.get('checksum_pass') else 'FAILED') if 'checksum_pass' in c else 'none given'}"
          + ("" if specmod.single_period(spec) else       # v1.0.1, request 1: no anomaly rule with one period (V9 rule a)
             f"; anomaly flags {c['anomaly_flags']}, of the share of cases {c['anomaly_share_flags']}"     # v1.4.0, Q1
             + (f", level shifts at the known breaks {c['level_shift_flags']} of {c['level_shifts']}" if c.get("level_shifts") else "")
             + " (reported, not acted on)"))
    for o in spec["outcomes"]:                                                                  # v1.5.0, V27 (D15)
        if specmod.case_from(o) == "complement":
            L("Stage 1", f"Analysed case {o['alias']}", f"{o['denominator']} minus {o['case']}, the complement of the "
              f"published indicator, formed by the hub row by row from the numbers read (case_from complement, USER)",
              "The stratum table, the totals and the masking handlings hold the analysed case; the data report lists the "
              "published count, the denominator and the analysed case of each row")
    dz = specmod.design(spec)                                                                   # v1.5.0, V25 (D1)
    L("Stage 1", "Design", {"two_level": f"two_level: the {spec['area']['plural']} crossed with the sociodemographic strata",
                            "areas": f"areas: the {spec['area']['plural']} alone, each one cell of the engine",
                            "strata": "strata: the sociodemographic strata alone, in one area of the engine"}[dz]
      + f" ({'USER' if 'design' in (yaml_spec(spec_path) or {}) else 'DEFAULT'})",
      "" if dz == "two_level" else "Questions 2 and 4 are not applicable: the source does not report the strata by area")
    if dz == "two_level":
        dim, src = specmod.twin_dimension(spec)
        L("Stage 1", "Twin dimension (rule D5)", f"{dim or 'none, no pair is formed'} ({src})", "")
    L("Stage 1", "Unit", f"units.person {'true' if specmod.unit_is_person(spec) else 'false'} "                       # W2
      f"({'USER' if 'person' in spec['units'] else 'DEFAULT'})", "")
    for o in spec["outcomes"]:                     # V6: the benchmark, and its conversion from the published direction
        bm = o.get("benchmark")
        if bm:
            dec = (f"{o['alias']}: at most {bm['value']}% {o['case_words']['plural']}, met at or below it; source: "
                   f"{bm['source']} (USER)")
            if bm.get("published") is not None:
                dec += (f". Stated for the published direction as {bm['published']['value']}% ({bm['published']['wording']}) "
                        f"and converted to the analysed case as 100 minus it (USER)")
            L("Stage 1", "Benchmark", dec, "Validated at locking: a share from 0 to 100, a source in words"
              + (", and the value 100 minus the stated one" if bm.get("published") is not None else ""))
    minn_src = "USER" if "minn" in (yaml_settings(spec_path) or {}) else "DEFAULT"
    Gs, Gp = specmod.group_words(spec) if dz != "two_level" else ("stratum", "strata")        # v1.5.0, V25
    for o in spec["outcomes"]:                     # P7: the strata below minn, by the rule of the engine
        c = res["checks"][o["alias"]]
        nb = len(c["strata_below_minn"])
        L("Stage 1", f"{Gp[:1].upper() + Gp[1:]} below minn {o['alias']}", f"settings.minn = {spec['settings']['minn']} ({minn_src}); "
          f"settings.small_stratum = {spec['settings']['small_stratum']}",
          f"{nb} of {c['K_n_gt_0']} {Gp} below minn: " + (f"left out of the measures that give every {Gs} the same "
          + ("weight (VPC*, coAUC*, coAUC*EAR, EAR, the decomposition, CCI, G, CMI)" if dz == "two_level" else
             "weight (VPC*, coAUC*)")
          + " and kept in those that count individuals, as in the engine" if nb else f"every {Gs} enters every measure"))
    for o in spec["outcomes"]:                     # v1.2.0, item 4: units outside the stratum grid, by area and period
        c = res["checks"][o["alias"]]
        if not c.get("outside_grid_declared"):
            continue
        og, Ug = o["outside_grid"], spec["units"]
        w = lambda n: Ug["singular"] if n == 1 else Ug["plural"]
        AP = specmod.area_period(spec)
        k_ = c["outside_grid_area_periods"]
        L("Stage 1", f"Outside the stratum grid {o['alias']}", f"Declared: {og['meaning']} Source: {og['source']} (USER)",
          f"{c['outside_grid_n']} {w(c['outside_grid_n'])} and {c['outside_grid_cases']} "
          f"{'case' if c['outside_grid_cases'] == 1 else 'cases'} in {k_} {AP[0 if k_ == 1 else 1]}, the declared totals; "
          + ("published total = analysed + masked + outside the stratum grid: yes" if not res["checks"].get("margins_built")
             else "total = analysed + masked + outside the stratum grid: not tested, the total is built")    # v1.4.0, B3
          + "; reported, not analysed")
        dims = {d["name"]: d["label"] for d in spec["sociodemographic"]}
        parts = []
        for r in c["outside_grid"]:
            bd = [f"{dims[k]} not published {v[0]}" for k, v in (r.get("by_dim") or {}).items() if v and v[0]]
            parts.append(f"{r['area_label']}" + ("" if specmod.single_period(spec) else f" {r['period']}")
                         + f": {r['n']} {w(r['n'])}, {r['cases']} {'case' if r['cases'] == 1 else 'cases'}"
                         + (f" ({', '.join(bd)})" if bd else ""))
        L("Stage 1", f"Outside the stratum grid {o['alias']}, by {spec['area']['label']}"
          + ("" if specmod.single_period(spec) else " and period"), "", "; ".join(parts))
    run_engine.run(spec_path, out)
    L("Stage 2", "Engine", "", "Python estimates written")
    rrun.run(spec_path, out)
    rcompare.run(spec_path, out)
    derived.run(spec_path, out)
    _, sens_out, _ = sensitivity.run(spec_path, out)
    L("Stage 2", "Derived quantities and sensitivity analyses", *sensitivity_log(spec, spec_path, sens_out))
    if spec["level"] == "publication":
        bootstrap_compare.run(spec_path, out)
        re_compare.run(spec_path, out)
        L("Stage 2", "Level publication", "", "Bootstrap and random-effects comparisons")
    build_results.run(spec_path, out)
    with open(os.path.join(out, f"{pid}_results_locked.json"), encoding="utf-8") as f:
        R = K.Results(json.load(f), spec)
    agree = R.S.get("R.all_agree_8dp", {}).get("value")
    if not agree:
        raise RunError("Python and R do not agree to 8 decimals on every point estimate")
    L("Stage 2", "R twin", "", f"Every point estimate agrees to 8 decimals ({R.S['R.n_compared']['value'] if 'R.n_compared' in R.S else 'all'} compared)")
    if spec["level"] == "publication":
        stata_kit.run(spec_path, out)
        L("Stage 2", "Stata kit", "", "Generated, not run here")
    _, figs, fig_keys = figures.run(spec_path, out)
    report_full.run(spec_path, out, notes, figures=figs)
    _, sheet_files = report_sheet.run(spec_path, out, pdf=pdf)
    if spec["report_language"] == "sv":                # v1.1.0, item 6
        L("Stage 3", "Report sheet", "In Swedish (report_language sv), with the Swedish words of the spec; the English "
          "sheet beside it; the full report, the data report, this log and the keys files in English (USER)", "")
    with open(os.path.join(out, f"{pid}_full_report.md"), encoding="utf-8") as f:
        text = f.read()
    with open(os.path.join(out, f"{pid}_keys.csv"), encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    fails_t, lines_t = C.check(R, spec, text, rows, formulas=report_full.formula_strings(R, spec))
    for fl_, ln_ in (C.check_references(text, spec), C.check_sensitivity_text(R, spec, text),   # v1.3.0, D1 and D2; C33
                     C.check_margin_words(R.S["build.margins"]["value"], text, spec),       # v1.4.0, B3 (C27)
                     C.check_person_sentence(spec, text),                                   # v1.4.0, W2 (C28)
                     C.check_rules_applied(spec, text, log),                                # v1.4.0, J5 (C29)
                     C.check_one_grouping(spec, text)):                                     # v1.5.0, D5 (C32)
        fails_t += fl_
        lines_t = [x for x in lines_t if not x.startswith("RESULT")] + ln_ + ["RESULT: " + ("PASS" if fails_t == 0 else f"FAIL ({fails_t})")]
    fails_f, lines_f = C.check_figures(R, fig_keys, spec, text)
    # v1.1.0, item 6: each sheet with its keys file and its language (with sv, the Swedish sheet and the English one)
    fails_s, lines_s = 0, []
    for lang, htmls, kp in sheet_files["sheets"]:
        fs_, ls_ = C.check_sheet(R, spec, htmls, kp, lang=lang)
        # P2 and P2, text: the labels and every word of the text of the sheet inside their column and the page; required
        # with the PDF, and also run without it where the browser is installed (every run of the tests; review of f447220)
        fl_, ln_ = C.check_sheet_layout(htmls, required=pdf)
        for h_ in htmls:                                                                       # v1.4.0, W2 (C28)
            with open(h_, encoding="utf-8") as f:
                h_text = f.read()
            fp_, lp_ = C.check_person_sentence(spec, h_text, lang)
            fo_, lo_ = C.check_one_grouping(spec, h_text, lang, "sheet")                    # v1.5.0, D5 (C32)
            fl_, ln_ = fl_ + fp_ + fo_, ln_ + lp_ + lo_
        fails_s += fs_ + fl_
        lines_s += ([f"## {'Swedish' if lang == 'sv' else 'English'} sheet"] if len(sheet_files["sheets"]) > 1 else []) + \
            [x for x in ls_ if not x.startswith("RESULT")] + ln_
    lines_s += ["RESULT: " + ("PASS" if fails_s == 0 else f"FAIL ({fails_s})")]
    for name, fl, ln, key in (("Full report", fails_t, lines_t, "2. numbers"), ("Figures", fails_f, lines_f, "figures:"),
                              ("Report sheet", fails_s, lines_s, ("2. plotted marks", "7. layout"))):
        summ = "; ".join(x.strip() for x in ln if x.strip().startswith(key))
        L("Stage 3", name, "", f"hub/check_report.py: {fl} failures. {summ}")
    with open(os.path.join(out, f"{pid}_checks.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(["# Full report", *lines_t, "", "# Figures", *lines_f, "", "# Report sheet", *lines_s]) + "\n")
    if chat_dec:                                                     # v1.2.0, item 6
        L("Stage 3", "Decisions of the chat", f"{chat_dec[1]} (USER)",
          f"SHA-256 {chat_dec[2]}; its text is placed below this table")
    if fails_t or fails_f or fails_s:
        write_log(spec, out, log, chat_dec)
        raise RunError(f"checks failed: full report {fails_t}, figures {fails_f}, report sheet {fails_s} "
                       f"(see {pid}_checks.txt)")
    handoff(spec, out)
    pkg = None
    if package:
        pkg = build_package(spec, spec_path, out, log, chat_dec)
    write_log(spec, out, log, chat_dec)
    return dict(spec=spec, package=pkg, log=log)


def sensitivity_log(spec, spec_path, sens_out):
    """v1.3.0, D1: the versions of the specification with their source, and for each outcome the versions run and the
    handlings of the masked cells not run, since the outcome has no masked cell (B5: with one period H6 is H5)."""
    import yaml
    with open(spec_path, encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    mt = list(spec["masking"].get("sensitivity") or [])
    msrc = "USER" if "sensitivity" in (raw.get("masking") or {}) else "DEFAULT"
    parts = [f"handlings of masked cells {', '.join(mt) or 'none'} ({msrc})"]
    ex = [x["tag"] for x in spec.get("sensitivity_extra") or []] + [w["prefix"] for w in spec.get("weights") or []]
    if ex:
        parts.append(f"other versions {', '.join(ex)} (USER)")
    chk = []
    for o in spec["outcomes"]:
        rec = sens_out["outcomes"][o["alias"]]
        tags = [v["tag"] for v in rec["versions"]]
        c = f"{o['alias']}: run {', '.join(tags) or 'none'}"
        nr = [x["tag"] for x in rec.get("not_run") or []]
        if nr:
            c += f"; {', '.join(nr)} not run: no masked cell"
        if specmod.single_period(spec) and "H5" in tags and "H6" in tags:
            c += "; with a single period H6 leaves out the same areas as H5"
        chk.append(c)
    return "Versions of the specification: " + "; ".join(parts), "; ".join(chk)


MODE_WORDS = {"exceptions": "stop at exceptions", "steps": "stop at each step"}             # v1.4.0, J5


def exceptions_missing(spec_path):
    """v1.4.0, J5: in mode exceptions the request answers in advance what a STOP asks, so that the specification gives
    the status and whether the unit is a person. Returns the fields missing (none in mode steps)."""
    import yaml
    with open(spec_path, encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    if raw.get("mode") != "exceptions":
        return []
    return [m for m, has in (("status", "status" in raw), ("units.person", "person" in (raw.get("units") or {})))
            if not has]


def yaml_spec(spec_path):
    """The specification as written, without the defaults (v1.5.0: the source of the design in the log)."""
    import yaml
    with open(spec_path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def yaml_settings(spec_path):
    """The settings written in the spec file itself, before the defaults (the source of a decision: USER or DEFAULT)."""
    import yaml
    with open(spec_path, encoding="utf-8") as f:
        return (yaml.safe_load(f) or {}).get("settings") or {}


def write_log(spec, out, log, decisions=None):
    """The analysis log. decisions (v1.2.0, item 6): (text, file name, SHA-256) of --decisions, placed below the table;
    without it the log is that of v1.1.0, which leaves the section to the analysis chat."""
    pid = spec["id"]
    L = [f"# Analysis log: {pid}", "",
         "Every step, decision and check of the run, written by run_analysis.py. Sources of decisions: USER, ESS, METHOD, "
         "PROFILE, DEFAULT. Decisions taken in the chat are added below the table.", "",
         "| Stage | Step | Decision (source) | Check and result |", "|---|---|---|---|"]
    L += [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in log]
    L += ["", "## Decisions taken in the chat", "", decisions[0] if decisions else "(added by the analysis chat)", ""]
    p = os.path.join(out, f"{pid}_analysis_log.md")
    with open(p, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    return p


def handoff(spec, out):
    src = os.path.join(ROOT, "templates", "HANDOFF.md")
    with open(src, encoding="utf-8") as f:
        t = f.read().replace("<ID>", spec["id"]).replace("<area>", spec["area"]["label"])
    p = os.path.join(out, "HANDOFF.md")
    with open(p, "w", encoding="utf-8") as f:
        f.write(t)
    return p


def publisher(spec, base=None):
    """v1.4.0, F3 of the review of v1.3.0: the publisher of the source, from source.publisher of the spec, or else from
    the publisher of its source profile where the profile names one (not the placeholder "to be stated ..." of a generic
    profile); None where neither does."""
    p = str(spec["source"].get("publisher") or "").strip()
    if p:
        return p
    try:
        prof = build_strata.load_profile(spec["source"]["profile"], base)
    except Exception:                                                                    # noqa: BLE001
        return None
    p = str(prof.get("publisher") or "").strip()
    return p if p and not p.lower().startswith("to be ") else None


def registry_row(spec, out, base=None):
    """v1.3.0, S3 (answer 8 of STOP A): the row of claude/HUB_registry.md, with the status and no result, written as
    <ID>_registry_row.md (<ID>_r<n>_registry_row.md for a rerun) beside the package and in it.
    v1.4.0, F3: the column Source begins with the publisher (publisher()), where it is known.
    v1.4.0, J5: thirteen columns, with the mode of the analysis chat and the review, Pending until the review of the
    package; the analysis chat writes the outcome of the review in its place when it adds the row to the registry. The
    rows of earlier releases keep their eleven columns."""
    pid = spec["id"]
    with open(os.path.join(out, f"{pid}_results_locked.json"), encoding="utf-8") as f:
        meta = json.load(f)["meta"]
    from hub import keys as K
    per = [str(p) for p in spec["period"]["periods"]]
    fmt = lambda x: f"{K.month_name(x[5:7])} {x[:4]}" if re.fullmatch(r"\d{4}-\d{2}", x) else x
    when = fmt(per[0]) if len(per) == 1 else f"{fmt(per[0])} to {fmt(per[-1])}"
    data_sha = ", ".join((meta.get("data") or {}).values())
    status = spec["status"].capitalize()
    if spec.get("rerun_of"):
        r_ = spec["rerun_of"]
        status += (f", run {specmod.run_number(spec)}, replaces run {r_['run']} delivered {r_['delivered']} "
                   f"(smaihda-hub {r_['release']})")
    pub = publisher(spec, base)                                                                  # v1.4.0, F3
    src = f"{pub + ', ' if pub else ''}{spec['source']['dataset']} ({when})"
    cells = [pid, datetime.date.today().isoformat(), src, str(spec["source"]["extract_date"]),
             spec["source"]["licence"], data_sha, meta["spec"]["sha256"], f"v{meta['toolkit']['version']}",
             f"v{meta['engine']['version']}", spec["level"], status,
             MODE_WORDS[spec["mode"]].capitalize(), "Pending"]                                  # v1.4.0, J5
    stem = specmod.package_stem(spec)[:-len("_package")]
    p = os.path.join(out, f"{stem}_registry_row.md")
    with open(p, "w", encoding="utf-8") as f:
        f.write("| ID | Date | Source | Extract date | Licence | SHA-256 of data | SHA-256 of spec | Hub tag | Engine tag | Level "
                "| Status | Mode | Review |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|\n")
        f.write("| " + " | ".join(str(c).replace("|", "/") for c in cells) + " |\n")
    return p


def build_package(spec, spec_path, out, log, decisions=None):
    pid = spec["id"]
    pk = os.path.join(out, specmod.package_stem(spec))                     # v1.3.0, S2: <ID>_r<n>_package for a rerun
    if os.path.exists(pk):
        shutil.rmtree(pk)
    os.makedirs(pk)
    names = [f"{pid}_results_locked.json", f"{pid}_results_long.csv", f"{pid}_results_overview.xlsx",
             f"{pid}_full_report.md", f"{pid}_full_report.docx", f"{pid}_keys.csv", f"{pid}_figures_keys.csv",
             f"{pid}_report_sheet_keys.csv", f"{pid}_data_report.md", f"{pid}_data_report.json", f"{pid}_checks.txt",
             f"{pid}_report_sheet_en_keys.csv", "HANDOFF.md", os.path.basename(specmod.lock_path(spec_path, out)),
             os.path.basename(registry_row(spec, out, os.path.dirname(os.path.abspath(spec_path))))]   # v1.3.0, S3; F3
    names += sorted(x for x in os.listdir(out) if x.startswith(f"{pid}_report_sheet") and x.endswith((".pdf", ".html")))
    names += sorted(x for x in os.listdir(out) if x.startswith(f"{pid}_fig") and x.endswith(".png"))
    if spec["level"] == "publication":
        names += sorted(x for x in os.listdir(out) if x.startswith(f"{pid}_bootstrap_comparison") or x.startswith(f"{pid}_RE_"))
    files = []
    for n in names:
        s = os.path.join(out, n)
        if os.path.exists(s):
            shutil.copy2(s, os.path.join(pk, n))
            files.append(n)
    shutil.copy2(spec_path, os.path.join(pk, os.path.basename(spec_path)))
    files.append(os.path.basename(spec_path))
    pv = spec["source"]["profile"]                     # v1.1.0, item 5: a profile from a path travels with the analysis
    if profmod.is_path(pv):
        pf = profmod.resolve(pv, os.path.dirname(os.path.abspath(spec_path)))
        shutil.copy2(pf, os.path.join(pk, os.path.basename(pf)))
        files.append(os.path.basename(pf))
        log.append(("Stage 3", "Package", f"The profile file {pv} copied beside the spec; a rerun places it at the path of "
                    "the spec (USER)", f"SHA-256 {profmod.sha256(pf)}, as locked"))
    if spec["level"] == "publication":
        kit = next((x for x in os.listdir(out) if x.startswith(pid) and x.endswith("_stata_kit") and os.path.isdir(os.path.join(out, x))), None)
        if kit:
            shutil.copytree(os.path.join(out, kit), os.path.join(pk, kit))
            files += [os.path.relpath(os.path.join(dp, f), pk) for dp, _, fs in os.walk(os.path.join(pk, kit)) for f in fs]
    lic = spec["source"]["licence"]
    base = os.path.dirname(os.path.abspath(spec_path))
    for x in build_strata.documents(spec, base):                                         # v1.4.0, R3 (V19)
        if x["redistribute"]:
            os.makedirs(os.path.join(pk, "documents"), exist_ok=True)
            p_ = x["path"] if os.path.isabs(x["path"]) else os.path.join(base, x["path"])
            shutil.copy2(p_, os.path.join(pk, "documents", x["name"]))
            files.append(os.path.join("documents", x["name"]))
            log.append(("Stage 3", "Package", f"File that describes the data copied: {x['name']}, licence {x['licence']} "
                        f"allows redistribution (DEFAULT)", ""))
        else:
            log.append(("Stage 3", "Package", f"File that describes the data referenced, not copied: {x['name']}, licence "
                        f"{x['licence']} (DEFAULT)", x["url"] or "the source named in the specification"))
    if redistributable(lic):
        os.makedirs(os.path.join(pk, "data"), exist_ok=True)
        for fd in spec["source"]["files"]:
            p = fd["path"] if os.path.isabs(fd["path"]) else os.path.join(base, fd["path"])
            shutil.copy2(p, os.path.join(pk, "data", os.path.basename(p)))
            files.append(os.path.join("data", os.path.basename(p)))
        for o in spec["outcomes"]:
            n = f"{pid}_stratum_table_{o['alias']}.csv"
            shutil.copy2(os.path.join(out, n), os.path.join(pk, "data", n))
            files.append(os.path.join("data", n))
        pt = spec["source"].get("pdf_table")                                              # v1.5.0, V26 (B28)
        if pt:
            from hub import pdf_table as PTm
            for k in ("pdf", "profile", "record"):
                if k == "profile":                     # v1.6.0, 4.4: a name of profiles/tables/ or a path (D11)
                    p = PTm.resolve_profile(pt[k], base)
                else:
                    p = pt[k] if os.path.isabs(pt[k]) else os.path.join(base, pt[k])
                shutil.copy2(p, os.path.join(pk, "data", os.path.basename(p)))
                files.append(os.path.join("data", os.path.basename(p)))
            img = f"{pid}_published_table.png"
            if os.path.exists(os.path.join(out, img)):
                shutil.copy2(os.path.join(out, img), os.path.join(pk, img))
                files.append(img)
            log.append(("Stage 3", "Package", f"The published PDF, its table profile, the record of the extraction and the "
                        f"image of the page copied: licence {lic} allows redistribution (DEFAULT)", ""))
        log.append(("Stage 3", "Package", f"Data files and stratum tables copied: licence {lic} allows redistribution (DEFAULT)", ""))
    else:
        log.append(("Stage 3", "Package", f"Data files and stratum tables referenced, not copied: licence {lic} (DEFAULT)",
                    f"Source: {spec['source']['dataset']}, {spec['source'].get('url', '')}"))
    write_log(spec, pk, log + [("Stage 3", "Package", "", f"{len(files) + 2} files with MANIFEST.sha256 and the log")],
              decisions)
    files.append(f"{pid}_analysis_log.md")
    manifest.write_package(pk, files)
    stem = specmod.package_stem(spec)                                                  # v1.3.0, S2
    z = os.path.join(out, f"{stem}.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in files + [manifest.NAME]:
            zf.write(os.path.join(pk, f), os.path.join(stem, f))
    log.append(("Stage 3", "Package", "", f"{os.path.basename(z)}: {len(files)} files and MANIFEST.sha256"))
    return z


def main(argv=None):
    ap = argparse.ArgumentParser(description="SMAIHDA hub, the command line (no Claude needed)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("inspect", help="list the columns and values of a long table or microdata file")
    a1.add_argument("--data", required=True)
    a1.add_argument("--profile", required=True)
    a2 = sub.add_parser("stage1", help="stratum tables, data report and a draft specification")
    a2.add_argument("--spec", required=True)
    a2.add_argument("--out", required=True)
    a3 = sub.add_parser("run", help="the analysis from an approved specification")
    a3.add_argument("--spec", required=True)
    a3.add_argument("--out", required=True)
    a3.add_argument("--notes", default=None, help="the analyst notes, a passage written with keys")
    a3.add_argument("--decisions", default=None, help="the decisions taken in the chat, placed below the table of the "
                                                      "analysis log before the package is built")
    a3.add_argument("--no-pdf", action="store_true", help="the report sheet as HTML only (no Chromium)")
    a3.add_argument("--no-package", action="store_true")
    a3.add_argument("--no-manifest", action="store_true", help="development only: skip MANIFEST.sha256")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "inspect":
            inspect(a.data, a.profile)
        elif a.cmd == "stage1":
            spec, res, files = stage1(a.spec, a.out)
            for k_, v in files.items():
                print(f"{k_}: {v}")
            if res["stop"]:
                print("STOP: " + "; ".join(res["stop"]), file=sys.stderr)
                return 1
        else:
            r = run(a.spec, a.out, a.notes, pdf=not a.no_pdf, package=not a.no_package, skip_manifest=a.no_manifest,
                    decisions=a.decisions)
            for st, step, dec, chk in r["log"]:
                print(f"{st} | {step} | {dec} | {chk}")
            if r["package"]:
                print(f"package: {r['package']}")
    except (RunError, specmod.SpecError, profmod.ProfileError, ingest.IngestError, build_strata.BuildError) as e:
        print(f"STOP: {e}", file=sys.stderr)                        # v1.2.0, item 3: a reading or build error, no traceback
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
