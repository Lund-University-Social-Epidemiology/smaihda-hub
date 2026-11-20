"""
hub/check_report.py: the check of a text against the locked results and its keys file. The full report, the analyst
notes and any text written in a writing project from the package must pass it. Exit code 1 on any failure.

A text is written with every number as {key|spec} and rendered with hub/write_with_keys.py (or by the report
programs), which records one row per number in the keys file: key, spec, written, section, context.

Starts from check_manuscript_doc_VT.py of the VT tools (carried over through a chat, a source for generalisation).

Hard checks
1. Keys. Every row of the keys file is rendered again from the locked file and must give the text in "written". A key
   written from another version of the results, or a key that is not in the locked file, fails.
2. Numbers, both ways. After removing citations, references to tables, figures and the like, links, DOIs and the
   allow-list, the number tokens of the text must equal the numbers of the keys file as a multiset. A number in the
   text without a key row fails (typed by hand or copied). A key row whose number is no longer in the text fails.
3. Number words: one to ninety-nine, half, quarter, twice, fold (and -fold), also inside hyphenated words.
4. Style and terms: no semicolon outside citations, no em dash, no en dash except between digits, no exclamation mark.
   AUC only as coAUC, coAUC* or coAUC*EAR, or in "contextual AUC". The superseded terms fail: "<area> ARD" without the
   asterisk, "common ARD", and "modification" other than in "modification component", "effect modification" or
   "contextual modification of inequalities" (CMI).
5. Citations, where a RIS file is given: every temporary citation {Author, Year} must match a record of it.
Not checked: a working appendix, from its heading to the end of the text.
Warnings (listed, not failures): the value words and signal phrases of the akademisk-ton skill, open flags in square
brackets, and key rows whose value no longer follows the words recorded in their context.

Adaptations (each change from the VT program):
  C1. The locked file, the spec and the text are given (--results, --spec, --text), in place of the package root; the
      check is also a function, check(), which returns the number of failures and the printed lines.
  C2. The allow-list is that of the build prompt (95, 1.96, 50, 100) plus the design constants of the spec, in place
      of 90 and the VT phrases; the fixed phrases are "to 8 decimals", "5% of the strata" and "fewer than / at least
      <small_stratum> individuals" with the setting of the spec.
  C3. The superseded terms name the area label of the spec ("region ARD" for VT, "country ARD" for ESS).
  C4. The citation check runs only where a RIS file is given (the reports of the hub cite in plain text); without it
      the check says so and does not fail.
  C5. The VT-only warnings ("individual", the unit being the care contact; "size weighted"; "excess") are removed.
  C6. In the cleaning of the text, bold marks (**) are removed and a single asterisk is kept, since the Markdown of the
      hub writes coAUC* and ARD* unescaped (VT: every unescaped asterisk removed, from a Claude Docs export).
Unchanged: the rest of the cleaning of the text, the token pattern, the multiset comparison, the number words, the style checks and the
context warning with --write-context.

Usage: python -m hub.check_report --results <ID>_results_locked.json --spec <spec.yaml> --text <text.md>
       --keys <keys.csv> [--ris <references.ris>] [--write-context <new keys file>]
"""
import argparse
import collections
import csv
import html
import json
import os
import re
import sys
import unicodedata

from hub import keys as K, spec as specmod

