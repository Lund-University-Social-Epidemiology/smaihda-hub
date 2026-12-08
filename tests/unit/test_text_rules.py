"""
v1.6.0 (task item 1.2; D21 of the plan; gap 1 of the review of the PIM analysis): the rules of hub/check_report.py
that read the text of a report, against the locking of the specification (hub/spec.py text_problems()). A rule that
refuses a word or a character of a report also refuses that word in a quoted text at locking, before any estimate,
since a report quotes those texts word for word; otherwise a specification locks, every measure is estimated, and the
run stops at the check of the report.

The table RULES has one row for each labelled rule of the docstring of hub/check_report.py (C1 to C38) and for each
style rule of check() and check_sheet() (the number words and the labels of their lists "st"). A row is either
"lock", with a probe: the report side (check(), check_one_grouping(), or the Swedish number words of check_sheet())
must find the probe in a report, and text_problems() must refuse it in a quoted text with the field named; or "none",
with the reason why the locking does not apply it. A label of the docstring or of the style lists without a row, and a
row without its label, fail (drift).
Planted: text_style() without the semicolon, the terms of one grouping set aside from every quoted text, and a label
added to the docstring without a row, each found. Clean: the table as it stands.
Run: python tests/unit/test_text_rules.py
"""
import copy
import inspect
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from hub import check_report as CR, keys as K, spec as specmod  # noqa: E402

NA = CR.NOT_APPLICABLE["en"]

