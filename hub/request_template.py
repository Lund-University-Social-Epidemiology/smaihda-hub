"""
hub/request_template.py: the request template in Word (v1.4.0, J4; rebuilt at STOP W of 2026-12-05 from the form that
Johan attached, "Request SMAIHDA analysis draft.docx").

One source, templates/request_fields.yaml, gives the form its texts, its order, its choices, its defaults and the keys
of its answers. From it:

  generate   writes templates/request_template.docx, in English throughout: a table of two columns per part, the label
             (with a red * where the field is required) and its help on the left, the answer on a light ground on the
             right. Each answer is a content control whose tag is its key: a text control for text, a list (one item
             per line) and a date; a group of check boxes (w14:checkbox) for a choice, each box with the tag
             "<field>=<value>". A default shows in grey (placeholder text) or as a ticked box. The generation is
             deterministic (fixed dates in the document properties, fixed times and order of the entries of the zip
             file), so that generating again changes neither the file nor its line in MANIFEST.sha256. Its
             compatibility mode is 15, so that Word opens it without "Compatibility Mode".
  parse      reads a filled template through its tags only, never through its labels or layout, and returns the
             answers by key: the value of a choice, a list of the values of a multiple choice, a list of lines for a
             list, a text, with the default where a field still shows it. Each of these is an error that names its
             field, and nothing is guessed: a field or a box missing from the document; a control without its tag, with
             a tag twice or with a tag the source does not know; two boxes ticked in a group of one choice; no box
             ticked in a required group or in a group of one choice with a default; a box with a text ("Other:") ticked without its text, or the text given
             without its box; a required field empty; a date not written YYYY-MM-DD; and outcomes of Appendix A that do
             not agree with the number of outcomes, or lack a required field.
             v1.5.0 (form version 3): a row that lists its designs is required only in them, and a value other than
             its default in another design is an error; a published table (data.pdf_*) needs its DOI, page and number
             together; a form of an earlier release, which lacks the rows marked new_in, is read with the default
             design, two_level, and the answers say so under _notes.
             v1.6.0 (form version 4; chat 2, c; #9 l; D9): every content control is locked against deletion
             (w:lock sdtLocked), so that an answer typed over a grey field stays inside its control. Where a text
             field is missing all the same (a form of version 3, or a lock removed), the error says that its grey
             field was deleted and that the answer belongs inside it, and quotes the text left in its cell
             (answer_cells(), the only place that reads a cell by its label), for the analysis chat to confirm with
             the requester; nothing is read from that text. A form of version 3 is read as before.

The specification stays in English: the analysis chat writes it from the answers and the data
(docs/claude/analysis_guide.md). The requester's name, organisation, email and date are returned, and written in no
specification and no report.

Run: python -m hub.request_template generate [--out templates/request_template.docx]
     python -m hub.request_template parse <filled.docx> [--out <answers.yaml>]
"""
import argparse
import copy
import io
import os
import re
import sys
import zipfile

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIELDS = os.path.join(ROOT, "templates", "request_fields.yaml")
TEMPLATE = os.path.join(ROOT, "templates", "request_template.docx")
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
FIXED_DATE = (2026, 12, 4, 0, 0, 0)
TYPES = ("text", "list", "date", "choice", "multi")
LABEL_W, FIELD_W = 3345, 6293                                    # twentieths of a point, as in the form of 2026-12-05
UNCHECKED, CHECKED = "☐", "☒"
LOCK = "sdtLocked"                       # v1.6.0 (form version 4; D9): a content control that cannot be deleted
GREY, RED, NAVY, FIELD_FILL, BOX_FILL = "595959", "C00000", "1F3864", "F2F5F9", "E8EEF6"


class RequestError(Exception):
    pass


# ---- the source -----------------------------------------------------------------------------------------------------
def _outcome_rows(src, n):
    """The rows of outcome n: keys outcome<n>.<key>, aliases "Outcome <n>" and "Outcome <n>: <alias>"."""
    rows = []
    for fd in src["outcome_fields"]:
        x = copy.deepcopy(fd)
        x["key"] = f"outcome{n}.{fd['key']}"
        x["alias"] = f"Outcome {n}" + (f": {fd['alias']}" if fd.get("alias") else "")
        for c in x.get("choices") or []:
            if c.get("text"):
                c["text"]["key"] = f"outcome{n}.{c['text']['key']}"
        x["outcome"] = n
        if n > 1:
            x["used_required"] = bool(fd.get("required"))
            x["required"] = False
        rows.append(x)
    return rows


