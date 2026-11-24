"""
hub/check_numbers.py: the number check. Every number token of a generated text (tables, captions, the report sheet,
the full report) must be a formatted value of the locked results file (scalars with their intervals, every value of
the arrays and of the metadata, as stored and times 100) or a constant on the allow-list.

Starts from lib/check_numbers.py (VT package v1.9.1).

Adaptations (each change from the VT program):
  N1. The locked file and the spec are given (acceptable(res, spec)), in place of the fixed path of vtfmt.py.
  N2. The allow-list (allow_list(spec)) is built from the spec and the method, in place of the VT list of design
      constants. Each class is stated: the constants of the build prompt (95 confidence level, 1.96 critical value, 50
      and 100 the ends of the coAUC scale); the design constants of the spec (design_constants); the settings of the
      spec (minn, B, seed, small_stratum); the limits of the bands of ESS Table 5 (VPC 0, 1, 5, 10, 20, 30, 100; coAUC
      50, 55, 61, 66, 72, 77, 100); the numbers in the labels of the spec (areas, categories: an age band such as
      0-17); the years and the codes of the periods of the spec; the digits of the area codes; and 0 to 9 as
      positions and counts of structure (Q1 to Q6, H2 to H6 are removed before the check).
  N3. The removals before the check are those of VT (ISO dates, SI and handling names, references to tables, figures
      and sections, short codes such as S1 or H6), with version strings (v1.10.0) and commit hashes added.
  N4. The VT entry point that read the VT tables, crosswalk, review and simplified report is replaced by check_files(),
      which checks the files given to it.
  N5. The numbers inside the texts of the spec that the reports write through text keys (the dataset, the licence,
      the title, the data note, the case definition) are allowed: "CC BY 4.0" is a name, not a result.
  N6. The day and the year of the extract date of the spec are allowed, since the report sheet writes the date in words
      ("21 November 2026"; found by tests/minn/test_minn.py: VT, Malmö and the synthetic cases passed only because a
      stored value equalled the day).
  N7. v1.1.0, item 6: check_text(lang="sv") reads the numbers of a Swedish report sheet in their Swedish form, and the
      numbers inside the Swedish texts of the spec (source.sv.dataset, report.sv) are allowed as those of N5.
  N8. v1.3.0, D4 (task of 2026-11-24): N5 and N7 are replaced by spans. Every text of the spec that a report may write
      (hub/spec.py quoted_texts(): the purpose, the source texts, the outcome label, direction and case words, the texts
      of outside_grid, of the benchmark, of report, of the breaks and of the left-out area-periods, in English and
      Swedish) is removed as a whole span before the numbers are read (check_text(spans=...)), so that a number inside it
      is accepted there only and the same number elsewhere is still checked. The labels of the areas and categories stay
      on the allow-list (N2).
Unchanged: the formats tried for every stored value (0 to 4 and 8 decimals, with and without sign and thousands
separator), the token pattern and the report of unmatched tokens with their context.

Run: python -m hub.check_numbers --results <ID>_results_locked.json --spec <spec.yaml> <file> [<file> ...]
"""
import argparse
import html as htmlmod
import json
import re
import sys

from hub import keys as K, spec as specmod

TOKEN = re.compile(r"(?<![\w.])[−+\-]?\d[\d,]*(?:\.\d+)?(?![\w])")
BUILD_PROMPT = {"95": "confidence level", "1.96": "critical value", "50": "lower end of the coAUC scale",
                "100": "upper end of the coAUC scale"}
BAND_LIMITS = ["0", "1", "5", "10", "20", "30", "50", "55", "61", "66", "72", "77", "100"]


def allow_list(spec):
    """N2: {token: reason}."""
    out = dict(BUILD_PROMPT)
    for dc in spec.get("design_constants") or []:
        out[str(dc["value"])] = f"design constant: {dc['meaning']}"
    st = spec["settings"]
    for k in ("minn", "B", "seed", "small_stratum"):
        out.setdefault(str(st[k]), f"setting {k}")
        out.setdefault(K.num(st[k], 0), f"setting {k}")
    for b in BAND_LIMITS:
        out.setdefault(b, "limit of a band of ESS Table 5")
    labels = [c.get(f) for d in spec["sociodemographic"] for c in d["categories"] for f in ("label", "display", "text")]
    labels += [c.get(f) for c in spec["area"]["categories"] for f in ("label", "short")]
    for lab in labels:
        for t in re.findall(r"\d+", str(lab or "")):
            out.setdefault(t, "number in a label of the spec")
    for c in spec["area"]["categories"]:
        if "code" in c:
            out.setdefault(str(c["code"]), "area code of the spec")
    for p in spec["period"]["periods"]:
        for t in re.findall(r"\d+", str(p)):
            out.setdefault(t, "period of the spec")
            out.setdefault(str(int(t)), "period of the spec")
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(spec["source"].get("extract_date", "")))       # N6
    if m:
        out.setdefault(str(int(m.group(3))), "day of the extract date of the spec, written as a date")
        out.setdefault(m.group(1), "year of the extract date of the spec, written as a date")
    for i in range(10):
        out.setdefault(str(i), "position or count of structure")
    return out


