"""
hub/sensitivity.py: the sensitivity analyses of the spec, each version beside the main analysis.

Starts from SI-3a_masking_tables_VT.py and SI-3_sensitivity_VT.py (VT package v1.9.1), and from
SI-3_weighted_sensitivity.py of the ESS S1 File (engine v1.10.0) for the survey-weight versions. The engine
is imported verbatim through hub/run_engine.load_engine; nothing in it is modified.

Kinds of version:
  masking   the handlings H2 to H6 of masked stratum-periods named in masking.sensitivity (VT SI-3a), for
            every outcome with masked cells;
  extra     the versions of sensitivity_extra: numerator and denominator of every reported stratum-period
            replaced by sums and differences of measures of the source, with an optional floor;
  weights   the survey-weight versions of weights (ESS SI-3), from the engine's four weight sums per stratum.
The main analysis is complete case and unweighted.

Adaptations of SI-3a (the tables of the masking handlings), each change from the VT program:
  M1. Input: the in-memory build of hub/build_strata.py from the locked spec and the source (stratum-period
      rows, published margins, stratum table), in place of VT_stratum_month.csv,
      VT_published_margins_month.csv and VT_stratum_table_<phase>.csv. The rebuilt main table must equal
      <ID>_stratum_table_<alias>.csv in the output folder, byte for byte, or the run stops.
  M2. Every outcome with masked cells, in place of the treatment phase. An outcome without masked cells
      gets no handling, and the output says so (VT: "First visit has no masked cells, so every handling
      leaves it unchanged").
  M3. The margins of every sociodemographic dimension of the spec, in its order, in place of sex then age:
      for each dimension, the categories whose margin is published, one by one, then the categories whose
      margin is masked as one group, raked to the residual total. ipf() takes the margins as a list, one
      dictionary per dimension. In VT every sex margin is published, so the group step does nothing for
      sex, and the order of the steps is that of VT.
  M4. The labels of the source are used throughout; the mapping SEX of the English stratum-month labels to
      the published labels is removed.
  M5. The national stratum counts used for the seeds and for the national proportion of H3 and H4 are
      those of the periods of the spec (VT: every month of the workbook, the same 13 months).
  M6. Where VT would fail on a non-numeric value, the run stops and names the area-period: a masked area
      total, a masked national stratum cell, a masked case count beside a published denominator in a
      margin. A national stratum with no individuals gives a proportion of zero in place of a division by
      zero.
  M7. The handlings to run come from masking.sensitivity. The labels name the area and the period of the
      spec ("H5 incomplete region-months dropped", "H6 the 8 regions with masking dropped" for VT), the plural of
      the period word as the spec gives it (period.plural, V7 of hub/spec.py; Johan's review of 65c3feb, 2026-11-22),
      and the area-periods named by hub/spec.py combination() (V8; review of f447220).
  M8. The allocation log is part of <ID>_sensitivity.json, without the lines VT wrote for Gävleborg 0-17.
      The tables are written as <ID>_sens_table_<alias>_<tag>.csv, in the columns of the stratum table.
  M10. v1.3.0, Q4 and A8: an area-period left out on the user's decision (exclude_area_periods) has the status "left
      out" in the stratum-period rows, so that H5 drops it with the area-periods not reported and H6 does not count it
      as masked; the versions of sensitivity_extra, which read the source cells, leave it out too.
  M9. v1.0.1, request 1 (Johan, STOP A of 2026-11-23): with one period, the label of H5 names the areas ("H5 incomplete
      areas dropped"), since an area-period is then an area (rule b of hub/spec.py V9). With more than one period the
      label is unchanged.
  M11. v1.5.0 (task item c; D4 of the plan): with one grouping the handlings that apply are H6 in design areas and H5
      in design strata (hub/spec.py V25 refuses the others at the lock). With one period neither is run, and the output
      says why: H6 then equals the main analysis, and H5 would leave out every stratum. No masked count is allocated,
      since no published margin gives it. The printed measures are those of the groups (PRINTED_ONE): prevalence,
      VPC_ASD_crude, VPC_ASD_std_uncorr, VPC_ASD_std_corr, AUC and AUC_s; the label of H5 in design strata names the
      periods.
Unchanged: ipf() with its 500 iterations and its margin error; the seed of the case allocation (allocated
individuals times the national proportion of the stratum in the period, plus 1e-12) and the cap at the
allocated individuals; the order of H3 and H4 (stable sort by the complete-case proportion of the stratum in
its area, or the national pooled proportion where the area has none), each stratum filled up to its
allocated individuals; pooling over the periods in period order; rounding to whole individuals per stratum,
with cases capped at individuals; H5 (every area-period with a masked or unreported stratum dropped as a
whole) and H6 (every area with a masked cell dropped).

Adaptations of SI-3 (the analysis of the versions):
  S1. Versions: the main analysis, the masking handlings, the versions of sensitivity_extra and the
      weighted versions of the spec. The patient-chosen version is removed; a version of its kind is
      stated in sensitivity_extra.
  S2. The engine is the pinned submodule with the settings of the locked spec, as in hub/run_engine.py.
      The cells come from the engine's per_cell(), as in ESS SI-3, in place of a pandas selection of the
      table; it gives the same cells in the same order.
  S3. The measures are those of ESS SI-3, a superset of those of VT SI-3, with the names of VT SI-3 and
      "area" for "region": prevalence, VPC_ASD_crude, CCI_crude, VPC_ASD_std_uncorr, VPC_ASD_std_corr,
      VPC_A_std_corr, CCI_std_corr, AUC, AUC_area, AUC_s, AUC_area_ear, decomp_CCI, decomp_G, decomp_CMI.
      Each version gives the full-precision estimates under the engine's names, the printed values with the
      rounding of SI-3 (percent to 2 decimals, the decomposition to 1), and the change of each printed value
      from the printed value of the main analysis ("minus main analysis" in SI-3).
  S4. The main analysis is checked against <ID>_engine_estimates.json at full precision (VT: against the
      printed lines of SI-2); the run stops on any difference.
  S5. Output: <ID>_sensitivity.json, <ID>_sensitivity.csv (the printed rows, as SI-3_sensitivity_VT.csv)
      and <ID>_sensitivity_output.txt (the table and the movements, as SI-3_sensitivity_VT_output.txt).
Unchanged: the calls decompose(), coefficients(), three_way(), auc() and auc_area() and the rounding
expressions; point estimates only for the masking and extra versions; the movement tables.

Adaptations of ESS SI-3 (the weighted versions):
  W1. The weight prefixes and labels come from the spec (weights), in place of w_post and w_anweight.
  W2. The table is the stratum table of the outcome; the run stops if it lacks a weight column.
Unchanged: per_cell_w(), the calls with ne and nobs, the bootstrap intervals, and the columns deff_mean,
neff_min, K_std, neff_below_minn, sensitivity and false_negatives.

Run: python -m hub.sensitivity --spec <spec.yaml> --out <folder>
     (after hub/run_engine.py has written <ID>_engine_estimates.json to <folder>)
"""
import argparse
import collections
import csv
import io
import json
import math
import os
import platform
import sys