def load(path=FIELDS):
    """The source, with the rows of each part in their order and the outcomes expanded, and every answer of the form
    as a field: (source, [field, ...]). A field has key, label, alias, type, required, default and placeholder; a
    group its choices; the text of a choice is a field of type "text" with "of" = (group key, value)."""
    with open(path, encoding="utf-8") as f:
        src = yaml.safe_load(f)
    fields = []
    for part in src["parts"]:
        part["_rows"] = [copy.deepcopy(r) for r in part.get("rows") or []]
        if part.get("outcome"):
            part["_rows"] += _outcome_rows(src, part["outcome"]["number"])
        part["_outcomes"] = [(o, _outcome_rows(src, o["number"])) for o in part.get("outcomes") or []]
        for row in part["_rows"] + [r for _, rs in part["_outcomes"] for r in rs]:
            row.setdefault("alias", row["label"])
            row.setdefault("required", False)
            row["part"] = part["heading"]
            if row["type"] not in TYPES:
                raise RequestError(f"{path}: {row['key']}: type {row['type']!r} is not one of {', '.join(TYPES)}")
            fields.append(row)
            for c in row.get("choices") or []:
                c["alias"] = f"{row['alias']}: {c['label']}"
                for which in ("text", "more"):
                    t = c.get(which)
                    if t:
                        t.setdefault("alias", c["alias"])
                        fields.append({"key": t["key"], "label": c["label"], "alias": t["alias"], "type": "text",
                                       "required": False, "of": (row["key"], c["value"]), "part": part["heading"],
                                       "placeholder": "specify", "multiline": bool(t.get("multiline")),
                                       "outcome": row.get("outcome")})
            if row["type"] in ("choice", "multi"):
                vals = [c["value"] for c in row["choices"]]
                if len(set(vals)) != len(vals):
                    raise RequestError(f"{path}: {row['key']}: a value given twice among its choices")
                dflt = row.get("default")
                if dflt is not None and not set(dflt if isinstance(dflt, list) else [dflt]) <= set(vals):
                    raise RequestError(f"{path}: {row['key']}: default {dflt!r} is not among its choices")
    keys = [f["key"] for f in fields]
    dup = sorted({k for k in keys if keys.count(k) > 1})
    if dup:
        raise RequestError(f"{path}: keys given twice: {dup}")
    return src, fields


def tags(fields):
    """Every tag of the form: the key of each text field and "<key>=<value>" of each box."""
    out = []
    for f in fields:
        if f["type"] in ("choice", "multi"):
            out += [f"{f['key']}={c['value']}" for c in f["choices"]]
        else:
            out.append(f["key"])
    return out


# ---- generation -----------------------------------------------------------------------------------------------------
def _el(tag, attrs=None, children=(), text=None):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    e = OxmlElement(tag)
    for k, v in (attrs or {}).items():
        e.set(qn(k), str(v))
    for c in children:
        e.append(c)
    if text is not None:
        e.text = text
    return e


def _w14(tag, attrs=None, children=()):
    from lxml import etree
    e = etree.Element(f"{{{W14}}}{tag}", nsmap={"w14": W14})
    for k, v in (attrs or {}).items():
        e.set(f"{{{W14}}}{k}", str(v))
    for c in children:
        e.append(c)
    return e


def _run(text, size=None, bold=False, color=None, style=None, fonts=None):
    rpr = []
    if style:
        rpr.append(_el("w:rStyle", {"w:val": style}))
    if fonts:
        rpr.append(_el("w:rFonts", {"w:ascii": fonts, "w:eastAsia": fonts, "w:hAnsi": fonts, "w:hint": "eastAsia"}))
    if bold:
        rpr.append(_el("w:b"))
    if color:
        rpr.append(_el("w:color", {"w:val": color}))
    if size:
        rpr.append(_el("w:sz", {"w:val": size}))
    t = _el("w:t", {"xml:space": "preserve"}, text=text)
    return _el("w:r", None, ([_el("w:rPr", None, rpr)] if rpr else []) + [t])


