"""
hub/derived.py: the derived quantities of SI-B that the engine does not return.

Starts from SI-2c_derived_measures_VT.py (VT package v1.9.1). Its function derive() computes, from
the stratum table and with the definitions of the ESS article and SI-B, every derived quantity that
the text, the tables and SI-B of the ESS application report beside the engine output: the specific
contextual effects stratum by stratum and the numbers that summarise them. reading() gives the
"Reading" row of ESS Table 3. The engine is imported verbatim and supplies the cells (per_cell), the
Wilson intervals (wilson_vec), the deviations with the Wilson shift (deviations), the
classification (classify), the decomposition (decompose, coefficients) and the three shares
(three_way). The quantities that the engine does not return are computed with the formulas of SI-B:
  Delta = p - EAR of the area; delta = mean of Delta over the areas of the sociodemographic
  stratum; gamma = Delta - delta; expected = EAR + delta; SE of gamma from (cases + 1)/(n + 2)
  (SI-B B.6, the ESS figure programs); the crude-level chain of SI-B B.1 (d, delta', gamma'); the
  Tjur reading of SI-B B.3(a); the Wald counts of SI-B B.6; the floor of SI-B B.3(b).

Adaptations (each change from the VT program):
  D1. The engine is the module loaded by hub/run_engine.load_engine (the pinned submodule), with the
      settings of the locked spec, in place of the copy beside the program. derive() reads it, and
      the constants SMALL and TWIN, as module globals, which run() sets before the first call.
  D2. One stratum table per outcome of the spec, with the outcome alias, in place of the two phase
      tables with the outcome over90.
  D3. Area names from the column area_label of the stratum table (VT: region). Labels of the
      sociodemographic strata from the spec: the display labels of the categories, in the order of
      the dimensions, joined by ", " (VT: SI-6_Figures/labels_sd_VT.csv, which holds the same labels).
  D4. SMALL, the size below which a stratum is left out of the ranges of the text, from
      settings.small_stratum of the spec (default 30, the ESS threshold), in place of the constant.
  D5. The most evident modifications. The rule of SI-2c takes the sociodemographic stratum with the
      largest mean squared modification component and the stratum of the same position in the other
      sex (ESS and VT: sex is the first dimension). In the hub the pair is formed over the dimension
      named in twin_dimension of the spec, which must have two categories, or by default over the
      first dimension when it has two categories (hub/spec.twin_dimension; Johan, 2026-11-20). The
      second stratum is the one with the other category of that dimension and the same categories
      of the others (TWIN, hub/spec.twin_map). When no pair is formed, TWIN is None,
      gamma_msq_twin_sd is None, and the selection holds the four of the first stratum only. The
      dimension used and its source (USER or DEFAULT) are written to the output, for the analysis
      log, and the full report says when no pair is formed. For the ESS and VT designs the rule is
      unchanged.
  D6. The validation on the ESS stratum table (option --ess, ess_validation()) is not part of this
      module. It moves to the golden ESS test (tests/golden/ess/), where it is checked against the
      ESS preprint instead of ESS v1.23.
  D7. Output: <ID>_derived.json (keyed by outcome alias in place of phase, with each cell's reading)
      and <ID>_derived_output.txt (the printed lines), in the output folder.
  D8. The run stops if the spec is not locked or was changed after locking (hub/spec.check_lock).
  D10. Strata below settings.minn (P7, Johan, 2026-11-21), by the rule of the engine (note of v1.6.2: a measure that
      counts cells applies minn, a measure that counts individuals uses every cell). SI-2c took every stratum, which
      equals the engine wherever no stratum is below minn (ESS, VT, Malmö). Here the measures that give every stratum
      the same weight use the strata with n >= minn, as decompose(), auc_std(), auc_area_ear() and three_way() of the
      engine do: p*, the EAR of each area, and so the area ARD* and the composition gap; the size-standardised
      decomposition (Delta, delta, gamma, the expected share, the floor, the reading) and every quantity that
      summarises it (the ranges of delta and gamma, the counts beyond 1.96 SE, the mean squared gamma and the stratum
      of Question 2, the most evident modifications, the correlations, the uncorrected chain std_unc_*, the crude
      chain of SI-B B.1 with delta' and gamma', and the standardised Tjur reading). Every other quantity uses every
      stratum: the shares with their Wilson intervals (cells, areas, sociodemographic strata), the crude area shares
      and their range, the deviations from the crude share of the area (the engine's Step 4), the crude Tjur reading,
      the classification of Question 6 and the diagnostics of B.0. For a stratum below minn the fields of the
      decomposition are null (cells: Delta, gamma, gamma_se, gamma_sig, expected, floor, gammaprime, dev_std_sig,
      dev_std_wald, reading) and below_minn is true; its own share, its interval, the EAR and crude share of its area,
      the shared component of its sociodemographic stratum (delta), d and the crude flags keep their values. New
      scalars: K_std, n_below_minn, N_below_minn. New identities, asserted beside the Tjur reading: p* equals the
      engine's pbar_s, the uncorrected area and within-area components equal V_A_s and V_SD_s of decompose(), and the
      coAUC*EAR of the EARs computed here equals the engine's auc_area_ear(). The tables and figures show a stratum
      below minn as hub/figures/common.MINN_RULE states.
  D9. Kept for one case that D10 cannot handle (scope D, 2026-11-21; narrowed by P7): an area in which no stratum
      reaches minn has no EAR, and a sociodemographic stratum that reaches minn in no area has no shared component, so
      the decomposition does not exist for them. The run stops with a message that names the question for the user
      (lower minn, merge categories, or leave the area out).
  D11. v1.5.0 (task item c; D2 and D3 of the plan): with one grouping (design areas or strata) the groups are the cells,
      the modification is 0 by construction and one level is held at one value. The run does not stop on D9, since no EAR
      and no shared component are reported (it stops where no group reaches minn), and the ratios and correlations that
      would divide by a variance of 0 are null (_ratio(), _corr()); in two_level they keep their values. The scalars and
      the fields of the arrays that do not exist in the design are not written (one_grouping_only()), nor are the most
      evident modifications.
Unchanged: derive() and reading(), apart from the three lines of D5 (the second stratum, the skip when it
is not defined, and gamma_msq_twin_sd), the restriction of D10 and the printed lines.

Run: python -m hub.derived --spec <spec.yaml> --out <folder>
     (after hub/build_strata.py has written the stratum tables to <folder> and the spec is locked)
"""
import argparse
import csv
import json
import os
import sys
import warnings

