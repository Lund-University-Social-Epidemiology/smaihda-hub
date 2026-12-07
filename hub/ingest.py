"""
hub/ingest.py: reads a source file with its source profile into a list of cells.

Starts from read_workbook(), norm_age(), ym_iso() and symbol() of
SI-7_build_stratum_tables_VT.py (VT package v1.9.1, SHA-256 in docs/design/step1_inventory.csv).

Adaptations (each change from the VT program):
  A1. The layout (title row, period rows, measure row, first data row, number of index columns,
      footer text, month names) is read from the profile, not written in the program.
  A2. The title check uses source.title_startswith of the spec in place of the VT title.
  A3. The index column names are read from the measure row and returned; the VT program asserted
      ["Region", "Kön", "Ålder", "Fas"].
  A4. The measure names of each period block are checked against source.measures of the spec, in
      order, in place of the five VT measures; the measures keep their published names, not the
      VT short names (within90, over90, ...).
  A5. Label normalisation (en dash and em dash to hyphen, strip) applies to every index column, as
      the profile states, not to the age column only.
  A6. The codes for non-numeric cells and their status (masked, unreported) come from the profile.
  A7. A cell is returned as {"index": {column: label}, "period": "YYYY-MM", "values": {measure:
      value}}, in place of the VT dictionary with fixed keys.
  A8. v1.2.0, item 1: an annual export (layout.period_format year, profile socialstyrelsen_sdb_year): a year row and
      no month row, and the period is the year ("2025"), checked against the periods of the spec by the build. The
      number of index columns is layout.index_columns or, left out, the columns before the first cell of the year row.
  A9. v1.3.0, R1: when the measures of a period block differ from source.measures, the stop names the number of index
      columns used, whether it came from the profile or the year row, and the number that the year row counts.
  A9b. v1.2.0, item 2: with margins.generate, the margins of each area and of the nation are built as sums of the strata,
      by _margins() as in read_long_csv. (Labelled A9 until v1.6.0, which gives each label of this docstring once, 5.10.)
  A10. v1.4.0, the known defect B3 of v1.2.0 and v1.3.0: the source records whether its margins were published or
      built by the hub, margins_built = "strata" (margins.generate, in both readers) or "records" (the microdata
      reader), so that the data report, the full report and Figure 1 no longer call built totals published.
Unchanged: the carry-forward of the merged year and month cells, the footer check, the use of year
and month together as the key (Juli occurs in two years), and the rejection of any other value.

New readers (not in VT; build prompt, source profiles):
  read_long_csv        a long aggregated table: one row per area, sociodemographic stratum or margin, and period,
                       one column per measure (profile long_table). Values are counts or the codes of the profile.
                       With layout.period_column none, the table is one period, the single period of the spec; with
                       margins.generate, the margins of each area and of the nation are built as exact sums (a
                       stratum table in the ESS schema, profile stratum_table); a category matches the spec by its
                       label or its code; weight sums named in the spec (<prefix>_sum ...) are carried. v1.2.0, item 2:
                       an area-period whose every cell is not reported gets an area total with that code (area-wide
                       non-reporting), where v1.1.0 refused any code; a masked cell, or an area-period with some cells
                       not reported, stops.
  read_table           (v1.1.0, item 5) the rows of a long table as text, from a CSV file (delimiter, encoding) or from
                       a sheet of an Excel workbook (layout.format xlsx, or a file ending in .xlsx; layout.sheet, default
                       the first sheet), with the column names in layout.header_row (default 1), the rows above it left
                       out and the empty rows below it skipped. A whole number stored by Excel as 12.0 is read as 12, as
                       in a CSV file. read_long_csv and the command inspect read every long table through it, so that an
                       Excel file and its CSV twin give the same cells.
  read_microdata_csv   open anonymised survey microdata, one row per respondent (profile microdata_csv). The
                       records are aggregated into the same cells: every area by stratum by period of the spec,
                       with zero where no respondent falls, and the margins of the area and of the nation as exact
                       sums, so that the build checks run as for published tables. A record whose area or
                       category is not in the spec, or whose outcome is missing or not valid, is left out and
                       counted. Survey weights (spec weights with a column) give the engine's weight sums per cell
                       (<prefix>_sum, _cases, _noncases, _sq_cases, _sq_noncases, as SI-7 of the ESS S1 File
                       computes them), kept beside the counts. Microdata that are personal data are never read:
                       the data gate of the project instructions comes first.
"""
import csv
import os
import collections
import re
import warnings