def _p(children=(), spacing_after=None, spacing_before=None, ind=None, keep_next=False, style=None, page_break=False):
    ppr = []
    if style:
        ppr.append(_el("w:pStyle", {"w:val": style}))
    if keep_next:
        ppr.append(_el("w:keepNext"))
    if page_break:
        ppr.append(_el("w:pageBreakBefore"))
    sp = {}
    if spacing_before is not None:
        sp["w:before"] = spacing_before
    if spacing_after is not None:
        sp["w:after"] = spacing_after
    if sp:
        ppr.append(_el("w:spacing", sp))
    if ind:
        ppr.append(_el("w:ind", {"w:left": ind, "w:hanging": ind}))
    return _el("w:p", None, ([_el("w:pPr", None, ppr)] if ppr else []) + list(children))


class _Ids:
    def __init__(self):
        self.n = 100

    def next(self):
        self.n += 1
        return self.n


def _text_control(key, alias, shown, ids, multiline=True):
    pr = [_el("w:alias", {"w:val": alias}), _el("w:tag", {"w:val": key}), _el("w:id", {"w:val": ids.next()}),
          _el("w:lock", {"w:val": LOCK}), _el("w:showingPlcHdr"),
          _el("w:text", {"w:multiLine": "1"} if multiline else None)]
    return _el("w:sdt", None, [_el("w:sdtPr", None, pr), _el("w:sdtContent", None, [_run(shown, style="PlaceholderText")])])


def _checkbox(tag, alias, checked, ids):
    box = _w14("checkbox", None, [_w14("checked", {"val": 1 if checked else 0}),
                                  _w14("checkedState", {"val": "2612", "font": "MS Gothic"}),
                                  _w14("uncheckedState", {"val": "2610", "font": "MS Gothic"})])
    font = _el("w:rPr", None, [_el("w:rFonts", {"w:ascii": "MS Gothic", "w:eastAsia": "MS Gothic", "w:hAnsi": "MS Gothic",
                                                "w:hint": "eastAsia"})])
    pr = [font, _el("w:alias", {"w:val": alias}), _el("w:tag", {"w:val": tag}), _el("w:id", {"w:val": ids.next()}),
          _el("w:lock", {"w:val": LOCK}), box]
    return _el("w:sdt", None, [_el("w:sdtPr", None, pr),
                               _el("w:sdtContent", None, [_run(CHECKED if checked else UNCHECKED, fonts="MS Gothic")])])


def _shown(row):
    """The grey text of a text field: its default, its placeholder, or "Type here"."""
    return str(row["default"]) if row.get("default") is not None else row.get("placeholder") or "Type here"


def _choice_parts(row, c, ids, inline):
    """The box of a choice, its label, its description and its text control, as runs of one paragraph. On a line of
    several choices the label is joined by no-break spaces, so that it does not break; below each other it follows an
    en space."""
    d = row.get("default")
    checked = c["value"] in d if isinstance(d, list) else d == c["value"]
    label = "\u00a0" + c["label"].replace(" ", "\u00a0") if inline else "\u2002" + c["label"]
    out = [_checkbox(f"{row['key']}={c['value']}", c["alias"], checked, ids), _run(label, size=20)]
    if c.get("description"):
        out.append(_run(" – " + c["description"], size=18, color=GREY))
    if c.get("text"):
        out += [_run(" "), _text_control(c["text"]["key"], c["text"]["alias"], "specify", ids, multiline=False)]
    return out


def _field_cell(row, ids):
    """The paragraphs of the answer of a row."""
    if row["type"] not in ("choice", "multi"):
        return [_p([_text_control(row["key"], row["alias"], _shown(row), ids)])]
    paras = []
    if row.get("layout") == "inline":
        runs = []
        for i, c in enumerate(row["choices"]):
            if i:
                runs.append(_run("\u2003 "))
            runs += _choice_parts(row, c, ids, True)
        paras.append(_p(runs, spacing_after=20))
    else:
        for c in row["choices"]:
            paras.append(_p(_choice_parts(row, c, ids, False), spacing_after=20, ind=312))
            m = c.get("more")
            if m:
                paras.append(_p([_run(m.get("prefix", " ")),
                                 _text_control(m["key"], m["alias"], "specify", ids, multiline=bool(m.get("multiline")))]))
    if row.get("after"):
        paras.append(_p([_run(row["after"], style="HelpText")]))
    return paras


def _label_cell(row, star=True):
    lab = [_run(row["label"], size=20, bold=True)]
    if row.get("required") and star:
        lab.append(_run(" *", bold=True, color=RED))
    paras = [_p(lab)]
    if row.get("help"):
        paras.append(_p([_run(row["help"], style="HelpText")], spacing_after=0))
    return paras


