"""
hub/build_results.py: locks the results of an analysis. Reads the outputs of every module and writes one results
file, the only source of numbers for the reports:
  <ID>_results_locked.json   every scalar with its interval, unit and source, the arrays, and the provenance;
  <ID>_results_long.csv      the scalars in long form (key, value, lo, hi, unit, source);
  <ID>_results_overview.xlsx the scalars and the main arrays, for reading.
Every key must match an entry of the key catalogue (hub/catalogue.py), or the run stops.

Starts from results/build_results_VT.py (VT package v1.9.1).

Adaptations (each change from the VT program):
  R1. Inputs are the outputs of the hub in the output folder (data report, engine estimates, derived quantities,
      sensitivity analyses, R comparison, stratum tables and stratum-period file), in place of the SI folders of
      the VT package. The run stops if the spec is not locked or was changed after locking.
  R2. Keys: the outcome alias for the phase prefix, and the names of the key catalogue (area for region and
      country, period for month, cases for over90, small and large for lt30 and ge30 of the derived quantities;
      tests/golden/vt/key_map.md). Every key is checked against the catalogue.
  R3. SI-7: the build keys come from the data report; the counts of cells by status are mapped to count,
      masked and unreported with the codes of the profile; the extract date comes from the spec (VT: the last
      word of the workbook footer). The patient-chosen keys (pc_*, chosen_*) are removed. Added: strata below
      minn, the smallest stratum, the additivity of the margins and the anomaly flags of the data report.
  R4. Table 1: the share of individuals in every category of every sociodemographic dimension of the spec
      (t1.pct.<dim>.<k>), in place of pct_women and pct_age<k>; the patient-chosen share is removed; the colour
      group of the spec (area.group) in place of norra.
  R5. Table A: the {A}-period counts from <ID>_stratum_period.csv (VT: VT_stratum_month.csv).
  R6. SI-3: the versions of hub/sensitivity.py. For each version, the change of every measure but prevalence
      (VT: the nine measures of VT SI-3) and, new, the full-precision estimate of every measure (est), with its
      interval for a weighted version. The largest change, overall and per version, is taken over the measures
      of ESS Table 6 (all but prevalence and the uncorrected VPC*); in VT only for the patient-chosen version.
  R7. The monthly series of SI-8a becomes the national series by period of the data report (series.*); the
      league table of the published indicator (SI-8a) is removed (step 1 mapping).
  R8. SI-5 and SI-4b (bootstrap comparison, random effects) at level publication only, from the outputs of
      hub/bootstrap_compare.py and hub/re_compare.R; the measure of a bootstrap row is found by its engine key (VT:
      by its label); the area contexts are named area (VT: region). At level standard they are absent.
  R9. Provenance (meta): analysis ID and level, SHA-256 of the spec, the data files and the stratum tables, the
      toolkit (version, commit), the engine (version, commit, SHA-256 of its Python and R files), the settings and
      the versions of Python, numpy and R. The arrays use generic names and fields (areas, area_name, group).
  R10. The Excel overview is new.
  R13. A derived quantity that does not exist for the data (the largest rise by standardisation where no area is
      raised) is stored as null, not refused.
  R12. An example area of the spec that has no individuals in the stratum of Figure 2 or Table 3 stops the run with
      a message (the example areas are a decision of the spec); VT's examples always held both strata.
  R14. P7 (Johan, 2026-11-21): the derived quantities apply the minn rule of the engine (hub/derived.py D10). Their
      K_std must equal the engine's, and an example area whose stratum of Figure 2 or Table 3 holds fewer than minn
      individuals stops the run as in R12, since the figure and the table show the size-standardised decomposition of
      that stratum, which does not exist below minn.
  R15. The benchmark of an outcome (spec outcomes[].benchmark, optional; Johan, 2026-11-21): its value (and the value
      stated for the published direction, where given) and its source are stored, and compared by rule with the
      overall share, the crude shares and the EARs of the areas and the shares of the A-SD strata. It is met at or
      below the benchmark, since a higher share is worse (V2). Keys <o>.bm.*.
  R11. For the full report (hub/report_full.py), new: the area and stratum of the smallest stratum
      (build.smallest_area, build.smallest_sd) and the anomaly flags of the data report as an array (flags.<o>:
      area, area_name, period, ratio, direction), so that the report names them through keys.
  R16. v1.1.0, item 5: the provenance records the source profile (meta.profile: the name or path of the spec, its file
      name and its SHA-256, as locked with the spec), a field of meta and not a key; no key or value changes.
  R17. v1.2.0, item 5: the periods of the analysis, periods.analysis_n, periods.analysis_first and periods.analysis_last,
      in the order of the source file, beside periods.n, periods.first and periods.last of the source file, so that a
      report that describes the analysis names its periods and not those of the source.
  R18. v1.2.0, item 4: for an outcome that declares units outside the stratum grid (spec outcomes[].outside_grid), their
      units, cases, share of the published national total, number of area-periods and list, and the area-periods whose
      margin counts them (<o>.build.outside_grid_*, <o>.build.additivity_outside_grid), from the data report; absent
      for an outcome without the declaration.
  R19. v1.3.0, Q2 (task of 2026-11-24): Table A holds, beside the individuals of each area-period, their cases and share
      (tableA.<o>: periods.<period>.cases and .share, total_cases and total_share), from the stratum-period file, so that
      a statement on an area-period is written from a key.
  R20. v1.3.0, Q4 and A8: the area-periods left out on the user's decision (spec exclude_area_periods): their units,
      cases, share of the published national total, number and list (<o>.build.left_out_*), the array left_out (area,
      area_name, period, index of the entry of the spec), and in Table A periods.<period>.left_out; absent without them.
      v1.4.0 (B6): an area left out as a whole is listed once in <o>.build.left_out_list ("every <period> of <area>"), and
      <o>.build.left_out_areas counts such areas.
      Q3: the array breaks (index of the entry of the spec, period, areas: all or the area labels). S1 and S2: the
      provenance records the status (meta.status) and the delivery that a rerun replaces (meta.rerun_of), fields of
      meta, not keys.
  R21. v1.5.0 (task item c; D3 of the plan): the keys of each design. A design with one grouping writes the measures of
      the cells, which are the groups, and no key of Questions 2 and 4 or of the level held at one value (hub/catalogue.py
      NOT_IN, the column Designs of KEYS.md): no VPC, coAUC or component of the area alone or of the other level, no CCI,
      G or CMI, no EAR, ARD or deviation from the area, no key of the area in the random-effects comparison or the
      cluster bootstrap, and in Table SI-3 the measures of D4 only. check_keys() refuses a key outside the design, as it
      refuses a key outside the catalogue. The array areas is empty in design strata and the array sd in design areas
      (the single area and the single stratum are not groups); Table A and its total are by area, so absent in strata.
Unchanged: put() and its refusal of a duplicate key; the bands of ESS Table 5; the scales (percent for shares,
the decomposition as printed); the assertions of the engine against SI-2b and SI-2c; the rules of the
quantities computed here from other scalars (bands, AUC_added_by_SD, AUC_s_minus_AUC, AUC_area_s_minus_EAR,
decomp_sum, VPC_ASD_share_area, d.crude_ratio, d.flag_share_cases, the build shares, Table 1, Table A, the
examples of Figure 2 and Table 3).

Run: python -m hub.build_results --spec <spec.yaml> --out <folder>
"""
import argparse
import collections
import csv
import datetime
import json
import os
import re
import sys