import openpyxl

from hub import spec as specmod

# The exports of the statistical database carry no default style; openpyxl warns and applies its own.
warnings.filterwarnings("ignore", message="Workbook contains no default style", category=UserWarning)


def complement(spec, src, codes):
    """V27 (v1.5.0, D15; Johan, 2026-12-06): for each outcome with case_from complement, the analysed case of every cell,
    margins included, as the denominator minus the published count, under the measure that hub/spec.py case_measure()
    names. A code (masked, not reported) of either stays a code: the complement of a masked count is masked. A published
    total becomes the total of the denominator minus the total of the count, so that the totals reconcile on the analysed
    case. A count larger than its denominator stops, with the cell named. Formed for every reader, before the statuses,
    the totals and the masking handlings; the counts of the cells by status are those of the file. The survey-weight
    sums of the outcome (microdata, or the weight columns of a stratum table) are those of the analysed case: the sums of
    the cases and of the non-cases swap. In microdata, naming the unfavourable values in case_values gives the same
    counts, since a record with a missing or invalid outcome is left out of both."""
    for o in spec["outcomes"]:
        if specmod.case_from(o) != "complement":
            continue
        name, den, cas = specmod.case_measure(o), o["denominator"], o["case"]
        flt = o.get("filter") or {}
        for c in src["cells"]:
            v = c["values"]
            if name in v or den not in v or cas not in v or any(c["index"].get(k) != x for k, x in flt.items()):
                continue
            d_, c_ = v[den], v[cas]
            if cell_status(c_, codes) != "int":
                v[name] = c_
            elif cell_status(d_, codes) != "int":
                v[name] = d_
            else:
                if int(c_) > int(d_):
                    idx = ", ".join(f"{k if k is not None else 'area'} {x}" for k, x in c["index"].items())
                    raise IngestError(f"outcome {o['alias']}: the published count {cas} {c_} is larger than its "
                                      f"denominator {den} {d_} in the row {idx}, period {c['period']}, so the complement "
                                      f"(case_from complement) would be negative. Question for the user: are the "
                                      f"columns of the count and of the denominator the right ones?")
                v[name] = int(d_) - int(c_)
            if "status" in c:
                c["status"][name] = cell_status(v[name], codes)
            w = (c.get("weights") or {}).get(o["alias"])
            if w:                                     # the weight sums of the analysed case: cases and non-cases swap
                sw = dict(w)                          # <prefix>_cases with _noncases, <prefix>_sq_cases with _sq_noncases
                for k in [k for k in w if k.endswith("_cases") and not k.endswith("_noncases")]:
                    sw[k], sw[k[:-6] + "_noncases"] = w[k[:-6] + "_noncases"], w[k]
                c["weights"][o["alias"]] = sw
        if name not in src["measures"]:
            src["measures"] = list(src["measures"]) + [name]
    return src


def internal(spec, cells, generated):
    """V25 (v1.5.0, D2): the single area of design strata, which no source holds. Every cell of the source gets it, and,
    where the source publishes its margins, each margin row is also the national margin of its kind, so that the build
    reads the national row as both the total of the single area and the national total, as a source of two_level with
    one area would publish them. Margins built by the reader (margins.generate, the microdata) hold both already."""
    if not specmod.internal_area(spec):
        return cells
    lab, am = spec["area"]["categories"][0]["label"], spec["area"]["margin"]
    dmarg = {d["variable"]: d["margin"] for d in spec["sociodemographic"]}
    for c in cells:
        c["index"][None] = lab
    if generated:
        return cells
    nat = []
    for c in cells:
        if any(c["index"].get(v) == m for v, m in dmarg.items()):
            idx = dict(c["index"])
            idx[None] = am
            nat.append(dict(c, index=idx))
    return cells + nat


class IngestError(Exception):
    pass


def normalise_label(v, rules):
    if not isinstance(v, str):
        return v
    if rules.get("dash_to_hyphen"):
        v = v.replace("–", "-").replace("—", "-")
    if rules.get("strip"):
        v = v.strip()
    return v


def period_iso(year, month, month_names):
    if month not in month_names:
        raise IngestError(f"unknown month name {month!r}")
    return "%s-%02d" % (year, month_names.index(month) + 1)