import numpy as np

from hub import build_strata, run_engine, spec as specmod


class SensitivityError(Exception):
    pass


# (printed column, key in the engine's estimates, scale, decimals): SI-3 of VT and of ESS
PRINTED = [("prevalence", "prevalence", 100, 2),
           ("VPC_ASD_crude", "VPC_ASD", 100, 2), ("CCI_crude", "GCCI", 100, 2),
           ("VPC_ASD_std_uncorr", "VPC_ASD_s", 100, 2), ("VPC_ASD_std_corr", "VPC_ASD_c", 100, 2),
           ("VPC_A_std_corr", "VPC_A_c", 100, 2), ("CCI_std_corr", "GCCI_c", 100, 2),
           ("AUC", "AUC", 100, 2), ("AUC_area", "AUC_area", 100, 2), ("AUC_s", "AUC_s", 100, 2),
           ("AUC_area_ear", "AUC_area_ear", 100, 2),
           ("decomp_CCI", "CCI", 1, 1), ("decomp_G", "G", 1, 1), ("decomp_CMI", "CMI", 1, 1)]
MAIN_LABEL = "main analysis (complete case, H1)"
PRINTED_ONE = ("prevalence", "VPC_ASD_crude", "VPC_ASD_std_uncorr", "VPC_ASD_std_corr", "AUC", "AUC_s")   # M11 (D4)


