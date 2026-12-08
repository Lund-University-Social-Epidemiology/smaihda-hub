"""
Planted errors: the checks of hub/check_report.py must catch every error planted in a correct report.

Starts from test_check_manuscript_doc_VT.py of the VT tools (13 planted-error tests of the manuscript check).
Adaptations: PE1. the fixture is the full report of the golden VT case and its keys file, built in the test from the
raw extract (never committed; VT: draft 1 of the manuscript, exported from Claude Docs); PE2. the check is called as
a function (hub/check_report.check()), with the formulas of the toolkit, in place of a subprocess; PE3. the sentences
that receive the planted errors are those of the full report; the unknown citation is checked against a RIS file
written by the test; PE4. new tests for the hub: a formula span that the toolkit does not generate, a typed number in a
table cell, the references not checked, a typed number and "contextual AUC" on the report sheet, a value of a figure
that differs from the locked file, and a key outside the catalogue; PE5. after Johan's review of part 7c: "contextual
AUC*" in a text (decision c), and the small strata (item 1): a figure that treats a small stratum against the rule, a
small stratum drawn without its record, and a sentence of the full report that the rule does not give; PE6. the
planted errors of the toolkit (build prompt, step 3, test 8): a spec changed after locking (run_analysis.run stops), a
file that differs from MANIFEST.sha256, and an engine commit that differs from the pinned one
(run_analysis.check_toolkit stops), each with a clean control; PE7. the benchmark (Johan, 2026-11-21): on a small case of
its own with a benchmark (3 areas by 2 strata, written by the test), a benchmark typed in the full report in place of its
key, and on the report sheet a benchmark line that differs from the spec and a panel without its benchmark line, each
with a clean control; PE8. the constructions on the words of the spec (hub/check_report.check_wording(); Johan's review
of 65c3feb, 2026-11-22): the four sentences of the review planted in the full report and the report sheet of the golden
VT case ("the risk of a long wait", "in a sex-age pattern common to all regions", "Of the contacts without a long
wait", "arose in strata"), each found, with the clean full report and the clean report sheet as controls. The planted
typed number of the report sheet follows the new wording of Question 1 ("The overall share of long waits was"); PE9. the
layout of the text of the report sheet (hub/check_report.check_sheet_layout(), P2, text; Johan's review of f447220): a stratum
that cannot wrap, longer than its column, planted in Question 1 of the golden VT sheet, found, with the clean sheet as
control. The planted error of a hyphen that joins a word of more than one word (HYPHEN) is in
tests/wording/test_wording.py, on a sheet whose dimensions include "age group".
Unchanged: the 13 tests of VT, each with the exit status and the message that must appear.

v1.5.0 (task item c; D5 of the plan): the full report and the report sheet of design areas and design strata pass
check_one_grouping() (clean controls), and each planted error is found: a value in place of the sentence of Question 2,
in the full report and on the sheet, a sentence about the decomposition, and one about the level held at one value.
v1.6.0 (task item 1.1, C34): a key left unrendered in the full report and on the report sheet, each found.
v1.6.0 (task item 1.3, C35): a doubled full stop ("indicator..") in the full report, on the report sheet and in the data
report, each found; clean controls, an ellipsis ("..." and "…") and "et al." in the full report, and the data report of
the golden VT case.
v1.6.0 (task item 4.3; V29, F29): the definition of the denominator in the Analysis summary with a doubled full stop is
found (C35); with one full stop it passes (clean control).
Run: python tests/planted_errors/test_planted_errors.py [--out <folder with the golden VT run>]
Without --out, or where the folder holds no locked results, the golden VT chain is run first (about 2 minutes).
"""
import argparse
import csv
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from hub import (bootstrap_compare, build_results, build_strata, catalogue, check_report as C, derived, figures,  # noqa: E402
                 keys as K, re_compare, report_full, report_sheet, run_engine, sensitivity, spec as specmod)
from hub.r_twin import compare as rcompare, run as rrun  # noqa: E402
import run_analysis  # noqa: E402

SPEC = os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml")