def _table(widths, border, margins):
    """A table as the form has it: centred, a fixed layout, thin borders of one colour, and cell margins (vertical,
    horizontal)."""
    borders = [_el(f"w:{s}", {"w:val": "single", "w:sz": 4, "w:space": 0, "w:color": border})
               for s in ("top", "left", "bottom", "right", "insideH", "insideV")]
    v, h = margins
    mar = [_el(f"w:{s}", {"w:w": x, "w:type": "dxa"}) for s, x in (("top", v), ("left", h), ("bottom", v), ("right", h))]
    tblpr = _el("w:tblPr", None, [_el("w:tblW", {"w:type": "auto", "w:w": 0}), _el("w:jc", {"w:val": "center"}),
                                  _el("w:tblBorders", None, borders), _el("w:tblLayout", {"w:type": "fixed"}),
                                  _el("w:tblCellMar", None, mar),
                                  _el("w:tblLook", {"w:firstColumn": 1, "w:firstRow": 1, "w:lastColumn": 0, "w:lastRow": 0,
                                                    "w:noHBand": 0, "w:noVBand": 1, "w:val": "04A0"})])
    grid = _el("w:tblGrid", None, [_el("w:gridCol", {"w:w": w}) for w in widths])
    return _el("w:tbl", None, [tblpr, grid])


def _cell(width, paras, fill=None):
    tcpr = [_el("w:tcW", {"w:type": "dxa", "w:w": width})]
    if fill:
        tcpr.append(_el("w:shd", {"w:val": "clear", "w:color": "auto", "w:fill": fill}))
    return _el("w:tc", None, [_el("w:tcPr", None, tcpr)] + list(paras))


def _rows_table(rows, ids, star=True):
    tbl = _table((4819, 4819), "C9D1DC", (70, 100))           # the grid of the form; the cells set their widths
    for row in rows:
        tr = _el("w:tr", None, [_el("w:trPr", None, [_el("w:cantSplit")]),
                                _cell(LABEL_W, _label_cell(row, star)), _cell(FIELD_W, _field_cell(row, ids), FIELD_FILL)])
        tbl.append(tr)
    return tbl


STYLES = {  # the paragraph and character styles of the form of 2026-12-05, on the default template of python-docx
    "Normal": '<w:pPr><w:spacing w:after="40" w:before="0" w:line="259" w:lineRule="auto"/></w:pPr>'
              '<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Calibri"/><w:sz w:val="21"/></w:rPr>',
    "Title": '<w:pPr><w:keepNext/><w:spacing w:after="40" w:line="240" w:lineRule="auto" w:before="0"/><w:contextualSpacing/></w:pPr>'
             '<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Calibri" w:cs="Calibri"/><w:b/><w:i w:val="0"/>'
             '<w:color w:val="1F3864"/><w:spacing w:val="5"/><w:kern w:val="28"/><w:sz w:val="40"/><w:szCs w:val="52"/></w:rPr>',
    "Heading1": '<w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="280" w:after="80"/><w:outlineLvl w:val="0"/></w:pPr>'
                '<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Calibri" w:cs="Calibri"/><w:b/><w:bCs/>'
                '<w:i w:val="0"/><w:color w:val="1F3864"/><w:sz w:val="26"/><w:szCs w:val="28"/></w:rPr>',
    "Heading2": '<w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="200" w:after="60"/><w:outlineLvl w:val="1"/></w:pPr>'
                '<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Calibri" w:cs="Calibri"/><w:b/><w:bCs/>'
                '<w:i w:val="0"/><w:color w:val="1F3864"/><w:sz w:val="23"/><w:szCs w:val="26"/></w:rPr>',
}
CHAR_STYLES = {"PlaceholderText": '<w:rPr><w:color w:val="808080"/></w:rPr>',
               "HelpText": f'<w:rPr><w:color w:val="{GREY}"/><w:sz w:val="17"/></w:rPr>'}


def _set_styles(d):
    from lxml import etree
    root = d.styles.element
    ns = {"w": W}
    wrap = lambda x: etree.fromstring(f'<w:x xmlns:w="{W}">{x}</w:x>')
    for sid, xml in STYLES.items():
        st = root.find(f"w:style[@w:styleId='{sid}']", ns)
        for t in ("pPr", "rPr"):
            old = st.find(f"w:{t}", ns)
            if old is not None:
                st.remove(old)
        for el in wrap(xml):
            st.append(el)
    for sid, xml in CHAR_STYLES.items():
        st = etree.SubElement(root, f"{{{W}}}style")
        st.set(f"{{{W}}}type", "character")
        st.set(f"{{{W}}}customStyle", "1")
        st.set(f"{{{W}}}styleId", sid)
        nm = etree.SubElement(st, f"{{{W}}}name")
        nm.set(f"{{{W}}}val", sid)
        for el in wrap(xml):
            st.append(el)


