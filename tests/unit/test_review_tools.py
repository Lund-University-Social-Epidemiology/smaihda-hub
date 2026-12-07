"""
The tools of a review (v1.3.0, V2, V3 and V4 of the task of 2026-11-24; A7 of the review of STOP A).
1. hub/compare_results.py: two locked results files that differ only in the times of creation and locking are equal
   (clean control); one scalar changed, a key removed, an array changed and another field of meta changed are each
   reported (planted errors), and the exit status is 1. The comparison of a package with its own rerun is in
   tests/readme_run/test_readme.py.
2. hub/measure_sheet.py: a page in the layout of the report sheet with every text inside its column gives 0 text blocks
   beyond their column (clean control); a cell with an unbreakable word wider than its column is found (planted). Needs
   Playwright with Chromium, as the check of the layout of the run.
3. setup.sh --check: in the environment of the tests it reports everything present, installs nothing and writes
   environment_versions.txt with the versions of R and lme4, exit 0 (clean control); with Rscript left off PATH it
   exits 1 and names R (planted, A7). The file of the clone, which TEST_REPORT.md reads, is put back afterwards.
4. v1.6.0 (4.6; D13): hub/review_bundle.py on the golden BMJ Table 2 case, laid out as tests/golden/pdf/test_auc.py lays
   it out, with stage 1 run (no R), a decisions file, a request and a folder that holds the lock of the specification:
   the bundle holds the specification, the CSV, the PDF, the record of the extraction, the approved table profile, the
   draft and the data report of stage 1, the request, the decisions file and the run, its MANIFEST.sha256 verifies, and
   the specification of the bundle loads there with its data (clean controls); a file changed after it was gathered is
   found by the manifest, a decisions file given and missing and a missing PDF are each named with nothing written, and
   the command line ends with STOP and exit 1 (planted).
Run: python tests/unit/test_review_tools.py
"""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from hub import compare_results, measure_sheet  # noqa: E402

SHEET = """<!DOCTYPE html><html><head><style>
@page {{ size: A4; margin: 12mm 13mm; }} body {{ margin: 0; font: 9pt sans-serif; }}
.page {{ width: 184mm; }} table {{ width: 100%; table-layout: fixed; border-collapse: collapse; }}
td {{ width: 50%; padding: 1mm; overflow: visible; word-break: normal; overflow-wrap: normal; }}
</style></head><body><section class='page'><h1>A sheet</h1><p>A paragraph that wraps inside its column.</p>
<table><tr><td>{cell}</td><td>Measure</td></tr></table><footer><p>Data: synthetic.</p></footer></section></body></html>"""


def bmj_case(work):
    """The golden BMJ Table 2 case laid out as tests/golden/pdf/test_auc.py lays it out, with stage 1 run (no R), a
    decisions file, a request, and a run folder that holds the lock of the specification. Returns the paths."""
    import run_analysis
    from hub import pdf_table as PT, request_template as RT, spec as specmod
    gpdf = os.path.join(ROOT, "tests", "golden", "pdf")
    os.makedirs(os.path.join(work, "input"), exist_ok=True)
    pdf = os.path.join(work, "input", "bmjopen-2022-063117.pdf")
    shutil.copy2(os.path.join(gpdf, "input", "bmjopen-2022-063117.pdf"), pdf)
    PT.extract(pdf, "bmj_table2", work, stem="bmj_table2")
    sp = os.path.join(work, "spec.yaml")
    shutil.copy2(os.path.join(gpdf, "specs", "bmj_table2.yaml"), sp)
    run_analysis.stage1(sp, os.path.join(work, "stage1"))
    dec = os.path.join(work, "decisions.md")
    shutil.copy2(os.path.join(ROOT, "templates", "decisions_template.md"), dec)
    req = os.path.join(work, "request.docx")
    shutil.copy2(RT.TEMPLATE, req)
    run1 = os.path.join(work, "run1")
    os.makedirs(run1, exist_ok=True)
    specmod.lock(sp, lock_dir=run1)
    return dict(spec=sp, pdf=pdf, decisions=dec, request=req, stage1=os.path.join(work, "stage1"), run=run1)


