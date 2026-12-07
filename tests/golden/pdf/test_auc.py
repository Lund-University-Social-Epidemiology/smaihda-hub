"""
Golden test of the designs with one grouping on tables of published articles (v1.5.0, task item e; D10 of the plan).

Each of the four analyses of tests/golden/pdf/specs/ is laid out in a work folder (the PDF in input/, and the CSV and
record of the extraction of hub/pdf_table.py with the approved table profile of profiles/tables/, read by name from
v1.6.0), and run in full: stage 1, the checksums of its draft, and
the run at level standard (run_analysis.run, every check of the run). Then:
  - the coAUC of the grouping, rounded to three decimals, equals the AUC that the article prints for the model with that
    grouping alone, read from the table's own line in the text layer, so that no reference is typed (Round 2,
    adjustment 4): BMJ Tables 2 and 3, the row "AUC", first column; BMC Tables 5 and 6, the line "Area under the ROC
    curve (AUC) = ..." under the table (BMC Table 5 in the left column of its page, the crop of its table profile);
  - v1.6.0 (4.4): the run of BMJ Table 2 builds its package, which holds the PDF, the approved table profile named by its
    name and the record of the extraction;
  - planted: the reference taken from the column of the full model (BMJ, the second column of the row "AUC") is refused
    by the same comparison;
  - Questions 2 and 4 read "Not applicable: the source does not report the strata by area." in the full report and in
    the report sheet, with no value in its place (hub/check_report.py check_one_grouping(), C32);
  - no keys file of the run (the full report, the report sheet, the figures) holds a key of Questions 2 and 4 or of the
    level held at one value (hub/catalogue.py, the column Designs of KEYS.md);
  - hub/measure_sheet.py finds no text block of the report sheet beyond its column, with 21, 24 and 36 groups;
  - the BMJ tables are analysed as no use of statins, the complement of the printed count (D15), and the BMC tables as
    published;
  - v1.6.0 (task item 1.1): BMJ Table 2 run again with its period written with an en dash (2011–2013): every check of
    the run passes, Table A of the full report gives the period with its count (no key left in braces, C34), and the
    coAUC equals that of the run with the period cross-section;
  - v1.6.0 (task item 2.3; D6): the full report, the report sheet and the data report of each run date the source
    "downloaded", and none writes "extracted" or "extract of".
Run: python tests/golden/pdf/test_auc.py [--out <folder>]
"""
import argparse
import csv
import os
import re
import shutil
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
import run_analysis  # noqa: E402
from hub import catalogue, check_report as C, measure_sheet, pdf_table as PT, spec as specmod  # noqa: E402

CASES = ["bmj_table2", "bmj_table3", "bmc_table5", "bmc_table6"]
BMJ_AUC = re.compile(r"^\s*AUC\s+(\d\.\d{3})\s+(\d\.\d{3})\s*$")
BMC_AUC = re.compile(r"Area under the ROC curve \(AUC\) = (\d\.\d{3})")
res = []


def chk(name, ok, detail=""):
    res.append((name, bool(ok), detail))


def layout(name, work):
    os.makedirs(os.path.join(work, "input"), exist_ok=True)
    s = yaml.safe_load(open(os.path.join(HERE, "specs", name + ".yaml"), encoding="utf-8"))
    pdf = os.path.join(work, "input", os.path.basename(s["source"]["pdf_table"]["pdf"]))
    shutil.copy2(os.path.join(HERE, "input", os.path.basename(pdf)), pdf)
    PT.extract(pdf, name, work, stem=name)              # v1.6.0 (4.4): the approved profile of profiles/tables/, by name
    sp = os.path.join(work, "spec.yaml")
    shutil.copy2(os.path.join(HERE, "specs", name + ".yaml"), sp)
    return sp, pdf