import numpy as np

from hub import build_strata, catalogue, keys as keysmod, profile as profmod, spec as specmod

HUB_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "https://github.com/Lund-University-Social-Epidemiology/smaihda-hub"

# ESS Table 5 (S-MAIHDA Table 1): the categorisation of Merlo, Wagner and Leckie (2019)
AUC_BANDS = [(50, 55, "absent"), (55, 61, "very small"), (61, 66, "small"), (66, 72, "moderate"), (72, 77, "large"), (77, 100.0001, "very large")]
VPC_BANDS = [(0, 1, "absent"), (1, 5, "very small"), (5, 10, "small"), (10, 20, "moderate"), (20, 30, "large"), (30, 100.0001, "very large")]
LAB = ["VPC_A", "VPC_SD", "VPC_ASD", "GCCI", "VPC_A_s", "VPC_A_c", "VPC_SD_s", "VPC_SD_c", "VPC_ASD_s", "VPC_ASD_c",
       "GCCI_s", "GCCI_c", "AUC", "AUC_area", "AUC_s", "AUC_area_s", "CCI", "G", "CMI"]
COUNTS = ["N", "cases", "K_all", "K_std", "N_excl", "median_n", "min_n", "n_lt10", "n_lt30", "cells_p0", "step4_sig", "grid"]
# derived quantities: VT name -> catalogue name (R2); the others keep their names
DNAME = {"n_regions": "n_areas", "crude_min_region": "crude_min_area", "crude_max_region": "crude_max_area",
         "n_lt30": "n_small", "K_ge30": "K_large", "cell_ge30_min": "cell_large_min", "cell_ge30_min_region": "cell_large_min_area",
         "cell_ge30_min_sd": "cell_large_min_sd", "cell_ge30_max": "cell_large_max", "cell_ge30_max_region": "cell_large_max_area",
         "cell_ge30_max_sd": "cell_large_max_sd", "cell_min_region": "cell_min_area", "raised_max_region": "raised_max_area",
         "lowered_max_region": "lowered_max_area", "ear_min_region": "ear_min_area", "ear_max_region": "ear_max_area",
         "Delta_topsd_min_region": "Delta_topsd_min_area", "Delta_topsd_max_region": "Delta_topsd_max_area",
         "n_regions_ear_below_mindelta": "n_areas_ear_below_mindelta", "gamma_rowmean_absmax_region": "gamma_rowmean_absmax_area",
         "dev_std_wilson_ge30": "dev_std_wilson_large", "dev_crude_wilson_ge30": "dev_crude_wilson_large",
         "crude_chain_country": "crude_chain_area"}
# derived quantities stored in percent (x 100), by their VT names (build_results_VT.py, PCT_KEYS)
PCT_KEYS = {"prevalence", "pstar", "pstar_mean_of_ears", "crude_min", "crude_max", "sd_pooled_min", "sd_pooled_max", "cell_ge30_min",
            "cell_ge30_max", "cell_min", "cell_min_lo", "cell_min_hi", "raised_max", "lowered_max", "mean_gap", "ear_min", "ear_max",
            "ard_min", "ard_max", "delta_min", "delta_max", "Delta_topsd_min", "Delta_topsd_max", "gamma_min", "gamma_max",
            "floor_share_Vcmi", "gamma_rowmean_absmax", "gamma_colmean_absmax", "gamma_msq_top", "crude_chain_country",
            "crude_chain_common", "crude_chain_mod", "crude_chain_sum", "std_unc_cci", "std_unc_g", "std_unc_cmi", "std_unc_sum",
            "mean_deltaprime", "tjur_crude_cases", "tjur_crude_noncases", "tjur_crude_diff", "tjur_std_cases", "tjur_std_noncases",
            "tjur_std_diff", "VPC_ASD_noise", "VPC_A_crude", "VPC_ASD_crude", "VPC_A_std_unc", "VPC_ASD_std_unc", "VPC_A_std_c",
            "VPC_ASD_std_c", "VPC_SD_std_c", "flag_share_individuals", "sens", "spec", "ppv", "FN_share", "FP_share"}
# arrays of the derived quantities: field renames (R9)
FIELD = {"region": "area_name", "n_regions": "n_areas", "n_Delta_neg_ge30": "n_Delta_neg_large",
         "n_Delta_pos_ge30": "n_Delta_pos_large", "n_ge30": "n_large"}
BM_TOL = 1e-9          # R15: a share equal to the benchmark up to rounding of the floating point meets it
MAX_CHANGE_MEASURES = [m for m in catalogue.SENS_MEASURES if m not in ("prevalence", "VPC_ASD_std_uncorr")]


class ResultsError(Exception):
    pass


def check_keys(keys, spec):
    """R2: every key matches an entry of the catalogue. R21 (v1.5.0, D3): every key exists in the design of the spec; a
    key of Questions 2 and 4 or of the level held at one value is refused in a design with one grouping."""
    bad = catalogue.check(keys)
    if bad:
        raise ResultsError(f"{len(bad)} key(s) not in the catalogue: {bad[:8]}")
    dz = specmod.design(spec)
    out = catalogue.outside_design(keys, dz)
    if out:
        raise ResultsError(f"{len(out)} key(s) that do not exist in design {dz} (KEYS.md, column Designs): {out[:8]}. With "
                           f"one grouping the groups are the cells, and no measure of Questions 2 and 4 or of the level held "
                           f"at one value is reported")


def band(x, bands):
    for lo, hi, lab in bands:
        if lo <= x < hi:
            return lab
    raise ValueError(x)


