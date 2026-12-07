"""
hub/review_bundle.py: the files that the review of an analysis reads, gathered in one folder with their SHA-256
(v1.6.0, 4.6; chat 2, h; D13).

The review of an analysis checks the specification and the package against the data, the source and the decisions of
the requester (docs/maintenance/analysis_review_prompt.md). The analysis chat gathers what it reads with

  python -m hub.review_bundle --spec <locked or stage-1 specification> --out <folder> [--request <file>]
                              [--decisions <file>] [--stage1 <folder>] [--run <folder> ...]

and sends the folder for the review. The bundle holds:
  analysis/           the specification given, its lock where one stands beside it, and every file that it names
                      (source.files, source.documents, a profile file given by its path, and of source.pdf_table the
                      PDF, the table profile given by its path and the record of the extraction), at the paths that the
                      specification gives, so that stage1 and the run can be repeated in the folder; a file named by an
                      absolute path is copied by its name, and BUNDLE.md says so
  approved_profiles/  the approved table profile of profiles/tables/ that source.pdf_table names, for comparison
  stage1/             of the folder of stage 1, the draft specification and the data report (and the image of the
                      published table where there is one)
  request/, decisions/  the request and the decisions file
  runs/<n>_<folder>/  each locked run of the analysis given, in the order given
  BUNDLE.md           what was gathered and from where (paths only, no value of the data or of a result)
  MANIFEST.sha256     the SHA-256 of every other file, in the format of sha256sum, so that `sha256sum -c
                      MANIFEST.sha256` in the folder verifies it

The command stops, and writes nothing, on a file that the specification names and that is missing, a request or a
decisions file given and missing, a folder of stage 1 without its draft or its data report, a run folder without the
lock of a specification, and an output folder that exists and is not empty. It reads the data only to copy them; it
computes nothing.

Run: python -m hub.review_bundle --spec <spec.yaml> --out <folder> [--request <file>] [--decisions <file>]
     [--stage1 <folder>] [--run <folder> ...]
"""
import argparse
import hashlib
import os
import shutil
import sys

import yaml


class BundleError(Exception):
    pass


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def named_files(spec, base):
    """(field, path as the specification gives it, file on disk) of each file that the specification names."""
    from hub import pdf_table as PT, profile as profmod
    src = spec.get("source") or {}
    out = []
    for i, f in enumerate(src.get("files") or []):
        out.append((f"source.files[{i}].path", f.get("path"), None))
    for i, d in enumerate(src.get("documents") or []):
        if isinstance(d, dict):
            out.append((f"source.documents[{i}].path", d.get("path"), None))
    if src.get("profile") is not None and profmod.is_path(src["profile"]):
        out.append(("source.profile", src["profile"], None))
    pt = src.get("pdf_table")
    if isinstance(pt, dict):
        out.append(("source.pdf_table.pdf", pt.get("pdf"), None))
        out.append(("source.pdf_table.record", pt.get("record"), None))
        if pt.get("profile") is not None:
            if profmod.is_path(pt["profile"]):
                out.append(("source.pdf_table.profile", pt["profile"], None))
            else:
                try:
                    out.append(("source.pdf_table.profile (approved)", pt["profile"],
                                PT.resolve_profile(pt["profile"], base)))
                except PT.PdfTableError as e:
                    raise BundleError(f"source.pdf_table.profile: {e}")
    res = []
    for field, given, disk in out:
        if not given:
            raise BundleError(f"{field}: no path given")
        disk = disk or (given if os.path.isabs(given) else os.path.normpath(os.path.join(base, given)))
        res.append((field, str(given), disk))
    return res


