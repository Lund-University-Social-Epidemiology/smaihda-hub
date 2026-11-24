"""
hub/spec.py: the analysis specification <ID>_spec.yaml. Loading, defaults, validation and locking.

New in the hub (no VT counterpart: the VT package held these choices in its programs and its
decision note). The default settings are those of ESS v1.39 and of the VT package (S2, S6):
minn 10, B 2000, seed 2026, within-context bootstrap, recentred and truncated percentile
intervals, classification threshold at the crude overall share.

Locking: the approved spec file is validated and hashed (SHA-256 of its bytes), and the hash, the
time, the version of the hub (VERSION) and the commits of the toolkit and the engine are written to <ID>_spec.lock.json beside it or
in an output folder. An invalid spec is refused and not locked. Every later stage checks the spec
against the lock and stops on a mismatch.

Sensitivity analyses (hub/sensitivity.py): masking.sensitivity lists the masking handlings H2 to H6 (VT
SI-3a); sensitivity_extra lists further versions, each a transformation of numerator and denominator of the
reported stratum-periods, stated as measures of the source to add (plus) and subtract (minus), with an
optional floor; weights lists survey-weight versions of a stratum table that carries the engine's four weight
sums per stratum (<prefix>_sum, _cases, _sq_cases, _sq_noncases; ESS SI-3). The main analysis is unweighted.

Words of the reports (optional; hub/report_sheet.py and hub/report_full.py write every sentence by rule from them):
units (singular, plural; default individual, individuals), outcomes[].case_words (singular, plural; default case,
cases), period.label and period.plural (the period in words; default period, and the label with an s; V7),
sociodemographic[].label (the dimension in words; default its name), area categories and sociodemographic
categories (display: label in tables; text: words in running text), report.title, report.case_definition (one
sentence that defines a case), report.data_note (sentences on the unit and the source), figures.category_order (the
order of the categories of a dimension in the figures, by label).

twin_dimension (optional): the sociodemographic dimension, by its name, over which hub/derived.py forms
the pair of the most evident modifications (rule D5). It must have two categories, or the spec is refused.
Without it, the first dimension is used when it has two categories (source DEFAULT); otherwise no pair is
formed (Johan, 2026-11-20).

The scope of v1.0.0 (Johan, 2026-11-21): where a spec departs from what v1.0.0 is built and tested for, validation
refuses it with a message that names the question for the user, and run_analysis.py warns (scope_warnings()):
  V1. report_language must be en (the reports are written in English; sv is a request for a later version).
  V2. Every outcome needs higher_is_worse: true (the classification of high-risk strata and the wording of the reports
      assume that a higher share is worse; otherwise the unfavourable case is analysed instead).
  V3. At least two areas (S-MAIHDA needs an area level; a design of strata only is outside v1.0.0).
  V4. period.pooled false and a primary masking handling other than complete_case are refused with their questions.
  V5. scope_warnings(): areas, sociodemographic strata or outcomes beyond the ranges whose layout the tests have
      rendered (TESTED) give a warning in the analysis log, not a stop, with the question of how the report sheet and
      the figures should present them.
  V6. outcomes[].benchmark (optional; Johan, 2026-11-21): a benchmark (target) share for the analysed case, where a
      higher share is worse, so that it is met at or below it: value, a share from 0 to 100 (percent), and source, where
      it comes from in words. A benchmark stated for the published direction (at least 80% completed within 90 days)
      is converted by the analysis chat to the case (at most 20% long waits) and recorded with published: value (the
      stated share, 0 to 100) and wording (the statement in words); value must then be 100 minus published.value.
      Anything else is refused at locking with its question.
  V7. period.plural (optional; Johan's review of 65c3feb, 2026-11-22): the plural of the period word, as units and the
      area have theirs, so that no sentence forms it by adding an s to the label ("census", "censuses"). The default is
      the label with an s, which every spec of the tests uses, so that no earlier output changes.
  V8. combination() (Johan's review of f447220, 2026-11-22): the words for a combination of two words of the spec, the
      hyphenated compound where both are single words ("region-month", "region-months", "stratum-months"), and
      "combination of <first> and <second>" where either has more than one word ("combinations of European country and
      census"), since a hyphen that joins a word of more than one word reads as joining its last word only ("European
      country-census"). asd_words(): "region-sociodemographic (A-SD)" where the area is a single word, else the generic
      term of the ESS preprint, "area-sociodemographic". Every spec of the tests has single words, so that no earlier
      output changes.
  V10. settings.threshold (v1.1.0; Johan, STOP A of 2026-11-23): the hub classifies the high-risk strata at the crude
      overall share only (hub/run_engine.py), and a spec with another threshold is refused at locking with its question,
      where v1.0.x stopped only when the engine ran.
  V11. report_language (v1.1.0, item 6): en or sv, the language of the report sheet; the full report, the data report,
      the analysis log and the keys files are in English. With sv, the Swedish words of the sheet are required (sv_problems()).
  V12. source.profile (v1.1.0, item 5): the name of a profile of profiles/ or the path of a profile file, validated against
      the schema of hub/profile.py; its SHA-256 is locked with the spec and checked by check_lock().
  V13. outcomes[].outside_grid (v1.2.0, item 4): the declaration of units in the published totals outside the stratum
      grid, with meaning, source, n and cases; validated by outside_grid_problems(), and n and cases required at locking.
  V9. single_period() (v1.0.1, request 1; Johan, STOP A of 2026-11-23, rule b): with one period (a cross-section) an
      area-period is an area and a stratum-period a stratum, so area_period() and stratum_period() give the words of
      the area and of the stratum ("in 25 of the 25 areas", "the masked strata"), and the generators leave out the
      sentences whose subject is the area-periods, reported or not, and the anomaly rule (rule a). With more than one
      period nothing changes.
"""
import copy
import datetime
import hashlib
import json
import os
import re
import subprocess