import numpy as np

from hub import catalogue, run_engine, spec as specmod

Z = 1.96
sm = None           # D1: the engine module, set by run()
SMALL = None        # D4: settings.small_stratum, set by run()
TWIN = None         # D5: set by run()
ONE = False         # D11: one grouping, set by run()


class DerivedError(Exception):
    """A stop with a message that names the question for the user (D9)."""


def derive(rows, outcome, region_name, sd_label):
    """All derived quantities of one table and outcome. rows: the stratum table;
    region_name: cntry -> printed name; sd_label: sd -> label."""
    area, sd, n, ev, p = sm.per_cell(rows, outcome)
    keep = n >= sm.MINN                                                     # D10: the strata of the standardised block
    sd = sd.astype(int)
    code = {}
    for r in rows:
        code[r["area"]] = r["cntry"]
    cc = np.array([code[a] for a in area])
    areas = list(dict.fromkeys(cc))                     # in area order
    sds = sorted(set(sd.tolist()))
    no_a = [c for c in areas if not keep[cc == c].any()]
    no_s = [s for s in sds if not keep[sd == s].any()]
    if ONE:                                       # D11: with one grouping a group below minn leaves the standardised block
        no_a = no_s = []
        if not keep.any():
            raise DerivedError(f"{outcome}: no group has {sm.MINN} or more individuals (settings.minn {sm.MINN}). Question "
                               f"for the user: lower settings.minn, or merge categories?")
    if no_a or no_s:                                                                             # D9
        what = []
        if no_a:
            what.append(f"{len(no_a)} {'area has' if len(no_a) == 1 else 'areas have'} no stratum of {sm.MINN} or more individuals "
                        f"({', '.join(str(region_name(c)) for c in no_a)}), so no EAR")
        if no_s:
            what.append(f"{len(no_s)} sociodemographic {'stratum reaches' if len(no_s) == 1 else 'strata reach'} {sm.MINN} individuals in "
                        f"no area ({', '.join(sd_label(s) for s in no_s)}), so no shared stratum ARD component")
        raise DerivedError(
            f"{outcome}: " + "; ".join(what) + f" (settings.minn {sm.MINN}). The engine leaves strata below minn out of the "
            f"measures that give every stratum the same weight, and the size-standardised decomposition does not exist "
            f"there. Question for the user: lower settings.minn (minn = 1 puts every stratum in every measure, at the cost "
            f"of binomial noise), merge categories, or leave the area out?")
    K = len(p); N = n.sum(); C = ev.sum(); prev = C / N
    Ks = int(keep.sum())
    lo, hi = sm.wilson_vec(ev, n)
    # regions: crude share (every stratum), EAR (plain mean of the region's stratum proportions with n >= minn, D10)
    crude = {c: ev[cc == c].sum() / n[cc == c].sum() for c in areas}
    ear = {c: p[(cc == c) & keep].mean() for c in areas}
    pstar = p[keep].mean()                               # p*, the plain mean of the K_std stratum proportions (D10)
    pstar_ear = float(np.mean(list(ear.values())))       # mean of the region levels (= p* in a complete design)
    EAR = np.array([ear[c] for c in cc]); CR = np.array([crude[c] for c in cc])
    Delta = p - EAR; d = p - CR
    delta = {s: Delta[(sd == s) & keep].mean() for s in sds}; deltap = {s: d[(sd == s) & keep].mean() for s in sds}
    DEL = np.array([delta[s] for s in sd]); DELP = np.array([deltap[s] for s in sd])
    gamma = Delta - DEL; gammap = d - DELP
    expected = EAR + DEL
    pa = (ev + 1) / (n + 2); se_g = np.sqrt(pa * (1 - pa) / n)
    g_sig = (np.abs(gamma) > Z * se_g) & keep
    # deviations: Wilson shift (engine rule, SI-B B.6) and Wald, crude and standardised references
    sig_w_std = ((lo - EAR > 0) | (hi - EAR < 0)) & keep
    _dev, _dlo, _dhi, sig_w_crude = sm.deviations(area, n, ev)
    se_wald = np.sqrt(p * (1 - p) / n)
    sig_wald_std = (np.abs(Delta) > Z * se_wald) & keep
    sig_wald_crude = np.abs(d) > Z * se_wald
    big = n >= SMALL
    floor = (expected < 0) & keep
    gk, Dk, sdk, cck, EARk = gamma[keep], Delta[keep], sd[keep], cc[keep], EAR[keep]
    out = {}
    S = out.setdefault("scalars", {})
    S.update(N=float(N), cases=float(C), prevalence=float(prev), K=int(K), n_regions=len(areas), n_sd=len(sds),
             pstar=float(pstar), pstar_mean_of_ears=float(pstar_ear), median_n=float(np.median(n)), min_n=float(n.min()),
             max_n=float(n.max()), n_lt30=int((~big).sum()), n_lt10=int((n < 10).sum()), cells_p0=int((ev == 0).sum()),
             K_ge30=int(big.sum()), K_std=Ks, n_below_minn=int(K - Ks), N_below_minn=float(n[~keep].sum()))
    # ---- Question 1: ranges ------------------------------------------------------------------------
    rc = sorted(areas, key=lambda c: crude[c])
    S.update(crude_min=float(crude[rc[0]]), crude_min_region=rc[0], crude_max=float(crude[rc[-1]]), crude_max_region=rc[-1])
    sd_p = {s: ev[sd == s].sum() / n[sd == s].sum() for s in sds}
    rs = sorted(sds, key=lambda s: sd_p[s])
    S.update(sd_pooled_min=float(sd_p[rs[0]]), sd_pooled_min_sd=int(rs[0]), sd_pooled_max=float(sd_p[rs[-1]]), sd_pooled_max_sd=int(rs[-1]))
    ib = np.where(big)[0]
    imin, imax = ib[np.argmin(p[ib])], ib[np.argmax(p[ib])]
    S.update(cell_ge30_min=float(p[imin]), cell_ge30_min_region=cc[imin], cell_ge30_min_sd=int(sd[imin]),
             cell_ge30_max=float(p[imax]), cell_ge30_max_region=cc[imax], cell_ge30_max_sd=int(sd[imax]))
    imin_all = int(np.argmin(p)); S.update(cell_min=float(p[imin_all]), cell_min_lo=float(lo[imin_all]), cell_min_hi=float(hi[imin_all]),
                                           cell_min_n=float(n[imin_all]), cell_min_cases=float(ev[imin_all]),
                                           cell_min_region=cc[imin_all], cell_min_sd=int(sd[imin_all]))
    # ---- Question 2: level, standardisation ------------------------------------------------------
    gap = {c: ear[c] - crude[c] for c in areas}
    up = [c for c in areas if gap[c] > 0]; dn = [c for c in areas if gap[c] < 0]
    cu = max(up, key=lambda c: gap[c]) if up else None; cd = min(dn, key=lambda c: gap[c]) if dn else None
    S.update(n_raised=len(up), n_lowered=len(dn), raised_max=float(gap[cu]) if cu else None, raised_max_region=cu,
             lowered_max=float(gap[cd]) if cd else None, lowered_max_region=cd, mean_gap=float(np.mean(list(gap.values()))))
    re_ = sorted(areas, key=lambda c: ear[c])
    S.update(ear_min=float(ear[re_[0]]), ear_min_region=re_[0], ear_max=float(ear[re_[-1]]), ear_max_region=re_[-1],
             ard_min=float(ear[re_[0]] - pstar), ard_max=float(ear[re_[-1]] - pstar))
    rd = sorted(sds, key=lambda s: delta[s])
    S.update(delta_min=float(delta[rd[0]]), delta_min_sd=int(rd[0]), delta_max=float(delta[rd[-1]]), delta_max_sd=int(rd[-1]))
    # range of Delta in the stratum with the largest common ARD, strata with n >= 30 (and n >= minn, D10)
    m = (sd == rd[-1]) & big & keep
    if m.any():
        jm, jM = np.where(m)[0][np.argmin(Delta[m])], np.where(m)[0][np.argmax(Delta[m])]
        S.update(Delta_topsd_min=float(Delta[jm]), Delta_topsd_min_region=cc[jm], Delta_topsd_max=float(Delta[jM]), Delta_topsd_max_region=cc[jM])
    else:                                                                           # D10: none large enough (R13: null)
        S.update(Delta_topsd_min=None, Delta_topsd_min_region=None, Delta_topsd_max=None, Delta_topsd_max_region=None)
    # ---- modification (strata with n >= minn, D10) ----------------------------------------------------
    S.update(gamma_sig=int(g_sig.sum()), gamma_sig_chance=float(0.05 * Ks), gamma_min=float(gk.min()), gamma_max=float(gk.max()),
             floor_cells=int(floor.sum()), floor_share_Vcmi=_ratio((gamma[floor] ** 2).sum(), (gk ** 2).sum()),   # D11
             n_regions_ear_below_mindelta=int(sum(ear[c] < -delta[rd[0]] for c in areas)),
             gamma_rowmean_absmax=float(max(abs(gk[cck == c].mean()) for c in areas)),
             gamma_rowmean_absmax_region=max(areas, key=lambda c: abs(gk[cck == c].mean())),
             gamma_colmean_absmax=float(max(abs(gk[sdk == s].mean()) for s in sds)))
    msq = {s: float(np.mean(gk[sdk == s] ** 2)) for s in sds}
    stop = max(sds, key=lambda s: msq[s])
    msk = sdk == stop
    S.update(gamma_msq_top_sd=int(stop), gamma_msq_top=msq[stop],
             gamma_ear_corr_top_sd=_corr(EARk[msk], gk[msk]) if msk.sum() > 1 else None,                    # D11
             gamma_ear_corr_all=_corr(EARk, gk))
    # most evident modifications (stated rule, built to reproduce the editorial selection of the ESS text, which
    # names the modifications of the strata aged 60 or over with income difficulties, women and men): the sex-age
    # stratum with the largest modification variance and the stratum of the same position in the other sex; in
    # each, the modifications beyond 1.96 SE in strata with n >= 30, ordered by |gamma|, four in the first and two
    # in the second
    twin = TWIN[stop] if TWIN else None   # D5
    top = []
    for s_, k_ in ((stop, 4), (twin, 2)):
        if s_ is None:
            continue
        cand = [i for i in range(K) if g_sig[i] and big[i] and sd[i] == s_]
        top += sorted(cand, key=lambda i: -abs(gamma[i]))[:k_]
    S.update(gamma_msq_twin_sd=None if twin is None else int(twin))
    out["top_modifications"] = [dict(region=cc[i], sd=int(sd[i]), gamma=float(gamma[i]), se=float(se_g[i]), n=float(n[i])) for i in top]
    # ---- deviations: significance counts --------------------------------------------------------
    S.update(dev_std_wilson=int(sig_w_std.sum()), dev_std_wald=int(sig_wald_std.sum()),
             dev_crude_wilson=int(sig_w_crude.sum()), dev_crude_wald=int(sig_wald_crude.sum()),
             dev_std_wilson_ge30=int((sig_w_std & big).sum()), dev_crude_wilson_ge30=int((sig_w_crude & big).sum()))
    # ---- crude-level chain (SI-B B.1), on the strata with n >= minn (D10) --------------------------
    Vb = np.mean((p[keep] - pstar) ** 2)                         # between-stratum variance, standardised, uncorrected
    vC = np.mean((CR[keep] - pstar) ** 2); vG = np.mean(DELP[keep] ** 2); vM = np.mean(gammap[keep] ** 2)
    vCs = np.mean((EARk - pstar) ** 2); vGs = np.mean(DEL[keep] ** 2); vMs = np.mean(gk ** 2)
    S.update(crude_chain_country=_ratio(vC, Vb), crude_chain_common=_ratio(vG, Vb), crude_chain_mod=_ratio(vM, Vb),     # D11
             crude_chain_sum=_ratio(vC + vG + vM, Vb),
             std_unc_cci=_ratio(vCs, Vb), std_unc_g=_ratio(vGs, Vb), std_unc_cmi=_ratio(vMs, Vb), std_unc_sum=_ratio(vCs + vGs + vMs, Vb),
             corr_gammaprime_gamma=_corr(gammap[keep], gk), mean_deltaprime=float(np.mean(list(deltap.values()))))
    out["gammaprime_mean"] = {c: float(gammap[(cc == c) & keep].mean()) for c in areas}
    # ---- Tjur reading of the VPC (SI-B B.3a): crude on every stratum, standardised on n >= minn (D10) -------
    for lab, w, pp in (("crude", n / N, p), ("std", np.full(Ks, 1.0 / Ks), p[keep])):
        pb = (w * pp).sum()
        rc_ = (w * pp * pp).sum() / pb; rn_ = (w * pp * (1 - pp)).sum() / (1 - pb)
        S.update(**{f"tjur_{lab}_cases": float(rc_), f"tjur_{lab}_noncases": float(rn_), f"tjur_{lab}_diff": float(rc_ - rn_)})
    dcmp = sm.decompose(area, n, p); cf = sm.coefficients(dcmp)
    assert abs(S["tjur_crude_diff"] - cf["VPC_ASD"]) < 1e-12 and abs(S["tjur_std_diff"] - cf["VPC_ASD_s"]) < 1e-12
    # D10: the identities of the standardised block with the engine
    assert dcmp["K_std"] == Ks and abs(pstar - dcmp["pbar_s"]) < 1e-12, "p* and K_std differ from the engine"
    assert abs(vCs - dcmp["V_A_s"]) < 1e-12 and abs(vGs + vMs - dcmp["V_SD_s"]) < 1e-12, "the decomposition differs from the engine"
    assert ONE or abs(sm.auc(np.ones(len(areas)), np.array([ear[c] for c in areas])) - sm.auc_area_ear(area, n, p)) < 1e-12, \
        "the EARs differ from those of the engine's coAUC*EAR"                   # D11: no EAR with one grouping
    S.update(VPC_ASD_noise=float(cf["VPC_ASD_s"] - cf["VPC_ASD_c"]), VPC_A_crude=float(cf["VPC_A"]), VPC_ASD_crude=float(cf["VPC_ASD"]),
             VPC_A_std_unc=float(cf["VPC_A_s"]), VPC_ASD_std_unc=float(cf["VPC_ASD_s"]), VPC_A_std_c=float(cf["VPC_A_c"]),
             VPC_ASD_std_c=float(cf["VPC_ASD_c"]), VPC_SD_std_c=float(cf["VPC_SD_c"]))
    # ---- classification at the prevalence threshold (Question 6), every stratum ---------------------
    cl = sm.classify(n, p, prev)
    S.update(flag_n=int(cl["n_flag"]), flag_share_individuals=float((cl["TP"] + cl["FP"]) / N), sens=float(cl["sens"]),
             spec=float(cl["spec"]), ppv=float(cl["ppv"]), FN=float(cl["FN"]), FP=float(cl["FP"]), TP=float(cl["TP"]), TN=float(cl["TN"]),
             FN_share=float(cl["FN"] / C), FP_share=float(cl["FP"] / (N - C)), noncases=float(N - C))
    # ---- arrays ---------------------------------------------------------------------------------
    nul = lambda i, x: x if keep[i] else None                                      # D10: null below minn
    out["regions"] = [dict(cntry=c, region=region_name(c), n=float(n[cc == c].sum()), cases=float(ev[cc == c].sum()),
                           p=float(crude[c]), p_lo=float(sm.wilson(ev[cc == c].sum(), n[cc == c].sum())[0]),
                           p_hi=float(sm.wilson(ev[cc == c].sum(), n[cc == c].sum())[1]), EAR=float(ear[c]), gap=float(gap[c]),
                           ARD=float(ear[c] - pstar), K=int((cc == c).sum()), K_std=int(((cc == c) & keep).sum()),
                           gammaprime_mean=float(gammap[(cc == c) & keep].mean()),
                           gamma_mean=float(gk[cck == c].mean())) for c in areas]
    out["sd"] = [dict(sd=int(s), label=sd_label(s), n=float(n[sd == s].sum()), cases=float(ev[sd == s].sum()), p=float(sd_p[s]),
                      p_lo=float(sm.wilson(ev[sd == s].sum(), n[sd == s].sum())[0]), p_hi=float(sm.wilson(ev[sd == s].sum(), n[sd == s].sum())[1]),
                      delta=float(delta[s]), deltaprime=float(deltap[s]), n_regions=int((sd == s).sum()), n_std=int(((sd == s) & keep).sum()),
                      n_Delta_neg=int((Dk[sdk == s] < 0).sum()), n_Delta_pos=int((Dk[sdk == s] > 0).sum()),
                      n_Delta_neg_ge30=int(((Delta < 0) & (sd == s) & big & keep).sum()), n_Delta_pos_ge30=int(((Delta > 0) & (sd == s) & big & keep).sum()),
                      n_ge30=int(((sd == s) & big).sum()), gamma_msq=msq[s], gamma_sig=int((g_sig & (sd == s)).sum()),
                      floor_cells=int((floor & (sd == s)).sum())) for s in sds]
    out["cells"] = [dict(cntry=cc[i], region=region_name(cc[i]), area=str(area[i]), sd=int(sd[i]), n=float(n[i]), cases=float(ev[i]),
                         p=float(p[i]), p_lo=float(lo[i]), p_hi=float(hi[i]), EAR=float(EAR[i]), crude=float(CR[i]),
                         Delta=nul(i, float(Delta[i])), d=float(d[i]), delta=float(DEL[i]), gamma=nul(i, float(gamma[i])),
                         gamma_se=nul(i, float(se_g[i])), gamma_sig=nul(i, bool(g_sig[i])), expected=nul(i, float(expected[i])),
                         floor=nul(i, bool(floor[i])), gammaprime=nul(i, float(gammap[i])),
                         dev_std_sig=nul(i, bool(sig_w_std[i])), dev_crude_sig=bool(sig_w_crude[i]),
                         dev_std_wald=nul(i, bool(sig_wald_std[i])), dev_crude_wald=bool(sig_wald_crude[i]),
                         below_minn=bool(not keep[i])) for i in range(K)]
    return out


