"""
Exports of Socialstyrelsen's statistical database and the gaps of the analysis SDB-20261123-wt-primarycare (v1.2.0, items
1 to 4 and 6 of task_v1.2.0.md; Johan, STOP A of 2026-11-24 and its review). Every data file is synthetic, written into
the work folder by tests/synthetic/make_sdb.py: six regions by sex and age group, the months 2025-01 to 2025-06, the
layout of an export of the statistical database.

1. An annual export (item 1). The monthly export with its totals (read with a profile file, a copy of socialstyrelsen_sdb
   without index_columns, so that the three index columns are taken from the year row) and its annual twin, each value
   the sum of the six months (read with the profile socialstyrelsen_sdb_year): the n and cases of every stratum, and K, N
   and cases, are exactly equal; periods_reported, periods_masked and periods_unreported differ by construction (6
   against 1). The year is read from the file: a spec of 2024 stops. The golden VT export read with a copy of
   socialstyrelsen_sdb without index_columns gives the cells of socialstyrelsen_sdb (four index columns from the year
   row; clean control of the inference). Planted errors: the annual export read with long_csv (xlsx, header row 3, no
   period column) takes its footer line as a data row and stops with STOP and exit 1, no traceback; an annual export with
   a row after its footer line stops at the footer check.
2. Generated margins (item 2). The monthly and the annual export without totals, read with margins.generate, give the
   stratum tables and the checks of their twins with totals. A region-month not reported in every cell ("--") is
   accepted, as area-wide non-reporting, and its twin with totals gives the same stratum table and the same list; a
   region-month not reported in some cells is refused; a masked cell with margins.generate is refused (planted error).
   The same in long_csv (a long CSV of the strata), which v1.1.0 refused for any code. The stop B10 names only what is
   missing: an export with the region totals and no national totals gives no count of zero.
3. inspect and STOP (item 3). Clean control: inspect on a long table and on microdata lists their columns, exit 0.
   inspect with a wide profile, and the planted errors stage1 with an unreadable cell and stage1 with no totals, end
   with STOP and exit 1, no traceback.
4. Units outside the stratum grid (item 4). A monthly export (an analysis of months 2 to 5 of 6) with units of no
   published sex (Region B, two months) and of no published age group (Region C, one month), and one more in a month
   outside the analysis; its annual twin (one period). Planted errors: the units present but not declared (stop, the
   message names outcomes[].outside_grid and gives the totals); declared with a masked cell in the same region-month
   (stop); a wrong declared total (stop); a published one-way margin below its strata (stop); a declaration without n
   and cases refused at locking. With the declaration, stage1 passes and its draft gives n and cases; the monthly and
   the annual case run end to end with every check passed, the locked keys equal the planted units, the published
   total equals analysed + masked + outside the grid, and the data report (by region and month, by dimension), the
   analysis log, the full report, Table B, Figure 1 and the report sheets in English and Swedish state them. Clean
   control: the same export without them runs with no declaration and no word on them. The changed report sheet is
   measured with two and with three outcomes, each declaring units outside the grid (build prompt: a change of the sheet
   is measured on the sheets with two or three outcomes): both runs, with the PDF and in Swedish with the English sheet
   beside it, pass every check, the layout of every label and every line of text inside its column and the page among
   them.
6. Decisions of the chat (item 6). With --decisions (on the command line), the analysis log of the output folder and that
   of the package hold the text below the table and its SHA-256 in the table, and the package verifies against its
   MANIFEST.sha256. Clean control: without --decisions the section is that of v1.1.0, on a spec with a benchmark (whose
   decision in the log once took the place of the decisions file in this build). Planted errors: a decisions file that
   is missing or empty stops before the analysis.
7. v1.3.0, R1: the monthly export with three index columns is read by the profile socialstyrelsen_sdb itself, which
   counts its index columns from the year row, with the same cells as the copy of the profile used above (clean
   control); a profile file with index_columns: 4 against three columns stops with the message that names the four
   index columns used, from the profile, and the three of the year row (planted). Q2: Table A of the locked results
   holds, for every region-month, the cases and the share of the stratum-period table of stage 1, and for every region
   its total cases and share (a run of the monthly export).
8. v1.4.0, B3 (the known defect "Published" with generated margins): the monthly export without totals, read with
   margins.generate, runs end to end with C27 on its data report and full report passed; the data report gives the
   built national total and the reconciliation as not tested, and Table B heads the series "total". Planted errors:
   the lines of v1.3.0 in its data report ("Published national total", "Published total = analysed + masked: yes") and
   "published n" in Table B are found by check_margin_words(). Clean control: the export with published totals keeps
   "Published national total" and passes. Review of STOP B (items 1, 2 and 6): the same export with one region-month
   left out, and with a region left out as a whole, runs end to end; its data report names the total built from the
   strata in the reconciliation of the left-out units and in the rule on the share, and one word for the region-periods.
   Planted errors: "from the published region totals" is found by C27 with the area word of the specification (and is
   missed by the pattern of the word area alone); the sentence of the first STOP B on the left-out units ("... with the
   published total") is found by C27, as it stopped stage 1 there; "region-months" beside "region-periods" gives two
   words for the area-periods. The data report itself is the clean control.
9. v1.4.0, B4: with units outside the grid declared, a masked cell in a region-month whose one-way margins are all
   published builds, with the masked units of the same table without them (clean control; the planted error is the stop
   of section 4). B6: Region B left out as a whole (period all) runs end to end in English and Swedish; the stratum table
   holds no row of Region B and equals the other rows of the export with no area left out; the full report and both
   sheets name it once. Planted errors: an example area left out as a whole, and five of six regions left out.
10. v1.4.0, R2: inspect on the monthly and the annual export, with three and with four index columns (a fourth, Fas),
   lists, with no specification, the title, the index columns counted from the year row with their values and margin
   labels, the periods, the measures, the codes with their counts and the footer (clean controls); an export without
   its footer and one with an empty year row stop with STOP and exit 1, no traceback (planted errors). Section 3: inspect
   with a wide profile, a STOP until v1.3.0, now lists the export.
11. v1.4.0, R3: an export with three files that describe it (source.documents: two under CC0, a handbook under all rights
   reserved) and the expected non-reporting (source.unreported_expected) runs end to end; the data report and the analysis
   log list the files with their SHA-256, the package holds the two under CC0 in documents/ and references the handbook,
   and the expected non-reporting equals the source (clean control). Planted errors: an area-period expected but
   reported, one not reported but not expected (each stops, naming both lists), and a file that does not exist.
12. v1.4.0, Q1: the rule on the share of cases and the level shifts at a known break (Region D and E from April). Clean
   control: the export as drawn, no flag of the share and no level shift flagged. Planted errors: the share of Region A
   in March raised at constant counts (make_sdb share_jump) is flagged by the rule on the share and by no rule of the
   counts; the share of Region D raised from April (share_level) gives a flagged level shift, and Region E under the
   same break is not flagged. After the review of STOP B the rule compares each region-month with the national share of
   the same month: a planted swing common to every region in May, which departs from each region's median by more than
   5 percentage points, is not flagged, and a jump of Region A alone in March, beside the same swing, is.
13. v1.6.0 (task items 2.2 and 2.3): the data report of the monthly export keeps its title and footer, which hub/build_strata.py
   leaves out only where they are empty, and dates the source "extracted" (clean control; the empty title and footer of
   a CSV of hub/pdf_table.py are tested in tests/golden/pdf/test_extract.py).
Run: python tests/sdb/test_sdb.py [--out <folder>]
"""
import argparse
import copy
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile

import openpyxl
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests", "synthetic"))
import make_sdb as M  # noqa: E402
import run_analysis  # noqa: E402
from hub import build_strata, ingest, manifest, spec as specmod  # noqa: E402

OG = {"meaning": "Contacts whose sex or age group falls outside the published categories, as a data import may leave them.",
      "source": "Synthetic units planted by tests/synthetic/make_sdb.py"}
OUT = {("Region B", "2025-02"): {"sex": {"0–17": (5, 1), "18–64": (7, 2)}},
       ("Region B", "2025-03"): {"sex": {"65+": (4, 0)}},
       ("Region C", "2025-04"): {"age": {"Kvinnor": (3, 1)}},
       ("Region D", "2025-01"): {"sex": {"18–64": (9, 3)}}}          # outside the months 2 to 5 of the monthly analysis
ANALYSED = M.MONTHS[1:5]