import yaml

from hub import profile as profmod

HUB_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DEFAULT_SETTINGS = {
    "minn": 10,
    "B": 2000,
    "seed": 2026,
    "bootstrap": "within-context",
    "interval": "recentred and truncated percentile",
    "threshold": "crude overall share",
    "small_stratum": 30,            # strata below this size are left out of the figures and of the ranges of the text (ESS)
    "anomaly": {"rule": "national_share", "low": 0.5, "high": 2.0},
}
DEFAULT_MASKING = {"primary": "complete_case", "sensitivity": ["H2", "H3", "H4", "H5", "H6"]}
MASKING_HANDLINGS = ("H2", "H3", "H4", "H5", "H6")     # hub/sensitivity.py (VT SI-3a)
TAG_RE = re.compile(r"^[A-Z][A-Z0-9]{1,5}$")

LANGUAGES = ("en", "sv")                 # V11 (v1.1.0): the language of the report sheet; the full report is in English
REQUIRED = ["id", "purpose", "level", "report_language", "source", "outcomes", "area",
            "sociodemographic", "period"]
ID_RE = re.compile(r"^[A-Z0-9]+-\d{8}-[a-z0-9][a-z0-9-]*$")
ALIAS_RE = re.compile(r"^[a-z]{2,3}$")
RESERVED_ALIASES = {"sd", "re"}          # sd.labels, sd.words, re.* of the key catalogue (hub/catalogue.py)


class SpecError(Exception):
    pass


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load(path, data=True):
    """The spec with its defaults, validated. data=False (v1.3.0, D6 and A5): the data files and a profile file given by
    its path are not required, for a command that reads no data (the check of a text, hub/check_report.py)."""
    with open(path, encoding="utf-8") as f:
        spec = yaml.safe_load(f)
    spec = with_defaults(spec)
    validate(spec, os.path.dirname(os.path.abspath(path)), data=data)
    return spec


