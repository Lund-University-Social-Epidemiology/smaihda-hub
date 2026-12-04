"""
hub/request_template.py: the request template in Word (v1.4.0, J4; Johan, STOP A of 2026-12-04).

One source, templates/request_fields.yaml, gives each field of the request a fixed English key, a Swedish label, a help
text with an example, a type (text, choice, yesno, list), its choices, its default and whether it is required. From it:

  generate   writes templates/request_template.docx: the Swedish labels and help texts, and each answer in a content
             control whose tag is the key of its field: a plain text control for text and list (several lines, one item
             per line), a drop-down list for choice and yesno. A default stands in the control; a field whose default is
             "plural" shows the singular with an s in grey, as placeholder text that the requester replaces only for an
             irregular plural (B1). The generation is deterministic (fixed dates in the document properties, fixed times
             and order of the entries of the zip file), so that generating again changes neither the file nor its line in
             MANIFEST.sha256. The template works in Word for Windows and Word for Mac; the web version is not needed.
  parse      reads a filled template through the keys only, never through its labels or its layout, and returns the
             answers by key, in English values (the value of a choice, true or false for yes or no, a list of lines),
             with the defaults of the fields left empty. A field missing from the document, a content control without its
             key or with a key twice, a key that the source does not know, a value outside the choices of its field and
             an empty required field are each an error that names the field; nothing is guessed.

The specification stays in English: the analysis chat writes it from the answers (docs/claude/analysis_guide.md).
A Markdown template can be generated later from the same source without a change of the Word template.

Run: python -m hub.request_template generate [--out templates/request_template.docx]
     python -m hub.request_template parse <filled.docx> [--out <answers.yaml>]
"""
import argparse
import copy
import io
import os
import sys
import zipfile

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIELDS = os.path.join(ROOT, "templates", "request_fields.yaml")
TEMPLATE = os.path.join(ROOT, "templates", "request_template.docx")
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
FIXED_DATE = (2026, 12, 4, 0, 0, 0)
YESNO = [{"value": "yes", "label": "Ja"}, {"value": "no", "label": "Nej"}]


class RequestError(Exception):
    pass


# ---- the source -----------------------------------------------------------------------------------------------------
def load_fields(path=FIELDS):
    """The source with the repeated blocks expanded: (source, [field, ...]) where each field carries its full key, its
    section and, for a repeated block, its block number."""
    with open(path, encoding="utf-8") as f:
        src = yaml.safe_load(f)
    out = []
    for sec in src["sections"]:
        rep = sec.get("repeat")
        blocks = range(1, rep["count"] + 1) if rep else [None]
        for b in blocks:
            for fd in sec["fields"]:
                x = copy.deepcopy(fd)
                x["section"] = sec["title"]
                if b is not None:
                    x["block"] = b
                    x["key"] = f"{rep['prefix']}{b}.{fd['key']}"
                    if x.get("plural_of"):
                        x["plural_of"] = f"{rep['prefix']}{b}.{fd['plural_of']}"
                    x["required"] = (fd.get("required") == "first" and b == 1) or fd.get("required") is True
                else:
                    x["required"] = fd.get("required") is True
                if x["type"] == "yesno":
                    x["choices"] = YESNO
                out.append(x)
    keys = [x["key"] for x in out]
    dup = sorted({k for k in keys if keys.count(k) > 1})
    if dup:
        raise RequestError(f"{path}: keys given twice: {dup}")
    for x in out:
        if x["type"] not in ("text", "choice", "yesno", "list"):
            raise RequestError(f"{path}: {x['key']}: type {x['type']!r} is not text, choice, yesno or list")
        if x["type"] in ("choice", "yesno") and x.get("default") not in (None, *[c["value"] for c in x["choices"]]):
            raise RequestError(f"{path}: {x['key']}: default {x.get('default')!r} is not among its choices")
    return src, out


# ---- generation -----------------------------------------------------------------------------------------------------
def _el(tag, attrs=None, children=()):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    e = OxmlElement(tag)
    for k, v in (attrs or {}).items():
        e.set(qn(k), str(v))
    for c in children:
        e.append(c)
    return e


