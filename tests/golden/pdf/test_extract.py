"""
Golden test of the route from a published PDF table (v1.5.0, task items d and e; D9 of the plan, the findings a to d of
the review of round 1, the adjustments 6 and 7 of round 2): hub/pdf_table.py on the two articles of input/, both
CC BY 4.0 (tests/golden/LICENSES.md).

Clean controls, the four tables as published:
- BMJ Open 2023 Table 2 (21 regions, the total in the row Sweden) and Table 3 (24 strata, the full grid of 2 × 2 × 3 × 2,
  the characters U+2003 and BEL before the labels replaced and recorded);
- BMC Health Serv Res 2025 Table 5 (21 regions in the left column of page 8, the total from Table 4 and its heading) and
  Table 6 (36 strata, the full grid of 2 × 3 × 3 × 2, a comma between thousands).
For each: every share n/N reproduces its printed percentage at the printed precision (check 1), the rows sum to the
printed total for n and N (check 2), the printed percentage of the total is reproduced, and the record holds the SHA-256
of the PDF, the DOI, the page and the table. The CSV is the same, byte for byte, when the text layer is read with other
spacing between its columns (adjustment 7), and read again from the PDF it gives the bytes of the CSV (reread()).
Planted errors, each on the text layer before it is read and each stopped by its own check, nothing corrected by hand:
a changed digit in one row (check 1); a missing row (check 2); a row from the wrong table, a region in the table of
strata (the label does not split) and a region of the other article in a table of regions (check 2); a decimal comma
"23,8" (finding a); a separator of thousands below the declared number of digits, and none at or above it (adjustment
6); a stratum twice and a stratum missing (the full grid, finding c); a CSV changed after the extraction and a changed
PDF (reread()); an unknown field of the table profile.
v1.6.0 (task item 1.4; R4 and D22 of the plan): check (1) at an exact tie. A row of BMJ Table 2 planted as n/N = 1/8 (the
next row takes the difference, so that the sums hold) passes printed 13 (half up) and 12 (half to even, and the
formatting of v1.5.0), and stops printed 14; 1/16 at one decimal passes printed 6.3 and 6.2 and stops printed 6.4; the
record of 1/8 printed 13 names half_up alone, and a row away from a tie all three roundings. Clean: 3/2000 printed 0.1 (the
formatting of v1.5.0 of the float 0.1499…) and 0.2 (the exact share) pass, and the four golden tables give the CSV bytes
of v1.5.0 (V150_CSV, the SHA-256 of each CSV written by hub/pdf_table.py of v1.5.0).
v1.6.0 (task items 2.2 and 2.3; #9 g, G7, R10, D6): the data report of BMJ Tables 2 and 3, built by hub/build_strata.py
from the golden specifications, writes no "Title: ." or "Footer: ." for the CSV, writes the size of the smallest area
or stratum with the word of the unit, not "n =", and dates the source "downloaded"; planted, "n =" in that row is found.
v1.6.0 (4.4; D11, R2): the four table profiles are approved profiles of profiles/tables/, read by name, each with the
SHA-256 of its PDF, and the record of each clean extraction says so; a name reads the approved profile and never a file
of the same name beside the specification, and a path reads that file. Planted: a name not in profiles/tables/, an
approved profile with the PDF of the other article, and an approved profile without pdf_sha256 each stop.
Run: python tests/golden/pdf/test_extract.py [--out <folder>]
"""
import argparse
import json
import os
import re
import shutil
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
from hub import build_strata, pdf_table as PT  # noqa: E402

BMJ = os.path.join(HERE, "input", "bmjopen-2022-063117.pdf")
BMC = os.path.join(HERE, "input", "s12913-025-13335-y.pdf")
V150_CSV = {"bmj_table2": "2882e2fdaf2fd1e8665997d6bd2ccb59588c0c119344816ef614513aa3a35602",
            "bmj_table3": "0a96258246943cba1ca06243576ddf931476a7bf471f3dd1facde8f0a2d9985b",
            "bmc_table5": "57df3a00da6d7828e6f9c5cad101819ad9f8592533da78d415bdc8fc16c7a87e",
            "bmc_table6": "013c0b11909ca9ee47c413ae9d585fe868780c4a1307476f9e092483aa195373"}