def with_defaults(spec):
    s = copy.deepcopy(spec)
    st = copy.deepcopy(DEFAULT_SETTINGS)
    for k, v in (s.get("settings") or {}).items():
        if isinstance(v, dict) and isinstance(st.get(k), dict):
            st[k].update(v)
        else:
            st[k] = v
    s["settings"] = st
    m = copy.deepcopy(DEFAULT_MASKING)
    m.update(s.get("masking") or {})
    s["masking"] = m
    s["sensitivity_extra"] = s.get("sensitivity_extra") or []
    s["weights"] = s.get("weights") or []
    s.setdefault("design_constants", [])
    s["figures"] = s.get("figures") or {}
    s["report"] = s.get("report") or {}
    s["units"] = s.get("units") or {"singular": "individual", "plural": "individuals"}
    for o in s.get("outcomes") or []:
        o.setdefault("case_words", {"singular": "case", "plural": "cases"})
    for d in s.get("sociodemographic") or []:
        d.setdefault("label", d.get("name"))
    if isinstance(s.get("period"), dict):                       # V7: the plural of the period word comes from the spec
        s["period"].setdefault("label", "period")
        s["period"].setdefault("plural", s["period"]["label"] + "s")
    s.setdefault("toolkit", {})
    return s


def _err(errors, msg):
    errors.append(msg)


TESTED = {"areas": (3, 25), "strata": (2, 12), "outcomes": (1, 2)}   # rendered in the tests (VT, Malmö, S8, synthetic)


def scope_warnings(spec):
    """V5. Warnings, not stops, for a spec whose numbers of areas, sociodemographic strata or outcomes lie outside the
    ranges whose layout the tests have rendered. Each names the question for the user."""
    n_sd = 1
    for d in spec["sociodemographic"]:
        n_sd *= len(d["categories"])
    have = {"areas": len(spec["area"]["categories"]), "strata": n_sd, "outcomes": len(spec["outcomes"])}
    out = []
    for k, (lo, hi) in TESTED.items():
        if not lo <= have[k] <= hi:
            out.append(f"{have[k]} {k}, outside the tested range {lo} to {hi}: the report sheet (page 1), Figure S2 (one "
                       f"spoke per area) and the heatmaps have not been checked for layout at this size. Question for the "
                       f"user: how should the sheet and the figures present the areas and strata (all of them, the highest "
                       f"and lowest strata and areas, the larger areas, one sheet per group, or the full report only)? "
                       f"the hub renders all of them; anything else is a request for a later version")
    return out


def sv_problems(spec):
    """V11 (v1.1.0, item 6): with report_language sv, the Swedish words that the report sheet writes, each a non-empty
    text in the sv block beside its English word (hub/sv.py). Returns the fields that are missing."""
    miss = []

    def need(node, keys, where):
        sv = (node or {}).get("sv") if isinstance(node, dict) else None
        for k in keys:
            if not (isinstance(sv, dict) and isinstance(sv.get(k), str) and sv[k].strip()):
                miss.append(f"{where}.sv.{k}")
    need(spec.get("units"), ("singular", "plural"), "units")
    for i, o in enumerate(spec.get("outcomes") or []):
        need(o, ("label",), f"outcomes[{o.get('alias', i)}]")
        need(o.get("case_words"), ("singular", "plural"), f"outcomes[{o.get('alias', i)}].case_words")
    need(spec.get("area"), ("label", "plural"), "area")
    if (spec.get("area") or {}).get("group"):
        need(spec["area"]["group"], ("label",), "area.group")
    for c in (spec.get("area") or {}).get("categories") or []:
        sv = c.get("sv")
        if sv is not None and not (isinstance(sv, dict) and isinstance(sv.get("name"), str) and sv["name"].strip()):
            miss.append(f"area.categories[{c.get('label')}].sv.name")
    for d in spec.get("sociodemographic") or []:
        need(d, ("label",), f"sociodemographic[{d.get('name')}]")
        for c in d.get("categories") or []:
            need(c, ("display", "text"), f"sociodemographic[{d.get('name')}].categories[{c.get('label')}]")
    need(spec.get("period"), ("label", "plural"), "period")
    rep = spec.get("report") or {}
    need(rep, [k for k in ("title", "case_definition", "data_note") if rep.get(k)], "report")
    if (spec.get("source") or {}).get("sv") is not None:                    # optional: the Swedish name of the dataset
        need(spec["source"], ("dataset",), "source")
    return miss


