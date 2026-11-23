"""
Golden ESS test (a): the programs of the ESS supplement, run with the pinned engine, reproduce the outputs published
in the ESS supplement, line by line (build prompt, step 3, test 2a; in the manner of SI-2d_ESS_engine_check.py of the
VT package v1.9.1).

The programs and their published outputs are those of S1 File of the ESS preprint (version 2), in tests/golden/ess/reference/,
written for and run with smaihda v1.10.0, the pinned engine. They are copied to a temporary folder with the ESS stratum
table, the two engine files of engine/ (Python and R) and compare_re() of hub/third_party/ (SI-4b_compare_re_R.R, which
the hub itself calls; v1.1.0), so nothing in the repository is changed, and run there:
  SI-2_Python/SI-2_smaihda_python_ESS.py   printed output     against SI-2_ESS_output.txt
  SI-4_R/SI-4_run_R_ESS.R                   SI-4_ESS_output.txt
  SI-4_R/SI-4b_run_RE_ESS.R                 SI-4b_RE_output.txt (lme4, not the engine)
  SI-5_Intervals/SI-5_bootstrap_comparison.py  SI-5_bootstrap_comparison.txt and .csv
Lines are matched by their label (the text with every number replaced), as in SI-2d, and every line whose words
differ is listed with both versions. The engine lines must agree exactly. SI-4b fits a random-effects model with
lme4: its first line names the R and lme4 versions, and a line that differs there is listed as a difference of the
environment, not of the engine. The weighting path (SI-3) is tested through the hub in test_weighted.py.

The ESS stratum table is derived from ESS data licensed CC BY-NC-SA 4.0. The ESS authors did not publish it, and it is
never committed. It is read from the path in SMAIHDA_ESS_TABLE (or --table) and its SHA-256 is checked. Without it the
test is skipped and says why.

Run: SMAIHDA_ESS_TABLE=<path> python tests/golden/ess/test_programs.py [--skip-re] [--json <file>]
Exit status: 0 passed, 1 failed, 77 skipped (the table was not supplied).
"""
import argparse
import csv
import difflib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
from hub import spec as specmod  # noqa: E402
from tests.golden.ess.test_weighted import ESS_TABLE_SHA256, SKIP, SKIP_REASON  # noqa: E402

ESS = os.path.join(ROOT, "tests", "golden", "ess", "reference")
PY_ENGINE = os.path.join(ROOT, "engine", "python", "S2_File_smaihda_python.py")
R_ENGINE = os.path.join(ROOT, "engine", "r", "S3_File_smaihda_R.R")
COMPARE_RE = os.path.join(ROOT, "hub", "third_party", "SI-4b_compare_re_R.R")
TABLE = "ESS_tabla_estratos_n_casos.csv"
# folder, command, published references (each with True if it is the printed output, False if a file the program
# writes under the same name), engine or environment program
RUNS = [("SI-2_Python", ["python", "SI-2_smaihda_python_ESS.py"], [("SI-2_ESS_output.txt", True)], "engine"),
        ("SI-4_R", ["Rscript", "SI-4_run_R_ESS.R"], [("SI-4_ESS_output.txt", False)], "engine"),
        ("SI-5_Intervals", ["python", "SI-5_bootstrap_comparison.py"],
         [("SI-5_bootstrap_comparison.txt", True), ("SI-5_bootstrap_comparison.csv", False)], "engine"),
        ("SI-4_R", ["Rscript", "SI-4b_run_RE_ESS.R"], [("SI-4b_RE_output.txt", False)], "lme4")]