# (kind, details). lock: (design, field, language, probe, marker of the report side, marker of the locking).
# none: the reason why the locking does not apply the rule to the quoted texts.
NUMBERS = "a rule on the numbers of the text; the quoted texts are set aside as whole spans before the numbers are counted (C26, D4)"
GENERATED = "a rule on the sentences that the toolkit writes from its rules, which a quoted text does not write"
RULES = {
    # the style rules of check() (steps 3 and 4) and of check_sheet() (steps 5 and 6)
    "number word": ("lock", ("two_level", "purpose", "en", "The two regions of the source.", "NUMBER WORD 'two'",
                             "a number word 'two'")),
    "semicolon": ("lock", ("two_level", "purpose", "en", "The regions; the strata.", "STYLE semicolon", "a semicolon")),
    "em dash": ("lock", ("two_level", "purpose", "en", "The regions — the strata.", "STYLE em dash", "an em dash")),
    "exclamation mark": ("lock", ("two_level", "purpose", "en", "The regions!", "STYLE exclamation mark",
                                  "an exclamation mark")),
    "en dash not in a range": ("lock", ("two_level", "purpose", "en", "The regions – the strata.",
                                        "STYLE en dash not in a range", "an en dash outside a range of digits")),
    "AUC other than coAUC, coAUC* or coAUC*EAR": ("lock", ("two_level", "purpose", "en", "The AUC of the strata.",
                                                           "STYLE AUC other than", "AUC other than coAUC")),
    "'contextual AUC' (write coAUC or coAUC*)": ("lock", ("two_level", "purpose", "en", "The contextual AUC.",
                                                          "STYLE 'contextual AUC'", "'contextual AUC'")),
    "superseded term": ("lock", ("two_level", "purpose", "en", "The region ARD of the source.",
                                 "STYLE superseded term", "a superseded term")),
    "doubled full stop": ("lock", ("two_level", "purpose", "en", "The share of the indicator..", "STYLE doubled full stop",
                                   "a doubled full stop")),
    # the labelled rules
    "C1": ("none", "the interface of the check (its arguments and its return), no rule on the text"),
    "C2": ("none", NUMBERS),
    "C3": ("lock", ("two_level", "purpose", "en", "The region ARD of the source.", "STYLE superseded term",
                    "a superseded term")),
    "C4": ("none", "a temporary citation is checked against the RIS file of a text, which the specification has not"),
    "C5": ("none", "warnings of the VT program removed, no rule"),
    "C6": ("none", "the cleaning of the text (bold marks), no rule"),
    "C7": ("none", NUMBERS),
    "C8": ("none", "the part of the text that is checked (before References), no rule"),
    "C9": ("none", "formula spans are markup that only the toolkit writes, and the texts of keys are set aside"),
    "C10": ("none", "a warning on the context of a key row, not a failure"),
    "C11": ("lock", ("two_level", "purpose", "en", "The AUC of the strata.", "STYLE AUC other than",
                     "AUC other than coAUC")),
    "C12": ("none", "the figures and their strata below small_stratum, " + GENERATED),
    "C13": ("none", NUMBERS),
    "C14": ("none", "the words of the specification are not number words: an exception that the locking shares "
                    "(text_style() reads spec_words())"),
    "C15": ("none", "the figures and their strata below minn, " + GENERATED),
    "C16": ("none", "the benchmark line of the figures of the report sheet, no rule on the text"),
    "C17": ("none", NUMBERS),
    "C18": ("none", "check_wording(): " + GENERATED + " (the constructions around the words of the specification)"),
    "C19": ("none", "check_wording(): " + GENERATED),
    "C20": ("none", "the counts and ranges of the periods, " + GENERATED),
    "C21": ("lock", ("two_level", "report.sv.title", "sv", "Två regioner i källan", "NUMWORD_SV", "a number word 'Två'")),
    "C23": ("none", "a warning on the context of a key row, not a failure"),
    "C24": ("none", "the references to the tables and figures of the report; the quoted texts are set aside (C33)"),
    "C25": ("none", "the sentences on masked cells and sensitivity analyses, " + GENERATED),
    "C26": ("none", "the rule that the locking applies the style rules (text_style()); its rows are those above"),
    "C27": ("none", "depends on build.margins, which the build sets after the locking; stage1 applies it to the data "
                    "report"),
    "C28": ("none", "the sentence of the unit, " + GENERATED),
    "C29": ("none", "the sentences of the rules of the request; the case is quoted and checked by the other rows"),
    "C30": ("none", "the keys of the design in a keys file, not a text"),
    "C31": ("none", "the numbers of a date on the report sheet, " + NUMBERS),
    "C32": ("lock", ("areas", "purpose", "en", "The sociodemographic strata of the source.", "ONE GROUPING a sentence",
                     "a word about the level held at one value")),
    "C33": ("none", "the references of the report set aside the quoted texts, no rule on them"),
    "C34": ("lock", ("two_level", "purpose", "en", "The regions {of the source}.", "UNRENDERED text in braces",
                     "a text in braces")),
    "C36": ("none", "check_wording(): the possessive after a count in the clauses of the benchmark, " + GENERATED),
    "C37": ("none", "check_figures(): the geometric check of the boxes, arrows and labels of the figures, not a rule on words"),
    "C38": ("none", "check_sheet_layout(): two labels of the sheet that overlap, a rule of the layout, not of words"),
    "C35": ("lock", ("two_level", "purpose", "en", "As Merlo et al.. wrote", "STYLE doubled full stop",
                     "a doubled full stop")),
}


def docstring_labels():
    """The labels C<n> of the list of adaptations in the docstring of hub/check_report.py."""
    return set(re.findall(r"^  (C\d+)\. ", CR.__doc__, re.M))


def style_labels():
    """The labels of the style rules of check() (step 4) and check_sheet() (step 6), as written in their lists."""
    src = inspect.getsource(CR.check) + inspect.getsource(CR.check_sheet)
    labs = set(re.findall(r'st \+= \[\("([^"]+)"', src))
    if re.search(r'st\.append\(\(f"superseded term', src):
        labs.add("superseded term")
    return labs | {"number word"}