def chain(out):
    """The golden VT chain up to the reports, as tests/golden/vt/test_results.py runs it."""
    build_strata.run(SPEC, out)
    specmod.lock(SPEC, out)
    run_engine.run(SPEC, out)
    rrun.run(SPEC, out)
    rcompare.run(SPEC, out)
    derived.run(SPEC, out)
    sensitivity.run(SPEC, out)
    bootstrap_compare.run(SPEC, out)
    re_compare.run(SPEC, out)
    build_results.run(SPEC, out)


def benchmark_errors(out):
    """PE7. The planted errors of the benchmark, on a small case with a benchmark: (name, ok, detail, output)."""
    d = os.path.join(out, "benchmark_case")
    os.makedirs(d, exist_ok=True)
    table = os.path.join(d, "bm_stratum_table.csv")
    cells = [(1, 1, 100, 10), (1, 2, 100, 30), (2, 1, 100, 20), (2, 2, 100, 40), (3, 1, 100, 15), (3, 2, 100, 35)]
    with open(table, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["area", "strata_sociodem_id", "strata_global_id", "grp", "outcome", "n", "cases"])
        for a, g, n, c in cells:
            w.writerow([a, g, a * 10 + g, g, "bm", n, c])
    pid = "BM-20261121-planted"
    sp = dict(id=pid, purpose="Planted errors of the benchmark.", level="standard", report_language="en",
              source=dict(profile="stratum_table", dataset="Invented stratum table of the planted errors", url="https://github.com/"
                          "Lund-University-Social-Epidemiology/smaihda-hub", extract_date="2026-11-21",
                          legal_status="Invented counts made by the code of the repository", licence="MIT",
                          files=[dict(path=table, sha256=specmod.sha256_file(table))], measures=["n", "cases"]),
              outcomes=[dict(alias="bm", label="Test outcome", filter=dict(outcome="bm"), case="cases", denominator="n",
                             direction="A case is an individual with the outcome. A higher share is worse.", higher_is_worse=True,
                             benchmark=dict(value=20, source="an invented target of the planted errors"))],
              area=dict(variable="area", label="area", plural="areas", margin="All areas",
                        categories=[dict(label=f"Area {x}", code=i + 1, short=x) for i, x in enumerate("ABC")]),
              sociodemographic=[dict(variable="grp", name="grp", label="group", margin="All",
                                     categories=[dict(label=f"Group {i}", text=f"in group {i}", code=i) for i in (1, 2)])],
              period=dict(variable="none", label="table", plural="tables", periods=["cross-section"], pooled=True),
              settings=dict(B=200), masking=dict(primary="complete_case", sensitivity=[]), report=dict(title="Benchmark"))
    spec_path = os.path.join(d, "spec.yaml")
    with open(spec_path, "w", encoding="utf-8") as f:
        yaml.safe_dump(sp, f, sort_keys=False, allow_unicode=True)
    run = os.path.join(d, "run")
    run_analysis.run(spec_path, run, pdf=False, package=False, skip_manifest=True)
    spec = specmod.load(spec_path)
    with open(os.path.join(run, f"{pid}_results_locked.json"), encoding="utf-8") as f:
        R = K.Results(json.load(f), spec)
    with open(os.path.join(run, f"{pid}_full_report.md"), encoding="utf-8") as f:
        text = f.read()
    with open(os.path.join(run, f"{pid}_keys.csv"), encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    out_ = []
    formulas = report_full.formula_strings(R, spec)
    for name, t, must, want in (("benchmark_text_clean", text, "RESULT: PASS", 0),
                                ("benchmark_typed_in_text", text.replace("of at most 20.0%", "of at most 20%", 1),
                                 "NUMBER WITHOUT KEY '20'", 1)):
        fails, lines = C.check(R, spec, t, rows, formulas=formulas)
        o = "\n".join(lines)
        out_.append((name, (1 if fails else 0) == want and must in o and (want == 0 or t != text),
                     f"failures {fails}, '{must}' {'found' if must in o else 'NOT found'}", o))
    sheet = os.path.join(run, f"{pid}_report_sheet.html")
    with open(sheet, encoding="utf-8") as f:
        h = f.read()
    m = re.search(r'<line class="mk" x1="([\d.]+)" x2="([\d.]+)"([^>]*data-k="bm\.bm\.value" data-v="([^"]+)"[^>]*)/>', h)
    moved = h.replace(m.group(0), m.group(0).replace(f'x1="{m.group(1)}" x2="{m.group(2)}"', 'x1="60.000" x2="60.000"')
                      .replace(f'data-v="{m.group(4)}"', 'data-v="25.0"'), 1)
    for name, hh, must in (("benchmark_sheet_clean", h, "RESULT: PASS"),
                           ("benchmark_line_differs_from_spec", moved, "MARK VALUE bm.bm.value: carries 25.0, stored 20.0"),
                           ("benchmark_line_missing", h.replace(m.group(0), "", 1), "BENCHMARK bm: 0 benchmark lines")):
        hp = os.path.join(d, f"planted_{name}.html")
        with open(hp, "w", encoding="utf-8") as f:
            f.write(hh)
        fails, lines = C.check_sheet(R, spec, [hp], os.path.join(run, f"{pid}_report_sheet_keys.csv"))
        o = "\n".join(lines)
        want = 0 if hh is h else 1
        out_.append((name, (1 if fails else 0) == want and must in o, f"failures {fails}, '{must}' "
                     f"{'found' if must in o else 'NOT found'}", o))
    return out_


def html_text(h):
    """The text of the report sheet: the figures, the letters of the footnotes and the tags left out."""
    t = re.sub(r"<style.*?</style>", " ", h, flags=re.S)
    t = re.sub(r"<svg.*?</svg>", " ", t, flags=re.S)
    t = re.sub(r"<sup>.*?</sup>", " ", t, flags=re.S)
    t = re.sub(r"</(?:p|td|th|h1|h2|div)>", ". ", t)
    return html.unescape(re.sub(r"<[^>]+>", "", t))


def wording_errors(R, spec, text, rows, h):
    """PE8. The four sentences of Johan's review of 65c3feb planted in the full report and the report sheet of the golden
    VT case; the clean texts are the controls. The texts that the user wrote in the spec are set aside (in the full
    report the text of every spec key, on the sheet the title, the definition of a case, the note on the data, the
    dataset and the licence)."""
    strata = list(R.words.values())
    aside_t = [r["written"] for r in rows if r["key"].startswith("spec.")]
    aside_s = [spec["report"].get(x) or "" for x in ("title", "case_definition", "data_note")] + \
        [spec["source"]["dataset"], spec["source"]["licence"]]
    sheet = html_text(h)
    out_ = []
    for name, t, aside, old, new, must in (
            ("wording_clean_report", text, aside_t, None, None, "wording: 0 findings"),
            ("wording_clean_sheet", sheet, aside_s, None, None, "wording: 0 findings"),
            ("wording_risk_of_a", sheet, aside_s, "structure the share of long waits", "structure the risk of a long wait",
             "ARTICLE (case word 'long wait')"),
            ("wording_dimension_pattern", sheet, aside_s, "in a pattern of sex and age common to all regions",
             "in a sex-age pattern common to all regions", "PATTERN (in a <dimension> pattern)"),
            ("wording_without_a", text, aside_t, "Of the non-cases,", "Of the contacts without a long wait,",
             "ARTICLE (case word 'long wait')"),
            ("wording_arose", text, aside_t, "were in strata classified as low risk", "arose in strata classified as low risk",
             "PATTERN (a verb that presupposes an event or a person)")):
        if old is not None:
            assert old in t, old
            t = t.replace(old, new, 1)
        fails, lines = C.check_wording(spec, t, strata, set_aside=aside)
        o = "\n".join(lines)
        want = 0 if old is None else 1
        out_.append((name, (1 if fails else 0) == want and must in o, f"findings {fails}, '{must}' "
                     f"{'found' if must in o else 'NOT found'}", o))
    return out_


def toolkit_errors(out):
    """PE6. The three planted errors of the toolkit, each with its clean control: (name, ok, detail, output)."""
    res = []
    tmp = tempfile.mkdtemp(prefix="planted_toolkit_", dir=out)

    def stops(fn, must):
        try:
            fn()
        except Exception as e:                                       # noqa: BLE001
            return must in str(e), f"stopped: {str(e)[:160]}"
        return False, "did not stop"

    def passes(fn):
        try:
            fn()
            return True, "passed"
        except Exception as e:                                       # noqa: BLE001
            return False, f"stopped: {str(e)[:160]}"

    # a spec changed after locking: the Malmö spec, copied with absolute data paths, locked, then changed
    m = os.path.join(ROOT, "tests", "golden", "malmo", "spec.yaml")
    with open(m, encoding="utf-8") as f:
        sp = yaml.safe_load(f)
    for fl in sp["source"]["files"]:
        fl["path"] = os.path.normpath(os.path.join(os.path.dirname(m), fl["path"]))
    sp_path, run_out = os.path.join(tmp, "spec.yaml"), os.path.join(tmp, "run")
    with open(sp_path, "w", encoding="utf-8") as f:
        yaml.safe_dump(sp, f, sort_keys=False, allow_unicode=True)
    os.makedirs(run_out)
    specmod.lock(sp_path, run_out)
    ok, d = passes(lambda: specmod.check_lock(sp_path, run_out))
    res.append(("spec_unchanged_after_lock", ok, d, ""))
    sp["purpose"] = sp.get("purpose", "") + " Changed after locking."
    with open(sp_path, "w", encoding="utf-8") as f:
        yaml.safe_dump(sp, f, sort_keys=False, allow_unicode=True)
    ok, d = stops(lambda: run_analysis.run(sp_path, run_out, pdf=False, package=False, skip_manifest=True), "SHA-256")
    res.append(("spec_changed_after_lock", ok, d, ""))

    # a file that differs from MANIFEST.sha256: two toolkit files copied with their manifest, then one changed
    root = os.path.join(tmp, "toolkit")
    rels = ["run_analysis.py", os.path.join("hub", "keys.py")]
    for r in rels:
        os.makedirs(os.path.dirname(os.path.join(root, r)), exist_ok=True)
        shutil.copy(os.path.join(ROOT, r), os.path.join(root, r))
    man = run_analysis.manifest.write_package(root, rels)
    ok, d = passes(lambda: run_analysis.check_toolkit(manifest_root=root, manifest_path=man))
    res.append(("manifest_matches", ok, d, ""))
    with open(os.path.join(root, "hub", "keys.py"), "a", encoding="utf-8") as f:
        f.write("\n# planted change\n")
    ok, d = stops(lambda: run_analysis.check_toolkit(manifest_root=root, manifest_path=man), "differs: hub/keys.py")
    res.append(("manifest_file_differs", ok, d, ""))

    # an engine commit that differs from the pinned one: a clone of the engine at v1.9.0
    ok, d = passes(lambda: run_analysis.check_toolkit(skip_manifest=True))
    res.append(("engine_commit_pinned", ok, d, ""))
    e19 = os.path.join(tmp, "engine_v1.9.0")
    subprocess.run(["git", "clone", "-q", "--no-checkout", os.path.join(ROOT, "engine"), e19], check=True, capture_output=True)
    subprocess.run(["git", "-C", e19, "checkout", "-q", "6daa022"], check=True, capture_output=True)
    ok, d = stops(lambda: run_analysis.check_toolkit(skip_manifest=True, engine_dir=e19), "the engine is at commit 6daa022")
    res.append(("engine_commit_differs", ok, d, ""))
    shutil.rmtree(tmp, ignore_errors=True)
    return res


def one_grouping_errors(out):
    """v1.5.0 (task item c; D5 of the plan): the full report and the report sheet of design areas and design strata
    (tests/synthetic/make_one.py) pass check_one_grouping() (clean controls); planted, each found: a value in place of the
    sentence of Question 2 or 4, in the full report and on the sheet; a sentence about the level held at one value, the
    area alone in design strata and the strata within the areas in design areas; a sentence about the decomposition (CCI)
    in either; in design areas, a row of Table S1 that names the strata. The planted keys of Questions 2 and 4 and of the
    level held at one value are in tests/unit/test_keys.py."""
    sys.path.insert(0, os.path.join(ROOT, "tests", "synthetic"))
    import make_one  # noqa: E402
    res = []
    one = make_one.write(os.path.join(out, "one_grouping"), ["one_areas", "one_strata"])
    na = C.NOT_APPLICABLE["en"]
    for name, sp1 in one.items():
        o = os.path.join(out, "one_grouping", "run_" + name)
        try:
            run_analysis.run(sp1, o, pdf=False, package=False, skip_manifest=True)
        except Exception as e:                                         # noqa: BLE001
            res.append((f"one_grouping_run_{name}", False, str(e)[:200], ""))
            continue
        sx = specmod.load(sp1)
        d = sx["design"]
        full = open(os.path.join(o, f"{sx['id']}_full_report.md"), encoding="utf-8").read()
        sh = open(os.path.join(o, f"{sx['id']}_report_sheet.html"), encoding="utf-8").read()
        n1, l1 = C.check_one_grouping(sx, full)
        n2, l2 = C.check_one_grouping(sx, sh, "en", "sheet")
        res.append((f"one_grouping_clean_{d}", n1 == 0 and n2 == 0, f"{n1} {n2}", "\n".join(l1 + l2)))
        at = full.index("### Question 2")
        q2 = full.index(na, at)
        planted = {
            f"one_grouping_{d}_value_in_place_report": (full[:q2] + "The CMI was 3.2%." + full[q2 + len(na):], "report"),
            f"one_grouping_{d}_value_in_place_sheet": (sh.replace(na, "In 4 of 12 strata the difference departed.", 1), "sheet"),
            f"one_grouping_{d}_decomposition_sentence": (full.replace("## Methods\n\n", "## Methods\n\nThe CCI was small. ", 1),
                                                         "report"),
            f"one_grouping_{d}_level_held_at_one_value": (
                full.replace("## Methods\n\n", "## Methods\n\nThe coAUC* of the area alone was low. " if d == "strata"
                             else "## Methods\n\nThe strata within the areas differed. ", 1), "report")}
        if d == "areas":                     # the rows of Table S1 of v1.5.0 before its fix, found at level publication
            planted["one_grouping_areas_table_s1_strata"] = (
                full.replace("## Tables and figures\n", "## Tables and figures\n\n| Strata classified as high risk | 7 | 7 |\n", 1),
                "report")
        for pname, (txt, kind_) in planted.items():
            n, lines = C.check_one_grouping(sx, txt, "en", kind_)
            res.append((pname, n >= 1 and txt != (full if kind_ == "report" else sh), f"{n} findings", "\n".join(lines)))
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="planted_")
    spec = specmod.load(SPEC)
    pid = spec["id"]
    if not os.path.exists(os.path.join(out, f"{pid}_results_locked.json")):
        chain(out)
    _, figs, fig_keys = figures.run(SPEC, out)
    report_full.run(SPEC, out, figures=figs)
    report_sheet.run(SPEC, out, pdf=False)
    with open(os.path.join(out, f"{pid}_results_locked.json"), encoding="utf-8") as f:
        R = K.Results(json.load(f), spec)
    with open(os.path.join(out, f"{pid}_full_report.md"), encoding="utf-8") as f:
        base = f.read()
    with open(os.path.join(out, f"{pid}_keys.csv"), encoding="utf-8") as f:
        keys = list(csv.DictReader(f))
    formulas = report_full.formula_strings(R, spec)
    ris = os.path.join(out, "planted_references.ris")
    with open(ris, "w", encoding="utf-8") as f:
        f.write("TY  - JOUR\nAU  - Merlo, Juan\nPY  - 2019\nTI  - A simple multilevel approach\nER  - \n")

    def text_check(text, rows=None):
        fails, lines = C.check(R, spec, text, rows or keys, ris=ris, formulas=formulas)
        return (1 if fails else 0), "\n".join(lines)

    def once(text, old, new):
        assert old in text, old
        return text.replace(old, new, 1)

    anchor = "**First visit.** The analytical sample holds 2,665,119 contacts"
    planted = lambda new: once(base, anchor, new)
    tests = [("clean", base, None, 0, "RESULT: PASS"),
             ("typed_number", planted("**First visit.** The analytical sample holds 2,665,119 (about 17.3%) contacts"), None, 1,
              "NUMBER WITHOUT KEY '17.3'"),
             ("deleted_number", planted("**First visit.** The analytical sample holds the contacts"), None, 1,
              "KEY NUMBER NOT IN THE TEXT '2,665,119'")]
    i = next(j for j, r in enumerate(keys) if r["key"] == "fv.N")
    stale = [dict(r) for r in keys]
    stale[i]["written"] = "2,665,118"
    tests.append(("stale_key", base, stale, 1, "the keys file has '2,665,118'"))
    unknown = [dict(r) for r in keys]
    unknown[i]["key"] = "fv.N_typo"
    tests.append(("unknown_key", base, unknown, 1, "fv.N_typo: not in the locked file"))
    q4 = re.search(r"\*\*First visit\.\*\* The CCI was ([\d.]+)%.*?G, was ([\d.]+)%", base)
    swapped = base[:q4.start(1)] + q4.group(2) + base[q4.end(1):q4.start(2)] + q4.group(1) + base[q4.end(2):]
    tests += [("swapped_numbers", swapped, None, 0, "CONTEXT"),
              ("semicolon", planted("**First visit.** The analytical sample holds; 2,665,119 contacts"), None, 1, "STYLE semicolon"),
              ("em_dash", planted("**First visit.** The analytical sample holds — 2,665,119 contacts"), None, 1, "STYLE em dash"),
              ("number_word", planted("**First visit.** The analytical sample holds three sets, 2,665,119 contacts"), None, 1,
               "NUMBER WORD 'three'"),
              ("bare_AUC", planted("**First visit.** The analytical sample holds the AUC and 2,665,119 contacts"), None, 1,
               "AUC other than coAUC"),
              ("superseded_term", planted("**First visit.** The analytical sample holds the common ARD and 2,665,119 contacts"),
               None, 1, "superseded term"),
              ("unknown_citation", planted("**First visit.** The analytical sample holds {Smith, 2020} 2,665,119 contacts"), None, 1,
               "CITATION not in the RIS file: {Smith, 2020}"),
              ("working_appendix_ignored", base + "\n\n# Working appendix\n\nThe common ARD of 12.3; three AUC values.\n", None, 0,
               "RESULT: PASS"),
              # new in the hub
              ("formula_not_generated", planted('**First visit.** The analytical sample holds <span class="formula">p = 12.3</span> '
                                                "and 2,665,119 contacts"), None, 1, "FORMULA not generated by the toolkit"),
              ("typed_number_in_table", once(base, "| Stockholm (AB) | 903,613 | 60.5 |", "| Stockholm (AB) | 903,613 | 61.5 |"),
               None, 1, "NUMBER WITHOUT KEY '61.5'"),
              ("references_ignored", base.replace("## References", "## References\n\n- Smith J. A typed 12.3; three AUC. 2020.", 1),
               None, 0, "RESULT: PASS"),
              ("contextual_AUC_in_text", planted("**First visit.** The analytical sample holds the contextual AUC* and 2,665,119 "
                                                 "contacts"), None, 1, "'contextual AUC'"),
              # v1.6.0, task item 1.1 (C34): a key left unrendered, as a period with an en dash left it in v1.5.0
              ("unrendered_key", planted("**First visit.** The analytical sample holds "
                                         "{arrays.tableA.fv[area=1].periods.2025–07.n|n} and 2,665,119 contacts"), None, 1,
               "UNRENDERED text in braces (C34)"),
              # v1.6.0, task item 1.3 (C35): a doubled full stop, and an ellipsis and "et al." as its clean control
              ("doubled_full_stop", planted("**First visit.** The analytical sample of the indicator.. holds 2,665,119 "
                                            "contacts"), None, 1, "STYLE doubled full stop"),
              ("ellipsis_et_al_clean", planted("**First visit.** As Merlo et al. wrote... the analytical sample … holds "
                                               "2,665,119 contacts"), None, 0, "RESULT: PASS"),
              # v1.6.0, task item 4.3 (V29, F29): the definition of the denominator with a doubled full stop, and with one
              ("denominator_definition_doubled_full_stop",
               once(base, "A higher share is worse. The published indicator", "A higher share is worse. Denominator: "
                    "contacts with a completed first visit.. The published indicator"), None, 1, "STYLE doubled full stop"),
              ("denominator_definition_clean",
               once(base, "A higher share is worse. The published indicator", "A higher share is worse. Denominator: "
                    "contacts with a completed first visit. The published indicator"), None, 0, "RESULT: PASS")]
    results = []
    for name, text, rows, code, must in tests:
        rc, outp = text_check(text, rows)
        results.append((name, rc == code and must in outp, f"exit {rc} (expected {code}), '{must}' "
                        f"{'found' if must in outp else 'NOT found'}", outp))

    # the report sheet: a typed number and the superseded "contextual AUC" (Johan, 2026-11-20)
    sheet = os.path.join(out, f"{pid}_report_sheet.html")
    sheet_keys = os.path.join(out, f"{pid}_report_sheet_keys.csv")
    with open(sheet, encoding="utf-8") as f:
        h = f.read()
    for name, old, new, must in (("sheet_clean", None, None, "RESULT: PASS"),
                                 ("sheet_typed_number", "The overall share of long waits was",
                                  "The overall share of long waits, 17.2 in all, was", "NUMBER '17.2'"),
                                 ("sheet_contextual_AUC", "coAUC* ", "contextual AUC* ", "'contextual AUC'"),
                                 ("sheet_unrendered_key", "The overall share of long waits was",           # v1.6.0, C34
                                  "The overall share of long waits {fv.prevalence|1%} was", "UNRENDERED text in braces"),
                                 ("sheet_doubled_full_stop", "The overall share of long waits was",       # v1.6.0, C35
                                  "The overall share of long waits of the indicator.. was", "STYLE doubled full stop")):
        hp = os.path.join(out, f"planted_{name}.html")
        with open(hp, "w", encoding="utf-8") as f:
            f.write(h if old is None else h.replace(old, new, 1))
        fails, lines = C.check_sheet(R, spec, [hp], sheet_keys)
        outp = "\n".join(lines)
        want = 0 if old is None else 1
        results.append((name, (1 if fails else 0) == want and must in outp, f"failures {fails}, '{must}' "
                        f"{'found' if must in outp else 'NOT found'}", outp))

    # v1.6.0, task item 1.3 (C35): the data report, which quotes the texts of outside_grid and of the breaks
    with open(os.path.join(out, f"{pid}_data_report.md"), encoding="utf-8") as f:
        dr = f.read()
    for name, text, want, must in (("data_report_clean", dr, 0, "doubled full stops: 0 findings"),
                                   ("data_report_doubled_full_stop", dr.replace("\n\n", "\n\nThe indicator..\n\n", 1), 1,
                                    "STYLE doubled full stop")):
        fails, lines = C.doubled_stops(text)
        outp = "\n".join(lines)
        results.append((name, (1 if fails else 0) == want and must in outp and (want == 0 or text != dr),
                        f"failures {fails}, '{must}' {'found' if must in outp else 'NOT found'}", outp))

    # PE9: the layout of the text of the sheet (Johan's review of f447220): a stratum that cannot wrap, longer than its
    # column, in Question 1 of the first outcome; the clean sheet is the control
    long_ = ("<span style='white-space:nowrap'>(women aged 60 and over with basic education, planted without a "
             "break)</span> <span class='st'>")
    for name, old, new, must in (("sheet_layout_clean", None, None, " 0 outside"),
                                 ("sheet_text_outside_column", "<span class='st'>", long_, "TEXT OUTSIDE page 2 td")):
        hp = os.path.join(out, f"planted_{name}.html")
        with open(hp, "w", encoding="utf-8") as f:
            f.write(h if old is None else h.replace(old, new, 1))
        fails, lines = C.check_sheet_layout([hp])
        outp = "\n".join(lines)
        want = 0 if old is None else 1
        results.append((name, (1 if fails else 0) == want and must in outp, f"failures {fails}, '{must}' "
                        f"{'found' if must in outp else 'NOT found'}", outp))

    # the figures: a value drawn that differs from the locked file
    with open(fig_keys, encoding="utf-8") as f:
        frows = list(csv.DictReader(f))
    small_sent = "Strata with fewer than 30 contacts are left out of Figure 3a,"
    for name, change, must in (("figures_clean", None, "RESULT: PASS"),
                               ("figure_value_changed", "value", "FIGURE fig3a_fv"),
                               ("figure_label_changed", "label", "FIGURE fig2_fv"),
                               ("small_stratum_against_rule", "small_rule", "SMALL STRATUM fig3b_tr"),
                               ("small_stratum_unrecorded", "small_drop", "SMALL STRATA figS2_tr: 1 not recorded"),
                               ("small_sentence_untrue", "sentence", "does not hold the sentence written from the rule")):
        rows = [dict(r) for r in frows]
        text = base
        if change == "value":
            j = next(j for j, r in enumerate(rows) if r["figure"] == "fig3a_fv" and r["spec"] == "value" and r["key"].endswith(".p"))
            rows[j]["written"] = repr(float(rows[j]["written"]) + 0.001)
        elif change == "label":
            j = next(j for j, r in enumerate(rows) if r["figure"] == "fig2_fv" and r["spec"] == "+1")
            rows[j]["written"] = "+9.9"
        elif change == "small_rule":
            j = next(j for j, r in enumerate(rows) if r["figure"] == "fig3b_tr" and r["spec"] == "small")
            rows[j]["written"] = "drawn"
        elif change == "small_drop":
            j = next(j for j, r in enumerate(rows) if r["figure"] == "figS2_tr" and r["spec"] == "small")
            del rows[j]
        elif change == "sentence":
            assert small_sent in text
            text = text.replace(small_sent, "Strata with fewer than 30 contacts are left out of the figures,", 1)
        kp = os.path.join(out, f"planted_{name}.csv")
        with open(kp, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["figure", "key", "spec", "written"])
            w.writeheader()
            w.writerows(rows)
        fails, lines = C.check_figures(R, kp, spec, text)
        outp = "\n".join(lines)
        want = 0 if change is None else 1
        results.append((name, (1 if fails else 0) == want and must in outp, f"failures {fails}, '{must}' "
                        f"{'found' if must in outp else 'NOT found'}", outp))

    # a key outside the catalogue is refused when the results are locked (hub/build_results.py)
    results.append(("key_outside_catalogue", catalogue.check(["fv.N", "fv.typo_key"]) == ["fv.typo_key"],
                    "catalogue.check() returns the unknown key", ""))

    results += toolkit_errors(out)
    results += benchmark_errors(out)
    results += wording_errors(R, spec, base, keys, h)
    results += one_grouping_errors(out)                                                      # v1.5.0, D5 (C32)

    # the kind of each check (Johan's review of part 7c, item 4): a planted error that must fail, the swapped numbers
    # that must give the CONTEXT warning, or a clean control that must pass
    CONTROLS = {"clean", "working_appendix_ignored", "references_ignored", "sheet_clean", "figures_clean",
                "spec_unchanged_after_lock", "manifest_matches", "engine_commit_pinned", "benchmark_text_clean",
                "benchmark_sheet_clean", "wording_clean_report", "wording_clean_sheet", "sheet_layout_clean",
                "one_grouping_clean_areas", "one_grouping_clean_strata", "ellipsis_et_al_clean", "data_report_clean"}
    WARNINGS = {"swapped_numbers"}
    kind = lambda n: "control" if n in CONTROLS else "warning" if n in WARNINGS else "error"
    nfail = 0
    for name, ok, detail, outp in results:
        print(f"{'PASS' if ok else 'FAIL'} [{kind(name)}] {name}: {detail}")
        if not ok:
            print(outp)
        nfail += not ok
    cnt = {x: sum(kind(n) == x for n, *_ in results) for x in ("error", "warning", "control")}
    ok_k = {x: sum(kind(n) == x and ok for n, ok, *_ in results) for x in cnt}
    print(f"planted_errors: {len(results)} checks: {ok_k['error']} of {cnt['error']} planted errors caught, "
          f"{ok_k['warning']} of {cnt['warning']} swapped numbers warned (CONTEXT), {ok_k['control']} of {cnt['control']} "
          f"clean controls passed; {len(results) - nfail} of {len(results)} checks passed (output in {out})")
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
