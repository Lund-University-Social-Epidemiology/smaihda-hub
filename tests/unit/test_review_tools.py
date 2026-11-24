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
Run: python tests/unit/test_review_tools.py
"""
import copy
import json
import os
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

    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + d if d and not ok else ''}")
    print(f"unit/test_review_tools: {n_ok} of {len(res)} checks passed")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