def references(name, pdf):
    """The printed AUC of the model with the grouping alone, and for BMJ that of the full model, from the table's own line."""
    prof = PT.load_profile(name)
    lines = PT.normalise(PT.page_text(pdf, prof["page"], prof.get("crop")))[0]
    if name.startswith("bmj"):
        hits = [BMJ_AUC.match(x) for x in lines]
        hits = [m for m in hits if m]
        return (hits[0].group(1), hits[0].group(2)) if len(hits) == 1 else (None, None)
    hits = [m for m in (BMC_AUC.search(x) for x in lines) if m]
    return (hits[0].group(1), None) if len(hits) == 1 else (None, None)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="pdf_auc_")
    os.makedirs(out, exist_ok=True)
    aucs = {}
    for name in CASES + ["bmj_table2_endash"]:
        endash = name.endswith("_endash")
        name = name.replace("_endash", "")
        work = os.path.join(out, name + ("_endash" if endash else ""))
        shutil.rmtree(work, ignore_errors=True)
        sp, pdf = layout(name, work)
        if endash:                                                   # v1.6.0, task item 1.1: the period with an en dash
            s = yaml.safe_load(open(sp, encoding="utf-8"))
            s["period"]["periods"] = ["2011–2013"]
            with open(sp, "w", encoding="utf-8") as f:
                yaml.safe_dump(s, f, sort_keys=False, allow_unicode=True)
            name = name + " (period 2011–2013)"
        spec0 = specmod.load(sp)
        al = spec0["outcomes"][0]["alias"]
        _, r1, files = run_analysis.stage1(sp, os.path.join(work, "stage1"))
        draft = yaml.safe_load(open(files["spec_draft"], encoding="utf-8"))
        s = yaml.safe_load(open(sp, encoding="utf-8"))
        s["outcomes"][0]["checksums"] = draft["outcomes"][0]["checksums"]
        with open(sp, "w", encoding="utf-8") as f:
            yaml.safe_dump(s, f, sort_keys=False, allow_unicode=True)
        run_dir = os.path.join(work, "run")
        try:
            pkg = name == "bmj_table2" and not endash      # v1.6.0, 4.4: the package of an approved table profile
            run_analysis.run(sp, run_dir, pdf=False, package=pkg, skip_manifest=True)
            chk(f"{name}: stage 1 and the run, every check of the run passes", not r1["stop"])
        except Exception as e:                                                   # noqa: BLE001
            chk(f"{name}: stage 1 and the run, every check of the run passes", False, str(e)[:300])
            continue
        spec = specmod.load(sp)
        pid = spec["id"]
        import json
        S = json.load(open(os.path.join(run_dir, f"{pid}_results_locked.json"), encoding="utf-8"))["scalars"]
        got = f"{S[al + '.AUC']['value'] / 100:.3f}"
        if endash:
            text = open(os.path.join(run_dir, f"{pid}_full_report.md"), encoding="utf-8").read()
            rows = list(csv.DictReader(open(os.path.join(run_dir, f"{pid}_keys.csv"), encoding="utf-8")))
            ta = [r for r in rows if ".periods.2011–2013." in r["key"]]
            chk(f"{name}: Table A of the full report gives the period written with an en dash through its keys, and no "
                f"text in braces is left (C34)", ta and not C.unrendered(text) and "2011–2013" in text,
                f"{len(ta)} keys; {C.unrendered(text)[:2]}")
            chk(f"{name}: the coAUC equals that of the run with the period cross-section", got == aucs.get("bmj_table2"),
                f"{got} {aucs.get('bmj_table2')}")
            continue
        if name == "bmj_table2":
            import zipfile
            zp = os.path.join(run_dir, specmod.package_stem(spec) + ".zip")
            names = zipfile.ZipFile(zp).namelist() if os.path.exists(zp) else []
            want = {"bmjopen-2022-063117.pdf", "bmj_table2.yaml", "bmj_table2_extraction.json"}
            got_ = {os.path.basename(n) for n in names if "/data/" in "/" + n}
            chk(f"{name}: the package holds the PDF, the approved table profile of profiles/tables/ named in the "
                f"specification by its name, and the record of the extraction (v1.6.0, 4.4)", want <= got_,
                f"{sorted(want - got_)}; {len(names)} files")
        aucs[name] = got
        ref, full = references(name, pdf)
        chk(f"{name}: coAUC of the {specmod.group_words(spec)[1]}, rounded to three decimals, equals the AUC printed on the "
            f"table's own line for the model with that grouping alone", ref is not None and got == ref, f"{got} {ref}")
        if full is not None:
            chk(f"PLANTED {name}: the reference taken from the column of the full model is refused by the comparison",
                got != full, f"{got} {full}")
        cpl = specmod.case_from(spec["outcomes"][0]) == "complement"
        chk(f"{name}: the analysed case is {'the complement of the printed count (D15)' if cpl else 'the printed count'}",
            cpl == name.startswith("bmj"))
        text = open(os.path.join(run_dir, f"{pid}_full_report.md"), encoding="utf-8").read()
        sheet = open(os.path.join(run_dir, f"{pid}_report_sheet.html"), encoding="utf-8").read()
        n1, l1 = C.check_one_grouping(spec, text)
        n2, l2 = C.check_one_grouping(spec, sheet, "en", "sheet")
        chk(f"{name}: Questions 2 and 4 read the sentence of D5 in the full report and in the report sheet, and no sentence "
            f"names the level held at one value",
            n1 == 0 and n2 == 0 and text.count(C.NOT_APPLICABLE["en"]) >= 2 and sheet.count(C.NOT_APPLICABLE["en"]) >= 2,
            "; ".join(l1[:-1] + l2[:-1]))
        bad = []
        for kf, field in ((f"{pid}_keys.csv", "key"), (f"{pid}_report_sheet_keys.csv", "key"), (f"{pid}_figures_keys.csv", "key")):
            for r in csv.DictReader(open(os.path.join(run_dir, kf), encoding="utf-8")):
                k = r[field]
                if k.startswith("spec."):
                    continue
                if (catalogue.array_path_outside(k, spec["design"]) if k.startswith("arrays.") else
                        not catalogue.in_design(k, spec["design"])):
                    bad.append(k)
        chk(f"{name}: no keys file holds a key of Questions 2 and 4 or of the level held at one value", not bad, str(bad[:5]))
        chk(f"{name}: no key of Questions 2 and 4 or of the level held at one value in the locked file",
            not catalogue.outside_design(S, spec["design"]))
        dr = open(os.path.join(run_dir, f"{pid}_data_report.md"), encoding="utf-8").read()       # v1.6.0, 2.3 (D6)
        flat_ = {"full report": re.sub(r"\s+", " ", text), "sheet": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", sheet)),
                 "data report": re.sub(r"\s+", " ", dr)}
        got_ = {nm_: (", downloaded " in t_, ", extracted " not in t_ and "extract of" not in t_) for nm_, t_ in flat_.items()}
        chk(f"{name}: the full report, the sheet and the data report date the source 'downloaded', not 'extracted' (D6)",
            all(a_ and b_ for a_, b_ in got_.values()), got_)
        n_m, l_m = measure_sheet.measure([os.path.join(run_dir, f"{pid}_report_sheet.html")])
        chk(f"{name}: hub.measure_sheet finds no text block of the sheet beyond its column, with "
            f"{int(S[al + '.K_all']['value'])} groups", n_m == 0, "; ".join(l_m[:3]))
    nfail = 0
    for name, ok, detail in res:
        print(("PASS " if ok else "FAIL ") + name + ("" if ok or not detail else f": {detail}"))
        nfail += not ok
    print(f"golden/pdf/test_auc: {len(res) - nfail} of {len(res)} checks passed (output in {out})")
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
