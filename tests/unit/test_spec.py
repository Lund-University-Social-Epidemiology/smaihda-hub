"""
Unit test of hub/spec.py: validation of the golden VT spec, the strata coding, twin_dimension and locking.
A spec changed after locking must be caught (planted error of the build prompt, step 3.8).
Run: python tests/unit/test_spec.py
"""
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from hub import spec as S  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append((name, ok, detail))


src = os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml")
sp = S.load(src)
check("golden VT spec validates", True)
idx = S.sociodem_index(sp)
check("strata_sociodem_id: men 1-6, women 7-12",
      idx[("Män", "0-17")]["sd"] == 1 and idx[("Män", "80+")]["sd"] == 6 and idx[("Kvinnor", "0-17")]["sd"] == 7
      and idx[("Kvinnor", "80+")]["sd"] == 12)
check("strata_global_id multiplier 100 for 12 strata", S.global_multiplier(sp) == 100)
# invalid alias and bad level are refused
bad = dict(sp, outcomes=[dict(sp["outcomes"][0], alias="FV1")], level="draft")
try:
    S.validate(bad, os.path.dirname(src))
    check("invalid alias and level refused", False, "no error")
except S.SpecError as e:
    check("invalid alias and level refused", "alias" in str(e) and "level" in str(e), str(e))
try:
    S.validate(dict(sp, outcomes=[dict(sp["outcomes"][0], alias="sd")]), os.path.dirname(src))
    check("reserved alias sd refused", False, "no error")
except S.SpecError as e:
    check("reserved alias sd refused", "reserved" in str(e), str(e))
# twin_dimension (rule D5 of hub/derived.py; Johan, 2026-11-20)
check("twin_dimension: default is the first dimension with two categories (sex, DEFAULT)",
      S.twin_dimension(sp) == ("sex", "DEFAULT"))
tm = S.twin_map(sp)
check("twin_map: men 1-6 paired with women 7-12, same age group",
      all(tm[s] == s + 6 and tm[s + 6] == s for s in range(1, 7)))
check("twin_dimension named: source USER", S.twin_dimension(dict(sp, twin_dimension="sex")) == ("sex", "USER"))
for bad_tw, why in (("age6", "6 categories"), ("income", "not a dimension")):
    try:
        S.validate(dict(sp, twin_dimension=bad_tw), os.path.dirname(src))
        check(f"twin_dimension {bad_tw} refused ({why})", False, "no error")
    except S.SpecError as e:
        check(f"twin_dimension {bad_tw} refused ({why})", "twin_dimension" in str(e), str(e))
age_first = dict(sp, sociodemographic=[sp["sociodemographic"][1], sp["sociodemographic"][0]])
check("no default pair when the first dimension has more than two categories",
      S.twin_dimension(age_first) == (None, "DEFAULT") and S.twin_map(age_first) is None)
age_first_named = dict(age_first, twin_dimension="sex")
tm2 = S.twin_map(age_first_named)
check("named second dimension: pairs formed within each age group", all(tm2[tm2[s]] == s and tm2[s] != s for s in tm2))
# sensitivity analyses: masking handlings, sensitivity_extra and weights (hub/sensitivity.py)
O90, TOT = "Antal med väntetid över 90 dagar", "Totalt antal"
good_x = dict(tag="ID", label="identity", case=dict(plus=[O90]), denominator=dict(plus=[TOT]), outcomes=["tr"])
S.validate(dict(sp, sensitivity_extra=[good_x], weights=[dict(prefix="w_post", label="post-stratification")]), os.path.dirname(src))
check("valid sensitivity_extra and weights accepted", True)
for bad_spec, what, word in (
        (dict(sp, masking=dict(sp["masking"], sensitivity=["H2", "H7"])), "unknown masking handling H7", "H7"),
        (dict(sp, masking=dict(sp["masking"], primary="H2")), "primary handling other than complete case", "primary"),
        (dict(sp, sensitivity_extra=[dict(good_x, tag="H2")]), "extra tag H2", "tag"),
        (dict(sp, sensitivity_extra=[good_x, good_x]), "duplicate extra tag", "tag"),
        (dict(sp, sensitivity_extra=[dict(good_x, case=dict(plus=["Antal okänt"]))]), "extra measure not in the source", "Antal okänt"),
        (dict(sp, sensitivity_extra=[dict(good_x, denominator=dict(minus=[TOT]))]), "extra without plus", "plus"),
        (dict(sp, sensitivity_extra=[dict(good_x, outcomes=["xx"])]), "extra for an unknown outcome", "xx"),
        (dict(sp, weights=[dict(prefix="w_post")]), "weights without label", "weights")):
    try:
        S.validate(S.with_defaults(bad_spec), os.path.dirname(src))
        check(f"refused: {what}", False, "no error")
    except S.SpecError as e:
        check(f"refused: {what}", word in str(e), str(e))