def _run(text, placeholder=False, bold=False):
    rpr = []
    if placeholder:
        rpr.append(_el("w:rStyle", {"w:val": "PlaceholderText"}))
    if bold:
        rpr.append(_el("w:b"))
    t = _el("w:t", {"xml:space": "preserve"})
    t.text = text
    return _el("w:r", None, ([_el("w:rPr", None, rpr)] if rpr else []) + [t])


def _control(fd, sdt_id):
    """The content control of a field, as an inline (run-level) w:sdt for the paragraph of its cell."""
    shown, ph = default_text(fd), False
    if fd.get("default") == "plural":
        shown, ph = "singularen med s", True
    elif not shown:
        shown, ph = ("Välj" if fd["type"] in ("choice", "yesno") else "Skriv här"), True
    pr = [_el("w:alias", {"w:val": fd["label"]}), _el("w:tag", {"w:val": fd["key"]}), _el("w:id", {"w:val": sdt_id})]
    if ph:
        pr.append(_el("w:showingPlcHdr"))
    if fd["type"] in ("choice", "yesno"):
        items = [_el("w:listItem", {"w:displayText": c["label"], "w:value": c["value"]}) for c in fd["choices"]]
        pr.append(_el("w:dropDownList", None, items))
    else:
        pr.append(_el("w:text", {"w:multiLine": "1"}))
    return _el("w:sdt", None, [_el("w:sdtPr", None, pr), _el("w:sdtContent", None, [_run(shown, placeholder=ph)])])


def default_text(fd):
    d = fd.get("default")
    if d is None or d == "plural":
        return ""
    if fd["type"] in ("choice", "yesno"):
        return next(c["label"] for c in fd["choices"] if c["value"] == d)
    return str(d)


def _shade(cell, fill):
    tcpr = cell._tc.get_or_add_tcPr()
    tcpr.append(_el("w:shd", {"w:val": "clear", "w:color": "auto", "w:fill": fill}))


def build_document(path=FIELDS):
    """The template as a python-docx Document: a heading per section, and a table of two columns per section (or block
    of an outcome), the label and its help text on the left, the answer in its content control on a light ground on the
    right."""
    import docx
    from docx.enum.style import WD_STYLE_TYPE
    from docx.shared import Cm, Pt, RGBColor
    src, fields = load_fields(path)
    d = docx.Document()
    for s in d.sections:
        s.left_margin = s.right_margin = Cm(2)
        s.top_margin = s.bottom_margin = Cm(1.8)
    st = d.styles.add_style("Placeholder Text", WD_STYLE_TYPE.CHARACTER)
    st.font.color.rgb = RGBColor(0x80, 0x80, 0x80)
    d.styles["Normal"].font.name = "Calibri"
    d.styles["Normal"].font.size = Pt(10.5)
    d.styles["Normal"].paragraph_format.space_after = Pt(2)
    d.add_heading(src["title"], level=1)
    d.add_paragraph(src["intro"])
    sdt_id, by_section = 1, {}
    for fd in fields:
        by_section.setdefault((fd["section"], fd.get("block")), []).append(fd)
    seen = set()
    for (title, block), fds in by_section.items():
        sec = next(s for s in src["sections"] if s["title"] == title)
        if title not in seen:
            d.add_heading(title, level=2)
            if sec.get("note"):
                d.add_paragraph(sec["note"])
            seen.add(title)
        if block is not None:
            d.add_heading(f"Utfall {block}", level=3)
        tab = d.add_table(rows=0, cols=2)
        tab.style = "Table Grid"
        for fd in fds:
            row = tab.add_row()
            left, right = row.cells
            left.width, right.width = Cm(7.0), Cm(10.0)
            lp = left.paragraphs[0]
            lp.add_run(fd["label"] + (" *" if fd["required"] else "")).bold = True
            if fd.get("help"):
                hp = left.add_paragraph()
                hr = hp.add_run(fd["help"])
                hr.italic, hr.font.size, hr.font.color.rgb = True, Pt(8.5), RGBColor(0x59, 0x59, 0x59)
            _shade(right, "F2F2F2")
            right.paragraphs[0]._p.append(_control(fd, sdt_id))
            sdt_id += 1
    d.add_paragraph("* krävs")
    cl = src.get("closing")
    if cl:
        d.add_heading(cl["title"], level=2)
        for i, line in enumerate(cl["text"]):
            d.add_paragraph(line, style=None if i in (0, len(cl["text"]) - 1) else "List Bullet")
    cp = d.core_properties
    cp.title, cp.author, cp.last_modified_by = src["title"], "smaihda-hub", "smaihda-hub"
    import datetime
    cp.created = cp.modified = datetime.datetime(*FIXED_DATE)
    cp.revision = 1
    return d


