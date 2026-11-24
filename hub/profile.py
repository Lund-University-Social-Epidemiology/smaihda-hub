"""
hub/profile.py: the source profiles, by name or by path, and their schema.

New in v1.1.0 (item 5 of the task of 2026-11-23; Johan, STOP A of 2026-11-23). A source profile says how a source file
is read: the reader of hub/ingest.py, the layout of the file, the codes of its non-numeric cells with their meaning and
source, the normalisation of its labels and its margins. It is declarative: it names a reader of the hub and states
values, and no code travels with an analysis. source.profile of a spec gives either
  - the name of a profile of profiles/ (socialstyrelsen_sdb, socialstyrelsen_sdb_year from v1.2.0, long_table,
    stratum_table, microdata_csv), as in v1.0.x, or
  - the path of a profile file (ending in .yaml or .yml), absolute or from the folder of the spec, for a source that no
    profile of profiles/ reads. The analysis chat drafts it with the user in stage 1, and it is approved at the STOP of
    stage 1 with the spec. A profile that proves general is added to profiles/ by a build chat in a later release.
Every profile, by name or by path, is validated against SCHEMA when the spec is loaded, with a refusal that names the
missing or unknown field. Its SHA-256 is locked with the spec (hub/spec.py lock() and check_lock(), V12) and recorded in
the provenance of the locked results (meta.profile, hub/build_results.py), and a profile from a path is copied into the
package beside the spec (run_analysis.py), so that the analysis can be rerun from the release and its package.

v1.2.0 (item 1 of the task of 2026-11-24; Johan, STOP A and its review): the reader wide_xlsx reads an annual export,
layout.period_format year with period_rows {year: <row>} and no month row (profiles/socialstyrelsen_sdb_year.yaml), as
well as a monthly one (year_month, the default, with month_names). layout.index_columns is optional: left out, the index
columns are those before the first cell of the year row, so that one profile reads tables with three or four index
columns.

Run: python -m hub.profile <name or path> [...]   (validates each profile and prints its SHA-256)
"""
import argparse
import hashlib
import os
import re
import sys

import yaml

HUB_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROFILES = os.path.join(HUB_ROOT, "profiles")
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9_]*$")

# ---- the schema --------------------------------------------------------------------------------------------------------
REQUIRED = ("profile", "profile_version", "description", "reader", "layout", "codes")
OPTIONAL = ("publisher", "licence", "licence_note", "same_code_in_a_row_period", "label_normalisation", "margins")
READERS = ("wide_xlsx", "long_csv", "microdata_csv")
# per reader: (required layout fields, optional layout fields)
LAYOUT = {
    "wide_xlsx": (("title_row", "period_rows", "measure_row", "first_data_row", "footer"),
                  ("sheet", "period_format", "same_measures_in_every_period", "index_columns", "month_names")),
    "long_csv": ((), ("format", "sheet", "header_row", "delimiter", "encoding", "period_column")),
    "microdata_csv": ((), ("delimiter", "encoding", "missing")),
}
FORMATS = ("csv", "xlsx")
PERIOD_FORMATS = ("year_month", "year")       # v1.2.0, item 1: the periods of a wide export
STATUSES = ("masked", "unreported")
NORMALISATION = ("dash_to_hyphen", "strip")
MARGINS = ("generate", "area_total_row", "national_total_row")


class ProfileError(Exception):
    pass


def is_path(value):
    """True when source.profile gives the path of a profile file, not the name of a profile of profiles/."""
    v = str(value)
    return v.endswith((".yaml", ".yml")) or "/" in v or os.sep in v


