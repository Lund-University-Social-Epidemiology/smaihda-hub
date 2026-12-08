"""
hub/build_strata.py: stratum tables in the ESS column schema, the build checks and the data report.

Starts from main() of SI-7_build_stratum_tables_VT.py (VT package v1.9.1). The reading part of
that program is in hub/ingest.py.

Adaptations (each change from the VT program):
  B1. Areas, sociodemographic dimensions with their categories and margin labels, outcomes with
      their filter, case and denominator, periods and checksums come from the spec, in place of
      REGIONS, SEXES, AGES, PHASES, MEAS, AGG, CHECKSUMS and EXPECTED_MONTHS.
  B2. strata_sociodem_id follows the order of the spec's dimensions and categories
      (hub/spec.sociodem_index); strata_global_id = area code x 10^(digits of the number of
      sociodemographic strata) + strata_sociodem_id. For the golden VT spec both equal the VT coding.
  B3. One stratum table per outcome, with the outcome alias in the column outcome (VT: one table per
      phase with outcome "over90").
  B4. Columns: area, cntry, strata_sociodem_id, strata_global_id, the group flag named in the spec
      (VT: norra), one column per sociodemographic dimension named in the spec (VT: sex, age6),
      outcome, n, cases, area_label, periods_reported, periods_masked, periods_unreported. The
      patient-chosen columns (pc_n, pc_cases, chosen) are removed: that sensitivity analysis was
      withdrawn, and extra analyses are now defined in the spec (sensitivity_extra).
  B5. The identity "inom 90 + över 90 = Totalt antal" becomes source.identities of the spec.
  B6. The missing-data pattern, its classification (area-wide non-reporting, masking within the
      area-period, anything else stops), the masked counts derived from the area margins, the
      checksums, the month-count test and the reconciliation of the published national total with
      the analysed and masked counts are kept, with generic names (period for month, area for region,
      cases for over90).
  B7. Added for the data report (build prompt, Data report): additivity of the published margins
      where every stratum cell is visible, strata below minn, the smallest stratum, periods per area,
      the national series by period (published and analysed), and anomaly flags. The anomaly rule
      compares an area-period's share of the national total of the same period with the area's median
      share over the included periods (thresholds 0.5 and 2.0, configurable; Johan, 2026-11-20).
      Flags are reported, never acted on.
  B8. Outputs are written to an output folder with the analysis ID as prefix, and the data report is
      written as JSON and Markdown. The VT program wrote into its own folder and printed a summary.
  B10. A source that publishes no area total or no national total for a period of the spec stops with a message
       that names the question for the user (scope E, 2026-11-21), in place of a KeyError.
  B9. New (build prompt, profiles long_table and microdata_csv): the survey-weight sums of the microdata reader
      (<prefix>_sum, _cases, _noncases, _sq_cases, _sq_noncases per stratum, for each weight of the spec) are summed
      over the periods into the stratum table, for the weighted versions of hub/sensitivity.py; the records that
      the microdata reader left out are counted in the data report.
  B11. An area with no stratum of settings.minn or more individuals, or a sociodemographic stratum that reaches minn in
       no area, stops the build with a message that names the question for the user (P7, Johan, 2026-11-21; the case of
       hub/derived.py D9, asked here at the STOP of stage 1, before the spec is locked).
  B12. The data report names the counts with the unit of the spec ("Contacts (denominator), analysed", "Masked
       contacts" for VT), not with the fixed word "individuals", and puts the area label at the start of a row with
       its first letter raised and the rest as the spec gives it, where str.capitalize() lowered the rest (Johan's
       review of 65c3feb, 2026-11-22). The area-periods are named by hub/spec.py combination() (V8; review of
       f447220): "Region-periods", or "Combinations of European country and period" where the area label has more
       than one word.
  B13. v1.0.1, request 1 (Johan, STOP A of 2026-11-23): with one period, the data report leaves out the area-periods
       reported or not and the anomaly rule, which cannot flag with one period, and counts the masked cells and the
       additivity in areas and strata (rule a and b of hub/spec.py V9): "Areas with masked cells", "Strata masked / not
       reported", "25 of 25 areas" (golden Malmö: "Area-periods | 25, of which 0 not reported by the area ...").
  B14. v1.0.1, request 2: a count of one takes the singular in the stop of B10 ("for 1 region-period") and in the data
       report ("1 data row", "1 of 1 region-period").
  B15. v1.1.0, item 5: the profile is that of profiles/ named in the spec or a profile file given by its path from the
       folder of the spec, validated against the schema of hub/profile.py (a refusal names the field).
  B19. v1.3.0, Q4 and A8 (Johan, STOP A of 2026-11-24): an area-period of exclude_area_periods, left out on the user's
       decision, takes the status "left out" in every stratum cell and leaves the stratum tables before pooling, as an
       area-period not reported does, so that H5, H6 and minn treat it the same way. It is not a missing-data pattern,
       its margins are not checked for additivity or units outside the grid, and its published area total is counted as
       left out: published = analysed + masked + outside the grid + left out. The stratum table counts it in a column
       periods_left_out, written only for a spec that leaves area-periods out. The data report lists each with its reason
       and source.
  B20. v1.3.0, Q3: the known breaks of the source (source.breaks) are listed in the data report, beside the anomaly flags
       and the national series, and a flag at the first period of a break in its area is marked.
  B21. v1.3.0, Q2: the data report gives the share of cases by area and period from the published area totals, the counts
       that the anomaly rule reads, for inspection.
  B22. v1.3.0, A4: the number of index columns that the reader found is recorded (checks.index_columns_found), so that the
       rebuild do-file of hub/stata_kit.py uses the same count.
  B23. v1.4.0, the known defect B4 of v1.2.0 and v1.3.0: with units outside the stratum grid declared, an area-period
       with a masked cell no longer stops where every one-way margin of every dimension is published and the margins
       of each dimension add up to the area total (margins_complete()): no unit falls outside the grid there, and its
       masked units are derived as without the declaration; the data report lists these area-periods. Elsewhere the
       stop stands, and names the condition.
  B24. v1.4.0, the known defect B6 of v1.3.0 (an area left out as a whole): the areas whose every period is left
       out (spec.left_out_areas(), exclude_area_periods with period all or an entry for each period) leave the
       stratum tables, so that the engine analyses the other areas; their area totals are counted as left out in
       the reconciliation, as for any left-out area-period, and the data report names them.
  B29. v1.5.0 (task item a; D2 of the plan): the designs with one grouping. In design areas each area row is its own
      stratum cell and its own margin, the national row is reconciled with the sum of the areas, and the masked units of a
      period are the national total less the areas that report; in design strata the single area of the spec (hub/spec.py
      INTERNAL_AREA) is given to every row by the reader, the national row is the margin of that area, and the data report
      names no area. The data report words the groups of the design (hub/spec.py group_words()), and leaves out what does
      not exist there: in areas the additivity of the area margins and the strata masked, in strata the area, the
      anomaly flags and the shares by area.
  B30. v1.5.0 (D15; Johan, 2026-12-06): an outcome with case_from complement (hub/spec.py V27) is built on the measure of
      its analysed case, the denominator minus the published count that hub/ingest.py complement() formed for every cell
      and margin, so that the stratum table, the totals, the missing-data pattern and the published margins of the
      masking handlings hold the analysed case. The data report says so, and lists the rows of the stratum table with
      the published count, the denominator and the analysed case (complement_md()).
  B28. v1.5.0 (task item d; V26): a data file read from a table of a published PDF (source.pdf_table) is read again
      from the PDF with hub/pdf_table.py, and a CSV that differs from it stops the run (the versions of poppler named);
      the data report shows the extracted table beside the image of its page, with each row's printed strings, its
      share and its check (published_table(), published_table_md()).
  B25. v1.4.0, R3: the files that describe the data (source.documents) are listed in the data report with their
       SHA-256 and whether the package holds them; the area-periods not reported in every cell are compared in both
       directions with source.unreported_expected, and a difference stops with both lists and its question.
  B27. v1.4.0 (STOP W of 2026-12-05): the request no longer asks for the words of the reports; the analysis chat writes
      them in the specification from the request and the data, in English and, for a Swedish report sheet, in Swedish.
      The data report lists them (words_md()), with whether the unit is a person, so that the review sees them.
  B26. v1.4.0, Q1: a second anomaly rule, on the share of cases (share_flags(), settings.anomaly_share), and the
       level shifts at the known breaks; in the data report beside the rule of the counts, never acted on. After the
       review of STOP B (Johan, 2026-12-05) it compares the share of each area-period with the national share of the
       same period, as the rule of the counts does, so that a change common to all areas is not flagged.
  B16. v1.2.0, item 2 (Johan, review of STOP A of 2026-11-24): the stop of B10 names only what is missing, the area
       totals, the national totals or both, without a count of zero ("no area total for 0 area-periods ()"), and points
       to margins.generate of the profile, which the readers wide_xlsx and long_csv read, in place of the profile
       stratum_table, which cannot read a wide export.
  B17. v1.2.0, item 5: where the source holds more periods than the analysis, the data report names the periods of the
       analysis beside those of the source.
  B31. v1.6.0 (task item 1.3; F1 and R12 of the review of STOP A): the data report writes the meaning of the units
       outside the stratum grid and the event of a known break with a full stop only where the text lacks one
       (hub/spec.py full_stop()), as their sources; before, a meaning or an event without its own full stop ran into
       "Source:". C35 of hub/check_report.py reads the data report for a doubled full stop. Task item 1.4 (D22): in
       the table of a published PDF, a row whose printed percentage matches only some roundings of its share is marked
       "passed, at a tie" with them (hub/pdf_table.py share_roundings()).
  B32. v1.6.0 (task item 2.2; #9 g, G7, R10): the size of the smallest stratum or area is written with the word of the
       unit ("stratum 7, 1234 individuals", fmt_stratum()), not "n = 1234", since n is the count of cases in a PDF
       table; an empty title or footer of the source file is left out ("Footer: ." for a CSV of hub/pdf_table.py); with
       case_from complement, the column of the national series that holds the complement of the published count is
       headed "Complement of the published count". Task item 2.3 (D6): the source of a table read from a published
       PDF is dated "downloaded", every other source "extracted" (hub/spec.py source_verb()).
Unchanged: complete case at the level of the stratum-period (a stratum-period whose denominator is
not a count is set aside), pooling of the included periods, and the stop on every failed check.

Run: python -m hub.build_strata --spec <spec.yaml> --out <folder>
"""
import argparse
import collections
import csv
import html
import json
import shutil
import os
import re
import math
import statistics
import sys