def acceptable(res, spec=None):
    """The formatted forms of every stored value of the locked file (N1)."""
    ok = set()

    def add(x):
        if x is None or isinstance(x, bool):
            return
        if isinstance(x, str):
            try:
                x = float(x)
            except ValueError:
                return
        if x != x:
            return
        for sc in (1, 100):
            y = x * sc
            for d in (0, 1, 2, 3, 4, 8):
                for sg in (False, True):
                    s = K.num(y, d, sg).replace("−", "-")
                    ok.update({s, s.lstrip("+"), s.replace(",", ""), s.lstrip("+-")})
    for sv in res["scalars"].values():
        for f in ("value", "lo", "hi"):
            add(sv[f])

    def walk(o):
        if isinstance(o, dict):
            for x in o.values():
                walk(x)
        elif isinstance(o, list):
            for x in o:
                walk(x)
        else:
            add(o)
    walk(res["arrays"])
    walk(res["meta"])
    return ok


def strip(txt):
    """N3: the parts of a text that are not numbers of the results."""
    txt = re.sub(r"data:image/[^'\"]+", "", txt)
    txt = re.sub(r"\bv?\d+\.\d+\.\d+\b", " ", txt)                              # version strings
    txt = re.sub(r"\b[0-9a-f]{7,40}\b", " ", txt)                                # commit hashes
    txt = re.sub(r"\b(20\d\d)-(0[1-9]|1[0-2])(-\d\d)?\b", " ", txt)             # ISO dates
    txt = re.sub(r"[A-Za-z]+-\d+[a-z]?", " ", txt)                               # SI-2c, H2, SI-4b
    txt = re.sub(r"\b(Table|Tables|Figure|Figures|Fig|Section|Sections|Question|Questions)\s?\d+[a-z]?(\.\d+)*", " ", txt)
    txt = re.sub(r"\b[ABDQSX]\.?\d+[a-z]?(\.\d+)?\b", " ", txt)
    txt = re.sub(r"\b[A-Z]{1,2}\d+\b", " ", txt)                                 # S1, X1, A2, H6
    return txt


TOKEN_SV = re.compile(r"(?<![\w.,\u00a0])[−+\-]?\d{1,3}(?:\u00a0\d{3})+(?:,\d+)?(?![\w])"
                      r"|(?<![\w.,\u00a0])[−+\-]?\d+(?:,\d+)?(?![\w])")


def remove_spans(txt, spans):
    """N8: the texts of the spec removed as whole spans, longest first, with the whitespace of the text collapsed."""
    txt = re.sub(r"[^\S\u00a0]+", " ", txt)
    for sp in sorted(spans, key=len, reverse=True):
        txt = re.sub(r"(?<![\w])" + re.escape(sp) + r"(?![\w])", " ", txt)
    return txt


def check_text(txt, ok, allow, label, out=print, lang="en", spans=()):
    """Unmatched number tokens of a text: prints each with its context and returns their number. N7 (v1.1.0, item 6): lang
    sv reads the Swedish form of a number (a decimal comma, a non-breaking space between the groups of thousands) and
    compares it as the English form. N8 (v1.3.0, D4): spans, the texts of the spec, are removed first."""
    txt = strip(remove_spans(txt, spans))
    bad = []
    for m in (TOKEN if lang == "en" else TOKEN_SV).finditer(txt):
        t = m.group(0).replace("−", "-").rstrip(",")
        if lang == "sv":
            t = t.replace("\u00a0", "").replace(",", ".")
        c = {t, t.lstrip("+"), t.replace(",", ""), t.lstrip("+-"), t.lstrip("+-").replace(",", "")}
        if c & ok or c & set(allow):
            continue
        bad.append((t, txt[max(0, m.start() - 50):m.end() + 20].replace("\n", " ")))
    out(f"{label}: {len(bad)} unmatched")
    for t, cx in bad[:30]:
        out(f"   {t!r:12} ... {cx}")
    return len(bad)


def visible_text(path):
    with open(path, encoding="utf-8") as f:
        h = f.read()
    if path.endswith((".html", ".htm", ".svg")):
        h = re.sub(r"<style>.*?</style>", " ", h, flags=re.S)
        h = re.sub(r"<title>.*?</title>", " ", h, flags=re.S)
        h = htmlmod.unescape(re.sub(r"<[^>]+>", " ", h))
    return h


def check_files(res, spec, paths, out=print):
    ok, allow = acceptable(res, spec), allow_list(spec)
    spans = specmod.quoted_spans(spec)                                                    # N8
    return sum(check_text(visible_text(p), ok, allow, p, out, spans=spans) for p in paths)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Number check of generated texts against the locked results")
    ap.add_argument("--results", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("files", nargs="+")
    a = ap.parse_args(argv)
    with open(a.results, encoding="utf-8") as f:
        res = json.load(f)
    n = check_files(res, specmod.load(a.spec, data=False), a.files)
    print("RESULT:", "PASS" if n == 0 else f"FAIL ({n})")
    return 1 if n else 0


if __name__ == "__main__":
    sys.exit(main())
