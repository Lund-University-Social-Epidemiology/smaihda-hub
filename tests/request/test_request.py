"""
The request template in Word (v1.4.0, J4; Johan, STOP A of 2026-12-04): hub/request_template.py and its one source,
templates/request_fields.yaml.

1. The committed template holds what a fresh generation from the source holds: the same content controls in the same
   order (keys, labels, kind, the display texts of each list, placeholder or not, the text shown) and the same paragraphs
   of labels and help texts; its bytes are not compared. Two generations give the same bytes (fixed dates and zip times).
2. A filled example (every required field, a list of two files, a Swedish report sheet, a unit that is not a person, the
   plurals left as their grey suggestion) is parsed to the expected answers, in English values: the value of each choice,
   true or false for yes or no, the lines of each list, the defaults of the fields left empty, and the plurals as the
   singular with an s (B1).
3. Planted errors, each with the filled example as its clean control, each an error that names its field and no guess:
   a field missing (its content control removed), a broken control (its key removed), an unknown key (a key renamed), a
   value outside the choices of its field, and an empty required field.
4. The command line: parse ends with STOP and exit 1 on the planted errors, no traceback, and writes the answers as
   YAML on the filled example.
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

EXAMPLE = {
    "analysis.short_name": "väntetider primärvård", "analysis.purpose": "Manuskript", "analysis.report_language": "Svenska",
    "analysis.status": "Preliminär",
    "data.publisher": "Socialstyrelsen", "data.dataset": "Väntetider till primärvård", "data.extract_date": "2026-11-23",
    "data.type": "Publicerad aggregerad statistik", "data.file_name": "Statistikdatabasen_2026-11-23.xlsx",
    "data.licence": "CC0 1.0",
    "data.documents": "saknas.xlsx, utebliven rapportering, CC0\nhandbok.pdf, utgivarens handbok, alla rättigheter förbehållna",
    "outcome1.name": "Väntan över 3 dagar", "outcome1.case": "Väntan över 3 dagar", "outcome1.denominator": "Alla kontakter",
    "outcome1.case_singular": "long wait",
    "area.column": "Region", "area.singular": "region",
    "strata.dimensions": "kön: kvinnor, män\nålder: 0-17, 18-64, 65+", "units.singular": "contact", "units.person": "Nej",
    "period.periods": "2025-01 till 2025-12", "period.singular": "month", "rules.outside_grid": "Deklarera dem",
}
EXPECTED = {
    "analysis.short_name": "väntetider primärvård", "analysis.mode": "exceptions", "analysis.status": "preliminary",
    "analysis.purpose": "manuscript", "analysis.level": "standard", "analysis.report_language": "sv",
    "data.documents": ["saknas.xlsx, utebliven rapportering, CC0",
                       "handbok.pdf, utgivarens handbok, alla rättigheter förbehållna"],
    "data.totals": "unknown", "data.breaks": [], "outcome1.case_plural": "long waits", "outcome1.higher_is_worse": True,
    "outcome2.name": None, "area.plural": "regions", "area.include": ["alla"],
    "strata.dimensions": ["kön: kvinnor, män", "ålder: 0-17, 18-64, 65+"], "units.plural": "contacts",
    "units.person": False, "period.plural": "months", "settings.minn": "10",
    "masking.sensitivity": "H2, H3, H4, H5, H6", "rules.no_stratum_reaches_minn": "stop",
    "rules.outside_grid": "declare",
}


def edit(src, out, fn):
    """A copy of a filled template with its document.xml changed by fn (a text substitution)."""
    with zipfile.ZipFile(src) as z:
        parts = {n: z.read(n) for n in z.namelist()}
    parts["word/document.xml"] = fn(parts["word/document.xml"].decode("utf-8")).encode("utf-8")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for n, b in parts.items():
            zout.writestr(n, b)
    return out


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
    _, fields = RT.load_fields()
    chk(f"the committed template holds the {len(c_comm[0])} content controls and the paragraphs of a fresh generation "
        f"from templates/request_fields.yaml ({len(fields)} fields)", c_fresh == c_comm and len(c_comm[0]) == len(fields),
        f"{len(c_fresh[0])} {len(c_comm[0])}")
    chk("two generations give the same bytes (fixed dates and zip times)",
        open(fresh, "rb").read() == open(again, "rb").read())

    # 2. the filled example
    filled = RT.fill(fresh, os.path.join(out, "filled.docx"), EXAMPLE)
    ans, err = RT.parse(filled)
    bad = {k: (ans.get(k), v) for k, v in EXPECTED.items() if ans.get(k) != v}
    chk("a filled example is parsed to the expected answers, in English values, with the defaults and the plurals of B1",
        not err and not bad, f"{err[:2]} {bad}")

    # 3. planted errors
    plants = [
        ("a field missing (its content control removed)", "data.licence (Licens): the field is missing",
         lambda x: re.sub(r'<w:sdt>(?:(?!<w:sdt>).)*?w:val="data\.licence".*?</w:sdt>', "", x, count=1, flags=re.S)),
        ("a broken control (its key removed)", "a content control without its key",
         lambda x: x.replace('<w:tag w:val="data.url"/>', "", 1)),
        ("an unknown key (a key renamed)", "the key 'data.licens' is not a field of the request",
         lambda x: x.replace('w:val="data.licence"', 'w:val="data.licens"', 1)),
        ("a value outside the choices of its field", "analysis.level (Nivå): 'Mycket' is not one of its choices",
         lambda x: re.sub(r'(w:val="analysis\.level".*?<w:t[^>]*>)Standard(</w:t>)', r"\1Mycket\2", x, count=1, flags=re.S)),
        ("an empty required field", "data.publisher (Utgivare): a required field is empty",
         lambda x: re.sub(r'(w:val="data\.publisher".*?<w:t[^>]*>)Socialstyrelsen(</w:t>)', r"\1\2", x, count=1, flags=re.S)),
    ]
    for i, (what, msg, fn) in enumerate(plants):
        p = edit(filled, os.path.join(out, f"planted_{i}.docx"), fn)
        a2, e2 = RT.parse(p)
        chk(f"planted error: {what} gives an error that names the field", any(msg in x for x in e2), "; ".join(e2)[:300])

    # 4. the command line
    r = subprocess.run([sys.executable, "-m", "hub.request_template", "parse", os.path.join(out, "planted_0.docx")],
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