def cell_status(v, codes):
    """'int' for a count, else the status of the code in the profile; anything else stops."""
    if isinstance(v, int) and not isinstance(v, bool):
        return "int"
    if isinstance(v, float) and v.is_integer():
        return "int"
    if isinstance(v, str) and v in codes:
        return codes[v]["status"]
    raise IngestError(f"unexpected cell value {v!r}")


def wide_index_columns(ws, lay):
    """v1.2.0, item 1: the number of index columns, layout.index_columns of the profile or, left out, the columns before
    the first cell of the year row (the year is merged over the measure columns of its period)."""
    if lay.get("index_columns") is not None:
        return int(lay["index_columns"])
    yr_row = lay["period_rows"]["year"]
    first = next((c for c in range(1, ws.max_column + 1) if ws.cell(yr_row, c).value is not None), None)
    if first is None or first < 2:
        raise IngestError(f"row {yr_row}, the year row of the profile, holds no year after the index columns")
    return first - 1


def inspect_wide(path, profile, limit=30):
    """R2 (v1.4.0): what a wide export holds, read with its profile and no specification, for the command inspect: the
    title row, the index columns counted from the year row (or layout.index_columns) with their values (the areas, the
    categories and the margin labels), the period rows and the periods, the measures of each period block, the codes
    found with their counts and their meaning in the profile, and the footer. Returns the lines to print. A file that the
    reader cannot read (no year in the year row, a footer that the profile does not name, a row after the footer) stops
    with IngestError, as stage1 would."""
    lay = profile["layout"]
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb.active
    yearly = lay.get("period_format", "year_month") == "year"
    nidx = wide_index_columns(ws, lay)
    src_n = "layout.index_columns of the profile" if lay.get("index_columns") is not None else "counted from the year row"
    yr_row = lay["period_rows"]["year"]
    mo_row = None if yearly else lay["period_rows"]["month"]
    mrow, ncol, last = lay["measure_row"], ws.max_column, ws.max_row
    footer = ws.cell(last, 1).value
    if not str(footer).startswith(lay["footer"]["startswith"]):
        raise IngestError(f"the last row holds {footer!r}, not the footer that the profile names "
                          f"({lay['footer']['startswith']!r} ...)")
    if any(ws.cell(last, c).value is not None for c in range(2, ncol + 1)):
        raise IngestError(f"the footer row ({last}) has values beyond its first cell: a row after the footer, or the "
                          f"footer read as data")
    names = [ws.cell(mrow, c).value for c in range(1, nidx + 1)]
    blocks, cur_y, cur_m = collections.OrderedDict(), None, None
    for c in range(nidx + 1, ncol + 1):
        if ws.cell(yr_row, c).value is not None:
            cur_y = str(ws.cell(yr_row, c).value)
        if mo_row is not None and ws.cell(mo_row, c).value is not None:
            cur_m = str(ws.cell(mo_row, c).value)
        blocks.setdefault((cur_y, cur_m), []).append(ws.cell(mrow, c).value)

    def per(y, m):
        if yearly:
            return y
        try:
            return period_iso(y, m, lay.get("month_names"))
        except IngestError:
            return f"{y} {m}"
    rules = profile.get("label_normalisation", {})
    vals = [collections.OrderedDict() for _ in range(nidx)]
    codes = collections.Counter()
    n_rows = 0
    for r in range(lay["first_data_row"], last):
        n_rows += 1
        for i in range(nidx):
            v = normalise_label(ws.cell(r, i + 1).value, rules)
            vals[i][v] = vals[i].get(v, 0) + 1
        for c in range(nidx + 1, ncol + 1):
            v = ws.cell(r, c).value
            if v is not None and not isinstance(v, (int, float)):
                codes[str(v).strip()] += 1
    known = profile.get("codes") or {}
    L = [f"{os.path.basename(path)}: a wide export read with the reader wide_xlsx, {n_rows} data rows, {ncol} columns",
         f"  title (row {lay['title_row']}): {ws.cell(lay['title_row'], 1).value!r}",
         f"  index columns: {nidx} ({src_n}), named in the measure row (row {mrow})"]
    for i, nm in enumerate(names):
        d = vals[i]
        more = " ..." if len(d) > limit else ""
        L.append(f"    {nm}: {len(d)} values: " + ", ".join(f"{k!r} ({v})" for k, v in list(d.items())[:limit]) + more)
    L.append(f"  period rows: the year in row {yr_row}" + ("" if yearly else f", the month in row {mo_row}"))
    L.append(f"  periods: {len(blocks)}: " + ", ".join(per(y, m) for (y, m) in blocks))
    ms = list(blocks.values())
    if all(m == ms[0] for m in ms):
        L.append(f"  measures of every period block ({len(ms[0])}): " + "; ".join(map(str, ms[0])))
    else:
        for (y, m), v in blocks.items():
            L.append(f"  measures of {per(y, m)} ({len(v)}): " + "; ".join(map(str, v)))
    L.append("  codes found in the data cells: " + (", ".join(
        f"{k!r} ({v}{', ' + known[k]['meaning'] if k in known else ', not a code of the profile'})" for k, v in codes.most_common())
        or "none"))
    L.append(f"  footer (row {last}): {footer!r}")
    return L