TABLES = [("bmj_table2", BMJ, 21, None), ("bmj_table3", BMJ, 24, {"sex": 2, "age": 2, "income": 3, "birth": 2}),
          ("bmc_table5", BMC, 21, None), ("bmc_table6", BMC, 36, {"sex": 2, "age": 3, "income": 3, "birth": 2})]


def profile(name):
    """v1.6.0 (4.4): the four table profiles are approved profiles of profiles/tables/, read by name."""
    return name


def profile_file(name):
    return os.path.join(ROOT, "profiles", "tables", f"{name}.yaml")


def planted(name, pdf, out, change, page=None):
    """Extracts the table with the text of its page changed by change(text); returns the message of the stop, or None."""
    real = PT.page_text

    def fake(p, pg, crop=None):
        t = real(p, pg, crop)
        return change(t) if (page is None or pg == page) else t
    PT.page_text = fake
    try:
        PT.extract(pdf, profile(name), out, stem=f"planted_{name}")
        return None
    except PT.PdfTableError as e:
        return str(e)
    finally:
        PT.page_text = real


def tie(out, n, N, P):
    """v1.6.0 (task item 1.4): BMJ Table 2 with its largest region planted as n/N printed P, the second largest taking
    the difference of n and N with its percentage reformatted, so that check (2) holds. Returns (record or None, message)."""
    real = PT.read_rows

    def fake(lines, prof):
        rows, skipped = real(lines, prof)
        a, b = sorted((r for r in rows if r["label"] != prof["total"].get("row")), key=lambda r: -r["N"])[:2]
        dn, dN = a["n"] - n, a["N"] - N
        a.update(n=n, N=N, P=P)
        b.update(n=b["n"] + dn, N=b["N"] + dN)
        b["P"] = f"{100.0 * b['n'] / b['N']:.{PT._decimals(b['P'])}f}"
        return rows, skipped
    PT.read_rows = fake
    try:
        return PT.extract(BMJ, profile("bmj_table2"), out, stem=f"tie_{n}_{N}_{P}"), ""
    except PT.PdfTableError as e:
        return None, str(e)
    finally:
        PT.read_rows = real


def data_report(name, pdf, work):
    """v1.6.0 (task items 2.2 and 2.3): the data report of the golden specification of a table, built by
    hub/build_strata.py (stage 1, no R) in a folder laid out as tests/golden/pdf/test_auc.py lays it out."""
    os.makedirs(os.path.join(work, "input"), exist_ok=True)
    shutil.copy2(pdf, os.path.join(work, "input", os.path.basename(pdf)))
    PT.extract(os.path.join(work, "input", os.path.basename(pdf)), profile(name), work, stem=name)
    sp = os.path.join(work, "spec.yaml")
    shutil.copy2(os.path.join(HERE, "specs", name + ".yaml"), sp)
    _, _, files = build_strata.run(sp, os.path.join(work, "stage1"))
    with open(files["data_report_md"], encoding="utf-8") as f:
        return f.read(), yaml.safe_load(open(sp, encoding="utf-8"))