def lines(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read().splitlines()


def label(line):
    return re.sub(r"\s+", " ", re.sub(r"-?\d+(\.\d+)?", "#", line).strip())


def compare(published, new):
    """Every line whose words differ, matched by label (SI-2d)."""
    A, B = [label(x) for x in published], [label(x) for x in new]
    out = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if tag == "equal":
            out += [dict(kind="value", published=a.rstrip(), new=b.rstrip()) for a, b in zip(published[i1:i2], new[j1:j2])
                    if a.split() != b.split()]
        else:
            out += [dict(kind="removed", published=a.rstrip(), new="") for a in published[i1:i2]]
            out += [dict(kind="added", published="", new=b.rstrip()) for b in new[j1:j2]]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", default=os.environ.get("SMAIHDA_ESS_TABLE"))
    ap.add_argument("--skip-re", action="store_true", help="leave out SI-4b (random effects, about ten minutes)")
    ap.add_argument("--json", default=None)
    a = ap.parse_args(argv)
    if not a.table or not os.path.exists(a.table):
        print(f"SKIP golden/ess/test_programs: {SKIP_REASON}")
        return SKIP
    sha = specmod.sha256_file(a.table)
    if sha != ESS_TABLE_SHA256:
        print(f"FAIL the ESS stratum table has SHA-256 {sha}, not that of the table of the preprint {ESS_TABLE_SHA256}")
        return 1
    rs = shutil.which("Rscript")
    res, fails = [], 0
    with tempfile.TemporaryDirectory() as td:
        tmp = os.path.join(td, "ess")
        shutil.copytree(ESS, tmp)
        shutil.copy(a.table, os.path.join(tmp, "SI-7_Data", TABLE))
        for folder in ("SI-2_Python", "SI-5_Intervals"):
            shutil.copy(PY_ENGINE, os.path.join(tmp, folder, os.path.basename(PY_ENGINE)))
        shutil.copy(R_ENGINE, os.path.join(tmp, "SI-4_R", os.path.basename(R_ENGINE)))
        shutil.copy(COMPARE_RE, os.path.join(tmp, "SI-4_R", os.path.basename(COMPARE_RE)))     # v1.1.0: in hub/third_party/
        env = {k: v for k, v in os.environ.items() if k not in ("SMAIHDA_ENGINE_DIR", "SMAIHDA_ESS_CSV")}
        for folder, cmd, refs, kind in RUNS:
            if kind == "lme4" and a.skip_re:
                res.append(dict(program=cmd[-1], status="not run (--skip-re)"))
                continue
            if cmd[0] == "Rscript" and not rs:
                res.append(dict(program=cmd[-1], status="not run: Rscript not found"))
                fails += 1
                continue
            cmd = [sys.executable if cmd[0] == "python" else rs] + cmd[1:]
            wd = os.path.join(tmp, folder)
            for ref, _ in refs:                                # the program must write its own file, not find ours
                os.remove(os.path.join(wd, ref))
            p = subprocess.run(cmd, cwd=wd, capture_output=True, text=True, env=env)
            if p.returncode != 0:
                res.append(dict(program=cmd[-1], status="failed to run", stderr=p.stderr[-1500:]))
                fails += 1
                continue
            for ref, printed in refs:
                pub = lines(os.path.join(ESS, folder, ref))
                new = p.stdout.splitlines() if printed else lines(os.path.join(wd, ref))
                ch = compare(pub, new)
                env_lines = [c for c in ch if kind == "lme4" and re.search(r"\bR \d|lme4", c["published"] + c["new"])]
                eng = [c for c in ch if c not in env_lines]
                res.append(dict(program=cmd[-1], reference=f"{folder}/{ref}", kind=kind, lines_published=len(pub),
                                lines_changed=len(eng), environment_lines=env_lines, changes=eng))
                fails += bool(eng)
    for r in res:
        if "reference" not in r:
            print(f"{'FAIL' if 'failed' in r['status'] or 'not found' in r['status'] else 'NOTE'} {r['program']}: {r['status']}")
            if r.get("stderr"):
                print("   " + r["stderr"].replace("\n", "\n   "))
            continue
        print(f"{'PASS' if not r['lines_changed'] else 'FAIL'} {r['reference']}: {r['lines_changed']} of "
              f"{r['lines_published']} printed lines differ from the published ESS output"
              + (f" ({len(r['environment_lines'])} line naming the R and lme4 versions differs)" if r["environment_lines"] else ""))
        for c in r["environment_lines"] + r["changes"]:
            print(f"   [{c['kind']}] published: {c['published']}\n   {' ' * (len(c['kind']) + 2)} now      : {c['new']}")
    n_ref = sum("reference" in r for r in res)
    print(f"golden/ess/test_programs: {n_ref - sum(1 for r in res if r.get('lines_changed'))} of {n_ref} published outputs "
          f"reproduced line by line with the pinned engine; {fails} failures")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=1, ensure_ascii=False)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