def outside_grid_problems(o, at_lock=False):
    """V13 (v1.2.0, item 4; Johan, STOP A of 2026-11-24): outcomes[].outside_grid, optional, declares units in the
    published totals that belong to no stratum (a category of a sociodemographic dimension outside the published ones):
    meaning and source, each in words, and n and cases, the totals of the analysed periods, which the draft of stage 1
    gives and the locking requires. The build derives them where no cell of the area-period is masked and checks them
    (hub/build_strata.py B18). Returns the problems, each naming the field."""
    og = o.get("outside_grid")
    if og is None:
        return []
    pre = f"outcome {o.get('alias')}: outside_grid"
    if not isinstance(og, dict):
        return [f"{pre} must be a mapping with meaning, source, n and cases"]
    e = []
    extra = sorted(set(og) - {"meaning", "source", "n", "cases"})
    if extra:
        e.append(f"{pre}: unknown field(s) {extra}; the fields are meaning, source, n and cases")
    for k, what in (("meaning", "what the units outside the stratum grid are, in a sentence"),
                    ("source", "where that comes from, in words")):
        if not (isinstance(og.get(k), str) and og[k].strip()):
            e.append(f"{pre}.{k} must say {what}")
    isint = lambda x: isinstance(x, int) and not isinstance(x, bool)
    if "n" in og and not (isint(og["n"]) and og["n"] >= 1):
        e.append(f"{pre}.n must be the number of units outside the stratum grid, from 1")
    if "cases" in og and not (isint(og["cases"]) and 0 <= og["cases"] <= (og["n"] if isint(og.get("n")) else og["cases"])):
        e.append(f"{pre}.cases must be the number of cases among them, from 0 to n")
    if at_lock and not ("n" in og and "cases" in og):
        e.append(f"{pre}: n and cases are required when the specification is locked. Question for the user: take them "
                 f"from the draft of stage 1 (<ID>_spec_draft.yaml), as the checksums, and check them against the data report")
    return e


