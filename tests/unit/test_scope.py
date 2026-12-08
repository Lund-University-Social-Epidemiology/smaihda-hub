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
v1.3.0 (task of 2026-11-24, Johan, STOP A): source.breaks (V14), exclude_area_periods (V15), status (V16) and rerun_of
(V17) load when valid; a break in a period outside the periods or in an unknown area, a left-out area-period with an
unknown area, an unknown period or without a reason or a source, an unknown status and a rerun_of with an invalid
SHA-256 are refused, each naming the field. C1: the number word "one" in outcomes[].outside_grid.source stops the
locking with the path of the field and the word (planted); every specification of the tests locks (clean control,
the golden and synthetic specs here, the others in their tests). D6: the spec loads without its data file with
data=False, and is refused without it otherwise.
v1.5.0, V25 (task item a; D1 and D4 of the plan; the adjustments 3 and 5 of the review of round 2): a spec of design
areas and one of design strata, made from the golden VT spec, load (clean controls, with the sensitivity analyses of
masked cells of each design, H6 and H5, as their defaults and no scope warning), and every spec of the tests without the
field has design two_level. Table-driven planted errors, one row for each refusal, each naming its question: in areas a
dimension, twin_dimension, figures.category_order, figures.examples, figures.colour_group, area.group,
outcomes[].outside_grid, rules.outside_grid declare, H2 and a missing plural of the area (F4); in strata an area block, an area block with area.group
only, exclude_area_periods, twin_dimension and figures.category_order (the review of STOP B of v1.5.0, F2),
figures.examples, figures.colour_group, source.unreported_expected, source.breaks with named areas, no dimension, a
single stratum and H6; in two_level no dimension; an unknown design. V3 refuses one area in
two_level and in areas, and its message points to design strata (adjustment 5).
V26: a spec of design areas with the published table of BMJ Table 2 (tests/golden/pdf/) loads; a SHA-256 of the PDF
that differs, none, a DOI that differs from the table profile, and a table of areas in design strata are refused.
v1.6.0 (4.4; D11): the table profile is the approved profile bmj_table2 of profiles/tables/, given by name; a name not
there, and the PDF of the other article with that profile, are refused.
v1.6.0, V28 (task item 1.1; D3): a period with a space, a full stop or a slash is refused at locking with its question;
2011–2013, 2025-07, cross-section, 2026_Q1, 2026 and the periods of the golden VT and Malmö specs pass.
v1.6.0, task item 1.2 (D21): in a design with one grouping, a quoted text naming the level held at one value is refused
at locking with its question, table-driven (design areas: the wording of the benchmark, the direction and the purpose;
design strata: the purpose with "area alone" and the Swedish title); clean controls, the same texts in two_level, the
four golden PDF specifications, and in design areas a dataset title with "per stratum" and a benchmark source naming the
sociodemographic strata, which lock as citations, and whose rendered text C32 sets aside, while the same words outside
the citation fail C32 (planted). The wording of the benchmark stands for "a benchmark source that is not a citation of a
title" of the plan, since D21 sets the source itself aside.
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
    # ---- V25 (v1.5.0): the designs with one grouping -------------------------------------------------------------
    def areas_base():
        s = copy.deepcopy(vt)
        s["design"] = "areas"
        for k in ("sociodemographic", "masking", "twin_dimension"):
            s.pop(k, None)
        s["figures"] = {}
        s["area"].pop("group", None)
        return s

    def strata_base():
        s = copy.deepcopy(vt)
        s["design"] = "strata"
        for k in ("area", "masking", "exclude_area_periods", "twin_dimension"):
            s.pop(k, None)
        s["figures"] = {}
        return s

    for nm, mk, want in (("areas", areas_base, ["H6"]), ("strata", strata_base, ["H5"])):
        try:
            sp = load(mk(), tmp)
            ok = (specmod.design(sp) == nm and sp["masking"]["sensitivity"] == want and not specmod.scope_warnings(sp)
                  and (nm != "strata" or specmod.internal_area(sp)) and (nm != "areas" or sp["sociodemographic"] == []))
            res.append((f"V25 clean control: a spec of design {nm} loads, with {want} as its default handling of masked "
                        f"cells and no scope warning", ok, ""))
        except specmod.SpecError as e:
            res.append((f"V25 clean control: a spec of design {nm} loads", False, str(e)[:200]))
    sp = load(copy.deepcopy(vt), tmp)
    res.append(("V25 clean control: the golden VT spec, without the field, has design two_level and H2 to H6",
                specmod.design(sp) == "two_level" and sp["masking"]["sensitivity"] == ["H2", "H3", "H4", "H5", "H6"], ""))
    og0 = {"meaning": "unknown sex", "source": "the publisher", "n": 3, "cases": 1}
    V25_ROWS = [
        ("areas", "a dimension", lambda s: s.update(sociodemographic=copy.deepcopy(vt["sociodemographic"])),
         "dimension(s) in design areas"),
        ("areas", "twin_dimension", lambda s: s.update(twin_dimension="sex"), "twin_dimension: not applicable in design areas"),
        ("areas", "figures.category_order", lambda s: s["figures"].update(category_order={"sex": ["Kvinnor", "Män"]}),
         "figures.category_order: not applicable in design areas"),
        ("areas", "figures.examples", lambda s: s["figures"].update(examples=["AB", "M", "AC"]),
         "figures.examples: not applicable in design areas"),
        ("areas", "figures.colour_group", lambda s: s["figures"].update(colour_group="norra"),
         "figures.colour_group: not applicable in design areas"),
        ("areas", "area.group", lambda s: s["area"].update(group=copy.deepcopy(vt["area"]["group"])),
         "area.group: not applicable in design areas"),
        ("areas", "outcomes[].outside_grid", lambda s: s["outcomes"][0].update(outside_grid=dict(og0)),
         "no unit stands outside a grid of strata in design areas"),
        ("areas", "rules.outside_grid declare", lambda s: s.update(rules={"outside_grid": "declare"}),
         "rules.outside_grid 'declare'"),
        ("areas", "H2 among the sensitivity analyses", lambda s: s.update(masking={"sensitivity": ["H2", "H6"]}),
         "masking.sensitivity ['H2']: not applicable in design areas"),
        ("areas", "one area (V3)", lambda s: s["area"].update(categories=s["area"]["categories"][:1]),
         "the design is design: strata"),
        ("areas", "the plural of the area missing (the review of STOP B of v1.5.0, F4)", lambda s: s["area"].pop("plural"),
         "area.plural missing: the hub forms no plural. Question for the user: the plural of 'region'?"),
        ("strata", "an area block", lambda s: s.update(area=copy.deepcopy(vt["area"])), "design strata has no area"),
        ("strata", "an area block with area.group only", lambda s: s.update(area={"group": copy.deepcopy(vt["area"]["group"])}),
         "the specification gives area.group"),
        ("strata", "exclude_area_periods", lambda s: s.update(exclude_area_periods=[
            {"area": "all", "period": "2025-01", "reason": "a reason", "source": "a source"}]),
         "exclude_area_periods: design strata has no area"),
        ("strata", "twin_dimension", lambda s: s.update(twin_dimension="sex"),
         "twin_dimension: not applicable in design strata"),
        ("strata", "figures.category_order", lambda s: s["figures"].update(category_order={"sex": ["Kvinnor", "Män"]}),
         "figures.category_order: not applicable in design strata"),
        ("strata", "figures.examples", lambda s: s["figures"].update(examples=["AB", "M", "AC"]),
         "figures.examples: the areas of the figures do not exist in design strata"),
        ("strata", "figures.colour_group", lambda s: s["figures"].update(colour_group="norra"),
         "figures.colour_group: the areas of the figures do not exist in design strata"),
        ("strata", "source.unreported_expected", lambda s: s["source"].update(unreported_expected=[
            {"area": "Halland", "periods": "all", "source": "a source"}]), "source.unreported_expected: design strata"),
        ("strata", "source.breaks with named areas", lambda s: s["source"].update(breaks=[
            {"areas": ["Halland"], "first_period": s["period"]["periods"][0], "event": "a new system", "source": "a source"}]),
         "source.breaks[0].areas"),
        ("strata", "no dimension", lambda s: s.update(sociodemographic=[]), "no dimension in design strata"),
        ("strata", "a single stratum", lambda s: s.update(sociodemographic=[dict(copy.deepcopy(vt["sociodemographic"][0]),
            categories=copy.deepcopy(vt["sociodemographic"][0]["categories"][:1]))]), "1 stratum in design strata"),
        ("strata", "H6 among the sensitivity analyses", lambda s: s.update(masking={"sensitivity": ["H5", "H6"]}),
         "masking.sensitivity ['H6']: not applicable in design strata"),
        ("two_level", "no dimension", lambda s: s.update(sociodemographic=[]), "no dimension in design two_level"),
        ("both", "an unknown design", lambda s: None, "design 'both'"),
    ]
    caught = []
    for d, what, change, must in V25_ROWS:
        s = areas_base() if d == "areas" else strata_base() if d == "strata" else copy.deepcopy(vt)
        if d == "both":
            s["design"] = "both"
        change(s)
        try:
            load(s, tmp)
            caught.append((d, what, False, "loaded"))
        except specmod.SpecError as e:
            caught.append((d, what, must in str(e), str(e)[:220]))
    for d, what, ok, det in caught:
        res.append((f"V25 planted error, design {d}: {what} refused with its question", ok, det))

    # ---- V26 (v1.5.0): source.pdf_table --------------------------------------------------------------------------
    from hub import pdf_table as PT
    gpdf = os.path.join(ROOT, "tests", "golden", "pdf")
    rec = PT.extract(os.path.join(gpdf, "input", "bmjopen-2022-063117.pdf"), "bmj_table2",       # v1.6.0, 4.4: by name
                     os.path.join(tmp, "pdf"), stem="bmj_table2")
    pt0 = {"pdf": os.path.join(gpdf, "input", "bmjopen-2022-063117.pdf"), "sha256": rec["pdf"]["sha256"],
           "profile": "bmj_table2", "record": os.path.join(tmp, "pdf", "bmj_table2_extraction.json"),
           "doi": "10.1136/bmjopen-2022-063117", "page": 7, "table": 2}
    s26 = areas_base()
    s26["source"]["pdf_table"] = dict(pt0)
    try:
        load(s26, tmp)
        res.append(("V26 clean control: a spec of design areas with the published table of BMJ Table 2 loads", True, ""))
    except specmod.SpecError as e:
        res.append(("V26 clean control: a spec of design areas with the published table of BMJ Table 2 loads", False,
                    str(e)[:200]))
    for what, change, base_, must in (
            ("a SHA-256 of the PDF that differs", lambda t: t.update(sha256="0" * 64), areas_base, "SHA-256 differs"),
            ("no SHA-256 of the PDF", lambda t: t.pop("sha256"), areas_base, "source.pdf_table.sha256 missing"),
            ("a DOI that differs from the table profile", lambda t: t.update(doi="10.1186/s12913-025-13335-y"), areas_base,
             "source.pdf_table.doi"),
            ("a table of areas in design strata", lambda t: None, strata_base, "the table profile reads grouping 'areas'"),
            ("v1.6.0 (4.4): a table profile named that is not an approved profile of profiles/tables/",
             lambda t: t.update(profile="bmj_table9"), areas_base, "is not an approved profile of profiles/tables/"),
            ("v1.6.0 (4.4): the PDF of another article with an approved profile",
             lambda t: t.update(pdf=os.path.join(gpdf, "input", "s12913-025-13335-y.pdf"),
                                sha256=PT.sha256_file(os.path.join(gpdf, "input", "s12913-025-13335-y.pdf"))),
             areas_base, "differs from the pdf_sha256 of the table profile bmj_table2")):
        sx = base_()
        sx["source"]["pdf_table"] = dict(pt0)
        change(sx["source"]["pdf_table"])
        try:
            load(sx, tmp)
            res.append((f"V26 planted error: {what} refused", False, "loaded"))
        except specmod.SpecError as e:
            res.append((f"V26 planted error: {what} refused", must in str(e), str(e)[:220]))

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
    # v1.3.0: the records of the specification (V14 to V17)
    ok_all = dict(status="preliminary",
                  rerun_of=dict(spec_sha256="0" * 64, release="v1.2.0", delivered="2026-11-24", run=1, changes="The status."))
    s = copy.deepcopy(vt)
    s.update(ok_all)
    s["source"]["breaks"] = [dict(areas="all", first_period=str(vt["period"]["periods"][1]), event="An event.", source="A note."),
                             dict(areas=[vt["area"]["categories"][0]["label"]], first_period=str(vt["period"]["periods"][0]),
                                  event="An event.", source="A note.")]
    s["exclude_area_periods"] = [dict(area=vt["area"]["categories"][0]["label"], period=str(vt["period"]["periods"][2]),
                                      reason="A reason.", source="A source.")]
    try:
        load(s, tmp)
        good = True
    except specmod.SpecError as e:
        good = str(e)
    res.append(("v1.3.0 status, rerun_of, source.breaks and exclude_area_periods load when valid", good is True,
                "" if good is True else good[:200]))
    p0 = str(vt["period"]["periods"][0])
    a0 = vt["area"]["categories"][0]["label"]
    refused("V14 a break in a period outside the periods refused",
            lambda s: s["source"].update(breaks=[dict(areas="all", first_period="2024-01", event="E.", source="S.")]),
            "source.breaks[0].first_period")
    refused("V14 a break in an unknown area refused",
            lambda s: s["source"].update(breaks=[dict(areas=["Region X"], first_period=p0, event="E.", source="S.")]),
            "source.breaks[0].areas")
    refused("V15 a left-out area-period with an unknown area refused",
            lambda s: s.update(exclude_area_periods=[dict(area="Region X", period=p0, reason="R.", source="S.")]),
            "exclude_area_periods[0].area")
    refused("V15 a left-out area-period with an unknown period refused",
            lambda s: s.update(exclude_area_periods=[dict(area=a0, period="2024-01", reason="R.", source="S.")]),
            "exclude_area_periods[0].period")
    refused("V15 a left-out area-period without a reason refused",
            lambda s: s.update(exclude_area_periods=[dict(area=a0, period=p0, source="S.")]),
            "exclude_area_periods[0].reason")
    refused("V15 a left-out area-period without a source refused",
            lambda s: s.update(exclude_area_periods=[dict(area=a0, period=p0, reason="R.")]),
            "exclude_area_periods[0].source")
    refused("V16 a status other than preliminary or final refused", lambda s: s.update(status="draft"),
            "status 'draft' must be preliminary or final")
    refused("V17 a rerun_of with an invalid SHA-256 refused",
            lambda s: s.update(rerun_of=dict(ok_all["rerun_of"], spec_sha256="abc")), "rerun_of.spec_sha256")
    # C1: the texts of the specification checked at locking
    s = copy.deepcopy(vt)
    s["outcomes"][0]["outside_grid"] = dict(meaning="Contacts outside the published categories.",
                                            source="Socialstyrelsen, one answer", n=5, cases=1)
    p_ = os.path.join(tmp, "c1.yaml")
    with open(p_, "w", encoding="utf-8") as f:
        yaml.safe_dump(s, f, sort_keys=False, allow_unicode=True)
    try:
        specmod.lock(p_, tmp)
        msg = ""
    except specmod.SpecError as e:
        msg = str(e)
    res.append(("C1 planted: the number word 'one' in outcomes[].outside_grid.source stops the locking with the path and "
                "the word", "outside_grid.source: a number word 'one'" in msg, msg[:200]))
    # V29 (v1.6.0, task item 4.3; D10): the definition of the denominator, a quoted text checked at locking
    for what, bad, mark in (("a number word", "persons of the two quarters", "a number word 'two'"),
                            ("a semicolon", "persons of the area; the quarter", "a semicolon")):
        s = copy.deepcopy(vt)
        s["outcomes"][0]["denominator_definition"] = bad
        p_ = os.path.join(tmp, "v29.yaml")
        with open(p_, "w", encoding="utf-8") as f:
            yaml.safe_dump(s, f, sort_keys=False, allow_unicode=True)
        try:
            specmod.lock(p_, tmp)
            msg = ""
        except specmod.SpecError as e:
            msg = str(e)
        res.append((f"V29 planted: {what} in outcomes[].denominator_definition stops the locking with the path and the "
                    f"finding", "denominator_definition" in msg and mark in msg, msg[:200]))
    refused("V29 a denominator_definition that is not a text refused",
            lambda s: s["outcomes"][0].update(denominator_definition=["contacts"]), "denominator_definition must be a text")
    clean = []
    for sp_ in (VT, MALMO, os.path.join(ROOT, "tests", "synthetic", "second_long.yaml"),
                os.path.join(ROOT, "tests", "synthetic", "second_microdata.yaml")):
        clean += [f"{os.path.basename(sp_)}: {x}" for x in specmod.text_problems(specmod.load(sp_, data=False))]
    res.append(("C1 clean control: the texts of the golden and synthetic specs pass the checks of the locking", not clean,
                "; ".join(clean)[:300]))
    # V28 (v1.6.0, task item 1.1; D3): the characters of a period, refused at locking with the question
    def lock_msg(change, name):
        s_ = copy.deepcopy(vt)
        change(s_)
        q_ = os.path.join(tmp, f"{name}.yaml")
        with open(q_, "w", encoding="utf-8") as f:
            yaml.safe_dump(s_, f, sort_keys=False, allow_unicode=True)
        try:
            specmod.lock(q_, tmp)
            return ""
        except specmod.SpecError as e:
            return str(e)
    last = str(vt["period"]["periods"][-1])
    for what, bad in (("a space", last.replace("-", " ")), ("a full stop", last.replace("-", ".")),
                      ("a slash", last.replace("-", "/"))):
        msg = lock_msg(lambda s_: s_["period"].update(periods=[str(x) for x in s_["period"]["periods"][:-1]] + [bad]),
                       "v28")
        res.append((f"V28 planted: a period with {what} ({bad!r}) refused at locking with its question",
                    f"the period {bad!r} holds a character" in msg and "Question for the user: the period written" in msg,
                    msg[:200]))
    clean28 = [x for pp in ("2011–2013", "2025-07", "cross-section", "2026_Q1", "2026")
               for x in specmod.period_problems({"period": {"periods": [pp]}})]
    clean28 += [x for sp_ in (VT, MALMO) for x in specmod.period_problems(specmod.load(sp_, data=False))]
    res.append(("V28 clean control: 2011–2013, 2025-07, cross-section, 2026_Q1, 2026 and the periods of the golden VT "
                "and Malmö specs pass", not clean28, "; ".join(clean28)[:200]))
    # v1.6.0, task item 1.2 (D21): the terms of one grouping in the quoted texts, refused at locking with the question
    from hub import check_report as CR

    def lock_spec(s_, name):
        q_ = os.path.join(tmp, f"{name}.yaml")
        with open(q_, "w", encoding="utf-8") as f:
            yaml.safe_dump(s_, f, sort_keys=False, allow_unicode=True)
        try:
            specmod.lock(q_, tmp)
            return ""
        except specmod.SpecError as e:
            return str(e)
    bm_word = dict(value=20, source="the national target of the care guarantee",
                   published=dict(value=80, wording="at least 80% of contacts within 90 days in the sociodemographic strata"))
    G_ROWS = [
        ("areas", "the wording of the benchmark (a text of the benchmark that is not its source)",
         lambda s_: s_["outcomes"][0].update(benchmark=copy.deepcopy(bm_word)), "benchmark.published.wording",
         "sociodemographic strata"),
        ("areas", "the direction", lambda s_: s_["outcomes"][0].update(
            direction="A higher share is worse in the sociodemographic strata."), ".direction", "sociodemographic strata"),
        ("areas", "the purpose", lambda s_: s_.update(purpose="To compare the strata within each region."), "purpose",
         "strata within each region"),
        ("strata", "the purpose", lambda s_: s_.update(purpose="To describe the strata, with the area alone beside them."),
         "purpose", "area alone"),
        ("strata", "the Swedish title of the report", lambda s_: s_["report"].setdefault("sv", {}).update(
            title="Långa väntetider med områden som enda kontext"), "report.sv.title", "med områden som enda kontext"),
    ]
    for d, what, change, path_, word in G_ROWS:
        s_ = areas_base() if d == "areas" else strata_base()
        change(s_)
        msg = lock_spec(s_, "g12")
        res.append((f"1.2 planted, design {d}: {what} naming the level held at one value refused at locking with its "
                    f"question", f"{path_}: a word about the level held at one value" in msg and repr(word) in msg
                    and "Question for the user: the text rewritten without it" in msg, msg[:220]))
    clean12 = []
    for d, what, change, path_, word in G_ROWS:
        s_ = copy.deepcopy(vt)
        change(s_)
        m_ = lock_spec(s_, "g12c")
        if m_:
            clean12.append(f"{what}: {m_[:120]}")
    res.append(("1.2 clean control: the same texts lock in design two_level", not clean12, "; ".join(clean12)[:300]))
    gp = sorted(os.path.join(ROOT, "tests", "golden", "pdf", "specs", f) for f in
                os.listdir(os.path.join(ROOT, "tests", "golden", "pdf", "specs")) if f.endswith(".yaml"))
    clean12 = [f"{os.path.basename(x)}: {y}" for x in gp for y in specmod.text_problems(specmod.load(x, data=False))]
    res.append((f"1.2 clean control: the texts of the {len(gp)} golden PDF specifications pass, in design areas and "
                f"strata", len(gp) == 4 and not clean12, "; ".join(clean12)[:300]))
    # D21: a citation is set aside at locking and in C32, the same words outside it are found by C32
    title = "Table 1 of a report, waiting times per stratum and region"
    s_ = areas_base()
    s_["source"]["dataset"] = title
    s_["outcomes"][0]["benchmark"] = dict(value=20, source="the national target for the sociodemographic strata")
    msg = lock_spec(s_, "d21")
    res.append(("D21 clean control, design areas: a dataset title with 'per stratum' and a benchmark source naming the "
                "sociodemographic strata lock (citations set aside)", msg == "", msg[:220]))
    na = CR.NOT_APPLICABLE["en"]
    report = (f"# Report\n\n## Analysis summary\n\nSource: {title}, https://example.org, extracted 7 December 2026. "
              f"The benchmark is a share of at most 20%. Source of the benchmark: the national target for the\n"
              f"sociodemographic strata.\n\n## Question 2. The strata\n\n{na}\n\n## Question 4. The modification\n\n"
              f"{na}\n\n## References\n\n")
    f32, l32 = CR.check_one_grouping(s_, report)
    res.append(("D21 clean control: C32 sets aside the rendered dataset title and benchmark source, the second broken "
                "across a line", f32 == 0, "; ".join(l32)[:300]))
    f32, l32 = CR.check_one_grouping(s_, report.replace("## Question 2.", "The shares per stratum differ.\n\n## Question 2."))
    res.append(("D21 planted: the same words outside the citation fail C32", f32 == 1 and "per stratum" in l32[0],
                "; ".join(l32)[:300]))
    # D6: validation without the data
    s = copy.deepcopy(vt)
    s["source"]["files"][0]["path"] = os.path.join(tmp, "no_such_file.xlsx")
    p_ = os.path.join(tmp, "d6.yaml")
    with open(p_, "w", encoding="utf-8") as f:
        yaml.safe_dump(s, f, sort_keys=False, allow_unicode=True)
    try:
        specmod.load(p_, data=False)
        nodata = True
    except specmod.SpecError:
        nodata = False
    try:
        specmod.load(p_)
        withdata = False
    except specmod.SpecError as e:
        withdata = "source file not found" in str(e)
    res.append(("D6: a spec whose data file is missing loads with data=False (the check of a text) and is refused "
                "otherwise", nodata and withdata, ""))
    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + d if d and not ok else ''}")
    print(f"unit/test_scope: {n_ok} of {len(res)} checks passed")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