def read_wide_xlsx(path, profile, spec):
    lay = profile["layout"]
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb.active
    title = ws.cell(lay["title_row"], 1).value
    want = spec["source"].get("title_startswith")
    if want and not str(title).startswith(want):
        raise IngestError(f"title {title!r} does not start with {want!r}")
    nidx = wide_index_columns(ws, lay)                                                     # v1.2.0, item 1
    yearly = lay.get("period_format", "year_month") == "year"                              # v1.2.0, item 1
    first_val_col = nidx + 1
    ncol = ws.max_column
    yr_row = lay["period_rows"]["year"]
    mo_row = None if yearly else lay["period_rows"]["month"]
    year, month, cur_y, cur_m = {}, {}, None, None
    for c in range(first_val_col, ncol + 1):
        if ws.cell(yr_row, c).value is not None:
            cur_y = str(ws.cell(yr_row, c).value)
        if mo_row is not None and ws.cell(mo_row, c).value is not None:
            cur_m = str(ws.cell(mo_row, c).value)
        year[c], month[c] = cur_y, cur_m
    mrow = lay["measure_row"]
    index_names = [ws.cell(mrow, c).value for c in range(1, nidx + 1)]
    if any(v is None for v in index_names):
        raise IngestError(f"row {mrow}, the measure row, names no index column in column(s) "
                          f"{[c + 1 for c, v in enumerate(index_names) if v is None]}")
    meas = {c: ws.cell(mrow, c).value for c in range(first_val_col, ncol + 1)}
    last = ws.max_row
    footer = ws.cell(last, 1).value
    if not str(footer).startswith(lay["footer"]["startswith"]):
        raise IngestError(f"footer {footer!r}")
    if any(ws.cell(last, c).value is not None for c in range(2, ncol + 1)):
        raise IngestError("footer row has values beyond its first cell")
    month_names = lay.get("month_names")

    def period(y, m):
        if yearly:                                                                          # v1.2.0, item 1
            if y is None or not re.fullmatch(r"\d{4}", y):
                raise IngestError(f"row {yr_row}, the year row, holds {y!r}, not a year")
            return y
        return period_iso(y, m, month_names)
    blocks = collections.OrderedDict()
    for c in range(first_val_col, ncol + 1):
        blocks.setdefault((year[c], month[c]), []).append(meas[c])
    expected = list(spec["source"]["measures"])
    if lay.get("same_measures_in_every_period", True):
        for k, v in blocks.items():
            if v != expected:
                # A9 (v1.3.0, R1): the stop names the index columns used, where the count came from, and the count of the
                # year row, since a wrong count shifts every measure block
                yr = wide_index_columns(ws, {"period_rows": lay["period_rows"]})
                src_ = "layout.index_columns of the profile" if lay.get("index_columns") is not None else "the year row"
                raise IngestError(f"period {k[0] if yearly else k}: measures {v} differ from source.measures {expected}. "
                                  f"The reader used {nidx} index columns, from {src_}, and the year row counts {yr}"
                                  + (f": the profile's layout.index_columns does not fit this file; leave it out, so that "
                                     f"the index columns are counted from the year row" if yr != nidx else
                                     ": check source.measures against the measure row of the file"))
    periods = [period(y, m) for (y, m) in blocks]
    rules = profile.get("label_normalisation", {})
    cells = []
    for r in range(lay["first_data_row"], last):
        idx = {index_names[i]: normalise_label(ws.cell(r, i + 1).value, rules) for i in range(nidx)}
        rec = collections.OrderedDict()
        for c in range(first_val_col, ncol + 1):
            rec.setdefault((year[c], month[c]), {})[meas[c]] = ws.cell(r, c).value
        for (y, m), vals in rec.items():
            cells.append(dict(index=idx, period=period(y, m), values=vals))
    cells = internal(spec, cells, bool(profile.get("margins", {}).get("generate")))         # V25 (v1.5.0)
    if profile.get("margins", {}).get("generate"):                                          # v1.2.0, item 2
        dims = [d["variable"] for d in spec["sociodemographic"]]
        filt_vars = [c for c in index_names if c != spec["area"]["variable"] and c not in dims]
        cells += _margins(spec, cells, filt_vars, expected, [], profile.get("codes", {}))
    return dict(title=str(title), footer=str(footer), index_names=index_names, measures=expected,
                periods=periods, cells=cells, n_data_rows=last - lay["first_data_row"], n_cols=ncol,
                margins_built="strata" if profile.get("margins", {}).get("generate") else None)       # v1.4.0, B3