UNITS = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
TEENS = ["ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
TENS = ["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
WORDS = set(UNITS + TEENS + TENS + [f"{t}-{u}" for t in TENS for u in UNITS] +
            ["half", "halves", "quarter", "quarters", "twice", "fold", "double", "triple", "dozen"])
NUMWORD = re.compile(r"(?<![\w])(" + "|".join(sorted(map(re.escape, WORDS), key=len, reverse=True)) +
                     r")(?![\w])|\b\w+-fold\b", re.I)
TOKEN = re.compile(r"(?<![\w.])[−+\-]?\d[\d,]*(?:\.\d+)?(?![\w])")
WARN = ["crucial", "critical", "robust", "novel", "powerful", "comprehensive", "groundbreaking", "notably",
        "importantly", "it should be emphasized", "it is worth noting", "highlights", "underscores", "shed light",
        "pave the way", "landscape", "delve", "not only", "rather than merely", "key "]
SUPERSEDED_OK = [r"\beffect modification\b", r"\bcontextual modification of (?:the )?inequalit"]


def allow(spec):
    a = {"95": "confidence level", "1.96": "critical value", "50": "lower end of the coAUC scale",
         "100": "upper end of the coAUC scale"}
    for dc in spec.get("design_constants") or []:
        a[str(dc["value"])] = dc["meaning"]
    return a


def remove_patterns(spec):
    small = spec["settings"]["small_stratum"]
    phrases = [r"\bto 8 decimals\b", r"\b5% of the strata\b",
               rf"\b(?:fewer than|at least) {small} (?:individuals|contacts|persons)\b"]
    return phrases + [
        r"\{[^{}]*\}",                                                       # temporary citations
        r"ORCID:?\s*\d{4}-\d{4}-\d{4}-\d{3}[\dX]",
        r"\b(?:Tables?|Figures?|Additional files?|Sections?|Questions?)\s+\d+[a-z]?(?:\s*(?:,|and|to)\s*\d+[a-z]?)*",
        r"\bQ[1-6]\b", r"\b[A-Z]{1,3}-\d+[a-z]?\b", r"\bH[1-6]\b", r"\bB\.\d\b",
        r"\(20\d\d:\d+\)", r"\bv?\d+\.\d+\.\d+\b", r"\b[0-9a-f]{7,40}\b",
        r"\bChapter \d+\b", r"\bsections? \d+(?:\.\d+)*(?: and \d+(?:\.\d+)*)?\b", r"\bpoints? \d+(?: and \d+)?\b",
    ]


def superseded(spec):
    A = re.escape(spec["area"]["label"])
    return [(rf"\b{A} ARD(?!\*)", f"{spec['area']['label']} ARD without the asterisk (use {spec['area']['label']} ARD*)"),
            (r"\bcommon ARD\b", "common ARD (use shared stratum ARD component)"),
            (r"\bmodification(?!s? component)", "modification as a term of its own (use stratum ARD modification component)")]


def export_text(t):
    """A Markdown text as plain text, cut before a working appendix."""
    t = unicodedata.normalize("NFC", t)
    m = re.search(r"^#{1,6}\s*(?:\*\*)?\s*Working appendix", t, re.I | re.M)
    if m:
        t = t[:m.start()]
    t = html.unescape(t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
    t = re.sub(r"\[image:[^\]]*\]", " ", t)
    t = re.sub(r"<sup>.*?</sup>", " ", t, flags=re.S)
    t = re.sub(r"\^[^^\s]{1,12}\^", " ", t)
    t = re.sub(r"\[([^\]]*)\]\((?:https?://|mailto:)[^)]*\)", r"\1", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"https?://\S+", " ", t)
    t = re.sub(r"\b10\.\d{4,9}/\S+", " ", t)
    t = re.sub(r"(?<!\\)\*\*", "", t)                                 # bold marks; a single * stays (coAUC*, ARD*)
    t = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|>~])", r"\1", t)
    t = re.sub(r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?\s*$", " ", t, flags=re.M)
    t = re.sub(r"(?m)^#{1,6}\s*", "", t)
    return t


def ris_records(path):
    recs, au, py, ti = set(), None, None, None
    for line in open(path, encoding="utf-8"):
        tag, _, val = line.partition("  - ")
        if tag in ("AU", "A1") and au is None:
            au = val.strip().split(",")[0]
        elif tag in ("PY", "Y1"):
            py = val.strip()[:4]
        elif tag == "TI":
            ti = val.strip()
        elif tag.startswith("ER"):
            recs.add((au if au else (ti or "").split(" (")[0], py))
            au = py = ti = None
    norm = lambda s: unicodedata.normalize("NFC", s).lower()
    return {(norm(a or ""), y) for a, y in recs}, norm


def ctx(s, i, j=None, before=50, after=25):
    j = i if j is None else j
    return s[max(0, i - before):j + after].replace("\n", " ")


def check(R, spec, text_raw, rows, ris=None, write_context=None):
    """R: keys.Results of the locked file; rows: the keys file. Returns (failures, lines)."""
    out = []
    p = out.append
    fails = 0
    ALLOW = allow(spec)
    text = export_text(text_raw)
    nocite = re.sub(r"\{[^{}]*\}", " ", text)

    # 1. keys
    key_numbers, spans, k_fail = collections.Counter(), set(), 0
    for r in rows:
        try:
            written, nums = R.render(r["key"], r["spec"])
        except (KeyError, ValueError) as e:
            p(f"   KEY {r['key']}|{r['spec']}: {e}")
            k_fail += 1
            continue
        if written != r["written"]:
            p(f"   KEY {r['key']}|{r['spec']}: the keys file has {r['written']!r}, the locked file gives {written!r}")
            k_fail += 1
        if nums:
            key_numbers.update(x.replace("−", "-") for x in nums if x.replace("−", "-").lstrip("+") not in ALLOW)
        else:
            spans.add(written)
    fails += k_fail
    p(f"1. keys: {len(rows)} rows, {k_fail} failures")

    # 2. numbers, both ways
    probe = text
    for sp in sorted(spans, key=len, reverse=True):
        probe = probe.replace(sp, " ")
    for pat in remove_patterns(spec):
        probe = re.sub(pat, " ", probe)
    doc_numbers, where = collections.Counter(), collections.defaultdict(list)
    for m in TOKEN.finditer(probe):
        t = m.group(0).replace("−", "-").rstrip(",")
        if t in ALLOW or t.lstrip("+") in ALLOW:
            continue
        doc_numbers[t] += 1
        where[t].append(ctx(probe, m.start(), m.end()))
    extra = doc_numbers - key_numbers
    missing = key_numbers - doc_numbers
    for t, c in sorted(extra.items()):
        p(f"   NUMBER WITHOUT KEY {t!r} ({c} of {doc_numbers[t]} in the text): ... {where[t][-1]}")
    for t, c in sorted(missing.items()):
        rr = [r for r in rows if t in r["written"].replace("−", "-")]
        hint = f" (key {rr[0]['key']}|{rr[0]['spec']}, {rr[0]['section']}: ...{rr[0]['context'][-40:]})" if rr else ""
        p(f"   KEY NUMBER NOT IN THE TEXT {t!r} ({c} of {key_numbers[t]}){hint}")
    fails += sum(extra.values()) + sum(missing.values())
    p(f"2. numbers: {sum(doc_numbers.values())} in the text, {sum(key_numbers.values())} from keys, "
      f"{sum(extra.values())} without a key, {sum(missing.values())} keyed but not in the text")

    # 3. number words
    nw = [(m.group(0), ctx(nocite, m.start(), m.end(), 40, 20)) for m in NUMWORD.finditer(nocite)]
    for w, cx in nw:
        p(f"   NUMBER WORD {w!r} ... {cx}")
    fails += len(nw)
    p(f"3. number words: {len(nw)}")

    # 4. style and terms
    st = []
    st += [("semicolon", m.start()) for m in re.finditer(";", nocite)]
    st += [("em dash", m.start()) for m in re.finditer("—", nocite)]
    st += [("exclamation mark", m.start()) for m in re.finditer("!", nocite)]
    st += [("en dash not in a range", m.start()) for m in re.finditer("–", nocite)
           if not (nocite[m.start() - 1:m.start()].isdigit() and nocite[m.start() + 1:m.start() + 2].isdigit())]
    st += [("AUC other than coAUC or 'contextual AUC'", m.start()) for m in re.finditer(r"AUC", nocite)
           if not (nocite[max(0, m.start() - 2):m.start()] == "co" or
                   re.search(r"contextual\s+$", nocite[max(0, m.start() - 12):m.start()], re.I))]
    ok_spans = [m.span() for pt in SUPERSEDED_OK for m in re.finditer(pt, nocite, re.I)]
    for pat, what in superseded(spec):
        for m in re.finditer(pat, nocite, re.I):
            if not any(a <= m.start() < b for a, b in ok_spans):
                st.append((f"superseded term: {what}", m.start()))
    for what, i in st:
        p(f"   STYLE {what}: ...{ctx(nocite, i, None, 50, 30)}")
    fails += len(st)
    by = collections.Counter(w.split(":")[0] if w.startswith("superseded") else w for w, _ in st)
    p(f"4. style and terms: {len(st)}" + (f" ({', '.join(f'{k} {v}' for k, v in by.items())})" if st else ""))

    # 5. citations (C4)
    cites = [c for c in re.findall(r"\{([^{}]*)\}", text) if "|" not in c]
    if ris and os.path.exists(ris):
        recs, norm = ris_records(ris)
        miss = set()
        for c in cites:
            for one in c.split(";"):
                m = re.match(r"\s*([^,]+),\s*(\d{4}|submitted|in press)", one)
                if m and (norm(m.group(1).strip()), m.group(2)) not in recs:
                    miss.add(one.strip())
        for x in sorted(miss):
            p(f"   CITATION not in the RIS file: {{{x}}}")
        fails += len(miss)
        p(f"5. citations: {len(cites)} citations, {len(miss)} without a record")
    else:
        p(f"5. citations: no RIS file given, {len(cites)} temporary citations not checked")

    # warnings
    low = nocite.lower()
    warns = [(w, low.find(w)) for w in WARN if w in low]
    for w, i in warns:
        p(f"   WARN {w.strip()!r}: ...{ctx(nocite, i, None, 40, 40)}")
    flags = re.findall(r"\[[A-Z][A-Z0-9 ,:.'/()-]{3,}\]", text)
    flat = lambda s: re.sub(r"\s+", " ", s.replace("|", " ")).strip()
    ftext, moved = flat(text), []
    for r in rows:
        w, c = flat(r["written"]), flat(r["context"])[-20:]
        if not c:
            continue
        hits = [m.start() for m in re.finditer(re.escape(w), ftext)]
        if not any(flat(ftext[max(0, h - 40):h]).endswith(c) for h in hits):
            moved.append(r)
    for r in moved:
        p(f"   CONTEXT {r['key']}|{r['spec']} {r['written']!r} no longer after '...{flat(r['context'])[-30:]}' ({r['section']})")
    p(f"   context: {len(moved)} of {len(rows)} key rows no longer after their recorded words")
    if write_context:
        ids, kept = {id(r) for r in moved}, []
        for r in rows:
            if id(r) not in ids:
                continue
            w = flat(r["written"])
            hits = [m.start() for m in re.finditer(re.escape(w), ftext)]
            if len(hits) == 1:
                r["context"] = ftext[max(0, hits[0] - 60):hits[0]].strip()
            else:
                kept.append(r)
        with open(write_context, "w", encoding="utf-8", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=["key", "spec", "written", "section", "context"])
            wr.writeheader()
            wr.writerows(rows)
        for r in kept:
            p(f"   CONTEXT KEPT {r['key']}|{r['spec']} {r['written']!r}: the value occurs more than once, edit by hand")
    p(f"   warnings: {len(warns)} words, {len(flags)} open flags" + (f": {', '.join(sorted(set(flags)))}" if flags else ""))
    p("RESULT: " + ("PASS" if fails == 0 else f"FAIL ({fails})"))
    return fails, out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check of a text against the locked results and its keys file")
    ap.add_argument("--results", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--text", required=True)
    ap.add_argument("--keys", required=True)
    ap.add_argument("--ris", default=None)
    ap.add_argument("--write-context", default=None)
    a = ap.parse_args(argv)
    with open(a.results, encoding="utf-8") as f:
        R = K.Results(json.load(f))
    with open(a.text, encoding="utf-8") as f:
        text = f.read()
    with open(a.keys, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    fails, lines = check(R, specmod.load(a.spec), text, rows, a.ris, a.write_context)
    print("\n".join(lines))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
