"""
The request template in Word (v1.4.0, J4; rebuilt at STOP W of 2026-12-05 from Johan's form): hub/request_template.py
and its one source, templates/request_fields.yaml.

1. The committed template holds what a fresh generation from the source holds: the same content controls in the same
   order (tags, aliases, check box or text, ticked or not, placeholder or not, the text shown) and the same paragraphs;
   its bytes are not compared. Two generations give the same bytes (fixed dates and zip times). Every tag of the source
   stands in the template once: the key of each text field, and "<field>=<value>" of each box.
2. A blank template (nothing filled in) is read with the defaults of the form (the ticked boxes, the grey 10, 30,
   "2000, 2026" and H2 to H6), and its errors are exactly the required fields and groups without a default.
3. A filled example (two outcomes, a Swedish report sheet, a unit that is a contact, two dimensions and an "Other:"
   dimension, a list of two files, the grey defaults left alone or typed over with the same text) is parsed to the
   expected answers: the value of each choice, the values of the dimensions and of the sensitivity analyses of masked
   cells (one box each, all ticked by default; none ticked is an empty list), the lines of each list, the defaults.
   The template has compatibility mode 15 (Johan, STOP W).
4. Planted errors, each with the filled example as its clean control, each an error that names its field, and nothing
   guessed: a text field missing; a control without its tag; an unknown tag; two boxes ticked in a group of one choice
   (Johan, STOP W); no box ticked in a required group (STOP W); "Other:" ticked without its text (STOP W); a text given
   without its box ticked; no dimension ticked; an empty required field; a date not written YYYY-MM-DD; outcome 2 in
   Appendix A with "One" ticked; outcome 2 without its denominator.
5. The command line: parse ends with STOP and exit 1 on a planted error, no traceback, and writes the answers as YAML
   on the filled example.
6. v1.5.0 (form version 3, task item a, D7 of the plan): the filled example is read with design two_level; a filled
   example of design areas (no dimension ticked) and one of design strata (no geographic level ticked, the published
   table given with DOI, page, number and total) are parsed with no error (clean controls); a form of v1.4.0, generated
   from its source at the release, is read with design two_level and a note, with no error. Planted errors, each naming
   its field: design strata with no dimension, design areas with no geographic level, a dimension ticked in design
   areas, a geographic level ticked in design strata, the page of a published table without its DOI, and a DOI without
   the number of the table.
Run: python tests/request/test_request.py [--out <folder>]
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from hub import request_template as RT  # noqa: E402

TEXTS = {
    "requester.name": "Anna Andersson", "requester.organisation": "Region Example", "requester.email": "anna@example.org",
    "requester.date": "2026-12-05", "analysis.short_name": "waiting times primary care",
    "data.publisher": "Socialstyrelsen", "data.dataset": "Väntetider till primärvård",
    "data.file_name": "Statistikdatabasen_2026-11-23.xlsx", "data.extract_date": "2026-11-23",
    "data.documents": "missing.xlsx, list of missing reporting, CC0\nhandbook.pdf, the publisher's handbook, all rights reserved",
    "data.left_out": "Region Halland, 2025-12, figures reported as wrong, the publisher's reply of 2026-11-05",
    "strata.dimensions_other": "type of care", "period.periods": "2025-01 to 2025-12",
    "outcome1.name": "waiting more than 3 days", "outcome1.case": "Waited more than 3 days",
    "outcome1.denominator": "All contacts", "outcome1.benchmark": "at least 80% within 3 days, the care guarantee",
    "outcome2.name": "waiting more than 90 days", "outcome2.case": "Waited more than 90 days",
    "outcome2.denominator": "All contacts",
    "settings.small_stratum": "30",                               # typed over with its default: read as the default
    "settings.bootstrap": "500, 7",
}
TICKS = {"analysis.purpose": "manuscript", "analysis.report_language": "sv", "data.type": "aggregated",
         "data.confirm": "yes", "data.licence": "CC0-1.0", "area.level": "region",
         "strata.dimensions": ["sex", "age", "other"], "units.type": "contact", "outcomes.count": "2-3",
         "outcome1.higher_is_worse": "yes", "outcome2.higher_is_worse": "yes", "masking.sensitivity": ["H2", "H5"]}
EXPECTED = {
    "requester.name": "Anna Andersson", "requester.date": "2026-12-05", "analysis.short_name": "waiting times primary care",
    "analysis.purpose": "manuscript", "analysis.purpose_other": None, "analysis.level": "standard",
    "analysis.report_language": "sv", "analysis.mode": "exceptions", "data.type": "aggregated", "data.confirm": "yes",
    "data.licence": "CC0-1.0", "data.licence_other": None, "data.url": None,
    "data.documents": ["missing.xlsx, list of missing reporting, CC0",
                       "handbook.pdf, the publisher's handbook, all rights reserved"],
    "data.codes": None, "data.breaks": None,
    "data.left_out": ["Region Halland, 2025-12, figures reported as wrong, the publisher's reply of 2026-11-05"],
    "area.level": "region", "area.include": "all", "area.include_list": None,
    "strata.dimensions": ["sex", "age", "other"], "strata.dimensions_other": "type of care", "units.type": "contact",
    "period.periods": "2025-01 to 2025-12", "outcomes.count": "2-3", "outcome1.higher_is_worse": "yes",
    "outcome1.unfavourable": None, "outcome1.benchmark": "at least 80% within 3 days, the care guarantee",
    "outcome2.name": "waiting more than 90 days", "outcome2.higher_is_worse": "yes", "outcome3.name": None,
    "outcome3.higher_is_worse": None, "settings.minn": "10", "settings.small_stratum": "30",
    "settings.bootstrap": "500, 7", "masking.sensitivity": ["H2", "H5"],
    "rules.no_stratum_reaches_minn": "stop", "rules.outside_grid": "stop", "rules.outside_grid_meaning": None,
    "notes": None, "analysis.design": "two_level", "data.pdf_doi": None,
}
BLANK_ERRORS = {"requester.name", "requester.organisation", "requester.email", "requester.date", "analysis.short_name",
                "analysis.purpose", "data.type", "data.confirm", "data.publisher", "data.dataset", "data.file_name",
                "data.extract_date", "data.licence", "area.level", "strata.dimensions", "units.type", "period.periods",
                "outcome1.name", "outcome1.case", "outcome1.denominator", "outcome1.higher_is_worse"}


def edit(src, out, fn):
    """A copy of a filled template with its document.xml changed by fn (a text substitution)."""
    with zipfile.ZipFile(src) as z:
        parts = {n: z.read(n) for n in z.namelist()}
    parts["word/document.xml"] = fn(parts["word/document.xml"].decode("utf-8")).encode("utf-8")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for n, b in parts.items():
            zout.writestr(n, b)
    return out


def without_sdt(x, tag):
    """The document without the content control whose tag is given."""
    i = x.find(f'<w:tag w:val="{tag}"/>')
    s = x.rfind("<w:sdt>", 0, i)
    e = x.find("</w:sdt>", i) + len("</w:sdt>")
    return x[:s] + x[e:]


def ans_ok(path, key):
    """No error of the parse names the key."""
    return not any(e.startswith(key + " ") or e.startswith(key + "=") for e in RT.parse(path)[1])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="request_")
    os.makedirs(out, exist_ok=True)
    res = []
    chk = lambda name, ok, d="": res.append((name, bool(ok), d))

    # 1. the committed template against a fresh generation
    fresh = RT.generate(os.path.join(out, "fresh.docx"))
    again = RT.generate(os.path.join(out, "again.docx"))
    c_fresh, c_comm = RT.content(fresh), RT.content(RT.TEMPLATE)
    _, fields = RT.load()
    want = RT.tags(fields)
    got = [c[0] for c in c_comm[0]]
    chk(f"the committed template holds the {len(c_comm[0])} content controls and the paragraphs of a fresh generation "
        f"from templates/request_fields.yaml", c_fresh == c_comm, f"{len(c_fresh[0])} {len(c_comm[0])}")
    chk(f"every tag of the source stands in the template once ({len(want)}: the key of each text field and "
        f"<field>=<value> of each box)", sorted(got) == sorted(want) and len(set(got)) == len(got),
        f"{sorted(set(want) ^ set(got))[:5]}")
    chk("two generations give the same bytes (fixed dates and zip times)",
        open(fresh, "rb").read() == open(again, "rb").read())
    with zipfile.ZipFile(RT.TEMPLATE) as z:
        st = z.read("word/settings.xml").decode("utf-8")
    chk("the template has compatibility mode 15, so that Word does not open it in Compatibility Mode (Johan, STOP W)",
        re.search(r'w:name="compatibilityMode"[^>]*w:val="15"', st) is not None)
    x = os.path.join(out, "none_masked.docx")
    RT.fill(fresh, x, None, {"masking.sensitivity": []})
    a3 = RT.parse(x)[0]
    chk("the sensitivity analyses of masked cells, all ticked by default, may be left with none ticked (an empty list)",
        a3.get("masking.sensitivity") == [] and ans_ok(x, "masking.sensitivity"), a3.get("masking.sensitivity"))

    # 2. the blank template
    ans0, err0 = RT.parse(fresh)
    named = {e.split(" ", 1)[0].split("=")[0] for e in err0}
    dflt = {k: ans0.get(k) for k in ("analysis.level", "analysis.mode", "area.include", "outcomes.count", "settings.minn",
                                     "settings.small_stratum", "settings.bootstrap", "masking.sensitivity",
                                     "rules.no_stratum_reaches_minn", "rules.outside_grid")}
    chk("the blank template is read with the defaults of the form, and its errors are exactly the required fields and "
        f"groups without a default ({len(BLANK_ERRORS)})",
        named == BLANK_ERRORS and len(err0) == len(BLANK_ERRORS) and dflt == {
            "analysis.level": "standard", "analysis.mode": "exceptions", "area.include": "all", "outcomes.count": "1",
            "settings.minn": "10", "settings.small_stratum": "30", "settings.bootstrap": "2000, 2026",
            "masking.sensitivity": ["H2", "H3", "H4", "H5", "H6"], "rules.no_stratum_reaches_minn": "stop",
            "rules.outside_grid": "stop"},
        f"{sorted(named ^ BLANK_ERRORS)} {dflt}")

    # 3. the filled example
    filled = RT.fill(fresh, os.path.join(out, "filled.docx"), TEXTS, TICKS)
    ans, err = RT.parse(filled)
    bad = {k: (ans.get(k), v) for k, v in EXPECTED.items() if ans.get(k) != v}
    chk("a filled example is parsed to the expected answers: the value of each choice, the dimensions, the lines of each "
        "list, and the defaults", not err and not bad, f"{err[:3]} {bad}")

    # 4. planted errors
    plants = [
        ("a text field missing (its content control removed)", "data.publisher (Publisher): the field is missing",
         lambda x: without_sdt(x, "data.publisher"), None, None),
        ("a control without its tag", "a content control without its tag", lambda x: x.replace('<w:tag w:val="data.url"/>', "", 1),
         None, None),
        ("an unknown tag", "the tag 'analysis.purpose=research' is not a field of the request",
         lambda x: x.replace('w:val="analysis.purpose=teaching"', 'w:val="analysis.purpose=research"', 1), None, None),
        ("two boxes ticked in a group of one choice", "analysis.purpose (Purpose): 2 boxes ticked (manuscript, teaching)",
         None, None, {"analysis.purpose": ["manuscript", "teaching"]}),
        ("no box ticked in a required group", "data.type (Type of data): no box ticked; tick one", None, None,
         {"data.type": []}),
        ("\"Other:\" ticked without its text", "analysis.purpose=other (Purpose: Other:): the box is ticked and "
         "analysis.purpose_other (Purpose: Other:) is empty", None, None, {"analysis.purpose": "other"}),
        ("a text given without its box ticked", "data.licence_other (Licence: Other:): a text is given and its box "
         "data.licence=other is not ticked", None, {"data.licence_other": "Open Government Licence"}, None),
        ("no dimension ticked", "strata.dimensions (Dimensions): no box ticked; tick at least one", None, None,
         {"strata.dimensions": []}),
        ("an empty required field", "data.dataset (Table or dataset): a required field is empty", None,
         {"data.dataset": ""}, None),
        ("a date not written YYYY-MM-DD", "data.extract_date (Extract date): '23/11/2026' is not a date written YYYY-MM-DD",
         None, {"data.extract_date": "23/11/2026"}, None),
        ("outcome 2 in Appendix A with One ticked", "outcomes.count (Number of outcomes): One is ticked, and Appendix A "
         "holds outcome 2", None, None, {"outcomes.count": "1"}),
        ("outcome 2 without its denominator", "outcome2.denominator (Outcome 2: denominator): a required field is empty",
         None, {"outcome2.denominator": ""}, None),
    ]
    for i, (what, msg, fn, texts, ticks) in enumerate(plants):
        p = os.path.join(out, f"planted_{i}.docx")
        if fn:
            edit(filled, p, fn)
        else:
            RT.fill(filled, p, texts, ticks)
        _, e2 = RT.parse(p)
        chk(f"planted error: {what} gives an error that names the field", any(msg in x for x in e2), "; ".join(e2)[:400])

    # 6. v1.5.0: the designs and the published table
    t_areas = dict(TEXTS)
    t_areas.pop("strata.dimensions_other")
    k_areas = dict(TICKS, **{"analysis.design": "areas", "strata.dimensions": []})
    fa = RT.fill(fresh, os.path.join(out, "design_areas.docx"), t_areas, k_areas)
    aa, ea = RT.parse(fa)
    chk("v1.5.0 clean control: a filled example of design areas, with no dimension ticked, is parsed with no error",
        not ea and aa.get("analysis.design") == "areas" and aa.get("strata.dimensions") == [], f"{ea[:3]}")
    t_strata = dict(TEXTS, **{"data.pdf_doi": "10.1136/bmjopen-2022-063117", "data.pdf_page": "9", "data.pdf_table": "3",
                              "data.pdf_total": "Table 3, row Sweden"})
    k_strata = dict(TICKS, **{"analysis.design": "strata", "area.level": []})
    fs = RT.fill(fresh, os.path.join(out, "design_strata.docx"), t_strata, k_strata)
    as_, es = RT.parse(fs)
    chk("v1.5.0 clean control: a filled example of design strata, with no geographic level and with a published table, "
        "is parsed with no error", not es and as_.get("analysis.design") == "strata" and as_.get("area.level") is None
        and as_.get("data.pdf_doi") == "10.1136/bmjopen-2022-063117" and as_.get("data.pdf_table") == "3", f"{es[:3]}")
    new_tags = [t for f in fields if f.get("new_in") for t in
                ([f"{f['key']}={c['value']}" for c in f["choices"]] if f["type"] in ("choice", "multi") else [f["key"]])]

    def older_form(x):
        for t in new_tags:
            x = without_sdt(x, t)
        return x
    fo = edit(filled, os.path.join(out, "form_v1.4.0_filled.docx"), older_form)
    ao, eo = RT.parse(fo)
    chk(f"v1.5.0 clean control: a form of an earlier release (the filled example without the {len(new_tags)} controls "
        f"of the rows new in form version 3) is read with design two_level and a note, with no error",
        not eo and ao.get("analysis.design") == "two_level" and any("earlier release" in n for n in ao.get("_notes", [])),
        f"{eo[:3]} {ao.get('_notes')}")
    plants6 = [
        ("design strata with no dimension", "strata.dimensions (Dimensions): no box ticked", t_strata,
         dict(k_strata, **{"strata.dimensions": []})),
        ("design areas with no geographic level", "area.level (Geographic level): no box ticked", t_areas,
         dict(k_areas, **{"area.level": []})),
        ("a dimension ticked in design areas", "strata.dimensions (Dimensions): not applicable in the design ticked, areas",
         t_areas, dict(k_areas, **{"strata.dimensions": ["sex"]})),
        ("a geographic level ticked in design strata", "area.level (Geographic level): not applicable in the design "
         "ticked, strata", t_strata, dict(k_strata, **{"area.level": "region"})),
        ("the page of a published table without its DOI", "data.pdf_doi (DOI): the page, the table or the total of a "
         "published table is given without the DOI", dict(TEXTS, **{"data.pdf_page": "7"}), TICKS),
        ("a DOI without the number of the table", "data.pdf_doi (DOI): a published table needs its page and its number",
         dict(TEXTS, **{"data.pdf_doi": "10.1186/s12913-025-13335-y", "data.pdf_page": "8"}), TICKS),
    ]
    for i, (what, msg, texts, ticks) in enumerate(plants6):
        p = RT.fill(fresh, os.path.join(out, f"planted_design_{i}.docx"), texts, ticks)
        _, e6 = RT.parse(p)
        chk(f"v1.5.0 planted error: {what} gives an error that names the field", any(msg in x for x in e6),
            "; ".join(e6)[:400])

    # 5. the command line
    r = subprocess.run([sys.executable, "-m", "hub.request_template", "parse", os.path.join(out, "planted_3.docx")],
                       cwd=ROOT, capture_output=True, text=True)
    chk("the command line: parse of a planted error ends with STOP and exit 1, no traceback",
        r.returncode == 1 and "STOP:" in r.stderr and "Traceback" not in r.stderr, r.stderr[-200:])
    r = subprocess.run([sys.executable, "-m", "hub.request_template", "parse", filled, "--out",
                        os.path.join(out, "answers.yaml")], cwd=ROOT, capture_output=True, text=True)
    chk("the command line: parse of the filled example writes the answers as YAML, exit 0",
        r.returncode == 0 and os.path.exists(os.path.join(out, "answers.yaml")), r.stderr[-200:])

    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + str(d) if d and not ok else ''}")
    print(f"request/test_request: {n_ok} of {len(res)} checks passed (output in {out})")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