def printed(spec):
    """M11 (v1.5.0, D4): the printed measures of the design; with one grouping those of the groups only."""
    return [x for x in PRINTED if not specmod.one_grouping(spec) or x[0] in PRINTED_ONE]


def count(v):
    """A published count as int, else None (a masked or unreported code)."""
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, float) and v.is_integer():
        return int(v)
    return None


# ---- SI-3a: raking, unchanged apart from the margins as a list (M3) --------------------------------------
def ipf(cells, seed, margins, tot, it=500):
    """Rake the seed over the masked cells to the residual margins of each dimension: the published ones
    category by category, then the categories whose margin is masked as one group raked to the residual total.
    Returns the allocation and the largest margin error."""
    x = {c: float(seed[c]) for c in cells}
    known = [{k: t for k, t in m.items() if t is not None} for m in margins]
    unknown = [[k for k, t in m.items() if t is None] for m in margins]
    t_unknown = [tot - sum(kn.values()) for kn in known]
    for _ in range(it):
        for d in range(len(margins)):
            for k, t in known[d].items():
                cs = [c for c in cells if c[d] == k]; tt = sum(x[c] for c in cs)
                for c in cs: x[c] = x[c] * t / tt if tt > 0 else 0.0
            if unknown[d]:
                cs = [c for c in cells if c[d] in unknown[d]]; tt = sum(x[c] for c in cs)
                for c in cs: x[c] = x[c] * t_unknown[d] / tt if tt > 0 else 0.0
    err = [abs(sum(x[c] for c in cells if c[d] == k) - t) for d in range(len(margins)) for k, t in known[d].items()]
    err += [abs(sum(x.values()) - tot)]
    return x, max(err)


