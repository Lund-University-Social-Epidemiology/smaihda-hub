"""
Engine version test (build prompt, step 3, test 4): the golden VT and Malmö cases under both releases of the engine,
smaihda v1.9.0 (commit 6daa022) and v1.10.0 (commit 1ec2dc4, pinned), in Python and in R, every changed value reported
in the manner of diff_versions_VT.py of the VT package v1.9.1.

The two engine trees are taken from the submodule's history with git archive (nothing in engine/ changes). For each
case the stratum tables are built and the spec locked once, then copied to one folder per version, where
hub/run_engine.py and hub/r_twin/run.py run with that version's engine (engine_dir). Compared between the versions:
  - the Python estimates (<ID>_engine_estimates.json), leaf by leaf, point estimates and interval limits, with a
    tolerance of 1e-9 (a change is a difference above 1e-9, as in diff_versions_VT.py), apart from the description of the
    engine (version, file, SHA-256, commit);
  - the R point estimates (<ID>_R_point_estimates.csv), value by value, with the same tolerance of 1e-9;
  - the printed output of each engine, line by line, with the version that a line names set aside.
A changed value is listed with whether it shows at one and at two decimals. A change at the printed precision (a
printed line that differs) stops the release for Johan to decide (exit status 1). The weighting path of v1.10.0 is not
used here: neither case has weights.

Run: python tests/engine_version/diff_results.py [--out <folder>] [--cases vt,malmo]
Writes engine_version_diff.json and engine_version_diff.md in the output folder.
"""
import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from hub import build_strata, run_engine, spec as specmod  # noqa: E402
from hub.r_twin import run as rrun  # noqa: E402

VERSIONS = [("v1.9.0", "6daa022"), ("v1.10.0", "1ec2dc4")]
CASES = {"vt": os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml"),
         "malmo": os.path.join(ROOT, "tests", "golden", "malmo", "spec.yaml")}
TOL = 1e-9
ENGINE_INFO = {"engine"}                  # the description of the engine in the estimates: version, file, sha256, commit
VERSION_LINE = re.compile(r"(smaihda (Python|R)|engine) v\d+\.\d+\.\d+|v\d+\.\d+\.\d+ functions")


