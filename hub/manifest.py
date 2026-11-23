"""
hub/manifest.py: MANIFEST.sha256 of the toolkit and of an analysis package.

The manifest of the toolkit lists the SHA-256 of every file of the repository that git tracks and of every file of
the engine submodule (engine/), in the format of sha256sum, sorted by path; it does not list itself. At the start of
a run, run_analysis.py checks every file against it, and a file that differs or is missing stops the run (project
instructions: a mismatch stops the chat). Not listed (RECORDS, RECORD_PREFIXES): the records of the build and of the
tests, which are written after the tests have run on the commit that the manifest describes and take no part in a run:
TEST_REPORT.md, docs/build_log.md, and the release notes and filled release checklists under docs/releases/ (release
checklist of docs/maintenance/: the target commit differs from the tested commit only in TEST_REPORT.md, the notes and
the build log, and the head of the build branch adds the filled checklist and the build log). Since every record that
a release adds stays outside the manifest, main remains valid against it after each release. Every other document,
the procedure of the release, the prompts and the history of v1.0.0 included, is listed (v1.0.1, decision 7).

New in the hub (the VT package carried a MANIFEST.sha256 of its own files, made with sha256sum).

Run: python -m hub.manifest --write     (writes MANIFEST.sha256 at the root of the repository)
     python -m hub.manifest --check     (checks it; exit 1 on any difference)
"""
import argparse
import hashlib
import os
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


def main(argv=None):
    ap = argparse.ArgumentParser(description="MANIFEST.sha256 of the toolkit")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if a.write:
        print(f"{NAME}: {write()} files")
        return 0
    n, probs = check()
    for x in probs:
        print(x)
    print(f"{NAME}: {n} files, {len(probs)} problems")
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