def masking_tables(spec, res, al, handlings):
    """The stratum tables of the masking handlings for outcome al (SI-3a). Returns ({tag: rows}, log)."""
    dims = spec["sociodemographic"]
    dnames = [d["name"] for d in dims]
    dmarg = [d["margin"] for d in dims]
    amarg = spec["area"]["margin"]
    periods = [str(p) for p in spec["period"]["periods"]]
    base = res["tables"][al]
    sp = [r for r in res["stratum_period"] if r["outcome"] == al]
    M = {}
    for r in res["margins"]:
        if r["outcome"] == al:
            M[(r["area_label"], tuple(r[d] for d in dnames), r["period"])] = r
    stop = []

    def margin(area_label, labels, per, what):
        r = M.get((area_label, labels, per))
        if r is None:
            stop.append(f"{al}: no published margin {area_label} {labels} {per} ({what})")
            return None, None
        return count(r["n"]), count(r["cases"])

    # complete-case proportion of each stratum in its area (pooled), national stratum counts per period (M5)
    cc = {(t["area"], t["strata_sociodem_id"]): (t["n"], t["cases"]) for t in base}
    nat = {}
    for (a_, labels, per), r in M.items():
        if a_ == amarg and per in periods and all(l != m for l, m in zip(labels, dmarg)):
            nat[(labels, per)] = (count(r["n"]), count(r["cases"]))
    nat_p_pooled = collections.defaultdict(lambda: [0, 0])
    for (labels, per), (nn, cc_) in nat.items():
        if nn is not None and cc_ is not None:
            nat_p_pooled[labels][0] += nn; nat_p_pooled[labels][1] += cc_
    by_ap = collections.defaultdict(list)
    for r in sp:
        by_ap[(r["area"], r["period"])].append(r)
    add = {h: collections.defaultdict(lambda: [0.0, 0.0]) for h in ("H2", "H3", "H4")}
    ipf_err_n, ipf_err_c, cap_hits, n_ap = 0.0, 0.0, 0, 0
    alloc = not specmod.one_grouping(spec) or any(h in handlings for h in ("H2", "H3", "H4"))   # M11: none in one grouping
    for (area, per), rs in sorted(by_ap.items()):
        masked = [r for r in rs if r["status"] == "masked"]
        if not masked or not alloc:
            continue
        n_ap += 1
        rep = [r for r in rs if r["status"] == "reported"]
        alab = rs[0]["area_label"]
        tn, tc = margin(alab, tuple(dmarg), per, "area total")
        if tn is None or tc is None:
            stop.append(f"{al}: the {spec['area']['label']} total of {alab} {per} is not published; the masked "
                        f"individuals cannot be derived (M6)")
            continue
        R_tot = tn - sum(r["n"] for r in rep)
        Rc_tot = tc - sum(r["cases"] for r in rep)
        cells = [tuple(r[d] for d in dnames) for r in masked]
        sid = {tuple(r[d] for d in dnames): r["strata_sociodem_id"] for r in masked}
        m_n, m_c = [], []
        for i, d in enumerate(dims):
            mn, mc = {}, {}
            for cat in [c["label"] for c in d["categories"]]:
                if not any(c[i] == cat for c in cells):
                    continue
                labels = tuple(cat if j == i else dmarg[j] for j in range(len(dims)))
                vn, vc = margin(alab, labels, per, f"{d['name']} margin")
                if vn is not None:
                    if vc is None:
                        stop.append(f"{al}: {alab} {per}: {d['name']} {cat} margin has a count of individuals but "
                                    "no count of cases (M6)")
                        continue
                    mn[cat] = vn - sum(r["n"] for r in rep if r[d["name"]] == cat)
                    mc[cat] = vc - sum(r["cases"] for r in rep if r[d["name"]] == cat)
                else:
                    mn[cat] = None; mc[cat] = None
            m_n.append(mn); m_c.append(mc)
        seed, seedp = {}, {}
        for c in cells:
            nn, ncs = nat.get((c, per), (None, None))
            if nn is None or ncs is None:
                stop.append(f"{al}: national stratum {c} {per} is not published; no seed for the allocation (M6)")
                nn, ncs = 0, 0
            seed[c] = nn
            seedp[c] = ncs / nn if nn else 0.0
        if stop:
            continue
        xn, e1 = ipf(cells, seed, m_n, R_tot); ipf_err_n = max(ipf_err_n, e1)
        seedc = {c: xn[c] * seedp[c] + 1e-12 for c in cells}
        xc, e2 = ipf(cells, seedc, m_c, Rc_tot); ipf_err_c = max(ipf_err_c, e2)
        for c in cells:
            if xc[c] > xn[c] + 1e-9: cap_hits += 1
            xc[c] = min(xc[c], xn[c])

        # stratum proportion used to order the masked strata (H3, H4)
        def prop(c):
            nn, cc_ = cc.get((area, sid[c]), (0, 0))
            if nn > 0: return cc_ / nn
            v = nat_p_pooled[c]
            return v[1] / v[0] if v[0] else 0.0
        for h, order in (("H3", sorted(cells, key=prop)), ("H4", sorted(cells, key=prop, reverse=True))):
            left = float(Rc_tot)
            for c in order:
                put = min(left, xn[c]); left -= put
                add[h][(area, sid[c])][0] += xn[c]; add[h][(area, sid[c])][1] += put
        for c in cells:
            add["H2"][(area, sid[c])][0] += xn[c]; add["H2"][(area, sid[c])][1] += xc[c]
    if stop:
        raise SensitivityError("; ".join(stop))
    log = dict(area_periods_allocated=n_ap, max_ipf_margin_error_individuals=ipf_err_n,
               max_ipf_margin_error_cases=ipf_err_c, cells_capped=cap_hits)
    tables = {}
    for h in ("H2", "H3", "H4"):
        if h not in handlings:
            continue
        rows = []
        for r in base:
            a_n, a_c = add[h].get((r["area"], r["strata_sociodem_id"]), (0.0, 0.0))
            nn = int(np.rint(int(r["n"]) + a_n)); ccs = min(int(np.rint(int(r["cases"]) + a_c)), nn)
            rows.append(dict(r, n=nn, cases=ccs))
        tables[h] = rows
    if "H5" in handlings:
        incomplete = {(r["area"], r["period"]) for r in sp if r["status"] != "reported"}
        agg = collections.defaultdict(lambda: [0, 0])
        for r in sp:
            if (r["area"], r["period"]) in incomplete or r["status"] != "reported": continue
            agg[(r["area"], r["strata_sociodem_id"])][0] += r["n"]
            agg[(r["area"], r["strata_sociodem_id"])][1] += r["cases"]
        tables["H5"] = [dict(r, n=agg[(r["area"], r["strata_sociodem_id"])][0],
                             cases=agg[(r["area"], r["strata_sociodem_id"])][1]) for r in base]
        log["H5_area_periods_dropped"] = len(incomplete)
    masked_areas = sorted({r["area_label"] for r in sp if r["status"] == "masked"})
    if "H6" in handlings:
        tables["H6"] = [r for r in base if r["area_label"] not in masked_areas]
        log["H6_areas_dropped"] = masked_areas
    return tables, log, masked_areas


