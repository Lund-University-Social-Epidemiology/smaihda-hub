"""
hub/write_with_keys.py: renders a passage written with keys and appends its rows to the keys file.

A passage is drafted with every number as {key|spec} (hub/keys.py). This program writes the passage with the values
of the locked file and appends one row per key to the keys file: key, spec, written, section, and as context up to 60
characters of the passage before the value. The analyst notes of the full report are written this way in stage 3, and
so is any passage of a writing project that draws on the package. When a passage replaces text, the rows of the
replaced text are removed from the keys file; hub/check_report.py then fails on any row whose number is no longer in
the text.

Starts from write_with_keys_VT.py of the VT tools (carried over through a chat, a source for generalisation).
Adaptations: W1. the locked file is given (--results) in place of the package root, and render() is that of
hub/keys.py; W2. the rendering is also a function, render_passage(), used by the report programs.
Unchanged: the rows and their columns, the context of 60 characters, and the append to an existing keys file.

Usage: python -m hub.write_with_keys --results <ID>_results_locked.json --passage <draft.md> --section <name>
       --keys <ID>_keys.csv --out <rendered.md>
"""
import argparse
import csv
import os
import sys

from hub import keys as K

FIELDS = ["key", "spec", "written", "section", "context"]


def render_passage(R, src, section):
    """Returns (text, rows)."""
    out, rows, last = [], [], 0
    for m in K.KEY.finditer(src):
        written, _ = R.render(m.group(1), m.group(2))
        out.append(src[last:m.start()])
        so_far = "".join(out)
        rows.append({"key": m.group(1), "spec": m.group(2), "written": written, "section": section,
                     "context": so_far[-60:].replace("\n", " ").strip()})
        out.append(written)
        last = m.end()
    out.append(src[last:])
    return "".join(out), rows


def append_rows(path, rows):
    new = not os.path.exists(path)
    with open(path, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerows(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Renders a passage written with keys")
    for x in ("--results", "--passage", "--section", "--keys", "--out"):
        ap.add_argument(x, required=True)
    a = ap.parse_args(argv)
    R = K.load(a.results)
    with open(a.passage, encoding="utf-8") as f:
        src = f.read()
    text, rows = render_passage(R, src, a.section)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(text)
    append_rows(a.keys, rows)
    print(f"{len(rows)} keys rendered into {a.out} and added to {a.keys}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
