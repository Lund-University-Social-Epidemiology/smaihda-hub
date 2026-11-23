"""
Golden ESS test (b): the derived measures of the hub (hub/derived.py, with the pinned engine) reproduce the numbers of
the text of the ESS preprint, version 2 (build prompt, step 3, test 2b).

The starting point is SI-2c_ESS_validation.txt of the VT package v1.9.1, which checked 78 numbers against ESS v1.23
(adaptation D6 of hub/derived.py). Each number is checked here against the place where the preprint states it: the main
text (Sections 2.2 to 4), Tables 3 and 6, the captions of Figures 2 and 3a, and S2 Text (formerly SI-B; S4 Text is the
former SI-D). Outcome: poor or very poor self-rated health (salud_mala). A number is reproduced when the hub's value,
rounded as the preprint prints it, equals it. The pair of the most evident modifications is formed over sex, the first
dimension (rule D5, source DEFAULT).

Numbers that differ between ESS v1.23 and the preprint (DIFFERENCES below, printed with the result). The places in
v1.23 are those named by the labels of SI-2c_ESS_validation.txt; the text of v1.23 itself is not among the inputs of the
build. No derived number changed its value: some moved, some are worded differently, and two left the text. The engine
numbers of the text (the VPC*, coAUC*, coAUC, CCI, G and CMI with their intervals, Table 6) are not derived measures:
test (a), test_programs.py, checks them through the published outputs of the ESS programs that print them. Between
v1.23 (engine v1.8.0) and the preprint (v1.10.0) the engine changed some of them, through the correction of v1.8.1
(SI-2d_ESS_engine_check_output.txt of the VT package v1.9.1 lists every changed line); the last entry of DIFFERENCES
gives those that change at the precision of Table 6.

The ESS stratum table is read from SMAIHDA_ESS_TABLE (or --table), as in test_weighted.py; without it the test is
skipped and says why.

Run: SMAIHDA_ESS_TABLE=<path> python tests/golden/ess/test_derived.py
Exit status: 0 passed, 1 failed, 77 skipped.
"""
import argparse
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
from hub import derived, run_engine, spec as specmod  # noqa: E402
from tests.golden.ess.test_weighted import ESS_TABLE_SHA256, SKIP, SKIP_REASON  # noqa: E402

LABELS = os.path.join(ROOT, "tests", "golden", "ess", "reference", "SI-6_Figures", "labels_sd_A.csv")
SMALL = 30                     # the ESS threshold for the figures and the ranges of the text (Section 2.2)
DIFFERENCES = [
    ("Floor share of the modification variance", "v1.23, as SI-2c labels it: 'at most 6' (Section 2.3)",
     "preprint: 'about 6%' (Section 2.3.2, Question 2), '6%' (Table 3 note; S2 Text B.3)", "wording; value unchanged"),
    ("40.9%, Croatia, women aged 60 or over with income difficulties",
     "v1.23, as SI-2c labels it: the largest prevalence of the C-SD strata with 30 or more individuals (Q1)",
     "preprint: the observed prevalence of Croatia in Figure 2 (n = 279)",
     "the text no longer names the largest stratum; the same cell, value unchanged"),
    ("+7.3 points Denmark, -3.4 points Bulgaria",
     "v1.23, as SI-2c labels it: the largest rise and the largest fall by standardisation (Q2)",
     "preprint: the composition gaps of Denmark and Bulgaria (S2 Text B.1 and Figure S1); the main text gives only the "
     "counts, 16 raised and eight lowered (Question 1)", "moved; values unchanged"),
    ("VPC* of the C-SD strata uncorrected 11.1%, VPC of the C-SD strata crude 9.8%",
     "v1.23, as SI-2c labels it: the note of Table 4", "preprint: S2 Text B.3, as the two differences of the Tjur reading",
     "moved; values unchanged"),
    ("VPC* of the country uncorrected 1.0%, VPC of the country crude 1.0%",
     "v1.23, as SI-2c labels it: the note of Table 4", "preprint: not stated (the note of Table 4 gives the formulas only)",
     "left the text; not checked"),
    ("EAR range, country ARD* range, shared stratum ARD range, the stratum ARD of the top stratum",
     "v1.23, as SI-2c labels them: Q2", "preprint: Question 1 (ARD ranges) and Question 2 (the stratum ARD)",
     "the split of Questions 1 and 2 of the preprint; values unchanged"),
    ("Numbers of the preprint not among the 78 of SI-2c", "",
     "the spans of 26.6 and 12.1 points (Question 1), 96 strata below and 75 of 94 above the EAR (Question 2), 18 "
     "strata without a case (Section 2.4), the Table 3 and Figure 2 terms of Greece, Sweden and Croatia, 23 of 24 "
     "countries beyond 11.2 points (Section 4.1)", "checked here"),
    ("Engine numbers (not derived measures; test (a))",
     "v1.23, engine v1.8.0: VPC* of the C-SD strata, poor health, upper limit 11.19; CCI, poor health, 8.97 "
     "(7.75 to 10.45); VPC* of the C-SD strata, fair or worse health, lower limit 21.89",
     "preprint, engine v1.10.0 (Table 6): 11.20; 9.0 (7.8 to 10.5); 21.90",
     "the correction of the noise term of the standardised between-area component in engine v1.8.1, which moves the "
     "corrected VPC* and the CCI, G and CMI shares slightly; no derived number of the text moves"),
]


