"""
The scope of v1.0.0 (Johan, 2026-11-21): each refusal of hub/spec.py names the question for the user (V1 to V4), and
scope_warnings() warns outside the tested ranges (V5). The benchmark of an outcome (V6) is validated at locking: a valid
benchmark, with and without its statement for the published direction, loads; a value outside 0 to 100, a missing
source, an unknown field, an incomplete statement for the published direction and a value that is not 100 minus the
published one are refused. The golden VT spec is copied with absolute data paths and changed
one field at a time; each changed spec must be refused with its question, and the unchanged spec must load.
v1.1.0: report_language is en or sv (V11), and another language is refused with the question of the language of the
report sheet; a settings.threshold other than the overall share is refused at locking with its question (V10); no
refusal or warning names a version of the hub (item 3), with a planted error.
v1.2.0, item 4: outcomes[].outside_grid (V13) loads with meaning, source, n and cases, and without n and cases (stage 1);
an unknown field, an empty meaning, a missing source, n below 1 and cases above n are refused, each naming the field; the
locking without n and cases is tested in tests/sdb/test_sdb.py.
Run: python tests/unit/test_scope.py
"""
import copy
import os
import re
import sys
import tempfile

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from hub import spec as specmod  # noqa: E402

VT = os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml")
MALMO = os.path.join(ROOT, "tests", "golden", "malmo", "spec.yaml")


def base(path):
    with open(path, encoding="utf-8") as f:
        s = yaml.safe_load(f)
    for fl in s["source"]["files"]:
        fl["path"] = os.path.normpath(os.path.join(os.path.dirname(path), fl["path"]))
    return s


def load(s, tmp):
    p = os.path.join(tmp, "spec.yaml")
    with open(p, "w", encoding="utf-8") as f:
        yaml.safe_dump(s, f, sort_keys=False, allow_unicode=True)
    return specmod.load(p)


def version_named(text):
    """v1.1.0, item 3: a version of the hub (v1.0.0, v1.0.x, v1.1.0; not an engine version such as v1.10.0) in a text."""
    return re.search(r"\bv1\.[01]\.(?:\d+|x)\b", text) is not None


