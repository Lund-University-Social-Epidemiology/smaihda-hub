"""
The report sheet in Swedish (v1.1.0, item 6 of the task of 2026-11-23; the design, the grammar rules and the number format
approved by Johan at STOP A, 2026-11-23).

1. Runs: the golden VT case (at level standard, which leaves the sheet unchanged), the golden Malmö case and the long table
   of the second structure, each with its Swedish words (tests/swedish/sv_words.py) and report_language sv, run end to end
   with the PDF (run_analysis.run): every check passes, the Swedish sheet among them (hub/check_report.check_sheet(lang
   sv): every number in its Swedish form against the locked file, the words of the strata, the bands and the areas, no
   decimal point, the closed vocabulary) and the layout of both sheets (every label and every word of the text inside its
   column, P2); the package holds the Swedish sheet as <ID>_report_sheet and the English one beside it as
   <ID>_report_sheet_en, each with its keys file.
2. The Swedish and the English sheet of the same locked file carry the same numbers, as a multiset (the Swedish forms read
   as the English ones; version numbers, ISO dates and the name of the licence aside), and the English sheet of a Swedish spec equals that of the
   same spec without its Swedish words, byte for byte.
3. Grammar (hub/check_report.check_wording_sv(), C22): the Swedish sheet of each run, rendered with its own words and with
   the four Swedish word sets of tests/swedish/sv_words.py (ett nouns and plurals equal to the singular: län, besök,
   kvartal; en nouns: kommun, patient; words of more than one word and a person: europeiskt land, inskriven patient,
   arbetslös person; an event: lång väntetid, vårdkontakt), and with every count of the locked results set to 1, has no
   gendered determiner before a word of the spec, no definite ending on it, no gendered adjective after it, no
   preposition before the words of a stratum, no hyphen joining a word of more than one word and no count of one before a
   plural; every such sheet passes check_sheet(lang sv) and the check of its layout.
4. Planted errors, each with a clean control: an English word left on the Swedish sheet ("Overall share" in the legend of
   the VT sheet) is found by the closed vocabulary; a decimal point in Swedish text (16.5 %) is found; a Swedish word that
   assumes the gender of a word of the spec ("i en region" in Question 2 of the VT sheet, which would read "i en län"
   with an ett noun) is found, and so is a definite ending ("med området som enda kontext" on the Malmö sheet).
5. Refusals: a spec with report_language sv without the Swedish words of the area is refused, naming area.sv.label and
   area.sv.plural with the question.
6. v1.2.0 (task of 2026-11-24, items 4 and 5; Johan, review of STOP A): two more runs, synthetic exports of the statistical
   database (tests/synthetic/make_sdb.py) with their Swedish words and units outside the stratum grid declared: the
   monthly export analysed for four of its six months, and its annual twin (one period). The Swedish sentence of the data
   line on them ("<n> kontakter (<x> %) i <k> kombinationer av region och månad hörde inte till något stratum och
   analyserades inte", with one period "i <k> regioner") passes the grammar with every word set and every count 1, and the
   closed vocabulary. On every run the Swedish sheet names the periods of the analysis (check_period_range(), lang sv,
   clean control); planted errors on the monthly sheet: the range of the source ("januari 2025 till juni 2025") and its
   count ("6 månader sammanslagna") are found.
7. v1.4.0 (F2 of the review of v1.3.0): a sixth run, the monthly export with the fields of S1, S2, Q3 and Q4 of v1.3.0 and
   their Swedish words (make_sdb.record_fields(sv=True)), through the grammar with every word set and every count 1, and the
   closed vocabulary; its package is named as a rerun, <ID>_r2_package.zip.
8. v1.4.0 (W1): Question 2 of the Swedish VT sheet reads "störst för <stratum>", and, with the words of its top stratum
   replaced by "med hög inkomst", "störst i stratumet (med hög inkomst)", which passes check_wording_sv(); the planted
   "störst för med hög inkomst" is found.
9. v1.5.0 (task item c; D5): two more runs, the designs with one grouping (tests/synthetic/make_one.py) with their Swedish
   words, end to end with the PDF: the Swedish sheet of one grouping (the phrases one_* of hub/sv.py, "Ej tillämplig:
   källan redovisar inte strata uppdelade på områden." for Questions 2 and 4) passes the closed vocabulary, the grammar
   with every word set and every count 1, and the layout.
10. v1.6.0 (task item 2.1; D5): the benchmark met by no group on the Swedish sheet, in two_level and in design areas,
   reads "uppnåddes totalt men inte i någon av <N> <områden>" and "uppnåddes inte totalt och inte i någon av <N>
   <områden>", with no zero, and passes check_wording_sv(). v1.6.0 (task item 2.3; D6): the data line of the Swedish sheet
   of design areas reads "uttag den" and, with source.pdf_table set, "hämtad den", each word inside the closed vocabulary.
Run: python tests/swedish/test_swedish.py [--out <folder>]
"""
import argparse
import collections
import copy
import csv
import html
import json
import os
import re
import sys
import tempfile
import zipfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import run_analysis  # noqa: E402
import sv_words  # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "tests", "synthetic"))
import make_sdb  # noqa: E402
from hub import check_report as C, keys as K, report_sheet as RS, spec as specmod, sv as svmod  # noqa: E402