def _header_footer(d, src):
    sec = d.sections[0]
    hp = sec.header.paragraphs[0]._p
    for x in list(hp):
        hp.remove(x)
    hp.append(_el("w:pPr", None, [_el("w:pStyle", {"w:val": "Header"}), _el("w:jc", {"w:val": "right"})]))
    hp.append(_run(src["header"], size=17, color=GREY))
    fp = sec.footer.paragraphs[0]._p
    for x in list(fp):
        fp.remove(x)
    fp.append(_el("w:pPr", None, [_el("w:pStyle", {"w:val": "Footer"}), _el("w:jc", {"w:val": "center"})]))
    fld = lambda instr: _el("w:fldSimple", {"w:instr": instr}, [_el("w:r", None, [
        _el("w:rPr", None, [_el("w:sz", {"w:val": 17}), _el("w:color", {"w:val": GREY})]), _el("w:t", None, text="1")])])
    for x in (_run(src["footer"] + " · Page ", size=17, color=GREY), fld("PAGE"), _run(" of ", size=17, color=GREY),
              fld("NUMPAGES")):
        fp.append(x)


def build_document(path=FIELDS):
    """The template as a python-docx Document, part by part as the source gives them."""
    import datetime
    import docx
    from docx.shared import Twips
    src, _ = load(path)
    d = docx.Document()
    _set_styles(d)
    sec = d.sections[0]
    sec.page_width, sec.page_height = Twips(11906), Twips(16838)
    sec.top_margin = sec.bottom_margin = Twips(1020)
    sec.left_margin = sec.right_margin = Twips(1134)
    sec.header_distance = sec.footer_distance = Twips(720)
    _header_footer(d, src)
    body = d.element.body
    sectpr = body.find(f"{{{W}}}sectPr")
    for p in list(body.findall(f"{{{W}}}p")):
        body.remove(p)
    add = lambda el: sectpr.addprevious(el)
    ids = _Ids()
    add(_p([_run(src["title"])], style="Title"))
    add(_p([_run(src["subtitle"], size=20, color=GREY)], spacing_after=160))
    it = src["intro"]
    box = _table((LABEL_W + FIELD_W,), BOX_FILL, (120, 160))
    note_before, _, note_after = it["note"].partition("*")
    paras = [_p([_run(it["title"], bold=True, color=NAVY)])]
    paras += [_p([_run(f"{i}.\u2002{s}")], ind=283) for i, s in enumerate(it["steps"], 1)]
    paras.append(_p([_run(note_before, size=19), _run("*", bold=True, color=RED), _run(note_after, size=19)], spacing_before=80))
    box.append(_el("w:tr", None, [_cell(LABEL_W + FIELD_W, paras, BOX_FILL)]))
    add(box)
    spacer = lambda: _p([], spacing_after=0)                    # the empty paragraph that follows every table
    add(spacer())
    for part in src["parts"]:
        add(_p([_run(part["heading"])], style="Heading1", page_break=bool(part.get("page_break"))))
        if part.get("note"):
            add(_p([_run(part["note"], size=19, color=GREY)], spacing_after=80, keep_next=True))
        if part.get("grey"):
            add(_p([_run(part["grey"], size=19, color=GREY)]))
        if part.get("plain"):
            add(_p([_run(part["plain"])]))
        for b in part.get("bullets") or []:
            add(_p([_run(b)], style="ListBullet"))
        if part.get("plain_after"):
            add(_p([_run(part["plain_after"])]))
        if part["_rows"]:
            add(_rows_table(part["_rows"], ids))
            add(spacer())
        for o, rows in part["_outcomes"]:
            add(_p([_run(o["label"])], style="Heading2"))
            add(_rows_table(rows, ids, star=False))
            add(spacer())
        if part.get("note_after"):
            add(_p([_run(part["note_after"], size=19, color=GREY)], spacing_before=80))
    from docx.oxml.ns import qn                                   # Word 2013 and later, not the compatibility mode
    for cs in d.settings.element.iter(qn("w:compatSetting")):        # (Johan, STOP W of 2026-12-05)
        if cs.get(qn("w:name")) == "compatibilityMode":
            cs.set(qn("w:val"), "15")
    cp = d.core_properties
    cp.title, cp.author, cp.last_modified_by = src["title"], "SMAIHDA analysis hub", "SMAIHDA analysis hub"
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
    """Every content control of the document: [{tag, alias, box (None for a text control, else ticked or not),
    placeholder (showing its placeholder), text (one line per paragraph or line break)}]."""
    from lxml import etree
    with zipfile.ZipFile(docx_path) as z:
        root = etree.fromstring(z.read("word/document.xml"))
    ns = {"w": W, "w14": W14}
    out = []
    for sdt in root.iter(f"{{{W}}}sdt"):
        pr = sdt.find("w:sdtPr", ns)
        get = lambda t: (pr.find(f"w:{t}", ns).get(f"{{{W}}}val") if pr is not None and pr.find(f"w:{t}", ns) is not None else None)
        cb = pr.find("w14:checkbox", ns) if pr is not None else None
        box = None
        if cb is not None:
            ch = cb.find("w14:checked", ns)
            box = ch is not None and ch.get(f"{{{W14}}}val") in ("1", "true", "on")
        content = sdt.find("w:sdtContent", ns)
        lines = []
        if content is not None:
            paras = content.findall(".//w:p", ns) or [content]
            for p in paras:
                t = "".join(x.text or "" if x.tag == f"{{{W}}}t" else "\n"
                            for x in p.iter(f"{{{W}}}t", f"{{{W}}}br", f"{{{W}}}cr"))
                lines += t.split("\n")
        out.append({"tag": get("tag") or None, "alias": get("alias"), "box": box, "lock": get("lock"),
                    "placeholder": pr is not None and pr.find("w:showingPlcHdr", ns) is not None,
                    "text": "\n".join(lines).strip()})
    return out


