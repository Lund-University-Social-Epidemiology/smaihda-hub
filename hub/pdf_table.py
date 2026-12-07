"""
hub/pdf_table.py: one table of a published article or report, read from the text layer of its PDF into the long CSV
of the hub (v1.5.0, task item d; D8 and D9 of the plan, the findings a to d of the review of round 1 and the
adjustments 6 and 7 of round 2).

The table profile, a short YAML file beside the specification that the analysis chat drafts and the requester
approves with it, says where the table is and how its rows read. It holds no code and no number of the table.
v1.6.0 (4.4; chat 2, g1; D11, R2): an approved table profile stands in profiles/tables/ and carries pdf_sha256, the
SHA-256 of the PDF it reads; the extraction stops on another PDF. A profile is given by the rule of is_path() of
hub/profile.py (resolve_profile()): a value that ends in .yaml or .yml or holds a slash is the path of a file, any other
value the name of an approved profile, so that a file beside the specification never stands in for an approved profile
of the same name; a name not in profiles/tables/ stops. Its fields:
  pdf_sha256              the SHA-256 of the PDF (required in profiles/tables/, optional in a drafted profile)
  doi, page, table        the DOI, the page of the PDF file (1 is the first) and the number of the table
  grouping                areas | strata: the design of the analysis (hub/spec.py, V25)
  crop                    [x, y, width, height] in points of the page (optional): the part of the page that holds the
                          table, where the page has two columns of text
  start, end              a text of the line that begins the table (its caption) and of the line that ends it; the
                          lines between them are read
  columns                 the numbers after the label, in order, among n (the cases), N (the units) and P (the printed
                          percentage); a column of another name is read and not used; nothing after them is read (the
                          printed intervals are never read, finding b)
  thousands               the separator of thousands in the table: " " or "," (finding a)
  thousands_from          the number of digits from which the separator is used (default 5: 1153 and 29 321)
  area                    (grouping areas) the name of the column of the area in the CSV
  dimensions              (grouping strata) the names of the dimensions in the order of the CSV columns
  group_rows              (grouping strata) rows that set a dimension for the rows below them, {text: {dimension:
                          category}}, such as {Women: {sex: Women}} (finding c)
  label_split             (grouping strata) how a label splits into the dimensions that the group rows do not set:
                          {by: ", ", dims: [...]} for a label such as "65–80, high income, immigrant", or
                          {by: columns, dims: [...]} for labels in columns of their own
  total                   the printed total: {row: <label>} for a row of the table with n, N and P, or for a total
                          printed elsewhere {label: <its label in the CSV>, n: {...}, N: {...}, P: {...}}, each
                          {page, crop, line, after, before, thousands}: the number on the first line of that page that
                          begins with "line", between the texts "after" and "before"
  margin                  (grouping strata) the label of the total in each column of a dimension (default "All")
  measures                the names of the columns of n and N in the CSV (default {n: n, N: N})

Reading. pdftotext -layout of poppler reads the page (cropped where the profile says). Invisible characters (U+2003,
BEL and every character of the Unicode categories Cc, Cf and Zs other than the space) are replaced by a space before
the rows are read, and recorded by code point and line. A row is a label followed by the columns, each after two
spaces or more. A token that could be a decimal comma (a comma followed by one, two or more than three digits) stops
the command, as does a number with a separator below the declared number of digits, or without one at or above it.

The command stops, with nothing corrected by hand, when a line with numbers does not read as a row, a label does not
split into its dimensions, (1) the share n/N of a row does not reproduce its printed percentage at the printed
precision (v1.6.0, task item 1.4: the printed value passes where it equals the exact share rounded half up or half to
even, or the formatting of v1.5.0 of the float share; the record gives each row the roundings it matches,
share_roundings, so that a tie is seen), (2) the rows do not sum to the printed total (n and N), the printed percentage of the total is not
reproduced, or in grouping strata the strata do not form the full grid, each combination once. The CSV is written from
the parsed values only, so that it does not depend on the spacing of pdftotext (adjustment 7): UTF-8, LF, the columns
in a fixed order, the rows in the order of the table, then the total.

Outputs, in the folder given: <stem>.csv, <stem>_extraction.json (the SHA-256 of the PDF, the profile and the CSV, the
DOI, the page, the table, the version of poppler, each row with its printed strings and the roundings its printed
percentage matches, the characters replaced, the lines skipped and the result of each check) and <stem>_page.png (the page, cropped as the profile says).

Run: python -m hub.pdf_table extract --pdf <file.pdf> --profile <name of profiles/tables/, or table profile.yaml>
     --out <folder> [--stem <name>]
"""
import argparse
import csv
import fractions
import hashlib
import io
import itertools
import json
import os
import re
import subprocess
import sys
import unicodedata

