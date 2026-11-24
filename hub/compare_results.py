"""
hub/compare_results.py: compares two locked results files, so that every review checks a rerun the same way.

New in v1.3.0 (V2 of the task of 2026-11-24; item 5 of Johan's request "A review prompt for analysis chats"). It
replaces the script of the temporary review prompt of 2026-11-24. It reports:
  - the keys found in one file only;
  - the scalars that differ, by any of their fields (value, interval, unit, source);
  - the arrays: equal, or the names of the arrays that differ;
  - the metadata that differ, with the two fields that may differ named (meta.created and meta.spec.locked_at, the
    times of creation and locking) and every other difference reported.
Exit status 0 when the files differ in nothing but those two fields, 1 otherwise. No number of the results is printed:
a difference is named by its key, and its two values are shown only with --values, for a review that must show it.

Run: python -m hub.compare_results <a>_results_locked.json <b>_results_locked.json [--values]
"""
import argparse
import json
import sys

ALLOWED_META = ("created", "spec.locked_at")


def _flat(d, prefix=""):
    out = {}
    for k, v in d.items():
        p = f"{prefix}{k}"
        if isinstance(v, dict):
            out.update(_flat(v, p + "."))
        else:
            out[p] = v
    return out


def compare(a, b):
    """Returns (differences, lines): the number of differences beyond the allowed metadata, and the report."""
    out, n = [], 0
    sa, sb = a.get("scalars", {}), b.get("scalars", {})
    only = sorted(set(sa) ^ set(sb))
    out.append(f"keys in one file only: {len(only)}")
    out += [f"   {k} (only in {'the first' if k in sa else 'the second'} file)" for k in only]
    diff = sorted(k for k in set(sa) & set(sb) if sa[k] != sb[k])
    out.append(f"scalars that differ: {len(diff)} of {len(set(sa) & set(sb))}")
    out += [f"   {k}" for k in diff]
    aa, ab = a.get("arrays", {}), b.get("arrays", {})
    adiff = sorted(k for k in set(aa) | set(ab) if aa.get(k) != ab.get(k))
    out.append("arrays equal: " + ("yes" if not adiff else f"no, {len(adiff)} differ"))
    out += [f"   {k}" for k in adiff]
    ma, mb = _flat(a.get("meta", {})), _flat(b.get("meta", {}))
    mdiff = sorted(k for k in set(ma) | set(mb) if ma.get(k) != mb.get(k))
    allowed = [k for k in mdiff if k in ALLOWED_META]
    other = [k for k in mdiff if k not in ALLOWED_META]
    out.append(f"metadata that differ: {len(mdiff)}; allowed to differ: {', '.join(allowed) or 'none'}; "
               f"other: {', '.join(other) or 'none'}")
    n = len(only) + len(diff) + len(adiff) + len(other)
    out.append("RESULT: " + ("EQUAL" if n == 0 else f"DIFFERENT ({n})")
               + " (the times of creation and locking may differ)")
    return n, out, dict(only=only, scalars=diff, arrays=adiff, meta=other, ma=ma, mb=mb, sa=sa, sb=sb)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Compares two locked results files")
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--values", action="store_true", help="also print the two values of each scalar and metadata field "
                                                          "that differs")
    x = ap.parse_args(argv)
    with open(x.a, encoding="utf-8") as f:
        a = json.load(f)
    with open(x.b, encoding="utf-8") as f:
        b = json.load(f)
    n, lines, d = compare(a, b)
    print("\n".join(lines))
    if x.values:
        for k in d["scalars"]:
            print(f"   {k}: {d['sa'][k].get('value')!r} | {d['sb'][k].get('value')!r}")
        for k in d["meta"]:
            print(f"   meta.{k}: {d['ma'].get(k)!r} | {d['mb'].get(k)!r}")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