def validate(spec, base_dir=".", data=True):
    e = []
    for k in REQUIRED:
        if k not in spec:
            _err(e, f"missing field: {k}")
    if e:
        raise SpecError("; ".join(e))
    if not ID_RE.match(str(spec["id"])):
        _err(e, f"id {spec['id']!r} is not <SOURCE>-<YYYYMMDD>-<short name>")
    if spec["level"] not in ("standard", "publication"):
        _err(e, "level must be standard or publication")
    if spec["report_language"] not in LANGUAGES:                                             # V1, scope A; V11
        _err(e, f"report_language {spec['report_language']!r}: the hub writes the full report in English and the report "
                "sheet in English (en) or Swedish (sv). Question for the user: the language of the report sheet, English or "
                "Swedish? Reports in another language are a request for a later version")
    if spec["report_language"] == "sv":                                                      # V11
        miss = sv_problems(spec)
        if miss:
            _err(e, f"report_language sv: the Swedish words of the report sheet are missing: {', '.join(miss)}. Question "
                    "for the user: the words of the report sheet in Swedish (request, section 4), each in the sv block "
                    "beside its English word")
    src = spec["source"]
    for k in ("profile", "dataset", "extract_date", "legal_status", "licence", "files"):
        if k not in src:
            _err(e, f"source.{k} missing")
    if "profile" in src and (data or not profmod.is_path(src["profile"])):                 # V12; D6, A5
        try:
            profmod.load(src["profile"], base_dir)
        except profmod.ProfileError as ex:
            _err(e, str(ex))
    for f in (src.get("files", []) if data else []):                                         # D6
        p = f["path"] if os.path.isabs(f["path"]) else os.path.join(base_dir, f["path"])
        if not os.path.exists(p):
            _err(e, f"source file not found: {f['path']}")
        elif f.get("sha256") and sha256_file(p) != f["sha256"]:
            _err(e, f"source file {f['path']}: SHA-256 differs from the spec")
    aliases = [o.get("alias") for o in spec["outcomes"]]
    if len(set(aliases)) != len(aliases):
        _err(e, "outcome aliases are not unique")
    for o in spec["outcomes"]:
        for k in ("alias", "label", "case", "denominator", "direction"):
            if k not in o:
                _err(e, f"outcome {o.get('alias')}: {k} missing")
        if o.get("higher_is_worse") is not True:                                            # V2, scope B
            _err(e, f"outcome {o.get('alias')}: higher_is_worse must be true. The hub classifies high-risk strata and "
                    "words its reports (Rose's prevention paradox, the strata below the overall share) for a share where "
                    "a higher share is worse. Question for the user: is a higher share worse? If not, which unfavourable "
                    "case is analysed instead (as the waiting-time study counts waits over 90 days instead of the "
                    "published share within 90 days)?")
        bm = o.get("benchmark")                                                             # V6
        if bm is not None:
            pre = f"outcome {o.get('alias')}: benchmark"
            isnum = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
            if not isinstance(bm, dict):
                _err(e, f"{pre} must be a mapping with value and source")
            else:
                extra = sorted(set(bm) - {"value", "source", "published"})
                if extra:
                    _err(e, f"{pre}: unknown field(s) {extra}; the fields are value, source and published")
                if not (isnum(bm.get("value")) and 0 <= bm["value"] <= 100):
                    _err(e, f"{pre}.value must be a share from 0 to 100 (percent) of the analysed case, met at or below it")
                if not (isinstance(bm.get("source"), str) and bm["source"].strip()):
                    _err(e, f"{pre}.source must say where the benchmark comes from, in words")
                pub = bm.get("published")
                if pub is not None:
                    if not (isinstance(pub, dict) and isnum(pub.get("value")) and 0 <= pub["value"] <= 100
                            and isinstance(pub.get("wording"), str) and pub["wording"].strip()):
                        _err(e, f"{pre}.published needs value (the share stated for the published direction, 0 to 100) "
                                "and wording (the statement in words)")
                    elif isnum(bm.get("value")) and abs(bm["value"] - (100 - pub["value"])) > 1e-9:
                        _err(e, f"{pre}.value {bm['value']} is not 100 minus published.value {pub['value']}. A benchmark "
                                "stated for the published direction is converted to the analysed case, where a higher share "
                                "is worse (at least 80% completed within 90 days is at most 20% long waits). Question for "
                                "the user: which value applies to the analysed case?")
        e.extend(outside_grid_problems(o))                                                   # V13
        if not ALIAS_RE.match(str(o.get("alias", ""))):
            _err(e, f"outcome alias {o.get('alias')!r} is not 2 to 3 lower-case letters")
        elif o["alias"] in RESERVED_ALIASES:
            _err(e, f"outcome alias {o['alias']!r} is reserved: it begins keys of the catalogue that are not per outcome")
    a = spec["area"]
    for k in ("variable", "label", "plural", "categories"):
        if k not in a:
            _err(e, f"area.{k} missing")
    if len(a.get("categories", [])) < 2:                                                    # V3, scope C
        _err(e, f"area: {len(a.get('categories', []))} categories; S-MAIHDA needs at least two areas. Question for the "
                "user: which area level (region, municipality, care unit or another organisational unit)? A design "
                "without a geographic or organisational context, such as strata only, is outside the hub and is a "
                "request for a later version")
    codes = [c.get("code") for c in a.get("categories", [])]
    if None not in codes and len(set(codes)) != len(codes):
        _err(e, "area codes are not unique")
    for d in spec["sociodemographic"]:
        for k in ("variable", "name", "categories"):
            if k not in d:
                _err(e, f"sociodemographic dimension {d.get('name')}: {k} missing")
    if not spec["period"].get("pooled", True):
        _err(e, "period.pooled false is not supported by the hub: the periods are pooled into one analysis. Question for "
                "the user: should the periods be pooled, or analysed one by one (a separate spec per period; an "
                "analysis per period in one spec is a request for a later version)?")
    st = spec["settings"]
    if not (isinstance(st["minn"], int) and st["minn"] > 0):
        _err(e, "settings.minn must be a positive integer")
    if not (isinstance(st["B"], int) and st["B"] > 0):
        _err(e, "settings.B must be a positive integer")
    if st["threshold"] != DEFAULT_SETTINGS["threshold"]:                                    # V10
        _err(e, f"settings.threshold {st['threshold']!r}: the hub classifies a stratum as high risk at or above the crude "
                "overall share, its only threshold. Question for the user: is a stratum high risk at or above the overall "
                "share? Another threshold is a request for a later version")
    an = st["anomaly"]
    if an["rule"] not in ("national_share", "own_median"):
        _err(e, "settings.anomaly.rule must be national_share or own_median")
    if not (0 < an["low"] < 1 < an["high"]):
        _err(e, "settings.anomaly thresholds must satisfy 0 < low < 1 < high")
    for dc in spec["design_constants"]:
        if "value" not in dc or "meaning" not in dc:
            _err(e, "design_constants entries need value and meaning")
    m = spec["masking"]
    if m.get("primary") != "complete_case":
        _err(e, "masking.primary must be complete_case, the only primary handling of the hub; the handlings H2 to H6 "
                "are run as sensitivity analyses. Question for the user: is complete case acceptable as the primary "
                "handling, with the others as sensitivity analyses?")
    bad = [h for h in m.get("sensitivity") or [] if h not in MASKING_HANDLINGS]
    if bad:
        _err(e, f"masking.sensitivity: unknown handling(s) {bad}; known: {sorted(MASKING_HANDLINGS)}")
    measures = spec["source"].get("measures")
    tags = set()
    for x in spec["sensitivity_extra"]:
        tag = x.get("tag")
        if not (isinstance(tag, str) and TAG_RE.match(tag)) or tag in MASKING_HANDLINGS or tag in tags:
            _err(e, f"sensitivity_extra: tag {tag!r} must be unique, 2 to 6 upper-case letters or digits, and not H2 to H6")
        tags.add(tag)
        if not x.get("label"):
            _err(e, f"sensitivity_extra {tag}: label missing")
        for part in ("case", "denominator"):
            t = x.get(part)
            if not isinstance(t, dict) or not t.get("plus"):
                _err(e, f"sensitivity_extra {tag}: {part} needs plus (a list of measures) and may have minus and floor")
                continue
            unknown = [mm for mm in (t.get("plus") or []) + (t.get("minus") or []) if measures and mm not in measures]
            if unknown:
                _err(e, f"sensitivity_extra {tag}: {part}: measures {unknown} are not in source.measures")
        for al in x.get("outcomes") or []:
            if al not in aliases:
                _err(e, f"sensitivity_extra {tag}: outcome {al!r} is not an outcome alias")
    for w in spec["weights"]:
        if not (isinstance(w.get("prefix"), str) and w["prefix"]) or not w.get("label"):
            _err(e, "weights entries need prefix (the engine's column prefix: <prefix>_sum, _cases, _sq_cases, _sq_noncases) and label")
    for dn, order in (spec["figures"].get("category_order") or {}).items():
        d = next((d for d in spec["sociodemographic"] if d["name"] == dn), None)
        if d is None or sorted(order) != sorted(c["label"] for c in d["categories"]):
            _err(e, f"figures.category_order.{dn} must list every category label of the dimension {dn}, once")
    if spec.get("twin_dimension") is not None:
        names = {d.get("name"): d for d in spec["sociodemographic"]}
        tw = spec["twin_dimension"]
        if tw not in names:
            _err(e, f"twin_dimension {tw!r} is not the name of a sociodemographic dimension")
        elif len(names[tw].get("categories", [])) != 2:
            _err(e, f"twin_dimension {tw!r} has {len(names[tw].get('categories', []))} categories; the pair of the most "
                    "evident modifications is formed over a dimension with two categories")
    if e:
        raise SpecError("; ".join(e))
    return True


