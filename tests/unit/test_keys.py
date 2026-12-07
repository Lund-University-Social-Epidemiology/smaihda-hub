"""
Unit test of hub/keys.py and hub/catalogue.py: every spec of render() on a small results file, the refusal of
an interval spec where no interval is stored, the words of the strata from the golden VT spec, and the
catalogue's matching of keys. v1.5.0 (D3): the keys of each design, with planted keys of Questions 2 and 4 and of the
level held at one value in designs areas and strata, refused by hub/build_results.py and hub/check_report.py, and the
same keys passing in two_level (clean controls); the keys of a table read from a PDF refused in two_level and passing
in areas and strata (the review of STOP B of v1.5.0, N1). v1.6.0 (task item 1.1; R3 of the review of STOP A): a key
whose period holds an en dash renders; C34 of hub/check_report.py finds a text in braces left after rendering (a key with
an en dash rendered by the pattern of v1.5.0, a key whose path holds a slash or a space) and sets aside only a temporary
citation {Author, Year}, in a text and on a report sheet.
Run: python tests/unit/test_keys.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from hub import catalogue, keys as K, spec as specmod  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append((name, ok, detail))


sp = specmod.load(os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml"))
labels, words = K.stratum_texts(sp)
check("stratum label and words from the spec (VT: women aged 18–34)",
      labels[8] == "Women, 18–34" and words[8] == "women aged 18–34" and words[6] == "men aged 80 and over", f"{labels[8]} / {words[8]}")

S = lambda v, lo=None, hi=None: dict(value=v, lo=lo, hi=hi, unit="", source="")
res = dict(meta=dict(engine=dict(version="1.10.0")), scalars={
    "fv.N": S(2665119), "fv.VPC_ASD_c": S(5.2134, 4.871, 5.5893), "fv.d.ard_min": S(-1.23456), "fv.d.delta_max_sd": S(8),
    "periods.first": S("2025-07"), "build.extract_date": S("2026-09-17"), "fv.d.crude_min_area": S("Gotland"),
    "tr.build.nonreported_list": S("Blekinge 2025-11, Västerbotten 2026-07"), "fv.d.gamma_sig": S(0.0),
    "sd.labels": S(json.dumps(labels, ensure_ascii=False)), "sd.words": S(json.dumps(words, ensure_ascii=False))},
    arrays=dict(areas=dict(fv=[dict(cntry="AB", p=0.0527615, p_lo=0.0523, p_hi=0.0532)]),
                table1=dict(fv=[dict(area=1, pct=dict(sex={"2": 60.5035}), N=903613)]),
                tableA=dict(fv=[dict(area=1, periods={"2025-07": dict(n=52820, masked=0),
                                                      "2011–2013": dict(n=1234, masked=0)})]),
                examples=dict(fv=dict(table3=dict(cells=[dict(cntry="M", gamma=-0.104, expected=-0.0042)]))),
                re={"fv.strata": [dict(lab="AB 1", p_sm=0.0637)]}))
R = K.Results(res, sp)
cases = [("fv.N", "n", "2,665,119"), ("fv.VPC_ASD_c", "2", "5.21"), ("fv.VPC_ASD_c", "1%", "5.2%"),
         ("fv.d.ard_min", "+2", "−1.23"), ("fv.VPC_ASD_c", "+1", "+5.2"), ("fv.VPC_ASD_c", "ci2", "5.21 (4.87 to 5.59)"),
         ("fv.VPC_ASD_c", "CI1%", "5.2% (95% CI 4.9 to 5.6)"), ("fv.d.crude_min_area", "t", "Gotland"),
         ("periods.first", "period", "July 2025"), ("build.extract_date", "date", "17 September 2026"),
         ("fv.d.delta_max_sd", "stratum", "women aged 18–34"), ("fv.d.delta_max_sd", "stratumlab", "Women, 18–34"),
         ("tr.build.nonreported_list", "aplist", "Blekinge November 2025 and Västerbotten July 2026"),
         ("fv.d.gamma_sig", "0", "0"), ("meta.engine.version", "t", "1.10.0"),
         ("arrays.areas.fv[cntry=AB].p", "ci1%", "5.3% (5.2 to 5.3)"),
         ("arrays.table1.fv[area=1].pct.sex.2", "1", "60.5"),                       # K6: a nested field
         ("arrays.tableA.fv[area=1].periods.2025-07.n", "n", "52,820"),
         ("arrays.examples.fv.table3.cells[cntry=M].gamma", "+1", "−10.4"),          # K6: a nested array, a fraction field
         ("arrays.examples.fv.table3.cells[cntry=M].expected", "1", "−0.4"),
         ("arrays.re.fv.strata[lab=AB 1].p_sm", "2", "6.37"),                        # an array name with a dot
         ("spec.sociodemographic.1.categories.0.display", "t", "0–17"),             # K7: a text of the spec
         ("spec.area.plural", "t", "regions")]
for key, spec, want in cases:
    got = R.render(key, spec)[0]
    check(f"render {{{key}|{spec}}} = {want}", got == want, got)
try:
    R.render("fv.N", "ci1")
    check("an interval spec where no interval is stored is refused", False, "not refused")
except KeyError:
    check("an interval spec where no interval is stored is refused", True)
log = []
txt = R.fill("N = {fv.N|n}; VPC* {fv.VPC_ASD_c|ci2%}.", log)
check("fill() writes every key and logs it", txt == "N = 2,665,119; VPC* 5.21% (4.87 to 5.59)." and len(log) == 2, txt)
try:
    R.render("spec.area.plural", "1")
    check("a text of the spec is written with the spec t only", False, "not refused")
except ValueError:
    check("a text of the spec is written with the spec t only", True)
log = []
txt = R.fill("{arrays.tableA.fv[area=1].periods.2025-07.n|n} contacts", log)
check("fill() finds a key with a nested field that holds a hyphen", txt == "52,820 contacts", txt)

# ---- v1.6.0, task item 1.1: a period with an en dash, and C34 ---------------------------------------------------------
import re  # noqa: E402
from hub import check_report  # noqa: E402
log = []
txt = R.fill("{arrays.tableA.fv[area=1].periods.2011–2013.n|n} contacts", log)
check("fill() finds a key whose period holds an en dash (2011–2013), as Table A writes it", txt == "1,234 contacts"
      and len(log) == 1, txt)
OLD_KEY = re.compile(r"\{([A-Za-z][\w.]*(?:\[[^\]\s]*\])?(?:\.[\w\-]+)*)\|([^{}\s]+)\}")      # KEY of v1.5.0
old_txt = OLD_KEY.sub(lambda m: R.render(m.group(1), m.group(2))[0], "{arrays.tableA.fv[area=1].periods.2011–2013.n|n} cases")
left = check_report.unrendered(old_txt)
check("PLANTED: the key with an en dash, left in braces by the pattern of v1.5.0, is found by C34", len(left) == 1
      and "2011–2013" in left[0], f"{old_txt!r}: {left}")
for what, t in (("a slash", "{spec.source/dataset|t}"), ("a space", "{arrays.tableA.fv[area=1].periods.2011 2013.n|n}"),
                ("no spec", "{fv.N}")):
    left = check_report.unrendered(f"The text holds {t} here.")
    check(f"PLANTED: a key whose path holds {what} (which KEY does not match) is found by C34" if what != "no spec" else
          "PLANTED: a text in braces that is neither a key nor a citation is found by C34", left == [t], str(left))
cites = "As shown {Merlo, 2019}, and later {Merlo et al., 2019; Leckie, 2020a} and {Wagner, in press}."
check("clean control: temporary citations {Author, Year} are set aside by C34 and by the checks", not check_report.unrendered(cites)
      and not re.search(r"\{", K.CITATION.sub(" ", cites)), str(check_report.unrendered(cites)))
pats = [re.compile(x) for x in check_report.remove_patterns(sp)]
probe = "x {arrays.tableA.fv[area=1].periods.2011–2013.n|n} y"
for pt in pats:
    probe = pt.sub(" ", probe)
check("PLANTED: a key-like text in braces is no longer removed as a citation before the number check (v1.5.0 removed "
      "every text in braces)", "{arrays.tableA" in probe, probe)
try:
    R.render("fv.missing", "1")
    check("a key not in the locked file is refused", False)
except KeyError:
    check("a key not in the locked file is refused", True)
# catalogue
for k, ok in (("fv.VPC_ASD_c", True), ("tr.sens.H4.change.decomp_CCI", True), ("ab.t1.pct.sex.2", True), ("fv.d.crude_min_area", True),
              ("fv.d.crude_min_region", False), ("fv.sens.H2.change.AUC_region", False), ("fv.build.pc_N", False), ("fv.typo", False)):
    check(f"catalogue: {k} {'matches' if ok else 'matches no entry'}", (catalogue.entry(k) is not None) == ok)
check("catalogue: an entry without placeholder takes precedence (fv.sens.max_change)",
      catalogue.entry("fv.sens.max_change")[0] == "<o>.sens.max_change")

# ---- v1.5.0 (D3, round 2 adjustment 2): the keys of each design, refused by hub/build_results.py (check_keys(), applied to
# every key that the run writes) and by hub/check_report.py (design_failures(), applied to the keys file of a text, of the
# report sheet and of the figures)
import copy  # noqa: E402
from hub import build_results, check_report  # noqa: E402
vt = specmod.load(os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml"))
areas_sp, strata_sp = copy.deepcopy(vt), copy.deepcopy(vt)
areas_sp.update(design="areas", sociodemographic=[])
strata_sp.update(design="strata", area=copy.deepcopy(specmod.INTERNAL_AREA))


def refused_by_both(keys, sp):
    try:
        build_results.check_keys({k: None for k in keys}, sp)
        b = False
    except build_results.ResultsError as e:
        b = all(k in str(e) for k in keys[:8])
    lines = []
    c = check_report.design_failures([{"key": k} for k in keys], sp, lines.append) == len(keys)
    return b, c


PLANTED = [("areas", areas_sp, "a key of Question 2 (fv.d.gamma_sig)", ["fv.d.gamma_sig"]),
           ("areas", areas_sp, "a key of Question 4 (fv.CMI)", ["fv.CMI"]),
           ("areas", areas_sp, "the level held at one value (fv.VPC_SD_c)", ["fv.VPC_SD_c"]),
           ("areas", areas_sp, "the strata (fv.d.sd_pooled_max_sd, sd.labels)", ["fv.d.sd_pooled_max_sd", "sd.labels"]),
           ("strata", strata_sp, "a key of Question 2 (fv.d.delta_max)", ["fv.d.delta_max"]),
           ("strata", strata_sp, "a key of Question 4 (fv.CCI)", ["fv.CCI"]),
           ("strata", strata_sp, "the level held at one value (fv.AUC_area)", ["fv.AUC_area"]),
           ("strata", strata_sp, "the level held at one value (fv.VPC_A_c)", ["fv.VPC_A_c"]),
           ("strata", strata_sp, "the area (fv.d.crude_min_area, fv.build.smallest_area)",
            ["fv.d.crude_min_area", "fv.build.smallest_area"]),
           ("strata", strata_sp, "a measure of Table SI-3 outside D4 (fv.sens.H5.est.CCI_std_corr)",
            ["fv.sens.H5.est.CCI_std_corr"])]
for d, sp_, what, keys in PLANTED:
    b, c = refused_by_both(keys, sp_)
    check(f"PLANTED design {d}: {what} refused by build_results.check_keys()", b)
    check(f"PLANTED design {d}: {what} refused by check_report.design_failures()", c)
    try:
        build_results.check_keys({k: None for k in keys}, vt)
        ok = True
    except build_results.ResultsError:
        ok = False
    lines = []
    check(f"clean control: the same keys in two_level pass both ({', '.join(keys)})",
          ok and check_report.design_failures([{"key": k} for k in keys], vt, lines.append) == 0)
for d, sp_ in (("areas", areas_sp), ("strata", strata_sp)):
    keys = ["fv.VPC_ASD_c", "fv.AUC", "fv.AUC_s", "fv.band.AUC_s", "fv.sens.H5.est.AUC_s", "fv.re.strata.tau2", "fv.d.cell_min",
            "fv.bm.strata_met", "fv.prevalence"]
    try:
        build_results.check_keys({k: None for k in keys}, sp_)
        ok = True
    except build_results.ResultsError as e:
        ok = False
    lines = []
    check(f"clean control: the measures of the groups pass in design {d}",
          ok and check_report.design_failures([{"key": k} for k in keys], sp_, lines.append) == 0, "; ".join(lines))
lines = []
n = check_report.design_failures([{"key": "arrays.top_modifications.fv[cntry=AB;sd=1].gamma"},
                                  {"key": "arrays.cells.fv[cntry=1;sd=3].gamma"}, {"key": "arrays.sd.fv[sd=3].delta"},
                                  {"key": "arrays.re.fv.area[lab=AB].p_sm"}], strata_sp, lines.append)
check("PLANTED design strata: array paths of Questions 2 and 4 and of the area refused by check_report", n == 4, "; ".join(lines))
lines = []
n = check_report.design_failures([{"key": "arrays.cells.fv[cntry=1;sd=3].p_lo"}, {"key": "arrays.sd.fv[sd=3].p"},
                                  {"key": "arrays.re.fv.strata[lab=3].p_sm"}, {"key": "spec.area.plural"}], strata_sp, lines.append)
check("clean control: the shares of the groups and their intervals pass in design strata", n == 0, "; ".join(lines))
# the review of STOP B of v1.5.0, N1: the keys of a table read from a PDF exist only with one grouping (V26)
pdf_keys = ["build.pdf_rows", "build.pdf_shares_pass", "build.pdf_total_pass"]
b_, c_ = refused_by_both(pdf_keys, vt)
check("PLANTED design two_level: the keys of a table read from a PDF refused by both programs", b_ and c_)
ok_ = True
for sp_ in (areas_sp, strata_sp):
    try:
        build_results.check_keys({k: None for k in pdf_keys}, sp_)
    except build_results.ResultsError:
        ok_ = False
    lines = []
    ok_ = ok_ and check_report.design_failures([{"key": k} for k in pdf_keys], sp_, lines.append) == 0
check("clean control: the keys of a table read from a PDF pass in designs areas and strata, and KEYS.md gives them "
      "areas, strata", ok_ and all(l.endswith("| areas, strata |") for l in catalogue.keys_md().split("\n")
                                    if l.startswith("| `build.pdf_")))
check("KEYS.md lists the designs of each key (column Designs)",
      "| Designs |" in catalogue.keys_md() and "| `<o>.CCI` | percent |" in catalogue.keys_md()
      and [l for l in catalogue.keys_md().split("\n") if l.startswith("| `<o>.CCI` |")][0].endswith("| two_level |"))

nfail = 0
for name, ok, detail in results:
    print(("PASS " if ok else "FAIL ") + name + ("" if ok or not detail else f": {detail}"))
    nfail += not ok
print(f"unit/test_keys: {len(results) - nfail} of {len(results)} checks passed")
sys.exit(1 if nfail else 0)