import yaml

GROUPINGS = ("areas", "strata")
PROFILE_KEYS = {"doi", "page", "table", "grouping", "crop", "start", "end", "columns", "thousands", "thousands_from",
                "area", "dimensions", "group_rows", "label_split", "total", "margin", "measures", "note", "pdf_sha256"}
HUB_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLES = os.path.join(HUB_ROOT, "profiles", "tables")     # v1.6.0 (4.4): the approved table profiles
TOTAL_ITEM_KEYS = {"page", "crop", "line", "after", "before", "thousands", "thousands_from"}


class PdfTableError(Exception):
    pass


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def poppler_version():
    r = subprocess.run(["pdftotext", "-v"], capture_output=True, text=True)
    m = re.search(r"pdftotext version (\S+)", r.stderr + r.stdout)
    return m.group(1) if m else "unknown"


# ---- the profile ------------------------------------------------------------------------------------------------------
def approved_names():
    """The names of the approved table profiles of profiles/tables/."""
    return sorted(f[:-5] for f in os.listdir(TABLES) if f.endswith(".yaml")) if os.path.isdir(TABLES) else []


def is_approved(path):
    """True for a file of profiles/tables/."""
    return os.path.dirname(os.path.abspath(path)) == os.path.abspath(TABLES)


def resolve_profile(value, base_dir=None):
    """v1.6.0 (4.4; D11, R2): the file of a table profile, by the rule of is_path() of hub/profile.py: a value that ends
    in .yaml or .yml or holds a slash is the path of a file, absolute or from base_dir (the folder of the specification);
    any other value is the name of an approved profile of profiles/tables/. A name not there stops."""
    from hub import profile as profmod
    v = str(value)
    if profmod.is_path(v):
        return v if os.path.isabs(v) else os.path.normpath(os.path.join(base_dir or os.getcwd(), v))
    if not re.fullmatch(r"[a-z0-9_]+", v) or not os.path.exists(os.path.join(TABLES, f"{v}.yaml")):
        raise PdfTableError(f"the table profile {v!r} is not an approved profile of profiles/tables/ (approved: "
                            f"{', '.join(approved_names()) or 'none'}). Give the name of an approved profile, or the path of "
                            f"a drafted profile file ending in .yaml, for the requester to approve with the specification")
    return os.path.join(TABLES, f"{v}.yaml")


def load_profile(path):
    path = resolve_profile(path)
    with open(path, encoding="utf-8") as f:
        p = yaml.safe_load(f)
    probs = profile_problems(p, approved=is_approved(path))
    if probs:
        raise PdfTableError(f"table profile {path}: " + "; ".join(probs))
    return p