import yaml

from hub import ingest, profile as profmod, spec as specmod

HUB_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class BuildError(Exception):
    pass


def load_profile(name, base_dir=None):
    """B15 (v1.1.0, item 5): the profile named in profiles/ or given by its path from base_dir (the folder of the spec),
    validated against the schema of hub/profile.py."""
    try:
        return profmod.load(name, base_dir)
    except profmod.ProfileError as e:
        raise BuildError(str(e))


def parse_identity(text):
    lhs, rhs = text.split("=")
    return [t.strip() for t in lhs.split("+")], rhs.strip()


def build(spec, profile, src):
    area_var = spec["area"]["variable"]
    area_margin = spec["area"]["margin"]
    dims = spec["sociodemographic"]
    dim_vars = [d["variable"] for d in dims]
    dim_margin = {d["variable"]: d["margin"] for d in dims}
    sd_index = specmod.sociodem_index(spec)
    areas = specmod.area_codes(spec)
    code_of = {a["label"]: a["code"] for a in areas}
    short_of = {a["label"]: a["short"] for a in areas}
    gmult = specmod.global_multiplier(spec)
    group = spec["area"].get("group")
    periods_spec = [str(p) for p in spec["period"]["periods"]]
    minn = spec["settings"]["minn"]
    identities = [parse_identity(t) for t in spec["source"].get("identities", [])]
    cells = src["cells"]

    def is_margin_row(c):
        return c["index"][area_var] == area_margin or any(c["index"][v] == dim_margin[v] for v in dim_vars)

    def matches(c, flt):
        return all(c["index"].get(k) == v for k, v in (flt or {}).items())

    checks = {"periods_in_source": src["periods"], "symbols_all_cells": src["symbol_counts"],
              "margins_built": src.get("margins_built")}                                        # v1.4.0, B3
    if src.get("index_names"):                                                                  # B22, A4
        checks["index_columns_found"] = len(src["index_names"])
    excl = specmod.left_out(spec)                                                               # B19
    lo_areas = set(specmod.left_out_areas(spec))                                                # v1.4.0, B6
    checks["left_out_areas"] = specmod.left_out_areas(spec)
    stop = []
    out = dict(tables={}, stratum_period=[], margins=[], pattern=[], flags=[], series=[])

    # areas and categories present in the stratum rows equal those of the spec
    strat_all = [c for c in cells if not is_margin_row(c)]
    got_areas = sorted({c["index"][area_var] for c in strat_all})
    if got_areas != sorted(code_of):
        stop.append(f"areas in the source {got_areas} differ from the spec")
    for d in dims:
        got = sorted({c["index"][d["variable"]] for c in strat_all})
        want = sorted(c["label"] for c in d["categories"])
        if got != want:
            stop.append(f"categories of {d['variable']} in the source {got} differ from the spec {want}")
    if stop:
        raise BuildError("; ".join(stop))

    for o in spec["outcomes"]:
        al, case_m, den_m = o["alias"], specmod.case_measure(o), o["denominator"]                 # B30 (V27)
        oc = [c for c in cells if matches(c, o.get("filter"))]
        strat = [c for c in oc if not is_margin_row(c)]
        n_grid = len(areas) * len(sd_index)
        if len(strat) != n_grid * len(src["periods"]):
            stop.append(f"{al}: {len(strat)} stratum-period rows, expected {n_grid} x {len(src['periods'])}")
        area_tot = {(c["index"][area_var], c["period"]): c for c in oc
                    if c["index"][area_var] != area_margin and all(c["index"][v] == dim_margin[v] for v in dim_vars)}
        nat_tot = {c["period"]: c for c in oc
                   if c["index"][area_var] == area_margin and all(c["index"][v] == dim_margin[v] for v in dim_vars)}
        no_area = [f"{a['label']} {per}" for a in areas for per in periods_spec if (a["label"], per) not in area_tot]
        no_nat = [per for per in periods_spec if per not in nat_tot]
        if no_area or no_nat:                                                                   # B10
            A = spec["area"]["label"]
            ap = specmod.area_period(spec, generic=True)
            miss = []                                                                           # B16: no count of zero
            if no_area:
                miss.append(f"no {A} total for {len(no_area)} {ap[0 if len(no_area) == 1 else 1]} "         # B14
                            f"({', '.join(no_area[:3])}{', ...' if len(no_area) > 3 else ''})")
            if no_nat:
                miss.append(f"no national total for {len(no_nat)} {'period' if len(no_nat) == 1 else 'periods'} "
                            f"({', '.join(no_nat[:3])}{', ...' if len(no_nat) > 3 else ''})")
            raise BuildError(
                f"{al}: the source publishes {' and '.join(miss)}. The hub needs the "
                f"published margins (the {A} totals, the national totals and the one-way margins) to check the stratum "
                f"table against the published totals and, where cells are masked, to classify them and to run the "
                f"masking handlings H2 to H6. Question for the user: does the source publish these margins, for example "
                f"in a separate table or an export with the totals? A table of strata only, with no masked cell, can be "
                f"read with margins.generate: true in its source profile (the readers wide_xlsx and long_csv, as the "
                f"profile stratum_table does), which builds the margins from the strata.")
        # ---- stratum-period long rows
        sp = []
        for c in strat:
            labels = tuple(c["index"][v] for v in dim_vars)
            st = c["row_status"]
            status = {"int": "reported", "masked": "masked", "unreported": "unreported"}.get(st)
            if status is None:
                stop.append(f"{al}: row status {st} in {c['index']} {c['period']}")
                continue
            if c["period"] not in periods_spec:
                continue
            if (c["index"][area_var], c["period"]) in excl:                                    # B19
                status = "left out"
            row = dict(outcome=al, area=code_of[c["index"][area_var]], area_label=c["index"][area_var],
                       strata_sociodem_id=sd_index[labels]["sd"], period=c["period"], status=status,
                       n=int(c["values"][den_m]) if status == "reported" else "",
                       cases=int(c["values"][case_m]) if status == "reported" else "",
                       symbol=c["values"][den_m] if status != "reported" else "")
            for d, lab in zip(dims, labels):
                row[d["name"]] = lab
            if status == "reported" and c.get("weights"):                                       # B9
                row.update(c["weights"][al])
            if status == "reported":
                for parts, total in identities:
                    if sum(int(c["values"][p]) for p in parts) != int(c["values"][total]):
                        stop.append(f"{al}: identity fails in {c['index']} {c['period']}")
            sp.append(row)
        sp.sort(key=lambda r: (r["area"], r["strata_sociodem_id"], r["period"]))
        out["stratum_period"].extend(sp)

        # ---- missing-data pattern by area and period
        pat = []
        for a in areas:
            for per in periods_spec:
                if (a["label"], per) in excl:                                                   # B19
                    continue
                rs = [r for r in sp if r["area_label"] == a["label"] and r["period"] == per]
                nx = sum(r["status"] == "masked" for r in rs)
                nd = sum(r["status"] == "unreported" for r in rs)
                if nx == 0 and nd == 0:
                    continue
                at = area_tot[(a["label"], per)]
                at_st = at["row_status"]
                rep_n = sum(r["n"] for r in rs if r["status"] == "reported")
                rep_c = sum(r["cases"] for r in rs if r["status"] == "reported")
                if nd == len(sd_index) and at_st == "unreported":
                    cls = "area-wide non-reporting"
                elif nx > 0 and nd == 0:
                    cls = "masking within the area-period"
                else:
                    cls = "other"
                    stop.append(f"{al}: unclassified missing pattern in {a['label']} {per}")
                pat.append(dict(outcome=al, area=a["code"], area_label=a["label"], period=per,
                                n_masked=nx, n_unreported=nd,
                                area_total=at["values"][den_m], area_cases=at["values"][case_m],
                                reported_strata_total=rep_n,
                                masked_n=(int(at["values"][den_m]) - rep_n) if at_st == "int" else "",
                                masked_cases=(int(at["values"][case_m]) - rep_c) if at_st == "int" else "",
                                classification=cls))
        out["pattern"].extend(pat)

        # ---- stratum table (complete case)
        agg = collections.OrderedDict()
        for a in areas:
            for labels, info in sorted(sd_index.items(), key=lambda kv: kv[1]["sd"]):
                sd = info["sd"]
                row = dict(area=a["code"], cntry=a["short"], strata_sociodem_id=sd,
                           strata_global_id=a["code"] * gmult + sd)
                if group:
                    row[group["name"]] = 1 if a["label"] in group["members"] else 0
                for d, j in zip(dims, info["idx"]):
                    cat = d["categories"][j]
                    row[d["name"]] = int(cat.get("code", j + 1))
                row.update(outcome=al, n=0, cases=0, area_label=a["label"],
                           periods_reported=0, periods_masked=0, periods_unreported=0)
                if excl:                                                                        # B19
                    row["periods_left_out"] = 0
                for col in weight_columns(spec):                                                  # B9
                    row[col] = 0.0
                agg[(a["code"], sd)] = row
        used = set()
        for r in sp:
            t = agg[(r["area"], r["strata_sociodem_id"])]
            if r["status"] == "reported":
                t["n"] += r["n"]
                t["cases"] += r["cases"]
                for col in weight_columns(spec):                                                  # B9
                    t[col] += r.get(col, 0.0)
                t["periods_reported"] += 1
                used.add(r["period"])
            elif r["status"] == "masked":
                t["periods_masked"] += 1
            elif r["status"] == "left out":                                                     # B19
                t["periods_left_out"] += 1
            else:
                t["periods_unreported"] += 1
        rows = [t for t in agg.values() if t["area_label"] not in lo_areas]                  # v1.4.0, B6
        out["tables"][al] = rows

        K = sum(1 for t in rows if t["n"] > 0)
        N = sum(t["n"] for t in rows)
        C = sum(t["cases"] for t in rows)
        share = round(100 * C / N, 2) if N else None
        ck = dict(K_n_gt_0=K, K_grid=len(rows), N=N, cases=C, share_pct=share, share_exact=C / N if N else None,
                  periods_in_analysis=sorted(used), n_periods_in_analysis=len(used),
                  empty_strata=[dict(area_label=t["area_label"], strata_sociodem_id=t["strata_sociodem_id"])
                                for t in rows if t["n"] == 0],
                  strata_below_minn=[dict(area_label=t["area_label"], strata_sociodem_id=t["strata_sociodem_id"], n=t["n"])
                                     for t in rows if 0 < t["n"] < minn],
                  smallest_stratum=min(({"area_label": t["area_label"], "strata_sociodem_id": t["strata_sociodem_id"], "n": t["n"]}
                                        for t in rows if t["n"] > 0), key=lambda x: x["n"], default=None))
        # B11 (P7): an area with no stratum of minn or more has no EAR, and a sociodemographic stratum that reaches minn
        # in no area has no shared component; the size-standardised decomposition does not exist for them
        # (hub/derived.py D9). Stopped here, so that the question is asked at the STOP of stage 1, before the spec is
        # locked and the engine is run.
        occ = [t for t in rows if t["n"] > 0]
        no_a = sorted({t["area_label"] for t in occ} - {t["area_label"] for t in occ if t["n"] >= minn})
        no_s = sorted({t["strata_sociodem_id"] for t in occ} - {t["strata_sociodem_id"] for t in occ if t["n"] >= minn})
        if specmod.one_grouping(spec):            # V25 (B29): no EAR and no shared component are reported; a group below
            no_a = no_s = []                      # minn leaves the standardised measures, as in decompose()
            if occ and not any(t["n"] >= minn for t in occ):
                G = specmod.group_words(spec)[1]
                stop.append(f"{al}: no {specmod.group_words(spec)[0]} has {minn} or more {spec['units']['plural']} "
                            f"(settings.minn {minn}), so the measures that give every one of the {G} the same weight do not "
                            f"exist. Question for the user: lower settings.minn, or merge categories?")
        if no_a or no_s:
            what = []
            if no_a:
                what.append(f"{len(no_a)} {'area has' if len(no_a) == 1 else 'areas have'} no stratum of {minn} or more "
                            f"individuals ({', '.join(map(str, no_a))}), so no EAR")
            if no_s:
                what.append(f"{len(no_s)} sociodemographic {'stratum reaches' if len(no_s) == 1 else 'strata reach'} {minn} "
                            f"individuals in no area (strata_sociodem_id {', '.join(map(str, no_s))}), so no shared stratum "
                            f"ARD component")
            stop.append(f"{al}: " + "; ".join(what) + f" (settings.minn {minn}). The engine leaves strata below minn out of "
                        f"the measures that give every stratum the same weight, and the size-standardised decomposition "
                        f"does not exist there. Question for the user: lower settings.minn (minn = 1 puts every stratum in "
                        f"every measure, at the cost of binomial noise), merge categories, or leave the area out?")
        exp = o.get("checksums")
        if exp:
            ok = (K == exp["K"] and N == exp["N"] and C == exp["cases"] and share == exp["share_pct"])
            ck.update(checksums_expected=exp, checksum_pass=ok)
            if not ok:
                stop.append(f"{al}: checksum failed: K={K} N={N} cases={C} share={share} expected {exp}")

        # ---- B18 (v1.2.0, item 4): the additivity of the area margins where every stratum cell of the area-period is
        # visible, and, for an outcome that declares them (outcomes[].outside_grid), the units outside the stratum grid
        og = o.get("outside_grid")
        add_ok, add_bad, add_out, og_masked, og_complete = 0, [], [], [], []
        one_way = {}
        if og:
            for c in oc:
                off = [v for v in dim_vars if c["index"][v] != dim_margin[v]]
                if c["index"][area_var] != area_margin and len(off) == 1:
                    one_way[(c["index"][area_var], c["period"], off[0], c["index"][off[0]])] = c
        for a in areas:
            for per in periods_spec:
                if (a["label"], per) in excl:                                                   # B19
                    continue
                rs = [r for r in sp if r["area_label"] == a["label"] and r["period"] == per]
                at = area_tot[(a["label"], per)]
                if og and any(r["status"] == "masked" for r in rs):
                    if not margins_complete(spec, a["label"], per, at, den_m, case_m, one_way):     # v1.4.0, B4
                        og_masked.append(f"{a['label']} {per}")
                    else:
                        og_complete.append(f"{a['label']} {per}")
                    continue
                if not (all(r["status"] == "reported" for r in rs) and at["row_status"] == "int"):
                    continue
                sn, sc = sum(r["n"] for r in rs), sum(r["cases"] for r in rs)
                un, uc = int(at["values"][den_m]) - sn, int(at["values"][case_m]) - sc
                rec = None
                if un == 0 and uc == 0:
                    add_ok += 1
                elif og and un > 0 and 0 <= uc <= un:
                    rec = dict(outcome=al, area=a["code"], area_label=a["label"], period=per, n=un, cases=uc)
                    add_out.append(rec)
                else:
                    add_bad.append(dict(area_label=a["label"], period=per, strata_n=sn,
                                        margin_n=at["values"][den_m], strata_cases=sc, margin_cases=at["values"][case_m]))
                    continue
                if og:                              # the same rule for each published one-way margin of the area-period
                    by_dim = outside_by_dimension(spec, al, a["label"], per, rs, at, den_m, case_m, un, uc, one_way, stop)
                    if rec is not None:
                        rec["by_dim"] = by_dim
        if og_masked:
            stop.append(f"{al}: {len(og_masked)} {specmod.area_period(spec, generic=True)[0 if len(og_masked) == 1 else 1]} "
                        f"({', '.join(og_masked[:3])}{', ...' if len(og_masked) > 3 else ''}) "
                        f"{'holds' if len(og_masked) == 1 else 'hold'} masked stratum cells, and the outcome declares "
                        f"units outside the stratum grid (outcomes[].outside_grid). Where a cell is masked, the masked units "
                        f"and the units outside the grid cannot be told apart, since both are the {spec['area']['label']} "
                        f"total less the strata that are visible, unless every one-way margin of the "
                        f"{specmod.area_period(spec, generic=True)[0]} is published and the margins of each dimension add "
                        f"up to its total. Question for the user: can the source give the table without masked cells, "
                        f"for example over a longer period or with fewer categories, or with every one-way margin?")
        if og:
            ck["outside_grid_masked_complete"] = og_complete                                  # v1.4.0, B4
        out_n, out_c = sum(r["n"] for r in add_out), sum(r["cases"] for r in add_out)

        # ---- published national totals, reconciliation, series by period
        nat_rows = [nat_tot[p] for p in src["periods"] if p in nat_tot]
        if len(nat_rows) != len(src["periods"]):
            stop.append(f"{al}: national total rows {len(nat_rows)} for {len(src['periods'])} periods")
        nat_incl = [nat_tot[p] for p in periods_spec]
        pub_N = sum(int(c["values"][den_m]) for c in nat_incl if c["row_status"] == "int")
        pub_C = sum(int(c["values"][case_m]) for c in nat_incl if c["row_status"] == "int")
        masked_n = sum(int(p["masked_n"]) for p in pat if p["masked_n"] != "")
        masked_c = sum(int(p["masked_cases"]) for p in pat if p["masked_cases"] != "")
        if specmod.design(spec) == "areas":           # V25 (v1.5.0, D2): a masked area row is the total of its area, so
            masked_n = masked_c = 0                   # the masked units of a period are the national total less the areas
            for per in periods_spec:                  # that report, over the masked areas of the period together
                if not any(p["period"] == per and p["n_masked"] for p in pat) or nat_tot[per]["row_status"] != "int":
                    continue
                masked_n += int(nat_tot[per]["values"][den_m]) - sum(r["n"] for r in sp if r["period"] == per
                                                                     and r["status"] == "reported")
                masked_c += int(nat_tot[per]["values"][case_m]) - sum(r["cases"] for r in sp if r["period"] == per
                                                                      and r["status"] == "reported")
        nonrep = [p for p in pat if p["classification"] == "area-wide non-reporting"]
        ue = specmod.unreported_expected(spec)                                                   # v1.4.0, R3 (B25)
        if ue is not None:
            got = {(p["area_label"], p["period"]) for p in nonrep} - set(excl)
            ue_ = ue - set(excl)
            ex_rep, un_ex = sorted(ue_ - got), sorted(got - ue_)
            ck.update(unreported_expected_pass=not ex_rep and not un_ex, unreported_expected_n=len(ue_),
                      unreported_expected_reported=ex_rep, unreported_not_expected=un_ex)
            if ex_rep or un_ex:
                aps = specmod.area_period(spec, generic=True)
                fmt = lambda xs: ", ".join(f"{a} {p_}" for a, p_ in xs) or "none"
                stop.append(f"{al}: the {aps[1]} not reported in the source differ from source.unreported_expected: "
                            f"expected as not reported but reported: {fmt(ex_rep)}; not reported but not expected: "
                            f"{fmt(un_ex)}. Question for the user: does the file of missing reporting agree with this "
                            f"export, or has the publisher changed its data since?")
        lo_rows = []                                                                            # B19
        for (alab, per), (i_, x_) in sorted(excl.items(), key=lambda kv: kv[1][0]):
            at = area_tot[(alab, per)]
            ok_ = at["row_status"] == "int"
            lo_rows.append(dict(index=i_, area=code_of[alab], area_label=alab, period=per,
                                n=int(at["values"][den_m]) if ok_ else 0, cases=int(at["values"][case_m]) if ok_ else 0,
                                published=ok_, reason=x_["reason"], source=x_["source"]))
        left_n, left_c = sum(r["n"] for r in lo_rows), sum(r["cases"] for r in lo_rows)
        ck.update(published_national_total=pub_N, published_national_cases=pub_C,
                  area_periods=len(areas) * len(periods_spec),
                  area_periods_nonreported=len(nonrep),
                  area_periods_nonreported_list=[(p["area_label"], p["period"]) for p in nonrep],
                  area_periods_reported=len(areas) * len(periods_spec) - len(nonrep),
                  area_periods_masking=sum(p["classification"] == "masking within the area-period" for p in pat),
                  stratum_periods_masked=sum(p["n_masked"] for p in pat),
                  stratum_periods_unreported=sum(p["n_unreported"] for p in pat),
                  masked_n=masked_n, masked_cases=masked_c,
                  masked_share_pct=100 * masked_n / pub_N if pub_N else None)
        if excl:                                                                                # B19
            ck.update(left_out=lo_rows, left_out_area_periods=len(lo_rows), left_out_n=left_n, left_out_cases=left_c,
                      left_out_share_pct=100 * left_n / pub_N if pub_N else None)
        if og:                                                                                  # B18
            ck.update(outside_grid_declared=True, outside_grid_n=out_n, outside_grid_cases=out_c,
                      outside_grid_area_periods=len(add_out), outside_grid=add_out,
                      outside_grid_share_pct=100 * out_n / pub_N if pub_N else None)
        ck["national_reconciliation_pass"] = (pub_N == N + masked_n + out_n + left_n and
                                              pub_C == C + masked_c + out_c + left_c)                    # B19
        if not ck["national_reconciliation_pass"]:
            msg = (f"{al}: published national total {pub_N} differs from analysed {N} plus masked {masked_n}"
                   + (f" plus outside the stratum grid {out_n}" if og else "")
                   + (f" plus left out {left_n}" if excl else ""))
            more = [b for b in add_bad if int(b["margin_n"]) > b["strata_n"] and 0 <= int(b["margin_cases"]) - b["strata_cases"]
                    <= int(b["margin_n"]) - b["strata_n"]]
            if more and not og:                                                                 # B18: the question
                Up, A = spec["units"]["plural"], spec["area"]["label"]
                aps = specmod.area_period(spec, generic=True)
                where = ", ".join(f"{b['area_label']} {b['period']}" for b in more[:3])
                msg += (f". In {len(more)} {aps[0 if len(more) == 1 else 1]} where every stratum cell is visible, the {A} "
                        f"total exceeds the sum of its strata ({where}"
                        f"{', ...' if len(more) > 3 else ''}), by "
                        f"{sum(int(b['margin_n']) - b['strata_n'] for b in more)} {Up} and "
                        f"{sum(int(b['margin_cases']) - b['strata_cases'] for b in more)} cases in all: {Up} counted in the "
                        f"published totals that belong to no stratum, such as {Up} whose category of a sociodemographic "
                        f"dimension falls outside the published categories. Question for the user: are they? Then declare "
                        f"them for the outcome in outcomes[].outside_grid, with meaning and source in words and with n and "
                        f"cases, the totals that the draft of stage 1 then gives; they are reported and not analysed")
            stop.append(msg)
        if og and "n" in og and "cases" in og and (og["n"], og["cases"]) != (out_n, out_c) and not og_masked:
            stop.append(f"{al}: the units outside the stratum grid number {out_n} {spec['units']['plural']} and {out_c} "
                        f"cases in {len(add_out)} {specmod.area_period(spec, generic=True)[0 if len(add_out) == 1 else 1]}, "
                        f"and the specification declares {og['n']} and {og['cases']} (outcomes[].outside_grid n and cases). "
                        f"Question for the user: has the source or the specification changed? The draft of stage 1 gives "
                        f"the totals of this build")
        # periods per area: periods with at least one reported stratum
        ck["periods_per_area"] = {a["label"]: len({r["period"] for r in sp if r["area_label"] == a["label"]
                                                   and r["status"] == "reported"}) for a in areas}
        ck.update(additivity_checked=add_ok + len(add_bad) + len(add_out), additivity_pass=add_ok, additivity_fail=add_bad)
        if og:
            ck["additivity_outside_grid"] = len(add_out)                                        # B18
        # national series by period
        for per in periods_spec:
            nt = nat_tot[per]
            an = sum(r["n"] for r in sp if r["period"] == per and r["status"] == "reported")
            ac = sum(r["cases"] for r in sp if r["period"] == per and r["status"] == "reported")
            row = dict(outcome=al, period=per, published_n=nt["values"][den_m], published_cases=nt["values"][case_m],
                       analysed_n=an, analysed_cases=ac)
            if og:                                                                              # B18
                row.update(outside_n=sum(r["n"] for r in add_out if r["period"] == per),
                           outside_cases=sum(r["cases"] for r in add_out if r["period"] == per))
            out["series"].append(row)
        # anomaly flags
        out["flags"].extend(anomaly_flags(spec, al, areas, periods_spec, area_tot, nat_tot, den_m))
        ck["anomaly_flags"] = sum(1 for f in out["flags"] if f["outcome"] == al)
        sf, ls = share_flags(spec, al, areas, periods_spec, area_tot, nat_tot, den_m, case_m, excl,   # v1.4.0, Q1
                             [dict(b, areas="all" if b.get("areas", "all") == "all" else specmod.break_areas(spec, b))
                              for b in spec["source"].get("breaks") or []])
        out.setdefault("share_flags", []).extend(sf)
        out.setdefault("level_shifts", []).extend(ls)
        ck.update(anomaly_share_flags=len(sf), level_shifts=len(ls), level_shift_flags=sum(1 for x in ls if x["flagged"]))
        # B21 (Q2): the share of cases by area and period from the published area totals
        ck["share_by_area_period"] = [dict(area_label=a["label"], period=per,
                                           n=int(area_tot[(a["label"], per)]["values"][den_m]),
                                           cases=int(area_tot[(a["label"], per)]["values"][case_m]))
                                      for a in areas for per in periods_spec if area_tot[(a["label"], per)]["row_status"] == "int"]
        checks[al] = ck

    # ---- month-count test (period count test)
    for o in spec["outcomes"]:
        c = checks[o["alias"]]
        if not (c["n_periods_in_analysis"] == len(periods_spec) and c["periods_in_analysis"] == sorted(periods_spec)):
            stop.append(f"{o['alias']}: periods in the analysis {c['periods_in_analysis']} differ from the spec")
    if sorted(src["periods"]) != sorted(periods_spec):
        # periods of the source outside the spec are left out by the spec; reported, not a stop
        checks["periods_left_out"] = sorted(set(src["periods"]) - set(periods_spec))
        missing = sorted(set(periods_spec) - set(src["periods"]))
        if missing:
            stop.append(f"periods of the spec not in the source: {missing}")
    checks["period_count_test"] = dict(source=len(src["periods"]), spec=len(periods_spec),
                                       passed=not any("periods" in s for s in stop))
    checks["workbook"] = dict(title=src["title"], footer=src["footer"], data_rows=src["n_data_rows"], columns=src["n_cols"])
    if "records_excluded" in src:                                                                 # B9
        checks["records_excluded"] = src["records_excluded"]
    brk = []                                                                                      # B20 (Q3)
    if spec["source"].get("breaks"):
        for f in out["flags"]:
            f["at_break"] = False
    for i, b in enumerate(spec["source"].get("breaks") or []):
        ar = specmod.break_areas(spec, b)
        brk.append(dict(index=i, areas="all" if b.get("areas", "all") == "all" else ar, first_period=str(b["first_period"]),
                        event=b["event"], source=b["source"]))
        for f in out["flags"]:
            if f["area_label"] in ar and f["period"] == str(b["first_period"]):
                f["at_break"] = True
    checks["breaks"] = brk

    # ---- published margins (all aggregate rows), for checks and the masking handlings
    for c in cells:
        if is_margin_row(c):
            al = next((o["alias"] for o in spec["outcomes"] if matches(c, o.get("filter"))), None)
            if al is None:
                continue
            o = next(o for o in spec["outcomes"] if o["alias"] == al)
            out["margins"].append(dict(outcome=al, area_label=c["index"][area_var],
                                       area=code_of.get(c["index"][area_var], 0),
                                       **{d["name"]: c["index"][d["variable"]] for d in dims},
                                       period=c["period"], n=c["values"][o["denominator"]],
                                       cases=c["values"][specmod.case_measure(o)]))                       # B30
    out["checks"] = checks
    out["stop"] = stop
    return out