# v1.4.0, J5 (V24): the mode, the rules of the request and the rules applied; B1: the English plurals by default
import copy as _copy
d = os.path.dirname(src)
check("J5: a specification without mode has mode steps and the rules stop (the flow of v1.3.0)",
      sp["mode"] == "steps" and sp["rules"] == {"no_stratum_reaches_minn": "stop", "outside_grid": "stop"}
      and sp["rules_applied"] == [])
ok_x = _copy.deepcopy(sp)
ok_x.update(mode="exceptions", rules={"no_stratum_reaches_minn": "minn_1"},
            rules_applied=[{"rule": "no_stratum_reaches_minn", "case": "A stratum reaches the minimum size in no region."}])
ok_x["settings"] = dict(sp["settings"], minn=1)
S.validate(S.with_defaults(ok_x), d)
check("J5: mode exceptions with the rule minn_1 applied and settings.minn 1 accepted (clean control)", True)
for mut, what, word in (
        (lambda x: x.update(mode="fast"), "a mode other than exceptions or steps", "mode"),
        (lambda x: x.update(rules={"no_stratum_reaches_minn": "drop"}), "a value of a rule outside its choices", "minn_1"),
        (lambda x: x.update(rules={"masked": "stop"}), "a rule the hub does not have", "rules.masked"),
        (lambda x: x["settings"].update(minn=10), "the rule minn_1 applied with settings.minn 10", "settings.minn"),
        (lambda x: x.update(rules={}), "a rule applied that the request left at stop", "is stop in the request"),
        (lambda x: x.update(mode="steps"), "a rule applied in mode steps", "only in mode exceptions"),
        (lambda x: x["rules_applied"][0].update(case=""), "a rule applied without its case", "case"),
        (lambda x: x.update(rules={"outside_grid": "declare"}, rules_applied=[{"rule": "outside_grid", "case": "Units."}]),
         "the rule outside_grid applied with no outcome declaring the units", "no outcome declares")):
    bad = _copy.deepcopy(ok_x)
    mut(bad)
    try:
        S.validate(S.with_defaults(bad), d)
        check(f"J5 refused: {what}", False, "no error")
    except S.SpecError as e:
        check(f"J5 refused: {what}", word in str(e), str(e))
# v1.4.0, V23 after the review of STOP B (Johan, 2026-12-05): the code forms no plural
import yaml as _yaml
raw = _yaml.safe_load(open(src, encoding="utf-8"))


def v23(mut):
    """The errors of validation of the golden VT spec changed by mut, or "" where it validates."""
    x = _copy.deepcopy(raw)
    mut(x)
    try:
        S.validate(S.with_defaults(x), d)
        return ""
    except S.SpecError as ex:
        return str(ex)


def setw(path_, val):
    def f(x):
        node = x
        for k_ in path_[:-1]:
            node = node[k_]
        if val is None:
            node.pop(path_[-1], None)
        else:
            node[path_[-1]] = val
    return f


clean = [("county, counties", lambda x: x["area"].update(label="county", plural="counties")),
         ("child, children", lambda x: x["units"].update(singular="child", plural="children")),
         ("census, censuses", lambda x: x["period"].update(label="census", plural="censuses")),
         ("no period word at all (period, periods)", lambda x: [x["period"].pop(k_) for k_ in ("label", "plural")])]
