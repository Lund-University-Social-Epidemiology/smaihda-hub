"""
Without Claude (build prompt, step 3, test 9): the command of the README, run as a subprocess in a fresh folder,
  python run_analysis.py run --spec tests/golden/vt/spec.yaml --out <folder>
must end with every check passed and a package, and its locked results must equal those of the golden VT test
(tests/golden/vt/test_results.py, which checks them against the VT file): every scalar and every array identical, the
meta block (time of creation, paths) aside. The package must hold the full report (Markdown and Word), the report
sheet (PDF and HTML), the keys files, the analysis log and MANIFEST.sha256. The precision at which the reports print
the glmer values (PRINTED of tests/golden/vt/re_tolerance.py, rule (1) of decision a) must be that of the keys files of
this run: every glmer key written in the full report with the spec of PRINTED, every key of PRINTED written, and no
glmer key on the report sheet. In GitHub Actions the same command runs
after the README's setup commands, with no Claude taking part, which is the standing proof.

Run: python tests/readme_run/test_readme.py --reference <folder of the golden VT results test> [--out <folder>]
     [--no-pdf] [--no-manifest]
Without --reference, the results are checked for the package only.
"""
import argparse
import csv
import json
import os
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SPEC = os.path.join("tests", "golden", "vt", "spec.yaml")
PID = "SDB-20260917-vt-specialised"
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests", "golden", "vt"))
import re_tolerance as RT  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--reference", default=None)
    ap.add_argument("--out", default=None)
    ap.add_argument("--no-pdf", action="store_true")
    ap.add_argument("--no-manifest", action="store_true")
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="readme_run_")
    res = []
    chk = lambda name, ok, d="": res.append((name, bool(ok), d))
    cmd = [sys.executable, "run_analysis.py", "run", "--spec", SPEC, "--out", out]
    cmd += ["--no-pdf"] if a.no_pdf else []
    cmd += ["--no-manifest"] if a.no_manifest else []
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    chk("the README command ends with every check passed", p.returncode == 0,
        (p.stdout + p.stderr).strip().splitlines()[-1][:300] if (p.stdout + p.stderr).strip() else "")
    pkg = os.path.join(out, f"{PID}_package.zip")
    if p.returncode == 0 and os.path.exists(pkg):
        names = zipfile.ZipFile(pkg).namelist()
        want = [f"{PID}_results_locked.json", f"{PID}_full_report.md", f"{PID}_full_report.docx", f"{PID}_keys.csv",
                f"{PID}_analysis_log.md", "MANIFEST.sha256"] + ([] if a.no_pdf else [f"{PID}_report_sheet.pdf"])
        missing = [w for w in want if not any(n.endswith(w) for n in names)]
        chk("the package holds the full report, the sheet, the keys, the log and the manifest", not missing,
            f"{len(names)} files" + (f"; missing {missing}" if missing else ""))
    else:
        chk("the package holds the full report, the sheet, the keys, the log and the manifest", False, "no package")
    if p.returncode == 0:                                  # PRINTED against the keys files of this run
        with open(os.path.join(out, f"{PID}_keys.csv"), encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f) if RT.GLMER.match(r["key"])]
        with open(os.path.join(out, f"{PID}_results_locked.json"), encoding="utf-8") as f:
            S = json.load(f)["scalars"]
        bad = []
        for r in rows:
            want = RT.PRINTED.get(RT.bare(r["key"]))
            want = RT.dmax_spec(S[r["key"]]["value"]) if want == "dmax" else want
            if r["spec"] != want:
                bad.append(f"{r['key']} written with {r['spec']}, PRINTED {want}")
        written = {RT.bare(r["key"]) for r in rows}
        bad += [f"{k} in PRINTED, not written" for k in RT.PRINTED if k not in written]
        with open(os.path.join(out, f"{PID}_report_sheet_keys.csv"), encoding="utf-8") as f:
            bad += [f"{r['key']} on the report sheet" for r in csv.DictReader(f) if RT.GLMER.match(r["key"])]
        chk("the printed precision of the glmer values (re_tolerance.PRINTED) is that of the keys files of this run",
            not bad, f"{len(rows)} glmer keys written" + (f"; {bad[:4]}" if bad else ""))
    if a.reference and p.returncode == 0:
        with open(os.path.join(out, f"{PID}_results_locked.json"), encoding="utf-8") as f:
            new = json.load(f)
        with open(os.path.join(a.reference, f"{PID}_results_locked.json"), encoding="utf-8") as f:
            ref = json.load(f)
        ds = [k for k in set(ref["scalars"]) | set(new["scalars"]) if ref["scalars"].get(k) != new["scalars"].get(k)]
        da = [k for k in set(ref["arrays"]) | set(new["arrays"]) if ref["arrays"].get(k) != new["arrays"].get(k)]
        chk("the locked results equal those of the golden VT test (scalars)", not ds,
            f"{len(ref['scalars'])} scalars" + (f"; differ: {sorted(ds)[:8]}" if ds else ""))
        chk("the locked results equal those of the golden VT test (arrays)", not da,
            f"{len(ref['arrays'])} arrays" + (f"; differ: {sorted(da)}" if da else ""))
    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + d if d else ''}")
    print(f"readme_run/test_readme: {n_ok} of {len(res)} checks passed (output in {out})")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