def _count(v, codes):
    """A value of a CSV: a count as int, a code of the profile as it stands; anything else stops."""
    v = v.strip() if isinstance(v, str) else v
    if isinstance(v, str) and v in codes:
        return v
    try:
        x = float(v)
    except (TypeError, ValueError):
        raise IngestError(f"unexpected cell value {v!r}")
    if not x.is_integer():
        raise IngestError(f"a count that is not whole: {v!r}")
    return int(x)


def _label_map(spec):
    """For each index column, the value of the file to the label of the spec (by label or by code)."""
    def m(cats):
        out = {}
        for c in cats:
            out[str(c["label"])] = c["label"]
            if c.get("code") is not None:
                out[str(c["code"])] = c["label"]
        return out
    out = {spec["area"]["variable"]: m(spec["area"]["categories"])}
    out[spec["area"]["variable"]][str(spec["area"].get("margin"))] = spec["area"].get("margin")
    for d in spec["sociodemographic"]:
        out[d["variable"]] = m(d["categories"])
        out[d["variable"]][str(d.get("margin"))] = d.get("margin")
    return out


def table_format(path, lay):
    """csv or xlsx: layout.format of the profile, else the extension of the file."""
    return lay.get("format") or ("xlsx" if str(path).lower().endswith((".xlsx", ".xlsm")) else "csv")


def _text(v):
    """A cell of a workbook as the text a CSV file would hold."""
    if v is None:
        return ""
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def read_table(path, lay):
    """(header, rows): the column names and the rows of a long table as dictionaries of text (v1.1.0, item 5)."""
    hr = int(lay.get("header_row", 1))
    if table_format(path, lay) == "xlsx":
        wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
        sheet = lay.get("sheet")
        if sheet is not None and sheet not in wb.sheetnames:
            raise IngestError(f"the workbook {os.path.basename(path)} has no sheet {sheet!r} (sheets: {wb.sheetnames})")
        ws = wb[sheet] if sheet is not None else wb.worksheets[0]
        all_rows = [[_text(v) for v in r] for r in ws.iter_rows(values_only=True)]
        wb.close()
        if len(all_rows) < hr:
            raise IngestError(f"the sheet has no header row {hr}")
        header = all_rows[hr - 1]
        while header and header[-1] == "":
            header = header[:-1]
        rows = []
        for r in all_rows[hr:]:
            if not any(x.strip() for x in r):
                continue
            rows.append({h: (r[i] if i < len(r) else "") for i, h in enumerate(header)})
        return header, rows
    with open(path, newline="", encoding=lay.get("encoding", "utf-8-sig")) as f:
        for _ in range(hr - 1):
            f.readline()
        rd = csv.DictReader(f, delimiter=lay.get("delimiter", ","))
        header = rd.fieldnames or []
        rows = list(rd)
    return header, rows