# ---------------------------------------------------------------- the pair of the most evident modifications
def combination(first, second, second_plural=None):
    """V8: (singular, plural) of a combination of two words of the spec: ("region-month", "region-months") where both
    are single words, else ("combination of European country and census", "combinations of European country and
    census")."""
    if " " in first.strip() or " " in second.strip():
        return f"combination of {first} and {second}", f"combinations of {first} and {second}"
    return f"{first}-{second}", f"{first}-{second_plural or second + 's'}"


def single_period(spec):
    """V9: True when the spec has one period (a cross-section)."""
    return len((spec.get("period") or {}).get("periods") or []) == 1


def area_period(spec, generic=False):
    """V8: (singular, plural) of the combination of the area and the period of the spec; generic=True uses the word
    "period" for the period (the data report). V9: with one period, the area itself ("area", "areas")."""
    if single_period(spec):
        return spec["area"]["label"], spec["area"].get("plural", spec["area"]["label"] + "s")
    per = spec.get("period") or {}
    P = "period" if generic else per.get("label", "period")
    Pp = "periods" if generic else per.get("plural", P + "s")
    return combination(spec["area"]["label"], P, Pp)


def stratum_period(spec, generic=False):
    """V8: (singular, plural) of the combination of a stratum and the period of the spec ("stratum-month"); generic=True
    uses the word "period" (the data report). V9: with one period, the stratum itself ("stratum", "strata")."""
    if single_period(spec):
        return "stratum", "strata"
    if generic:
        return "stratum-period", "stratum-periods"
    per = spec.get("period") or {}
    P = per.get("label", "period")
    return combination("stratum", P, per.get("plural", P + "s"))