def handling_label(spec, h, n_masked_areas):
    A, Ap = spec["area"]["label"], spec["area"]["plural"]
    P = spec["period"].get("label", "period")
    Pp = specmod.period_words(spec)[1]                                     # M7, V7
    APp = specmod.area_period(spec)[1]                                             # M7, V8, M9 (V9)
    return {"H2": "H2 margin allocation",
            "H3": "H3 margins, low-risk strata first",
            "H4": "H4 margins, high-risk strata first",
            "H5": f"H5 incomplete {Pp if specmod.internal_area(spec) else APp} dropped",               # M11
            "H6": f"H6 the {n_masked_areas} {Ap if n_masked_areas != 1 else A} with masking dropped"}[h]


# ---- sensitivity_extra: numerator and denominator from measures of the source -------------------------------
def extra_table(spec, src, res, al, x):
    """The stratum table of version x for outcome al: at every reported stratum-period, the case count and the
    denominator are replaced by the sums of the measures in plus minus those in minus, floored where a floor is
    given; then pooled over the periods (complete case, as the main table)."""
    o = next(o for o in spec["outcomes"] if o["alias"] == al)
    area_var, amarg = spec["area"]["variable"], spec["area"]["margin"]
    dims = spec["sociodemographic"]
    dmarg = {d["variable"]: d["margin"] for d in dims}
    periods = [str(p) for p in spec["period"]["periods"]]
    code_of = {a["label"]: a["code"] for a in specmod.area_codes(spec)}
    sd_index = specmod.sociodem_index(spec)
    base = res["tables"][al]
    stop = []
    floored = {"case": [0, 0], "denominator": [0, 0]}

    def value(c, part):
        t = x[part]
        v = sum(int(c["values"][m]) for m in t["plus"]) - sum(int(c["values"][m]) for m in (t.get("minus") or []))
        if t.get("floor") is not None and v < t["floor"]:
            floored[part][0] += 1; floored[part][1] += t["floor"] - v
            v = t["floor"]
        return v
    agg = collections.defaultdict(lambda: [0, 0])
    left = specmod.left_out(spec)
    for c in src["cells"]:
        if not all(c["index"].get(k) == v for k, v in (o.get("filter") or {}).items()):
            continue
        if c["index"][area_var] == amarg or any(c["index"][v] == m for v, m in dmarg.items()):
            continue
        if c["period"] not in periods or c["row_status"] != "int":
            continue
        if (c["index"][area_var], c["period"]) in left:                                     # M10 (v1.3.0, Q4, A8)
            continue
        cs, dn = value(c, "case"), value(c, "denominator")
        if dn < 0 or cs < 0 or cs > dn:
            stop.append(f"{al} {x['tag']}: {c['index']} {c['period']}: case {cs}, denominator {dn}")
            continue
        labels = tuple(c["index"][d["variable"]] for d in dims)
        k = (code_of[c["index"][area_var]], sd_index[labels]["sd"])
        agg[k][0] += dn; agg[k][1] += cs
    if stop:
        raise SensitivityError("; ".join(stop[:5]) + (f" (and {len(stop) - 5} more)" if len(stop) > 5 else ""))
    rows = [dict(r, n=agg[(r["area"], r["strata_sociodem_id"])][0], cases=agg[(r["area"], r["strata_sociodem_id"])][1])
            for r in base]
    log = dict(case_floored_stratum_periods=floored["case"][0], case_floored_amount=floored["case"][1],
               denominator_floored_stratum_periods=floored["denominator"][0],
               denominator_floored_amount=floored["denominator"][1],
               N=sum(r["n"] for r in rows), cases=sum(r["cases"] for r in rows))
    return rows, log