def profile_problems(p, approved=False):
    if not isinstance(p, dict):
        return ["the table profile is not a mapping"]
    e = [f"unknown field {k}" for k in sorted(set(p) - PROFILE_KEYS)]
    if "pdf_sha256" in p and not re.fullmatch(r"[0-9a-f]{64}", str(p["pdf_sha256"])):
        e.append("pdf_sha256 must be the SHA-256 of the PDF, 64 hexadecimal digits")
    elif approved and "pdf_sha256" not in p:
        e.append("pdf_sha256 missing: an approved table profile of profiles/tables/ names the SHA-256 of its PDF")
    for k in ("doi", "page", "table", "grouping", "start", "end", "columns", "thousands", "total"):
        if k not in p:
            e.append(f"{k} missing")
    if p.get("grouping") not in GROUPINGS:
        e.append(f"grouping {p.get('grouping')!r} is not areas or strata")
    if p.get("thousands") not in (" ", ","):
        e.append(f"thousands {p.get('thousands')!r} is not a space or a comma")
    if not (isinstance(p.get("page"), int) and p["page"] >= 1):
        e.append("page must be the page of the PDF file, 1 or more")
    cols = p.get("columns") or []
    if not ("n" in cols and "N" in cols and "P" in cols):
        e.append("columns must hold n, N and P")
    if p.get("grouping") == "areas" and not p.get("area"):
        e.append("area missing: the name of the column of the area in the CSV")
    if p.get("grouping") == "strata":
        if not p.get("dimensions"):
            e.append("dimensions missing")
        else:
            set_by = {d for g in (p.get("group_rows") or {}).values() for d in (g or {})}
            split = (p.get("label_split") or {}).get("dims") or []
            if sorted(set_by) + sorted(split) and sorted(list(set_by) + list(split)) != sorted(p["dimensions"]):
                e.append(f"the group rows ({sorted(set_by)}) and the split of the label ({split}) must set each dimension "
                         f"of {p['dimensions']} once")
    t = p.get("total")
    if isinstance(t, dict) and "row" not in t:
        for k in ("label", "n", "N"):
            if k not in t:
                e.append(f"total.{k} missing: a total printed elsewhere needs its label, n and N")
        for k in ("n", "N", "P"):
            if k in t and set(t[k]) - TOTAL_ITEM_KEYS:
                e.append(f"total.{k}: unknown field(s) {sorted(set(t[k]) - TOTAL_ITEM_KEYS)}")
    return e


# ---- the text layer ---------------------------------------------------------------------------------------------------
def page_text(pdf, page, crop=None):
    cmd = ["pdftotext", "-layout", "-enc", "UTF-8", "-f", str(page), "-l", str(page)]
    if crop:
        x, y, w, h = crop
        cmd += ["-x", str(int(x)), "-y", str(int(y)), "-W", str(int(w)), "-H", str(int(h))]
    r = subprocess.run(cmd + [pdf, "-"], capture_output=True, text=True)
    if r.returncode != 0:
        raise PdfTableError(f"pdftotext could not read page {page} of {pdf}: {r.stderr.strip()}")
    return r.stdout


def normalise(text):
    """The text with every invisible character replaced by a space, and the characters replaced, by line."""
    out, found = [], []
    for i, line in enumerate(text.split("\n"), 1):
        chars = []
        for ch in line:
            cat = unicodedata.category(ch)
            if ch != " " and (cat in ("Cc", "Cf") or cat == "Zs"):
                found.append({"codepoint": f"U+{ord(ch):04X}", "line": i})
                chars.append(" ")
            else:
                chars.append(ch)
        out.append("".join(chars))
    return out, found


def number_re(sep, frm):
    """A count as the table prints it: digits in groups of three after the declared separator, or digits alone. Where
    the separator stands is checked by to_int(), so that a separator below thousands_from digits, or none at or above
    it, stops with its own message (adjustment 6)."""
    s = re.escape(sep)
    return rf"\d{{1,3}}(?:{s}\d{{3}})+|\d+"


def to_int(tok, sep, frm, where):
    digits = tok.replace(sep, "")
    if not digits.isdigit():
        raise PdfTableError(f"{where}: {tok!r} is not a count")
    grouped = sep in tok
    if grouped and len(digits) < frm:
        raise PdfTableError(f"{where}: {tok!r} has a separator of thousands below {frm} digits, which the table does not "
                            f"use (thousands_from {frm})")
    if not grouped and len(digits) >= frm:
        raise PdfTableError(f"{where}: {tok!r} has no separator of thousands at {len(digits)} digits, which the table "
                            f"uses from {frm} digits")
    return int(digits)


DECIMAL_COMMA = re.compile(r"(?<![\d,])\d+,(?:\d{1,2}|\d{4,})(?![\d,])")