def build(spec_path, outdir):
    spec = specmod.load(spec_path)
    lock = specmod.check_lock(spec_path, outdir if os.path.exists(specmod.lock_path(spec_path, outdir)) else None)   # R1
    pid = spec["id"]
    P = lambda name: os.path.join(outdir, f"{pid}_{name}")

    def J(name):
        p = P(name)
        if not os.path.exists(p):
            raise ResultsError(f"{p} not found")
        with open(p, encoding="utf-8") as f:
            return json.load(f)

    def rcsv(name):
        with open(P(name), encoding="utf-8") as f:
            return list(csv.DictReader(f))
    A, Ap = spec["area"]["label"], spec["area"]["plural"]
    aliases = [o["alias"] for o in spec["outcomes"]]
    dz = specmod.design(spec)                                                   # R21 (v1.5.0, D3): the keys of the design
    two = dz == "two_level"
    ind = lambda k: catalogue.in_design(k, dz)
    S = {}

    def put(key, value, unit, source, lo=None, hi=None):
        if key in S:
            raise ResultsError(f"duplicate key {key}")
        if isinstance(value, (np.floating, np.integer)):
            value = value.item()
        S[key] = dict(value=value, lo=None if lo is None else float(lo), hi=None if hi is None else float(hi), unit=unit, source=source)
    ARR = {}

    # ---- SI-7: the build, from the data report (R3) ------------------------------------------------------------------
    dr = J("data_report.json")
    if dr["stop"]:
        raise ResultsError("the data report records a stop: " + "; ".join(dr["stop"]))
    bc = dr["checks"]
    per = bc["periods_in_source"]
    put("periods.n", len(per), "count", "data report")
    put("periods.first", per[0], "period", "data report"); put("periods.last", per[-1], "period", "data report")
    pa = [p for p in per if p in set(bc[spec["outcomes"][0]["alias"]]["periods_in_analysis"])]           # R17
    put("periods.analysis_n", len(pa), "count", "data report, periods of the analysis")
    put("periods.analysis_first", pa[0], "period", "data report, periods of the analysis")
    put("periods.analysis_last", pa[-1], "period", "data report, periods of the analysis")
    put("build.period_count_test_pass", 1 if bc["period_count_test"]["passed"] else 0, "flag", "data report, period count test")
    put("build.extract_date", str(spec["source"]["extract_date"]), "date", "spec source.extract_date")
    put("build.source_title", bc["workbook"]["title"], "text", "data report")
    put("build.margins", bc.get("margins_built") or "published", "text", "data report, origin of the margins")   # v1.4.0, B3
    if bc.get("pdf_table"):                                                                          # v1.5.0, B28 (V26)
        pt = bc["pdf_table"]
        put("build.pdf_rows", pt["rows"], "count", "data report, the published table")
        put("build.pdf_shares_pass", 1 if pt["shares_pass"] else 0, "flag", "data report, the published table")
        put("build.pdf_total_pass", 1 if pt["total_pass"] else 0, "flag", "data report, the published table")
    codes = build_strata.load_profile(spec["source"]["profile"], os.path.dirname(os.path.abspath(spec_path))).get("codes", {})
    by_status = collections.Counter()
    for sym, n in bc["symbols_all_cells"].items():
        by_status["count" if sym == "int" else codes[sym]["status"]] += n
    for st in ("count", "masked", "unreported"):
        put(f"build.cells_{st}", by_status.get(st, 0), "count", "data report, cells by status")
    for al in aliases:
        c = bc[al]
        for k, src in (("K_n_gt_0", "K_n_gt_0"), ("N", "N"), ("cases", "cases"), ("published_national_total", "published_national_total"),
                       ("published_national_cases", "published_national_cases"), ("area_periods", "area_periods"),
                       ("area_periods_nonreported", "area_periods_nonreported"), ("area_periods_masking", "area_periods_masking"),
                       ("stratum_periods_masked", "stratum_periods_masked"), ("masked_n", "masked_n"), ("masked_cases", "masked_cases"),
                       ("n_periods_in_analysis", "n_periods_in_analysis"), ("additivity_checked", "additivity_checked"),
                       ("additivity_pass", "additivity_pass"), ("anomaly_flags", "anomaly_flags")):
            if ind(f"{al}.build.{k}"):                                                                  # R21
                put(f"{al}.build.{k}", c[src], "count", "data report")
        if "checksum_pass" in c:
            put(f"{al}.build.checksum_pass", 1 if c["checksum_pass"] else 0, "flag", "data report, checksums of the spec")
        if not specmod.single_period(spec) and dz != "strata":                                         # v1.4.0, Q1; R21
            put(f"{al}.build.anomaly_share_flags", c["anomaly_share_flags"], "count", "data report, the rule on the share of cases")
            if c.get("level_shifts"):
                put(f"{al}.build.level_shifts", c["level_shifts"], "count", "data report, area-breaks with periods on both sides")
                put(f"{al}.build.level_shift_flags", c["level_shift_flags"], "count", "data report, level shifts flagged")
        put(f"{al}.build.area_periods_reported", c["area_periods"] - c["area_periods_nonreported"], "count", "data report")
        put(f"{al}.build.masked_share", 100 * c["masked_n"] / c["published_national_total"], "percent", "data report")
        put(f"{al}.build.nonreported_list", ", ".join(f"{a} {b}" for a, b in c["area_periods_nonreported_list"]), "periods", "data report")
        put(f"{al}.build.empty_strata", len(c["empty_strata"]), "count", "data report")
        put(f"{al}.build.strata_below_minn", len(c["strata_below_minn"]), "count", "data report")
        put(f"{al}.build.smallest_n", c["smallest_stratum"]["n"] if c["smallest_stratum"] else 0, "count", "data report")
        if c["smallest_stratum"]:                                                                       # R11
            if ind(f"{al}.build.smallest_area"):                                                        # R21
                put(f"{al}.build.smallest_area", c["smallest_stratum"]["area_label"], "text", "data report")
            if ind(f"{al}.build.smallest_sd"):
                put(f"{al}.build.smallest_sd", int(c["smallest_stratum"]["strata_sociodem_id"]), "stratum", "data report")
        put(f"{al}.build.table_rows", len(rcsv(f"stratum_table_{al}.csv")), "count", "stratum table")
        if c.get("outside_grid_declared"):                                                              # R18
            src_og = "data report, units outside the stratum grid (spec outcomes[].outside_grid)"
            one = specmod.single_period(spec)
            put(f"{al}.build.outside_grid_n", c["outside_grid_n"], "count", src_og)
            put(f"{al}.build.outside_grid_cases", c["outside_grid_cases"], "count", src_og)
            put(f"{al}.build.outside_grid_share", c["outside_grid_share_pct"], "percent", src_og)
            put(f"{al}.build.outside_grid_area_periods", c["outside_grid_area_periods"], "count", src_og)
            put(f"{al}.build.outside_grid_list", ", ".join(r["area_label"] if one else f"{r['area_label']} {r['period']}"
                                                          for r in c["outside_grid"]), "periods", src_og)
            put(f"{al}.build.additivity_outside_grid", c["additivity_outside_grid"], "count", src_og)
        if c.get("left_out"):                                                                           # R20
            src_lo = "data report, area-periods left out on the user's decision (spec exclude_area_periods)"
            one = specmod.single_period(spec)
            put(f"{al}.build.left_out_n", c["left_out_n"], "count", src_lo)
            put(f"{al}.build.left_out_cases", c["left_out_cases"], "count", src_lo)
            put(f"{al}.build.left_out_share", c["left_out_share_pct"], "percent", src_lo)
            put(f"{al}.build.left_out_area_periods", c["left_out_area_periods"], "count", src_lo)
            whole = specmod.left_out_areas(spec)                                                       # v1.4.0, B6
            P_ = spec["period"].get("label", "period")
            items, done = [], set()
            for r in c["left_out"]:
                if r["area_label"] in whole and not one:
                    if r["area_label"] not in done:
                        items.append(f"every {P_} of {r['area_label']}")
                        done.add(r["area_label"])
                else:
                    items.append(r["area_label"] if one else f"{r['area_label']} {r['period']}")
            put(f"{al}.build.left_out_list", ", ".join(items), "periods", src_lo)
            if whole:
                put(f"{al}.build.left_out_areas", len(whole), "count", src_lo + "; areas left out as a whole (B6)")

    # ---- SI-2: the engine estimates with their intervals ----------------------------------------------------------------
    est = J("engine_estimates.json")
    if est["spec_sha256"] != lock["spec_sha256"]:
        raise ResultsError("the engine estimates were made with another spec")
    ev = est["engine"]["version"]
    for al in aliases:
        e = est["outcomes"][al]
        for k in LAB:
            if not ind(f"{al}.{k}"):                                                                    # R21
                continue
            sc = 1 if k in ("CCI", "G", "CMI") else 100
            lo, hi = e["ci"][k]
            put(f"{al}.{k}", sc * e["estimates"][k], "percent", f"engine v{ev}: {k}", sc * lo, sc * hi)
        for k in COUNTS:
            if ind(f"{al}.{k}"):                                                                        # R21
                put(f"{al}.{k}", e[k], "count", "engine")
        put(f"{al}.prevalence", 100 * e["prevalence"], "percent", "engine")
        put(f"{al}.pstar", 100 * e["pbar_s"], "percent", "engine (pbar_s, plain mean of the stratum proportions)")
        cl = e["classification"]
        for k in ("sens", "spec", "ppv"):
            put(f"{al}.{k}", 100 * cl[k], "percent", "engine classify()")
        for k in ("TP", "FP", "FN", "TN", "n_flag"):
            put(f"{al}.{k}", cl[k], "count", "engine classify()")
        for k, v in e["components"].items():
            if ind(f"{al}.comp.{k}"):                                                                   # R21
                put(f"{al}.comp.{k}", v, "variance", "engine decompose()")
        if not two:                                                   # R21: no measure of the area alone or of Q2 and Q4
            for k in catalogue.BANDED:
                if ind(f"{al}.band.{k}"):
                    put(f"{al}.band.{k}", band(S[f"{al}.{k}"]["value"], AUC_BANDS), "text", f"ESS Table 5 band of {k}")
            put(f"{al}.AUC_s_minus_AUC", S[f"{al}.AUC_s"]["value"] - S[f"{al}.AUC"]["value"], "points", "coAUC* minus coAUC")
            continue
        b = e["coauc_ear_check"]
        lo, hi = e["ci"]["AUC_area_ear"]
        put(f"{al}.coAUC_EAR", 100 * e["estimates"]["AUC_area_ear"], "percent", f"engine v{ev}: coAUC*EAR (auc_area_ear)", 100 * lo, 100 * hi)
        if not (abs(b["coAUC_EAR"] - e["estimates"]["AUC_area_ear"]) < 1e-12 and abs(b["coAUC_area_std"] - e["estimates"]["AUC_area_s"]) < 1e-12):
            raise ResultsError(f"{al}: SI-2b and the engine disagree on coAUC*EAR")
        put(f"{al}.coAUC_EAR_SI2b", 100 * b["coAUC_EAR"], "percent", "SI-2b check (own function, same replicates)",
            100 * b["coAUC_EAR_ci"][0], 100 * b["coAUC_EAR_ci"][1])
        for k in catalogue.BANDED:
            put(f"{al}.band.{k}", band(S[f"{al}.{k}"]["value"], AUC_BANDS), "text", f"ESS Table 5 band of {k}")
        put(f"{al}.AUC_added_by_SD", S[f"{al}.AUC"]["value"] - S[f"{al}.AUC_area"]["value"], "points", "coAUC A-SD minus coAUC area")
        put(f"{al}.AUC_s_minus_AUC", S[f"{al}.AUC_s"]["value"] - S[f"{al}.AUC"]["value"], "points", "coAUC* minus coAUC, A-SD")
        put(f"{al}.AUC_area_s_minus_EAR", S[f"{al}.AUC_area_s"]["value"] - S[f"{al}.coAUC_EAR"]["value"], "points", "coAUC* minus coAUC*EAR, area")
        put(f"{al}.decomp_sum", sum(S[f"{al}.{k}"]["value"] for k in ("CCI", "G", "CMI")), "percent", "engine three_way()")
        put(f"{al}.VPC_ASD_share_area", 100 * S[f"{al}.VPC_A_c"]["value"] / S[f"{al}.VPC_ASD_c"]["value"], "percent",
            "VPC* area corrected as a share of VPC* A-SD corrected")

    # ---- SI-2c: the derived quantities --------------------------------------------------------------------------------
    dv = J("derived.json")
    ARR.update(areas={}, sd={}, cells={}, top_modifications={}, examples={}, table1={}, tableA={}, series={})
    lo_ = specmod.left_out(spec)                                                                        # R20
    if lo_:
        codes_ = {a["label"]: a["code"] for a in specmod.area_codes(spec)}
        ARR["left_out"] = [dict(index=i_, area=codes_[a_], area_name=a_, period=p_)
                           for (a_, p_), (i_, _) in sorted(lo_.items(), key=lambda kv: kv[1][0])]
    if spec["source"].get("breaks"):                                                                   # R20 (Q3)
        ARR["breaks"] = [dict(index=i_, period=str(b["first_period"]),
                              areas="all" if b.get("areas", "all") == "all" else specmod.break_areas(spec, b))
                         for i_, b in enumerate(spec["source"]["breaks"])]
    ARR["flags"] = {al: [dict(area=int(f["area"]), area_name=f["area_label"], period=str(f["period"]), ratio=float(f["ratio"]),
                              direction=f["direction"]) for f in dr["flags"] if f["outcome"] == al] for al in aliases}   # R11
    for al in aliases:
        o = dv["outcomes"][al]
        names = {r["cntry"]: r["region"] for r in o["regions"]}
        for k, v in o["scalars"].items():
            kk = DNAME.get(k, k)
            ent = catalogue.entry(f"{al}.d.{kk}")
            unit = ent[1] if ent else "?"
            if isinstance(v, str):
                put(f"{al}.d.{kk}", names.get(v, v), unit, "SI-2c"); continue
            if k.endswith("_sd"):
                put(f"{al}.d.{kk}", v, unit, "SI-2c")
            elif k in PCT_KEYS:
                put(f"{al}.d.{kk}", None if v is None else 100 * v, unit, "SI-2c")     # R13: none raised, none lowered
            else:
                put(f"{al}.d.{kk}", v, unit, "SI-2c")
        e = est["outcomes"][al]
        if not (abs(o["scalars"]["pstar"] - e["pbar_s"]) < 1e-12
                and o["scalars"].get("dev_crude_wilson", e["step4_sig"]) == e["step4_sig"]                   # R21
                and abs(o["scalars"]["sens"] - e["classification"]["sens"]) < 1e-12 and o["scalars"]["K_std"] == e["K_std"]
                and o["scalars"]["N_below_minn"] == e["N_excl"]):                                     # R14
            raise ResultsError(f"{al}: the derived quantities disagree with the engine")
        ren = lambda r: {FIELD.get(k, k): v for k, v in r.items()}
        ARR["areas"][al] = [ren(r) for r in o["regions"]] if dz != "strata" else []                    # R21: no area
        ARR["sd"][al] = [ren(r) for r in o["sd"]] if dz != "areas" else []                             # R21: no strata
        ARR["cells"][al] = [ren(r) for r in o["cells"]]
        ARR["top_modifications"][al] = [dict(cntry=t["region"], sd=t["sd"], gamma=t["gamma"], se=t["se"], n=t["n"],
                                             area_name=names[t["region"]]) for t in o["top_modifications"]]
    for al in aliases:
        if ind(f"{al}.d.crude_ratio"):                                                                  # R21
            put(f"{al}.d.crude_ratio", S[f"{al}.d.crude_max"]["value"] / S[f"{al}.d.crude_min"]["value"], "ratio", "crude maximum over crude minimum")
        put(f"{al}.d.flag_share_cases", 100 * S[f"{al}.TP"]["value"] / S[f"{al}.cases"]["value"], "percent", "TP over all cases (= sensitivity)")
    for i, o in enumerate(spec["outcomes"]):                                                          # R15
        bm = o.get("benchmark")
        if not bm:
            continue
        al = o["alias"]
        b = float(bm["value"])
        src_ = f"spec outcomes.{i}.benchmark"
        put(f"{al}.bm.value", b, "percent", src_ + ".value")
        put(f"{al}.bm.source", str(bm["source"]), "text", src_ + ".source")
        if bm.get("published") is not None:
            put(f"{al}.bm.published", float(bm["published"]["value"]), "percent", src_ + ".published.value")
        prev = S[f"{al}.prevalence"]["value"]
        put(f"{al}.bm.diff", prev - b, "points", "overall share minus the benchmark")
        put(f"{al}.bm.diff_abs", abs(prev - b), "points", "absolute difference of the overall share and the benchmark")
        met = lambda x: x <= b + BM_TOL                                    # at or below, in percent (R15)
        put(f"{al}.bm.met", 1 if met(prev) else 0, "flag", "the overall share is at or below the benchmark")
        rows_a = ARR["areas"][al]
        if two:                                                                                         # R21
            put(f"{al}.bm.areas_crude_met", sum(met(100 * r["p"]) for r in rows_a), "count", "areas whose crude share is at or below the benchmark")
            put(f"{al}.bm.areas_ear_met", sum(met(100 * r["EAR"]) for r in rows_a), "count", "areas whose EAR is at or below the benchmark")
        put(f"{al}.bm.strata_met", sum(met(100 * c["p"]) for c in ARR["cells"][al]), "count", "A-SD strata whose share is at or below the benchmark")
    labels, words = keysmod.stratum_texts(spec)
    if dz != "areas":                                                                                   # R21: no strata
        put("sd.labels", json.dumps(labels, ensure_ascii=False), "json", "spec, display labels")
        put("sd.words", json.dumps(words, ensure_ascii=False), "json", "spec, category texts")

    # ---- Table 1 (R4) -----------------------------------------------------------------------------------------------------
    dims = spec["sociodemographic"]
    idx_of = {d["name"]: {str(c.get("code", j + 1)): j + 1 for j, c in enumerate(d["categories"])} for d in dims}
    group = spec["area"].get("group")
    for al in aliases:
        rows = rcsv(f"stratum_table_{al}.csv")
        regs = {}
        for r in rows:
            g = regs.setdefault(r["cntry"], dict(cntry=r["cntry"], area_name=r["area_label"], area=int(r["area"]),
                                                 group=int(r[group["name"]]) if group else None, n=0, cases=0,
                                                 cat={d["name"]: {k: 0 for k in idx_of[d["name"]].values()} for d in dims}))
            n = int(r["n"]); g["n"] += n; g["cases"] += int(r["cases"])
            for d in dims:
                g["cat"][d["name"]][idx_of[d["name"]][r[d["name"]]]] += n
        tot = dict(cntry="", area_name=f"All {Ap}", area=0, group=None, n=0, cases=0,
                   cat={d["name"]: {k: 0 for k in idx_of[d["name"]].values()} for d in dims})
        for g in regs.values():
            for k in ("n", "cases"):
                tot[k] += g[k]
            for d in dims:
                for k in tot["cat"][d["name"]]:
                    tot["cat"][d["name"]][k] += g["cat"][d["name"]][k]
        out = []
        for g in list(regs.values()) + [tot]:
            out.append(dict(cntry=g["cntry"], area_name=g["area_name"], area=g["area"], group=g["group"], N=g["n"], cases=g["cases"],
                            pct={dn: {str(k): 100 * v / g["n"] if g["n"] else None for k, v in cd.items()}
                                 for dn, cd in g["cat"].items()},
                            pct_cases=100 * g["cases"] / g["n"] if g["n"] else None))           # R21: a masked area
        ARR["table1"][al] = out
        for d in dims:
            for k in idx_of[d["name"]].values():
                put(f"{al}.t1.pct.{d['name']}.{k}", out[-1]["pct"][d["name"]][str(k)], "percent", "stratum table")
        if group:
            put(f"{al}.n_group_areas", sum(1 for o in out[:-1] if o["group"] == 1), "count", f"stratum table ({group['name']} column)")
    if group:
        gflag = {o["cntry"]: o["group"] for o in ARR["table1"][aliases[0]][:-1]}
        for al in aliases:
            for r in ARR["areas"][al]:
                r["group"] = gflag[r["cntry"]]

    # ---- Table A (R5) and the series by period (R7) --------------------------------------------------------------------------
    spr = rcsv("stratum_period.csv")
    periods = [str(p) for p in spec["period"]["periods"]]
    for al in aliases:
        rows = [r for r in spr if r["outcome"] == al]
        regs = sorted({(int(r["area"]), r["area_label"]) for r in rows})
        tab = []
        for a, rg in regs:
            line = dict(area=a, area_name=rg, periods={})
            for pe in periods:
                cells = [r for r in rows if int(r["area"]) == a and r["period"] == pe]
                st = {r["status"] for r in cells}
                tot_ = sum(int(r["n"]) for r in cells if r["status"] == "reported")
                cas_ = sum(int(r["cases"]) for r in cells if r["status"] == "reported")                 # R19
                line["periods"][pe] = dict(n=tot_, unreported=st == {"unreported"}, masked=sum(r["status"] == "masked" for r in cells),
                                           cases=cas_, share=cas_ / tot_ if tot_ else None)
                if lo_:
                    line["periods"][pe]["left_out"] = st == {"left out"}                               # R20
            line["total"] = sum(v["n"] for v in line["periods"].values())
            line["total_cases"] = sum(v["cases"] for v in line["periods"].values())                     # R19
            line["total_share"] = line["total_cases"] / line["total"] if line["total"] else None
            tab.append(line)
        if sum(l["total"] for l in tab) != S[f"{al}.N"]["value"]:
            raise ResultsError(f"{al}: Table A total differs from N")
        if dz != "strata":                                                                  # R21: Table A is by area
            ARR["tableA"][al] = tab
            put(f"{al}.tA.total", sum(l["total"] for l in tab), "count", "stratum-period file")
        ser = [s for s in dr["series"] if s["outcome"] == al]
        mon = [dict(period=s["period"], n=s["analysed_n"], cases=s["analysed_cases"], share=s["analysed_cases"] / s["analysed_n"],
                    n_published=int(s["published_n"]), share_published=int(s["published_cases"]) / int(s["published_n"])) for s in ser]
        ARR["series"][al] = mon
        put(f"{al}.series.n_periods", len(mon), "count", "data report, national series")
        sh = [100 * m["share"] for m in mon]
        put(f"{al}.series.min", min(sh), "percent", "data report"); put(f"{al}.series.max", max(sh), "percent", "data report")

    # ---- the examples of Figure 2 and Table 3 ------------------------------------------------------------------------------
    ex_areas = list(spec["figures"].get("examples") or [])
    if ex_areas:
        put("examples.areas", ",".join(ex_areas), "text", "spec figures.examples")
        for al in aliases:
            o = dv["outcomes"][al]; sdp = {r["sd"]: r for r in o["sd"]}
            ex = {}
            for which, key in (("fig2", "delta_max_sd"), ("table3", "delta_min_sd")):
                s_ = o["scalars"][key]
                ex[which] = dict(sd=s_, label=labels[s_], cells=[])
                for c3 in ex_areas:
                    hit = [x for x in o["cells"] if x["cntry"] == c3 and x["sd"] == s_]
                    if not hit:                                                                  # R12
                        raise ResultsError(f"{al}: the example area {c3} of the spec (figures.examples) has no individuals in "
                                           f"stratum {s_} ({labels[s_]}), the stratum of {'Figure 2' if which == 'fig2' else 'Table 3'}; "
                                           f"choose example areas that hold it")
                    c = hit[0]
                    if c.get("below_minn"):                                                      # R14
                        raise ResultsError(f"{al}: the example area {c3} of the spec (figures.examples) holds {c['n']:.0f} "
                                           f"individuals in stratum {s_} ({labels[s_]}), the stratum of "
                                           f"{'Figure 2' if which == 'fig2' else 'Table 3'}, fewer than settings.minn "
                                           f"({est['minn']}); the figure and the table show its size-standardised "
                                           f"decomposition, which does not exist below minn. Question for the user: choose "
                                           f"example areas that hold this stratum with at least {est['minn']} individuals")
                    ex[which]["cells"].append(dict({FIELD.get(k, k): v for k, v in c.items()}, pstar=o["scalars"]["pstar"],
                                                   ARD=c["EAR"] - o["scalars"]["pstar"], tick=sdp[s_]["p"], dist_tick=c["p"] - sdp[s_]["p"]))
            ARR["examples"][al] = ex

    # ---- SI-3: sensitivity analyses (R6) ----------------------------------------------------------------------------------------
    se = J("sensitivity.json")
    if se["spec_sha256"] != lock["spec_sha256"]:
        raise ResultsError("the sensitivity analyses were made with another spec")
    from hub.sensitivity import PRINTED
    ARR["sensitivity"] = []
    for al in aliases:
        rec = se["outcomes"][al]
        main = rec["main"]
        for v in [main] + rec["versions"]:
            ARR["sensitivity"].append(dict(outcome=al, tag=v["tag"], version=v["label"], kind=v["kind"], N=v["N"], K=v["K"], **v["printed"]))
        allch = []
        for v in rec["versions"]:
            t = v["tag"]
            for col, ek, f, d in PRINTED:
                if not ind(f"{al}.sens.{t}.est.{col}"):                                                 # R21 (D4)
                    continue
                lo = hi = None
                if v.get("ci") and ek in v["ci"]:
                    lo, hi = (f * x for x in v["ci"][ek])
                put(f"{al}.sens.{t}.est.{col}", f * v["estimates"][ek], "percent", f"SI-3: {v['label']}", lo, hi)
                if col != "prevalence":
                    put(f"{al}.sens.{t}.change.{col}", v["change"][col], "points", f"SI-3: {v['label']} minus main analysis")
            put(f"{al}.sens.{t}.N", float(v["N"]), "count", "SI-3"); put(f"{al}.sens.{t}.K", float(v["K"]), "count", "SI-3")
            mcm = [m for m in MAX_CHANGE_MEASURES if ind(f"{al}.sens.{t}.change.{m}")]                   # R21 (D4)
            big = max((abs(v["change"][m]), m) for m in mcm)
            put(f"{al}.sens.{t}.max_change", big[0], "points", "SI-3"); put(f"{al}.sens.{t}.max_change_measure", big[1], "text", "SI-3")
            allch += [(abs(v["change"][m]), v["label"], m) for m in mcm]
        if allch:
            big = max(allch)
            put(f"{al}.sens.max_change", big[0], "points", "SI-3: largest absolute change of any summary measure")
            put(f"{al}.sens.max_change_version", big[1], "text", "SI-3"); put(f"{al}.sens.max_change_measure", big[2], "text", "SI-3")

    # ---- SI-5 and SI-4b, level publication (R8) -----------------------------------------------------------------------------
    if spec["level"] == "publication":
        boot = rcsv("bootstrap_comparison.csv")
        ARR["bootstrap"] = boot
        for al in aliases:
            if two:                                                                                     # R21
                r = [x for x in boot if x["outcome"] == al and x["key"] == "GCCI_c"][0]
                put(f"{al}.cluster.CCI", float(r["estimate"]), "percent", "SI-5", float(r["cluster_lo"]), float(r["cluster_hi"]))
            r = [x for x in boot if x["outcome"] == al and x["key"] == "VPC_ASD_c"][0]
            put(f"{al}.boot.shift_VPC_ASD_c", float(r["shift"]), "points", "SI-5 (mean of replicates minus estimate)")
        rsum = rcsv("RE_summary.csv"); rstr = rcsv("RE_strata.csv")
        with open(P("RE_output.txt"), encoding="utf-8") as f:
            txt = f.read()
        ARR["re"] = {}
        for al in aliases:
            for ctx in (("strata", "area") if two else ("strata",)):                                  # R21 (D2)
                s_ = [r for r in rsum if r["outcome"] == al and r["contexts"] == ctx][0]
                t = [r for r in rstr if r["outcome"] == al and r["contexts"] == ctx]
                n = np.array([float(r["n"]) for r in t]); cs = np.array([float(r["cases"]) for r in t])
                sm_ = np.array([float(r["p_sm"]) for r in t]); re_ = np.array([float(r["p_re"]) for r in t])
                prev = cs.sum() / n.sum()

                def cls(sc):
                    h = sc >= prev
                    return dict(flag=int(h.sum()), TP=cs[h].sum(), FP=(n - cs)[h].sum(), FN=cs[~h].sum(), TN=(n - cs)[~h].sum())
                q = f"{al}.re.{ctx}"
                put(f"{q}.tau2", float(s_["tau2"]), "variance", "SI-4b compare_re()")
                put(f"{q}.icc_latent", 100 * float(s_["icc_latent"]), "percent", "SI-4b")
                put(f"{q}.icc_band", band(100 * float(s_["icc_latent"]), VPC_BANDS), "text", "ESS Table 5 band (latent VPC)")
                put(f"{q}.mor", float(s_["mor"]), "ratio", "SI-4b")
                put(f"{q}.VPC_re", 100 * float(s_["VPC_re"]), "percent", "SI-4b (simulation, method B)")
                put(f"{q}.AUC_sm", 100 * float(s_["AUC_sm"]), "percent", "SI-4b"); put(f"{q}.AUC_re", 100 * float(s_["AUC_re"]), "percent", "SI-4b")
                put(f"{q}.compress", float(s_["compress"]), "percent", "SI-4b")
                put(f"{q}.atten_mean", 100 * float(s_["atten_mean"]), "points", "SI-4b"); put(f"{q}.atten_max", 100 * float(s_["atten_max"]), "points", "SI-4b")
                put(f"{q}.atten_max_n", float(s_["atten_max_n"]), "count", "SI-4b"); put(f"{q}.K", float(s_["K"]), "count", "SI-4b")
                for lab, v in (("sm", sm_), ("re", re_)):
                    put(f"{q}.{lab}.min", 100 * v.min(), "percent", "SI-4b strata"); put(f"{q}.{lab}.max", 100 * v.max(), "percent", "SI-4b strata")
                    put(f"{q}.{lab}.range", 100 * (v.max() - v.min()), "points", "SI-4b strata")
                    put(f"{q}.{lab}.sd", 100 * v.std(ddof=1), "points", "SI-4b strata (sd() of R)")
                    c = cls(v)
                    put(f"{q}.{lab}.flag", c["flag"], "count", "SI-4b strata, classification at the prevalence")
                    put(f"{q}.{lab}.sens", 100 * c["TP"] / (c["TP"] + c["FN"]), "percent", "SI-4b strata")
                    put(f"{q}.{lab}.spec", 100 * c["TN"] / (c["TN"] + c["FP"]), "percent", "SI-4b strata")
                    put(f"{q}.{lab}.ppv", 100 * c["TP"] / (c["TP"] + c["FP"]), "percent", "SI-4b strata")
                    put(f"{q}.{lab}.FN", c["FN"], "count", "SI-4b strata")
                put(f"{q}.same_classification", 1 if (cls(sm_)["TP"] == cls(re_)["TP"] and cls(sm_)["FP"] == cls(re_)["FP"]) else 0, "flag", "SI-4b strata")
                put(f"{q}.absdiff_mean", 100 * np.abs(sm_ - re_).mean(), "points", "SI-4b strata")
                put(f"{q}.absdiff_max", 100 * np.abs(sm_ - re_).max(), "points", "SI-4b strata")
                put(f"{q}.cls_maxdiff", max(abs(S[f"{q}.sm.{k}"]["value"] - S[f"{q}.re.{k}"]["value"]) for k in ("sens", "spec", "ppv")), "points", "SI-4b strata")
                put(f"{q}.auc_diff", abs(S[f"{q}.AUC_sm"]["value"] - S[f"{q}.AUC_re"]["value"]), "points", "SI-4b")
                ARR["re"][f"{al}.{ctx}"] = [dict(lab=r["lab"], n=float(r["n"]), p_sm=float(r["p_sm"]), p_re=float(r["p_re"])) for r in t]
            # the printed TP/FP/FN/TN of compare_re() agree with the classification computed here
            from hub.re_compare import cells_heading                                                    # R21
            blk = txt.split(f"{cells_heading(spec)}, {al}\n")[1].split(f"{A.upper()} LEVEL")[0]
            tp = re.search(r"TP / FP / FN / TN\s+(\d+)/(\d+)/(\d+)/(\d+)\s+(\d+)/(\d+)/(\d+)/(\d+)", blk).groups()
            if not (float(tp[2]) == S[f"{al}.re.strata.sm.FN"]["value"] and float(tp[6]) == S[f"{al}.re.strata.re.FN"]["value"]):
                raise ResultsError(f"{al}: the printed false negatives of compare_re() differ from the classification here")
            put(f"{al}.re.VPC_re_minus_VPCstar", S[f"{al}.re.strata.VPC_re"]["value"] - S[f"{al}.VPC_ASD_c"]["value"], "points", "SI-4b minus SI-2")
        put("re.auc_diff_max", max(S[f"{al}.re.strata.auc_diff"]["value"] for al in aliases), "points", "SI-4b")
        put("re.cls_diff_max", max(S[f"{al}.re.strata.cls_maxdiff"]["value"] for al in aliases), "points", "SI-4b")

    # ---- SI-4c: the R twin --------------------------------------------------------------------------------------------------------
    cmp_ = J("R_compare.json")
    put("R.all_agree_8dp", 1 if cmp_["all_agree_8dp"] else 0, "flag", "SI-4c: " + cmp_["tolerance"])
    put("R.max_interval_limit_diff", cmp_["max_interval_limit_diff_points"], "points", "SI-4c")
    for al in aliases:
        c = cmp_["outcomes"][al]
        put(f"{al}.R.n_compared", c["n_compared"], "count", "SI-4c")
        put(f"{al}.R.max_abs_diff", c["max_abs_diff"], "difference", "SI-4c")

    # ---- the catalogue (R2) ---------------------------------------------------------------------------------------------------
    check_keys(S, spec)                                                                                 # R2, R21
    for k, s in S.items():
        s["unit"] = catalogue.entry(k)[1]

    # ---- provenance (R9) --------------------------------------------------------------------------------------------------------
    base = os.path.dirname(os.path.abspath(spec_path))
    data = {}
    for f in spec["source"]["files"]:
        p = f["path"] if os.path.isabs(f["path"]) else os.path.join(base, f["path"])
        data[os.path.basename(p)] = specmod.sha256_file(p)
    rfile = os.path.join(HUB_ROOT, "engine", "r", "S3_File_smaihda_R.R")
    with open(os.path.join(HUB_ROOT, "VERSION"), encoding="utf-8") as f:
        version = f.read().strip()
    meta = dict(created=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), id=pid, level=spec["level"],
                spec=dict(file=os.path.basename(spec_path), sha256=lock["spec_sha256"], locked_at=lock["locked_at"]),
                data=data, profile=lock.get("profile") or profmod.record(spec["source"]["profile"], base),   # R16
                tables={al: specmod.sha256_file(P(f"stratum_table_{al}.csv")) for al in aliases},
                toolkit=dict(repository=REPO, version=version, commit=lock.get("toolkit_commit")),
                engine=dict(version=ev, commit=est["engine"]["commit"], python_sha256=est["engine"]["sha256"],
                            r_sha256=specmod.sha256_file(rfile) if os.path.exists(rfile) else None),
                settings=dict(minn=est["minn"], B=est["B"], seed=est["seed"], small_stratum=spec["settings"]["small_stratum"],
                              bootstrap=spec["settings"]["bootstrap"], interval=spec["settings"]["interval"],
                              threshold=spec["settings"]["threshold"],
                              anomaly_share=dict(spec["settings"]["anomaly_share"])),                   # v1.4.0, Q1
                python=est["python"], numpy=est["numpy"], R=_r_version(outdir, pid),
                status=spec["status"])                                                                  # R20 (S1)
    if spec.get("rerun_of"):                                                                            # R20 (S2)
        meta["rerun_of"] = dict(spec["rerun_of"], run=spec["rerun_of"]["run"], this_run=specmod.run_number(spec))
    return spec, dict(meta=meta, scalars=S, arrays=ARR)