def planted(months, yearly=False):
    """The units outside the grid that OUT plants in the months given: {(region, month): (n, cases)}, or, yearly, the
    sums by region: {(region, "2025"): (n, cases)}."""
    out = {}
    for (r, m), d in OUT.items():
        if m in months:
            k = (r, m[:4]) if yearly else (r, m)
            x = tuple(sum(v[i] for g in d.values() for v in g.values()) for i in (0, 1))
            out[k] = tuple(a + b for a, b in zip(out.get(k, (0, 0)), x))
    return out


def profile_file(d, base, name, generate=False, drop_index=True, codes=None):
    """A copy of a profile of profiles/ beside the specs, as an analysis chat drafts it."""
    with open(os.path.join(ROOT, "profiles", f"{base}.yaml"), encoding="utf-8") as f:
        p = yaml.safe_load(f)
    p["profile"] = name
    if drop_index:
        p["layout"].pop("index_columns", None)
    if generate:
        p["margins"] = {"generate": True}
    if codes is not None:
        p["codes"] = codes
    path = os.path.join(d, f"{name}.yaml")
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(p, f, sort_keys=False, allow_unicode=True)
    return os.path.basename(path)


def case(d, name, periods, profile, og=None, sv=False, writer=None, **kw):
    """Writes an export (or, with writer, another data file) and its spec in d; returns the path of the spec."""
    data = os.path.join(d, f"{name}.{'csv' if writer else 'xlsx'}")
    (writer or M.write_export)(data, **kw)
    sp = M.spec(data, periods, profile, sid=f"SYN-20261124-{name.replace('_', '-')}", outside_grid=copy.deepcopy(og), sv=sv)
    return M.write_spec(sp, os.path.join(d, f"{name}.yaml"))


def build(spec_path):
    try:
        return build_strata.load_and_build(spec_path)
    except (build_strata.BuildError, ingest.IngestError, specmod.SpecError) as e:
        return None, None, dict(stop=[f"{type(e).__name__}: {e}"], error=True)


def table(res):
    return {(r["area"], r["strata_sociodem_id"]): (r["n"], r["cases"]) for r in res["tables"]["wt"]}


def cli(*args):
    r = subprocess.run([sys.executable, os.path.join(ROOT, "run_analysis.py"), *args], capture_output=True, text=True,
                       cwd=ROOT)
    return r.returncode, r.stdout, r.stderr