def _decimals(p):
    return len(p.split(".")[1]) if "." in p else 0


ROUNDINGS = ("half_up", "half_even", "v1.5.0")


def share_roundings(n, N, printed):
    """Check (1), v1.6.0 (task item 1.4; R4 and D22 of the plan): the roundings of the share 100·n/N that give the
    printed percentage at its printed precision, of ROUNDINGS: the exact share (fractions.Fraction) rounded half up and
    half to even, and the formatting of v1.5.0, f"{share:.{d}f}" of the float share. They differ only at an exact tie
    (1/8 printed 13 or 12 at no decimal), and the formatting of v1.5.0 also at a tie that the float misses (3/2000 is
    the float 0.1499…). An empty list fails the check."""
    if not N:
        return []
    d = _decimals(printed)
    x = fractions.Fraction(100 * n * 10 ** d, N)
    lo = x.numerator // x.denominator
    rem, half = x - lo, fractions.Fraction(1, 2)
    up = lo + 1 if rem >= half else lo
    even = lo + 1 if rem > half or (rem == half and lo % 2 == 1) else lo

    def fmt(k):
        if d == 0:
            return str(k)
        t = str(k).rjust(d + 1, "0")
        return t[:-d] + "." + t[-d:]
    got = dict(zip(ROUNDINGS, (fmt(up), fmt(even), f"{100.0 * n / N:.{d}f}")))
    return [r for r in ROUNDINGS if got[r] == printed]


# ---- the rows ----------------------------------------------------------------------------------------------------------
def read_rows(lines, prof):
    """The rows of the table from the normalised lines of its page: (rows, skipped), each row {line, label, n, N, P,
    printed}. Stops on a line with numbers that does not read as a row, and on a decimal comma."""
    sep, frm = prof["thousands"], int(prof.get("thousands_from", 5))
    try:
        i0 = next(i for i, l in enumerate(lines) if prof["start"] in l)
    except StopIteration:
        raise PdfTableError(f"page {prof['page']}: no line holds the start of the table, {prof['start']!r}")
    try:
        i1 = next(i for i in range(i0 + 1, len(lines)) if prof["end"] in lines[i])
    except StopIteration:
        raise PdfTableError(f"page {prof['page']}: no line after the start holds the end of the table, {prof['end']!r}")
    num = number_re(sep, frm)
    cols = list(prof["columns"])
    pat = r"^\s*(?P<label>\S.*?)"
    for k, c in enumerate(cols):
        g = f"c{k}"
        pat += r"\s{2,}" + (rf"(?P<{g}>\d+\.\d+)" if c == "P" else rf"(?P<{g}>{num})")
    pat += r"(?=\s|$)"
    row_re = re.compile(pat)
    groups = prof.get("group_rows") or {}
    rows, skipped, current = [], [], {}
    for i in range(i0 + 1, i1):
        line = lines[i]
        if not line.strip():
            continue
        where = f"page {prof['page']}, line {i + 1}"
        dc = DECIMAL_COMMA.search(line)
        if dc:
            raise PdfTableError(f"{where}: {dc.group(0)!r} could be a decimal comma, which a count of the table does not "
                                f"hold: {line.strip()!r}")
        if line.strip() in groups:
            current = dict(groups[line.strip()])
            skipped.append({"line": i + 1, "text": line.strip(), "as": "group row"})
            continue
        m = row_re.match(line)
        if not m:
            if len(re.findall(r"\s{2,}\d", line)) >= 2:
                raise PdfTableError(f"{where}: a line with numbers that does not read as a row of the columns {cols}: "
                                    f"{line.strip()!r}")
            skipped.append({"line": i + 1, "text": line.strip(), "as": "text"})
            continue
        vals = {c: m.group(f"c{k}") for k, c in enumerate(cols)}
        label = re.sub(r"\s{2,}", "  ", m.group("label").strip())
        row = {"line": i + 1, "label": label, "printed": dict(vals, label=label), "groups": dict(current)}
        row["n"] = to_int(vals["n"], sep, frm, where)
        row["N"] = to_int(vals["N"], sep, frm, where)
        row["P"] = vals["P"]
        rows.append(row)
    return rows, skipped