def _ratio(a, b):
    """D11: a / b as float, None where b is 0 (with one grouping the modification and the area level are 0)."""
    return None if b == 0 else float(a / b)


def _corr(x, y):
    """D11: the correlation of numpy, None where either has no variance (with one grouping gamma is 0 everywhere)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 2 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return None
    return float(np.corrcoef(x, y)[0, 1])


def one_grouping_only(spec, d):
    """D11: the scalars and the fields of the arrays that exist in a design with one grouping (hub/catalogue.py NOT_IN,
    ARRAY_FIELDS_TWO_LEVEL); the most evident modifications do not exist there."""
    from hub.build_results import DNAME
    dz = specmod.design(spec)
    d["scalars"] = {k: v for k, v in d["scalars"].items() if catalogue.in_design(f"xx.d.{DNAME.get(k, k)}", dz)}
    for arr in ("regions", "sd", "cells"):
        d[arr] = [{k: v for k, v in r.items() if k not in catalogue.ARRAY_FIELDS_TWO_LEVEL} for r in d[arr]]
    d["top_modifications"] = []
    d.pop("gammaprime_mean", None)
    return d


def reading(c):
    """The 'Reading' row of ESS Table 3, by the rule the ESS readings follow: a negative expected share is the
    floor; a modification within 1.96 SE is almost no modification; otherwise the sign of gamma against the sign
    of the common ARD says whether the region widens or narrows the common difference. A stratum below minn has no
    reading (D10)."""
    if c.get("below_minn"):
        return None
    if c["expected"] < 0:
        return "Floor: the share cannot fall further"
    if not c["gamma_sig"]:
        return "Almost no modification"
    return "Widens the common difference" if np.sign(c["gamma"]) == np.sign(c["delta"]) else "Narrows the common difference"


def sd_labels(spec):
    """D3: label of each strata_sociodem_id from the display labels of the spec."""
    out = {}
    for labs, v in specmod.sociodem_index(spec).items():
        disp = []
        for d, lab in zip(spec["sociodemographic"], labs):
            c = [c for c in d["categories"] if c["label"] == lab][0]
            disp.append(str(c.get("display", c["label"])))
        out[v["sd"]] = ", ".join(disp)
    return out


def run(spec_path, outdir, engine_dir=None):
    global sm, SMALL, TWIN, ONE
    spec = specmod.load(spec_path)
    lock = specmod.check_lock(spec_path, outdir if os.path.exists(specmod.lock_path(spec_path, outdir)) else None)   # D8
    sm, einfo = run_engine.load_engine(engine_dir)
    if engine_dir is None and einfo["commit"] != lock.get("engine_commit"):
        raise run_engine.EngineError(f"engine/ is at {einfo['commit']}, the spec was locked with engine {lock.get('engine_commit')}")
    run_engine.apply_settings(sm, spec["settings"])
    SMALL = int(spec["settings"]["small_stratum"])
    TWIN = specmod.twin_map(spec)
    ONE = specmod.one_grouping(spec)                                                                    # D11
    tw_name, tw_source = specmod.twin_dimension(spec)
    labels = sd_labels(spec)
    res = {"engine": einfo, "small_n": SMALL, "spec_sha256": lock["spec_sha256"],
           "twin_dimension": dict(name=tw_name, source=tw_source, pair_formed=tw_name is not None), "outcomes": {}}
    L = [f"Derived quantities (SI-B), engine v{einfo['version']} functions."]
    for o in spec["outcomes"]:
        al = o["alias"]
        with open(run_engine.table_path(spec, outdir, al), encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        names = {r["cntry"]: r["area_label"] for r in rows}
        with np.errstate(invalid="ignore", divide="ignore"), warnings.catch_warnings():
            if ONE:                                   # D11: a group below minn has no EAR, which is not written
                warnings.simplefilter("ignore", RuntimeWarning)
            d = derive(rows, al, lambda c: names[c], lambda s: labels[s])
        for c in d["cells"]:
            c["reading"] = reading(c)
        if ONE:                                                                                         # D11
            d = one_grouping_only(spec, d)
        res["outcomes"][al] = d
        S = d["scalars"]
        L.append(f"\n######## {al}")
        for k, v in S.items():
            L.append(f"  {k:36} {v}")
        L.append("  most evident modifications (the stratum with the largest modification variance and its counterpart in the other")
        L.append(f"  category of the twin dimension, {tw_name or 'none: no pair formed'} ({tw_source}); |gamma| > 1.96 SE, "
                 f"n >= small_stratum; four and two largest |gamma|):")
        for t in d["top_modifications"]:
            L.append(f"    {names[t['region']]} {labels[t['sd']]}: {100*t['gamma']:+.2f} points (SE {100*t['se']:.2f}, n = {t['n']:.0f})")
    os.makedirs(outdir, exist_ok=True)
    pid = spec["id"]
    files = dict(output=os.path.join(outdir, f"{pid}_derived_output.txt"), derived=os.path.join(outdir, f"{pid}_derived.json"))
    with open(files["output"], "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    with open(files["derived"], "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False)
    return spec, res, files


def main(argv=None):
    ap = argparse.ArgumentParser(description="Derived quantities of SI-B on the stratum table of each outcome")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    try:
        _, _, files = run(a.spec, a.out)
    except (run_engine.EngineError, specmod.SpecError, DerivedError) as e:
        print(f"STOP: {e}", file=sys.stderr)
        return 1
    for k, v in files.items():
        print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