def generate(out=TEMPLATE, path=FIELDS):
    """Writes the template, with fixed times and order of the entries of its zip file. Returns its path."""
    buf = io.BytesIO()
    build_document(path).save(buf)
    zin = zipfile.ZipFile(io.BytesIO(buf.getvalue()))
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for name in zin.namelist():
            zi = zipfile.ZipInfo(name, date_time=FIXED_DATE)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o600 << 16
            zout.writestr(zi, zin.read(name))
    return out


# ---- reading --------------------------------------------------------------------------------------------------------
def controls(docx_path):
    """Every content control of the document: [(tag or None, showing its placeholder, text with one line per
    paragraph, [display texts of its list])]."""
    from lxml import etree
    with zipfile.ZipFile(docx_path) as z:
        root = etree.fromstring(z.read("word/document.xml"))
    ns = {"w": W}
    out = []
    for sdt in root.iter(f"{{{W}}}sdt"):
        pr = sdt.find("w:sdtPr", ns)
        tag = pr.find("w:tag", ns) if pr is not None else None
        key = tag.get(f"{{{W}}}val") if tag is not None else None
        ph = pr is not None and pr.find("w:showingPlcHdr", ns) is not None
        content = sdt.find("w:sdtContent", ns)
        lines = []
        if content is not None:
            paras = content.findall(".//w:p", ns) or [content]
            for p in paras:
                t = "".join(x.text or "" if x.tag == f"{{{W}}}t" else "\n"
                            for x in p.iter(f"{{{W}}}t", f"{{{W}}}br", f"{{{W}}}cr"))
                lines += t.split("\n")
        items = [li.get(f"{{{W}}}displayText") for li in (pr.iter(f"{{{W}}}listItem") if pr is not None else [])]
        out.append((key or None, ph, "\n".join(lines).strip(), items))
    return out


def parse(docx_path, path=FIELDS):
    """The answers of a filled template by key, and the errors, each naming its field. Returns (answers, errors)."""
    _, fields = load_fields(path)
    by_key = {f["key"]: f for f in fields}
    errors, answers, seen = [], {}, {}
    try:
        ctrls = controls(docx_path)
    except (zipfile.BadZipFile, KeyError, OSError) as e:
        return {}, [f"{os.path.basename(docx_path)} is not a Word document that can be read ({e})"]
    for key, ph, text, _ in ctrls:
        if not key:
            errors.append(f"a content control without its key (tag), with the text {text[:40]!r}: the template has been "
                          f"changed; fill in a fresh copy of templates/request_template.docx")
            continue
        if key not in by_key:
            errors.append(f"the key {key!r} is not a field of the request (templates/request_fields.yaml)")
            continue
        if key in seen:
            errors.append(f"{key} ({by_key[key]['label']}): the field is in the document twice")
            continue
        seen[key] = (ph, text)
    for fd in fields:
        k, lab = fd["key"], fd["label"]
        if k not in seen:
            errors.append(f"{k} ({lab}): the field is missing from the document")
            continue
        ph, text = seen[k]
        empty = ph or not text
        if fd["type"] in ("choice", "yesno"):
            if empty:
                val = fd.get("default")
            else:
                m = [c["value"] for c in fd["choices"] if c["label"].casefold() == text.casefold()]
                if not m:
                    errors.append(f"{k} ({lab}): {text!r} is not one of its choices "
                                  f"({', '.join(c['label'] for c in fd['choices'])})")
                    continue
                val = m[0]
            if fd["type"] == "yesno" and val is not None:
                val = val == "yes"
        elif fd["type"] == "list":
            val = [x.strip() for x in text.split("\n") if x.strip()] if not empty else \
                ([fd["default"]] if fd.get("default") not in (None, "plural") else [])
        else:
            val = text if not empty else (None if fd.get("default") in (None, "plural") else str(fd["default"]))
        if fd["required"] and (val is None or val == [] or val == ""):
            errors.append(f"{k} ({lab}): a required field is empty")
            continue
        answers[k] = val
    for fd in fields:                                    # B1: the plural is the singular with an s unless given
        if fd.get("default") == "plural" and answers.get(fd["key"]) is None and answers.get(fd["plural_of"]):
            answers[fd["key"]] = answers[fd["plural_of"]] + "s"
    return answers, errors