def split_label(row, prof):
    """The categories of a row of grouping strata: those of its group row and those of its label."""
    sp = prof.get("label_split") or {}
    dims = sp.get("dims") or []
    if sp.get("by") == "columns":
        parts = [x.strip() for x in re.split(r"\s{2,}", row["label"])]
    else:
        parts = [x.strip() for x in row["label"].split(sp.get("by", ", "))]
    if len(parts) != len(dims):
        raise PdfTableError(f"page {prof['page']}, line {row['line']}: the label {row['label']!r} does not split into the "
                            f"{len(dims)} dimensions {dims} ({len(parts)} parts): a row of another table?")
    cats = dict(row["groups"])
    missing = [d for d in prof["dimensions"] if d not in cats and d not in dims]
    if missing:
        raise PdfTableError(f"page {prof['page']}, line {row['line']}: no group row above {row['label']!r} sets {missing}")
    cats.update(dict(zip(dims, parts)))
    return cats


def read_total_item(pdf, item, name):
    text, _ = normalise(page_text(pdf, item["page"], item.get("crop")))
    line = next((l for l in text if l.strip().startswith(item["line"])), None)
    if line is None:
        raise PdfTableError(f"total {name}: no line of page {item['page']} begins with {item['line']!r}")
    a = line.find(item["after"])
    b = line.find(item["before"], a + len(item["after"])) if a >= 0 else -1
    if a < 0 or b < 0:
        raise PdfTableError(f"total {name}: the line {line.strip()!r} does not hold {item['after']!r} … {item['before']!r}")
    tok = line[a + len(item["after"]):b].strip()
    dc = DECIMAL_COMMA.search(tok)
    if dc and name != "P":
        raise PdfTableError(f"total {name}: {tok!r} could be a decimal comma")
    if name == "P":
        if not re.fullmatch(r"\d+\.\d+", tok):
            raise PdfTableError(f"total P: {tok!r} is not a printed percentage")
        return tok, tok
    return to_int(tok, item.get("thousands", " "), int(item.get("thousands_from", 5)), f"total {name}"), tok


