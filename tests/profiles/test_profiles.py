"""
Source profiles that travel with an analysis, and Excel as well as CSV for long tables (v1.1.0, item 5 of the task of
2026-11-23; hub/profile.py, hub/ingest.py read_table(), hub/spec.py V12).

1. Schema: every profile of profiles/ passes the schema of hub/profile.py (clean control; five from v1.2.0).
2. Excel twin: the long table of the second structure (tests/synthetic/data/second_long.csv) is written as an Excel
   workbook, on a sheet "Tabell 1" with a title row above the column names (header_row 2), and read with a profile file
   given by its path from the folder of the spec (a copy of profiles/long_table.yaml with format xlsx, sheet and
   header_row). Run at level standard, its locked results equal those of its CSV twin read with long_table, every scalar
   but the name of the source file (build.source_title) and every array; the lock and meta.profile of the locked results hold the SHA-256 of the profile file; the package
   holds the profile file beside the spec; inspect reads the workbook with the profile file.
3. Planted errors, each with a clean control:
   a. the profile file changed after locking: check_lock() stops and names the profile and both SHA-256 (the unchanged
      profile passes);
   b. a profile file without its field codes: the spec is refused, and the refusal names codes (the complete profile
      file loads);
   c. a profile file with a field that is not of the schema (script: convert.py): refused, since a profile is
      declarative;
   d. a profile file whose layout gives a delimiter for an Excel file: refused, naming layout.delimiter.
Run: python tests/profiles/test_profiles.py [--out <folder>]
"""
import argparse
import contextlib
import copy
import csv
import io
import json
import os
import shutil
import sys
import tempfile
import zipfile

import openpyxl
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
import run_analysis  # noqa: E402
from hub import profile as profmod, spec as specmod  # noqa: E402

LONG = os.path.join(ROOT, "tests", "synthetic", "second_long.yaml")
CSV = os.path.join(ROOT, "tests", "synthetic", "data", "second_long.csv")