# ---- SI-3: the analysis of one version ------------------------------------------------------------------------
def analyse(sm, rows, al, cols=PRINTED):
    """Point estimates of one unweighted version (VT SI-3, with the ESS SI-3 measures; S2, S3); cols, the printed
    measures of the design (M11)."""
    area, sd, n, ev, p = sm.per_cell(rows, al)
    dec = sm.decompose(area, n, p)
    c = sm.coefficients(dec)
    cci, gg, cmi = sm.three_way(area, sd, n, p)
    est = dict(c)
    est.update(prevalence=dec["grand"], AUC=sm.auc(n, p), AUC_area=sm.auc_area(area, n, p), AUC_s=sm.auc_std(n, p),
               AUC_area_ear=sm.auc_area_ear(area, n, p), CCI=cci, G=gg, CMI=cmi)
    printed = {col: round(est[k] * f, d) for col, k, f, d in cols}
    return dict(N=int(n.sum()), K=int(len(n)), K_std=int(dec["K_std"]),
                estimates={k: float(v) for k, v in est.items()},
                printed={k: float(v) for k, v in printed.items()})


def analyse_weighted(sm, rows, al, w, cols=PRINTED):
    """One weighted version, with intervals (ESS SI-3, W1 and W2); cols as in analyse() (M11)."""
    try:
        sm.weight_columns(rows, w["prefix"])
    except SystemExit as e:
        raise SensitivityError(f"{al}: weights {w['prefix']}: {e}")
    area, sd, n, ev, p, ne, n_obs = sm.per_cell_w(rows, al, w["prefix"])
    nobs = n_obs
    dec = sm.decompose(area, n, p, ne=ne, nobs=nobs)
    c = sm.coefficients(dec)
    cci, gg, cmi = sm.three_way(area, sd, n, p, ne=ne, nobs=nobs)
    est = dict(c)
    est.update(prevalence=dec["grand"], AUC=sm.auc(n, p), AUC_area=sm.auc_area(area, n, p),
               AUC_s=sm.auc_std(n, p, nobs=nobs), AUC_area_ear=sm.auc_area_ear(area, n, p, nobs=nobs),
               CCI=cci, G=gg, CMI=cmi)
    ci = sm.bootstrap(area, sd, n, p, ne=ne, nobs=nobs)
    cl = sm.classify(n, p, threshold=dec["grand"])
    printed = {col: round(est[k] * f, d) for col, k, f, d in cols}
    plo, phi = {}, {}
    for col, k, f, d in cols:
        if k in ci:
            plo[col] = float(round(ci[k][0] * f, d)); phi[col] = float(round(ci[k][1] * f, d))
    return dict(N=int(n_obs.sum()), K=int(len(n)), K_std=int(dec["K_std"]),
                deff_mean=round(float(np.mean(n_obs / ne)), 3), neff_min=round(float(ne.min()), 1),
                neff_below_minn=int((ne < sm.MINN).sum()), sensitivity=round(cl["sens"] * 100, 1),
                false_negatives=round(cl["FN"]),
                estimates={k: float(v) for k, v in est.items()},
                ci={k: [float(v[0]), float(v[1])] for k, v in ci.items()},
                printed={k: float(v) for k, v in printed.items()}, printed_lo=plo, printed_hi=phi)


def with_change(rec, main):
    rec["change"] = {k: rec["printed"][k] - main["printed"][k] for k in rec["printed"]}
    return rec


# ---- the run -------------------------------------------------------------------------------------------------------
def table_bytes(spec, rows):
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=build_strata.table_columns(spec))
    w.writeheader(); w.writerows(rows)
    return buf.getvalue().encode("utf-8")


def as_read(spec, rows):
    """The rows as the engine reads them from the written table (every value a string). The engine orders the
    areas of a cell array by np.unique(), so string and integer area codes give different orders of summation."""
    return list(csv.DictReader(io.StringIO(table_bytes(spec, rows).decode("utf-8"), newline="")))