def read_long_csv(path, profile, spec):
    lay = profile["layout"]
    rules = profile.get("label_normalisation", {})
    codes = profile.get("codes", {})
    area_var = spec["area"]["variable"]
    per_var = None if lay.get("period_column") == "none" else spec["period"]["variable"]
    periods_spec = [str(p) for p in spec["period"]["periods"]]
    if per_var is None and len(periods_spec) != 1:
        raise IngestError("a table without a period column is one period: the spec must name a single period")
    dims = spec["sociodemographic"]
    dim_vars = [d["variable"] for d in dims]
    filt_vars = sorted({k for o in spec["outcomes"] for k in (o.get("filter") or {})})
    index_names = ([] if area_var is None else [area_var]) + dim_vars + filt_vars          # V25: no area column in strata
    measures = list(spec["source"]["measures"])
    wcols = [f"{w['prefix']}{x}" for w in spec.get("weights") or [] for x in WEIGHT_SUMS]
    lmap = _label_map(spec)
    header, rows = read_table(path, lay)                                                   # v1.1.0: CSV or Excel
    missing = [c for c in index_names + ([per_var] if per_var else []) + measures + wcols if c not in header]
    if missing:
        raise IngestError(f"columns {missing} of the spec are not in the file {os.path.basename(path)}")
    cells, periods = [], []
    for r in rows:
        per = str(r[per_var]).strip() if per_var else periods_spec[0]
        if per not in periods:
            periods.append(per)
        idx = {}
        for c in index_names:
            v = normalise_label(r[c], rules)
            idx[c] = lmap.get(c, {}).get(v, v)
        cell = dict(index=idx, period=per, values={m: _count(r[m], codes) for m in measures})
        if wcols:
            ws = {x: float(r[x]) for x in wcols}
            cell["weights"] = {o["alias"]: ws for o in spec["outcomes"]
                               if all(idx.get(k) == v for k, v in (o.get("filter") or {}).items())}
        cells.append(cell)
    gen = bool(profile.get("margins", {}).get("generate"))
    cells = internal(spec, cells, gen)                                                     # V25 (v1.5.0)
    if gen:
        cells += _margins(spec, cells, filt_vars, measures, wcols, codes)                  # v1.2.0, item 2: codes
    return dict(title=os.path.basename(path), footer="", index_names=index_names, measures=measures, periods=periods,
                cells=cells, n_data_rows=len(rows), n_cols=len(header),
                margins_built="strata" if profile.get("margins", {}).get("generate") else None)       # v1.4.0, B3


def _margins(spec, cells, filt_vars, measures, wcols, codes=None):
    """The margins of each area and of the nation as exact sums of the stratum cells (profile margins.generate), for the
    readers long_csv and wide_xlsx (v1.2.0, item 2). A masked cell stops: the margins cannot then be formed. An
    area-period whose every cell is not reported (a code of status unreported, as "--") gets an area total with that code,
    so that the build classifies it as area-wide non-reporting, as with published margins, and the national total of the
    period is the sum of the areas that report (Johan, STOP A of v1.2.0, question 4); an area-period with some cells not
    reported and others counted stops, since its total cannot be formed."""
    codes = codes or {}
    area_var, am = spec["area"]["variable"], spec["area"]["margin"]
    dmarg = {d["variable"]: d["margin"] for d in spec["sociodemographic"]}
    groups = collections.OrderedDict()
    for c in cells:
        if c["index"][area_var] == am or any(c["index"][v] == m for v, m in dmarg.items()):
            raise IngestError(f"margins.generate: the file holds published margins ({c['index']} {c['period']}), which "
                              f"the profile would add to the margins it builds. Read the file with a profile without "
                              f"margins.generate, or the strata only with it")
        f = tuple(c["index"][k] for k in filt_vars)
        groups.setdefault((c["index"][area_var], c["period"], f), []).append(c)

    def status(v):
        return "count" if cell_status(v, codes) == "int" else codes[v]["status"]
    q = ("Question for the user: does the source publish the margins (the area totals, the national totals and the "
         "one-way margins), for example in an export with the totals? Then read it with a profile without "
         "margins.generate")
    order = collections.OrderedDict()                       # the order of v1.1.0: each area, then the nation, as first met
    for c in cells:
        f = tuple(c["index"][k] for k in filt_vars)
        order.setdefault((c["index"][area_var], c["period"], f))
        order.setdefault((am, c["period"], f))
    built, nat = {}, collections.OrderedDict()
    own = not spec["sociodemographic"]                     # V25: design areas, each area row is its own total
    for (a, per, f), cs in groups.items():
        st = [status(v) for c in cs for v in c["values"].values()]
        where = f"{a} {per}" + (f" {' '.join(map(str, f))}" if f else "")
        if "masked" in st:
            raise IngestError(f"margins.generate: {where} holds a masked cell, so its margins cannot be formed as sums of "
                              f"the strata. {q}")
        n = nat.setdefault((per, f), dict(values={m: 0 for m in measures}, w={x: 0.0 for x in wcols}, outs={},
                                          reporting=0, code=None))
        idx = {area_var: a, **dmarg, **dict(zip(filt_vars, f))}
        if all(x == "unreported" for x in st):
            code = next(v for c in cs for v in c["values"].values())
            if not own:
                built[(a, per, f)] = dict(index=idx, period=per, values={m: code for m in measures})
            n["code"] = n["code"] or code
            continue
        if "unreported" in st:
            raise IngestError(f"margins.generate: {where} has some stratum cells not reported and others counted, so its "
                              f"area total cannot be formed. {q}")
        t = dict(values={m: 0 for m in measures}, w={x: 0.0 for x in wcols}, outs={})
        for c in cs:
            for m in measures:
                v = int(c["values"][m])
                t["values"][m] += v
                n["values"][m] += v
            for al, ws in (c.get("weights") or {}).items():
                t["outs"][al] = n["outs"][al] = True
                for x in wcols:
                    t["w"][x] += ws[x]
                    n["w"][x] += ws[x]
        n["reporting"] += 1
        if own:
            continue
        cell = dict(index=idx, period=per, values=t["values"])
        if wcols:
            cell["weights"] = {al: dict(t["w"]) for al in t["outs"]}
        built[(a, per, f)] = cell
    for (per, f), n in nat.items():
        idx = {area_var: am, **dmarg, **dict(zip(filt_vars, f))}
        if not n["reporting"]:                                       # no area reports the period
            built[(am, per, f)] = dict(index=idx, period=per, values={m: n["code"] for m in measures})
            continue
        cell = dict(index=idx, period=per, values=n["values"])
        if wcols:
            cell["weights"] = {al: dict(n["w"]) for al in n["outs"]}
        built[(am, per, f)] = cell
    return [built[k] for k in order if k in built]