def smallest_row(text):
    return next((x for x in text.splitlines() if x.startswith("| Smallest ")), "")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="pdf_extract_")
    os.makedirs(out, exist_ok=True)
    res = []
    chk = lambda name, ok, d="": res.append((name, bool(ok), d))

    recs = {}
    for name, pdf, nrows, grid in TABLES:
        try:
            r = PT.extract(pdf, profile(name), os.path.join(out, "clean"), stem=name)
        except PT.PdfTableError as e:
            chk(f"clean control, {name}: the table passes its checks", False, str(e)[:300])
            continue
        recs[name] = r
        c = r["checks"]
        ok = (len(r["rows"]) == nrows and c["shares"] and c["sum_n"] and c["sum_N"] and c.get("total_P", True)
              and c["passed"] and r["pdf"]["sha256"] == PT.sha256_file(pdf) and r["doi"] and r["page"] and r["table"]
              and all(e["share_check"] for e in r["rows"]))
        if grid:
            ok = ok and c["grid"] and {d: len(v) for d, v in r["grid"].items()} == grid
        chk(f"clean control, {name}: {nrows} rows, every share reproduces its printed percentage, the rows sum to the "
            f"printed total" + (", the full grid of " + " × ".join(str(v) for v in grid.values()) if grid else "")
            + ", and the record holds the SHA-256 of the PDF, the DOI, the page and the table", ok,
            json.dumps({k: c[k] for k in c}))
    same150 = {nm: r["csv"]["sha256"] == V150_CSV[nm] for nm, r in recs.items()}
    chk("clean control (v1.6.0, 1.4): the four golden tables give the CSV bytes of v1.5.0", len(same150) == 4
        and all(same150.values()), same150)
    away = [e["share_roundings"] for r in recs.values() for e in r["rows"]]
    chk("clean control (v1.6.0, 1.4): every row of the four golden tables, away from a tie, matches all three roundings",
        away and all(x == list(PT.ROUNDINGS) for x in away), [x for x in away if x != list(PT.ROUNDINGS)][:3])
    if "bmj_table3" in recs:
        cps = {x["codepoint"] for x in recs["bmj_table3"]["characters_replaced"]}
        chk("clean control, bmj_table3: the characters U+2003 and BEL before the labels are replaced and recorded",
            {"U+2003", "U+0007"} <= cps, sorted(cps))
    if "bmc_table5" in recs:
        t = recs["bmc_table5"]["total"]["printed"]
        chk("clean control, bmc_table5: the total read from Table 4, n with a space and N with a comma between thousands",
            t == {"n": "174 311", "N": "731,339", "P": "23.8"}, t)

    # adjustment 7: the CSV does not depend on the spacing of pdftotext
    wide = planted("bmc_table6", BMC, os.path.join(out, "wide"), lambda t: t.replace("    ", "      "), page=10)
    same = (wide is None and open(os.path.join(out, "wide", "planted_bmc_table6.csv"), "rb").read()
            == open(os.path.join(out, "clean", "bmc_table6.csv"), "rb").read())
    chk("clean control, adjustment 7: the text layer read with wider spacing gives the same CSV, byte for byte", same, wide)
    rr = PT.reread(BMJ, profile("bmj_table2"), os.path.join(out, "clean", "bmj_table2.csv"),
                   os.path.join(out, "clean", "bmj_table2_extraction.json"), os.path.join(out, "reread"))
    chk("clean control: the table read again from the PDF gives the bytes of its CSV", rr == [], rr)

    # planted errors
    pl = os.path.join(out, "planted")
    cases = [
        ("a changed digit in one row (Gotland 246 to 247, BMJ Table 2)", "bmj_table2", BMJ,
         lambda t: t.replace("Gotland                                    246", "Gotland                                    247", 1)
         if "Gotland                                    246" in t else t.replace(" 246 ", " 247 ", 1), "(1)"),
        ("a missing row (Gotland, BMJ Table 2)", "bmj_table2", BMJ,
         lambda t: "\n".join(l for l in t.split("\n") if not l.strip().startswith("Gotland")), "(2)"),
        ("a row from the wrong table, a region in the table of strata (BMJ Table 3)", "bmj_table3", BMJ,
         lambda t: _insert_before(t, "Men", "  Gotland                                     246          322          76.40 (71.76 to 81.04)"),
         "does not split into the 3 dimensions"),
        ("a row from the wrong table, a region of the other article (BMJ Table 2)", "bmj_table2", BMJ,
         lambda t: _insert_before(t, "Gotland", "  Gävleborg                                  5288         25 113       21.06 (20.55–21.56)"),
         "(2)"),
        ("a decimal comma, '23,8' (BMC Table 5)", "bmc_table5", BMC, lambda t: t.replace("21.06", "23,8", 1),
         "could be a decimal comma"),
        ("a separator of thousands below its digits, '7,734' (BMC Table 6)", "bmc_table6", BMC,
         lambda t: t.replace("7734 ", "7,734", 1), "below 5 digits"),
        ("no separator of thousands at five digits, '41092' (BMC Table 6)", "bmc_table6", BMC,
         lambda t: t.replace("41,092", "41092 ", 1), "no separator of thousands"),
        ("a stratum twice (BMJ Table 3)", "bmj_table3", BMJ, lambda t: _dup_line(t, "65–80, high income, immigrant"),
         "stand more than once"),
        ("a stratum missing (BMJ Table 3)", "bmj_table3", BMJ,
         lambda t: _drop_line(t, "65–80, high income, immigrant"), "missing"),
    ]
    for what, name, pdf, change, must in cases:
        page = {"bmj_table2": 7, "bmj_table3": 9, "bmc_table5": 8, "bmc_table6": 10}[name]
        msg = planted(name, pdf, pl, change, page=page)
        chk(f"planted error: {what} stops the extraction ({must})", msg is not None and must in msg, (msg or "no stop")[:300])

    # v1.6.0, task item 1.4 (R4, D22): check (1) at an exact tie
    tw = os.path.join(out, "tie")
    for n, N, P, passes, names in ((1, 8, "13", True, ["half_up"]), (1, 8, "12", True, ["half_even", "v1.5.0"]),
                                   (1, 8, "14", False, None), (1, 16, "6.3", True, ["half_up"]),
                                   (1, 16, "6.2", True, ["half_even", "v1.5.0"]), (1, 16, "6.4", False, None),
                                   (3, 2000, "0.1", True, ["v1.5.0"]), (3, 2000, "0.2", True, ["half_up", "half_even"])):
        rec, msg = tie(tw, n, N, P)
        if passes:
            got = next((e["share_roundings"] for e in rec["rows"] if e["n"] == n and e["N"] == N), None) if rec else None
            chk(f"{'clean control' if N == 2000 else 'tie'}: {n}/{N} printed {P} passes check (1), and the record names "
                f"{', '.join(names)}", rec is not None and got == names and rec["checks"]["passed"], msg or got)
        else:
            chk(f"planted error: {n}/{N} printed {P} stops the extraction (1)", rec is None and "(1) line" in msg
                and "(2)" not in msg, msg[:300] if msg else "no stop")

    # v1.6.0, task items 2.2 and 2.3 (#9 g, G7, R10; D6): the words of the data report of a table read from a PDF
    for name, pdf in (("bmj_table2", BMJ), ("bmj_table3", BMJ)):
        try:
            text, sp = data_report(name, pdf, os.path.join(out, "data_report", name))
        except Exception as e:                                       # noqa: BLE001
            chk(f"2.2 ({name}): the data report is built", False, f"{type(e).__name__}: {str(e)[:300]}")
            continue
        row = smallest_row(text)
        up = sp["units"]["plural"] if isinstance(sp.get("units"), dict) else "individuals"
        chk(f"2.2 ({name}): the data report leaves out the empty title and footer of the CSV, writes the size of the "
            f"smallest {'area' if name == 'bmj_table2' else 'stratum'} with the word of the unit, and dates the source "
            f"'downloaded' (2.3)", "Footer: ." not in text and "Title: ." not in text and row and "n =" not in row
            and re.search(r", [\d,]+ " + re.escape(up) + r" \|$", row) and ", downloaded " in text
            and ", extracted " not in text, f"{row!r}")
        pl_row = re.sub(r", ([\d,]+) " + re.escape(up) + r" \|$", r", n = \1 |", row)
        chk(f"2.2 ({name}), planted: the size written 'n =' in the row of the smallest group is found", pl_row != row
            and "n =" in pl_row and not re.search(r", [\d,]+ " + re.escape(up) + r" \|$", pl_row), pl_row)

    # a CSV changed after the extraction, and a changed PDF
    work = os.path.join(out, "changed")
    os.makedirs(work, exist_ok=True)
    csv2 = os.path.join(work, "bmj_table2.csv")
    shutil.copy2(os.path.join(out, "clean", "bmj_table2.csv"), csv2)
    with open(csv2, "r+", encoding="utf-8") as f:
        t = f.read().replace("Gotland,246,322", "Gotland,247,322")
        f.seek(0)
        f.write(t)
        f.truncate()
    r1 = PT.reread(BMJ, profile("bmj_table2"), csv2, os.path.join(out, "clean", "bmj_table2_extraction.json"),
                   os.path.join(work, "reread"))
    chk("planted error: a CSV changed by hand after the extraction is found when the table is read again, naming the "
        "versions of poppler", len(r1) == 1 and "differs from the table read again" in r1[0] and "poppler" in r1[0], r1)
    pdf2 = os.path.join(work, "bmj_changed.pdf")
    shutil.copy2(BMJ, pdf2)
    with open(pdf2, "ab") as f:
        f.write(b"\n% one byte more\n")
    r2 = PT.reread(pdf2, profile("bmj_table2"), os.path.join(out, "clean", "bmj_table2.csv"),
                   os.path.join(out, "clean", "bmj_table2_extraction.json"), os.path.join(work, "reread2"))
    chk("planted error: a changed PDF is found by its SHA-256", len(r2) == 1 and "SHA-256 differs" in r2[0], r2)
    bad = os.path.join(work, "bad_profile.yaml")
    with open(profile_file("bmj_table2"), encoding="utf-8") as f:
        txt = f.read()
    with open(bad, "w", encoding="utf-8") as f:
        f.write(txt + "rows: 21\n")
    try:
        PT.load_profile(bad)
        chk("planted error: an unknown field of the table profile is refused", False, "loaded")
    except PT.PdfTableError as e:
        chk("planted error: an unknown field of the table profile is refused", "unknown field rows" in str(e), str(e))

    # v1.6.0 (4.4; D11, R2): the approved table profiles of profiles/tables/
    names = PT.approved_names()
    chk("v1.6.0 (4.4): the four table profiles are approved profiles of profiles/tables/, each with the SHA-256 of its "
        "PDF, and the record of each clean extraction says so", names == sorted(n for n, *_ in TABLES)
        and all(len(PT.load_profile(n).get("pdf_sha256") or "") == 64 for n in names)
        and all(r["profile"].get("approved") is True for r in recs.values()), f"{names}")
    beside = os.path.join(work, "beside")
    os.makedirs(beside, exist_ok=True)
    with open(os.path.join(beside, "bmj_table2.yaml"), "w", encoding="utf-8") as f:
        f.write(txt.replace("page: 7", "page: 8"))
    chk("v1.6.0 (4.4): a name reads the approved profile, never a file of the same name beside the specification, and "
        "a path reads that file", PT.resolve_profile("bmj_table2", beside) == profile_file("bmj_table2")
        and PT.resolve_profile("bmj_table2.yaml", beside) == os.path.join(beside, "bmj_table2.yaml"))
    for what, pdf_, name_, must in (
            ("a name that is not an approved profile of profiles/tables/", BMJ, "bmj_table9",
             "is not an approved profile of profiles/tables/"),
            ("an approved profile with the PDF of the other article (BMJ Table 2 on the BMC PDF)", BMC, "bmj_table2",
             "differs from that of the PDF of the table profile bmj_table2.yaml")):
        try:
            PT.extract(pdf_, name_, os.path.join(work, "approved"), stem="planted_approved")
            chk(f"v1.6.0 (4.4) planted error: {what} stops the extraction", False, "extracted")
        except PT.PdfTableError as e:
            chk(f"v1.6.0 (4.4) planted error: {what} stops the extraction", must in str(e)
                and not os.path.exists(os.path.join(work, "approved", "planted_approved.csv")), str(e)[:300])
    nosha = os.path.join(work, "nosha")
    os.makedirs(nosha, exist_ok=True)
    with open(os.path.join(nosha, "bmj_table2.yaml"), "w", encoding="utf-8") as f:
        f.write("\n".join(x for x in txt.split("\n") if not x.startswith("pdf_sha256:")))
    real_tables = PT.TABLES
    PT.TABLES = nosha
    try:
        PT.load_profile("bmj_table2")
        chk("v1.6.0 (4.4) planted error: an approved profile without pdf_sha256 is refused", False, "loaded")
    except PT.PdfTableError as e:
        chk("v1.6.0 (4.4) planted error: an approved profile without pdf_sha256 is refused", "pdf_sha256 missing" in str(e),
            str(e)[:300])
    finally:
        PT.TABLES = real_tables

    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + str(d) if (d and not ok) else ''}")
    print(f"golden/pdf/test_extract: {n_ok} of {len(res)} checks passed (output in {out})")
    return 0 if n_ok == len(res) else 1


def _dup_line(t, label):
    lines = t.split("\n")
    i = next(i for i, l in enumerate(lines) if label in l)
    return "\n".join(lines[:i + 1] + [lines[i]] + lines[i + 1:])


def _insert_before(t, label, new):
    """The text with a new line before the first line that begins with the label (after spaces and invisible
    characters)."""
    lines = t.split("\n")
    i = next(i for i, l in enumerate(lines) if l.strip(" \u2003\u0007").startswith(label))
    return "\n".join(lines[:i] + [new] + lines[i:])


def _drop_line(t, label):
    lines = t.split("\n")
    i = next(i for i, l in enumerate(lines) if label in l)
    return "\n".join(lines[:i] + lines[i + 1:])


if __name__ == "__main__":
    sys.exit(main())
