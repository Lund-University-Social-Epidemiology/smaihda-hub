"""
Unit test of hub/keys.py and hub/catalogue.py: every spec of render() on a small results file, the refusal of
an interval spec where no interval is stored, the words of the strata from the golden VT spec, and the
catalogue's matching of keys.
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
                tableA=dict(fv=[dict(area=1, periods={"2025-07": dict(n=52820, masked=0)})]),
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

nfail = 0
for name, ok, detail in results:
    print(("PASS " if ok else "FAIL ") + name + ("" if ok or not detail else f": {detail}"))
    nfail += not ok
print(f"unit/test_keys: {len(results) - nfail} of {len(results)} checks passed")
sys.exit(1 if nfail else 0)
