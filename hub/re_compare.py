"""
hub/re_compare.py: runs hub/re_compare.R, the random-effects comparison of compare_re() (level publication).

New in the hub. In the VT package SI-4b_run_RE_VT.R was run by hand beside its tables. Here the tables, the words of
the area and the output files come from the locked spec, so that run_analysis.py can run the whole chain.
compare_re() is SI-4b_compare_re_R.R of the ESS S1 File, used unchanged from hub/third_party/; its SHA-256
is recorded with the outputs. The run stops if the spec is not locked or was changed after locking, or if Rscript
fails.

v1.5.0 (task item c; D2 of the plan): with one grouping only the level of the cells runs, with one random effect over the
groups (keys re.strata.*); the level of the area does not run (in design areas it is the same model, in design strata
lme4 refuses one grouping level).

Outputs: <ID>_RE_output.txt (the printed comparison), <ID>_RE_summary.csv, <ID>_RE_strata.csv.
Run: python -m hub.re_compare --spec <spec.yaml> --out <folder>
"""
import argparse
import json
import os
import subprocess
import sys

from hub import run_engine, spec as specmod

HUB_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNNER = os.path.join(HUB_ROOT, "hub", "re_compare.R")
COMPARE_RE = os.path.join(HUB_ROOT, "hub", "third_party", "SI-4b_compare_re_R.R")
NAGQ = 7


class RECompareError(Exception):
    pass


def cells_heading(spec):
    """v1.5.0 (D2): the heading of the cells in the printed comparison, "A-SD STRATA" in two_level, the groups with one
    grouping ("REGIONS", "STRATA"), the level at which compare_re() runs alone there."""
    return "A-SD STRATA" if not specmod.one_grouping(spec) else specmod.group_words(spec)[1].upper()


def run(spec_path, outdir):
    spec = specmod.load(spec_path)
    lock = specmod.check_lock(spec_path, outdir if os.path.exists(specmod.lock_path(spec_path, outdir)) else None)
    pid = spec["id"]
    files = dict(output=os.path.join(outdir, f"{pid}_RE_output.txt"), summary=os.path.join(outdir, f"{pid}_RE_summary.csv"),
                 strata=os.path.join(outdir, f"{pid}_RE_strata.csv"), info=os.path.join(outdir, f"{pid}_RE_info.json"))
    cmd = ["Rscript", RUNNER, COMPARE_RE, files["output"], files["summary"], files["strata"], spec["area"]["label"],
           spec["area"]["plural"], str(len(spec["area"]["categories"])), str(NAGQ),
           "stratum" if specmod.one_grouping(spec) else "stratum,country", cells_heading(spec)]                # v1.5.0
    for o in spec["outcomes"]:
        t = run_engine.table_path(spec, outdir, o["alias"])
        if not os.path.exists(t):
            raise RECompareError(f"stratum table not found: {t}")
        cmd += [o["alias"], t]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RECompareError(f"Rscript failed ({p.returncode}): {p.stderr.strip()[-2000:]}")
    with open(files["info"], "w", encoding="utf-8") as f:
        json.dump(dict(compare_re=os.path.relpath(COMPARE_RE, HUB_ROOT), compare_re_sha256=specmod.sha256_file(COMPARE_RE),
                       nAGQ=NAGQ, spec_sha256=lock["spec_sha256"]), f, indent=1)
    return spec, files


def main(argv=None):
    ap = argparse.ArgumentParser(description="Random-effects comparison (level publication)")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        _, files = run(a.spec, a.out)
    except (RECompareError, specmod.SpecError) as e:
        print(f"STOP: {e}", file=sys.stderr)
        return 1
    for k, v in files.items():
        print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
