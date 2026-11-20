"""
hub/r_twin/run.py: runs the R twin (hub/r_twin/run_r.R) on the stratum table of each outcome.

New in the hub. In the VT package the R wrapper SI-4_run_R_VT.R was run by hand
(Rscript SI-4_run_R_VT.R) on fixed tables beside it. Here the tables, the settings and the output
files come from the locked spec, and the call is made from Python so that run_analysis.py can run
the whole chain. The R engine is the pinned submodule, engine/r/S3_File_smaihda_R.R.

The run stops if the spec is not locked or was changed after locking, if engine/ is not at the
engine commit recorded at locking, or if Rscript fails. SMAIHDA_B is removed from the environment of
Rscript, since the engine would read it in place of B.

Run: python -m hub.r_twin.run --spec <spec.yaml> --out <folder>
"""
import argparse
import os
import subprocess
import sys

from hub import run_engine, spec as specmod

HUB_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WRAPPER = os.path.join(HUB_ROOT, "hub", "r_twin", "run_r.R")
PINNED_R_ENGINE = os.path.join(HUB_ROOT, "engine", "r", "S3_File_smaihda_R.R")


class RTwinError(Exception):
    pass


def r_version():
    try:
        return subprocess.check_output(["Rscript", "-e", "cat(as.character(getRversion()))"], text=True).strip()
    except Exception:
        return None


def run(spec_path, outdir, engine_dir=None):
    spec = specmod.load(spec_path)
    lock = specmod.check_lock(spec_path, outdir if os.path.exists(specmod.lock_path(spec_path, outdir)) else None)
    engine = os.path.join(os.path.abspath(engine_dir), "S3_File_smaihda_R.R") if engine_dir else PINNED_R_ENGINE
    if engine_dir is None:
        commit = specmod.git_commit(os.path.join(HUB_ROOT, "engine"))
        if commit != lock.get("engine_commit"):
            raise RTwinError(f"engine/ is at {commit}, the spec was locked with engine {lock.get('engine_commit')}")
    st = spec["settings"]
    pid = spec["id"]
    files = dict(output=os.path.join(outdir, f"{pid}_R_output.txt"),
                 point_estimates=os.path.join(outdir, f"{pid}_R_point_estimates.csv"))
    cmd = ["Rscript", WRAPPER, engine, files["output"], files["point_estimates"],
           str(int(st["minn"])), str(int(st["B"])), str(int(st["seed"]))]
    for o in spec["outcomes"]:
        t = run_engine.table_path(spec, outdir, o["alias"])
        if not os.path.exists(t):
            raise RTwinError(f"stratum table not found: {t} (run hub/build_strata.py first)")
        cmd += [o["alias"], t]
    env = {k: v for k, v in os.environ.items() if k != "SMAIHDA_B"}
    p = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if p.returncode != 0:
        raise RTwinError(f"Rscript failed ({p.returncode}): {p.stderr.strip()[-2000:]}")
    info = dict(engine=os.path.relpath(engine, HUB_ROOT) if engine.startswith(HUB_ROOT) else engine,
                engine_sha256=specmod.sha256_file(engine), R=r_version())
    return spec, info, files


def main(argv=None):
    ap = argparse.ArgumentParser(description="R twin on the stratum table of each outcome")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        _, _, files = run(a.spec, a.out)
    except (RTwinError, specmod.SpecError) as e:
        print(f"STOP: {e}", file=sys.stderr)
        return 1
    for k, v in files.items():
        print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