def resolve(value, base_dir=None):
    """The file of a profile: profiles/<name>.yaml for a name, else the path, absolute or from base_dir (the folder of
    the spec)."""
    v = str(value)
    if is_path(v):
        return v if os.path.isabs(v) else os.path.normpath(os.path.join(base_dir or os.getcwd(), v))
    if not NAME_RE.match(v):
        raise ProfileError(f"source.profile {v!r} is neither the name of a profile of profiles/ nor the path of a profile "
                           f"file ending in .yaml")
    return os.path.join(PROFILES, f"{v}.yaml")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def validate(p, where="the profile"):
    """The schema of a profile. Returns the list of problems, each naming its field; empty when the profile is valid."""
    e = []
    if not isinstance(p, dict):
        return [f"{where} is not a mapping of fields"]
    for k in REQUIRED:
        if k not in p:
            e.append(f"{where}: the field {k} is missing")
    unknown = sorted(set(p) - set(REQUIRED) - set(OPTIONAL))
    if unknown:
        e.append(f"{where}: unknown field(s) {unknown}; a profile states values for a reader of the hub and holds no "
                 f"other field (the fields are {', '.join(REQUIRED + OPTIONAL)})")
    if "profile" in p and not (isinstance(p["profile"], str) and NAME_RE.match(p["profile"])):
        e.append(f"{where}: the field profile must be a name of lower-case letters, digits and _")
    if "profile_version" in p and not (isinstance(p["profile_version"], int) and not isinstance(p["profile_version"], bool)
                                       and p["profile_version"] > 0):
        e.append(f"{where}: the field profile_version must be a positive integer")
    if "description" in p and not (isinstance(p["description"], str) and p["description"].strip()):
        e.append(f"{where}: the field description must say in words what the profile reads")
    reader = p.get("reader")
    if "reader" in p and reader not in READERS:
        e.append(f"{where}: reader {reader!r} is not a reader of the hub ({', '.join(READERS)})")
    lay = p.get("layout")
    if "layout" in p:
        if not isinstance(lay, dict):
            e.append(f"{where}: the field layout must be a mapping")
        elif reader in LAYOUT:
            req, opt = LAYOUT[reader]
            for k in req:
                if k not in lay:
                    e.append(f"{where}: the field layout.{k} is missing (reader {reader})")
            bad = sorted(set(lay) - set(req) - set(opt))
            if bad:
                e.append(f"{where}: unknown field(s) of layout for the reader {reader}: {bad}")
            if "format" in lay and lay["format"] not in FORMATS:
                e.append(f"{where}: layout.format must be csv or xlsx")
            if "header_row" in lay and not (isinstance(lay["header_row"], int) and lay["header_row"] >= 1):
                e.append(f"{where}: layout.header_row must be a row number from 1")
            if lay.get("format") == "xlsx" and any(k in lay for k in ("delimiter", "encoding")):
                e.append(f"{where}: layout.delimiter and layout.encoding apply to CSV only, not to layout.format xlsx")
            if reader == "wide_xlsx":
                pf = lay.get("period_format", "year_month")                                     # v1.2.0, item 1
                if pf not in PERIOD_FORMATS:
                    e.append(f"{where}: layout.period_format must be year_month (a year row and a month row) or year (a "
                             f"year row only, an annual export)")
                pr = lay.get("period_rows")
                if pf == "year_month":
                    if "period_rows" in lay and not (isinstance(pr, dict) and set(pr) == {"year", "month"}):
                        e.append(f"{where}: the field layout.period_rows needs year and month")
                    if "month_names" not in lay:
                        e.append(f"{where}: the field layout.month_names is missing (reader wide_xlsx, period_format "
                                 f"year_month)")
                elif pf == "year":
                    if "period_rows" in lay and not (isinstance(pr, dict) and set(pr) == {"year"}):
                        e.append(f"{where}: the field layout.period_rows of period_format year holds year only")
                    if "month_names" in lay:
                        e.append(f"{where}: layout.month_names applies to period_format year_month, not to year")
                if "footer" in lay and not (isinstance(lay["footer"], dict) and "startswith" in lay["footer"]):
                    e.append(f"{where}: the field layout.footer.startswith is missing")
                if "month_names" in lay and not (isinstance(lay["month_names"], list) and len(lay["month_names"]) == 12):
                    e.append(f"{where}: layout.month_names must list the twelve month names")
                ic = lay.get("index_columns")
                if "index_columns" in lay and not (isinstance(ic, int) and not isinstance(ic, bool) and ic >= 1):
                    e.append(f"{where}: layout.index_columns must be a number of columns from 1, or left out (the "
                             f"columns before the first cell of the year row)")
    codes = p.get("codes")
    if "codes" in p:
        if not isinstance(codes, dict):
            e.append(f"{where}: the field codes must be a mapping of code to status, meaning and source ({{}} for none)")
        else:
            for c, d in codes.items():
                if not isinstance(d, dict):
                    e.append(f"{where}: codes.{c} must give status, meaning and source")
                    continue
                for k in ("status", "meaning", "source"):
                    if k not in d:
                        e.append(f"{where}: the field codes.{c}.{k} is missing")
                if "status" in d and d["status"] not in STATUSES:
                    e.append(f"{where}: codes.{c}.status must be masked or unreported")
    if reader == "microdata_csv" and isinstance(lay, dict) and lay.get("format") == "xlsx":
        e.append(f"{where}: layout.format xlsx is read by the reader long_csv only")
    ln = p.get("label_normalisation")
    if ln is not None and not (isinstance(ln, dict) and set(ln) <= set(NORMALISATION)):
        e.append(f"{where}: label_normalisation may hold {', '.join(NORMALISATION)} only")
    mg = p.get("margins")
    if mg is not None and not (isinstance(mg, dict) and set(mg) <= set(MARGINS)):
        e.append(f"{where}: margins may hold {', '.join(MARGINS)} only")
    if "same_code_in_a_row_period" in p and not isinstance(p["same_code_in_a_row_period"], bool):
        e.append(f"{where}: same_code_in_a_row_period must be true or false")
    return e


def load(value, base_dir=None):
    """The profile named or given by source.profile, validated. Raises ProfileError with every problem, each naming its
    field, and the question for the user."""
    path = resolve(value, base_dir)
    where = f"profile {value}" if not is_path(value) else f"profile file {value}"
    if not os.path.exists(path):
        raise ProfileError(f"{where} not found ({path}). Question for the user: which profile reads the source? A profile "
                           f"of profiles/ by its name, or a profile file drafted in stage 1, by its path from the folder of "
                           f"the spec")
    with open(path, encoding="utf-8") as f:
        try:
            p = yaml.safe_load(f)
        except yaml.YAMLError as ex:
            raise ProfileError(f"{where} is not valid YAML: {str(ex).splitlines()[0]}")
    probs = validate(p, where)
    if probs:
        raise ProfileError("; ".join(probs) + ". Question for the user: complete the profile, and approve it at the STOP "
                                              "of stage 1")
    return p


def record(value, base_dir=None):
    """The record of a profile for the lock and the provenance: its name or path as the spec gives it, its file name and
    its SHA-256."""
    path = resolve(value, base_dir)
    return dict(profile=str(value), file=os.path.basename(path), from_path=is_path(value), sha256=sha256(path))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Validates source profiles against the schema of the hub")
    ap.add_argument("profiles", nargs="+")
    a = ap.parse_args(argv)
    bad = 0
    for v in a.profiles:
        try:
            load(v)
            print(f"{v}: valid, SHA-256 {sha256(resolve(v))}")
        except ProfileError as e:
            bad += 1
            print(f"{v}: REFUSED: {e}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