WEIGHT_SUMS = ["_sum", "_cases", "_noncases", "_sq_cases", "_sq_noncases"]


def read_microdata_csv(path, profile, spec):
    lay = profile["layout"]
    rules = profile.get("label_normalisation", {})
    miss = set(lay.get("missing", ["", "NA"]))
    area_var = spec["area"]["variable"]
    dims = spec["sociodemographic"]
    per_var = spec["period"].get("variable")
    periods_spec = [str(p) for p in spec["period"]["periods"]]
    outs = spec["outcomes"]
    for o in outs:
        if not o.get("microdata", {}).get("variable"):
            raise IngestError(f"outcome {o['alias']}: microdata.variable missing (the column of the outcome)")
    weights = spec.get("weights") or []
    for w in weights:
        if not w.get("column"):
            raise IngestError(f"weights {w['prefix']}: column missing (the column of the weight in the microdata)")

    def matcher(cats):
        m = {}
        for c in cats:
            m[str(c["label"])] = c["label"]
            if c.get("code") is not None:
                m[str(c["code"])] = c["label"]
        return m
    area_m = matcher(spec["area"]["categories"])
    one = spec["area"]["categories"][0]["label"] if area_var is None else None             # V25: design strata
    dim_m = [matcher(d["categories"]) for d in dims]
    with open(path, newline="", encoding=lay.get("encoding", "utf-8")) as f:
        rd = csv.DictReader(f, delimiter=lay.get("delimiter", ","))
        header = rd.fieldnames or []
        need = ([] if area_var is None else [area_var]) + [d["variable"] for d in dims] + [o["microdata"]["variable"] for o in outs] + [w["column"] for w in weights]
        if per_var and per_var in header:
            need.append(per_var)
        missing = [c for c in need if c not in header]
        if missing:
            raise IngestError(f"columns {missing} are not in the file {os.path.basename(path)}")
        rows = list(rd)
    if not (per_var and per_var in header) and len(periods_spec) != 1:
        raise IngestError("the file has no period column, so the spec must name a single period")
    excluded = collections.Counter()
    acc = collections.defaultdict(lambda: collections.defaultdict(float))
    for r in rows:
        a = one if area_var is None else area_m.get(normalise_label(r[area_var], rules))
        cats = tuple(m.get(normalise_label(r[d["variable"]], rules)) for d, m in zip(dims, dim_m))
        per = str(r[per_var]).strip() if (per_var and per_var in header) else periods_spec[0]
        if a is None:
            excluded["area not in the spec"] += 1
            continue
        if None in cats:
            excluded["category not in the spec"] += 1
            continue
        if per not in periods_spec:
            excluded["period not in the spec"] += 1
            continue
        for o in outs:
            md = o["microdata"]
            v = str(r[md["variable"]]).strip()
            valid = v not in miss and (not md.get("valid_values") or v in [str(x) for x in md["valid_values"]])
            if not valid:
                excluded[f"{o['alias']}: outcome missing or not valid"] += 1
                continue
            y = 1 if v in [str(x) for x in md["case_values"]] else 0
            for key in [(a, cats, per)]:
                c = acc[key]
                c[o["denominator"]] += 1
                c[o["case"]] += y
                for w in weights:
                    wt = float(r[w["column"]])
                    if not wt > 0:
                        raise IngestError(f"weight {w['column']}: a value that is not positive ({r[w['column']]!r})")
                    p = f"{o['alias']}.{w['prefix']}"
                    c[p + "_sum"] += wt
                    c[p + "_cases"] += wt * y
                    c[p + "_noncases"] += wt * (1 - y)
                    c[p + "_sq_cases"] += wt * wt * y
                    c[p + "_sq_noncases"] += wt * wt * (1 - y)
    measures = []
    for o in outs:
        measures += [m for m in (o["case"], o["denominator"]) if m not in measures]
    am, dmarg = spec["area"]["margin"], [d["margin"] for d in dims]
    import itertools
    grid = list(itertools.product(*[[c["label"] for c in d["categories"]] for d in dims]))
    cells = []

    def emit(alab, cats, per, c):
        idx = {area_var: alab, **{d["variable"]: x for d, x in zip(dims, cats)}}
        vals = {m: int(round(c.get(m, 0))) for m in measures}
        wts = {o["alias"]: {f"{w['prefix']}{s}": c.get(f"{o['alias']}.{w['prefix']}{s}", 0.0) for w in weights
                            for s in WEIGHT_SUMS} for o in outs} if weights else None
        cell = dict(index=idx, period=per, values=vals)
        if wts:
            cell["weights"] = wts
        cells.append(cell)
    for per in periods_spec:
        nat = collections.defaultdict(float)
        for a in spec["area"]["categories"]:
            tot = collections.defaultdict(float)
            for cats in grid:
                c = acc.get((a["label"], cats, per), {})
                emit(a["label"], cats, per, c)
                for k, v in c.items():
                    tot[k] += v
            if dims:                                         # V25: in design areas the area cell is its own total
                emit(a["label"], tuple(dmarg), per, tot)
            for k, v in tot.items():
                nat[k] += v
        emit(am, tuple(dmarg), per, nat)
    return dict(title=os.path.basename(path), footer="",
                index_names=([] if area_var is None else [area_var]) + [d["variable"] for d in dims],
                measures=measures, periods=periods_spec, cells=cells, n_data_rows=len(rows), n_cols=len(header),
                records_excluded=dict(excluded), margins_built="records")                               # v1.4.0, B3