def margins_complete(spec, area, per, at, den_m, case_m, one_way):
    """B4 (v1.4.0, the known defect of v1.2.0 and v1.3.0): an area-period with a masked stratum cell, of an outcome that
    declares units outside the stratum grid, holds none of them where the area total is published, every one-way margin of
    every dimension is published, and the margins of each dimension add up to the area total, in units and in cases:
    every unit then has a published category in every dimension, and so lies in the grid. Its masked units are then
    derived as without the declaration. Returns True or False."""
    if at["row_status"] != "int":
        return False
    T_n, T_c = int(at["values"][den_m]), int(at["values"][case_m])
    for d in spec["sociodemographic"]:
        ms = [one_way.get((area, per, d["variable"], cat["label"])) for cat in d["categories"]]
        if any(m is None or m["row_status"] != "int" for m in ms):
            return False
        if (sum(int(m["values"][den_m]) for m in ms), sum(int(m["values"][case_m]) for m in ms)) != (T_n, T_c):
            return False
    return True


def outside_by_dimension(spec, al, area, per, rs, at, den_m, case_m, un, uc, one_way, stop):
    """B18 (v1.2.0, item 4): the rule of the area total for each published one-way margin of an area-period of an outcome
    that declares units outside the stratum grid (outcomes[].outside_grid), whose stratum cells are all visible. A margin
    (a category of one dimension, the others at their margin label) less the sum of its strata gives the units of that
    category that fall outside the grid in another dimension: from 0 to the units outside the grid of the area-period,
    with no more cases than units. Where every category of a dimension has its margin, the area total less their sum
    gives the units whose category of that dimension is not published, again from 0 to those of the area-period; where
    every dimension has its margins, these together account for every unit outside the grid, since such a unit falls
    outside at least one dimension. A margin that breaks the rule stops the build. Returns, per dimension name, [units,
    cases] whose category of the dimension is not published, or None where its margins are not all published."""
    A = spec["area"]["label"]
    Up = spec["units"]["plural"]
    by_dim, complete = {}, True
    T_n, T_c = int(at["values"][den_m]), int(at["values"][case_m])

    def bad(what, n, c):
        stop.append(f"{al}: {area} {per}: {what} gives {n} {Up} and {c} cases outside the stratum grid, which must lie from "
                    f"0 to the {un} {Up} and {uc} cases outside the grid of the {A} total, with no more cases than {Up}. "
                    f"Question for the user: do the published margins of the source hold units that the declaration "
                    f"outcomes[].outside_grid does not describe?")
    for d in spec["sociodemographic"]:
        sum_n = sum_c = 0
        have = True
        for cat in d["categories"]:
            m = one_way.get((area, per, d["variable"], cat["label"]))
            if m is None or m["row_status"] != "int":
                have = False
                continue
            Mn, Mc = int(m["values"][den_m]), int(m["values"][case_m])
            sn = sum(r["n"] for r in rs if r[d["name"]] == cat["label"])
            sc = sum(r["cases"] for r in rs if r[d["name"]] == cat["label"])
            if not (0 <= Mc - sc <= Mn - sn <= un and Mc - sc <= uc):
                bad(f"the published margin of {d['label']} {cat['label']} less its strata", Mn - sn, Mc - sc)
            sum_n, sum_c = sum_n + Mn, sum_c + Mc
        if have:
            on, oc_ = T_n - sum_n, T_c - sum_c
            if not (0 <= oc_ <= on <= un and oc_ <= uc):
                bad(f"the {A} total less the published margins of {d['label']}", on, oc_)
            by_dim[d["name"]] = [on, oc_]
        else:
            by_dim[d["name"]] = None
            complete = False
    if complete and (un > sum(v[0] for v in by_dim.values()) or uc > sum(v[1] for v in by_dim.values())):
        stop.append(f"{al}: {area} {per}: the published one-way margins account for {sum(v[0] for v in by_dim.values())} "
                    f"of the {un} {Up} outside the stratum grid, and every such unit falls outside at least one "
                    f"sociodemographic dimension. Question for the user: do the published margins of the source hold units "
                    f"that the declaration outcomes[].outside_grid does not describe?")
    return by_dim