for what, mut in clean:
    err = v23(mut)
    check(f"V23 clean control: {what} validates", err == "", err[:200])
planted = [("units.plural missing", setw(["units", "plural"], None), "units.plural missing"),
           ("area.plural missing", setw(["area", "plural"], None), "area.plural missing"),
           ("period.plural missing beside its label", setw(["period", "plural"], None), "period.plural missing"),
           ("a case_words.plural missing", lambda x: x["outcomes"][0].update(case_words={"singular": "long wait"}),
            "case_words.plural missing"),
           ("area.plural 'countys'", lambda x: x["area"].update(label="county", plural="countys"),
            "area.plural 'countys' is 'county' with an s"),
           ("period.plural 'censuss'", lambda x: x["period"].update(label="census", plural="censuss"),
            "period.plural 'censuss' is 'census' with an s"),
           ("units.plural 'contacts within 90 days', a number in the words of the unit",
            setw(["units", "plural"], "contacts within 90 days"), "units.plural 'contacts within 90 days' holds a number")]
for what, mut, word in planted:
    err = v23(mut)
    check(f"V23 refused with its question: {what}", word in err and "Question for the user" in err, err[:300])
x_ = _copy.deepcopy(raw)
x_["units"]["plural"] = "contacts within ninety days"
tp = S.text_problems(S.with_defaults(x_))
tp0 = S.text_problems(S.with_defaults(raw))
check("C1 after the review of STOP B: a number word in units.plural ('contacts within ninety days') is refused at locking "
      "(quoted_texts holds the words of the unit, the area, the group and the period); the golden spec is clean",
      any(p_.startswith("units.plural: a number word 'ninety'") for p_ in tp) and not tp0, f"{tp} {tp0}")
check("quoted_texts holds the words of the unit, the area, the group and the period in English, and not the category "
      "labels of the dimensions", {"units.singular", "units.plural", "area.label", "area.plural", "area.group.label",
                                   "period.label", "period.plural"} <= {q[0] for q in S.quoted_texts(S.with_defaults(raw))}
      and not any(q[0].startswith("sociodemographic") for q in S.quoted_texts(S.with_defaults(raw))))
# locking: a copy beside the data path so that relative paths still resolve
tmpd = tempfile.mkdtemp(dir=os.path.dirname(src))
try:
    cp = os.path.join(tmpd, "spec.yaml")
    with open(src, encoding="utf-8") as f:
        txt = f.read().replace("path: input/", "path: ../input/")
    with open(cp, "w", encoding="utf-8") as f:
        f.write(txt)
    S.load(cp)
    S.lock(cp)
    S.check_lock(cp)
    check("locked spec passes the lock check", True)
    with open(cp, "a", encoding="utf-8") as f:
        f.write("# changed after locking\n")
    try:
        S.check_lock(cp)
        check("spec changed after locking is caught", False, "not caught")
    except S.SpecError:
        check("spec changed after locking is caught", True)
    # a spec naming a twin dimension with more than two categories is refused when it is locked
    bp = os.path.join(tmpd, "spec_bad_twin.yaml")
    with open(bp, "w", encoding="utf-8") as f:
        f.write(txt + "\ntwin_dimension: age6\n")
    try:
        S.lock(bp)
        check("lock refuses twin_dimension with more than two categories", False, "locked")
    except S.SpecError as e:
        check("lock refuses twin_dimension with more than two categories",
              "twin_dimension" in str(e) and not os.path.exists(S.lock_path(bp)), str(e))
finally:
    shutil.rmtree(tmpd)

nfail = 0
for name, ok, detail in results:
    print(("PASS " if ok else "FAIL ") + name + ("" if ok or not detail else f": {detail}"))
    nfail += not ok
print(f"unit/test_spec: {len(results) - nfail} of {len(results)} checks passed")
sys.exit(1 if nfail else 0)