def plan(spec_path, request=None, decisions=None, stage1=None, runs=()):
    """The copies to make, [(source, path in the bundle, group, note)], or BundleError naming every file missing."""
    if not os.path.isfile(spec_path):
        raise BundleError(f"the specification {spec_path} is missing")
    with open(spec_path, encoding="utf-8") as f:
        spec = yaml.safe_load(f) or {}
    base = os.path.dirname(os.path.abspath(spec_path))
    copies, missing = [], []
    copies.append((spec_path, os.path.join("analysis", os.path.basename(spec_path)), "analysis", "the specification given"))
    lock = os.path.splitext(spec_path)[0] + ".lock.json"
    if os.path.isfile(lock):
        copies.append((lock, os.path.join("analysis", os.path.basename(lock)), "analysis", "its lock"))
    for field, given, disk in named_files(spec, base):
        if not os.path.isfile(disk):
            missing.append(f"{field}: {given} (looked for {disk})")
            continue
        if field.endswith("(approved)"):
            copies.append((disk, os.path.join("approved_profiles", os.path.basename(disk)), "approved", field))
        elif os.path.isabs(given) or os.path.normpath(given).startswith(".."):
            copies.append((disk, os.path.join("analysis", os.path.basename(disk)), "analysis",
                           f"{field}, named by the path {given}, copied by its name"))
        else:
            copies.append((disk, os.path.join("analysis", os.path.normpath(given)), "analysis", field))
    for what, p, folder in (("the request", request, "request"), ("the decisions file", decisions, "decisions")):
        if p is None:
            continue
        if not os.path.isfile(p):
            missing.append(f"{what}: {p}")
        else:
            copies.append((p, os.path.join(folder, os.path.basename(p)), folder, what))
    if stage1 is not None:
        sid = spec.get("id", "<ID>")
        want = [f"{sid}_spec_draft.yaml", f"{sid}_data_report.md"]
        opt = [f"{sid}_data_report.json", f"{sid}_published_table.png"]
        if not os.path.isdir(stage1):
            missing.append(f"the folder of stage 1: {stage1}")
        else:
            for n in want:
                if not os.path.isfile(os.path.join(stage1, n)):
                    missing.append(f"the folder of stage 1: {n} missing in {stage1}")
            for n in want + opt:
                if os.path.isfile(os.path.join(stage1, n)):
                    copies.append((os.path.join(stage1, n), os.path.join("stage1", n), "stage1", "stage 1"))
    for i, r in enumerate(runs, 1):
        if not os.path.isdir(r):
            missing.append(f"the run folder {r}")
            continue
        files = sorted(os.path.relpath(os.path.join(d, f), r) for d, _, fs in os.walk(r) for f in fs)
        if not any(f.endswith(".lock.json") for f in files):
            missing.append(f"the run folder {r}: no lock of a specification (*.lock.json), so not a locked run")
            continue
        dest = f"{i}_{os.path.basename(os.path.normpath(r))}"
        for f in files:
            copies.append((os.path.join(r, f), os.path.join("runs", dest, f), "runs", f"run {i}"))
    if missing:
        raise BundleError(f"{len(missing)} file(s) missing, and nothing is written: " + "; ".join(missing))
    dests = [c[1] for c in copies]
    dup = sorted({d for d in dests if dests.count(d) > 1})
    if dup:
        raise BundleError(f"two files would be copied to the same place in the bundle: {', '.join(dup)}")
    return spec, copies


def build(spec_path, out, request=None, decisions=None, stage1=None, runs=()):
    """Gathers the bundle; returns the list of files written with their SHA-256. Raises BundleError."""
    spec, copies = plan(spec_path, request, decisions, stage1, runs)
    if os.path.exists(out) and (not os.path.isdir(out) or os.listdir(out)):
        raise BundleError(f"the output folder {out} exists and is not empty")
    os.makedirs(out, exist_ok=True)
    for src, dest, _, _ in copies:
        d = os.path.join(out, dest)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(src, d)
    lines = [f"# Review bundle of {spec.get('id', 'the analysis')}", "",
             "Gathered by `python -m hub.review_bundle` for the review of the analysis "
             "(`docs/maintenance/analysis_review_prompt.md`). Each file is listed with where it came from; "
             "`sha256sum -c MANIFEST.sha256` in this folder verifies them.", "",
             "| File in the bundle | From | What |", "|---|---|---|"]
    for src, dest, _, note in copies:
        lines.append(f"| `{dest.replace(os.sep, '/')}` | `{os.path.abspath(src)}` | {note} |")
    with open(os.path.join(out, "BUNDLE.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    rows = []
    for d, _, fs in os.walk(out):
        for f in fs:
            rel = os.path.relpath(os.path.join(d, f), out).replace(os.sep, "/")
            if rel != "MANIFEST.sha256":
                rows.append((rel, sha256_file(os.path.join(d, f))))
    rows.sort()
    with open(os.path.join(out, "MANIFEST.sha256"), "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(f"{h}  {rel}\n" for rel, h in rows))
    return rows


def verify(folder):
    """The problems of the manifest of a bundle: a file listed and changed or missing, or a file not listed."""
    probs, listed = [], set()
    with open(os.path.join(folder, "MANIFEST.sha256"), encoding="utf-8") as f:
        for line in f:
            h, rel = line.rstrip("\n").split("  ", 1)
            listed.add(rel)
            p = os.path.join(folder, rel)
            if not os.path.isfile(p):
                probs.append(f"{rel}: missing")
            elif sha256_file(p) != h:
                probs.append(f"{rel}: SHA-256 differs")
    for d, _, fs in os.walk(folder):
        for f in fs:
            rel = os.path.relpath(os.path.join(d, f), folder).replace(os.sep, "/")
            if rel != "MANIFEST.sha256" and rel not in listed:
                probs.append(f"{rel}: not in the manifest")
    return probs


def main(argv=None):
    ap = argparse.ArgumentParser(description="The files that the review of an analysis reads, with their SHA-256")
    ap.add_argument("--spec", required=True, help="the locked specification, or the one given to stage1")
    ap.add_argument("--out", required=True, help="a new folder for the bundle")
    ap.add_argument("--request", help="the request (the Word form, or the answers)")
    ap.add_argument("--decisions", help="the decisions file")
    ap.add_argument("--stage1", help="the folder of stage 1 (the draft and the data report)")
    ap.add_argument("--run", action="append", default=[], help="a folder of a locked run; may be given more than once")
    a = ap.parse_args(argv)
    try:
        rows = build(a.spec, a.out, a.request, a.decisions, a.stage1, a.run)
    except BundleError as e:
        print(f"STOP: {e}", file=sys.stderr)
        return 1
    print(f"{len(rows)} files gathered in {a.out}, with BUNDLE.md and MANIFEST.sha256")
    return 0


if __name__ == "__main__":
    sys.exit(main())