def anomaly_flags(spec, al, areas, periods, area_tot, nat_tot, den_m):
    an = spec["settings"]["anomaly"]
    flags = []
    for a in areas:
        vals = {}
        for per in periods:
            at, nt = area_tot[(a["label"], per)], nat_tot[per]
            if at["row_status"] != "int":
                continue
            v = int(at["values"][den_m])
            if an["rule"] == "national_share":
                if nt["row_status"] != "int" or int(nt["values"][den_m]) == 0:
                    continue
                v = v / int(nt["values"][den_m])
            vals[per] = v
        if not vals:
            continue
        med = statistics.median(vals.values())
        for per, v in vals.items():
            ratio = v / med if med else None
            if ratio is not None and (ratio < an["low"] or ratio > an["high"]):
                flags.append(dict(outcome=al, area=a["code"], area_label=a["label"], period=per,
                                  rule=an["rule"], ratio=ratio, direction="low" if ratio < an["low"] else "high"))
    return flags


def share_flags(spec, al, areas, periods, area_tot, nat_tot, den_m, case_m, excl, breaks):
    """Q1 (v1.4.0; limits approved by Johan at STOP A of 2026-12-04; the comparison with the nation decided by Johan
    after the review of STOP B of 2026-12-05): the anomaly rule on the share of cases, beside the rule of the counts.
    As the rule of the counts does, it compares each area-period with the nation in the same period, so that a change
    common to all areas (a seasonal swing) is not flagged. For each included area-period (from the area totals, not
    left out, with the national total of the period): the difference d between the share of cases of the area and the
    national share of the period, against the median of d over the included periods of the area; flagged where d
    departs from that median by more than both z binomial standard errors (at the expected share, the national share
    plus the median of d, and the area-period's n) and min_pp percentage points (settings.anomaly_share). At a known
    break (source.breaks), for each of its areas with periods on both sides: the median of d before and from its first
    period, flagged where the shift exceeds both z standard errors of the difference (at the median shares of the area
    on each side and the pooled n of each side) and min_pp. Reported, never acted on. Returns (flags, shifts)."""
    sh = spec["settings"]["anomaly_share"]
    z, mpp = float(sh["z"]), float(sh["min_pp"]) / 100
    nat = {}
    for per in periods:
        nt = nat_tot.get(per)
        if nt is not None and nt["row_status"] == "int" and int(nt["values"][den_m]) > 0:
            nat[per] = int(nt["values"][case_m]) / int(nt["values"][den_m])
    flags, shifts = [], []
    for a in areas:
        vals = {}
        for per in periods:
            at = area_tot[(a["label"], per)]
            if (a["label"], per) in excl or at["row_status"] != "int" or int(at["values"][den_m]) <= 0 or per not in nat:
                continue
            n_, c_ = int(at["values"][den_m]), int(at["values"][case_m])
            vals[per] = (c_ / n_, n_, c_ / n_ - nat[per])
        if len(vals) < 2:
            continue
        md = statistics.median(d for _, _, d in vals.values())
        for per, (p_, n_, d) in vals.items():
            e_ = min(max(nat[per] + md, 0.0), 1.0)
            se = math.sqrt(e_ * (1 - e_) / n_)
            dev = d - md
            if abs(dev) > max(z * se, mpp):
                flags.append(dict(outcome=al, area=a["code"], area_label=a["label"], period=per, share=p_,
                                  national=nat[per], diff=d, median_diff=md, dev_pp=100 * dev,
                                  direction="low" if dev < 0 else "high"))
        for b in breaks:
            if b["areas"] != "all" and a["label"] not in b["areas"]:
                continue
            first = str(b["first_period"])
            before = [x for per, x in vals.items() if periods.index(per) < periods.index(first)]
            after = [x for per, x in vals.items() if periods.index(per) >= periods.index(first)]
            if not before or not after:
                continue
            db, da = statistics.median(d for _, _, d in before), statistics.median(d for _, _, d in after)
            mb, ma = statistics.median(v for v, _, _ in before), statistics.median(v for v, _, _ in after)
            nb, na = sum(n_ for _, n_, _ in before), sum(n_ for _, n_, _ in after)
            se = math.sqrt(mb * (1 - mb) / nb + ma * (1 - ma) / na)
            shifts.append(dict(outcome=al, area=a["code"], area_label=a["label"], first_period=first,
                               median_diff_before=db, median_diff_after=da, shift_pp=100 * (da - db),
                               flagged=abs(da - db) > max(z * se, mpp)))
    return flags, shifts