# ---- the extraction ---------------------------------------------------------------------------------------------------
def extract(pdf, profile_path, out, stem=None):
    """Reads the table, checks it, and writes the CSV, the record and the image of the page. Returns the record.
    Raises PdfTableError, with nothing written but the record of the failed checks, when a check fails."""
    profile_path = resolve_profile(profile_path)
    prof = load_profile(profile_path)
    stem = stem or os.path.splitext(os.path.basename(profile_path))[0]
    pdf_sha = sha256_file(pdf)
    if prof.get("pdf_sha256") and pdf_sha != prof["pdf_sha256"]:                         # v1.6.0, 4.4 (D11)
        raise PdfTableError(f"{os.path.basename(pdf)}: its SHA-256 ({pdf_sha[:12]}…) differs from that of the PDF of the "
                            f"table profile {os.path.basename(profile_path)} ({prof['pdf_sha256'][:12]}…), so the profile "
                            f"was made for another PDF. Question for the requester: is this the publication, and the "
                            f"version of it, that the request names?")
    os.makedirs(out, exist_ok=True)
    lines, chars = normalise(page_text(pdf, prof["page"], prof.get("crop")))
    rows, skipped = read_rows(lines, prof)
    rec = {"pdf": {"file": os.path.basename(pdf), "sha256": pdf_sha}, "doi": prof["doi"], "page": prof["page"],
           "table": prof["table"], "grouping": prof["grouping"],
           "profile": {"file": os.path.basename(profile_path), "sha256": sha256_file(profile_path),
                       "approved": is_approved(profile_path)},                               # v1.6.0, 4.4
           "poppler": poppler_version(), "characters_replaced": chars, "lines_skipped": skipped, "rows": [], "checks": {}}
    tot = prof["total"]
    if "row" in tot:
        trow = [r for r in rows if r["label"] == tot["row"]]
        if len(trow) != 1:
            raise PdfTableError(f"the total row {tot['row']!r} stands {len(trow)} times in the table")
        trow = trow[0]
        rows = [r for r in rows if r is not trow]
        total = {"label": trow["label"], "n": trow["n"], "N": trow["N"], "P": trow["P"],
                 "printed": trow["printed"], "line": trow["line"]}
    else:
        total = {"label": tot["label"], "printed": {}}
        for k in ("n", "N", "P"):
            if k in tot:
                total[k], total["printed"][k] = read_total_item(pdf, tot[k], k)
    problems = []
    for r in rows:
        share = 100.0 * r["n"] / r["N"] if r["N"] else float("nan")
        rnd = share_roundings(r["n"], r["N"], r["P"])                                   # v1.6.0, 1.4 (D22)
        ok = r["N"] > 0 and bool(rnd)
        entry = {"line": r["line"], "printed": r["printed"], "n": r["n"], "N": r["N"], "share": round(share, 6),
                 "share_check": ok, "share_roundings": rnd}
        if prof["grouping"] == "strata":
            entry["categories"] = split_label(r, prof)
        rec["rows"].append(entry)
        if not ok:
            problems.append(f"(1) line {r['line']}, {r['label']!r}: 100·{r['n']}/{r['N']} = {share:.4f} does not reproduce "
                            f"the printed {r['P']}")
    rec["checks"]["shares"] = not any(p.startswith("(1)") for p in problems)
    sn, sN = sum(r["n"] for r in rows), sum(r["N"] for r in rows)
    rec["checks"]["sum_n"] = sn == total.get("n")
    rec["checks"]["sum_N"] = sN == total.get("N")
    if not rec["checks"]["sum_n"] or not rec["checks"]["sum_N"]:
        problems.append(f"(2) the {len(rows)} rows sum to n {sn} and N {sN}; the printed total is n {total.get('n')} and "
                        f"N {total.get('N')}")
    if total.get("P") is not None and total.get("N"):
        ts = 100.0 * total["n"] / total["N"]
        total["share_roundings"] = share_roundings(total["n"], total["N"], total["P"])        # v1.6.0, 1.4 (D22)
        rec["checks"]["total_P"] = bool(total["share_roundings"])
        if not rec["checks"]["total_P"]:
            problems.append(f"the printed percentage of the total, {total['P']}, is not 100·{total['n']}/{total['N']} = "
                            f"{ts:.4f}")
    if prof["grouping"] == "strata":
        cats = [e["categories"] for e in rec["rows"]]
        dims = prof["dimensions"]
        levels = {d: list(dict.fromkeys(c[d] for c in cats)) for d in dims}
        combos = [tuple(c[d] for d in dims) for c in cats]
        grid = list(itertools.product(*[levels[d] for d in dims]))
        dup = sorted({c for c in combos if combos.count(c) > 1})
        miss = [g for g in grid if g not in combos]
        rec["checks"]["grid"] = not dup and not miss
        rec["grid"] = {d: levels[d] for d in dims}
        if dup:
            problems.append(f"the strata do not form the full grid: {', '.join(' / '.join(x) for x in dup)} stand more "
                            f"than once")
        if miss:
            problems.append(f"the strata do not form the full grid of {' × '.join(str(len(levels[d])) for d in dims)}: "
                            f"{', '.join(' / '.join(x) for x in miss)} missing")
    rec["total"] = total
    rec["checks"]["passed"] = not problems
    rec_path = os.path.join(out, f"{stem}_extraction.json")
    if problems:
        rec["problems"] = problems
        with open(rec_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(rec, f, ensure_ascii=False, indent=1)
        raise PdfTableError("the table does not pass its checks, and nothing is corrected by hand: " + "; ".join(problems))
    csv_path = os.path.join(out, f"{stem}.csv")
    data = csv_bytes(rec, prof)
    with open(csv_path, "wb") as f:
        f.write(data)
    rec["csv"] = {"file": os.path.basename(csv_path), "sha256": hashlib.sha256(data).hexdigest()}
    rec["image"] = os.path.basename(page_image(pdf, prof, os.path.join(out, f"{stem}_page")))
    with open(rec_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(rec, f, ensure_ascii=False, indent=1)
    return rec


def csv_bytes(rec, prof):
    """The long CSV from the parsed values only (adjustment 7)."""
    ms = prof.get("measures") or {}
    mn, mN = ms.get("n", "n"), ms.get("N", "N")
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    if prof["grouping"] == "areas":
        w.writerow([prof["area"], mn, mN])
        for e in rec["rows"]:
            w.writerow([e["printed"]["label"], e["n"], e["N"]])
        w.writerow([rec["total"]["label"], rec["total"]["n"], rec["total"]["N"]])
    else:
        dims = prof["dimensions"]
        w.writerow(dims + [mn, mN])
        for e in rec["rows"]:
            w.writerow([e["categories"][d] for d in dims] + [e["n"], e["N"]])
        w.writerow([prof.get("margin", "All")] * len(dims) + [rec["total"]["n"], rec["total"]["N"]])
    return buf.getvalue().encode("utf-8")


def page_image(pdf, prof, stem, dpi=110):
    """The page as PNG, cropped to the box of the profile."""
    cmd = ["pdftoppm", "-png", "-r", str(dpi), "-f", str(prof["page"]), "-l", str(prof["page"]), "-singlefile"]
    if prof.get("crop"):
        x, y, w, h = [int(round(v * dpi / 72.0)) for v in prof["crop"]]
        cmd += ["-x", str(x), "-y", str(y), "-W", str(w), "-H", str(h)]
    r = subprocess.run(cmd + [pdf, stem], capture_output=True, text=True)
    if r.returncode != 0:
        raise PdfTableError(f"pdftoppm could not draw page {prof['page']}: {r.stderr.strip()}")
    return stem + ".png"


def reread(pdf, profile_path, csv_path, record, work):
    """Stage 1 and run (V26): the table read again from the PDF gives the bytes of the CSV of the specification.
    Returns the problems, the versions of poppler named where the bytes differ (adjustment 7)."""
    probs = []
    with open(record, encoding="utf-8") as f:
        old = json.load(f)
    if sha256_file(pdf) != old["pdf"]["sha256"]:
        return [f"{os.path.basename(pdf)}: SHA-256 differs from the record of its extraction"]
    try:
        new = extract(pdf, profile_path, work, stem="reread")
    except PdfTableError as e:
        return [f"the table read again from {os.path.basename(pdf)} does not pass: {e}"]
    if sha256_file(csv_path) != new["csv"]["sha256"]:
        probs.append(f"{os.path.basename(csv_path)} differs from the table read again from {os.path.basename(pdf)} (the "
                     f"record names poppler {old.get('poppler')}, this run uses poppler {new.get('poppler')}): nothing is "
                     f"corrected by hand")
    return probs


def main(argv=None):
    ap = argparse.ArgumentParser(description="One table of a published PDF into the long CSV of the hub, with its checks")
    sub = ap.add_subparsers(dest="cmd", required=True)
    x = sub.add_parser("extract")
    x.add_argument("--pdf", required=True)
    x.add_argument("--profile", required=True)
    x.add_argument("--out", required=True)
    x.add_argument("--stem")
    a = ap.parse_args(argv)
    try:
        rec = extract(a.pdf, a.profile, a.out, a.stem)
    except PdfTableError as e:
        print(f"STOP: {e}")
        return 1
    c = rec["checks"]
    print(f"{rec['pdf']['file']}, page {rec['page']}, Table {rec['table']} (doi:{rec['doi']}): {len(rec['rows'])} rows; "
          f"(1) every share reproduces its printed percentage: {c['shares']}; (2) the rows sum to the printed total: "
          f"{c['sum_n'] and c['sum_N']}" + (f"; the full grid: {c['grid']}" if "grid" in c else "")
          + f"; {len(rec['characters_replaced'])} invisible characters replaced; CSV {rec['csv']['file']} "
          f"(SHA-256 {rec['csv']['sha256'][:12]}…)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