def num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def leaves(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if path == "" and k in ENGINE_INFO:
                continue
            yield from leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, o


def diff_leaves(a, b, where):
    la, lb = dict(leaves(a)), dict(leaves(b))
    rows = []
    for k in sorted(set(la) | set(lb)):
        x, y = la.get(k), lb.get(k)
        if k not in la or k not in lb:
            rows.append(dict(where=where, key=k, old=x, new=y, status="only in one version"))
        elif num(x) and num(y):
            if abs(x - y) > TOL:
                rows.append(dict(where=where, key=k, old=x, new=y, diff=y - x, status="changed",
                                 visible_1dp=round(x, 1) != round(y, 1), visible_2dp=round(x, 2) != round(y, 2)))
        elif x != y:
            rows.append(dict(where=where, key=k, old=x, new=y, status="changed (text)"))
    return rows, len(la)


def read_csv_values(path):
    with open(path, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    out = {}
    for i, r in enumerate(rows[1:]):
        for j, v in enumerate(r):
            try:
                out[f"row {i + 1} {rows[0][j]} ({r[0]})"] = float(v)
            except ValueError:
                out[f"row {i + 1} {rows[0][j]} ({r[0]})"] = v
    return out


def printed(path):
    with open(path, encoding="utf-8") as f:
        return [VERSION_LINE.sub("<version>", l.rstrip()) for l in f.read().splitlines()]


def engines(tmp):
    """The two engine trees, from the submodule's history."""
    out = {}
    for tag, commit in VERSIONS:
        full = subprocess.run(["git", "-C", os.path.join(ROOT, "engine"), "rev-parse", f"{tag}^{{commit}}"],
                              capture_output=True, text=True, check=True).stdout.strip()
        if not full.startswith(commit):
            raise SystemExit(f"engine tag {tag} points to {full[:7]}, not to {commit}")
        d = os.path.join(tmp, "engines", tag)
        os.makedirs(d)
        arch = subprocess.run(["git", "-C", os.path.join(ROOT, "engine"), "archive", full], capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", d], input=arch, check=True)
        out[tag] = dict(commit=full, python=os.path.join(d, "python"), r=os.path.join(d, "r"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    ap.add_argument("--cases", default="vt,malmo")
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="engine_version_")
    os.makedirs(out, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="engines_")
    E = engines(tmp)
    report, summary = [], []
    for case in a.cases.split(","):
        spec_path = CASES[case]
        base = os.path.join(out, case, "base")
        spec, res, _ = build_strata.run(spec_path, base)
        if res["stop"]:
            raise SystemExit(f"{case}: the build stopped: {res['stop']}")
        specmod.lock(spec_path, base)
        pid = spec["id"]
        F = {}
        for tag, _ in VERSIONS:
            d = os.path.join(out, case, tag)
            shutil.copytree(base, d)
            run_engine.run(spec_path, d, engine_dir=E[tag]["python"])
            rrun.run(spec_path, d, engine_dir=E[tag]["r"])
            F[tag] = d
        old, new = (F[t] for t, _ in VERSIONS)
        P = lambda d, s: os.path.join(d, f"{pid}_{s}")
        with open(P(old, "engine_estimates.json"), encoding="utf-8") as f1, open(P(new, "engine_estimates.json"), encoding="utf-8") as f2:
            rows_py, n_py = diff_leaves(json.load(f1), json.load(f2), f"{case}, Python estimates")
        rows_r, n_r = diff_leaves(read_csv_values(P(old, "R_point_estimates.csv")), read_csv_values(P(new, "R_point_estimates.csv")),
                                  f"{case}, R point estimates")
        lines_changed = []
        for which, fn in (("Python output", "engine_output.txt"), ("R output", "R_output.txt")):
            A, B = printed(P(old, fn)), printed(P(new, fn))
            ch = [dict(where=f"{case}, {which}", line=i + 1, old=x, new=y) for i, (x, y) in enumerate(zip(A, B)) if x.split() != y.split()]
            if len(A) != len(B):
                ch.append(dict(where=f"{case}, {which}", line=None, old=f"{len(A)} lines", new=f"{len(B)} lines"))
            lines_changed += ch
            summary.append((case, which, len(A), len(ch)))
        report += rows_py + rows_r + lines_changed
        summary.append((case, "Python estimates (values)", n_py, len(rows_py)))
        summary.append((case, "R point estimates (values)", n_r, len(rows_r)))
    visible = [r for r in report if "line" in r or r.get("visible_2dp") or r.get("status") != "changed"]
    md = ["# Engine version test: smaihda v1.9.0 against v1.10.0", "",
          f"Engines from the submodule's history: v1.9.0 at {E['v1.9.0']['commit'][:7]}, v1.10.0 at {E['v1.10.0']['commit'][:7]}. "
          "Changed: a difference above 1e-9, or a printed line whose words differ (the line naming the version set aside).", "",
          "| Case | Compared | Compared items | Changed |", "|---|---|---:|---:|"]
    md += [f"| {c} | {w} | {n} | {k} |" for c, w, n, k in summary]
    md += ["", f"Changes at the printed precision: {len(visible)}." if visible else "", ""]
    for r in report:
        md.append(f"- {r['where']}: {r.get('key', 'line ' + str(r.get('line')))}: {r['old']} -> {r['new']}")
    with open(os.path.join(out, "engine_version_diff.json"), "w", encoding="utf-8") as f:
        json.dump(dict(engines={t: E[t]["commit"] for t, _ in VERSIONS}, summary=summary, changes=report), f, indent=1, ensure_ascii=False)
    with open(os.path.join(out, "engine_version_diff.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    for c, w, n, k in summary:
        print(f"{'PASS' if k == 0 else 'FAIL'} {c}, {w}: {k} of {n} changed between v1.9.0 and v1.10.0")
    for r in report[:40]:
        print(f"   {r['where']}: {r.get('key', 'line ' + str(r.get('line')))}: {r['old']} -> {r['new']}")
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"engine_version/diff_results: {len(report)} changed values or lines, {len(visible)} at the printed precision "
          f"(output in {out})")
    return 1 if visible else 0


if __name__ == "__main__":
    sys.exit(main())