def text_of_sheet(p):
    import html
    with open(p, encoding="utf-8") as f:
        t = re.sub(r"<[^>]+>", " ", f.read())
    return re.sub(r"\s+", " ", html.unescape(t)).replace(" ", " ")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="sdb_")
    os.makedirs(out, exist_ok=True)
    res_ = []
    chk = lambda name, ok, det="": res_.append((name, bool(ok), det))
    d = os.path.join(out, "data")
    os.makedirs(d, exist_ok=True)
    pm = profile_file(d, "socialstyrelsen_sdb", "sdb_month")
    pmg = profile_file(d, "socialstyrelsen_sdb", "sdb_month_generate", generate=True)
    pyg = profile_file(d, "socialstyrelsen_sdb_year", "sdb_year_generate", generate=True)

    # ---- 1. the annual export -----------------------------------------------------------------------------------------
    sm = case(d, "month_all", M.MONTHS, pm)
    sy = case(d, "year", ["2025"], "socialstyrelsen_sdb_year", monthly=False)
    _, srcm, rm = build(sm)
    _, srcy, ry = build(sy)
    ok = not rm.get("stop") and not ry.get("stop")
    chk("1 annual export: the monthly export (profile file without index_columns) and its annual twin "
        "(socialstyrelsen_sdb_year) build with no stop", ok, f"{rm.get('stop')} {ry.get('stop')}")
    if ok:
        chk("1 annual export: three index columns taken from the year row in both, and the period of the annual export is "
            "the year read from the file", srcm["index_names"] == M.INDEX and srcy["index_names"] == M.INDEX
            and srcy["periods"] == ["2025"], f"{srcm['index_names']} {srcy['index_names']} {srcy['periods']}")
        chk("1 annual export: the n and cases of every stratum are exactly equal to those of the monthly twin",
            table(rm) == table(ry) and len(table(rm)) == 36)
        cm, cy = rm["checks"]["wt"], ry["checks"]["wt"]
        chk("1 annual export: K, N and cases exactly equal", (cm["K_n_gt_0"], cm["N"], cm["cases"]) ==
            (cy["K_n_gt_0"], cy["N"], cy["cases"]), f"{(cm['K_n_gt_0'], cm['N'], cm['cases'])} {(cy['K_n_gt_0'], cy['N'], cy['cases'])}")
        pr = {(r["periods_reported"], r["periods_masked"], r["periods_unreported"]) for r in rm["tables"]["wt"]}
        py = {(r["periods_reported"], r["periods_masked"], r["periods_unreported"]) for r in ry["tables"]["wt"]}
        chk("1 annual export: periods_reported, periods_masked and periods_unreported differ by construction (6, 0, 0 "
            "against 1, 0, 0)", pr == {(6, 0, 0)} and py == {(1, 0, 0)}, f"{pr} {py}")
    s24 = os.path.join(d, "year_2024.yaml")
    with open(sy, encoding="utf-8") as f:
        sp = yaml.safe_load(f)
    sp["period"]["periods"] = ["2024"]
    M.write_spec(sp, s24)
    _, _, r24 = build(s24)
    chk("1 annual export: the year is read from the file, and a spec of 2024 stops", any("2024" in x for x in r24["stop"]),
        str(r24["stop"])[:200])
    vt = os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml")
    vtd = os.path.join(out, "vt_inferred")
    os.makedirs(vtd, exist_ok=True)
    profile_file(vtd, "socialstyrelsen_sdb", "sdb_vt_inferred")
    with open(vt, encoding="utf-8") as f:
        sp = yaml.safe_load(f)
    sp["source"]["profile"] = "sdb_vt_inferred.yaml"
    sp["source"]["files"][0]["path"] = os.path.join(ROOT, "tests", "golden", "vt", sp["source"]["files"][0]["path"])
    M.write_spec(sp, os.path.join(vtd, "spec.yaml"))
    _, sv1, rv1 = build(vt)
    _, sv2, rv2 = build(os.path.join(vtd, "spec.yaml"))
    chk("1 index columns from the year row (clean control): the golden VT export read with a copy of socialstyrelsen_sdb "
        "without index_columns gives the four index columns and the cells of socialstyrelsen_sdb",
        sv2 is not None and sv2["index_names"] == sv1["index_names"] and len(sv1["index_names"]) == 4
        and sv2["cells"] == sv1["cells"])
    # planted: the footer line read as data (long_csv, xlsx, header row 3), and a row after the footer line
    pl = profile_file(d, "long_table", "year_as_long", drop_index=False,
                      codes={"X": dict(status="masked", meaning="masked", source="the tests"),
                             "--": dict(status="unreported", meaning="not reported", source="the tests")})
    with open(os.path.join(d, pl), encoding="utf-8") as f:
        p = yaml.safe_load(f)
    p["layout"] = dict(format="xlsx", header_row=3, period_column="none")
    with open(os.path.join(d, pl), "w", encoding="utf-8") as f:
        yaml.safe_dump(p, f, sort_keys=False, allow_unicode=True)
    with open(sy, encoding="utf-8") as f:
        sp = yaml.safe_load(f)
    sp["source"]["profile"] = pl
    sp["source"]["measures"] = list(M.MEASURES)
    sp["period"]["variable"] = "period"
    M.write_spec(sp, os.path.join(d, "year_as_long_spec.yaml"))
    code, so, se = cli("stage1", "--spec", os.path.join(d, "year_as_long_spec.yaml"), "--out", os.path.join(out, "s1_year_as_long"))
    chk("1 planted error: the annual export read with long_csv takes its footer line as a data row and stops with STOP "
        "and exit 1, no traceback", code == 1 and "STOP:" in se and "unexpected cell value" in se and "Traceback" not in se,
        (se or so)[-300:])
    after = os.path.join(d, "year_after_footer.xlsx")
    M.write_export(after, monthly=False)
    wb = openpyxl.load_workbook(after)
    ws = wb.active
    last = ws.max_row
    for c in range(1, 4):
        ws.cell(last + 1, c, ws.cell(last - 1, c).value)
    wb.save(after)
    with open(sy, encoding="utf-8") as f:
        sp = yaml.safe_load(f)
    sp["source"]["files"] = [dict(path="year_after_footer.xlsx", sha256=specmod.sha256_file(after))]
    M.write_spec(sp, os.path.join(d, "year_after_footer.yaml"))
    _, _, raf = build(os.path.join(d, "year_after_footer.yaml"))
    chk("1 planted error: an annual export with a row after its footer line stops at the footer check",
        raf.get("error") and "footer" in raf["stop"][0], str(raf["stop"])[:200])

    # ---- 2. generated margins -----------------------------------------------------------------------------------------
    for name, kw, prof, twin_res in (("month_nomargins", dict(margins=False), pmg, rm),
                                     ("year_nomargins", dict(margins=False, monthly=False), pyg, ry)):
        s_ = case(d, name, M.MONTHS if "month" in name else ["2025"], prof, **kw)
        _, _, rg = build(s_)
        ok = not rg.get("stop")
        chk(f"2 {name}: the export without totals, read with margins.generate, builds with no stop", ok, str(rg.get("stop"))[:200])
        if ok:
            c1, c2 = rg["checks"]["wt"], twin_res["checks"]["wt"]
            same = all(c1[k] == c2[k] for k in ("K_n_gt_0", "N", "cases", "published_national_total", "additivity_pass",
                                                  "additivity_checked", "national_reconciliation_pass"))
            chk(f"2 {name}: the stratum table and the checks equal those of the twin with totals (n and cases of every "
                f"stratum, K, N, cases, national total, additivity, reconciliation)", same and table(rg) == table(twin_res))
    un = {("Region C", "2025-03")}
    s_un = case(d, "month_unreported_gen", M.MONTHS, pmg, margins=False, unreported=un)
    s_unt = case(d, "month_unreported", M.MONTHS, pm, unreported=un)
    _, _, rug = build(s_un)
    _, _, rut = build(s_unt)
    ok = not rug.get("stop") and not rut.get("stop")
    chk("2 a region-month not reported in every cell, with margins.generate: accepted with no stop, as its twin with "
        "totals", ok, f"{rug.get('stop')} {rut.get('stop')}")
    if ok:
        cg, ct = rug["checks"]["wt"], rut["checks"]["wt"]
        chk("2 the region-month not reported is area-wide non-reporting, as with published totals, and the stratum table, "
            "the national totals and the reconciliation equal those of the twin",
            cg["area_periods_nonreported_list"] == [("Region C", "2025-03")] == ct["area_periods_nonreported_list"]
            and table(rug) == table(rut) and cg["published_national_total"] == ct["published_national_total"]
            and cg["national_reconciliation_pass"] and ct["national_reconciliation_pass"],
            f"{cg['area_periods_nonreported_list']} {ct['area_periods_nonreported_list']}")
    _, _, rpg = build(case(d, "month_partial_gen", M.MONTHS, pmg, margins=False, partial={("Region C", "2025-03", "Män", "0–17")}))
    chk("2 a region-month not reported in some cells, with margins.generate: refused, naming the question",
        rpg.get("error") and "some stratum cells not reported" in rpg["stop"][0] and "Question for the user" in rpg["stop"][0],
        str(rpg["stop"])[:200])
    _, _, rmg = build(case(d, "month_masked_gen", M.MONTHS, pmg, margins=False, masked={("Region B", "2025-02", "Män", "0–17")}))
    chk("2 planted error: a masked cell with margins.generate is refused, naming the question",
        rmg.get("error") and "masked cell" in rmg["stop"][0] and "Question for the user" in rmg["stop"][0], str(rmg["stop"])[:200])
    codes = {"X": dict(status="masked", meaning="masked", source="the tests"),
             "--": dict(status="unreported", meaning="not reported", source="the tests")}
    plg = profile_file(d, "long_table", "long_generate", generate=True, drop_index=False, codes=codes)
    for name, kw, ok_want in (("long_unreported", dict(unreported=un), True),
                              ("long_partial", dict(partial={("Region C", "2025-03", "Män", "0–17")}), False),
                              ("long_masked", dict(masked={("Region B", "2025-02", "Män", "0–17")}), False)):
        s_ = case(d, name, M.MONTHS, plg, writer=M.write_long_csv, **kw)
        with open(s_, encoding="utf-8") as f:
            sp = yaml.safe_load(f)
        sp["source"].pop("title_startswith", None)
        M.write_spec(sp, s_)
        _, _, rl = build(s_)
        if ok_want:
            chk("2 long_csv (changed in v1.2.0): a region-month not reported in every cell is accepted with "
                "margins.generate, and gives the stratum table of the wide export", not rl.get("stop") and
                table(rl) == table(rug) and rl["checks"]["wt"]["area_periods_nonreported_list"] == [("Region C", "2025-03")],
                str(rl.get("stop"))[:200])
        else:
            chk(f"2 long_csv: {name.split('_')[1]} cells with margins.generate are refused", rl.get("error") and
                "margins.generate" in rl["stop"][0], str(rl["stop"])[:200])
    _, _, rnn = build(case(d, "month_no_national", M.MONTHS, pm, national=False))
    msg = rnn["stop"][0] if rnn.get("stop") else ""
    chk("2 B10: an export with the region totals and no national totals stops, names the national totals, and has no "
        "count of zero", "no national total for 6 periods" in msg and "for 0" not in msg and "()" not in msg
        and "margins.generate" in msg, msg[:300])
    _, _, rnm = build(case(d, "month_no_totals", M.MONTHS, pm, margins=False))
    msg = rnm["stop"][0] if rnm.get("stop") else ""
    chk("2 B10: an export with no totals names both the region totals and the national totals",
        "no region total for 36 region-periods" in msg and "no national total for 6 periods" in msg, msg[:300])

    # ---- B3 (v1.4.0): totals built by the hub are not called published -----------------------------------------------
    from hub import check_report as C
    s_b3 = case(d, "month_built", M.MONTHS, pmg, margins=False)
    o_b3 = os.path.join(out, "run_built")
    try:
        run_analysis.run(s_b3, o_b3, pdf=False, package=False, skip_manifest=True)
        ok = True
    except Exception as e:                                                                     # noqa: BLE001
        ok, err = False, f"{type(e).__name__}: {str(e)[:300]}"
    chk("B3: the monthly export without totals, read with margins.generate, runs end to end with every check passed, "
        "C27 on its data report and its full report among them", ok, "" if ok else err)
    if ok:
        pid = "SYN-20261124-month-built"
        dr = open(os.path.join(o_b3, f"{pid}_data_report.md"), encoding="utf-8").read()
        fr = open(os.path.join(o_b3, f"{pid}_full_report.md"), encoding="utf-8").read()
        chk("B3: the data report gives the built national total and the reconciliation as not tested, and Table B of the "
            "full report heads the series total",
            "| Built national total, included periods |" in dr and "| Total = analysed + masked | not tested" in dr
            and ", total n |" in fr and "published n" not in fr, "")
        bad_dr = (dr.replace("| Built national total, included periods |", "| Published national total, included periods |")
                  .replace("| Total = analysed + masked | not tested: the total is built from the strata |",
                           "| Published total = analysed + masked | yes |"))
        bad_fr = fr.replace(", total n |", ", published n |")
        f1, f2 = C.check_margin_words("strata", bad_dr)[0], C.check_margin_words("strata", bad_fr)[0]
        chk("B3, planted errors: the lines of v1.3.0 in the data report (published national total, published total = "
            "analysed + masked: yes) and 'published n' in Table B are found; the run itself is clean",
            bad_dr != dr and bad_fr != fr and f1 >= 2 and f2 >= 1 and C.check_margin_words("strata", dr)[0] == 0
            and C.check_margin_words("strata", fr)[0] == 0, f"{f1} {f2}")
    # review of STOP B (v1.4.0), items 1, 2 and 6: built totals with left-out area-periods, over several periods
    def area_period_words(text):
        """Item 6: the words for the area-periods in a data report of a monthly export (one word is written)."""
        return set(re.findall(r"\b[Rr]egion-(?:period|month)s?\b", text))

    lo_cases = [("one region-month left out", [{"area": "Region B", "period": "2025-03", "reason": "Reported as wrong.",
                                                 "source": "A test of the review of STOP B."}]),
                ("a region left out as a whole", [{"area": "Region F", "period": "all", "reason": "Reported as wrong.",
                                                    "source": "A test of the review of STOP B."}])]
    for j, (what, lo) in enumerate(lo_cases):
        sp_ = yaml.safe_load(open(s_b3, encoding="utf-8"))
        sp_["id"] = f"SYN-20261124-month-built-lo{j + 1}"
        sp_["exclude_area_periods"] = lo
        p_ = M.write_spec(sp_, os.path.join(d, f"month_built_lo{j + 1}.yaml"))
        o_ = os.path.join(out, f"run_built_lo{j + 1}")
        try:
            run_analysis.run(p_, o_, pdf=False, package=False, skip_manifest=True)
            ok_, err_ = True, ""
        except Exception as e:                                                                 # noqa: BLE001
            ok_, err_ = False, f"{type(e).__name__}: {str(e)[:300]}"
        dr_ = open(os.path.join(o_, f"{sp_['id']}_data_report.md"), encoding="utf-8").read() if ok_ else ""
        words_ = area_period_words(dr_)
        chk(f"review of STOP B, items 1, 2 and 6: totals built from the strata (margins.generate) with {what}, six months, "
            f"run end to end with C27 passed on the data report and the full report; the data report writes the total "
            f"built from the strata in the reconciliation of the left-out units and in the rule on the share, never "
            f"'published', and one word for the region-periods",
            ok_ and "the reconciliation with the total built from the strata" in dr_
            and "from the region totals built from the strata" in dr_ and "published region" not in dr_
            and words_ <= {"region-period", "region-periods", "Region-period", "Region-periods"} and words_,
            err_ or str(sorted(words_)))
        if j == 0 and ok_:
            bad_ = dr_.replace("from the region totals built from the strata", "from the published region totals", 1)
            sp_l = specmod.with_defaults(sp_)
            chk("review of STOP B, item 2, planted error: 'from the published region totals' in the data report of built "
                "totals is found by C27 with the area word of the specification (and was missed by the pattern of the "
                "word area alone); the data report itself is clean",
                bad_ != dr_ and C.check_margin_words("strata", bad_, sp_l)[0] == 1
                and C.check_margin_words("strata", bad_)[0] == 0 and C.check_margin_words("strata", dr_, sp_l)[0] == 0)
            old_ = ("counted as left out in the reconciliation with the total built from the strata, which tests nothing, "
                    "since the total is built.")
            bad1 = dr_.replace(old_, "counted as left out in the reconciliation with the published total.", 1)
            bad6 = dr_.replace("region-periods", "region-months", 1)
            chk("review of STOP B, items 1 and 6, planted errors: the sentence of the first STOP B on the left-out units "
                "('counted as left out in the reconciliation with the published total') is found by C27, as it stopped "
                "stage 1 there; 'region-months' beside 'region-periods' gives two words for the area-periods; the data "
                "report itself is clean",
                bad1 != dr_ and C.check_margin_words("strata", bad1, sp_l)[0] == 1
                and bad6 != dr_ and len({w.lower().rstrip("s") for w in area_period_words(bad6)}) == 2
                and len({w.lower().rstrip("s") for w in area_period_words(dr_)}) == 1)
    sm_dr = open(build_strata.run(sm, os.path.join(out, "stage_month_all"))[2]["data_report_md"], encoding="utf-8").read()
    chk("B3, clean control: the export with published totals keeps 'Published national total' and passes C27",
        "| Published national total, included periods |" in sm_dr and C.check_margin_words("published", sm_dr)[0] == 0)
    chk("v1.6.0, 2.2, clean control: the data report of an export with a title and a footer gives both, and dates the "
        "source 'extracted' (2.3)", re.search(r"^Title: \S.*\. Footer: \S", sm_dr, re.M) is not None
        and ", extracted " in sm_dr and ", downloaded " not in sm_dr, [x for x in sm_dr.splitlines() if x.startswith("Title")][:1])

    # ---- 3. inspect and STOP --------------------------------------------------------------------------------------------
    for data, prof in (("second_long.csv", "long_table"), ("second_microdata.csv", "microdata_csv")):
        path = os.path.join(ROOT, "tests", "synthetic", "data", data)
        with open(path, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))
        code, so, se = cli("inspect", "--data", path, "--profile", prof)
        lines = so.splitlines()
        chk(f"3 clean control: inspect on {data} ({prof}) lists its {len(rows[0])} columns, exit 0",
            code == 0 and lines[0] == f"{data}: {len(rows) - 1} rows, {len(rows[0])} columns (profile {prof})"
            and [x.split(":")[0].strip() for x in lines[1:]] == rows[0], (se or so)[:200])
    code, so, se = cli("inspect", "--data", os.path.join(d, "month_all.xlsx"), "--profile", "socialstyrelsen_sdb")
    chk("3 inspect with a wide profile: from v1.4.0 (R2) it lists the export, exit 0 (until v1.3.0 a STOP)",
        code == 0 and so.startswith("month_all.xlsx: a wide export read with the reader wide_xlsx") and "Traceback" not in se,
        (se or so)[-300:])
    bad = os.path.join(d, "month_empty_cell.xlsx")
    M.write_export(bad)
    wb = openpyxl.load_workbook(bad)
    ws = wb.active
    for r in range(5, ws.max_row):
        if ws.cell(r, 1).value == "Region B" and ws.cell(r, 2).value == "Män" and ws.cell(r, 3).value == "18–64":
            ws.cell(r, 4).value = ""
            break
    wb.save(bad)
    with open(sm, encoding="utf-8") as f:
        sp = yaml.safe_load(f)
    sp["source"]["files"] = [dict(path="month_empty_cell.xlsx", sha256=specmod.sha256_file(bad))]
    M.write_spec(sp, os.path.join(d, "month_empty_cell.yaml"))
    code, so, se = cli("stage1", "--spec", os.path.join(d, "month_empty_cell.yaml"), "--out", os.path.join(out, "s1_empty"))
    chk("3 planted error: stage1 with an unreadable cell ends with STOP and exit 1, no traceback",
        code == 1 and "STOP:" in se and "unexpected cell value" in se and "Traceback" not in se, se[-300:])
    code, so, se = cli("stage1", "--spec", os.path.join(d, "month_no_totals.yaml"), "--out", os.path.join(out, "s1_no_totals"))
    chk("3 planted error: stage1 with no totals ends with STOP (the question of B10) and exit 1, no traceback",
        code == 1 and "STOP:" in se and "Question for the user: does the source publish these margins" in se
        and "Traceback" not in se, se[-300:])

    # ---- 4. units outside the stratum grid ------------------------------------------------------------------------------
    want_m, want_y = planted(ANALYSED), planted(M.MONTHS, yearly=True)
    nm, cm_ = sum(v[0] for v in want_m.values()), sum(v[1] for v in want_m.values())
    ny, cy_ = sum(v[0] for v in want_y.values()), sum(v[1] for v in want_y.values())
    s_nd = case(d, "og_month_undeclared", ANALYSED, pm, outside=OUT)
    _, _, rnd = build(s_nd)
    msg = " ".join(rnd.get("stop") or [])
    chk("4 planted error: units outside the grid present but not declared stop; the message names "
        "outcomes[].outside_grid and gives the totals", "outcomes[].outside_grid" in msg and
        f"by {nm} contacts and {cm_} cases in all" in msg and "Question for the user: are they?" in msg, msg[:400])
    code, so, se = cli("stage1", "--spec", s_nd, "--out", os.path.join(out, "s1_undeclared"))
    chk("4 planted error: the same through stage1 on the command line, STOP and exit 1, no traceback",
        code == 1 and "STOP:" in se and "outcomes[].outside_grid" in se and "Traceback" not in se, se[-200:])
    _, _, rmk = build(case(d, "og_month_masked", ANALYSED, pm, og=OG, outside=OUT,
                           masked={("Region B", "2025-02", "Kvinnor", "65+")}))
    msg = " ".join(rmk.get("stop") or [])
    chk("4 planted error: declared, with a masked cell in the same region-month, stops: the two cannot be told apart",
        "Region B 2025-02" in msg and "masked stratum cells, and the outcome declares units outside the stratum grid" in msg,
        msg[:300])
    _, _, rmc = build(case(d, "month_masked", ANALYSED, pm, masked={("Region B", "2025-02", "Kvinnor", "65+")}))
    chk("4 clean control: the masked cell without units outside the grid and without the declaration builds as before",
        not rmc.get("stop") and rmc["checks"]["wt"]["masked_n"] > 0, str(rmc.get("stop"))[:200])
    # B4 (v1.4.0): declared, with a masked cell in a region-month whose one-way margins are all published and add up to
    # its total (no unit outside the grid there): builds, with the masked units of the same export without them
    mk4 = {("Region D", "2025-03", "Män", "0–17")}
    _, _, rb4 = build(case(d, "og_month_masked_apart", ANALYSED, pm, og=OG, outside=OUT, masked=mk4))
    _, _, rb4t = build(case(d, "month_masked_apart", ANALYSED, pm, masked=mk4))
    ok4 = not rb4.get("stop")
    c4 = rb4["checks"]["wt"] if ok4 else {}
    chk("B4: declared, with a masked cell in a region-month whose one-way margins are all published (no unit outside the "
        "grid there), builds; its masked units and cases equal those of the same table read without the declaration, and "
        "the region-month is listed", ok4 and c4.get("outside_grid_masked_complete") == ["Region D 2025-03"]
        and (c4["masked_n"], c4["masked_cases"]) == (rb4t["checks"]["wt"]["masked_n"], rb4t["checks"]["wt"]["masked_cases"])
        if ok4 else False, str(rb4.get("stop"))[:300])
    s_wrong = case(d, "og_month_wrong", ANALYSED, pm, og=dict(OG, n=nm + 1, cases=cm_), outside=OUT)
    _, _, rw = build(s_wrong)
    msg = " ".join(rw.get("stop") or [])
    chk("4 planted error: a wrong declared total stops, naming both totals",
        f"number {nm} contacts and {cm_} cases" in msg and f"declares {nm + 1} and {cm_}" in msg, msg[:300])
    s_marg = case(d, "og_month_margin", ANALYSED, pm, og=OG, outside=OUT)
    xl = os.path.join(d, "og_month_margin.xlsx")
    wb = openpyxl.load_workbook(xl)
    ws = wb.active
    col = 3 + (M.MONTHS.index("2025-02")) * 3 + 3                        # Totalt antal of February
    for r in range(6, ws.max_row):
        if (ws.cell(r, 1).value, ws.cell(r, 2).value, ws.cell(r, 3).value) == ("Region B", M.ALL_S, "0–17"):
            ws.cell(r, col).value = ws.cell(r, col).value - 10
            ws.cell(r, col - 2).value = ws.cell(r, col - 2).value - 10
            break
    wb.save(xl)
    with open(s_marg, encoding="utf-8") as f:
        sp = yaml.safe_load(f)
    sp["source"]["files"][0]["sha256"] = specmod.sha256_file(xl)
    M.write_spec(sp, s_marg)
    _, _, rmg2 = build(s_marg)
    msg = " ".join(rmg2.get("stop") or [])
    chk("4 planted error: a published one-way margin below its strata (the age margin of Region B, February) stops by "
        "the rule for each margin row", "the published margin of age group 0-17 less its strata gives -5" in msg, msg[:300])
    runs = {}
    for name, periods, prof, kw, want in (("og_month", ANALYSED, pm, dict(), want_m),
                                          ("og_year", ["2025"], "socialstyrelsen_sdb_year", dict(monthly=False), want_y)):
        s_ = case(d, name, periods, prof, og=OG, sv=True, outside=OUT, **kw)
        try:
            specmod.lock(s_, os.path.join(out, f"lock_{name}"))
            chk(f"4 {name}: a declaration without n and cases is refused at locking", False, "locked")
        except specmod.SpecError as e:
            os.makedirs(os.path.join(out, f"lock_{name}"), exist_ok=True)
            chk(f"4 {name}: a declaration without n and cases is refused at locking, naming the draft of stage 1",
                "n and cases are required when the specification is locked" in str(e), str(e)[:200])
        except FileNotFoundError:
            chk(f"4 {name}: a declaration without n and cases is refused at locking", False, "no folder")
        _, res1, files = run_analysis.stage1(s_, os.path.join(out, f"s1_{name}"))
        with open(files["spec_draft"], encoding="utf-8") as f:
            draft = yaml.safe_load(f)
        n_, c_ = sum(v[0] for v in want.values()), sum(v[1] for v in want.values())
        chk(f"4 {name}: with the declaration stage1 passes, and its draft gives n and cases equal to the planted units "
            f"({n_}, {c_})", not res1["stop"] and draft["outcomes"][0]["outside_grid"].get("n") == n_
            and draft["outcomes"][0]["outside_grid"].get("cases") == c_, f"{res1['stop']} {draft['outcomes'][0]['outside_grid']}")
        M.write_spec(draft, s_)
        o = os.path.join(out, f"run_{name}")
        dec = os.path.join(d, f"decisions_{name}.md")
        with open(dec, "w", encoding="utf-8") as f:
            f.write(f"| Step | Decision (source) | Check and result |\n|---|---|---|\n| Units outside the grid | Declared "
                    f"for {name} (USER) | Test of --decisions |\n")
        if name == "og_month":                                  # item 6 on the command line
            code, so, se = cli("run", "--spec", s_, "--out", o, "--no-pdf", "--no-manifest", "--decisions", dec)
            ok = code == 0
            err = se[-400:]
        else:
            try:
                run_analysis.run(s_, o, pdf=False, package=True, skip_manifest=True)
                ok, err = True, ""
            except Exception as e:                                   # noqa: BLE001
                ok, err = False, f"{type(e).__name__}: {str(e)[:400]}"
        chk(f"4 {name}: the run passes every check of the full report, the figures and both report sheets", ok, err)
        if ok:
            runs[name] = (s_, o, want, dec)
    for name, (s_, o, want, dec) in runs.items():
        spec = specmod.load(s_)
        pid = spec["id"]
        with open(os.path.join(o, f"{pid}_results_locked.json"), encoding="utf-8") as f:
            S = json.load(f)["scalars"]
        v = lambda k: S[k]["value"]
        n_, c_ = sum(x[0] for x in want.values()), sum(x[1] for x in want.values())
        one = name == "og_year"
        lst = ", ".join(r if one else f"{r} {m}" for (r, m) in sorted(want))
        chk(f"4 {name}: the locked keys equal the planted units: n, cases, area-periods and their list",
            (v("wt.build.outside_grid_n"), v("wt.build.outside_grid_cases"), v("wt.build.outside_grid_area_periods"),
             v("wt.build.outside_grid_list")) == (n_, c_, len(want), lst),
            f"{v('wt.build.outside_grid_n')} {v('wt.build.outside_grid_cases')} {v('wt.build.outside_grid_list')!r}")
        chk(f"4 {name}: published national total = analysed + masked + outside the grid",
            v("wt.build.published_national_total") == v("wt.build.N") + v("wt.build.masked_n") + n_
            and v("wt.build.published_national_cases") == v("wt.build.cases") + v("wt.build.masked_cases") + c_)
        chk(f"4 {name}: the additivity keeps the {len(want)} area-periods apart, and none fails for another reason",
            v("wt.build.additivity_outside_grid") == len(want)
            and v("wt.build.additivity_pass") + len(want) == v("wt.build.additivity_checked"))
        with open(os.path.join(o, f"{pid}_data_report.md"), encoding="utf-8") as f:
            dr = f.read()
        rows_ok = all(re.search(rf"\| {re.escape(r)} \|{'' if one else ' ' + m + ' |'} {x[0]} \| {x[1]} \|", dr)
                      for (r, m), x in want.items())
        sex_row = re.search(rf"\| Region B \|{'' if one else ' 2025-02 |'} \d+ \| \d+ \| [1-9]\d* \| 0 \|", dr)
        chk(f"4 {name}: the data report lists them by area{'' if one else ' and period'}, with the units of no published "
            f"sex in the column of sex", rows_ok and bool(sex_row) and "Published total = analysed + masked + outside the "
            f"stratum grid | yes" in dr)
        with open(os.path.join(o, f"{pid}_analysis_log.md"), encoding="utf-8") as f:
            log = f.read()
        chk(f"4 {name}: the analysis log records the declaration and the units by area{'' if one else ' and period'}",
            f"| Outside the stratum grid wt | Declared: {OG['meaning']}" in log and
            all(f"{r}{'' if one else ' ' + m}: {x[0]} contact" in log for (r, m), x in want.items()))
        with open(os.path.join(o, f"{pid}_full_report.md"), encoding="utf-8") as f:
            full = f.read()
        AP = "regions" if one else "region-months"
        chk(f"4 {name}: the full report states them, that they are not analysed, the meaning and the source",
            f"The published totals also count {n_} contacts" in full and f"that belong to no stratum, in {len(want)} {AP}"
            in full and "They are not analysed." in full and OG["meaning"] in full and OG["source"] in full)
        if not one:
            chk(f"4 {name}: the note of Table B says that the published series counts them",
                "which includes the masked contacts and the contacts outside the stratum grid" in full)
        with open(os.path.join(o, f"{pid}_figures_keys.csv"), encoding="utf-8") as f:
            fk = [r for r in csv.DictReader(f) if r["figure"].startswith("fig1")]
        chk(f"4 {name}: Figure 1 shows them among the units left out", any(r["key"] == "wt.build.outside_grid_n" for r in fk))
        en = text_of_sheet(os.path.join(o, f"{pid}_report_sheet_en.html"))
        sv = text_of_sheet(os.path.join(o, f"{pid}_report_sheet.html"))
        sv_ap = "regioner" if one else "kombinationer av region och månad"
        chk(f"4 {name}: the English report sheet: '<n> contacts (<x>%) in <k> {AP} belonged to no stratum and were not "
            f"analysed'", re.search(rf"{n_} contacts \([\d.]+%\) in {len(want)} {AP} belonged to no stratum and were not "
                                    rf"analysed\.", en), en[en.find("Data:"):en.find("Data:") + 400])
        chk(f"4 {name}: the Swedish report sheet: the same in Swedish", re.search(
            rf"{n_} kontakter \([\d,]+ %\) i {len(want)} {sv_ap} hörde inte till något stratum och analyserades inte\.", sv),
            sv[sv.find("Data:"):sv.find("Data:") + 400])
    # the changed sheet with two and three outcomes, each declaring units outside the grid, with the PDF (layout required)
    extra = [dict(alias="ws", label="Short wait", case=M.MEASURES[0], denominator=M.MEASURES[2],
                  direction="A contact is a case when the wait was within the limit. Worded as if a higher share were worse.",
                  higher_is_worse=True, case_words={"singular": "short wait", "plural": "short waits",
                                                    "sv": {"singular": "kort väntan", "plural": "korta väntetider"}},
                  sv={"label": "Kort väntan"}, outside_grid=dict(OG)),
             dict(alias="wx", label="Wait, repeated", case=M.MEASURES[1], denominator=M.MEASURES[2],
                  direction="The first outcome again, for the layout of the columns. A higher share is worse.",
                  higher_is_worse=True, case_words={"singular": "long wait", "plural": "long waits",
                                                    "sv": {"singular": "lång väntan", "plural": "långa väntetider"}},
                  sv={"label": "Väntan, upprepad"}, outside_grid=dict(OG))]
    for k_out in (2, 3):
        name = f"og_month_{k_out}outcomes"
        s_ = case(d, name, ANALYSED, pm, og=OG, sv=True, outside=OUT)
        with open(s_, encoding="utf-8") as f:
            sp = yaml.safe_load(f)
        sp["outcomes"] += copy.deepcopy(extra[:k_out - 1])
        M.write_spec(sp, s_)
        _, res1, files = run_analysis.stage1(s_, os.path.join(out, f"s1_{name}"))
        with open(files["spec_draft"], encoding="utf-8") as f:
            M.write_spec(yaml.safe_load(f), s_)
        try:
            run_analysis.run(s_, os.path.join(out, f"run_{name}"), pdf=True, package=True, skip_manifest=True)
            spec = specmod.load(s_)
            with open(os.path.join(out, f"run_{name}", f"{spec['id']}_checks.txt"), encoding="utf-8") as f:
                ct = f.read()
            lay = [x.strip() for x in ct.splitlines() if x.strip().startswith("7. layout")]
            chk(f"4 the sheet with {k_out} outcomes, each declaring units outside the grid: the run with the PDF passes every "
                f"check, and both sheets lie inside their columns: " + "; ".join(x.split(": ", 1)[-1] for x in lay),
                len(lay) == 2 and all(x.endswith(" 0 outside") for x in lay) and "RESULT: FAIL" not in ct)
        except Exception as e:                                       # noqa: BLE001
            chk(f"4 the sheet with {k_out} outcomes: the run with the PDF passes every check", False,
                f"{type(e).__name__}: {str(e)[:300]}")
    # clean control: no units outside the grid
    s_cl = case(d, "clean_month", ANALYSED, pm, sv=True)
    with open(s_cl, encoding="utf-8") as f:                  # a benchmark: its decision in the log is not a decision file
        sp = yaml.safe_load(f)
    sp["outcomes"][0]["benchmark"] = dict(value=30, source="an invented target of the hub tests, not a real target")
    M.write_spec(sp, s_cl)
    try:
        run_analysis.run(s_cl, os.path.join(out, "run_clean_month"), pdf=False, package=True, skip_manifest=True)
        spec = specmod.load(s_cl)
        o = os.path.join(out, "run_clean_month")
        with open(os.path.join(o, f"{spec['id']}_results_locked.json"), encoding="utf-8") as f:
            S = json.load(f)["scalars"]
        texts = []
        for fn in (f"{spec['id']}_full_report.md", f"{spec['id']}_data_report.md", f"{spec['id']}_analysis_log.md"):
            with open(os.path.join(o, fn), encoding="utf-8") as f:
                texts.append(f.read())
        texts += [text_of_sheet(os.path.join(o, f"{spec['id']}_report_sheet{x}.html")) for x in ("", "_en")]
        chk("4 clean control: the export without units outside the grid runs without the declaration, with no key and no "
            "word on them", not any(k.startswith("wt.build.outside_grid") for k in S) and not any(
                re.search(r"outside the stratum grid|belong(ed)? to no stratum|något stratum", t) for t in texts))
        log_clean = texts[2]
    except Exception as e:                                           # noqa: BLE001
        chk("4 clean control: the export without units outside the grid runs", False, f"{type(e).__name__}: {str(e)[:300]}")
        log_clean = ""

    # ---- 6. decisions of the chat ---------------------------------------------------------------------------------------
    chk("6 clean control: without --decisions, on a spec with a benchmark, the section of the analysis log is that of "
        "v1.1.0, with no row of decisions",
        log_clean.endswith("## Decisions taken in the chat\n\n(added by the analysis chat)\n")
        and "| Decisions of the chat |" not in log_clean)
    if "og_month" in runs:
        s_, o, _, dec = runs["og_month"]
        spec = specmod.load(s_)
        pid = spec["id"]
        with open(dec, encoding="utf-8") as f:
            dtext = f.read().strip()
        sha = hashlib.sha256(open(dec, "rb").read()).hexdigest()
        pk = os.path.join(o, f"{pid}_package")
        logs = [open(os.path.join(x, f"{pid}_analysis_log.md"), encoding="utf-8").read() for x in (o, pk)]
        chk("6 --decisions: the analysis log of the output folder and that of the package hold the text below the table",
            all(x.endswith(f"## Decisions taken in the chat\n\n{dtext}\n") for x in logs))
        chk("6 --decisions: both logs give the file and its SHA-256 in the table",
            all(f"| Stage 3 | Decisions of the chat | {os.path.basename(dec)} (USER) | SHA-256 {sha};" in x for x in logs))
        n, probs = manifest.check(pk, os.path.join(pk, manifest.NAME))
        with zipfile.ZipFile(os.path.join(o, f"{pid}_package.zip")) as z:
            zlog = z.read(f"{pid}_package/{pid}_analysis_log.md").decode("utf-8")
        chk("6 --decisions: the package verifies against its MANIFEST.sha256, and the zip holds the same log",
            n > 0 and not probs and zlog == logs[1], f"{n} files, {probs[:3]}")
    for name, content in (("missing", None), ("empty", "  \n")):
        dp = os.path.join(d, f"decisions_{name}.md")
        if content is not None:
            with open(dp, "w", encoding="utf-8") as f:
                f.write(content)
        o = os.path.join(out, f"run_decisions_{name}")
        try:
            run_analysis.run(s_cl, o, pdf=False, package=True, skip_manifest=True, decisions=dp)
            chk(f"6 planted error: a decisions file that is {name} stops before the analysis", False, "it ran")
        except run_analysis.RunError as e:
            chk(f"6 planted error: a decisions file that is {name} stops before the analysis (no output folder)",
                ("was not found" if name == "missing" else "is empty") in str(e) and not os.path.exists(o), str(e)[:200])

    # ---- 7. v1.3.0: R1 and Q2 --------------------------------------------------------------------------------------
    d7 = os.path.join(out, "r1")
    os.makedirs(d7, exist_ok=True)
    s_named = case(d7, "named", ANALYSED, "socialstyrelsen_sdb", unreported={("Region C", "2025-05")})
    _, _, b_named = build(s_named)
    s_copy = case(d7, "copy", ANALYSED, profile_file(d7, "socialstyrelsen_sdb", "sdb_copy"), unreported={("Region C", "2025-05")})
    _, _, b_copy = build(s_copy)
    chk("7 R1 clean control: the monthly export with three index columns is read by socialstyrelsen_sdb itself, with the "
        "cells of the copy of the profile", not b_named.get("error") and not b_named["stop"]
        and table(b_named) == table(b_copy), "; ".join(b_named.get("stop", []))[:200])
    pf4 = profile_file(d7, "socialstyrelsen_sdb", "sdb_four", drop_index=False)
    with open(os.path.join(d7, pf4), encoding="utf-8") as f:
        p4 = yaml.safe_load(f)
    p4["layout"]["index_columns"] = 4
    with open(os.path.join(d7, pf4), "w", encoding="utf-8") as f:
        yaml.safe_dump(p4, f, sort_keys=False, allow_unicode=True)
    s_four = case(d7, "four", ANALYSED, pf4)
    _, _, b_four = build(s_four)
    msg = "; ".join(b_four.get("stop", []))
    chk("7 R1 planted: index_columns 4 against three columns stops with the counts of the profile and of the year row",
        "The reader used 4 index columns, from layout.index_columns of the profile, and the year row counts 3" in msg, msg[:300])
    o7 = os.path.join(out, "run_q2")
    try:
        run_analysis.run(s_named, o7, pdf=False, package=False, skip_manifest=True)
        sid = specmod.load(s_named)["id"]
        with open(os.path.join(o7, f"{sid}_results_locked.json"), encoding="utf-8") as f:
            tA = json.load(f)["arrays"]["tableA"]["wt"]
        with open(os.path.join(o7, f"{sid}_stratum_period.csv"), encoding="utf-8") as f:
            spr = [r for r in csv.DictReader(f) if r["status"] == "reported"]
        bad = []
        for r in tA:
            tn = tc = 0
            for pe, c in r["periods"].items():
                rows = [x for x in spr if x["area_label"] == r["area_name"] and x["period"] == pe]
                n_, c_ = sum(int(x["n"]) for x in rows), sum(int(x["cases"]) for x in rows)
                tn, tc = tn + n_, tc + c_
                if (c["n"], c["cases"]) != (n_, c_) or (n_ and abs(c["share"] - c_ / n_) > 1e-12) or (not n_ and c["share"] is not None):
                    bad.append(f"{r['area_name']} {pe}")
            if (r["total"], r["total_cases"]) != (tn, tc) or abs(r["total_share"] - tc / tn) > 1e-12:
                bad.append(f"{r['area_name']} total")
        chk("7 Q2: Table A holds the cases and the share of every region-month and the totals of every region, equal to "
            "the stratum-period table of stage 1", not bad and len(tA) == len(M.REGIONS), "; ".join(bad[:5]))
    except Exception as e:                                                             # noqa: BLE001
        chk("7 Q2: the run of the monthly export", False, f"{type(e).__name__}: {e}")

    # ---- R2 (v1.4.0): inspect for a wide export ------------------------------------------------------------------------
    d2 = os.path.join(out, "r2")
    os.makedirs(d2, exist_ok=True)
    mk2, un2 = {("Region D", "2025-03", "Män", "0–17")}, {("Region C", "2025-05")}
    for name, monthly, fourth in (("month3", True, None), ("year3", False, None), ("month4", True, ("Fas", "Behandling")),
                                  ("year4", False, ("Fas", "Behandling"))):
        x = M.write_export(os.path.join(d2, f"{name}.xlsx"), monthly=monthly, masked=mk2, unreported=un2, fourth=fourth)
        prof = "socialstyrelsen_sdb" if monthly else "socialstyrelsen_sdb_year"
        code, so, se = cli("inspect", "--data", x, "--profile", prof)
        nidx = 4 if fourth else 3
        want = [f"index columns: {nidx} (counted from the year row)", "Region: 7 values:", "'Alla regioner' (",
                "Kön: 3 values:", "Ålder: 4 values:", "'Alla åldrar' (",
                ("periods: 6: 2025-01, 2025-02, 2025-03, 2025-04, 2025-05, 2025-06" if monthly else "periods: 1: 2025"),
                "measures of every period block (3): Antal med väntetid inom 3 dagar", "'X' ("] + (["'--' ("] if monthly else []) + [
                "footer (row ", "Socialstyrelsens statistikdatabas"] + (["Fas: 1 values: 'Behandling'"] if fourth else [])
        miss = [w for w in want if w not in so]
        chk(f"R2 inspect, {'monthly' if monthly else 'annual'} export with {nidx} index columns: the title, the index "
            f"columns counted from the year row with their values and margin labels, the periods, the measures, the codes "
            f"with their counts and the footer, with no specification", code == 0 and not miss, f"{miss} {se[-200:]}")
    x = M.write_export(os.path.join(d2, "no_footer.xlsx"))
    wb = openpyxl.load_workbook(x)
    wb.active.delete_rows(wb.active.max_row)
    wb.save(x)
    code, so, se = cli("inspect", "--data", x, "--profile", "socialstyrelsen_sdb")
    chk("R2 planted error: an export without its footer stops inspect with STOP and exit 1, no traceback",
        code == 1 and "STOP:" in se and "footer" in se and "Traceback" not in se, se[-200:])
    x = M.write_export(os.path.join(d2, "no_year.xlsx"))
    wb = openpyxl.load_workbook(x)
    ws = wb.active
    for rng in list(ws.merged_cells.ranges):
        if rng.min_row == 2:
            ws.unmerge_cells(str(rng))
    for c in range(1, ws.max_column + 1):
        ws.cell(2, c).value = None
    wb.save(x)
    code, so, se = cli("inspect", "--data", x, "--profile", "socialstyrelsen_sdb")
    chk("R2 planted error: an export with an empty year row stops inspect, naming the year row, exit 1, no traceback",
        code == 1 and "year row" in se and "Traceback" not in se, se[-200:])

    # ---- R3 (v1.4.0): the files that describe the data, and the expected non-reporting ---------------------------------
    d3 = os.path.join(out, "r3")
    os.makedirs(d3, exist_ok=True)
    x3 = M.write_export(os.path.join(d3, "export.xlsx"), unreported={("Region C", "2025-05")})
    with open(os.path.join(d3, "metadata.txt"), "w", encoding="utf-8") as f:
        f.write("Synthetic metadata of the hub tests.\n")
    with open(os.path.join(d3, "handbook.txt"), "w", encoding="utf-8") as f:
        f.write("A synthetic handbook of the publisher, not to be redistributed.\n")
    with open(os.path.join(d3, "missing.txt"), "w", encoding="utf-8") as f:
        f.write("Region C did not report May 2025.\n")
    sp3 = M.spec(x3, ANALYSED, "socialstyrelsen_sdb", sid="SYN-20261124-r3", sv=False)
    sp3["source"]["documents"] = [
        dict(path="metadata.txt", description="The metadata of the table.", licence="CC0 1.0"),
        dict(path="handbook.txt", description="The handbook of the publisher.", licence="All rights reserved",
             url="https://example.org/handbook"),
        dict(path="missing.txt", description="The file of missing reporting.", licence="CC0 1.0")]
    sp3["source"]["unreported_expected"] = [dict(area="Region C", periods=["2025-05"], source="missing.txt of the publisher")]
    p3 = M.write_spec(sp3, os.path.join(d3, "spec.yaml"))
    o3 = os.path.join(out, "run_r3")
    try:
        run_analysis.run(p3, o3, pdf=False, package=True, skip_manifest=True)
        ok3 = True
    except Exception as e:                                                             # noqa: BLE001
        ok3, err3 = False, f"{type(e).__name__}: {str(e)[:300]}"
    chk("R3: an export with three files that describe it and the expected non-reporting runs end to end", ok3,
        "" if ok3 else err3)
    if ok3:
        pid3 = "SYN-20261124-r3"
        dr3 = open(os.path.join(o3, f"{pid3}_data_report.md"), encoding="utf-8").read()
        lg3 = open(os.path.join(o3, f"{pid3}_analysis_log.md"), encoding="utf-8").read()
        zn = zipfile.ZipFile(os.path.join(o3, f"{pid3}_package.zip")).namelist()
        shas = [hashlib.sha256(open(os.path.join(d3, n_), "rb").read()).hexdigest()
                for n_ in ("metadata.txt", "handbook.txt", "missing.txt")]
        chk("R3: the data report and the analysis log list the three files with their SHA-256; the package holds the two "
            "under CC0 and references the handbook; the expected non-reporting equals the source",
            all(s in dr3 and s in lg3 for s in shas) and any(z.endswith("documents/metadata.txt") for z in zn)
            and any(z.endswith("documents/missing.txt") for z in zn) and not any(z.endswith("handbook.txt") for z in zn)
            and "against source.unreported_expected (1 expected) | equal |" in dr3, "")
    for name, ue, needle in (
            ("expected but reported", [dict(area="Region C", periods=["2025-05"], source="s"),
                                       dict(area="D", periods=["2025-03"], source="s")],
             "expected as not reported but reported: Region D 2025-03"),
            ("not reported but not expected", [dict(area="Region A", periods=["2025-02"], source="s")],
             "not reported but not expected: Region C 2025-05")):
        sp_ = copy.deepcopy(sp3)
        sp_["source"]["unreported_expected"] = ue
        _, _, r_ = build(M.write_spec(sp_, os.path.join(d3, "spec_bad.yaml")))
        msg = " ".join(r_.get("stop") or [])
        chk(f"R3 planted error: an area-period {name} stops, naming both lists",
            "differ from source.unreported_expected" in msg and needle in msg, msg[:300])
    sp_ = copy.deepcopy(sp3)
    sp_["source"]["documents"] = [dict(path="absent.txt", description="A file.", licence="CC0 1.0")]
    try:
        specmod.load(M.write_spec(sp_, os.path.join(d3, "spec_absent.yaml")))
        msg = ""
    except specmod.SpecError as e:
        msg = str(e)
    chk("R3 planted error: a file of source.documents that does not exist is refused, naming it",
        "source.documents[0]: file not found: absent.txt" in msg, msg[:200])

    # ---- Q1 (v1.4.0): the anomaly rule on the share of cases, and the level shifts at a known break ------------------
    dq = os.path.join(out, "q1")
    os.makedirs(dq, exist_ok=True)
    brk = [dict(areas=["Region D", "Region E"], first_period="2025-04", event="A new record system in these regions.",
                source="An invented note of the hub tests.")]

    def q1(name, **kw):
        x = M.write_export(os.path.join(dq, f"{name}.xlsx"), **kw)
        sp_ = M.spec(x, M.MONTHS, "socialstyrelsen_sdb", sid=f"SYN-20261124-{name.replace('_', '-')}", sv=False)
        sp_["source"]["breaks"] = copy.deepcopy(brk)
        _, _, r_ = build(M.write_spec(sp_, os.path.join(dq, f"{name}.yaml")))
        return r_
    rq0, rq1, rq2 = q1("q1_clean"), q1("q1_jump", share_jump={("Region A", "2025-03"): 1.6}), \
        q1("q1_level", share_level={("Region D", "2025-04"): 1.4})
    sf = lambda r_: [(f["area_label"], f["period"]) for f in r_.get("share_flags") or []]
    lf = lambda r_: [(x["area_label"], x["flagged"]) for x in r_.get("level_shifts") or []]
    cf = lambda r_: [(f["area_label"], f["period"]) for f in r_.get("flags") or []]
    chk("Q1 clean control: the export with no change of the share gives no flag of the share of cases and no level shift "
        "flagged at the break of Region D and E", not rq0.get("stop") and sf(rq0) == []
        and lf(rq0) == [("Region D", False), ("Region E", False)], f"{sf(rq0)} {lf(rq0)}")
    chk("Q1 planted error: a jump of the share of Region A in March at constant counts is flagged by the rule on the share "
        "of cases and by no rule of the counts", sf(rq1) == [("Region A", "2025-03")] and cf(rq1) == cf(rq0),
        f"{sf(rq1)} {cf(rq1)}")
    chk("Q1 planted error: a level shift of the share of Region D from April, at its known break, is flagged; Region E, "
        "under the same break without a shift, is not (clean control)",
        lf(rq2) == [("Region D", True), ("Region E", False)], str(lf(rq2)))
    # the review of STOP B (Johan, 2026-12-05): the rule compares each region-month with the nation in the same month
    season = {(r_, "2025-05"): 12 for r_ in M.REGIONS}
    rq3 = q1("q1_season", share_add=season)
    rq4 = q1("q1_season_jump", share_add=season, share_jump={("Region A", "2025-03"): 1.6})
    rows3 = rq3["checks"]["wt"]["share_by_area_period"]
    dep = []
    for r_ in M.REGIONS:
        s_ = {x["period"]: x["cases"] / x["n"] for x in rows3 if x["area_label"] == r_}
        med_ = sorted(s_.values())[len(s_) // 2 - 1: len(s_) // 2 + 1]
        dep.append(100 * (s_["2025-05"] - sum(med_) / 2))
    chk("Q1 after the review of STOP B: a seasonal swing common to every region (the share of cases of every region "
        "raised by 12 percentage points in May, at constant counts) is not flagged by the rule on the share of cases, although "
        "the share of each region departs from its own median by more than 5 percentage points in May (planted common "
        "swing; the rule of STOP B flagged it)",
        not rq3.get("stop") and sf(rq3) == [] and min(dep) > 5, f"{sf(rq3)} {[round(x, 1) for x in dep]}")
    chk("Q1 after the review of STOP B: with the same common swing, a jump of the share of Region A alone in March is "
        "flagged, and nothing else (planted single-area error)", sf(rq4) == [("Region A", "2025-03")], str(sf(rq4)))

    # ---- B6 (v1.4.0): an area left out as a whole --------------------------------------------------------------------
    lo_b = dict(area="Region B", period="all", reason="The publisher reports that the figures of the region are wrong.",
                source="An invented answer of the publisher, in the tests.",
                sv={"reason": "Utgivaren meddelar att regionens siffror är fel."})
    d6 = os.path.join(out, "b6")
    os.makedirs(d6, exist_ok=True)
    x6 = M.write_export(os.path.join(d6, "export.xlsx"))
    sp6 = M.spec(x6, ANALYSED, "socialstyrelsen_sdb", sid="SYN-20261124-b6", sv=True)
    sp6["exclude_area_periods"] = [lo_b]
    p6 = M.write_spec(sp6, os.path.join(d6, "spec_examples_b.yaml"))
    try:
        specmod.load(p6)
        msg = ""
    except specmod.SpecError as e:
        msg = str(e)
    chk("B6 planted error: an example area of Figure 2 left out as a whole is refused with its question",
        "the example area B is left out as a whole" in msg, msg[:200])
    sp6["figures"]["examples"] = ["C", "D", "E"]
    p6 = M.write_spec(sp6, os.path.join(d6, "spec.yaml"))
    o6 = os.path.join(out, "run_b6")
    try:
        run_analysis.run(p6, o6, pdf=False, package=True, skip_manifest=True)
        ok6 = True
    except Exception as e:                                                             # noqa: BLE001
        ok6, err6 = False, f"{type(e).__name__}: {str(e)[:300]}"
    chk("B6: the monthly export with Region B left out as a whole (period all) runs end to end with every check passed, "
        "in English and Swedish", ok6, "" if ok6 else err6)
    if ok6:
        sp_all = copy.deepcopy(sp6)
        sp_all.pop("exclude_area_periods")
        _, _, r_all = build(M.write_spec(sp_all, os.path.join(d6, "spec_all.yaml")))
        _, _, r_b6 = build(p6)
        t_all = {k_: v for k_, v in table(r_all).items() if k_[0] != 2}
        chk("B6: the stratum table of the run holds no row of Region B, and its other rows equal those of the same export "
            "with no area left out (what the engine analyses)", table(r_b6) == t_all and all(k_[0] != 2 for k_ in table(r_b6)),
            f"{len(table(r_b6))} rows, {len(t_all)} expected")
        pid6 = "SYN-20261124-b6"
        fr6 = open(os.path.join(o6, f"{pid6}_full_report.md"), encoding="utf-8").read()
        sh_en = text_of_sheet(os.path.join(o6, f"{pid6}_report_sheet_en.html"))
        sh_sv = text_of_sheet(os.path.join(o6, f"{pid6}_report_sheet.html"))
        chk("B6: the full report names Region B left out as a whole, every month, once in the Analysis summary, and both "
            "sheets name it once with its reason",
            "Region B, every month, as a whole. Reason: The publisher reports" in fr6
            and sh_en.count("Region B, every month.") == 1 and sh_sv.count("Region B, alla månader.") == 1,
            f"{sh_en.count('Region B')} {sh_sv.count('Region B')}")
        p7 = copy.deepcopy(sp6)
        p7["exclude_area_periods"] = [dict(lo_b, area=a) for a in ("A", "B", "C", "D", "E")]
        p7["figures"]["examples"] = []
        try:
            specmod.load(M.write_spec(p7, os.path.join(d6, "spec_five.yaml")))
            msg = ""
        except specmod.SpecError as e:
            msg = str(e)
        chk("B6 planted error: five of the six regions left out as a whole is refused, since one region would remain",
            "1 area remains" in msg, msg[:200])

    n_ok = sum(1 for _, ok, _ in res_ if ok)
    for name, ok, det in res_:
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f": {det}" if det and not ok else ""))
    print(f"sdb/test_sdb: {n_ok} of {len(res_)} checks passed (output in {out})")
    return 0 if n_ok == len(res_) else 1


if __name__ == "__main__":
    sys.exit(main())
