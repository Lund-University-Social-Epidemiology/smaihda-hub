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
Unchanged: the carry-forward of the merged year and month cells, the footer check, the use of year
and month together as the key (Juli occurs in two years), and the rejection of any other value.
"""
import collections
import warnings

import openpyxl

# The exports of the statistical database carry no default style; openpyxl warns and applies its own.
warnings.filterwarnings("ignore", message="Workbook contains no default style", category=UserWarning)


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


def read_wide_xlsx(path, profile, spec):
    lay = profile["layout"]
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb.active
    title = ws.cell(lay["title_row"], 1).value
    want = spec["source"].get("title_startswith")
    if want and not str(title).startswith(want):
        raise IngestError(f"title {title!r} does not start with {want!r}")
    nidx = lay["index_columns"]
    first_val_col = nidx + 1
    ncol = ws.max_column
    yr_row, mo_row = lay["period_rows"]["year"], lay["period_rows"]["month"]
    year, month, cur_y, cur_m = {}, {}, None, None
    for c in range(first_val_col, ncol + 1):
        if ws.cell(yr_row, c).value is not None:
            cur_y = str(ws.cell(yr_row, c).value)
        if ws.cell(mo_row, c).value is not None:
            cur_m = str(ws.cell(mo_row, c).value)
        year[c], month[c] = cur_y, cur_m
    mrow = lay["measure_row"]
    index_names = [ws.cell(mrow, c).value for c in range(1, nidx + 1)]
    meas = {c: ws.cell(mrow, c).value for c in range(first_val_col, ncol + 1)}
    last = ws.max_row
    footer = ws.cell(last, 1).value
    if not str(footer).startswith(lay["footer"]["startswith"]):
        raise IngestError(f"footer {footer!r}")
    if any(ws.cell(last, c).value is not None for c in range(2, ncol + 1)):
        raise IngestError("footer row has values beyond its first cell")
    month_names = lay["month_names"]
    blocks = collections.OrderedDict()
    for c in range(first_val_col, ncol + 1):
        blocks.setdefault((year[c], month[c]), []).append(meas[c])
    expected = list(spec["source"]["measures"])
    if lay.get("same_measures_in_every_period", True):
        for k, v in blocks.items():
            if v != expected:
                raise IngestError(f"period {k}: measures {v} differ from source.measures {expected}")
    periods = [period_iso(y, m, month_names) for (y, m) in blocks]
    rules = profile.get("label_normalisation", {})
    cells = []
    for r in range(lay["first_data_row"], last):
        idx = {index_names[i]: normalise_label(ws.cell(r, i + 1).value, rules) for i in range(nidx)}
        rec = collections.OrderedDict()
        for c in range(first_val_col, ncol + 1):
            rec.setdefault((year[c], month[c]), {})[meas[c]] = ws.cell(r, c).value
        for (y, m), vals in rec.items():
            cells.append(dict(index=idx, period=period_iso(y, m, month_names), values=vals))
    return dict(title=str(title), footer=str(footer), index_names=index_names, measures=expected,
                periods=periods, cells=cells, n_data_rows=last - lay["first_data_row"], n_cols=ncol)


READERS = {"wide_xlsx": read_wide_xlsx}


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
    return out