# ---- filling, for the tests ------------------------------------------------------------------------------------------
def fill(template, out, answers):
    """Writes a copy of the template with the answers {key: text} in their content controls, as a requester would fill
    them in Word: the placeholder flag removed, a text of several lines as line breaks. For the tests only."""
    from lxml import etree
    with zipfile.ZipFile(template) as z:
        parts = {n: z.read(n) for n in z.namelist()}
    root = etree.fromstring(parts["word/document.xml"])
    ns = {"w": W}
    for sdt in root.iter(f"{{{W}}}sdt"):
        pr = sdt.find("w:sdtPr", ns)
        tag = pr.find("w:tag", ns)
        key = tag.get(f"{{{W}}}val") if tag is not None else None
        if key not in answers:
            continue
        ph = pr.find("w:showingPlcHdr", ns)
        if ph is not None:
            pr.remove(ph)
        c = sdt.find("w:sdtContent", ns)
        p = c.find("w:p", ns)
        p = c if p is None else p                                   # an inline control holds its runs directly
        for r in p.findall("w:r", ns):
            p.remove(r)
        r = etree.SubElement(p, f"{{{W}}}r")
        for i, line in enumerate(str(answers[key]).split("\n")):
            if i:
                etree.SubElement(r, f"{{{W}}}br")
            t = etree.SubElement(r, f"{{{W}}}t")
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            t.text = line
    parts["word/document.xml"] = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for n, b in parts.items():
            zout.writestr(n, b)
    return out


# ---- the content of a template, for the test --------------------------------------------------------------------------
def content(docx_path):
    """The fields of a template as they stand in it: [(key, label of the control, type, display texts of its list,
    showing its placeholder, text)], for comparing the committed template with a fresh generation."""
    from lxml import etree
    with zipfile.ZipFile(docx_path) as z:
        root = etree.fromstring(z.read("word/document.xml"))
    ns = {"w": W}
    out = []
    for sdt in root.iter(f"{{{W}}}sdt"):
        pr = sdt.find("w:sdtPr", ns)
        g = lambda t: (pr.find(f"w:{t}", ns).get(f"{{{W}}}val") if pr.find(f"w:{t}", ns) is not None else None)
        kind = "choice" if pr.find("w:dropDownList", ns) is not None else "text" if pr.find("w:text", ns) is not None else "other"
        items = tuple(li.get(f"{{{W}}}displayText") for li in pr.iter(f"{{{W}}}listItem"))
        text = "".join(t.text or "" for t in sdt.iter(f"{{{W}}}t"))
        out.append((g("tag"), g("alias"), kind, items, pr.find("w:showingPlcHdr", ns) is not None, text))
    paras = ["".join(t.text or "" for t in p.iter(f"{{{W}}}t")) for p in root.iter(f"{{{W}}}p")
             if not any(a.tag == f"{{{W}}}sdtContent" for a in p.iterancestors())]
    return out, paras


def main(argv=None):
    ap = argparse.ArgumentParser(description="The request template in Word: generate it, or parse a filled one")
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate")
    g.add_argument("--out", default=TEMPLATE)
    p = sub.add_parser("parse")
    p.add_argument("docx")
    p.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "generate":
            print(generate(a.out))
            return 0
        answers, errors = parse(a.docx)
    except RequestError as e:
        print(f"STOP: {e}", file=sys.stderr)
        return 1
    if errors:
        for e in errors:
            print(f"ERROR {e}", file=sys.stderr)
        print(f"STOP: {len(errors)} {'error' if len(errors) == 1 else 'errors'} in {os.path.basename(a.docx)}; "
              f"nothing is guessed", file=sys.stderr)
        return 1
    text = yaml.safe_dump(answers, sort_keys=False, allow_unicode=True)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        print(a.out)
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