def write_xlsx(src, dst):
    """The CSV as a workbook: a title row, then the column names, then the rows; counts as numbers, codes as text."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Tabell 1"
    ws.append(["Synthetic long table of the hub tests, as an Excel workbook"])
    with open(src, newline="", encoding="utf-8-sig") as f:
        for i, row in enumerate(csv.reader(f)):
            ws.append(row if i == 0 else [int(x) if x.lstrip("-").isdigit() else x for x in row])
    ws2 = wb.create_sheet("Notes")
    ws2.append(["X: masked; ..: not reported"])
    wb.save(dst)


def specs(d):
    """The CSV spec (profile long_table) and the Excel spec (a profile file beside it), at level standard, in d."""
    with open(LONG, encoding="utf-8") as f:
        base = yaml.safe_load(f)
    base["level"] = "standard"
    base["purpose"] = "Test of the source profiles: a long table read from CSV and from Excel."
    csv_spec = copy.deepcopy(base)
    csv_spec["source"]["files"] = [dict(path=CSV, sha256=specmod.sha256_file(CSV))]
    with open(os.path.join(ROOT, "profiles", "long_table.yaml"), encoding="utf-8") as f:
        prof = yaml.safe_load(f)
    prof["profile"] = "second_long_xlsx"
    prof["description"] = "The long table of the second structure as an Excel workbook, sheet Tabell 1, a title row above the column names"
    prof["publisher"] = "the hub tests"
    prof["layout"] = dict(format="xlsx", sheet="Tabell 1", header_row=2)
    with open(os.path.join(d, "second_long_xlsx.yaml"), "w", encoding="utf-8") as f:
        yaml.safe_dump(prof, f, sort_keys=False, allow_unicode=True)
    xl = os.path.join(d, "second_long.xlsx")
    write_xlsx(CSV, xl)
    xl_spec = copy.deepcopy(base)
    xl_spec["source"]["profile"] = "second_long_xlsx.yaml"
    xl_spec["source"]["files"] = [dict(path="second_long.xlsx", sha256=specmod.sha256_file(xl))]
    out = {}
    for name, sp in (("csv", csv_spec), ("xlsx", xl_spec)):
        p = os.path.join(d, f"spec_{name}.yaml")
        with open(p, "w", encoding="utf-8") as f:
            yaml.safe_dump(sp, f, sort_keys=False, allow_unicode=True)
        out[name] = p
    return out, prof


def refused_profile(d, name, change):
    """A copy of the Excel spec in a folder of its own with a changed profile file; the refusal of specmod.load()."""
    dd = os.path.join(d, name)
    os.makedirs(dd, exist_ok=True)
    for fn in ("spec_xlsx.yaml", "second_long.xlsx"):
        shutil.copy(os.path.join(d, fn), os.path.join(dd, fn))
    with open(os.path.join(d, "second_long_xlsx.yaml"), encoding="utf-8") as f:
        p = yaml.safe_load(f)
    change(p)
    with open(os.path.join(dd, "second_long_xlsx.yaml"), "w", encoding="utf-8") as f:
        yaml.safe_dump(p, f, sort_keys=False, allow_unicode=True)
    try:
        specmod.load(os.path.join(dd, "spec_xlsx.yaml"))
        return None
    except specmod.SpecError as e:
        return str(e)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="profiles_")
    os.makedirs(out, exist_ok=True)
    res = []
    chk = lambda name, ok, d="": res.append((name, bool(ok), d))

    # 1. the schema
    bad = {n: profmod.validate(yaml.safe_load(open(os.path.join(ROOT, "profiles", f"{n}.yaml"), encoding="utf-8")), n)
           for n in sorted(f[:-5] for f in os.listdir(os.path.join(ROOT, "profiles")) if f.endswith(".yaml"))}
    chk(f"schema: the {len(bad)} profiles of profiles/ pass the schema of hub/profile.py (clean control)",
        not any(bad.values()), str({k: v for k, v in bad.items() if v}))

    # 2. the Excel twin
    d = os.path.join(out, "specs")
    os.makedirs(d, exist_ok=True)
    sp, prof = specs(d)
    runs = {}
    for name, p in sp.items():
        o = os.path.join(out, f"run_{name}")
        try:
            run_analysis.run(p, o, pdf=False, package=True, skip_manifest=True)
            spec = specmod.load(p)
            with open(os.path.join(o, f"{spec['id']}_results_locked.json"), encoding="utf-8") as f:
                runs[name] = (o, spec, json.load(f))
        except Exception as e:                                       # noqa: BLE001
            chk(f"{name}: the run passes every check", False, f"{type(e).__name__}: {str(e)[:300]}")
    if len(runs) == 2:
        (oc, spc, rc), (ox, spx, rx) = runs["csv"], runs["xlsx"]
        ds = [k for k in set(rc["scalars"]) | set(rx["scalars"])
              if k != "build.source_title" and rc["scalars"].get(k) != rx["scalars"].get(k)]
        chk(f"Excel twin: the {len(rc['scalars']) - 1} scalars of the locked results other than build.source_title (the name "
            f"of the source file) equal those of the CSV twin", not ds, str(ds[:5]))
        chk("Excel twin: build.source_title is the name of each source file (second_long.csv, second_long.xlsx)",
            rc["scalars"]["build.source_title"]["value"] == "second_long.csv"
            and rx["scalars"]["build.source_title"]["value"] == "second_long.xlsx")
        da = [k for k in set(rc["arrays"]) | set(rx["arrays"]) if rc["arrays"].get(k) != rx["arrays"].get(k)]
        chk(f"Excel twin: the {len(rc['arrays'])} arrays of the locked results equal those of the CSV twin", not da, str(da[:5]))
        pf = os.path.join(d, "second_long_xlsx.yaml")
        sha = profmod.sha256(pf)
        with open(specmod.lock_path(sp["xlsx"], ox), encoding="utf-8") as f:
            lock = json.load(f)
        chk("lock: the lock of the Excel spec holds the SHA-256 of the profile file",
            lock.get("profile", {}).get("sha256") == sha and lock["profile"]["from_path"], str(lock.get("profile")))
        chk("provenance: meta.profile of the locked results holds the profile file and its SHA-256",
            rx["meta"].get("profile", {}).get("sha256") == sha and rx["meta"]["profile"]["file"] == "second_long_xlsx.yaml",
            str(rx["meta"].get("profile")))
        chk("provenance: meta.profile of the CSV twin names the profile long_table of profiles/ and its SHA-256",
            rc["meta"].get("profile", {}).get("sha256") == profmod.sha256(os.path.join(ROOT, "profiles", "long_table.yaml"))
            and rc["meta"]["profile"]["from_path"] is False, str(rc["meta"].get("profile")))
        z = os.path.join(ox, f"{spx['id']}_package.zip")
        names = zipfile.ZipFile(z).namelist() if os.path.exists(z) else []
        inpkg = [n for n in names if n.endswith("/second_long_xlsx.yaml")]
        same = bool(inpkg) and zipfile.ZipFile(z).read(inpkg[0]) == open(pf, "rb").read()
        chk("package: the profile file is in the package beside the spec, byte for byte", same, str(inpkg))
        zc = os.path.join(oc, f"{spc['id']}_package.zip")
        chk("package: the CSV twin, read with a profile of profiles/, carries no profile file",
            os.path.exists(zc) and not any(n.endswith(".yaml") and "long_table" in n for n in zipfile.ZipFile(zc).namelist()))
        # 3a. the profile changed after locking
        try:
            specmod.check_lock(sp["xlsx"], ox)
            chk("lock, clean control: the unchanged profile file passes check_lock()", True)
        except specmod.SpecError as e:
            chk("lock, clean control: the unchanged profile file passes check_lock()", False, str(e))
        keep = open(pf, "rb").read()
        try:
            with open(pf, "a", encoding="utf-8") as f:
                f.write("# changed after locking\n")
            try:
                specmod.check_lock(sp["xlsx"], ox)
                chk("PLANTED: a profile file changed after locking stops the run", False, "passed")
            except specmod.SpecError as e:
                chk("PLANTED: a profile file changed after locking stops the run, naming the profile and both SHA-256",
                    "second_long_xlsx.yaml was changed after locking" in str(e) and sha in str(e), str(e)[:200])
        finally:
            with open(pf, "wb") as f:
                f.write(keep)
    # inspect
    buf = io.StringIO()
    cwd = os.getcwd()
    try:
        os.chdir(d)
        with contextlib.redirect_stdout(buf):
            run_analysis.inspect("second_long.xlsx", "second_long_xlsx.yaml")
    finally:
        os.chdir(cwd)
    chk("inspect: the workbook is read with the profile file (640 rows, 7 columns, the columns of the CSV)",
        "640 rows, 7 columns" in buf.getvalue() and "  area: 'Area B'" in buf.getvalue(), buf.getvalue()[:200])
    # 3b to 3d: refused profiles, each naming its field
    try:
        specmod.load(sp["xlsx"])
        chk("schema, clean control: the complete profile file loads with the spec", True)
    except specmod.SpecError as e:
        chk("schema, clean control: the complete profile file loads with the spec", False, str(e)[:200])
    m = refused_profile(d, "no_codes", lambda p: p.pop("codes"))
    chk("PLANTED: a profile file without codes is refused, naming the field codes",
        m is not None and "the field codes is missing" in m and "Question for the user" in m, str(m)[:200])
    m = refused_profile(d, "script", lambda p: p.update(script="convert.py"))
    chk("PLANTED: a profile file with a field outside the schema (script: convert.py) is refused",
        m is not None and "unknown field(s) ['script']" in m, str(m)[:200])
    m = refused_profile(d, "delimiter", lambda p: p["layout"].update(delimiter=";"))
    chk("PLANTED: a profile file with a delimiter for an Excel file is refused, naming layout.delimiter",
        m is not None and "layout.delimiter" in m, str(m)[:200])
    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, dd in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + dd if dd and not ok else ''}")
    print(f"profiles/test_profiles: {n_ok} of {len(res)} checks passed (output in {out})")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