def asd_words(spec):
    """V8: the adjective of the A-SD strata, "region-sociodemographic", or "area-sociodemographic" (the term of the ESS
    preprint) where the area label has more than one word."""
    A = spec["area"]["label"]
    return "area-sociodemographic" if " " in A.strip() else f"{A}-sociodemographic"


def twin_dimension(spec):
    """The sociodemographic dimension over which the pair of the most evident modifications is formed (ESS
    Section 3, rule D5 of hub/derived.py; Johan, 2026-11-20): the dimension named in twin_dimension (source USER),
    otherwise the first dimension when it has two categories (source DEFAULT), otherwise none (source DEFAULT,
    and no pair is formed). Returns (name or None, source)."""
    if spec.get("twin_dimension") is not None:
        return spec["twin_dimension"], "USER"
    first = spec["sociodemographic"][0]
    if len(first["categories"]) == 2:
        return first["name"], "DEFAULT"
    return None, "DEFAULT"


def twin_map(spec):
    """strata_sociodem_id -> the stratum with the other category of the twin dimension and the same categories of
    the other dimensions; None when no pair is formed."""
    name, _ = twin_dimension(spec)
    if name is None:
        return None
    pos = [d["name"] for d in spec["sociodemographic"]].index(name)
    by_idx = {tuple(v["idx"]): v["sd"] for v in sociodem_index(spec).values()}
    out = {}
    for idx, sd in by_idx.items():
        other = list(idx)
        other[pos] = 1 - other[pos]
        out[sd] = by_idx[tuple(other)]
    return out


# ---------------------------------------------------------------- derived structure
def sociodem_index(spec):
    """strata_sociodem_id from the order of the dimensions and of their categories:
    id = 1 + sum_i index_i * prod_{j>i} size_j  (VT: men 1-6, women 7-12)."""
    dims = spec["sociodemographic"]
    sizes = [len(d["categories"]) for d in dims]
    out = {}

    def rec(i, labels, idxs):
        if i == len(dims):
            sid, mult = 1, 1
            for k in range(len(dims) - 1, -1, -1):
                sid += idxs[k] * mult
                mult *= sizes[k]
            out[tuple(labels)] = dict(sd=sid, idx=list(idxs))
            return
        for j, c in enumerate(dims[i]["categories"]):
            rec(i + 1, labels + [c["label"]], idxs + [j])
    rec(0, [], [])
    return out


