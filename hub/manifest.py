"""
hub/manifest.py: MANIFEST.sha256 of the toolkit and of an analysis package.

The manifest of the toolkit lists the SHA-256 of every file of the repository that git tracks and of every file of
the engine submodule (engine/), in the format of sha256sum, sorted by path; it does not list itself. At the start of
a run, run_analysis.py checks every file against it, and a file that differs or is missing stops the run (project
instructions: a mismatch stops the chat). Not listed (RECORDS, RECORD_PREFIXES): the records of the build and of the
tests, which are written after the tests have run on the commit that the manifest describes and take no part in a run:
TEST_REPORT.md, docs/build_log.md, and the records of a release under docs/releases/: the task as given, the plan of
STOP A, the report of STOP B, the release notes and the filled release checklist (from v1.5.0, item j: the stops of a
build are committed on its branch). Release checklist of docs/maintenance/: the target commit differs from the tested
commit only in TEST_REPORT.md, the notes and the build log, and the head of the build branch adds the filled checklist,
the report of STOP B and the build log. Since every record that a release adds stays outside the manifest, main remains
valid against it after each release. Every other document,
the procedure of the release, the prompts and the history of v1.0.0 included, is listed (v1.0.1, decision 7).

New in the hub (the VT package carried a MANIFEST.sha256 of its own files, made with sha256sum).

v1.5.0 (item f, decision 4 of the review of STOP A): --tested <SHA> checks the tested commit named, never HEAD, since
on the tag HEAD is the records commit and on main the merge commit. Its tree holds no filled checklist of its own
version (docs/releases/v<VERSION>_checklist.md) and, from the review of STOP B of v1.5.0 (round 2, R1), no report of
STOP B of its own version (docs/releases/v<VERSION>_stop_b.md), since a tested commit made again after a review starts
from the head of the earlier round and leaves out both. The heading of VERSION in its CHANGELOG.md carries the committer
date of the commit in its own time zone (git log -1 --format=%cs <SHA>). It runs as a step of the release
(docs/maintenance/release_checklist.md, step 1) and in the review of STOP B, not in a run of the tests.

Run: python -m hub.manifest --write          (writes MANIFEST.sha256 at the root of the repository)
     python -m hub.manifest --check          (checks it; exit 1 on any difference)
     python -m hub.manifest --tested <SHA>   (checks the tested commit named; exit 1 on a problem)
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "MANIFEST.sha256"
RECORDS = ("TEST_REPORT.md", "docs/build_log.md")
RECORD_PREFIXES = ("docs/releases/",)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def is_record(path):
    """True for a record of the build or of the tests, which the manifest leaves out (RECORDS, RECORD_PREFIXES)."""
    return path in RECORDS or path.startswith(RECORD_PREFIXES)


def tracked(root=ROOT):
    """The files of the repository that git tracks, and those of the engine submodule, as paths from the root."""
    files = subprocess.run(["git", "-C", root, "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines()
    eng = os.path.join(root, "engine")
    sub = subprocess.run(["git", "-C", eng, "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines()
    out = [f for f in files if f != NAME and f != "engine" and not is_record(f)]
    out += [f"engine/{f}" for f in sub]
    return sorted(set(out))


def write(root=ROOT, files=None):
    files = files if files is not None else tracked(root)
    lines = [f"{sha256(os.path.join(root, f))}  {f}" for f in files]
    with open(os.path.join(root, NAME), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    return len(lines)


def check(root=ROOT, manifest=None):
    """Returns (number of files, list of problems). A missing manifest is a problem."""
    path = manifest or os.path.join(root, NAME)
    if not os.path.exists(path):
        return 0, [f"{NAME} not found"]
    probs, n = [], 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            want, rel = line.split("  ", 1)
            n += 1
            p = os.path.join(root, rel)
            if not os.path.exists(p):
                probs.append(f"missing: {rel}")
            elif sha256(p) != want:
                probs.append(f"differs: {rel}")
    return n, probs


def write_package(folder, files):
    """MANIFEST.sha256 of an analysis package: the files given, as paths relative to the folder."""
    lines = [f"{sha256(os.path.join(folder, f))}  {f}" for f in sorted(files)]
    with open(os.path.join(folder, NAME), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    return os.path.join(folder, NAME)


def _git(root, *args):
    return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True)


def tested_problems(sha, root=ROOT):
    """Problems of the tested commit named (v1.5.0, item f): its tree holds the filled checklist or the report of STOP B
    of its own version (round 2 of the review of STOP B of v1.5.0, R1), or the heading of its version in CHANGELOG.md
    does not carry the committer date of the commit in its own time zone.
    Returns (version, CHANGELOG date, committer date, list of problems)."""
    r = _git(root, "rev-parse", "--verify", f"{sha}^{{commit}}")
    if r.returncode != 0:
        return None, None, None, [f"{sha} is not a commit of the repository"]
    full = r.stdout.strip()
    ver = _git(root, "show", f"{full}:VERSION")
    if ver.returncode != 0:
        return None, None, None, [f"{full[:7]} has no VERSION"]
    version = ver.stdout.strip()
    probs = []
    tree = _git(root, "ls-tree", "-r", "--name-only", full).stdout.splitlines()
    own = f"docs/releases/v{version}_checklist.md"
    if own in tree:
        probs.append(f"the tree of {full[:7]} holds {own}, the filled checklist of its own version: the tested commit "
                     "is made before the checklist (docs/maintenance/release_checklist.md, step 1)")
    own_b = f"docs/releases/v{version}_stop_b.md"
    if own_b in tree:
        probs.append(f"the tree of {full[:7]} holds {own_b}, the report of STOP B of its own version: a tested commit "
                     "made again after a review leaves out the checklist and the report of STOP B of the earlier round "
                     "(docs/maintenance/release_checklist.md, step 1)")
    committed = _git(root, "log", "-1", "--format=%cs", full).stdout.strip()
    log = _git(root, "show", f"{full}:CHANGELOG.md")
    m = re.search(rf"^## v{re.escape(version)} \((\d{{4}}-\d{{2}}-\d{{2}})\)\s*$", log.stdout, re.M) if log.returncode == 0 else None
    dated = m.group(1) if m else None
    if dated is None:
        probs.append(f"CHANGELOG.md of {full[:7]} has no heading '## v{version} (<date>)'")
    elif dated != committed:
        probs.append(f"CHANGELOG.md of {full[:7]} dates v{version} {dated}, but the commit was made on {committed} "
                     "(a tested commit made again after a review updates the date of its entry)")
    return version, dated, committed, probs


def main(argv=None):
    ap = argparse.ArgumentParser(description="MANIFEST.sha256 of the toolkit")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    g.add_argument("--tested", metavar="SHA", help="check the tested commit named (v1.5.0, item f)")
    a = ap.parse_args(argv)
    if a.write:
        print(f"{NAME}: {write()} files")
        return 0
    if a.tested:
        version, dated, committed, probs = tested_problems(a.tested)
        for x in probs:
            print(x)
        print(f"tested commit {a.tested}: v{version}, CHANGELOG {dated}, committed {committed}, {len(probs)} problems")
        return 1 if probs else 0
    n, probs = check()
    for x in probs:
        print(x)
    print(f"{NAME}: {n} files, {len(probs)} problems")
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
