"""
Without Claude (build prompt, step 3, test 9): the command of docs/how_the_hub_works.md ("Running an analysis"), run as a subprocess in a fresh folder,
  python run_analysis.py run --spec tests/golden/vt/spec.yaml --out <folder>
must end with every check passed and a package, and its locked results must equal those of the golden VT test
(tests/golden/vt/test_results.py, which checks them against the VT file): every scalar and every array identical, the
meta block (time of creation, paths) aside. The package must hold the full report (Markdown and Word), the report
sheet (PDF and HTML), the keys files, the analysis log and MANIFEST.sha256. The precision at which the reports print
the glmer values (PRINTED of tests/golden/vt/re_tolerance.py, rule (1) of decision a) must be that of the keys files of
this run: every glmer key written in the full report with the spec of PRINTED, every key of PRINTED written, and no
glmer key on the report sheet. In GitHub Actions the same command runs
after the setup commands of docs/how_the_hub_works.md, with no Claude taking part, which is the standing proof.

v1.3.0 (task of 2026-11-24; D6, S2, V1 and V2, and A5 of the review of STOP A):
- D6: the check command of HANDOFF.md (python -m hub.check_report ... --full-report) runs in the unpacked README
  package as it stands, without its data at the path of the specification.
- A5, V1 and V2: the long table of the second structure, with its profile file given by a path in a subfolder, is run
  with stage1 and run, its package unpacked, the data file and the profile file placed at the paths of the
  specification as HANDOFF.md says, and run again from the locked specification of the package without --decisions;
  hub.compare_results finds the two locked results equal (the steps of the analysis review prompt, and the clean
  control of the comparison of a package with its own rerun).
- S2: the same specification with rerun_of gives the package <ID>_r2_package.zip and the registry row
  <ID>_r2_registry_row.md, and its analysis log holds the row of the rerun; the first run gives <ID>_package.zip.
- F3 of the review of v1.3.0 (v1.4.0): the column Source of the registry row begins with the publisher, from the profile
  of the golden VT case and from source.publisher of the rerun; the generic profile of the first run gives the dataset
  alone.
Run: python tests/readme_run/test_readme.py --reference <folder of the golden VT results test> [--out <folder>]
     [--no-pdf] [--no-manifest]
Without --reference, the results are checked for the package only.
"""
import argparse
import csv
import glob
import hashlib
import json
import os
import shutil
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
    chk("the command of docs/how_the_hub_works.md ends with every check passed", p.returncode == 0,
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
    row = os.path.join(out, f"{PID}_registry_row.md")                  # v1.4.0, F3: the publisher first
    cell = open(row, encoding="utf-8").read().splitlines()[2].split(" | ")[2] if os.path.exists(row) else ""
    chk("F3: the column Source of the registry row of the golden VT case begins with the publisher of its profile",
        cell.startswith("Socialstyrelsen (National Board of Health and Welfare), "), cell)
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
    # D6: the check of HANDOFF.md in the unpacked README package, the data not placed
    if p.returncode == 0 and os.path.exists(pkg):
        up = os.path.join(out, "unpacked")
        shutil.rmtree(up, ignore_errors=True)
        zipfile.ZipFile(pkg).extractall(up)
        pk = os.path.join(up, f"{PID}_package")
        q = subprocess.run([sys.executable, "-m", "hub.check_report", "--results", os.path.join(pk, f"{PID}_results_locked.json"),
                            "--spec", os.path.join(pk, "spec.yaml"), "--text", os.path.join(pk, f"{PID}_full_report.md"),
                            "--keys", os.path.join(pk, f"{PID}_keys.csv"), "--full-report"], cwd=ROOT, capture_output=True,
                           text=True)
        chk("D6: the check command of HANDOFF.md runs in the unpacked package, without its data at the path of the "
            "specification", q.returncode == 0 and "RESULT: PASS" in q.stdout, (q.stdout + q.stderr).strip()[-300:])
    rerun_checks(out, chk, ["--no-manifest"] if a.no_manifest else [])
    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + d if d else ''}")
    print(f"readme_run/test_readme: {n_ok} of {len(res)} checks passed (output in {out})")
    return 0 if n_ok == len(res) else 1


def cli(*args, cwd=ROOT):
    return subprocess.run([sys.executable, *args], cwd=cwd, capture_output=True, text=True)