READERS = {"wide_xlsx": read_wide_xlsx, "long_csv": read_long_csv, "microdata_csv": read_microdata_csv}


def read_source(path, profile, spec):
    reader = profile["reader"]
    if reader not in READERS:
        raise IngestError(f"no reader {reader!r}")
    out = READERS[reader](path, profile, spec)
    codes = profile.get("codes", {})
    # status of every value; one code per row and period where the profile says so
    sym = collections.Counter()
    for c in out["cells"]:
        st = {k: cell_status(v, codes) for k, v in c["values"].items()}
        c["status"] = st
        for s in st.values():
            sym[s] += 1
        if profile.get("same_code_in_a_row_period") and len(set(st.values())) > 1:
            raise IngestError(f"mixed codes in a row-period: {c['index']} {c['period']}")
        if len(set(st.values())) == 1:
            c["row_status"] = next(iter(st.values()))
        else:
            c["row_status"] = "mixed"
    # codes by their symbol, for the report
    by_symbol = collections.Counter()
    for c in out["cells"]:
        for v in c["values"].values():
            by_symbol["int" if cell_status(v, codes) == "int" else v] += 1
    out["status_counts"] = dict(sym)
    out["symbol_counts"] = dict(by_symbol)
    complement(spec, out, codes)              # V27 (v1.5.0, D15): after the counts of the file, before the totals
    return out