def answer_cells(docx_path):
    """v1.6.0 (form version 4; D9): (label, text of the answer cell) of each row of the form, in the order of the
    document; the label is the first paragraph of the left cell, without the red *. Used only to quote, in the
    error of a field whose control was deleted, what was typed in its cell; an answer is never read from it."""
    from lxml import etree
    with zipfile.ZipFile(docx_path) as z:
        root = etree.fromstring(z.read("word/document.xml"))
    ns = {"w": W}
    text = lambda el: "".join(x.text or "" for x in el.iter(f"{{{W}}}t"))
    out = []
    for tr in root.iter(f"{{{W}}}tr"):
        tcs = tr.findall("w:tc", ns)
        if len(tcs) != 2:
            continue
        ps = tcs[0].findall("w:p", ns)
        if not ps:
            continue
        label = text(ps[0]).rstrip(" *").strip()
        out.append((label, " ".join(text(p) for p in tcs[1].findall(".//w:p", ns)).strip()))
    return out


def _name(f, c=None):
    return f"{f['key']} ({f['alias']})" if c is None else f"{f['key']}={c['value']} ({c['alias']})"


def parse(docx_path, path=FIELDS):
    """The answers of a filled template by key, and the errors, each naming its field. Returns (answers, errors)."""
    src, fields = load(path)
    known = set(tags(fields))
    errors, seen = [], {}
    try:
        ctrls = controls(docx_path)
    except (zipfile.BadZipFile, KeyError, OSError) as e:
        return {}, [f"{os.path.basename(docx_path)} is not a Word document that can be read ({e})"]
    for c in ctrls:
        if not c["tag"]:
            errors.append(f"a content control without its tag ({c['alias'] or c['text'][:40]!r}): the form has been "
                          f"changed; fill in a fresh copy of the request template")
        elif c["tag"] not in known:
            errors.append(f"the tag {c['tag']!r} is not a field of the request")
        elif c["tag"] in seen:
            errors.append(f"{c['tag']}: the field is in the document twice")
        else:
            seen[c["tag"]] = c
    by_key = {f["key"]: f for f in fields}
    answers, ticked, filled = {}, {}, {}
    _cells = []

    def cells():
        if not _cells:
            _cells.extend(answer_cells(docx_path) or [("", "")])
        return _cells
    # v1.5.0 (form version 3): a form of an earlier release lacks the rows marked new_in; it is read with the default
    # design, and the missing rows are not errors
    older = not any(t.startswith("analysis.design=") for t in seen)
    notes = []
    if older and "analysis.design" in by_key:
        notes.append("analysis.design: the form has no field Design (a form of an earlier release); read as two_level, "
                     "areas crossed with sociodemographic strata")

    def skip_missing(f):
        return older and f.get("new_in")

    def text_value(f):
        c = seen[f["key"]]
        if c["box"] is not None:
            errors.append(f"{_name(f)}: a check box where the form has a text field")
            return None
        shown = _shown(f)
        if c["placeholder"] or not c["text"] or c["text"] == shown:
            return None                                       # empty, or still showing its grey default or example
        return c["text"]

    for f in fields:
        if f["type"] in ("choice", "multi"):
            vals = []
            for ch in f["choices"]:
                t = f"{f['key']}={ch['value']}"
                if t not in seen:
                    if not skip_missing(f):
                        errors.append(f"{_name(f, ch)}: the box is missing from the document")
                elif seen[t]["box"] is None:
                    errors.append(f"{_name(f, ch)}: a text field where the form has a check box")
                elif seen[t]["box"]:
                    vals.append(ch["value"])
            ticked[f["key"]] = vals
            continue
        if f["key"] not in seen:
            if skip_missing(f):
                answers[f["key"]] = None
                continue
            same = [g for g in fields if g.get("label") == f.get("label") and g["type"] not in ("choice", "multi")]
            rows_ = [t for lab, t in cells() if lab == f.get("label")]
            i_ = same.index(f) if f in same else 0
            cell = rows_[i_] if i_ < len(rows_) else ""
            errors.append(f"{_name(f)}: the field is missing from the document: its grey field was deleted, and the answer "
                          f"belongs inside it" + (f". The text left in its cell reads {cell!r}; question for the requester: "
                                                   f"is this the answer?" if cell else "; fill in a fresh copy of the request "
                                                   f"template"))
            continue
        v = text_value(f)
        filled[f["key"]] = v is not None
        if v is None:
            v = str(f["default"]) if f.get("default") is not None else None
        elif f["type"] == "list":
            v = [x.strip() for x in v.split("\n") if x.strip()]
        elif f["type"] == "date" and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
            errors.append(f"{_name(f)}: {v!r} is not a date written YYYY-MM-DD")
        answers[f["key"]] = v

    used = {}                                                             # Appendix A: is outcome n used?
    for f in fields:
        n = f.get("outcome")
        if n and n > 1:
            used[n] = used.get(n, False) or bool(filled.get(f["key"])) or bool(ticked.get(f["key"]))
    dvals = ticked.get("analysis.design") or []
    design = dvals[0] if len(dvals) == 1 else (by_key["analysis.design"].get("default") if "analysis.design" in by_key
                                                  and (older or not dvals) else None)

    def applies(f):
        """v1.5.0: a row applies in the designs it lists (all, where it lists none)."""
        return design is None or design in (f.get("designs") or [design])

    for f in fields:
        if f["type"] not in ("choice", "multi"):
            continue
        k, vals = f["key"], ticked[f["key"]]
        if skip_missing(f) and not vals:
            answers[k] = f.get("default")
            continue
        if not applies(f):
            dflt = f.get("default")
            dflt = [] if dflt is None else (dflt if isinstance(dflt, list) else [dflt])
            if vals and sorted(vals) != sorted(dflt):
                errors.append(f"{_name(f)}: not applicable in the design ticked, {design} ({', '.join(vals)} ticked); "
                              f"untick it, or tick the design that has it")
            answers[k] = (vals if f["type"] == "multi" else (vals[0] if len(vals) == 1 else None)) if vals else (
                [] if f["type"] == "multi" else None)
            continue
        need = (f.get("required") or (f["type"] == "choice" and f.get("default") is not None)
                or (f.get("used_required") and used.get(f.get("outcome"))))
        if f["type"] == "choice" and len(vals) > 1:
            errors.append(f"{_name(f)}: {len(vals)} boxes ticked ({', '.join(vals)}); tick one")
        elif need and not vals:
            errors.append(f"{_name(f)}: no box ticked; tick " + ("one" if f["type"] == "choice" else "at least one"))
        for ch in f["choices"]:
            for which in ("text", "more"):
                t = ch.get(which)
                if not t or t["key"] not in answers:
                    continue
                on, has = ch["value"] in vals, bool(filled.get(t["key"]))
                if on and not has:
                    errors.append(f"{_name(f, ch)}: the box is ticked and {t['key']} ({t['alias']}) is empty")
                elif has and not on:
                    errors.append(f"{t['key']} ({t['alias']}): a text is given and its box {k}={ch['value']} is not ticked")
        answers[k] = vals if f["type"] == "multi" else (vals[0] if len(vals) == 1 else None)
    for f in fields:                                                      # required text fields
        if f["type"] in ("choice", "multi") or f.get("of"):
            continue
        need = (f.get("required") and applies(f)) or (f.get("used_required") and used.get(f.get("outcome")))
        if need and f["key"] in answers and answers[f["key"]] in (None, "", []):
            errors.append(f"{_name(f)}: a required field is empty")
        if not applies(f) and filled.get(f["key"]):
            errors.append(f"{_name(f)}: not applicable in the design ticked, {design}; leave it empty, or tick the design "
                          f"that has it")
    pdf = {k: answers.get(k) for k in ("data.pdf_doi", "data.pdf_page", "data.pdf_table", "data.pdf_total")}
    if any(pdf[k] for k in ("data.pdf_page", "data.pdf_table", "data.pdf_total")) and not pdf["data.pdf_doi"]:
        errors.append("data.pdf_doi (DOI): the page, the table or the total of a published table is given without the DOI "
                      "of the publication")
    if pdf["data.pdf_doi"] and not (pdf["data.pdf_page"] and pdf["data.pdf_table"]):
        errors.append("data.pdf_doi (DOI): a published table needs its page and its number beside the DOI "
                      "(data.pdf_page, data.pdf_table)")
    count = answers.get("outcomes.count")
    if count == "1":
        for n in sorted(x for x in used if used[x]):
            errors.append(f"outcomes.count (Number of outcomes): One is ticked, and Appendix A holds outcome {n}")
    elif count == "2-3" and not used.get(2):
        errors.append("outcomes.count (Number of outcomes): Two or three is ticked, and Appendix A holds no outcome 2")
    if used.get(3) and not used.get(2):
        errors.append("outcome3 (Outcome 3): Appendix A holds outcome 3 and no outcome 2")
    if notes:
        answers["_notes"] = notes
    return answers, errors