def rerun_checks(out, chk, extra=()):
    """A5, V1, V2 and S2 on the long table of the second structure, with a profile file in a subfolder."""
    import yaml
    d = os.path.join(out, "second")
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, "data"))
    os.makedirs(os.path.join(d, "prof"))
    syn = os.path.join(ROOT, "tests", "synthetic")
    shutil.copy(os.path.join(syn, "data", "second_long.csv"), os.path.join(d, "data", "second_long.csv"))
    with open(os.path.join(ROOT, "profiles", "long_table.yaml"), encoding="utf-8") as f:
        prof = yaml.safe_load(f)
    prof["profile"] = "long_copy"
    with open(os.path.join(d, "prof", "long_copy.yaml"), "w", encoding="utf-8") as f:
        yaml.safe_dump(prof, f, sort_keys=False, allow_unicode=True)
    with open(os.path.join(syn, "second_long.yaml"), encoding="utf-8") as f:
        sp = yaml.safe_load(f)
    sp["source"]["profile"] = "prof/long_copy.yaml"
    sp["status"] = "preliminary"
    spec = os.path.join(d, "second.yaml")
    with open(spec, "w", encoding="utf-8") as f:
        yaml.safe_dump(sp, f, sort_keys=False, allow_unicode=True)
    pid = sp["id"]
    s1 = cli("run_analysis.py", "stage1", "--spec", spec, "--out", os.path.join(d, "stage1"))
    r1 = cli("run_analysis.py", "run", "--spec", spec, "--out", os.path.join(d, "run1"), "--no-pdf", *extra)
    pkg = os.path.join(d, "run1", f"{pid}_package.zip")
    ok1 = s1.returncode == 0 and r1.returncode == 0 and os.path.exists(pkg)
    chk("V1: stage 1 and the run of the second structure, its profile file given by a path in a subfolder, end with a "
        "package named <ID>_package.zip", ok1, (s1.stderr + r1.stderr).strip()[-300:])
    if not ok1:
        return
    up = os.path.join(d, "unpacked")
    zipfile.ZipFile(pkg).extractall(up)
    pk = os.path.join(up, f"{pid}_package")
    rr = os.path.join(d, "rerun")                                    # the placement that HANDOFF.md gives
    os.makedirs(os.path.join(rr, "data"))
    os.makedirs(os.path.join(rr, "prof"))
    shutil.copy(os.path.join(pk, "second.yaml"), rr)
    shutil.copy(os.path.join(pk, "data", "second_long.csv"), os.path.join(rr, "data", "second_long.csv"))
    shutil.copy(os.path.join(pk, "long_copy.yaml"), os.path.join(rr, "prof", "long_copy.yaml"))
    r2 = cli("run_analysis.py", "run", "--spec", os.path.join(rr, "second.yaml"), "--out", os.path.join(d, "run2"),
             "--no-pdf", "--no-package", *extra)
    c = cli("-m", "hub.compare_results", os.path.join(pk, f"{pid}_results_locked.json"),
            os.path.join(d, "run2", f"{pid}_results_locked.json"))
    chk("A5, V1, V2: the locked specification of the package, run again with the data and the profile file placed as "
        "HANDOFF.md says and without --decisions, gives locked results equal to the package's (hub.compare_results, "
        "clean control)", r2.returncode == 0 and c.returncode == 0 and "RESULT: EQUAL" in c.stdout,
        (r2.stderr + c.stdout).strip()[-400:])
    with open(os.path.join(pk, "second.yaml"), "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    with open(os.path.join(ROOT, "VERSION"), encoding="utf-8") as f:
        ver = f.read().strip()
    sp["rerun_of"] = dict(spec_sha256=sha, release=f"v{ver}", delivered="2026-11-24", run=1,
                          changes="The status, final after the answer of the publisher.")
    sp["status"] = "final"
    sp["source"]["publisher"] = "An invented publisher of the hub tests"                     # v1.4.0, F3
    spec2 = os.path.join(d, "second_rerun.yaml")
    with open(spec2, "w", encoding="utf-8") as f:
        yaml.safe_dump(sp, f, sort_keys=False, allow_unicode=True)
    r3 = cli("run_analysis.py", "run", "--spec", spec2, "--out", os.path.join(d, "run3"), "--no-pdf", *extra)
    o3 = os.path.join(d, "run3")
    log = open(os.path.join(o3, f"{pid}_analysis_log.md"), encoding="utf-8").read() if r3.returncode == 0 else ""
    names = sorted(os.path.basename(x) for x in glob.glob(os.path.join(o3, f"{pid}_*package.zip")) +
                   glob.glob(os.path.join(o3, f"{pid}_*registry_row.md")))
    chk("S2: the specification with rerun_of gives <ID>_r2_package.zip and <ID>_r2_registry_row.md, and its analysis log "
        "holds the row of the rerun", r3.returncode == 0 and names == [f"{pid}_r2_package.zip", f"{pid}_r2_registry_row.md"]
        and "| Stage 1 | Rerun | Run 2 of" in log, f"{names}; {r3.stderr.strip()[-200:]}")
    src = lambda f: open(f, encoding="utf-8").read().splitlines()[2].split(" | ")[2] if os.path.exists(f) else ""
    c1, c3 = src(os.path.join(d, "run1", f"{pid}_registry_row.md")), src(os.path.join(o3, f"{pid}_r2_registry_row.md"))
    chk("F3: the column Source names source.publisher of the spec first; a profile whose publisher is to be stated "
        "gives the dataset alone (clean control)", c3.startswith("An invented publisher of the hub tests, Synthetic long")
        and c1.startswith("Synthetic long table of the hub tests ("), f"{c1} / {c3}")


if __name__ == "__main__":
    sys.exit(main())