def ess_spec():
    """The sociodemographic dimensions of the ESS design (sex, age, financial situation; strata_sociodem_id 1 to 16
    with sex first), for the twin map of rule D5."""
    with open(LABELS, encoding="utf-8") as f:
        lab = {int(r["sd_A"]): r["label"] for r in csv.DictReader(f)}
    dims = [dict(name="sex", categories=[dict(label="Men"), dict(label="Women")]),
            dict(name="age4", categories=[dict(label=x) for x in ("15-29", "30-44", "45-59", "60+")]),
            dict(name="inc2", categories=[dict(label="no difficulty"), dict(label="difficulty")])]
    return dict(sociodemographic=dims), lab


def checks(o, lab):
    S, P = o["scalars"], lambda x: 100 * x
    G = {r["cntry"]: r for r in o["regions"]}
    SD = {r["sd"]: r for r in o["sd"]}
    cell = {(c["cntry"], c["sd"]): c for c in o["cells"]}
    lo, hi = S["delta_min_sd"], S["delta_max_sd"]
    under45_nodiff = [s for s, t in lab.items() if any(a in t for a in ("15-29", "30-44")) and "no difficulty" in t]
    over60 = [s for s, t in lab.items() if "60" in t]
    beyond = 0
    for c3 in G:
        ps = [c["p"] for c in o["cells"] if c["cntry"] == c3 and c["n"] >= SMALL]
        beyond += (max(ps) - min(ps)) > (S["crude_max"] - S["crude_min"])
    C = [  # (where in the preprint, quantity, printed value, hub value, decimals)
        ("Sec 2.2", "C-SD strata with fewer than 30 individuals", 13, S["n_lt30"], 0),
        ("Sec 2.2", "C-SD strata with fewer than 10 individuals ('none')", 0, S["n_lt10"], 0),
        ("Sec 2.2", "median stratum size", 335, S["median_n"], 0),
        ("Sec 2.4", "strata without a case", 18, S["cells_p0"], 0),
        ("Sec 2.4; Table 3", "Wilson upper limit, Greek men aged 15-29 without income difficulties (%)", 2.1,
         P(cell[("GR", lo)]["p_hi"]), 1),
        ("Sec 2.4", "  ... their number (179)", 179, cell[("GR", lo)]["n"], 0),
        ("Sec 3; Table 6; Fig 2; Table 3", "EU reference p* (%)", 9.0, P(S["pstar"]), 1),
        ("Sec 3, Q1; Abstract", "crude country minimum, Greece (%)", 3.8, P(S["crude_min"]), 1),
        ("Sec 3, Q1; Abstract", "crude country maximum, Latvia (%)", 15.0, P(S["crude_max"]), 1),
        ("Sec 3, Q1", "  ... the two countries are GR and LV (1 = yes)", 1,
         int((S["crude_min_region"], S["crude_max_region"]) == ("GR", "LV")), 0),
        ("Sec 4.1", "points between the highest and the lowest national average", 11.2, P(S["crude_max"] - S["crude_min"]), 1),
        ("Sec 4.1", "countries whose strata of 30 or more differ by more than that", 23, beyond, 0),
        ("Sec 3, Q1", "countries raised by standardisation", 16, S["n_raised"], 0),
        ("Sec 3, Q1", "countries lowered by standardisation ('eight')", 8, S["n_lowered"], 0),
        ("Sec 3, Q1", "country EAR minimum, Greece (%)", 2.9, P(S["ear_min"]), 1),
        ("Sec 3, Q1", "country EAR maximum, Germany (%)", 15.0, P(S["ear_max"]), 1),
        ("Sec 3, Q1", "  ... the two countries are GR and DE (1 = yes)", 1,
         int((S["ear_min_region"], S["ear_max_region"]) == ("GR", "DE")), 0),
        ("Sec 3, Q1; Sec 4", "SD strata pooled, minimum (%), men 15-29 without difficulty", 1.2, P(S["sd_pooled_min"]), 1),
        ("Sec 3, Q1; Sec 4", "SD strata pooled, maximum (%), women 60+ with difficulty", 28.3, P(S["sd_pooled_max"]), 1),
        ("Sec 3, Q1", "  ... the two strata are sd 1 and sd 16 (1 = yes)", 1,
         int((S["sd_pooled_min_sd"], S["sd_pooled_max_sd"]) == (1, 16)), 0),
        ("Sec 3, Q1; Table 6", "shared stratum ARD component, minimum (points)", -7.8, P(S["delta_min"]), 1),
        ("Sec 3, Q1; Table 6; Fig 2", "shared stratum ARD component, maximum (points)", 18.8, P(S["delta_max"]), 1),
        ("Sec 3, Q1", "  ... their span (points)", 26.6, P(S["delta_max"] - S["delta_min"]), 1),
        ("Sec 3, Q1; Table 6", "country ARD*, minimum, Greece (points)", -6.2, P(S["ard_min"]), 1),
        ("Sec 3, Q1; Table 6", "country ARD*, maximum, Germany (points)", 6.0, P(S["ard_max"]), 1),
        ("Sec 3, Q1", "  ... their span (points)", 12.1, P(S["ard_max"] - S["ard_min"]), 1),
        ("Sec 3, Q2", "Sweden above the pooled tick, men 15-29 without difficulty (points)", 0.6,
         P(cell[("SE", lo)]["p"] - SD[lo]["p"]), 1),
        ("Sec 3, Q2", "Sweden below the pooled tick, women 60+ with difficulty (points)", -15.5,
         P(cell[("SE", hi)]["p"] - SD[hi]["p"]), 1),
        ("Sec 3, Q2", "Croatia above the pooled tick, men 15-29 without difficulty (points)", 0.2,
         P(cell[("HR", lo)]["p"] - SD[lo]["p"]), 1),
        ("Sec 3, Q2", "Croatia above the pooled tick, women 60+ with difficulty (points)", 12.5,
         P(cell[("HR", hi)]["p"] - SD[hi]["p"]), 1),
        ("Sec 3, Q2", "strata under 45 without income difficulties", 96, sum(SD[s]["n_regions"] for s in under45_nodiff), 0),
        ("Sec 3, Q2", "  ... below the EAR of their country ('all 96')", 96, sum(SD[s]["n_Delta_neg"] for s in under45_nodiff), 0),
        ("Sec 3, Q2", "strata aged 60 or over with 30 or more respondents", 94, sum(SD[s]["n_ge30"] for s in over60), 0),
        ("Sec 3, Q2", "  ... above the EAR of their country", 75, sum(SD[s]["n_Delta_pos_ge30"] for s in over60), 0),
        ("Sec 3, Q2", "stratum ARD, women 60+ with difficulty, minimum, Sweden (points)", 3.7, P(S["Delta_topsd_min"]), 1),
        ("Sec 3, Q2", "stratum ARD, women 60+ with difficulty, maximum, Croatia (points)", 28.4, P(S["Delta_topsd_max"]), 1),
        ("Sec 3, Q2", "  ... the two countries are SE and HR (1 = yes)", 1,
         int((S["Delta_topsd_min_region"], S["Delta_topsd_max_region"]) == ("SE", "HR")), 0),
        ("Sec 3, Q2; Table 6", "modifications more than 1.96 SE from zero", 167, S["gamma_sig"], 0),
        ("Sec 2.3.2; Sec 3, Q2; Table 6", "expected by chance ('about 19', 'some 19')", 19, S["gamma_sig_chance"], 0),
        ("Sec 2.3.2; Table 3; S2 B.3", "strata at the floor of the scale", 43, S["floor_cells"], 0),
        ("Sec 2.3.2; Table 3; S2 B.3", "their share of the modification variance ('about 6%', '6%')", 6, P(S["floor_share_Vcmi"]), 0),
        ("S2 B.3", "countries with an EAR below 7.8% ('nine')", 9, S["n_regions_ear_below_mindelta"], 0),
        ("Sec 3, Q6; Table 6", "strata classified as high risk", 154, S["flag_n"], 0),
        ("Sec 3, Q6", "share of the respondents in them (%)", 34, P(S["flag_share_individuals"]), 0),
        ("Sec 3, Q6", "false negatives (cases)", 3318, S["FN"], 0),
        ("Sec 3, Q6", "cases", 13256, S["cases"], 0),
        ("Sec 3, Q6", "false positives (non-cases)", 48668, S["FP"], 0),
        ("Sec 3, Q6", "non-cases", 157937, S["noncases"], 0),
        ("Sec 3, Q6; Table 6", "false negatives (%)", 25.0, P(S["FN_share"]), 1),
        ("Sec 3, Q6; Table 6", "false positives (%)", 30.8, P(S["FP_share"]), 1),
        ("S2 B.1", "mean composition gap (points)", 1.0, P(S["mean_deltaprime"]), 1),
        ("S2 B.1", "mean gamma', Denmark (points)", 6.3, P(o["gammaprime_mean"]["DK"]), 1),
        ("S2 B.1", "mean gamma', Sweden (points)", 3.4, P(o["gammaprime_mean"]["SE"]), 1),
        ("S2 B.1", "mean gamma', Bulgaria (points)", -4.4, P(o["gammaprime_mean"]["BG"]), 1),
        ("S2 B.1; Fig S1", "composition gap, Denmark (points)", 7.3, P(G["DK"]["gap"]), 1),
        ("S2 B.1", "composition gap, Sweden (points)", 4.5, P(G["SE"]["gap"]), 1),
        ("S2 B.1; Fig S1", "composition gap, Bulgaria (points)", -3.4, P(G["BG"]["gap"]), 1),
        ("S2 B.1", "crude chain, sum (%)", 111.1, P(S["crude_chain_sum"]), 1),
        ("S2 B.1", "crude chain, country (%)", 10.5, P(S["crude_chain_country"]), 1),
        ("S2 B.1", "crude chain, common (%)", 76.2, P(S["crude_chain_common"]), 1),
        ("S2 B.1", "crude chain, modification (%)", 24.3, P(S["crude_chain_mod"]), 1),
        ("S2 B.1", "standardised uncorrected CCI (%)", 8.8, P(S["std_unc_cci"]), 1),
        ("S2 B.1", "standardised uncorrected G (%)", 75.1, P(S["std_unc_g"]), 1),
        ("S2 B.1", "standardised uncorrected CMI (%)", 16.1, P(S["std_unc_cmi"]), 1),
        ("S2 B.1", "correlation of gamma' and gamma", 0.81, S["corr_gammaprime_gamma"], 2),
        ("S2 B.3", "Tjur, crude, cases (%)", 16.8, P(S["tjur_crude_cases"]), 1),
        ("S2 B.3", "Tjur, crude, non-cases (%)", 7.0, P(S["tjur_crude_noncases"]), 1),
        ("S2 B.3", "Tjur, crude difference = crude uncorrected VPC (points)", 9.8, P(S["tjur_crude_diff"]), 1),
        ("S2 B.3", "Tjur, standardised, cases (%)", 19.1, P(S["tjur_std_cases"]), 1),
        ("S2 B.3", "Tjur, standardised, non-cases (%)", 8.0, P(S["tjur_std_noncases"]), 1),
        ("S2 B.3", "Tjur, standardised difference = uncorrected VPC* (points)", 11.1, P(S["tjur_std_diff"]), 1),
        ("S2 B.6", "deviations, crude reference, Wilson shift", 278, S["dev_crude_wilson"], 0),
        ("S2 B.6", "deviations, crude reference, Wald", 290, S["dev_crude_wald"], 0),
        ("S2 B.6", "deviations, standardised reference, Wilson shift", 290, S["dev_std_wilson"], 0),
        ("S2 B.6", "deviations, standardised reference, Wald", 311, S["dev_std_wald"], 0),
        ("S2 Fig S1", "crude reference, Wilson shift, strata with 30 or more", 274, S["dev_crude_wilson_ge30"], 0),
        ("S2 Fig S1", "strata with 30 or more individuals", 371, S["K_ge30"], 0),
        ("S2 B.6", "noise shift of the VPC* of the C-SD strata (points)", 0.7, P(S["VPC_ASD_noise"]), 1),
    ]
    for c3, e, ap, o_, n, cs, dl, g in (("GR", 2.9, -6.2, 0.0, 179, 0, -2.9, 4.9), ("SE", 9.1, 0.1, 1.7, 469, 8, -7.4, 0.4),
                                        ("HR", 12.4, 3.4, 1.3, 297, 4, -11.1, -3.3)):
        x = cell[(c3, lo)]
        C += [("Table 3; Fig 2", f"{c3} country EAR (%)", e, P(G[c3]["EAR"]), 1),
              ("Table 3; Fig 2", f"{c3} country ARD* (points)", ap, P(G[c3]["ARD"]), 1),
              ("Table 3", f"{c3} observed prevalence, men 15-29 without difficulty (%)", o_, P(x["p"]), 1),
              ("Table 3", f"{c3}   ... cases and n ({cs}/{n})", n * 1000 + cs, x["n"] * 1000 + x["cases"], 0),
              ("Table 3", f"{c3} stratum ARD (points)", dl, P(x["Delta"]), 1),
              ("Table 3", f"{c3} expected prevalence (%)", {"GR": -4.9, "SE": 1.3, "HR": 4.6}[c3], P(x["expected"]), 1),
              ("Table 3", f"{c3} modification component (points)", g, P(x["gamma"]), 1),
              ("Table 3", f"{c3} reading ('Floor', 'Almost no', 'Widens')", 1,
               int(derived.reading(x).startswith({"GR": "Floor", "SE": "Almost", "HR": "Widens"}[c3])), 0)]
    for c2, e, n, ob, g in (("GR", 21.7, 649, 13.9, -7.8), ("SE", 27.9, 86, 12.8, -15.1), ("HR", 31.2, 279, 40.9, 9.6)):
        x = cell[(c2, hi)]
        C += [("Fig 2", f"{c2} expected prevalence, women 60+ with difficulty (%)", e, P(x["expected"]), 1),
              ("Fig 2", f"{c2} observed prevalence (%)", ob, P(x["p"]), 1),
              ("Fig 2", f"{c2}   ... n", n, x["n"], 0),
              ("Fig 2; Sec 4.1 ('15', '10')", f"{c2} modification component (points)", g, P(x["gamma"]), 1)]
    named = {("SE", 16, -15.1), ("BE", 16, -10.9), ("IE", 16, -10.9), ("HR", 16, 9.6), ("HR", 8, 11.6), ("HU", 8, 9.8)}
    got = {(str(t["region"]), int(t["sd"]), round(100 * t["gamma"], 1)) for t in o["top_modifications"]}
    C.append(("Sec 3, Q2; Sec 4.1", "the six most evident modifications named in the text, reproduced by rule D5", 6,
              len(named & got) if len(got) == 6 else -1, 0))
    return C


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", default=os.environ.get("SMAIHDA_ESS_TABLE"))
    a = ap.parse_args(argv)
    if not a.table or not os.path.exists(a.table):
        print(f"SKIP golden/ess/test_derived: {SKIP_REASON}")
        return SKIP
    sha = specmod.sha256_file(a.table)
    if sha != ESS_TABLE_SHA256:
        print(f"FAIL the ESS stratum table has SHA-256 {sha}, not that of the table of the preprint {ESS_TABLE_SHA256}")
        return 1
    spec, lab = ess_spec()
    derived.sm, einfo = run_engine.load_engine()
    derived.SMALL, derived.TWIN = SMALL, specmod.twin_map(spec)
    with open(a.table, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    o = derived.derive(rows, "salud_mala", lambda c: c, lambda s: lab[s])
    C = checks(o, lab)
    print(f"golden/ess/test_derived: hub/derived.py with smaihda v{einfo['version']} on the ESS stratum table, poor health, "
          f"against the text of the ESS preprint, version 2\n")
    print(f"  {'where':30} {'quantity':78} {'preprint':>9} {'hub':>10}  agree")
    nok = 0
    for where, name, rep, val, dec in C:
        r = round(float(val), dec)
        ok = abs(r - rep) < 10 ** (-dec) / 2 + 1e-9
        nok += ok
        shown = int(r) if dec == 0 else r
        print(f"  {where:30} {name[:78]:78} {rep:>9} {shown!s:>10}  {'yes' if ok else 'NO'}")
    print("\n  Numbers that differ between ESS v1.23 and the preprint:")
    for what, old, new, why in DIFFERENCES:
        print(f"  - {what}. {old + '; ' if old else ''}{new}. {why[0].upper() + why[1:]}.")
    print(f"\ngolden/ess/test_derived: {nok} of {len(C)} numbers of the preprint text reproduced")
    return 0 if nok == len(C) else 1


if __name__ == "__main__":
    sys.exit(main())