def area_codes(spec):
    cats = spec["area"]["categories"]
    return [dict(label=c["label"], code=int(c.get("code", i + 1)), short=c.get("short", str(c.get("code", i + 1))))
            for i, c in enumerate(cats)]


def global_multiplier(spec):
    n_sd = 1
    for d in spec["sociodemographic"]:
        n_sd *= len(d["categories"])
    return 10 ** len(str(n_sd))


# ---------------------------------------------------------------- locking
def git_commit(path):
    try:
        return subprocess.check_output(["git", "-C", path, "rev-parse", "HEAD"], text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except Exception:
        return None


def lock(spec_path, lock_dir=None):
    """Validates the spec and writes its lock. An invalid spec is refused (SpecError) and not locked. V13: a declaration
    of units outside the stratum grid needs its totals n and cases at locking."""
    spec = load(spec_path)
    miss = [x for o in spec["outcomes"] for x in outside_grid_problems(o, at_lock=True)]
    if miss:
        raise SpecError("; ".join(miss))
    sha = sha256_file(spec_path)
    rec = dict(spec=os.path.basename(spec_path), spec_sha256=sha,
               locked_at=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
               toolkit_version=open(os.path.join(HUB_ROOT, "VERSION"), encoding="utf-8").read().strip(),   # scope H
               toolkit_commit=git_commit(HUB_ROOT), engine_commit=git_commit(os.path.join(HUB_ROOT, "engine")),
               profile=profmod.record(spec["source"]["profile"], os.path.dirname(os.path.abspath(spec_path))))   # V12
    out = lock_path(spec_path, lock_dir)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=1)
    return rec


def lock_path(spec_path, lock_dir=None):
    """The lock file: beside the spec, or in lock_dir (an output folder) when the spec's own folder
    is not to be written, as for the specs of the tests."""
    root, _ = os.path.splitext(spec_path)
    if lock_dir:
        return os.path.join(lock_dir, os.path.basename(root) + ".lock.json")
    return root + ".lock.json"


def check_lock(spec_path, lock_dir=None):
    lp = lock_path(spec_path, lock_dir)
    if not os.path.exists(lp):
        raise SpecError(f"the spec is not locked: {lp} missing")
    with open(lp, encoding="utf-8") as f:
        rec = json.load(f)
    sha = sha256_file(spec_path)
    if sha != rec["spec_sha256"]:
        raise SpecError(f"the spec was changed after locking: SHA-256 {sha} differs from {rec['spec_sha256']}")
    check_profile_lock(spec_path, rec)
    return rec


def check_profile_lock(spec_path, rec):
    """V12: the profile of a locked spec is the one locked with it. A lock of v1.0.x holds no profile; a profile of
    profiles/ is then checked through MANIFEST.sha256 only, and a profile file given by its path stops the run."""
    with open(spec_path, encoding="utf-8") as f:
        pv = ((yaml.safe_load(f) or {}).get("source") or {}).get("profile")
    base = os.path.dirname(os.path.abspath(spec_path))
    if "profile" not in rec:
        if pv is not None and profmod.is_path(pv):
            raise SpecError(f"the lock holds no SHA-256 of the profile file {pv}: lock the spec again")
        return
    path = profmod.resolve(rec["profile"]["profile"], base)
    if not os.path.exists(path):
        raise SpecError(f"the profile {rec['profile']['profile']} locked with the spec is not found ({path})")
    sha = profmod.sha256(path)
    if sha != rec["profile"]["sha256"]:
        raise SpecError(f"the profile {rec['profile']['profile']} was changed after locking: SHA-256 {sha} differs from "
                        f"{rec['profile']['sha256']}")