CASES = [("golden VT", os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml")),
         ("golden Malmö", os.path.join(ROOT, "tests", "golden", "malmo", "spec.yaml")),
         ("second_long", os.path.join(ROOT, "tests", "synthetic", "second_long.yaml")),
         ("statistical database, months 2 to 5 of 6", None),                               # v1.2.0, made by sdb_spec()
         ("statistical database, one year", None),
         ("statistical database, months 2 to 5, with the record fields", None)]                       # v1.4.0, F2
SDB_OUT = {("Region B", "2025-02"): {"sex": {"0–17": (5, 1), "18–64": (7, 2)}},
           ("Region C", "2025-04"): {"age": {"Kvinnor": (3, 1)}}}


def sdb_spec(name, d):
    """v1.2.0: a synthetic export of the statistical database with its Swedish words and units outside the stratum grid
    declared; the spec is the draft of stage 1, which gives the declared totals."""
    os.makedirs(d, exist_ok=True)
    yearly = name.endswith("one year")
    x = make_sdb.write_export(os.path.join(d, "export.xlsx"), monthly=not yearly, outside=SDB_OUT)
    if yearly:
        prof, periods = "socialstyrelsen_sdb_year", ["2025"]
    else:
        with open(os.path.join(ROOT, "profiles", "socialstyrelsen_sdb.yaml"), encoding="utf-8") as f:
            p = yaml.safe_load(f)
        p["profile"] = "sdb_month"
        p["layout"].pop("index_columns", None)                   # v1.3.0: the profile leaves it out itself
        with open(os.path.join(d, "sdb_month_profile.yaml"), "w", encoding="utf-8") as f:
            yaml.safe_dump(p, f, sort_keys=False, allow_unicode=True)
        prof, periods = "sdb_month_profile.yaml", make_sdb.MONTHS[1:5]
    og = {"meaning": "Contacts whose sex or age group falls outside the published categories.",
          "source": "Units planted by the tests"}
    record = name.endswith("record fields")                                                  # v1.4.0, F2
    sp = make_sdb.spec(x, periods, prof, sid=f"SYN-20261124-sdb-{'year' if yearly else 'record' if record else 'month'}-sv",
                       outside_grid=og, sv=True)
    if record:
        sp = make_sdb.record_fields(sp, sv=True)
    path = make_sdb.write_spec(sp, os.path.join(d, "spec_sv.yaml"))
    _, res, files = run_analysis.stage1(path, os.path.join(d, "stage1"))
    with open(files["spec_draft"], encoding="utf-8") as f:
        draft = yaml.safe_load(f)
    return make_sdb.write_spec(draft, path)
VERSION = re.compile(r"\bv?\d+\.\d+\.\d+\b|\b20\d\d-\d\d(?:-\d\d)?\b")


def sv_spec(name, path, d):
    """The spec of a case with its Swedish words, written to d with absolute paths to its data."""
    with open(path, encoding="utf-8") as f:
        sp = yaml.safe_load(f)
    for x in sp["source"]["files"]:
        x["path"] = os.path.normpath(os.path.join(os.path.dirname(path), x["path"]))
    if name == "golden VT":
        sp["level"] = "standard"
        sp["id"] = "SDB-20260917-vt-sv"
    sp = sv_words.add_sv(sp, name)
    os.makedirs(d, exist_ok=True)
    out = os.path.join(d, "spec_sv.yaml")
    with open(out, "w", encoding="utf-8") as f:
        yaml.safe_dump(sp, f, sort_keys=False, allow_unicode=True)
    return out


def visible(h, keep_nbsp=True):
    t = re.sub(r"<style.*?</style>|<title>.*?</title>", " ", h, flags=re.S)
    t = re.sub(r"<sup>[a-h]</sup>", " ", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"[^\S ]+" if keep_nbsp else r"\s+", " ", t)


def numbers(text, lang):
    """The numbers of a text as a multiset of English forms without separators."""
    t = VERSION.sub(" ", text)
    if lang == "sv":
        return collections.Counter(C.sv_canon(m.group(0)).lstrip("+") for m in C.TOKEN_SV.finditer(t))
    return collections.Counter(m.group(0).replace("−", "-").replace(",", "").rstrip(".").lstrip("+") for m in C.TOKEN.finditer(t))


def keys_file(sh, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["key", "written_as", "unit", "source"])
        for k in sorted(sh.USED):
            w.writerow([k, " | ".join(sorted(sh.USED[k])), "", ""])
    return path


def counts_one(res_json):
    r = copy.deepcopy(res_json)
    for v in r["scalars"].values():
        if v.get("unit") == "count":
            v["value"] = 1
    return r


def check_html(R, sp, h, d, stem):
    """check_sheet(lang sv) of an HTML text with the keys of its Sheet; returns (failures, lines)."""
    hp = os.path.join(d, stem + ".html")
    with open(hp, "w", encoding="utf-8") as f:
        f.write(h)
    return hp


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="swedish_")
    os.makedirs(out, exist_ok=True)
    res = []
    chk = lambda name, ok, d="": res.append((name, bool(ok), d))
    runs = {}
    sys.path.insert(0, os.path.join(ROOT, "tests", "synthetic"))
    import make_one  # noqa: E402
    one = make_one.write(os.path.join(out, "one_grouping"), ["one_areas", "one_strata"])            # v1.5.0, D5
    # 1. the runs
    for name, path in CASES + [("design areas", one["one_areas"]), ("design strata", one["one_strata"])]:
        d = os.path.join(out, re.sub(r"\W+", "_", name))
        sp_path = sdb_spec(name, os.path.join(d, "spec")) if path is None else sv_spec(name, path, os.path.join(d, "spec"))
        o = os.path.join(d, "run")
        try:
            run_analysis.run(sp_path, o, pdf=True, package=True, skip_manifest=True)
        except Exception as e:                                       # noqa: BLE001
            chk(f"{name}: the run with the Swedish sheet passes every check", False, f"{type(e).__name__}: {str(e)[:400]}")
            continue
        sp = specmod.load(sp_path)
        pid = sp["id"]
        with open(os.path.join(o, f"{pid}_results_locked.json"), encoding="utf-8") as f:
            rj = json.load(f)
        runs[name] = (sp_path, sp, o, rj)
        with open(os.path.join(o, f"{pid}_checks.txt"), encoding="utf-8") as f:
            checks = f.read()
        sv_part = checks.split("## Swedish sheet")[-1].split("## English sheet")[0]
        chk(f"{name}: the run passes every check; the Swedish sheet: "
            + "; ".join(x.strip() for x in sv_part.splitlines() if x.strip().startswith(("1. keys", "3. strict", "8a.", "8b.", "7. layout"))),
            "## Swedish sheet" in checks and "## English sheet" in checks and "RESULT: PASS" in checks)
        z = zipfile.ZipFile(os.path.join(o, specmod.package_stem(sp) + ".zip")).namelist()
        want = [f"{pid}_report_sheet.pdf", f"{pid}_report_sheet_en.pdf", f"{pid}_report_sheet_keys.csv",
                f"{pid}_report_sheet_en_keys.csv", f"{pid}_report_sheet.html", f"{pid}_report_sheet_en.html"]
        miss = [w for w in want if not any(n.endswith("/" + w) for n in z)]
        chk(f"{name}: the package holds the Swedish sheet as the report sheet and the English one beside it, each with "
            f"its keys file", not miss, str(miss))
        with open(os.path.join(o, f"{pid}_report_sheet.html"), encoding="utf-8") as f:
            hsv = f.read()
        with open(os.path.join(o, f"{pid}_report_sheet_en.html"), encoding="utf-8") as f:
            hen = f.read()
        chk(f"{name}: the Swedish sheet is marked lang sv and the English one lang en",
            "<html lang='sv'>" in hsv and "<html lang='en'>" in hen)
        # 2. the same numbers
        lic = str(sp["source"]["licence"])                       # a name with a version (CC0 1.0), not a number
        nsv = numbers(visible(hsv).replace(lic, " "), "sv")
        nen = numbers(visible(hen, False).replace(lic, " "), "en")
        diff = (nsv - nen) + (nen - nsv)
        chk(f"{name}: the Swedish and the English sheet carry the same {sum(nsv.values())} numbers (multiset)",
            not diff and sum(nsv.values()) > (20 if specmod.one_grouping(sp) else 50), str(dict(list(diff.items())[:8])))
        en_spec = copy.deepcopy(sp)
        en_spec["report_language"] = "en"
        R = K.Results(rj, sp)
        SC = RS.sheet_class("en", sp)                                                      # v1.5.0: by design
        same = all(SC(R, sp, sp["outcomes"][i:i + 3]).document() == SC(K.Results(rj, en_spec), en_spec,
                   en_spec["outcomes"][i:i + 3]).document() for i in range(0, len(sp["outcomes"]), 3))
        chk(f"{name}: the English sheet of the Swedish spec equals that of the spec without its Swedish words", same)
        # 6. v1.2.0, item 5: the Swedish sheet names the periods of the analysis (C20, check_period_range, lang sv)
        tsv = visible(hsv, False)
        npr, lpr = C.check_period_range(R, sp, [("Swedish sheet", tsv, "sv")])
        chk(f"{name}: the Swedish sheet names the periods of the analysis (clean control)", npr == 0, "; ".join(lpr))
        if name == "statistical database, months 2 to 5 of 6":
            a_, b_ = R.render("periods.analysis_first", "period", "sv")[0], R.render("periods.analysis_last", "period", "sv")[0]
            sf, sl = R.render("periods.first", "period", "sv")[0], R.render("periods.last", "period", "sv")[0]
            na, ns = R.S["periods.analysis_n"]["value"], R.S["periods.n"]["value"]
            for what, old, new in (("range", f"{a_} till {b_}", f"{sf} till {sl}"),
                                   ("count", f"{na} månader sammanslagna", f"{ns} månader sammanslagna")):
                n1, l1 = C.check_period_range(R, sp, [("Swedish sheet", tsv.replace(old, new, 1), "sv")])
                chk(f"PERIOD RANGE planted error: the {what} of the source on the Swedish sheet ('{new}') is found; the "
                    f"clean sheet holds '{old}'", old in tsv and n1 >= 1, "; ".join(l1[:3]))
            og_sv = re.search(r"\d+ kontakter \([\d,]+ %\) i \d+ kombinationer av region och månad hörde inte till något "
                              r"stratum och analyserades inte\.", tsv)
            chk(f"{name}: the Swedish sheet states the units outside the stratum grid", og_sv, tsv[tsv.find("Data:"):][:300])
        if name.endswith("one year"):
            chk(f"{name}: with one period the Swedish sheet names the regions, not a combination of region and period",
                re.search(r"\d+ kontakter \([\d,]+ %\) i \d+ regioner hörde inte till något stratum", tsv)
                and "kombination av region och år" not in tsv and "kombinationer av region och år" not in tsv,
                tsv[tsv.find("Data:"):][:300])

    # 3. grammar: own words, the word sets, every count 1
    sheets, n_texts, n_find = [], 0, 0
    for name, (sp_path, sp, o, rj) in runs.items():
        sets = [("own words", sp)] + [(k, sv_words.with_sv_words(sp, w)) for k, w in sv_words.SETS.items()]
        variants = [(wn, s2, rj) for wn, s2 in sets] + [("every count 1", sp, counts_one(rj)),
                                                         ("PERSON, every count 1", sets[3][1], counts_one(rj))]
        for wn, s2, rr in variants:
            R = K.Results(rr, s2)
            strata = list(K.stratum_texts(s2, "sv")[1].values())
            bad = []
            for i in range(0, len(s2["outcomes"]), 3):
                sh = RS.sheet_class("sv", s2)(R, s2, s2["outcomes"][i:i + 3])
                h = sh.document()
                stem = re.sub(r"\W+", "_", f"{name}__{wn}_{i // 3 + 1}")
                hp = os.path.join(out, "sheets", stem + ".html")
                os.makedirs(os.path.dirname(hp), exist_ok=True)
                with open(hp, "w", encoding="utf-8") as f:
                    f.write(h)
                sheets.append(hp)
                # v1.4.0, F2: every text of the spec that the sheet quotes (spec.quoted_spans(), as the matrix test
                # does), not only those of the report, since the user writes them (the event of a break, a reason)
                nf, lines = C.check_wording_sv(s2, visible(re.sub(r"<svg.*?</svg>", " ", h, flags=re.S), False), strata,
                                               set_aside=[s2["report"].get("sv", {}).get(k, "") for k in
                                                          ("title", "case_definition", "data_note")]
                                               + specmod.quoted_spans(s2))
                n_texts += 1
                n_find += nf
                if nf:
                    bad.append("; ".join(lines[1:4]))
                if "every count 1" not in wn:                             # the counts of one are not the locked file
                    fs, ls = C.check_sheet(R, s2, [hp], keys_file(sh, hp[:-5] + "_keys.csv"), lang="sv")
                    if fs:
                        bad.append("; ".join(x.strip() for x in ls if x.startswith("   "))[:300])
            chk(f"{name}, Swedish words of {wn}: the grammar of the Swedish sheet"
                + ("" if "every count 1" in wn else " and check_sheet(lang sv)"), not bad, " | ".join(bad)[:500])
    nfl, lay = C.check_sheet_layout(sheets)
    nlines = sum(int(m.group(1)) for x in lay for m in [re.search(r"labels and (\d+) lines of text", x)] if m)
    chk(f"layout: {len(sheets)} Swedish sheets ({len(runs)} runs x 7 word sets), every label and every word of the text inside its "
        f"column and the page ({nlines} lines of text)", nfl == 0 and len(lay) == len(sheets),
        "; ".join(x.strip() for x in lay if not x.endswith(" 0 outside"))[:600])

    # W1 (v1.4.0): Question 2 names its stratum after "störst för", and, where the words of the stratum begin with a
    # preposition, "i stratumet (...)": the guard rendered on the VT sheet with the words of its top stratum replaced,
    # and the planted "störst för med hög inkomst" found by check_wording_sv()
    if "golden VT" in runs:
        sp_path, sp, o, rj = runs["golden VT"]
        R = K.Results(rj, sp)
        al = sp["outcomes"][0]["alias"]
        sh = RS.SheetSV(R, sp, sp["outcomes"][:3])
        sid = int(R.S[al + ".d.gamma_msq_top_sd"]["value"])
        q_plain = re.sub(r"<[^>]+>", "", sh.q2(al))
        sh.words[sid] = "med hög inkomst"
        q_prep = re.sub(r"<[^>]+>", "", sh.q2(al))
        g_ok = C.check_wording_sv(sp, q_prep, ["med hög inkomst"])[0]
        g_bad = C.check_wording_sv(sp, q_prep.replace("störst i stratumet (med hög inkomst).", "störst för med hög inkomst."),
                                   ["med hög inkomst"])[0]
        chk("W1: Question 2 of the Swedish sheet reads 'störst för <stratum>', and 'störst i stratumet (<stratum>)' where "
            "the words begin with a preposition, which passes check_wording_sv(); the planted 'störst för med hög inkomst' "
            "is found", "Avvikelserna var störst för " in q_plain and q_prep.endswith("störst i stratumet (med hög inkomst).")
            and g_ok == 0 and g_bad >= 1, f"{q_plain[-60:]} / {q_prep[-60:]} / {g_ok} {g_bad}")

    # v1.6.0 (task item 2.1; D5): the benchmark met by no group, in two_level (second_long) and in design areas
    for name, key in (("second_long", "areas_crude_met"), ("design areas", "strata_met")):
        if name not in runs:
            continue
        sp_path, sp, o, rj = runs[name]
        al = next((x["alias"] for x in sp["outcomes"] if x.get("benchmark")), None)
        if al is None:
            chk(f"2.1 ({name}): the spec has a benchmark", False, "none")
            continue
        got, bad = [], []
        for met, want in ((1, "uppnåddes totalt men inte i någon av"), (0, "uppnåddes inte totalt och inte i någon av")):
            rj2 = copy.deepcopy(rj)
            rj2["scalars"][f"{al}.bm.{key}"]["value"] = 0
            rj2["scalars"][f"{al}.bm.met"]["value"] = met
            R = K.Results(rj2, sp)
            t = RS.sheet_class("sv", sp)(R, sp, sp["outcomes"][:3]).q1_benchmark(al)
            got.append(t)
            nf, ln = C.check_wording_sv(sp, t)
            if want not in t or re.search(r"(?<![\d,])0(?![\d,])", t) or nf:     # a count 0, not the decimal of 20,0
                bad.append(f"{t!r} {ln[1:2]}")
        chk(f"2.1 ({name}): the Swedish sheet writes the benchmark met by no group as 'uppnåddes totalt men inte i någon av' "
            f"and 'uppnåddes inte totalt och inte i någon av', with no zero and no finding of check_wording_sv() (D5)",
            not bad, "; ".join(bad)[:300])

    # v1.6.0 (task item 2.3; D6): no Swedish run of this test reads a published PDF, so the data line of the Swedish sheet
    # of design areas is written again with source.pdf_table set: "hämtad den", inside the closed vocabulary
    if "design areas" in runs:
        sp_path, sp, o, rj = runs["design areas"]
        R = K.Results(rj, sp)
        lines = {}
        for pdf in (False, True):
            sp2 = copy.deepcopy(sp)
            if pdf:
                sp2["source"]["pdf_table"] = {"pdf": "input/table.pdf"}
            t = html.unescape(re.sub(r"<[^>]+>", " ", RS.sheet_class("sv", sp2)(R, sp2, sp2["outcomes"][:3]).page2()))
            m = re.search(r"Data: [^\n]*?, (?:uttag|hämtad) den ", t)
            lines[pdf] = (m.group(0) if m else "", sorted({w for w in svmod.words_of_text(m.group(0) if m else "")
                                                         if w.lower() not in svmod.vocabulary(sp2)}))
        chk("2.3 (design areas): the data line of the Swedish sheet reads 'uttag den' for an export and 'hämtad den' for a "
            "table read from a published PDF, each word inside the closed vocabulary (D6)",
            lines[False][0].endswith(", uttag den ") and lines[True][0].endswith(", hämtad den ")
            and not lines[False][1] and not lines[True][1], str(lines)[:300])

    # 4. planted errors
    if "golden VT" in runs:
        sp_path, sp, o, rj = runs["golden VT"]
        pid = sp["id"]
        R = K.Results(rj, sp)
        kp = os.path.join(o, f"{pid}_report_sheet_keys.csv")
        with open(os.path.join(o, f"{pid}_report_sheet.html"), encoding="utf-8") as f:
            h = f.read()
        pdir = os.path.join(out, "planted")
        os.makedirs(pdir, exist_ok=True)

        def sheet_fails(text, stem):
            hp = os.path.join(pdir, stem + ".html")
            with open(hp, "w", encoding="utf-8") as f:
                f.write(text)
            return C.check_sheet(R, sp, [hp], kp, lang="sv")
        n0, l0 = sheet_fails(h, "clean")
        chk("planted, clean control: the Swedish VT sheet passes check_sheet(lang sv)", n0 == 0, "; ".join(l0[-3:]))
        n1, l1 = sheet_fails(h.replace("<span>Total andel</span>", "<span>Overall share</span>", 1), "english")
        chk("PLANTED: an English word left on the Swedish sheet ('Overall share' in the legend) is found by the closed "
            "vocabulary", "<span>Total andel</span>" in h and n1 >= 1 and any("'Overall'" in x for x in l1), "; ".join(l1[-4:]))
        x = K.num(R.S["fv.prevalence"]["value"], 1, lang="sv")
        n2, l2 = sheet_fails(h.replace(f"var {x} %", f"var {x.replace(',', '.')} %", 1), "decimal")
        chk(f"PLANTED: a decimal point in Swedish text ('var {x.replace(',', '.')} %') is found",
            f"var {x} %" in h and any("DECIMAL POINT" in y for y in l2), "; ".join(l2[-4:]))
        strata = list(K.stratum_texts(sp, "sv")[1].values())
        t0 = visible(re.sub(r"<svg.*?</svg>", " ", h, flags=re.S), False)
        aside = [sp["report"]["sv"][k] for k in ("title", "case_definition", "data_note")]
        g0, gl0 = C.check_wording_sv(sp, t0, strata, aside)
        g1, gl1 = C.check_wording_sv(sp, t0.replace("detsamma i varje region", "detsamma i en region", 1), strata, aside)
        chk("planted, clean control: the Swedish VT sheet passes check_wording_sv()", g0 == 0, "; ".join(gl0[:3]))
        chk("PLANTED: 'i en region', a word that assumes the gender of the area (it would read 'i en län'), is found",
            "detsamma i varje region" in t0 and g1 >= 1 and any(y.strip().startswith("ARTICLE") for y in gl1), "; ".join(gl1[:3]))
    if "golden Malmö" in runs:
        sp_path, sp, o, rj = runs["golden Malmö"]
        with open(os.path.join(o, f"{sp['id']}_report_sheet.html"), encoding="utf-8") as f:
            t0 = visible(re.sub(r"<svg.*?</svg>", " ", f.read(), flags=re.S), False)
        strata = list(K.stratum_texts(sp, "sv")[1].values())
        aside = [sp["report"]["sv"]["title"]]
        g1, gl1 = C.check_wording_sv(sp, t0.replace("med områden som enda kontext", "med området som enda kontext", 1),
                                     strata, aside)
        chk("PLANTED: 'med området som enda kontext', a definite ending on the area (ett noun område), is found",
            "med områden som enda kontext" in t0 and any(y.strip().startswith("DEFINITE") for y in gl1), "; ".join(gl1[:3]))

    # 5. refusals
    if runs:
        sp_path = next(iter(runs.values()))[0]
        with open(sp_path, encoding="utf-8") as f:
            s = yaml.safe_load(f)
        s["area"].pop("sv")
        p = os.path.join(out, "refused_spec.yaml")
        with open(p, "w", encoding="utf-8") as f:
            yaml.safe_dump(s, f, sort_keys=False, allow_unicode=True)
        try:
            specmod.load(p)
            chk("refusal: report_language sv without the Swedish words of the area is refused", False, "loaded")
        except specmod.SpecError as e:
            chk("refusal: report_language sv without the Swedish words of the area is refused, naming area.sv.label and "
                "area.sv.plural with the question", "area.sv.label, area.sv.plural" in str(e) and "Question for the user" in str(e),
                str(e)[:200])
    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + d if d and not ok else ''}")
    print(f"swedish/test_swedish: {n_ok} of {len(res)} checks passed ({len(runs)} runs, {n_texts} Swedish sheets, "
          f"{n_find} findings of the grammar; output in {out})")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