# ---------------------------------------------------------------- writing
def write_csv(path, rows, cols=None):
    cols = cols or (list(rows[0].keys()) if rows else [])
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


def weight_columns(spec):
    """The weight sums of the stratum table, for each weight of the spec (B9)."""
    return [f"{w['prefix']}{s}" for w in spec.get("weights") or [] for s in ingest.WEIGHT_SUMS]


def table_columns(spec):
    cols = ["area", "cntry", "strata_sociodem_id", "strata_global_id"]
    if spec["area"].get("group"):
        cols.append(spec["area"]["group"]["name"])
    cols += [d["name"] for d in spec["sociodemographic"]]
    cols += ["outcome", "n", "cases", "area_label", "periods_reported", "periods_masked", "periods_unreported"]
    if spec.get("exclude_area_periods"):                                                          # B19
        cols.append("periods_left_out")
    return cols + weight_columns(spec)


def write_outputs(spec, res, outdir):
    os.makedirs(outdir, exist_ok=True)
    pid = spec["id"]
    files = {}
    for al, rows in res["tables"].items():
        p = os.path.join(outdir, f"{pid}_stratum_table_{al}.csv")
        write_csv(p, rows, table_columns(spec))
        files[f"stratum_table_{al}"] = p
    for name in ("stratum_period", "margins", "pattern", "flags", "series"):
        p = os.path.join(outdir, f"{pid}_{name}.csv")
        rows = res[name]
        if rows:
            write_csv(p, rows)
        else:
            open(p, "w", encoding="utf-8").close()
        files[name] = p
    rep = data_report(spec, res)
    p = os.path.join(outdir, f"{pid}_data_report.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1, default=str)
    files["data_report_json"] = p
    p = os.path.join(outdir, f"{pid}_data_report.md")
    with open(p, "w", encoding="utf-8") as f:
        f.write(data_report_md(spec, rep))
    files["data_report_md"] = p
    return files


def data_report(spec, res):
    return dict(id=spec["id"], source={k: str(v) if not isinstance(v, (list, dict)) else v
                                       for k, v in spec["source"].items()},
                settings=spec["settings"], checks=res["checks"], stop=res["stop"],
                flags=res["flags"], series=res["series"], pattern=res["pattern"],
                share_flags=res.get("share_flags", []), level_shifts=res.get("level_shifts", []),   # v1.4.0, Q1
                complement={o["alias"]: res["tables"].get(o["alias"]) or [] for o in spec["outcomes"]    # B30 (V27)
                            if specmod.case_from(o) == "complement"})


def outside_grid_md(spec, o, c, one):
    """B18 (v1.2.0, item 4): the units outside the stratum grid of an outcome that declares them, by area and period,
    with the units whose category of each dimension is not published, from the one-way margins."""
    A = spec["area"]["label"]
    cap = lambda x: x[:1].upper() + x[1:]
    og = o["outside_grid"]
    dims = spec["sociodemographic"]
    src = str(og["source"]).rstrip()
    L = [f"Units outside the stratum grid (outcomes[].outside_grid), counted in the published totals, in no stratum, and "
         f"not analysed. Meaning: {og['meaning']}{specmod.full_stop(og['meaning'])} Source: {src}{specmod.full_stop(src)} The units whose category of a dimension is not "
         f"published are the {A} total less the published margins of that dimension (not published: the margins are not "
         f"all published).", "",
         f"| {cap(A)} |" + ("" if one else " Period |") + " n | Cases |" + "".join(f" {cap(d['label'])} not published, n |" for d in dims),
         "|---|" + ("" if one else "---|") + "---|---|" + "---|" * len(dims)]
    for r in c["outside_grid"]:
        bd = r.get("by_dim") or {}
        L.append(f"| {r['area_label']} |" + ("" if one else f" {r['period']} |") + f" {r['n']} | {r['cases']} |"
                 + "".join(f" {bd[d['name']][0] if bd.get(d['name']) else 'not published'} |" for d in dims))
    if c["additivity_fail"]:
        L += ["", f"{cap(A)} margins that do not add up for another reason (the strata exceed the {A} total, or more cases "
                  f"than units remain): " + ", ".join(f"{b['area_label']} {b['period']}" for b in c["additivity_fail"]) + "."]
    comp = c.get("outside_grid_masked_complete") or []                                     # v1.4.0, B4
    if comp:
        aps = specmod.area_period(spec, generic=True)
        L += ["", f"{cap(aps[0] if len(comp) == 1 else aps[1])} with masked stratum cells whose one-way margins are all "
                  f"published and add up to the {A} total, so that no unit falls outside the stratum grid there and the "
                  f"masked units are derived as without the declaration: " + ", ".join(comp) + "."]
    return L + [""]


def period_analysis_md(spec, ch):
    """B17 (v1.2.0, item 5): the periods of the analysis beside those of the source, where they differ."""
    per = set(str(p) for p in spec["period"]["periods"])
    pa = [p for p in ch["periods_in_source"] if p in per]
    if not pa or pa == list(ch["periods_in_source"]):
        return ""
    return (f"Periods of the analysis: {len(pa)} ({pa[0]}" + (f" to {pa[-1]}" if len(pa) > 1 else "")
            + "), those of the specification. ")


def fmt_stratum(x, spec=None):
    """The smallest stratum or area of the data report. B32 (v1.6.0, task item 2.2): its size written with the word of
    the unit of the specification ("stratum 7, 1234 individuals"), since n is the count of cases in a PDF table."""
    if not x:
        return "none"
    if spec is None:
        size = f"n = {x['n']}"
    else:
        u = spec.get("units") or {}
        size = f"{x['n']} {u.get('singular', 'individual') if x['n'] == 1 else u.get('plural', 'individuals')}"
    if spec is not None and specmod.design(spec) == "areas":                            # V25: the area is the group
        return f"{x['area_label']}, {size}"
    if spec is not None and specmod.internal_area(spec):                                # V25: no area in design strata
        return f"stratum {x['strata_sociodem_id']}, {size}"
    return f"{x['area_label']}, stratum {x['strata_sociodem_id']}, {size}"


def words_md(spec):
    """B27 (v1.4.0): the words that the reports write, from the specification, in English and, for a Swedish report
    sheet, in Swedish. Returns the lines of the section."""
    sv_on = spec.get("report_language") == "sv"
    sv = lambda node: (node or {}).get("sv") or {} if isinstance(node, dict) else {}
    two = lambda node, a, b: f"{node.get(a, '')}, {node.get(b, '')}" if node.get(a) else ""
    rows = []
    u = spec.get("units") or {}
    rows.append(("The unit of the counts", two(u, "singular", "plural"), two(sv(u), "singular", "plural")))
    rows.append(("Counts of persons (units.person)", "yes" if specmod.unit_is_person(spec) else "no", ""))
    ar = spec["area"]
    if not specmod.internal_area(spec):                                                 # V25: no area in design strata
        rows.append(("The area", two(ar, "label", "plural"), two(sv(ar), "label", "plural")))
    if ar.get("group"):
        rows.append(("The group of areas", ar["group"].get("label", ""), sv(ar["group"]).get("label", "")))
    pe = spec["period"]
    rows.append(("The period", two(pe, "label", "plural"), two(sv(pe), "label", "plural")))
    for o in spec["outcomes"]:
        cw = o.get("case_words") or {}
        rows.append((f"Outcome {o['alias']}", o["label"], sv(o).get("label", "")))
        rows.append((f"Outcome {o['alias']}: its case, singular and plural", two(cw, "singular", "plural"),
                     two(sv(cw), "singular", "plural")))
    for d in spec["sociodemographic"]:
        cats = lambda f: "; ".join(
            f"{f(c).get('display', c.get('label', '')) if f(c) else ''}" + (f" ({f(c)['text']})" if f(c).get("text") else "")
            for c in d["categories"])
        en = cats(lambda c: c)
        sv_ = cats(lambda c: sv(c)) if all(sv(c) for c in d["categories"]) else ""
        rows.append((f"Dimension {d['name']}", d.get("label", d["name"]), sv(d).get("label", "")))
        rows.append((f"Dimension {d['name']}: categories, as in tables (in text)", en, sv_))
    esc = lambda x: str(x).replace("|", "/")
    L = ["## Words of the reports", "",
         "From the specification, which the analysis chat writes from the request and the data"
         + (", in English and in Swedish" if sv_on else "") + ". The review checks them.", ""]
    if sv_on:
        L += ["| Words | English | Swedish |", "|---|---|---|"] + [f"| {a} | {esc(b)} | {esc(c)} |" for a, b, c in rows]
    else:
        L += ["| Words | English |", "|---|---|"] + [f"| {a} | {esc(b)} |" for a, b, _ in rows]
    return L + [""]


def data_report_md(spec, rep):
    A, Ap = spec["area"]["label"], spec["area"]["plural"]
    Up = spec["units"]["plural"]                                                    # B12
    APp = specmod.area_period(spec, generic=True)[1]                                # B12, V8: region-periods
    SPp = specmod.stratum_period(spec, generic=True)[1]                             # B13, V9: strata with one period
    one = specmod.single_period(spec)                                               # B13
    cap = lambda x: x[:1].upper() + x[1:]
    L = [f"# Data report: {spec['id']}", "",
         f"Source: {spec['source']['dataset']}, {spec['source'].get('url', '')}, {specmod.source_verb(spec)} "      # D6
         f"{spec['source']['extract_date']}. "
         f"Licence: {spec['source']['licence']}{specmod.full_stop(spec['source']['licence'])} Profile: "
         f"{spec['source']['profile']}.", "",                                                       # C35 (v1.6.0)
         f"Checks that stop the run: {'none failed' if not rep['stop'] else 'FAILED'}", ""]
    for s in rep["stop"]:
        L.append(f"- {s}")
    ch = rep["checks"]
    built = ch.get("margins_built")                                                     # v1.4.0, B3
    Pub = "Published" if not built else "Built"
    pub_tot = "published total" if not built else "total built from the " + built
    L += ["## Source file", "",
          "".join(f"{w_}: {ch['workbook'][k_]}{specmod.full_stop(ch['workbook'][k_])} "                   # B32, C35
                  for w_, k_ in (("Title", "title"), ("Footer", "footer")) if str(ch['workbook'].get(k_) or "").strip()) +
          f"{ch['workbook']['data_rows']} data {'row' if ch['workbook']['data_rows'] == 1 else 'rows'}, "             # B14
          f"{ch['workbook']['columns']} {'column' if ch['workbook']['columns'] == 1 else 'columns'}.", "",
          "Cells by status over the whole file: " + ", ".join(f"{k}: {v}" for k, v in ch["symbols_all_cells"].items()) + ".", "",
          ("Records left out by the microdata reader: " + (", ".join(f"{k}: {v}" for k, v in ch["records_excluded"].items()) or "none")
           + ".\n\n" if "records_excluded" in ch else "") +
          f"Periods in the source: {len(ch['periods_in_source'])} ({ch['periods_in_source'][0]} to {ch['periods_in_source'][-1]}). "
          + period_analysis_md(spec, ch) +                                                            # B17
          f"Period count test: {'passed' if ch['period_count_test']['passed'] else 'FAILED'}.", ""]
    if built:                                                                                           # v1.4.0, B3
        L += [("The totals and margins are built by the hub as sums of the strata (margins.generate of the profile)"
               if built == "strata" else "The totals and margins are built by the reader from the records")
              + ", not published by the source. The reconciliation of the analysed units with them therefore tests "
                "nothing, and is reported as not tested.", ""]
    APs = specmod.area_period(spec, generic=True)[0]
    dz = specmod.design(spec)                                                                           # V25 (v1.5.0)
    if dz == "strata":                                                   # the single area is the nation: periods
        APs, APp = ("period", "periods")
    L += words_md(spec)                                                                                 # v1.4.0, B27
    if ch.get("pdf_table"):                                                                             # v1.5.0, B28
        L += published_table_md(ch["pdf_table"])
    if ch.get("documents"):                                                                             # v1.4.0, R3
        L += ["## Files that describe the data", "",
              "From the specification (source.documents), read in stage 1.", "",
              "| File | Description | Licence | SHA-256 | In the package |", "|---|---|---|---|---|"]
        L += [f"| {x['name']} | {x['description']} | {x['licence']} | {x['sha256']} | "
              f"{'yes' if x['redistribute'] else 'no, referenced' + (' (' + x['url'] + ')' if x['url'] else '')} |"
              for x in ch["documents"]]
        L.append("")
    if ch.get("breaks"):                                                                                # B20 (Q3)
        L += ["## Known breaks in the reporting", "", "From the specification (source.breaks). Reported, never acted on; an "
              "anomaly flag at the first period of a break in its area is marked in the table of the flags.", ""]
        for b in ch["breaks"]:
            ar = f"every {A}" if b["areas"] == "all" else ", ".join(b["areas"])
            ar = "" if dz == "strata" else f", {ar}"                                                    # V25
            src_ = str(b["source"]).rstrip()
            L.append(f"- From {b['first_period']}{ar}: {b['event'].strip()}{specmod.full_stop(b['event'])} Source: {src_}{specmod.full_stop(src_)}")
        L.append("")
    for o in spec["outcomes"]:
        c = ch[o["alias"]]
        og = c.get("outside_grid_declared")                                             # B18
        lo = bool(c.get("left_out"))                                                    # B19
        start = len(L)
        cpl = specmod.case_from(o) == "complement"                                     # B30 (V27)
        L += [f"## Outcome {o['alias']}: {o['label']}", "",
              (f"Case: {o['case']}. " if not cpl else
               f"Case: {o['denominator']} minus {o['case']}, the complement of the published indicator "
               f"(case_from complement): the published count is {o['case']}, and the hub forms the analysed case, the "
               f"unfavourable one, as the denominator minus it, row by row. ")
              + f"Denominator: {o['denominator']}. Direction: {o['direction'].strip()}", "",
              "| Item | Value |", "|---|---|",
              f"| {cap(Up)} (denominator), analysed | {c['N']} |",
              f"| Cases, analysed | {c['cases']} |",
              f"| Share of cases, % | {c['share_pct']} |",
              ({"areas": f"| {cap(Ap)} occupied (n > 0) | {c['K_n_gt_0']} of {c['K_grid']} |",                 # V25
                "strata": f"| Strata occupied (n > 0) of the stratum grid | {c['K_n_gt_0']} of {c['K_grid']} |"}.get(dz)
               or f"| Strata occupied (n > 0) of the {A} by stratum grid | {c['K_n_gt_0']} of {c['K_grid']} |"),
              f"| {Pub} national total, included periods | {c['published_national_total']} |",
              f"| Masked {Up}, derived from the {'national' if dz != 'two_level' else A} "
              f"{'total' if dz == 'areas' else 'margins'} | {c['masked_n']} ({c['masked_share_pct']:.2f}% of the {pub_tot}) |",
              (f"| {cap(Up)} outside the stratum grid, not analysed (declared) | {c['outside_grid_n']} "                 # B18
               f"({c['outside_grid_share_pct']:.2f}% of the {pub_tot}), {c['outside_grid_cases']} "               # v1.4.0, B3
               f"{'case' if c['outside_grid_cases'] == 1 else 'cases'}, in "
               f"{c['outside_grid_area_periods']} {APs if c['outside_grid_area_periods'] == 1 else APp} |\n" if og else "")
              + (f"| Published total = analysed + masked{' + outside the stratum grid' if og else ''}{' + left out' if lo else ''} | "
                 f"{'yes' if c['national_reconciliation_pass'] else 'NO'} |" if not built else
                 f"| Total = analysed + masked{' + outside the stratum grid' if og else ''}{' + left out' if lo else ''} | "
                 f"not tested: the total is built from the {built} |"),
              (f"| {cap(Up)} left out on the user's decision (exclude_area_periods) | {c['left_out_n']} "      # B19
               f"({c['left_out_share_pct']:.2f}% of the {pub_tot}), {c['left_out_cases']} "
               f"{'case' if c['left_out_cases'] == 1 else 'cases'}, in {c['left_out_area_periods']} "
               f"{APs if c['left_out_area_periods'] == 1 else APp} |" if lo else None),
              f"| Checksums of the spec | {('passed' if c.get('checksum_pass') else 'FAILED') if 'checksum_pass' in c else 'none given'} |",
              (None if (dz == "strata" and one) else                                                       # V25
               f"| Masked {Ap} | {c['area_periods_masking']} |" if (dz == "areas" and one) else
               f"| {cap(APp)} | {c['area_periods']}, of which {c['area_periods_nonreported']} not reported and "
               f"{c['area_periods_masking']} {'masked' if dz == 'areas' else 'with masked cells'} |" if dz != "two_level" else
               f"| {cap(APp)} with masked cells | {c['area_periods_masking']} |" if one else                  # B13
               f"| {cap(APp)} | {c['area_periods']}, of which {c['area_periods_nonreported']} not reported by the {A} and {c['area_periods_masking']} with masked cells |"),
              (None if dz == "areas" else
               f"| {cap(SPp)} masked / not reported | {c['stratum_periods_masked']} / {c['stratum_periods_unreported']} |"),
              (None if dz == "areas" else                              # V25: in design areas each row is its own margin
               (f"| National margin additive where every cell is visible | "
                f"{'not checked: a cell is masked or not reported' if not c['additivity_checked'] else 'yes' if c['additivity_pass'] else 'no'} |"
                if (dz == "strata" and one and not og) else
                f"| {'National margin' if dz == 'strata' else cap(A) + ' margins'} additive where every cell is visible | "
                f"{c['additivity_pass']} of {c['additivity_checked']} "
                f"{(APs if dz == 'strata' else specmod.area_period(spec, generic=True)[0]) if c['additivity_checked'] == 1 else APp}"   # B14
                + (f"; {c['additivity_outside_grid']} with {Up} outside the stratum grid, {len(c['additivity_fail'])} "     # B18
                   f"not adding up for another reason" if og else "") + " |") if not built else
               f"| {'National margin' if dz == 'strata' else cap(A) + ' margins'} additive where every cell is visible | "
               f"not tested: the margins are built from the {built} |"),
              f"| Empty {Ap if dz == 'areas' else 'strata'} after masking | {len(c['empty_strata'])} |",
              f"| {cap(Ap) if dz == 'areas' else 'Strata'} below minn ({spec['settings']['minn']}) | {len(c['strata_below_minn'])} |",
              f"| Smallest {A if dz == 'areas' else 'stratum'} | {fmt_stratum(c['smallest_stratum'], spec)} |"]
        L += ([] if one or dz == "strata" else [f"| Anomaly flags | {c['anomaly_flags']} |"])         # B13; V25
        if "unreported_expected_pass" in c:                                                             # v1.4.0, R3
            L += [f"| {cap(APp)} not reported, against source.unreported_expected ({c['unreported_expected_n']} "
                  f"expected) | {'equal' if c['unreported_expected_pass'] else 'DIFFERENT'} |"]
        L += [""]
        if c["area_periods_nonreported_list"] and not one:
            L += [f"{cap(APp)} not reported: " + ", ".join(p if dz == "strata" else f"{a} {p}"
                                                           for a, p in c["area_periods_nonreported_list"]) + ".", ""]
        if c["empty_strata"]:
            L += [f"Empty {Ap if dz == 'areas' else 'strata'}: " + ", ".join(
                e["area_label"] if dz == "areas" else f"stratum {e['strata_sociodem_id']}" if dz == "strata" else
                f"{e['area_label']} stratum {e['strata_sociodem_id']}" for e in c["empty_strata"]) + ".", ""]
        L[start:] = [x for x in L[start:] if x is not None]                                           # B19
        if og:                                                                                          # B18
            L += outside_grid_md(spec, o, c, one)
        if ch.get("left_out_areas"):                                                                    # v1.4.0, B6
            L += [f"{cap(spec['area']['plural']) if len(ch['left_out_areas']) > 1 else cap(A)} left out as a whole on the "
                  f"user's decision, every period: {', '.join(ch['left_out_areas'])}. "
                  f"{'They are' if len(ch['left_out_areas']) > 1 else 'It is'} not in the stratum tables, and the engine "
                  f"analyses the other {spec['area']['plural']}.", ""]
        if lo:                                                                                          # B19
            L += [f"{cap(APp)} left out on the user's decision (exclude_area_periods): not analysed, and counted as left "
                  f"out in the reconciliation with the {pub_tot}"                                       # v1.4.0, B3
                  + ("" if not built else ", which tests nothing, since the total is built")
                  + f". The analysis treats them as {APp} not reported.", "",
                  f"| {cap(A)} |" + ("" if one else " Period |")
                  + (f" {Pub} {Up} | {Pub} cases |" if not built else f" {cap(Up)} (built) | Cases (built) |")
                  + " Reason | Source |",
                  "|---|" + ("" if one else "---|") + "---|---|---|---|"]
            L += [f"| {r['area_label']} |" + ("" if one else f" {r['period']} |")
                  + f" {r['n'] if r['published'] else 'not published'} | {r['cases'] if r['published'] else 'not published'} "
                  f"| {r['reason']} | {r['source']} |" for r in c["left_out"]]
            L.append("")
        fl = [f for f in rep["flags"] if f["outcome"] == o["alias"]]
        an = spec["settings"]["anomaly"]
        brk = ch.get("breaks") or []
        L += [] if one or dz == "strata" else [f"Anomaly flags (rule {an['rule']}: the {A}'s share of the national total of the period, against its median share; "
              f"flagged below {an['low']} or above {an['high']} times the median). Reported, not acted on.", ""]
        if fl and not one and dz != "strata":
            L += [f"| {cap(A)} | Period | Ratio to median |" + (" At the first period of a known break |" if brk else ""),
                  "|---|---|---|" + ("---|" if brk else "")]
            L += [f"| {f['area_label']} | {f['period']} | {f['ratio']:.2f} |" + (f" {'yes' if f.get('at_break') else ''} |" if brk else "")
                  for f in fl]
            L.append("")
        if not one and dz != "strata":                                                    # v1.4.0, Q1; V25: no area
            sa = spec["settings"]["anomaly_share"]
            sfl = [f for f in rep.get("share_flags") or [] if f["outcome"] == o["alias"]]
            tot = 'published ' + A + ' totals' if not built else A + ' totals built from the ' + built
            L += [f"Anomaly flags of the share of cases (the difference between the share of cases of the {APs}, from the "
                  f"{tot}, and the national share of the same period, against the median of that difference over the "
                  f"included periods of the {A}; flagged where it departs from that median by more than both "
                  f"{sa['z']} binomial standard errors and {sa['min_pp']} percentage points, settings.anomaly_share; a "
                  f"change common to every {A} is not flagged): {len(sfl)}. Reported, not acted on.", ""]
            if sfl:
                L += [f"| {cap(A)} | Period | Share, % | National share, % | Difference from the nation, percentage "
                      f"points | Median difference, percentage points | Departure, percentage points |",
                      "|---|---|---|---|---|---|---|"]
                L += [f"| {f['area_label']} | {f['period']} | {100 * f['share']:.1f} | {100 * f['national']:.1f} | "
                      f"{100 * f['diff']:+.1f} | {100 * f['median_diff']:+.1f} | {f['dev_pp']:+.1f} |" for f in sfl]
                L.append("")
            lsh = [x for x in rep.get("level_shifts") or [] if x["outcome"] == o["alias"]]
            if lsh:
                L += [f"Level shifts at the known breaks (the median difference between the share of cases of the {A} "
                      f"and the national share, before and from the first period of the break; flagged by the same "
                      f"limits, with the standard error of the difference). Reported, not acted on.", "",
                      f"| {cap(A)} | Break from | Median difference before, percentage points | Median difference from, "
                      f"percentage points | Shift, percentage points | Flagged |",
                      "|---|---|---|---|---|---|"]
                L += [f"| {x['area_label']} | {x['first_period']} | {100 * x['median_diff_before']:+.1f} | "
                      f"{100 * x['median_diff_after']:+.1f} | {x['shift_pp']:+.1f} | {'yes' if x['flagged'] else 'no'} |"
                      for x in lsh]
                L.append("")
        sh = c.get("share_by_area_period") or []                                                       # B21 (Q2)
        if sh and dz != "strata":                                                        # V25: the national series
            pers = [str(p) for p in spec["period"]["periods"]]
            by = {(r["area_label"], r["period"]): r for r in sh}
            L += [f"Share of cases by {A} and period, from the {'published ' + A + ' totals' if not built else A + ' totals built from the ' + built} (%), for inspection. Not reported: --."
                  + (" Left out on the user's decision: marked *." if lo else ""), "",
                  f"| {cap(A)} | " + " | ".join(pers) + " |", "|---|" + "---|" * len(pers)]
            los = {(r["area_label"], r["period"]) for r in c.get("left_out") or []}
            for a in specmod.area_codes(spec):
                cells = []
                for p_ in pers:
                    r = by.get((a["label"], p_))
                    x = "--" if r is None else (f"{100 * r['cases'] / r['n']:.1f}" if r["n"] else "0 n")
                    cells.append(x + ("*" if (a["label"], p_) in los else ""))
                L.append(f"| {a['label']} | " + " | ".join(cells) + " |")
            L.append("")
        if cpl:                                                                                         # B30
            L += complement_md(spec, o, rep)
        cases_h = f"Complement of the {Pub.lower()} count" if cpl else f"{Pub} cases"                  # B32 (v1.6.0)
        L += ["National series by period", "", f"| Period | {Pub} n | {cases_h} | Analysed n | Analysed cases |"
              + (" Outside the stratum grid n | Outside the stratum grid cases |" if og else ""),
              "|---|---|---|---|---|" + ("---|---|" if og else "")]
        L += [f"| {s['period']} | {s['published_n']} | {s['published_cases']} | {s['analysed_n']} | {s['analysed_cases']} |"
              + (f" {s['outside_n']} | {s['outside_cases']} |" if og else "")
              for s in rep["series"] if s["outcome"] == o["alias"]]
        L.append("")
    return "\n".join(L) + "\n"


def complement_md(spec, o, rep):
    """B30 (V27): the rows of the stratum table of an outcome with case_from complement, with the published count, the
    denominator and the analysed case, the denominator minus the published count."""
    dz = specmod.design(spec)
    dims = spec["sociodemographic"]
    lab = {d["name"]: {str(c.get("code", j + 1)): str(c.get("display", c["label"])) for j, c in enumerate(d["categories"])}
           for d in dims}
    head = ([] if dz == "strata" else [spec["area"]["label"][:1].upper() + spec["area"]["label"][1:]]) + \
        [d["label"][:1].upper() + d["label"][1:] for d in dims]
    L = [f"The analysed case of {o['alias']} is the complement of the published indicator: {o['denominator']} minus "
         f"{o['case']}, row by row, from the numbers read (case_from complement). The rows of the stratum table:", "",
         "| " + " | ".join(head + [f"Published count ({o['case']})", f"Denominator ({o['denominator']})",
                                  "Analysed case"]) + " |",
         "|" + "---|" * (len(head) + 3)]
    for t in (rep.get("complement") or {}).get(o["alias"]) or []:
        cells = ([] if dz == "strata" else [t["area_label"]]) + [lab[d["name"]][str(t[d["name"]])] for d in dims]
        L.append("| " + " | ".join(cells + [str(t["n"] - t["cases"]), str(t["n"]), str(t["cases"])]) + " |")
    return L + [""]


def load_and_build(spec_path):
    """The spec, the source as read with its profile, and the build, in memory (also used by
    hub/sensitivity.py, which needs the stratum-period rows, the margins and every measure)."""
    spec = specmod.load(spec_path)
    base = os.path.dirname(os.path.abspath(spec_path))
    profile = load_profile(spec["source"]["profile"], base)
    f0 = spec["source"]["files"][0]["path"]
    src_path = f0 if os.path.isabs(f0) else os.path.join(base, f0)
    src = ingest.read_source(src_path, profile, spec)
    return spec, src, build(spec, profile, src)


def published_table_md(pt):
    """B28 (v1.5.0, task item d): the extracted table beside the image of its page, for the requester."""
    rec = pt["record"]
    esc = lambda x: html.escape(str(x))

    def check_txt(e):                     # v1.6.0, task item 1.4 (D22): the rounding of a row at a tie
        rnd = e.get("share_roundings")
        if not e["share_check"]:
            return "FAILED"
        return "passed" if rnd is None or len(rnd) == 3 else f"passed, at a tie ({', '.join(rnd)})"
    strata = rec.get("grouping") == "strata"
    head = ("<tr><th>Line</th>" + ("<th>Stratum</th>" if strata else "<th>Label</th>")
            + "<th>n</th><th>N</th><th>P printed</th><th>100·n/N</th><th>Check</th></tr>")
    body = []
    for e in rec["rows"]:
        lab = " / ".join(e["categories"].values()) if strata else e["printed"]["label"]
        nd = len(e["printed"]["P"].split(".")[1]) if "." in e["printed"]["P"] else 0
        body.append(f"<tr><td>{e['line']}</td><td>{esc(lab)}</td><td>{esc(e['printed']['n'])}</td>"
                    f"<td>{esc(e['printed']['N'])}</td><td>{esc(e['printed']['P'])}</td>"
                    f"<td>{e['share']:.{nd}f}</td><td>{check_txt(e)}</td></tr>")
    t = rec["total"]
    body.append(f"<tr><td>{t.get('line', '')}</td><td>{esc(t['label'])} (total)</td><td>{esc(t['printed'].get('n', t['n']))}"
                f"</td><td>{esc(t['printed'].get('N', t['N']))}</td><td>{esc(t['printed'].get('P', ''))}</td><td></td>"
                f"<td>{'passed' if pt['total_pass'] else 'FAILED'}</td></tr>")
    table = "<table>" + head + "".join(body) + "</table>"
    img = f'<img src="{esc(pt["image"])}" alt="Page {pt["page"]} of {esc(pt["pdf"])}" width="460">' if pt["image"] else ""
    c = rec["checks"]
    L = ["## Published table", "",
         f"The data file was read from Table {pt['table']} on page {pt['page']} of {pt['pdf']} (doi:{pt['doi']}, SHA-256 "
         f"{pt['pdf_sha256']}) by `python -m hub.pdf_table` with poppler {rec.get('poppler')}, and read again from the PDF "
         f"in this run with the same bytes. Nothing was corrected by hand. {pt['rows']} rows. Every share n/N reproduces "
         f"its printed percentage at the printed precision: {'passed' if pt['shares_pass'] else 'FAILED'}. The rows sum to "
         f"the printed total, n and N: {'passed' if pt['total_pass'] else 'FAILED'}"
         + (f". The strata form the full grid, each combination once: {'passed' if c.get('grid') else 'FAILED'}"
            if "grid" in c else "")
         + f". Invisible characters replaced before reading: {len(rec.get('characters_replaced') or [])}. The printed "
           f"intervals are not read.", "",
         "The extracted table beside the page it was read from:", "",
         f"<table><tr><td valign=\"top\">{img}</td><td valign=\"top\">{table}</td></tr></table>", ""]
    return L


def documents(spec, base):
    """V19 (v1.4.0, R3): the files that describe the data, with their SHA-256 and whether their licence allows the
    package to hold them (run_analysis.redistributable(), the rule of the data files)."""
    out = []
    for d in (spec.get("source") or {}).get("documents") or []:
        p = d["path"] if os.path.isabs(d["path"]) else os.path.join(base, d["path"])
        s = str(d["licence"]).upper().replace("-", " ")
        redist = (s.startswith("CC0") or s.startswith("MIT")
                  or (s.startswith("CC BY") and not any(x in s.split() for x in ("NC", "ND", "SA"))))
        out.append(dict(path=d["path"], name=os.path.basename(p), description=str(d["description"]).strip(),
                        licence=str(d["licence"]), url=d.get("url", ""), sha256=specmod.sha256_file(p),
                        redistribute=redist))
    return out


def published_table(spec, base, outdir):
    """B28 (v1.5.0, task item d; V26): the table read again from its PDF gives the bytes of the data file (stops
    otherwise), and the record of the extraction for the data report, with the image of the page copied as
    <ID>_published_table.png. Returns (checks, stops)."""
    t = (spec.get("source") or {}).get("pdf_table")
    if not t:
        return None, []
    from hub import pdf_table
    path = lambda x: x if os.path.isabs(x) else os.path.join(base, x)
    f0 = spec["source"]["files"][0]["path"]
    work = os.path.join(outdir, f"{spec['id']}_published_table_reread")
    stops = pdf_table.reread(path(t["pdf"]), pdf_table.resolve_profile(t["profile"], base), path(f0), path(t["record"]),
                             work)                                         # v1.6.0, 4.4: a name or a path (D11)
    with open(path(t["record"]), encoding="utf-8") as f:
        rec = json.load(f)
    img = os.path.join(work, "reread_page.png")
    out_img = os.path.join(outdir, f"{spec['id']}_published_table.png")
    if os.path.exists(img):
        shutil.copy2(img, out_img)
    shutil.rmtree(work, ignore_errors=True)
    return dict(doi=t["doi"], page=t["page"], table=t["table"], pdf=os.path.basename(t["pdf"]), pdf_sha256=t["sha256"],
                record=rec, image=os.path.basename(out_img) if os.path.exists(out_img) else None,
                rows=len(rec["rows"]), shares_pass=bool(rec["checks"].get("shares")),
                total_pass=bool(rec["checks"].get("sum_n") and rec["checks"].get("sum_N")
                                and rec["checks"].get("total_P", True))), stops


def run(spec_path, outdir):
    os.makedirs(outdir, exist_ok=True)
    spec, _, res = load_and_build(spec_path)
    base = os.path.dirname(os.path.abspath(spec_path))
    res["checks"]["documents"] = documents(spec, base)                                          # v1.4.0, R3
    pt, stops = published_table(spec, base, outdir)                                             # v1.5.0, B28
    if pt:
        res["checks"]["pdf_table"] = pt
        res["stop"] += stops
    files = write_outputs(spec, res, outdir)
    if pt and pt["image"]:
        files["published_table_png"] = os.path.join(outdir, pt["image"])
    return spec, res, files


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    spec, res, files = run(a.spec, a.out)
    for k, v in files.items():
        print(f"{k}: {v}")
    if res["stop"]:
        print("STOP: " + "; ".join(res["stop"]), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