def _r_version(outdir, pid):
    p = os.path.join(outdir, f"{pid}_R_output.txt")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            first = f.readline()
        if "(R " in first:
            return first.split("(R ", 1)[1].split(")")[0]
    return None


def write(spec, res, outdir):
    pid = spec["id"]
    files = dict(locked=os.path.join(outdir, f"{pid}_results_locked.json"), long=os.path.join(outdir, f"{pid}_results_long.csv"),
                 xlsx=os.path.join(outdir, f"{pid}_results_overview.xlsx"))
    with open(files["locked"], "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, ensure_ascii=False)
    with open(files["long"], "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["key", "value", "lo", "hi", "unit", "source"])
        for k, v in res["scalars"].items():
            w.writerow([k, v["value"], v["lo"], v["hi"], v["unit"], v["source"]])
    write_xlsx(spec, res, files["xlsx"])
    return files


def write_xlsx(spec, res, path):
    import openpyxl
    from openpyxl.styles import Font
    wb = openpyxl.Workbook()
    ws = wb.active; ws.title = "scalars"
    ws.append(["key", "value", "lo", "hi", "unit", "definition", "source"])
    for c in ws[1]:
        c.font = Font(bold=True)
    A, Ap = spec["area"]["label"], spec["area"]["plural"]
    for k, v in res["scalars"].items():
        e = catalogue.entry(k)
        ws.append([k, v["value"] if not isinstance(v["value"], (dict, list)) else json.dumps(v["value"]), v["lo"], v["hi"], v["unit"],
                   e[2].replace("{Ap}", Ap).replace("{A}", A), v["source"]])
    ws.column_dimensions["A"].width = 38; ws.column_dimensions["F"].width = 70
    for name in ("areas", "sd"):
        for al, rows in res["arrays"][name].items():
            w2 = wb.create_sheet(f"{name}_{al}"[:31])
            if not rows:
                continue
            cols = [c for c in rows[0] if not isinstance(rows[0][c], (dict, list))]
            w2.append(cols)
            for c in w2[1]:
                c.font = Font(bold=True)
            for r in rows:
                w2.append([r[c] for c in cols])
    w3 = wb.create_sheet("sensitivity")
    rows = res["arrays"].get("sensitivity") or []
    if rows:
        cols = list(rows[0]); w3.append(cols)
        for r in rows:
            w3.append([r.get(c) for c in cols])
    w4 = wb.create_sheet("provenance")
    def flat(d, pre=""):
        for k, v in d.items():
            if isinstance(v, dict):
                yield from flat(v, f"{pre}{k}.")
            else:
                yield f"{pre}{k}", v
    for k, v in flat(res["meta"]):
        w4.append([k, str(v)])
    wb.save(path)


def run(spec_path, outdir):
    spec, res = build(spec_path, outdir)
    return spec, res, write(spec, res, outdir)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Locks the results of an analysis")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        _, res, files = run(a.spec, a.out)
    except (ResultsError, specmod.SpecError) as e:
        print(f"STOP: {e}", file=sys.stderr)
        return 1
    print(f"locked: {len(res['scalars'])} scalars; arrays: {', '.join(res['arrays'])}")
    for k, v in files.items():
        print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