def run(spec_path, outdir, engine_dir=None):
    spec = specmod.load(spec_path)
    lock = specmod.check_lock(spec_path, outdir if os.path.exists(specmod.lock_path(spec_path, outdir)) else None)
    sm, einfo = run_engine.load_engine(engine_dir)
    if engine_dir is None and einfo["commit"] != lock.get("engine_commit"):
        raise SensitivityError(f"engine/ is at {einfo['commit']}, the spec was locked with engine {lock.get('engine_commit')}")
    run_engine.apply_settings(sm, spec["settings"])
    pid = spec["id"]
    ep = os.path.join(outdir, f"{pid}_engine_estimates.json")
    if not os.path.exists(ep):
        raise SensitivityError(f"{ep} not found (run hub/run_engine.py first)")
    with open(ep, encoding="utf-8") as f:
        eng = json.load(f)
    _, src, res = build_strata.load_and_build(spec_path)
    if res["stop"]:
        raise SensitivityError("the build stops: " + "; ".join(res["stop"]))
    out = dict(engine=einfo, minn=sm.MINN, B=sm.B, seed=sm.SEED, python=platform.python_version(), numpy=np.__version__,
               spec_sha256=lock["spec_sha256"], outcomes={})
    files = {}
    for o in spec["outcomes"]:
        al = o["alias"]
        tp = run_engine.table_path(spec, outdir, al)
        with open(tp, "rb") as f:
            on_disk = f.read()
        if table_bytes(spec, res["tables"][al]) != on_disk:          # M1
            raise SensitivityError(f"{al}: the rebuilt stratum table differs from {os.path.basename(tp)}")
        # main analysis, checked against the engine estimates (S4)
        main = analyse(sm, as_read(spec, res["tables"][al]), al, printed(spec))
        eo = eng["outcomes"][al]
        ref = dict(eo["estimates"]); ref["prevalence"] = eo["prevalence"]
        bad = [k for k, v in main["estimates"].items() if k in ref and v != ref[k]
               and not (math.isnan(v) and math.isnan(ref[k]))]                  # M11: undefined in both with one grouping
        if bad or main["N"] != eo["N"]:
            raise SensitivityError(f"{al}: the main analysis differs from the engine estimates in {bad or ['N']}")
        main.update(tag="H1", label=MAIN_LABEL, kind="main", ci=eo["ci"], table=dict(file=os.path.basename(tp),
                    sha256=specmod.sha256_file(tp)))
        main = with_change(main, main)
        rec = dict(main=main, versions=[], not_run=[], masked_cells=False)
        versions = []
        # masking handlings (M2)
        sp = [r for r in res["stratum_period"] if r["outcome"] == al]
        hs = list(spec["masking"].get("sensitivity") or [])
        if any(r["status"] == "masked" for r in sp) and specmod.one_grouping(spec) and specmod.single_period(spec):
            rec["masked_cells"] = True                                    # M11 (D4): with one period H5 and H6 do not
            for h in hs:                                                  # apply in a design with one grouping
                rec["not_run"].append(dict(tag=h, reason=(
                    "with one period the handling equals the main analysis, since each masked area is left out"
                    if h == "H6" else "with one period every stratum would be left out, since the single period holds "
                    "the masked strata")))
            hs = []
        if any(r["status"] == "masked" for r in sp):
            rec["masked_cells"] = True
            if hs:
                tables, alog, masked_areas = masking_tables(spec, res, al, hs)
                rec["allocation"] = alog
                for h in hs:
                    versions.append((h, handling_label(spec, h, len(masked_areas)), "masking", tables[h], None))
        else:
            for h in hs:
                rec["not_run"].append(dict(tag=h, reason="no masked cells: the handling leaves the table unchanged"))
        # sensitivity_extra
        for x in spec["sensitivity_extra"]:
            if x.get("outcomes") and al not in x["outcomes"]:
                continue
            rows, xlog = extra_table(spec, src, res, al, x)
            versions.append((x["tag"], x["label"], "extra", rows, xlog))
        for tag, label, kind, rows, xlog in versions:
            p = os.path.join(outdir, f"{pid}_sens_table_{al}_{tag}.csv")
            with open(p, "wb") as f:
                f.write(table_bytes(spec, rows))
            files[f"sens_table_{al}_{tag}"] = p
            v = analyse(sm, as_read(spec, rows), al, printed(spec))
            v.update(tag=tag, label=label, kind=kind, table=dict(file=os.path.basename(p), sha256=specmod.sha256_file(p)))
            if xlog:
                v["log"] = xlog
            rec["versions"].append(with_change(v, main))
        # weighted versions (W1, W2), on the main stratum table
        for w in spec["weights"]:
            v = analyse_weighted(sm, as_read(spec, res["tables"][al]), al, w, printed(spec))
            v.update(tag=w["prefix"], label=w["label"], kind="weights",
                     table=dict(file=os.path.basename(tp), sha256=specmod.sha256_file(tp)))
            rec["versions"].append(with_change(v, main))
        out["outcomes"][al] = rec
    files.update(write_outputs(spec, out, outdir))
    return spec, out, files