def bundle_checks(tmp, chk):
    """v1.6.0 (4.6; D13): hub/review_bundle.py on the golden BMJ Table 2 case: every file gathered and the manifest
    verified, and the specification of the bundle loads there with its data (clean); a missing decisions file and a
    missing PDF are each named, and nothing is written (planted); the command line stops with exit 1."""
    from hub import review_bundle as RB, spec as specmod
    work = os.path.join(tmp, "bmj")
    try:
        c = bmj_case(work)
    except Exception as e:                                        # noqa: BLE001, reported as a failed check
        chk("review bundle: the golden BMJ Table 2 case laid out with stage 1", False, f"{type(e).__name__}: {e}")
        return
    out = os.path.join(tmp, "bundle")
    rows = RB.build(c["spec"], out, request=c["request"], decisions=c["decisions"], stage1=c["stage1"], runs=[c["run"]])
    have = {r for r, _ in rows}
    want = {"analysis/spec.yaml", "analysis/bmj_table2.csv", "analysis/bmj_table2_extraction.json",
            "analysis/input/bmjopen-2022-063117.pdf", "approved_profiles/bmj_table2.yaml", "decisions/decisions.md",
            "request/request.docx", "stage1/PDF-20261206-bmj-t2_spec_draft.yaml",
            "stage1/PDF-20261206-bmj-t2_data_report.md", "runs/1_run1/spec.lock.json", "BUNDLE.md"}
    chk(f"review bundle, clean control: the bundle of the golden BMJ Table 2 case holds the specification, the CSV, the PDF, "
        f"the record of the extraction, the approved table profile, the draft and the data report of stage 1, the request, "
        f"the decisions file and the locked run ({len(rows)} files)", want <= have, sorted(want - have))
    probs = RB.verify(out)
    chk("review bundle, clean control: MANIFEST.sha256 lists every file of the bundle with its SHA-256, and it verifies",
        not probs and os.path.getsize(os.path.join(out, "MANIFEST.sha256")) > 0, "; ".join(probs[:3]))
    with open(os.path.join(out, "analysis", "bmj_table2.csv"), "ab") as f:
        f.write(b"\n")
    probs = RB.verify(out)
    chk("review bundle, planted: a file of the bundle changed after it was gathered is found by the manifest",
        probs == ["analysis/bmj_table2.csv: SHA-256 differs"], "; ".join(probs))
    out2 = os.path.join(tmp, "bundle2")
    RB.build(c["spec"], out2, decisions=c["decisions"], stage1=c["stage1"])
    try:
        specmod.load(os.path.join(out2, "analysis", "spec.yaml"))
        ok, det = True, ""
    except specmod.SpecError as e:
        ok, det = False, str(e)[:300]
    chk("review bundle, clean control: the specification of the bundle loads there with its data, the PDF, the table "
        "profile and the record of the extraction, so that stage 1 and the run can be repeated in it", ok, det)
    for what, kw, must in (
            ("a decisions file given and missing", dict(decisions=os.path.join(work, "decisions_missing.md")),
             "the decisions file: "),
            ("the PDF that the specification names missing", dict(decisions=c["decisions"], hide=c["pdf"]),
             "source.pdf_table.pdf: input/bmjopen-2022-063117.pdf")):
        hide = kw.pop("hide", None)
        if hide:
            os.rename(hide, hide + ".away")
        o = os.path.join(tmp, "planted_" + what.split()[1])
        try:
            RB.build(c["spec"], o, **kw)
            chk(f"review bundle, planted: {what} is named and nothing is written", False, "built")
        except RB.BundleError as e:
            chk(f"review bundle, planted: {what} is named and nothing is written", must in str(e) and not os.path.exists(o),
                str(e)[:300])
        finally:
            if hide:
                os.rename(hide + ".away", hide)
    r = subprocess.run([sys.executable, "-m", "hub.review_bundle", "--spec", c["spec"], "--out", os.path.join(tmp, "cli"),
                        "--decisions", os.path.join(work, "decisions_missing.md")], cwd=ROOT, capture_output=True, text=True)
    chk("review bundle, the command: a missing decisions file ends with STOP and exit 1, no traceback",
        r.returncode == 1 and "STOP:" in r.stderr and "Traceback" not in r.stderr, r.stderr[-300:])