def main():
    res = []
    tmp = tempfile.mkdtemp(prefix="scope_")
    vt = base(VT)

    def refused(name, change, must):
        s = copy.deepcopy(vt)
        change(s)
        try:
            load(s, tmp)
            res.append((name, False, "loaded"))
        except specmod.SpecError as e:
            res.append((name, must in str(e), str(e)[:160]))

    try:
        sp = load(copy.deepcopy(vt), tmp)
        res.append(("the golden VT spec loads, with no scope warning", not specmod.scope_warnings(sp), ""))
    except specmod.SpecError as e:
        res.append(("the golden VT spec loads, with no scope warning", False, str(e)[:200]))
    refused("V1 report_language de refused with the question of the language of the report sheet (v1.1.0: en or sv)",
            lambda s: s.update(report_language="de"), "Question for the user: the language of the report sheet")
    refused("V10 settings.threshold other than the overall share refused at locking with its question (v1.1.0)",
            lambda s: s.setdefault("settings", {}).update(threshold="median share"),
            "Question for the user: is a stratum high risk at or above the overall share?")
    refused("V2 higher_is_worse false refused with the question of the direction",
            lambda s: s["outcomes"][0].update(higher_is_worse=False), "Question for the user: is a higher share worse?")
    refused("V2 higher_is_worse missing refused with the question of the direction",
            lambda s: s["outcomes"][1].pop("higher_is_worse"), "Question for the user: is a higher share worse?")
    refused("V3 one area refused with the question of the area level",
            lambda s: s["area"].update(categories=s["area"]["categories"][:1]), "which area level")
    refused("V4 period.pooled false refused with its question",
            lambda s: s["period"].update(pooled=False), "Question for the user: should the periods be pooled")
    refused("V4 a primary masking handling other than complete_case refused with its question",
            lambda s: s.setdefault("masking", {}).update(primary="H2"), "Question for the user: is complete case acceptable")

    def loads(name, change):
        s = copy.deepcopy(vt)
        change(s)
        try:
            load(s, tmp)
            res.append((name, True, ""))
        except specmod.SpecError as e:
            res.append((name, False, str(e)[:200]))
    src = "Socialstyrelsen, the target of the waiting-time guarantee"
    loads("V6 a benchmark with value and source loads",
          lambda s: s["outcomes"][0].update(benchmark=dict(value=20, source=src)))
    loads("V6 a benchmark stated for the published direction and converted loads",
          lambda s: s["outcomes"][0].update(benchmark=dict(value=20, source=src, published=dict(
              value=80, wording="at least 80% of first visits within 90 days"))))
    refused("V6 a benchmark value above 100 refused", lambda s: s["outcomes"][0].update(benchmark=dict(value=120, source=src)),
            "benchmark.value must be a share from 0 to 100")
    refused("V6 a benchmark value that is not a number refused",
            lambda s: s["outcomes"][0].update(benchmark=dict(value="20%", source=src)), "benchmark.value must be a share from 0 to 100")
    refused("V6 a benchmark without its source refused", lambda s: s["outcomes"][0].update(benchmark=dict(value=20)),
            "benchmark.source must say where the benchmark comes from")
    refused("V6 a benchmark with an unknown field refused",
            lambda s: s["outcomes"][0].update(benchmark=dict(value=20, source=src, direction="lower")), "unknown field(s) ['direction']")
    refused("V6 a statement for the published direction without its wording refused",
            lambda s: s["outcomes"][0].update(benchmark=dict(value=20, source=src, published=dict(value=80))),
            "benchmark.published needs value")
    refused("V6 a benchmark not converted from the published direction refused with its question",
            lambda s: s["outcomes"][0].update(benchmark=dict(value=80, source=src, published=dict(
                value=80, wording="at least 80% of first visits within 90 days"))),
            "Question for the user: which value applies to the analysed case?")

    def warned(name, change, n_warn, word):
        s = copy.deepcopy(vt)
        change(s)
        w = specmod.scope_warnings(s)
        res.append((name, len(w) == n_warn and all(word in x and "Question for the user" in x for x in w), f"{w[:1]}"))

    def more_areas(s):
        cats = s["area"]["categories"]
        s["area"]["categories"] = cats + [dict(label=f"Extra {i}", code=1000 + i, short=f"X{i}") for i in range(26 - len(cats))]
    warned("V5 26 areas give one warning with the question of presentation", more_areas, 1, "26 areas")
    warned("V5 24 strata give one warning", lambda s: s["sociodemographic"].append(
        dict(variable="edu", name="edu", label="education", categories=[dict(label="Low"), dict(label="High")])), 1, "24 strata")
    warned("V5 3 outcomes give one warning", lambda s: s["outcomes"].append(dict(s["outcomes"][0], alias="xx")), 1, "3 outcomes")
    res.append(("V5 the Malmö spec gives no scope warning", not specmod.scope_warnings(base(MALMO)), ""))
    # v1.2.0, item 4: the declaration of units outside the stratum grid (V13)
    og = dict(meaning="Contacts whose sex falls outside the published categories.", source="The publisher, in words")
    loads("V13 outside_grid with meaning, source, n and cases loads",
          lambda s: s["outcomes"][0].update(outside_grid=dict(og, n=10, cases=2)))
    loads("V13 outside_grid without n and cases loads (stage 1; the locking requires them)",
          lambda s: s["outcomes"][0].update(outside_grid=dict(og)))
    refused("V13 outside_grid with an unknown field refused", lambda s: s["outcomes"][0].update(
        outside_grid=dict(og, periods=3)), "unknown field(s) ['periods']")
    refused("V13 outside_grid with an empty meaning refused", lambda s: s["outcomes"][0].update(
        outside_grid=dict(og, meaning=" ")), "outside_grid.meaning must say")
    refused("V13 outside_grid without its source refused", lambda s: s["outcomes"][0].update(
        outside_grid=dict(meaning=og["meaning"])), "outside_grid.source must say")
    refused("V13 outside_grid with n below 1 refused", lambda s: s["outcomes"][0].update(
        outside_grid=dict(og, n=0, cases=0)), "outside_grid.n must be the number")
    refused("V13 outside_grid with more cases than n refused", lambda s: s["outcomes"][0].update(
        outside_grid=dict(og, n=3, cases=4)), "outside_grid.cases must be the number")
    # v1.1.0, item 3: no refusal or warning names a version of the hub where it describes what the hub does
    msgs = []
    for change in (lambda s: s.update(report_language="de"), lambda s: s["outcomes"][0].update(higher_is_worse=False),
                   lambda s: s["area"].update(categories=s["area"]["categories"][:1]),
                   lambda s: s["period"].update(pooled=False),
                   lambda s: s.setdefault("masking", {}).update(primary="H2"),
                   lambda s: s.setdefault("settings", {}).update(threshold="median share")):
        s = copy.deepcopy(vt)
        change(s)
        try:
            load(s, tmp)
        except specmod.SpecError as e:
            msgs.append(str(e))
    msgs += specmod.scope_warnings(dict(copy.deepcopy(vt), outcomes=vt["outcomes"] * 2))
    hits = [m for m in msgs if version_named(m)]
    res.append((f"item 3: the {len(msgs)} refusals and warnings name no version of the hub (clean control)",
                len(msgs) == 7 and not hits, "; ".join(h[:120] for h in hits)))
    planted = "report_language 'sv': v1.0.0 writes its reports in English only (en)"
    res.append(("item 3, planted error: a refusal that says 'v1.0.0 writes its reports in English only' is found",
                version_named(planted), planted))
    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + d if d and not ok else ''}")
    print(f"unit/test_scope: {n_ok} of {len(res)} checks passed")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