def run_weighted_table(table_path, outcomes, weights, engine_dir=None, settings=None):
    """The weighted versions on a stratum table given directly (used by the golden ESS test, where the table is
    not built by the hub): {outcome: [unweighted record, weighted records...]}."""
    sm, _ = run_engine.load_engine(engine_dir)
    run_engine.apply_settings(sm, settings or specmod.DEFAULT_SETTINGS)
    rows = sm.load(table_path)
    out = {}
    for al in outcomes:
        u = analyse(sm, rows, al)
        area, sd, n, ev, p = sm.per_cell(rows, al)
        ci = sm.bootstrap(area, sd, n, p)
        cl = sm.classify(n, p, threshold=u["estimates"]["prevalence"])
        u.update(ci={k: [float(v[0]), float(v[1])] for k, v in ci.items()},
                 printed_lo={c: float(round(ci[k][0] * f, d)) for c, k, f, d in PRINTED if k in ci},
                 printed_hi={c: float(round(ci[k][1] * f, d)) for c, k, f, d in PRINTED if k in ci},
                 deff_mean=round(float(np.mean(n / n)), 3), neff_min=round(float(n.min()), 1),
                 neff_below_minn=int((n < sm.MINN).sum()), sensitivity=round(cl["sens"] * 100, 1),
                 false_negatives=round(cl["FN"]))
        recs = [u]
        for w in weights:
            recs.append(analyse_weighted(sm, rows, al, w))
        out[al] = recs
    return out


# ---- writing ----------------------------------------------------------------------------------------------------
def write_outputs(spec, out, outdir):
    pid = spec["id"]
    files = dict(json=os.path.join(outdir, f"{pid}_sensitivity.json"), csv=os.path.join(outdir, f"{pid}_sensitivity.csv"),
                 output=os.path.join(outdir, f"{pid}_sensitivity_output.txt"))
    with open(files["json"], "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    cols = ["outcome", "tag", "version", "kind", "N", "K"] + [c for c, _, _, _ in printed(spec)]       # M11
    rows = []
    for al, rec in out["outcomes"].items():
        for v in [rec["main"]] + rec["versions"]:
            rows.append(dict(outcome=al, tag=v["tag"], version=v["label"], kind=v["kind"], N=v["N"], K=v["K"], **v["printed"]))
    with open(files["csv"], "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
    A = spec["area"]["label"]
    L = [f"Sensitivity analyses | engine v{out['engine']['version']} | minn = {out['minn']} | outcomes: "
         + ", ".join(o["alias"] for o in spec["outcomes"])]
    head = ["outcome", "tag", "N", "K"] + [c for c, _, _, _ in printed(spec)]
    L.append("  ".join(f"{h:>14}" if i > 1 else f"{h:<8}" for i, h in enumerate(head)))
    for r in rows:
        L.append("  ".join(f"{r[h]!s:>14}" if i > 1 else f"{r[h]!s:<8}" for i, h in enumerate(head)))
    for al, rec in out["outcomes"].items():
        for nr in rec["not_run"]:
            L.append(f"\n{al}: {nr['tag']} not run: {nr['reason']}")
        if rec.get("allocation"):
            L.append(f"\n{al}: allocation of the masked cells: " + ", ".join(f"{k} {v}" for k, v in rec["allocation"].items()))
        for v in rec["versions"]:
            ch = {k: v["change"][k] for k in v["change"] if k != "prevalence"}
            big = max(ch, key=lambda k: abs(ch[k]))
            L.append(f"\n{al}: {v['label']} minus main analysis (percentage points): "
                     + ", ".join(f"{k} {v['change'][k]:+.2f}" for k in v["change"]))
            L.append(f"  largest absolute movement: {big} {abs(ch[big]):.2f}")
            if v.get("log"):
                L.append("  " + ", ".join(f"{k} {x}" for k, x in v["log"].items()))
    if not specmod.internal_area(spec):
        L.append(f"\n(area: {A})")
    with open(files["output"], "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(description="Sensitivity analyses of the spec, beside the main analysis")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        _, _, files = run(a.spec, a.out)
    except (SensitivityError, run_engine.EngineError, specmod.SpecError) as e:
        print(f"STOP: {e}", file=sys.stderr)
        return 1
    for k, v in files.items():
        print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