# ---- filling, for the tests ------------------------------------------------------------------------------------------
def fill(template, out, texts=None, ticks=None):
    """Writes a copy of the template as a requester fills it in Word: texts {key: text} in their text controls (the
    placeholder flag and style removed, several lines as line breaks), and ticks {group key: value or [values]}, which
    become the ticked boxes of that group, the others cleared. For the tests only."""
    from lxml import etree
    texts, ticks = texts or {}, ticks or {}
    with zipfile.ZipFile(template) as z:
        parts = {n: z.read(n) for n in z.namelist()}
    root = etree.fromstring(parts["word/document.xml"])
    ns = {"w": W, "w14": W14}
    for sdt in root.iter(f"{{{W}}}sdt"):
        pr = sdt.find("w:sdtPr", ns)
        tag = pr.find("w:tag", ns)
        key = tag.get(f"{{{W}}}val") if tag is not None else None
        cb = pr.find("w14:checkbox", ns)
        if cb is not None and key:
            grp, _, val = key.partition("=")
            if grp not in ticks:
                continue
            want = ticks[grp] if isinstance(ticks[grp], list) else [ticks[grp]]
            on = val in want
            cb.find("w14:checked", ns).set(f"{{{W14}}}val", "1" if on else "0")
            for t in sdt.find("w:sdtContent", ns).iter(f"{{{W}}}t"):
                t.text = CHECKED if on else UNCHECKED
            continue
        if key not in texts:
            continue
        ph = pr.find("w:showingPlcHdr", ns)
        if ph is not None:
            pr.remove(ph)
        c = sdt.find("w:sdtContent", ns)
        p = c.find("w:p", ns)
        p = c if p is None else p
        for r in p.findall("w:r", ns):
            p.remove(r)
        r = etree.SubElement(p, f"{{{W}}}r")
        for i, line in enumerate(str(texts[key]).split("\n")):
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
    """The controls of a template as they stand in it, and the text of its paragraphs outside them, for comparing the
    committed template with a fresh generation: ([(tag, alias, box, placeholder, text)], [paragraph text])."""
    from lxml import etree
    with zipfile.ZipFile(docx_path) as z:
        root = etree.fromstring(z.read("word/document.xml"))
    ctr = [(c["tag"], c["alias"], c["box"], c["placeholder"], c["text"]) for c in controls(docx_path)]
    paras = ["".join(t.text or "" for t in p.iter(f"{{{W}}}t") if not any(a.tag == f"{{{W}}}sdtContent" for a in t.iterancestors()))
             for p in root.iter(f"{{{W}}}p")]
    return ctr, paras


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