def base_specs():
    vt = specmod.load(os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml"))
    areas = copy.deepcopy(vt)
    areas["design"] = "areas"
    areas["sociodemographic"] = []
    return {"two_level": vt, "areas": areas}


def results_for(sp):
    labels, words = K.stratum_texts(sp)
    S = lambda v: dict(value=v, lo=None, hi=None, unit="", source="")
    res = dict(meta=dict(engine=dict(version="1.10.0")),
               scalars={"sd.labels": S(json.dumps(labels, ensure_ascii=False)),
                        "sd.words": S(json.dumps(words, ensure_ascii=False))}, arrays={})
    return K.Results(res, sp)


def set_field(sp, field, text):
    node = sp
    parts = field.split(".")
    for k in parts[:-1]:
        node = node.setdefault(k, {})
    node[parts[-1]] = text


def report_side(design, lang, probe, specs, R):
    """The lines of the check of the report on a text holding the probe."""
    sp = specs[design]
    if lang == "sv":                                     # C21: the Swedish number words of check_sheet()
        return [f"NUMWORD_SV {m.group(0)!r}" for m in CR.NUMWORD_SV.finditer(probe)]
    if design != "two_level":
        text = f"# Report\n\n{probe}\n\n## Question 2. The strata\n\n{NA}\n\n## Question 4. The modification\n\n{NA}\n"
        return CR.check_one_grouping(sp, text)[1]
    return CR.check(R, sp, f"# Report\n\n{probe}\n", [])[1]


def run(rules):
    """Returns [(name, ok, detail)] for the table given."""
    out = []
    specs = base_specs()
    R = results_for(specs["two_level"])
    labels = docstring_labels() | style_labels()
    missing, extra = sorted(labels - set(rules)), sorted(set(rules) - labels)
    out.append((f"drift: every rule of hub/check_report.py has a row ({len(labels)} rules)", not missing,
                f"without a row: {missing}"))
    out.append(("drift: every row names a rule of hub/check_report.py", not extra, f"rows without a rule: {extra}"))
    order = lambda x: (0, int(x[0][1:]), "") if re.fullmatch(r"C\d+", x[0]) else (1, 0, x[0])
    for name, (kind, det) in sorted(rules.items(), key=order):
        if kind == "none":
            out.append((f"{name}: not applied at locking, with its reason", bool(det and det.strip()), ""))
            continue
        design, field, lang, probe, rep_mark, lock_mark = det
        rep = [x for x in report_side(design, lang, probe, specs, R) if rep_mark in x]
        sp = copy.deepcopy(specs[design])
        set_field(sp, field, probe)
        lk = [x for x in specmod.text_problems(sp) if x.startswith(f"{field}: ") and lock_mark in x]
        out.append((f"{name}: the report refuses {probe!r} and the locking refuses it in {field} (design {design})",
                    bool(rep) and bool(lk), f"report side {len(rep)}, locking {len(lk)}"))
    return out


def main():
    res = run(RULES)
    clean = all(ok for _, ok, _ in res)
    # planted: the semicolon removed from the locking
    orig = CR.text_style
    CR.text_style = lambda t, spec, lang="en": [x for x in orig(t, spec, lang) if x[0] != "a semicolon"]
    try:
        bad = [n for n, ok, _ in run(RULES) if not ok]
    finally:
        CR.text_style = orig
    res.append(("PLANTED: text_style() without the semicolon is found by its row", bad == [
        "semicolon: the report refuses 'The regions; the strata.' and the locking refuses it in purpose (design "
        "two_level)"], str(bad)))
    # planted: the terms of one grouping set aside from every quoted text at locking
    orig_c = specmod.CITATION_PATHS
    specmod.CITATION_PATHS = re.compile(r".*")
    try:
        bad = [n for n, ok, _ in run(RULES) if not ok]
    finally:
        specmod.CITATION_PATHS = orig_c
    res.append(("PLANTED: the terms of one grouping removed from the locking are found by the row of C32",
                len(bad) == 1 and bad[0].startswith("C32:"), str(bad)))
    # planted: a rule added to the docstring without a row
    orig_doc = CR.__doc__
    CR.__doc__ = orig_doc + "\n  C99. A new rule on the text.\n"
    try:
        bad = [d for n, ok, d in run(RULES) if not ok]
    finally:
        CR.__doc__ = orig_doc
    res.append(("PLANTED: a rule added to hub/check_report.py without a row is found", bad == [
        "without a row: ['C99']"], str(bad)))
    res.append(("clean control: every row of the table passes", clean, ""))
    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + d if d and not ok else ''}")
    print(f"unit/test_text_rules: {n_ok} of {len(res)} checks passed")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