def main():
    res = []
    tmp = tempfile.mkdtemp(prefix="review_tools_")
    chk = lambda name, ok, det="": res.append((name, bool(ok), det))

    # 1. compare_results
    a = dict(meta=dict(created="2026-11-24T10:00:00Z", spec=dict(file="s.yaml", sha256="0" * 64, locked_at="2026-11-24T09:00:00Z"),
                       toolkit=dict(version="1.3.0", commit="1" * 40)),
             scalars={"fv.AUC": dict(value=61.25, lo=60.0, hi=62.5, unit="percent"), "fv.N": dict(value=1000, unit="count")},
             arrays=dict(areas={"fv": [dict(cntry="A", p=0.1)]}))
    b = copy.deepcopy(a)
    b["meta"]["created"], b["meta"]["spec"]["locked_at"] = "2026-11-25T10:00:00Z", "2026-11-25T09:00:00Z"
    n, lines, _ = compare_results.compare(a, b)
    chk("compare_results, clean control: files that differ only in meta.created and meta.spec.locked_at are equal", n == 0,
        "; ".join(lines))
    plants = {"one scalar changed": lambda x: x["scalars"]["fv.AUC"].update(value=61.26),
              "a key removed": lambda x: x["scalars"].pop("fv.N"),
              "an array changed": lambda x: x["arrays"]["areas"]["fv"][0].update(p=0.2),
              "another field of meta changed": lambda x: x["meta"]["toolkit"].update(commit="2" * 40)}
    for name, f in plants.items():
        c = copy.deepcopy(b)
        f(c)
        n, lines, _ = compare_results.compare(a, c)
        chk(f"compare_results, planted: {name} is reported", n == 1, "; ".join(lines))
    pa, pb = os.path.join(tmp, "a.json"), os.path.join(tmp, "b.json")
    c = copy.deepcopy(b)
    c["scalars"]["fv.AUC"]["value"] = 61.26
    for p, x in ((pa, a), (pb, c)):
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(x, fh)
    r = subprocess.run([sys.executable, "-m", "hub.compare_results", pa, pb], cwd=ROOT, capture_output=True, text=True)
    chk("compare_results, the command: exit status 1 and the key named for one scalar changed",
        r.returncode == 1 and "fv.AUC" in r.stdout, r.stdout[-300:])

    # 2. measure_sheet
    try:
        clean = os.path.join(tmp, "clean_report_sheet.html")
        bad = os.path.join(tmp, "planted_report_sheet.html")
        with open(clean, "w", encoding="utf-8") as fh:
            fh.write(SHEET.format(cell="A short text"))
        with open(bad, "w", encoding="utf-8") as fh:
            fh.write(SHEET.format(cell="A" * 140))
        n0, l0 = measure_sheet.measure([clean])
        n1, l1 = measure_sheet.measure([bad])
        chk("measure_sheet, clean control: a page with every text inside its column gives 0 blocks beyond it", n0 == 0,
            "; ".join(l0))
        chk("measure_sheet, planted: a cell with an unbreakable word wider than its column is found", n1 >= 1, "; ".join(l1))
    except Exception as e:                                                             # noqa: BLE001
        chk("measure_sheet: Playwright with Chromium", False, f"{type(e).__name__}: {e}")

    # 3. setup.sh --check. The file environment_versions.txt of the clone, which TEST_REPORT.md reads, is kept: the planted
    # run (without R) is made first, the clean control after it, and the file of before is put back at the end.
    env_file = os.path.join(ROOT, "environment_versions.txt")
    before = open(env_file, "rb").read() if os.path.exists(env_file) else None
    try:
        nor = os.path.join(tmp, "path_without_R")
        os.makedirs(nor)
        seen = set()
        for dr in os.environ.get("PATH", "").split(os.pathsep):
            if not os.path.isdir(dr):
                continue
            for f in os.listdir(dr):
                if f in ("Rscript", "R") or f in seen:
                    continue
                seen.add(f)
                try:
                    os.symlink(os.path.join(dr, f), os.path.join(nor, f))
                except OSError:
                    pass
        r = subprocess.run(["/bin/bash", "setup.sh", "--check"], cwd=ROOT, capture_output=True, text=True,
                           env=dict(os.environ, PATH=nor))
        chk("setup.sh --check, planted: with Rscript left off PATH it exits 1, names R and installs nothing (A7)",
            r.returncode == 1 and "R (Rscript)" in r.stderr and "nothing was installed" in r.stderr,
            (r.stdout + r.stderr)[-300:])
        os.remove(env_file)
        r = subprocess.run(["bash", "setup.sh", "--check"], cwd=ROOT, capture_output=True, text=True)
        txt = open(env_file, encoding="utf-8").read() if os.path.exists(env_file) else ""
        chk("setup.sh --check, clean control: everything present, nothing installed, environment_versions.txt written with "
            "the versions of R and lme4, exit 0", r.returncode == 0 and "nothing was installed" in r.stdout
            and "R: not installed" not in txt and "lme4: " in txt, (r.stdout + r.stderr)[-300:])
    finally:
        if before is not None:
            with open(env_file, "wb") as f:
                f.write(before)

    # 4. v1.6.0 (4.6; D13): the review bundle of the golden BMJ Table 2 case
    bundle_checks(tmp, chk)

    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + d if d and not ok else ''}")
    print(f"unit/test_review_tools: {n_ok} of {len(res)} checks passed")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
