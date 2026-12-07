"""
hub/report_sheet.py: the report sheet, two A4 pages, point estimates only, one column per outcome (at most 3; more
outcomes give one sheet per group of 3).
  Page 1  coAUC* (general contextual effect) and coAUC (discriminatory accuracy) on the band scale
          of ESS Table 5, and Figure 3a of the ESS article for each outcome side by side, redrawn from the arrays of
          the locked results file on a common axis.
  Page 2  The six questions of the ESS article, a one-sentence answer per outcome and the measure behind it.

Every number is read from <ID>_results_locked.json. Text numbers are written through functions that record the key
and the string written (<ID>_report_sheet_keys.csv). Every plotted mark carries its key and stored value (data-k,
data-v), so that hub/check_report.check_sheet() can confirm the value and the position. Nothing here computes a
result. The program orders stored values (areas by share, strata within a band), chooses the larger of stored values
(Q4) and the wording that fits a stored band (Q3, Q5).

Starts from manuscript/report_sheet/make_report_sheet_VT.py (VT package v1.9.1). Its layout is kept.

Adaptations (each change from the VT program):
  S1. Inputs: the locked file and the spec, in place of the fixed path of vtfmt.py; the output folder is given.
  S2. One column per outcome of the spec, at most 3 (VT: the two phases); the panel width follows the number of
      columns; more outcomes give one sheet per group of 3, numbered.
  S3. Every word that named the VT design comes from the spec: the unit (units), the case (case_words of the
      outcome), the area label and plural, the dimensions in words (sociodemographic[].label, joined with a hyphen as
      a compound and with "and" in prose), the strata in words (category text), the colour group and its label
      (area.group), the order of the categories in the figures (figures.category_order; VT: women first), the title,
      the definition of a case and the note on the data (report.title, report.case_definition, report.data_note).
  S4. Terms of the ESS preprint where VT used superseded ones: "shared" for "common" in Q2, the measure column of Q2
      names the stratum ARD modification components; "overall share" for "national share" (the crude share of the
      outcome over all areas); coAUC* and coAUC for "contextual AUC*" and "contextual AUC", as in the full report
      (Johan, 2026-11-20).
  S5. The Stockholm footnote, the banner "Prototype, not for circulation" and the manuscript Figure 2 export are
      removed. A provenance line (analysis ID, toolkit and engine versions, date of locking) is added to page 2.
  S6. The note on strata without individuals names the outcome; missing() names the area-periods of the spec.
  S7. The keys file is <ID>_report_sheet_keys.csv; the PDF is <ID>_report_sheet.pdf (with -1, -2 for more sheets),
      the HTML beside it, and PNG images of the pages for review.
  S8. With one period, the subtitle names it once and the data line leaves out the number of periods pooled.
  S9. Labels (P2, Johan, 2026-11-21): the width of every label of page 1 is measured with the metrics of the font
      (Carlito, as embedded; measure()), and the label column of each panel and of the band scale is widened to the
      widest label, up to 45% of the panel (60 mm for the band scale), the stratum labels wrapped onto two or more
      lines at a comma or a space with the band of the stratum made taller where needed, a heading wider than its
      panel wrapped, and the label of the overall share kept inside the panel. VT clipped labels of three dimensions
      and long outcome labels at the left. Three panels are 57.3 mm wide (VT: 58, so that three panels and their two
      gaps ran 2 mm beyond the page; found by the check of the layout on the stress case). hub/check_report.check_sheet_layout() checks the boxes in the browser.
  S10. The benchmark of an outcome (spec outcomes[].benchmark, R15 of hub/build_results.py): a solid green line in its
      panel of page 1, beside the dashed line of the overall share, with its label on a row of its own, carrying the
      key <o>.bm.value like every mark; the legend names it, and the answer to Question 1 says whether the overall
      share meets it and how many areas do.
  S11. The count of Question 2 is out of K_std, the strata with at least settings.minn individuals, which alone have a
      modification component (P7).
  S12. No article, verb or construction depends on what a word of the spec names (Johan's review of 65c3feb,
      2026-11-22): a case word names an event in some specs (long wait, event) and a person in others (user), and a
      word may begin with a vowel. The note on the bands says that the strata "structure the share of <case words>"
      (else "the level of the outcome", the rule of the heading of Question 2 of the full report) and "identify the
      <case words>", not "the risk of a <case word>" and "identify the <units> with <case words>"; Question 1 opens
      "The overall share of <case words> was", not "<share> of <units> were <case words>"; Question 4 says "in a
      pattern of <dimensions> common to all <areas>" and "in patterns of <dimensions> specific to each <area>", not
      "in a <dimension> pattern"; Question 6 says that the other cases "were in strata", not that they "arose" there.
      The words of a stratum stand in parentheses (Question 1, "from 5.0% (men aged 35–44) to"; Question 2, "largest
      in the stratum (men aged 35–44)"), since the category text of a spec may be a noun ("men") or a qualifier ("with
      high income", "in group 1"): "from 5.0% in with high income" and "largest for in group 1" before. The plural of
      the period word is that of the spec (period.plural, V7 of hub/spec.py), not the label with an s. The area and
      the dimensions are listed with "and" before the last ("area and group" with one dimension, where "area, group"
      before), and so are the outcome labels of the default title.
  S13. Johan's review of f447220 (2026-11-22). The words of a stratum wrap as the rest of the text does (class st, no
      longer the no-wrap class nw), with a range of numbers (55–64) kept whole (class nb); before, a no-wrap span ran
      5 px into the gutter on page 2 of the golden Malmö sheet ("(women aged 55–64 with low income)."), and a longer
      stratum would have overlapped the next column. An inline block that wraps only when the whole stratum does not
      fit was tried and left short lines ("from 13.6%" alone on its line). The dimension labels are no longer joined with hyphens ("the
      sex-age group-income pattern"): Question 2 asks "Is the pattern of <dimensions> the same in every <area>?" and
      answers "the difference by <dimensions> in the <area> departed from the shared difference", Questions 3 and 5
      name "the strata of <dimensions>", and the caption of page 1 "each stratum of <dimensions>", the form of
      Question 4. The area-periods are named by hub/spec.py combination() (V8).
  S14. A count of one takes the singular on the sheet, as in the full report: "1 area-quarter was not reported" (was
      "1 area-quarters were not reported", page 2 of the long table of the second structure), "1 individual (0.01%)
      was masked", "has 1 stratum without reported individuals".
  S15. v1.0.1, request 1 (Johan, STOP A of 2026-11-23): with one period, missing() leaves out the area-periods, reported
      or not ("0 area-tables were not reported" on the golden Malmö sheet): "Cells masked for small numbers are left out
      (complete case)." and, per outcome, the masked cells only (rule a of hub/spec.py V9).
  S16. v1.0.1, request 2: every count before a fixed plural takes the singular after a count of one (pl()), on both
      pages ("in 1 of the 1 strata", "1 stratum").
  S17. v1.1.0, item 6 (Johan, task of 2026-11-23 and STOP A): the sheet in Swedish. With report_language sv, SheetSV
      writes the sheet from the fixed phrases of hub/sv.py and the Swedish words of the spec, with the numbers in their
      Swedish form, as <ID>_report_sheet, and Sheet writes the English sheet beside it as <ID>_report_sheet_en, each with
      its keys file (stems()); both are checked. The words of the figures, the legend and the band scale of Sheet are
      written by small methods (t_axis(), t_head_areas(), legend_texts(), band(), area_name() and the others) that SheetSV
      overrides; every English string is the one written before, and the English sheet is unchanged.
  S18. v1.2.0, item 5 (task of 2026-11-24): the subtitle and the data line name the periods of the analysis
      (periods.analysis_first, periods.analysis_last, periods.analysis_n), on the English and the Swedish sheet, where
      v1.1.0 named those of the source file ("January 2025 to December 2025", "12 months pooled" for an analysis of six
      of its months).
  S19. v1.2.0, item 4 (Johan, STOP A of 2026-11-24 and its review): for an outcome that declares units outside the
      stratum grid (outcomes[].outside_grid), the data line adds "<n> <units> (<x>%) in <k> <area-periods> belonged to no
      stratum and were not analysed", with one period "in <k> <areas>", a count of one in the singular, and the same in
      Swedish (hub/sv.py missing_og).
  S20. v1.3.0, S1, Q3 and Q4 (Johan, STOP A of 2026-11-24): a preliminary analysis (status: preliminary) begins the
      subtitle with "Preliminary analysis." ("Preliminär analys."); the data line names, after the missing cells, each
      area-period left out on the user's decision with its reason, and each known break of the source (its first period,
      its areas and its event), in English and in Swedish from the sv words of the spec.
  S21. v1.4.0, W1: Question 2 names its stratum by one rule in both languages, "largest for women aged 0–17" and "störst
      för kvinnor 0–17 år"; where the words of the stratum begin with a preposition (starts_with_preposition()), "largest
      in the stratum (with high income)" and "störst i stratumet (med hög inkomst)". B6: an area left out as a whole is
      named once on the data line, "every <period>" ("alla <periods>"). W2: with units.person false, the data line ends
      "The counts are of <units>, not of persons." ("Talen räknar <enheter>, inte personer.").
  S22. v1.6.0 (task item 2.1; #9 a, G1, G8, D5): the benchmark of Question 1 by the count of the groups that meet it
      (bm_sentence(); in Swedish q1_bm_met_none and q1_bm_not_none of hub/sv.py): for a count of zero "was met overall
      but in none of the <N> <groups>" or "was not met overall or in any of the <N> <groups>" ("uppnåddes totalt men inte
      i någon av" or "uppnåddes inte totalt och inte i någon av"), with no number for the zero. The note of the strata
      without reported units takes the singular after a count of one ("its cells", "It is left out"; strata_note_one).
  S23. v1.6.0 (task items 3.2 and 3.4; comment 1 of #9, p, G6, G9; R1, R13): the rows of a panel are at least a line of
      their labels apart (ROW_LH x the font size, the panel growing with its rows), so that no two labels overlap (v1.5.0:
      1.76 mm for a label of 2.04 mm); the band labels of the band scale (band_labels()) stay on one line where no two
      touch, and otherwise alternate between two lines, so that "absent" and "very small" ("obefintlig" and "mycket
      liten") get room at every width of the scale; a heading of a panel wrapped on two lines keeps its first line in
      place and goes down into the room left for it (v1.5.0 centred it, so that its first line rose into the label of
      the overall share). check_sheet_layout() of hub/check_report.py fails two labels of a panel, or two band labels,
      that overlap (C38). The order is unchanged: the lowest share at the top of every panel.
Unchanged: the key access functions and their record, the wording rules of Q1 to Q6 apart from S3 and S4, the
figures (scale, marks with data-k and data-v, band scale, legend), the CSS, and the rendering with Chromium
(Playwright) with Carlito embedded.

Run: python -m hub.report_sheet --spec <spec.yaml> --out <folder>   (after hub/build_results.py)
"""
import argparse
import csv
import html
import math
import os
import re
import subprocess
import sys

from hub import keys as K, spec as specmod, sv as svmod

INK, MUTED, RULE, GRID = "#16181d", "#555a63", "#d9dbe0", "#ecebe8"
BM_C = "#1d7a46"                          # S10: the benchmark line, distinct from the dashed overall share and the groups
LH = 1.17                                 # S9: line height of a wrapped label, in units of its font size
GROUP_C, OTHER_C = "#2a78d6", "#eb6834"   # dataviz reference slots 1 and 2, validated as a pair (light mode)
# Categorisation of coAUC* and coAUC, ESS Table 5 (constants of the method, not results)
BANDS = [(50, 55, "absent"), (55, 61, "very small"), (61, 66, "small"), (66, 72, "moderate"), (72, 77, "large"),
         (77, 100, "very large")]
ROW_LH = LH                               # S23 (v1.6.0): the pitch of the rows of a panel, in units of the font size
BAND_FS, BAND_GAP = 2.25, 0.6             # S23: the font size of the band labels and the least space between two, in mm
BAND_FILL = ["#f3f3f0", "#e8e8e4", "#dddcd7", "#d0cfc9", "#c3c2bb", "#b5b4ad"]
MONTHS = K.MONTHS


def andlist(xs):
    """S12: a list in running text, "a", "a and b", "a, b and c"."""
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def bm_sentence(x, met, count, n, N, Aw):
    """S22 (v1.6.0, task item 2.1; #9 a, G1, D5): the benchmark in Question 1 of the English sheet, by the count of the
    groups that meet it: "in <n> of <N> <groups>" for a count of one or more, as before, and for a count of zero "but in
    none of the <N> <groups>" or "or in any of the <N> <groups>", with no number for the zero."""
    if count == 0:
        return (f" The benchmark, at most {x}, was met overall but in none of the {N} {Aw}." if met else
                f" The benchmark, at most {x}, was not met overall or in any of the {N} {Aw}.")
    return f" The benchmark, at most {x}, was {'met overall and' if met else 'not met overall, and was met'} in {n} of {N} {Aw}."


def esc(x):
    return html.escape(str(x), quote=True)


def f3(x):
    return f"{x:.3f}"


def akey(arr, p, sel, field):
    return f"arrays.{arr}.{p}[{';'.join(f'{k}={x}' for k, x in sel.items())}].{field}"



PREPOSITIONS = {"en": ("with", "without", "in", "among", "for", "of", "by", "to", "from", "at", "on", "under", "over",
                       "aged", "within", "between"),
                "sv": ("i", "bland", "för", "av", "med", "utan", "hos", "till", "från", "på", "vid", "om", "under",
                       "över", "mellan", "inom")}


def starts_with_preposition(words, lang):
    """W1 (v1.4.0): whether the words of a stratum begin with a preposition, so that "largest for" or "störst för" cannot
    stand before them ("largest for with high income")."""
    first = str(words).strip().split(" ")[0].lower() if str(words).strip() else ""
    return first in PREPOSITIONS[lang]

class Scale:
    def __init__(self, d0, d1, r0, r1):
        self.d0, self.d1, self.r0, self.r1 = d0, d1, r0, r1

    def __call__(self, x):
        return self.r0 + (x - self.d0) / (self.d1 - self.d0) * (self.r1 - self.r0)

    def attrs(self):
        return f'data-d0="{self.d0}" data-d1="{self.d1}" data-r0="{self.r0}" data-r1="{self.r1}"'


def dot(sc, k, val, y, r, fill, stroke="none", sw=0, unit=1.0, cls="mk"):
    return (f'<circle class="{cls}" cx="{f3(sc(val / unit))}" cy="{f3(y)}" r="{r}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}" data-k="{esc(k)}" data-v="{repr(val)}" data-u="{unit}"/>')


def seg(sc, k1, v1, k2, v2, y, color, sw, opacity=1.0, unit=1.0):
    return (f'<line class="mk2" x1="{f3(sc(v1 / unit))}" x2="{f3(sc(v2 / unit))}" y1="{f3(y)}" y2="{f3(y)}" '
            f'stroke="{color}" stroke-width="{sw}" stroke-opacity="{opacity}" data-k1="{esc(k1)}" data-v1="{repr(v1)}" '
            f'data-k2="{esc(k2)}" data-v2="{repr(v2)}" data-u="{unit}"/>')


def vline(sc, k, val, y1, y2, color, sw, dash=None, unit=1.0):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    x = f3(sc(val / unit))
    return (f'<line class="mk" x1="{x}" x2="{x}" y1="{f3(y1)}" y2="{f3(y2)}" stroke="{color}" stroke-width="{sw}"{d} '
            f'data-k="{esc(k)}" data-v="{repr(val)}" data-u="{unit}"/>')


def text(x, y, s, size, anchor="start", fill=INK, weight=400, cls=None, halo=False):
    c = f' class="{cls}"' if cls else ""
    h = ' stroke="#ffffff" stroke-width="0.9" paint-order="stroke" stroke-linejoin="round"' if halo else ""
    return (f'<text{c} x="{f3(x)}" y="{f3(y)}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" '
            f'font-weight="{weight}" dominant-baseline="middle"{h}>{s}</text>')


def band_labels(sc, name_of, y):
    """S23 (v1.6.0): the labels of the bands of the band scale, each centred on its band at y; where two neighbours would
    come closer than BAND_GAP (measure()), the labels alternate between y and the line below. Returns (the SVG texts,
    the height that the second line adds, 0 where one line suffices)."""
    pos = [((sc(a_) + sc(b_)) / 2, name_of(name)) for a_, b_, name in BANDS]
    ext = [(x - measure(t, BAND_FS) / 2, x + measure(t, BAND_FS) / 2) for x, t in pos]
    two = any(ext[i][1] + BAND_GAP > ext[i + 1][0] for i in range(len(ext) - 1))
    dy = LH * BAND_FS if two else 0.0
    return [text(x, y + (dy if two and i % 2 else 0.0), t, BAND_FS, "middle", MUTED, cls="band")
            for i, (x, t) in enumerate(pos)], dy


def text_lines(x, yc, lines, size, anchor="end", fill=INK, weight=400, halo=False):
    """S9: a label of one or more lines (escaped strings), centred vertically on yc."""
    if len(lines) == 1:
        return text(x, yc, lines[0], size, anchor, fill, weight, halo=halo)
    h = ' stroke="#ffffff" stroke-width="0.9" paint-order="stroke" stroke-linejoin="round"' if halo else ""
    y0 = yc - (len(lines) - 1) * LH * size / 2
    sp = "".join(f'<tspan x="{f3(x)}" {"y" if i == 0 else "dy"}="{f3(y0) if i == 0 else f3(LH * size)}">{ln}</tspan>'
                 for i, ln in enumerate(lines))
    return (f'<text x="{f3(x)}" y="{f3(y0)}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" '
            f'font-weight="{weight}" dominant-baseline="middle"{h}>{sp}</text>')


_FONTS = {}


def _font(bold):
    """The Carlito font of the sheet (regular or bold), for its advance widths (S9); None if it is not installed."""
    if bold not in _FONTS:
        _FONTS[bold] = None
        try:
            from fontTools.ttLib import TTFont
            path = subprocess.run(["fc-match", "-f", "%{file}", "Carlito:bold" if bold else "Carlito"], capture_output=True,
                                  text=True).stdout.strip()
            if path and "carlito" in os.path.basename(path).lower():
                f = TTFont(path)
                _FONTS[bold] = (f.getBestCmap(), f["hmtx"].metrics, f["head"].unitsPerEm)
        except Exception:                                                                       # noqa: BLE001
            pass
    return _FONTS[bold]


def measure(s, size, bold=False):
    """S9: the width in mm of the string s at the font size size (mm), from the advance widths of Carlito, with a margin
    of 3% for kerning and hinting; without the font, 0.6 of the size per character (wider than Carlito)."""
    f = _font(bold)
    if f is None:
        return 0.6 * size * len(s)
    cmap, hm, upm = f
    w = sum(hm.get(cmap.get(ord(ch), ".notdef"), hm.get(".notdef", (upm // 2, 0)))[0] for ch in s)
    return 1.03 * w * size / upm


def tokens(s, size=None, bold=False, maxw=None):
    """The pieces of a label between which it may wrap: the categories, at the commas that join them, and the words of a
    category only where the category alone is wider than maxw."""
    parts = s.split(", ")
    parts = [x + ("," if i < len(parts) - 1 else "") for i, x in enumerate(parts)]
    if maxw is None:
        return parts
    out = []
    for x in parts:
        out += x.split(" ") if measure(x, size, bold) > maxw else [x]
    return out


def wrap(s, size, bold, maxw):
    """S9: the lines of s, greedy, each at most maxw mm wide where a word allows it; a line breaks after the comma
    between two categories, and inside a category only where the category does not fit on a line."""
    words = tokens(s, size, bold, maxw)
    lines, cur = [], ""
    for w in words:
        cand = w if not cur else cur + " " + w
        if cur and measure(cand, size, bold) > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = cand
    lines.append(cur)
    return lines


def min_width(s, size, bold, nlines):
    """S9: the smallest width at which s fits on nlines lines (the widest word at least)."""
    lo = max(measure(w, size, bold) for w in s.split(" "))
    hi = measure(s, size, bold)
    if len(wrap(s, size, bold, lo)) <= nlines:
        return lo
    for _ in range(30):
        mid = (lo + hi) / 2
        if len(wrap(s, size, bold, mid)) <= nlines:
            hi = mid
        else:
            lo = mid
    return hi


class Sheet:
    """One report sheet for a group of at most 3 outcomes."""

    def __init__(self, R, spec, outcomes):
        self.R, self.spec, self.outcomes = R, spec, outcomes
        self.S, self.ARR = R.S, R.A
        self.USED = {}
        self.A, self.Ap = spec["area"]["label"], spec["area"]["plural"]
        self.U = spec["units"]
        dl = [d["label"] for d in spec["sociodemographic"]]
        self.dimp = " and ".join(dl) if len(dl) <= 2 else ", ".join(dl[:-1]) + " and " + dl[-1]   # sex and age
        self.adim = andlist([spec["area"]["label"]] + dl)            # S12: region, sex and age; area and group
        self.small = spec["settings"]["small_stratum"]
        g = spec["area"].get("group")
        self.group = g
        cases = {o["case_words"]["plural"] for o in outcomes}
        self.cases = cases.pop() if len(cases) == 1 else "cases"     # one word for the sheet when the outcomes share it
        # S12: the rule of the heading of Question 2 of the full report (F6): the share of the shared case words, else
        # the level of the outcome; no article or verb that depends on what the case word names
        self.level = f"the share of {self.cases}" if len({o["case_words"]["plural"] for o in outcomes}) == 1 \
            else "the level of the outcome"
        self.P = spec["period"].get("label", "period")
        self.Pp = specmod.period_words(spec)[1]                  # S12, V7
        self.AP, self.APp = specmod.area_period(spec)                         # S13, V8
        self.words, self.labels = self.R.words, self.R.labels                 # S17: the strata in words and in tables

    # ---- S17 (v1.1.0, item 6): the words of the figures, the legend and the band scale, which SheetSV writes in Swedish
    lang = "en"

    def t_axis(self, cw):
        return f"{cw[0].upper()}{cw[1:]} (%)"

    def t_head_areas(self):
        return f"{self.Ap[0].upper()}{self.Ap[1:]}, ordered by share"

    def t_head_strata(self):
        return f"{self.dimp[0].upper()}{self.dimp[1:]} stratum, a dot for each {self.A}"

    def t_bm(self, x):
        return f"Benchmark {x}"

    def t_gauge_heads(self):
        return "General contextual effect", "Discriminatory accuracy"

    def t_gauge_area(self, x):
        return f"{self.A} alone {x}"

    def band_name(self, name):
        return name

    def band(self, key):
        """The band of a stored value, in the language of the sheet (S17)."""
        return self._log(key, self.band_name(str(self.v(key))))

    def area_name(self, label):
        return label

    def lab(self, o):
        """The label of an outcome on the sheet."""
        return o["label"]

    def legend_texts(self):
        return dict(other=f"Other {self.Ap}", share="Share with its 95% interval",
                    std=f"{self.A[0].upper()}{self.A[1:]} standardised for {self.dimp}", stratum=f"Stratum in all {self.Ap}",
                    overall="Overall share", bm="Benchmark, met at or below it",
                    group=(self.group or {}).get("label"))

    # ---- key access: every number on the sheet passes through one of these (unchanged) ------------------------------------
    def _log(self, key, s):
        self.USED.setdefault(key, set()).add(s)
        return s

    def v(self, key):
        return self.S[key]["value"]

    def pct(self, key, d=1):
        return self._log(key, K.num(self.v(key), d, lang=self.lang)) + K.pct_sign(self.lang)

    def cnt(self, key):
        return self._log(key, K.n0(self.v(key), self.lang))

    def pl(self, key, sg, pl):
        """S14: the singular after a count of one, else the plural."""
        return sg if self.v(key) == 1 else pl

    def dec(self, key, d=1):
        return self._log(key, K.num(self.v(key), d, lang=self.lang))

    def txt(self, key):
        return self._log(key, str(self.v(key)))

    def meta(self, path):
        return self._log("meta." + path, str(self.R.lookup("meta." + path)[0]))

    def spectext(self, path):
        """Text taken from the spec (a title, a definition, a licence), recorded as spec.<path> so that the check can
        compare it with the spec and set its numbers aside."""
        v = self.spec
        for part in path.split("."):
            v = v[int(part)] if isinstance(v, list) else v[part]
        return self._log("spec." + path, str(v))

    def period(self, key):
        return self._log(key, self.R.render(key, "period", lang=self.lang)[0])

    def day(self, key):
        return self._log(key, self.R.render(key, "date", lang=self.lang)[0])

    def stratum(self, key, before="", after=""):
        """A stratum in words, from its stored id and the words of the spec (S3). S13: the words wrap as the rest of the
        text does, with a range of numbers (55–64) kept whole."""
        sid = int(self.v(key))
        self._log(key, str(sid))
        w = self.words[sid]
        self._log("sd.words", w)
        inner = re.sub(r"(\S*\d–\d\S*)", r"<span class='nb'>\1</span>", esc(w))
        return f"<span class='st'>{esc(before)}{inner}{esc(after)}</span>"

    # ---- wording rules -------------------------------------------------------------------------------------------------
    def q1(self, p):
        o = self.o(p)
        return (f"The overall share of {o['case_words']['plural']} was {self.pct(p + '.prevalence')}. "       # S12
                f"By {self.A} the share ranged from {self.pct(p + '.d.crude_min')} in {esc(self.txt(p + '.d.crude_min_area'))} "
                f"to {self.pct(p + '.d.crude_max')} in {esc(self.txt(p + '.d.crude_max_area'))}, and by {self.dimp} from "
                f"{self.pct(p + '.d.sd_pooled_min')} {self.stratum(p + '.d.sd_pooled_min_sd', '(', ')')} to "     # S13
                f"{self.pct(p + '.d.sd_pooled_max')} {self.stratum(p + '.d.sd_pooled_max_sd', '(', ').')}" + self.q1_benchmark(p))

    def q1_benchmark(self, p):
        """S10: the benchmark in the answer to Question 1, where the spec gives one."""
        if p + ".bm.value" not in self.S:
            return ""
        a_ = p + ".bm.areas_crude_met"
        return bm_sentence(self.pct(p + ".bm.value"), self.v(p + ".bm.met"), self.v(a_),
                           "" if self.v(a_) == 0 else self.cnt(a_), self.cnt(p + ".d.n_areas"),
                           self.pl(p + ".d.n_areas", self.A, self.Ap))

    def q2(self, p):
        return (f"In {self.cnt(p + '.d.gamma_sig')} of {self.cnt(p + '.d.K_std')} {self.pl(p + '.d.K_std', 'stratum', 'strata')} "  # S13, S16
                f"the difference by {self.dimp} in "
                f"the {self.A} departed from the shared difference by more than 1.96 standard errors, against "
                f"{self.dec(p + '.d.gamma_sig_chance')} expected by chance. "
                + self.largest(p + ".d.gamma_msq_top_sd"))

    def largest(self, key):
        """W1 (v1.4.0): the stratum of Question 2 named after "largest for", "largest for women aged 0–17"; where its words
        begin with a preposition ("with high income"), in the stratum and in parentheses, as until v1.3.0."""
        if starts_with_preposition(self.words[int(self.v(key))], "en"):
            return f"The departures were largest in the stratum {self.stratum(key, '(', ').')}"
        return f"The departures were largest for {self.stratum(key, '', '.')}"

    def q3(self, p):
        bs, br = self.txt(p + ".band.AUC_s"), self.txt(p + ".band.AUC_area_s")
        lead = (f"Contextual structuring was {bs}" if bs == br
                else f"Contextual structuring was {bs} for the strata and {br} for the {self.A} alone")
        return (f"{lead}: coAUC* {self.pct(p + '.AUC_s')} for the strata and {self.pct(p + '.AUC_area_s')} for "
                f"the {self.A} alone. The strata held {self.pct(p + '.VPC_ASD_c')} of the variance between "
                f"{self.U['plural']} (VPC*).")

    def q4(self, p):
        phr = {"CCI": f"between {self.Ap}", "G": f"in a pattern of {self.dimp} common to all {self.Ap}",       # S12
               "CMI": f"in patterns of {self.dimp} specific to each {self.A}"}
        vals = {k: self.v(p + "." + k) for k in phr}
        top = max(vals, key=vals.get)                   # comparison of stored values, no new number
        rest = [k for k in phr if k != top]
        return (f"The largest share of the differences between strata lay {phr[top]} ({self.pct(p + '.' + top)}). "
                f"The other shares lay {phr[rest[0]]} ({self.pct(p + '.' + rest[0])}) and {phr[rest[1]]} "
                f"({self.pct(p + '.' + rest[1])}).")

    def q5(self, p):
        bs, br = self.txt(p + ".band.AUC"), self.txt(p + ".band.AUC_area")
        if bs == br:
            return (f"Discriminatory accuracy was {bs} for the strata (coAUC {self.pct(p + '.AUC')}) and for the "
                    f"{self.A} alone (coAUC {self.pct(p + '.AUC_area')}).")
        return (f"Discriminatory accuracy was {bs} for the strata (coAUC {self.pct(p + '.AUC')}) and {br} for "
                f"the {self.A} alone (coAUC {self.pct(p + '.AUC_area')}).")

    def q6(self, p):
        cw = self.o(p)["case_words"]["plural"]
        return (f"High-risk strata, at or above the overall share, held {self.pct(p + '.d.flag_share_individuals')} of "
                f"{self.U['plural']} and {self.pct(p + '.sens')} of {cw}. The other {self.pct(p + '.d.FN_share')} of "
                f"{cw} were in strata below the overall share.")                                                   # S12

    def questions(self):
        c, A = self.cases, self.A
        return [
            ("Q1", f"How common are {c}, and where?", self.q1, f"Crude share of {c}"),
            ("Q2", f"Is the pattern of {self.dimp} the same in every {A}?", self.q2,                          # S13
             "Stratum ARD modification components (γ) beyond 1.96 SE. Stratum with the largest mean squared γ"),
            ("Q3", f"How much of the heterogeneity between {self.U['plural']} is structured by the {A} and the "
                   f"strata of {self.dimp}?", self.q3, "General contextual effect: coAUC*, VPC*"),
            ("Q4", "Where do the differences between strata lie?", self.q4, "Shares of the variance between strata: CCI, G, CMI"),
            ("Q5", f"How well are {c} classified by the {A} and the strata of {self.dimp}?", self.q5,
             "Discriminatory accuracy: coAUC"),
            ("Q6", "What would be reached, and what would be left out, by a strategy directed at the high-risk strata?",
             self.q6, "Classification at the overall share: sensitivity, false negatives"),
        ]

    def o(self, p):
        return next(o for o in self.spec["outcomes"] if o["alias"] == p)

    def cw(self, p, n="plural"):
        """The case words of an outcome on the sheet (S17)."""
        return self.o(p)["case_words"][n]

    # ---- figures (page 1) -------------------------------------------------------------------------------------------------
    def xmax_common(self):
        """Common axis end for the panels: the next tenth above the largest upper limit shown (rule of the ESS program
        for Figure 3a), over all outcomes of the sheet so that the panels can be compared."""
        hi = max([c["p_hi"] for o in self.outcomes for c in self.ARR["cells"][o["alias"]] if c["n"] >= self.small] +
                 [r["p_hi"] for o in self.outcomes for r in self.ARR["areas"][o["alias"]]])
        return math.ceil(hi * 10) / 10

    def sd_order(self, p):
        """The strata in the order of the figures: the categories of each dimension in figures.category_order, else in
        the order of the spec (S3; VT: women first)."""
        order = self.spec["figures"].get("category_order") or {}
        dims = self.spec["sociodemographic"]
        pos = {}
        for d in dims:
            labs = order.get(d["name"]) or [c["label"] for c in d["categories"]]
            pos[d["name"]] = {lab: i for i, lab in enumerate(labs)}
        idx = specmod.sociodem_index(self.spec)
        key_of = {v["sd"]: tuple(pos[d["name"]][lab] for d, lab in zip(dims, labs)) for labs, v in idx.items()}
        return sorted(self.ARR["sd"][p], key=lambda s: key_of[s["sd"]])

    def panel_svg(self, p, xmax, W):
        areas = sorted(self.ARR["areas"][p], key=lambda r: r["p"])
        order = self.sd_order(p)
        FA, FS, FH = 2.04, 2.53, 2.48                                   # font sizes: areas, strata, headings
        # S9: the label column is widened to the widest label (stratum labels on two lines), up to 45% of the panel
        cap = 0.45 * W
        need = max([measure(self.area_name(r["area_name"]), FA) for r in areas] +
                   [min_width(self.labels[s["sd"]], FS, True, 2) for s in order])
        LW = min(max(23.0 if W >= 80 else 19.0, need + 0.6), cap)
        sd_lines = {s["sd"]: wrap(self.labels[s["sd"]], FS, True, LW - 0.6) for s in order}
        nl = max(len(x) for x in sd_lines.values())
        sc = Scale(0.0, xmax, LW + 1.2, W - 2.0)
        head_a = wrap(self.t_head_areas(), FH, True, W - 0.5)
        head_s = wrap(self.t_head_strata(), FH, True, W - 0.5)
        bm = (p + ".bm.value") in self.S                                       # S10
        off = 3.2 if bm else 0.0                                               # a row for the label of the benchmark
        ROW = max(1.76, ROW_LH * FA)                                           # S23 (v1.6.0)
        Y_REG = 8.2 + off + (len(head_a) - 1) * LH * FH
        y_sep = Y_REG + ROW * len(areas) + 1.2
        BH, GAP = max(6.75, nl * LH * FS + 0.9), 0.75
        Y_SD = y_sep + 5.0 + (len(head_s) - 1) * LH * FH
        y_end = Y_SD + len(order) * (BH + GAP) - GAP
        H = y_end + 8.4
        o = [f'<svg class="fig" xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{f3(H)}mm" '
             f'viewBox="0 0 {W} {f3(H)}" {sc.attrs()} data-panel="{p}">']
        for t in range(0, int(round(xmax * 100)) + 1, 10):
            x = sc(t / 100)
            o.append(f'<line x1="{f3(x)}" x2="{f3(x)}" y1="{Y_REG - 0.6}" y2="{f3(y_end)}" stroke="{GRID}" stroke-width="0.2"/>')
            o.append(f'<line x1="{f3(x)}" x2="{f3(x)}" y1="{f3(y_end + 0.4)}" y2="{f3(y_end + 1.3)}" stroke="{INK}" '
                     f'stroke-width="0.2"/>')
            o.append(text(x, y_end + 3.0, str(t), 2.53, "middle", MUTED, cls="tick"))
        o.append(f'<line x1="{f3(sc(0))}" x2="{f3(sc(xmax))}" y1="{f3(y_end + 0.4)}" y2="{f3(y_end + 0.4)}" '
                 f'stroke="{INK}" stroke-width="0.25"/>')
        cw = self.cw(p)
        o.append(text((sc(0) + sc(xmax)) / 2, y_end + 6.6, esc(self.t_axis(cw)), 2.64, "middle", INK))

        def top_label(val, y, s_, fill):
            """S9: a label centred on its line, moved inside the panel at either edge."""
            x, w = sc(val / 100), measure(s_, 2.53, True)
            if x + w / 2 > W - 0.3:
                return text(W - 0.3, y, s_, 2.53, "end", fill, 600, halo=True)
            if x - w / 2 < 0.3:
                return text(0.3, y, s_, 2.53, "start", fill, 600, halo=True)
            return text(x, y, s_, 2.53, "middle", fill, 600, halo=True)
        prev = self.v(p + ".prevalence")
        o.append(vline(sc, p + ".prevalence", prev, 3.6 + off, y_end, INK, 0.25, dash="0.9 0.7", unit=100.0))
        o.append(top_label(prev, 2.0, self.pct(p + ".prevalence"), INK))
        if bm:                                                                  # S10
            b = self.v(p + ".bm.value")
            o.append(vline(sc, p + ".bm.value", b, 3.6 + off, y_end, BM_C, 0.35, unit=100.0))
            o.append(top_label(b, 2.0 + off, self.t_bm(self.pct(p + '.bm.value')), BM_C))
        o.append(text_lines(0, 6.2 + off + (len(head_a) - 1) * LH * FH / 2, [esc(x) for x in head_a], FH, "start", MUTED,
                            600, halo=True))                                 # S23: a second line goes down, not up
        gflag = {r["cntry"]: r.get("group") for r in areas}
        for i, r in enumerate(areas):
            y = Y_REG + (i + 0.5) * ROW
            col = GROUP_C if gflag.get(r["cntry"]) else OTHER_C
            sel = {"cntry": r["cntry"]}
            name = self._log(akey("areas", p, sel, "area_name"), self.area_name(r["area_name"]))
            o.append(text(LW, y, esc(name), FA, "end", INK))
            o.append(seg(sc, akey("areas", p, sel, "p_lo"), r["p_lo"], akey("areas", p, sel, "p_hi"), r["p_hi"], y, col, 0.3, 0.4))
            o.append(seg(sc, akey("areas", p, sel, "p"), r["p"], akey("areas", p, sel, "EAR"), r["EAR"], y, col, 0.35))
            o.append(dot(sc, akey("areas", p, sel, "EAR"), r["EAR"], y, 0.58, "#ffffff", col, 0.3))
            o.append(dot(sc, akey("areas", p, sel, "p"), r["p"], y, 0.62, col))
        o.append(f'<line x1="0" x2="{W}" y1="{f3(y_sep)}" y2="{f3(y_sep)}" stroke="{INK}" stroke-width="0.3"/>')
        o.append(text_lines(0, y_sep + 3.0 + (len(head_s) - 1) * LH * FH / 2, [esc(x) for x in head_s], FH, "start", MUTED,
                            600, halo=True))
        cells = [c for c in self.ARR["cells"][p] if c["n"] >= self.small]
        for b_, s in enumerate(order):
            y0 = Y_SD + b_ * (BH + GAP)
            if b_:
                o.append(f'<line x1="0" x2="{W}" y1="{f3(y0 - GAP / 2)}" y2="{f3(y0 - GAP / 2)}" stroke="{RULE}" stroke-width="0.2"/>')
            self._log("sd.labels", self.labels[s["sd"]])
            o.append(text_lines(LW, y0 + BH / 2, [esc(x) for x in sd_lines[s["sd"]]], FS, "end", INK, 600))
            xs = sorted([c for c in cells if c["sd"] == s["sd"]], key=lambda c: c["p"])
            k = len(xs)
            for i, c in enumerate(xs):
                y = y0 + 0.08 * BH + (0.84 * BH * i / (k - 1) if k > 1 else 0.42 * BH)
                col = GROUP_C if gflag.get(c["cntry"]) else OTHER_C
                sel = {"cntry": c["cntry"], "sd": c["sd"]}
                o.append(seg(sc, akey("cells", p, sel, "p_lo"), c["p_lo"], akey("cells", p, sel, "p_hi"), c["p_hi"], y, col, 0.25, 0.35))
                o.append(dot(sc, akey("cells", p, sel, "p"), c["p"], y, 0.5, col))
            o.append(vline(sc, akey("sd", p, {"sd": s["sd"]}, "p"), s["p"], y0, y0 + BH, INK, 0.5))
        o.append("</svg>")
        return "".join(o)

    def gauges_svg(self):
        """Band scale of ESS Table 5 with a row for each outcome, for coAUC* (general contextual effect) and
        coAUC (discriminatory accuracy) on one shared scale. The area alone is given beside each row."""
        W = 184.0
        # S9: the label column fits the widest outcome label (up to 60 mm, wrapped beyond), and the right column the
        # widest value, band and area text
        labs = {oc["alias"]: wrap(self.lab(oc), 2.75, True, 60.0) for oc in self.outcomes}
        LW = max(22.0, max(measure(x, 2.75, True) for v in labs.values() for x in v) + 0.6)
        right = 0.0
        for oc in self.outcomes:
            for m_, a_ in (("AUC_s", "AUC_area_s"), ("AUC", "AUC_area")):
                pc = K.pct_sign(self.lang)
                right = max(right, measure(K.num(self.v(oc["alias"] + "." + m_), 1, lang=self.lang) + pc, 2.86, True)
                            + measure(" " + self.band_name(str(self.v(oc["alias"] + ".band." + m_))), 2.86)
                            + measure("  ·  " + self.t_gauge_area(K.num(self.v(oc["alias"] + "." + a_), 1, lang=self.lang) + pc),
                                      2.53))
        X0, X1 = LW + 2.0, min(134.0, W - 0.5 - 3.0 - right)
        sc = Scale(50.0, 100.0, X0, X1)
        gce, da = self.t_gauge_heads()
        groups = [("AUC_s", "AUC_area_s", gce, "coAUC*"), ("AUC", "AUC_area", da, "coAUC")]
        o, dy = band_labels(sc, self.band_name, 1.6)                                          # S23
        y = 3.6 + dy
        for meas, area_key, head, short in groups:
            o.append(text(0, y + 1.6, f'<tspan font-weight="700">{head}</tspan><tspan fill="{MUTED}">, {short}</tspan>',
                          2.6, "start", INK))
            y += 4.0
            for oc in self.outcomes:
                p = oc["alias"]
                yc = y + 2.0
                for (a_, b_, _), fill in zip(BANDS, BAND_FILL):
                    o.append(f'<rect x="{f3(sc(a_) + 0.15)}" y="{f3(y)}" width="{f3(sc(b_) - sc(a_) - 0.3)}" height="4.0" fill="{fill}"/>')
                val = self.v(p + "." + meas)
                o.append(text_lines(LW, yc, [esc(x) for x in labs[p]], 2.75, "end", INK, 600))
                o.append(f'<line x1="{f3(sc(val))}" x2="{f3(sc(val))}" y1="{f3(yc - 2.5)}" y2="{f3(yc + 2.5)}" stroke="#ffffff" stroke-width="1.3"/>')
                o.append(vline(sc, p + "." + meas, val, yc - 2.5, yc + 2.5, INK, 0.7))
                o.append(dot(sc, p + "." + meas, val, yc, 1.05, INK, "#ffffff", 0.35))
                band = self.band(p + ".band." + meas)
                o.append(f'<text x="{X1 + 3.0}" y="{f3(yc)}" font-size="2.86" fill="{INK}" dominant-baseline="middle">'
                         f'<tspan font-weight="700">{self.pct(p + "." + meas)}</tspan> {esc(band)}'
                         f'<tspan fill="{MUTED}" font-size="2.53">  ·  {esc(self.t_gauge_area(self.pct(p + "." + area_key)))}</tspan></text>')
                y += max(5.0, len(labs[p]) * LH * 2.75 + 0.6)                                   # S9
            y += 0.6
        for lim in sorted({a_ for a_, _, _ in BANDS} | {b_ for _, b_, _ in BANDS}):
            x = sc(lim)
            o.append(f'<line x1="{f3(x)}" x2="{f3(x)}" y1="{f3(y - 0.6)}" y2="{f3(y + 0.3)}" stroke="{MUTED}" stroke-width="0.2"/>')
            o.append(text(x, y + 1.9, str(lim), 2.37, "middle", MUTED, cls="blim"))
        H = y + 3.4
        return (f'<svg class="gauge" xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{f3(H)}mm" '
                f'viewBox="0 0 {W} {f3(H)}" {sc.attrs()}>' + "".join(o) + "</svg>")

    def legend(self):
        sw = lambda inner: f'<svg class="sw" viewBox="0 0 6 4" width="6mm" height="4mm">{inner}</svg>'
        items = []
        L = self.legend_texts()
        if self.group:
            items += [(sw(f'<circle cx="3" cy="2" r="0.9" fill="{GROUP_C}"/>'), L["group"]),
                      (sw(f'<circle cx="3" cy="2" r="0.9" fill="{OTHER_C}"/>'), L["other"])]
        items += [
            (sw(f'<line x1="0.6" x2="5.4" y1="2" y2="2" stroke="{MUTED}" stroke-width="0.35" stroke-opacity="0.5"/>'
                f'<circle cx="3" cy="2" r="0.9" fill="{MUTED}"/>'), L["share"]),
            (sw(f'<circle cx="3" cy="2" r="0.85" fill="#fff" stroke="{MUTED}" stroke-width="0.35"/>'), L["std"]),
            (sw(f'<line x1="3" x2="3" y1="0.2" y2="3.8" stroke="{INK}" stroke-width="0.6"/>'), L["stratum"]),
            (sw(f'<line x1="3" x2="3" y1="0.2" y2="3.8" stroke="{INK}" stroke-width="0.3" stroke-dasharray="0.9 0.7"/>'),
             L["overall"]),
        ]
        if any(o["alias"] + ".bm.value" in self.S for o in self.outcomes):                       # S10
            items.append((sw(f'<line x1="3" x2="3" y1="0.2" y2="3.8" stroke="{BM_C}" stroke-width="0.45"/>'), L["bm"]))
        return "<div class='legend'>" + "".join(f"<span class='li'>{s}<span>{esc(t)}</span></span>" for s, t in items) + "</div>"

    # ---- pages -------------------------------------------------------------------------------------------------------------
    def strata_note(self, p, notes):
        if int(self.v(p + ".build.empty_strata")) == 0:
            return ""
        P = self.P
        e_ = p + ".build.empty_strata"
        return notes.mark(p + "empty", f"{self.o(p)['label']} has {self.cnt(e_)} "
                                       f"{self.pl(e_, 'stratum', 'strata')} without "
                                       f"reported {self.U['plural']}, since {self.pl(e_, 'its', 'their')} cells were "
                                       f"masked or zero in every {P}. {self.pl(e_, 'It is', 'They are')} left out.")

    def panel_head(self, p, lab, notes):
        cw = self.o(p)["case_words"]["plural"]
        return (f"<div class='ph'><span class='ph-t'>{esc(lab)}</span><span class='ph-k'>{self.cnt(p + '.N')} "      # S16
                f"{self.pl(p + '.N', self.U['singular'], self.U['plural'])} · {self.pct(p + '.prevalence')} {cw} · "
                f"{self.cnt(p + '.K_all')}{self.strata_note(p, notes)} {self.pl(p + '.K_all', 'stratum', 'strata')}</span></div>")

    def title(self):
        if self.spec["report"].get("title"):
            return self.spectext("report.title")
        return f"{andlist(o['label'] for o in self.outcomes)} by {self.adim}"                              # S12

    def page1(self):
        notes = Notes()
        al0 = self.outcomes[0]["alias"]
        cdef = self.spectext("report.case_definition") if self.spec["report"].get("case_definition") else ""
        single = len(self.spec["period"]["periods"]) == 1
        when = (self.period('periods.analysis_first') if single                                  # S18: the analysis
                else f"{self.period('periods.analysis_first')} to {self.period('periods.analysis_last')}")   # S8
        sub = (("Preliminary analysis. " if self.spec.get("status") == "preliminary" else "")           # S20 (v1.3.0, S1)
               + f"{self.U['plural'][0].upper()}{self.U['plural'][1:]} in the {self.cnt(al0 + '.d.n_areas')} "        # S16
               f"{self.pl(al0 + '.d.n_areas', self.A, self.Ap)}, "
               f"{when}. {esc(cdef)} "
               f"Strata are the combinations of {self.adim}.")
        kpi = (f"<section class='kpi'><h2>How much do {self.adim} matter for {self.cases}?</h2>{self.gauges_svg()}"
               f"<p class='note'>coAUC* gives every stratum the same size and shows how strongly {self.adim} "
               f"structure {self.level}. coAUC counts {self.U['plural']} and shows "                               # S12
               f"how well {self.adim} identify the {self.cases}. Both run from 50% (no separation) to "
               f"100% (complete separation). {self.A[0].upper()}{self.A[1:]} alone: the same measure with the {self.A} as "
               f"the only context.</p></section>")
        xmax = self.xmax_common()
        k = len(self.outcomes)
        W = {1: 184.0, 2: 89.0, 3: 57.3}[k]                     # S9: 3 x 57.3 + 2 gaps of 6 = 183.9 mm (VT: 58, 2 mm too wide)
        panels = "".join(f"<div class='pn' style='width:{W}mm'>{self.panel_head(o['alias'], o['label'], notes)}"
                         f"{self.panel_svg(o['alias'], xmax, W)}</div>" for o in self.outcomes)
        cap = (f"Share of {self.cases} by {self.A} and by {self.dimp}. Top of each panel: the {self.Ap} ordered by their "
               f"share, crude (filled dot) and standardised for {self.dimp} (open dot). Below: the share in each "
               f"stratum of {self.dimp}, a dot for each {self.A} (strata with at least {self.small} {self.U['plural']}), and the "
               f"share of the stratum in all {self.Ap}.")
        return (f"<section class='page p1'><h1>{esc(self.title())}</h1>"
                f"<p class='sub'>{sub}</p>{kpi}<section class='fig'><h2>Where are {self.cases} common?</h2>"
                f"<div class='pns'>{panels}</div>{self.legend()}<p class='cap'>{esc(cap)}</p>{notes.html()}</section></section>")

    def outside_grid(self, p):
        """S19 (v1.2.0, item 4; Johan, STOP A of 2026-11-24): the units outside the stratum grid of an outcome that declares
        them, "<n> contacts (<x>%) in <k> region-months belonged to no stratum and were not analysed", with one period the
        areas ("in <k> regions"); empty without the declaration."""
        b = p + ".build."
        if b + "outside_grid_n" not in self.S:
            return ""
        nk, kk = b + "outside_grid_n", b + "outside_grid_area_periods"
        where = self.pl(kk, self.A, self.Ap) if specmod.single_period(self.spec) else self.pl(kk, self.AP, self.APp)
        return (f"{self.cnt(nk)} {self.pl(nk, self.U['singular'], self.U['plural'])} ({self.pct(b + 'outside_grid_share', 2)}) "
                f"in {self.cnt(kk)} {where} belonged to no stratum and {self.pl(nk, 'was', 'were')} not analysed")

    def records(self):
        """S20 (v1.3.0, Q3 and Q4): the area-periods left out on the user's decision, with their reason, and the known
        breaks in the reporting, in short, after the missing cells of the data line."""
        out = ""
        one = specmod.single_period(self.spec)
        items = []
        whole, done = set(specmod.left_out_areas(self.spec)), set()                            # v1.4.0, B6
        for r in self.R.A.get("left_out") or []:
            sel = f"arrays.left_out[area={r['area']};period={r['period']}]"
            if r["area_name"] in whole and not one:
                if r["area_name"] in done:
                    continue
                done.add(r["area_name"])
                nm = self.area_word(r["area_name"]) + ", " + self.every_period()
            else:
                nm = self.area_word(r["area_name"]) + ("" if one else " " + self.period(sel + ".period"))
            items.append(f"{nm}. {self.dot(self.lo_reason(r['index']))}")
        if items:
            out += f" {self.lo_head()} " + " ".join(items)
        bitems = []
        for b in self.R.A.get("breaks") or []:
            where = (self.every_area() if b["areas"] == "all" else
                     self.andl([self.area_word(a) for a in b["areas"]]))
            bitems.append(self.break_item(self.period(f"arrays.breaks[index={b['index']}].period"), where,
                                          self.dot(self.break_event(b["index"]))))
        if bitems:
            out += f" {self.breaks_head()} " + " ".join(bitems)
        return out

    @staticmethod
    def dot(t):
        t = t.rstrip()
        return t if t.endswith((".", "!", "?")) else t + "."

    def area_word(self, label):
        return label

    def andl(self, xs):
        return andlist(xs)

    def every_area(self):
        return f"every {self.A}"

    def every_period(self):                                                             # v1.4.0, B6
        return f"every {self.P}"

    def not_person(self):                                                               # v1.4.0, W2
        if specmod.unit_is_person(self.spec):
            return ""
        return f" The counts are of {self.U['plural']}, not of persons."

    def lo_head(self):
        return "Left out on the decision of the user:"

    def lo_reason(self, i):
        return self.spectext(f"exclude_area_periods.{i}.reason")

    def breaks_head(self):
        return "Known breaks in the reporting:"

    def break_event(self, i):
        return self.spectext(f"source.breaks.{i}.event")

    def break_item(self, period, where, event):
        return f"From {period}, in {where}: {event}"

    def missing(self):
        parts = []
        for oc in self.outcomes:
            p, lab = oc["alias"], oc["label"]
            m = (f"{self.cnt(p + '.build.masked_n')} {self.pl(p + '.build.masked_n', self.U['singular'], self.U['plural'])} "
                 f"({self.pct(p + '.build.masked_share', 2)}) {self.pl(p + '.build.masked_n', 'was', 'were')} masked"
                 if self.v(p + ".build.masked_n") > 0 else "no cells were masked")
            og = self.outside_grid(p)                                                    # S19
            if specmod.single_period(self.spec):                                       # S15, V9 rule a
                parts.append(f"{lab}: {m}, and {og}." if og else f"{lab}: {m}.")
                continue
            k_ = p + ".build.area_periods_nonreported"
            nr = f"{self.cnt(k_)} {self.pl(k_, self.AP, self.APp)} {self.pl(k_, 'was', 'were')} not reported"
            parts.append(f"{lab}: {m}, {nr}, and {og}." if og else f"{lab}: {m} and {nr}.")
        if specmod.single_period(self.spec):                                           # S15
            return "Cells masked for small numbers are left out (complete case). " + " ".join(parts)
        return (f"Cells masked for small numbers and {self.APp} not reported are left out (complete case). " + " ".join(parts))

    def page2(self):
        notes = Notes()
        k = len(self.outcomes)
        wq, wm = 21, 19
        wc = (100 - wq - wm) / k
        cols = f"<col style='width:{wq}%'>" + "".join(f"<col style='width:{wc:.1f}%'>" for _ in range(k)) + f"<col style='width:{wm}%'>"
        thead = "<tr><th>Question</th>" + "".join(f"<th>{esc(o['label'])}</th>" for o in self.outcomes) + "<th>Measure</th></tr>"
        rows = []
        for qid, question, fn, measure in self.questions():
            cells = "".join(f"<td>{fn(o['alias'])}</td>" for o in self.outcomes)
            row = (f"<tr><td class='q'><span class='qn'>{qid}</span><span class='qt'>{esc(question)}</span></td>"
                   f"{cells}<td class='mm'>{esc(measure)}</td></tr>")
            rows.append(row)
        src = self.spec["source"]
        note = self.spectext("report.data_note") if self.spec["report"].get("data_note") else ""
        pooled = ("" if len(self.spec["period"]["periods"]) == 1 else                                 # S8, V7, S16
                  f"{self.cnt('periods.analysis_n')} {self.pl('periods.analysis_n', self.P, self.Pp)} pooled, ")   # S18
        got = "downloaded" if src.get("pdf_table") else "extract of"                          # v1.6.0, 2.3 (D6)
        data = (f"Data: {self.spectext('source.dataset')}, {got} {self.day('build.extract_date')}, "
                f"{pooled}licence {self.spectext('source.licence')}{specmod.full_stop(src['licence'])} {note} "
                f"{self.missing()}{self.records()}"
                + self.not_person())                                                                  # v1.4.0, W2
        method = (f"Method: Simple-Means MAIHDA, smaihda v{self.meta('engine.version')}. coAUC* gives every "
                  f"stratum the same size and rates the general contextual effect. coAUC counts {self.U['plural']} "
                  f"and rates the discriminatory accuracy. Both are rated by the bands absent, very small, small, moderate, "
                  f"large and very large, an approximate guide. Overall share: the share of {self.cases} among all "
                  f"{self.U['plural']} of the outcome. The 95% intervals of every measure are given in the full report.")
        prov = (f"Analysis {self.meta('id')}, smaihda-hub {self.meta('toolkit.version')}, results locked "
                f"{self._log('meta.spec.locked_at', str(self.R.lookup('meta.spec.locked_at')[0])[:10])}.")
        return (f"<section class='page p2'><div class='rh'>{esc(self.title())}: questions and answers</div>"
                f"<table>{cols}<thead>{thead}</thead><tbody>{''.join(rows)}</tbody></table>"
                f"<footer>{notes.html()}<p>{esc(data)}</p><p>{esc(method)}</p><p class='prov'>{esc(prov)}</p></footer></section>")

    def document(self):
        body = self.page1() + self.page2()
        return (f"<!doctype html><html lang='en'><head><meta charset='utf-8'><title>{esc(self.title())}</title>"
                f"<style>{CSS}</style></head><body>{body}</body></html>")


class SheetSV(Sheet):
    """S17 (v1.1.0, item 6): the report sheet in Swedish. The layout, the figures, the marks and the keys are those of
    Sheet; every fixed sentence and phrase comes from hub/sv.py PHRASES, every word of the spec from its sv block
    (hub/sv.py Words), and every number is written in its Swedish form (hub/keys.py, lang sv)."""
    lang = "sv"

    def __init__(self, R, spec, outcomes):
        super().__init__(R, spec, outcomes)
        W = self.W = svmod.Words(spec)
        self.A, self.Ap, self.P, self.Pp = W.A, W.Ap, W.P, W.Pp
        self.U = {"singular": W.U, "plural": W.Up}
        self.dimp, self.adim = W.dimp, W.adim
        pls = {W.outcome[o["alias"]]["pl"] for o in outcomes}
        shared = pls.pop() if len(pls) == 1 else None
        self.cases = shared or svmod.PHRASES["cases_mixed"]                  # after "andel" (M1, cap, method)
        self.cases_q = shared or svmod.PHRASES["cases_mixed_q"]              # questions and headings (STOP S)
        self.level = (svmod.phrase("level_shared", cases=self.cases)
                      if len({W.outcome[o["alias"]]["pl"] for o in outcomes}) == 1 else svmod.PHRASES["level_mixed"])
        self.AP, self.APp = W.combination(False), W.combination(True)
        self.labels, self.words = K.stratum_texts(spec, "sv")

    @staticmethod
    def ph(key, **kw):
        return svmod.phrase(key, **kw)

    # ---- the words of the figures, the legend and the band scale
    def t_axis(self, cw):
        return self.ph("axis", cw_cap=svmod.cap(cw))

    def t_head_areas(self):
        return self.ph("head_areas", Ap_cap=svmod.cap(self.Ap))

    def t_head_strata(self):
        return self.ph("head_strata", dimp=self.dimp, A=self.A)

    def t_bm(self, x):
        return self.ph("bm_label", x=x)

    def t_gauge_heads(self):
        return svmod.PHRASES["gauge_gce"], svmod.PHRASES["gauge_da"]

    def t_gauge_area(self, x):
        return self.ph("gauge_area", Ap=self.Ap, x=x)

    def band_name(self, name):
        return svmod.BANDS[name]

    def area_name(self, label):
        return self.W.name(label)

    def lab(self, o):
        return self.W.outcome[o["alias"]]["label"]

    def cw(self, p, n="plural"):
        return self.W.outcome[p]["pl" if n == "plural" else "sg"]

    def legend_texts(self):
        return dict(other=self.ph("legend_other", Ap=self.Ap), share=svmod.PHRASES["legend_share"],
                    std=self.ph("legend_std", dimp=self.dimp), stratum=self.ph("legend_stratum", Ap=self.Ap),
                    overall=svmod.PHRASES["legend_overall"], bm=svmod.PHRASES["legend_bm"], group=self.W.group)

    def aname(self, key):
        """The name of an area stored under key, in Swedish, recorded under the key."""
        return self._log(key, self.area_name(str(self.v(key))))

    def Sw(self, key):
        return self.pl(key, svmod.PHRASES["stratum_sg"], svmod.PHRASES["stratum_pl"])

    # ---- the answers
    def q1(self, p):
        x = self.ph("q1", cw=self.cw(p), x=self.pct(p + ".prevalence"), A=self.A, Ap=self.Ap, y=self.pct(p + ".d.crude_min"),
                    name1=esc(self.aname(p + ".d.crude_min_area")), z=self.pct(p + ".d.crude_max"),
                    name2=esc(self.aname(p + ".d.crude_max_area")), dimp=self.dimp, s1x=self.pct(p + ".d.sd_pooled_min"),
                    s1=self.stratum(p + ".d.sd_pooled_min_sd", "(", ")"), s2x=self.pct(p + ".d.sd_pooled_max"),
                    s2=self.stratum(p + ".d.sd_pooled_max_sd", "(", ")."))
        return x + self.q1_benchmark(p)

    def q1_benchmark(self, p):
        if p + ".bm.value" not in self.S:
            return ""
        key = ("q1_bm_met" if self.v(p + ".bm.met") else "q1_bm_not") + ("_none" if self.v(p + ".bm.areas_crude_met") == 0
                                                                          else "")        # v1.6.0, 2.1 (D5)
        return self.ph(key, x=self.pct(p + ".bm.value"), n=("" if key.endswith("_none") else
                                                              self.cnt(p + ".bm.areas_crude_met")),
                       N=self.cnt(p + ".d.n_areas"), Aw=self.pl(p + ".d.n_areas", self.A, self.Ap))

    def q2(self, p):
        k_ = p + ".d.gamma_msq_top_sd"                                                   # W1 (v1.4.0): the guard
        prep = starts_with_preposition(self.words[int(self.v(k_))], "sv")
        return self.ph("q2_prep" if prep else "q2", n=self.cnt(p + ".d.gamma_sig"), K=self.cnt(p + ".d.K_std"),
                       Sw=self.Sw(p + ".d.K_std"), dimp=self.dimp, Ap=self.Ap, x=self.dec(p + ".d.gamma_sig_chance"),
                       s1=self.stratum(k_, "(", ").") if prep else self.stratum(k_, "", "."))   # STOP S: no parentheses

    def q3(self, p):
        bs, br = self.band(p + ".band.AUC_s"), self.band(p + ".band.AUC_area_s")
        return self.ph("q3_same" if bs == br else "q3_diff", bs=bs, br=br, x=self.pct(p + ".AUC_s"),
                       y=self.pct(p + ".AUC_area_s"), Ap=self.Ap, z=self.pct(p + ".VPC_ASD_c"), Up=self.U["plural"])

    def q4(self, p):
        phr = {"CCI": self.ph("q4_CCI", Ap=self.Ap), "G": self.ph("q4_G", dimp=self.dimp, Ap=self.Ap),
               "CMI": self.ph("q4_CMI", dimp=self.dimp, A=self.A)}
        vals = {k: self.v(p + "." + k) for k in phr}
        top = max(vals, key=vals.get)                   # comparison of stored values, no new number
        rest = [k for k in phr if k != top]
        return self.ph("q4", p1=phr[top], x=self.pct(p + "." + top), p2=phr[rest[0]], y=self.pct(p + "." + rest[0]),
                       p3=phr[rest[1]], z=self.pct(p + "." + rest[1]))

    def q5(self, p):
        bs, br = self.band(p + ".band.AUC"), self.band(p + ".band.AUC_area")
        return self.ph("q5_same" if bs == br else "q5_diff", bs=bs, br=br, x=self.pct(p + ".AUC"), Ap=self.Ap,
                       y=self.pct(p + ".AUC_area"))

    def q6(self, p):
        return self.ph("q6", x=self.pct(p + ".d.flag_share_individuals"), Up=self.U["plural"], y=self.pct(p + ".sens"),
                       cw=self.cw(p), z=self.pct(p + ".d.FN_share"))

    def questions(self):
        Q = lambda k: self.ph(k, cases=self.cases, cases_q=self.cases_q, dimp=self.dimp, A=self.A, Ap=self.Ap,
                              Up=self.U["plural"])
        return [("Q1", Q("Q1"), self.q1, Q("M1")), ("Q2", Q("Q2"), self.q2, Q("M2")), ("Q3", Q("Q3"), self.q3, Q("M3")),
                ("Q4", Q("Q4"), self.q4, Q("M4")), ("Q5", Q("Q5"), self.q5, Q("M5")), ("Q6", Q("Q6"), self.q6, Q("M6"))]

    # ---- the pages
    def strata_note(self, p, notes):
        if int(self.v(p + ".build.empty_strata")) == 0:
            return ""
        k = p + ".build.empty_strata"
        return notes.mark(p + "empty", self.ph(self.pl(k, "strata_note_one", "strata_note"), lab=self.lab(self.o(p)),
                                               n=self.cnt(k), Sw=self.Sw(k), Up=self.U["plural"], Pp=self.Pp))

    def panel_head(self, p, lab, notes):
        k = self.ph("panel_k", N=self.cnt(p + ".N"), Uw=self.pl(p + ".N", self.U["singular"], self.U["plural"]),
                    x=self.pct(p + ".prevalence"), cw=self.cw(p), K=self.cnt(p + ".K_all") + self.strata_note(p, notes),
                    Sw=self.Sw(p + ".K_all"))
        return f"<div class='ph'><span class='ph-t'>{esc(lab)}</span><span class='ph-k'>{k}</span></div>"

    def title(self):
        if self.spec["report"].get("title"):
            return self.spectext("report.sv.title")
        return self.ph("title", labels=svmod.andlist(self.lab(o) for o in self.outcomes), adim=self.adim)

    def page1(self):
        notes = Notes()
        al0 = self.outcomes[0]["alias"]
        cdef = self.spectext("report.sv.case_definition") if self.spec["report"].get("case_definition") else ""
        single = len(self.spec["period"]["periods"]) == 1
        when = (self.period("periods.analysis_first") if single                                     # S18
                else self.ph("when", first=self.period("periods.analysis_first"), last=self.period("periods.analysis_last")))
        sub = self.ph("sub", Up_cap=svmod.cap(self.U["plural"]), n=self.cnt(al0 + ".d.n_areas"),
                      Aw=self.pl(al0 + ".d.n_areas", self.A, self.Ap), when=when, cdef=esc(cdef), adim=self.adim)
        if self.spec.get("status") == "preliminary":                                     # S20 (v1.3.0, S1)
            sub = svmod.PHRASES["prelim"] + " " + sub
        kpi = (f"<section class='kpi'><h2>{esc(self.ph('kpi_h', adim=self.adim, cases_q=self.cases_q))}</h2>{self.gauges_svg()}"
               f"<p class='note'>{esc(self.ph('note', adim=self.adim, level=self.level, Up=self.U['plural'], cases_q=self.cases_q, Ap=self.Ap))}"
               f"</p></section>")
        xmax = self.xmax_common()
        k = len(self.outcomes)
        W = {1: 184.0, 2: 89.0, 3: 57.3}[k]
        panels = "".join(f"<div class='pn' style='width:{W}mm'>{self.panel_head(o['alias'], self.lab(o), notes)}"
                         f"{self.panel_svg(o['alias'], xmax, W)}</div>" for o in self.outcomes)
        cap = self.ph("cap", cases=self.cases, A=self.A, dimp=self.dimp, Ap=self.Ap, small=K.n0(self.small, "sv"),
                      Up=self.U["plural"])
        return (f"<section class='page p1'><h1>{esc(self.title())}</h1>"
                f"<p class='sub'>{sub}</p>{kpi}<section class='fig'><h2>{esc(self.ph('fig_h', cases_q=self.cases_q))}</h2>"
                f"<div class='pns'>{panels}</div>{self.legend()}<p class='cap'>{esc(cap)}</p>{notes.html()}</section></section>")

    def missing(self):
        parts = []
        one = specmod.single_period(self.spec)
        for oc in self.outcomes:
            p, lab = oc["alias"], self.lab(oc)
            m = (self.ph("missing_masked", N=self.cnt(p + ".build.masked_n"),
                         Uw=self.pl(p + ".build.masked_n", self.U["singular"], self.U["plural"]),
                         x=self.pct(p + ".build.masked_share", 2))
                 if self.v(p + ".build.masked_n") > 0 else svmod.PHRASES["missing_none"])
            og = self.outside_grid(p)                                                    # S19
            if one:                                                                     # S15, V9 rule a
                parts.append(self.ph("missing_outcome_one_og" if og else "missing_outcome_one", lab=lab, m=m, og=og))
                continue
            k_ = p + ".build.area_periods_nonreported"
            parts.append(self.ph("missing_outcome_og" if og else "missing_outcome", lab=lab, m=m, n=self.cnt(k_),
                                 APw=self.pl(k_, self.AP, self.APp), og=og))
        head = svmod.PHRASES["missing_head_one"] if one else self.ph("missing_head", APp=self.APp)
        return head + " " + " ".join(parts)

    def area_word(self, label):                                                          # S20, in Swedish
        return self.W.name(label)

    def andl(self, xs):
        return svmod.andlist(xs)

    def every_area(self):
        return self.ph("every_area", Ap=self.Ap)

    def every_period(self):                                                             # v1.4.0, B6
        return self.ph("every_period", Pp=self.Pp)

    def not_person(self):                                                               # v1.4.0, W2
        if specmod.unit_is_person(self.spec):
            return ""
        return " " + self.ph("not_person", Up=self.U["plural"])

    def lo_head(self):
        return svmod.PHRASES["left_out_head"]

    def lo_reason(self, i):
        return self.spectext(f"exclude_area_periods.{i}.sv.reason")

    def breaks_head(self):
        return svmod.PHRASES["breaks_head"]

    def break_event(self, i):
        return self.spectext(f"source.breaks.{i}.sv.event")

    def break_item(self, period, where, event):
        return self.ph("break_item", period=period, where=where, event=event)

    def outside_grid(self, p):
        """S19: the units outside the stratum grid in Swedish (hub/sv.py, missing_og)."""
        b = p + ".build."
        if b + "outside_grid_n" not in self.S:
            return ""
        nk, kk = b + "outside_grid_n", b + "outside_grid_area_periods"
        where = self.pl(kk, self.A, self.Ap) if specmod.single_period(self.spec) else self.pl(kk, self.AP, self.APp)
        return self.ph("missing_og", N=self.cnt(nk), Uw=self.pl(nk, self.U["singular"], self.U["plural"]),
                       x=self.pct(b + "outside_grid_share", 2), k=self.cnt(kk), APw=where)

    def page2(self):
        notes = Notes()
        k = len(self.outcomes)
        wq, wm = 21, 19
        wc = (100 - wq - wm) / k
        cols = f"<col style='width:{wq}%'>" + "".join(f"<col style='width:{wc:.1f}%'>" for _ in range(k)) + f"<col style='width:{wm}%'>"
        thead = (f"<tr><th>{svmod.PHRASES['th_q']}</th>" + "".join(f"<th>{esc(self.lab(o))}</th>" for o in self.outcomes)
                 + f"<th>{svmod.PHRASES['th_m']}</th></tr>")
        rows = []
        for qid, question, fn, measure in self.questions():
            cells = "".join(f"<td>{fn(o['alias'])}</td>" for o in self.outcomes)
            rows.append(f"<tr><td class='q'><span class='qn'>{qid}</span><span class='qt'>{esc(question)}</span></td>"
                        f"{cells}<td class='mm'>{esc(measure)}</td></tr>")
        note = self.spectext("report.sv.data_note") if self.spec["report"].get("data_note") else ""
        pooled = ("" if len(self.spec["period"]["periods"]) == 1 else
                  self.ph("pooled", n=self.cnt("periods.analysis_n"), Pp=self.pl("periods.analysis_n", self.P, self.Pp)))
        ds = self.spectext("source.sv.dataset") if (self.spec["source"].get("sv") or {}).get("dataset") else \
            self.spectext("source.dataset")                                    # STOP S: an optional Swedish name
        data = self.ph("data", dataset=ds, got=specmod.source_verb(self.spec, "sv"), date=self.day("build.extract_date"),
                       pooled=pooled, lic=self.spectext("source.licence"), dot=specmod.full_stop(self.spec["source"]["licence"]),
                       note=note, missing=self.missing()) + self.records() \
            + self.not_person()                                                                       # S20; W2
        method = self.ph("method", ver=self.meta("engine.version"), Up=self.U["plural"], cases=self.cases)
        prov = self.ph("prov", id=self.meta("id"), ver=self.meta("toolkit.version"),
                       date=self._log("meta.spec.locked_at", str(self.R.lookup("meta.spec.locked_at")[0])[:10]))
        return (f"<section class='page p2'><div class='rh'>{esc(self.ph('p2_head', title=self.title()))}</div>"
                f"<table>{cols}<thead>{thead}</thead><tbody>{''.join(rows)}</tbody></table>"
                f"<footer>{notes.html()}<p>{esc(data)}</p><p>{esc(method)}</p><p class='prov'>{esc(prov)}</p></footer></section>")

    def document(self):
        return super().document().replace("<html lang='en'>", "<html lang='sv'>", 1)


NOT_APPLICABLE = "Not applicable: the source does not report the strata by area."          # D5 (USER, decision 3)


class OneGrouping:
    """S21 (v1.5.0, task item c; D5 of the plan): the report sheet of a design with one grouping, the areas alone or the
    strata alone, in English (SheetOne) and in Swedish (SheetOneSV, the phrases one_* of hub/sv.py). One panel per outcome
    draws the groups ordered by share with their Wilson intervals, the overall share and the benchmark, with no open dot,
    since no standardisation applies, and no band of strata. The gauges give coAUC* and coAUC of the groups, with no area
    alone. Questions 1, 3, 5 and 6 are answered for the groups, and Questions 2 and 4 read the sentence of
    NOT_APPLICABLE."""

    def setup_one(self):
        self.dz = specmod.design(self.spec)
        sv_ = self.lang == "sv"
        if self.dz == "areas":
            self.G, self.Gp = self.A, self.Ap
            self.gdim = self.Ap if sv_ else f"the {self.Ap}"
        else:
            self.G, self.Gp = ("stratum", "strata")
            self.gdim = self.dimp
            self.AP, self.APp = self.P, self.Pp
        self.arr, self.sk, self.lk = (("areas", "cntry", "area_name") if self.dz == "areas" else ("sd", "sd", "label"))

    def T(self, en, sv_key, **kw):
        """An English sentence or the Swedish phrase of hub/sv.py."""
        return svmod.phrase(sv_key, **kw) if self.lang == "sv" else en

    def groups(self, p):
        rows = self.ARR[self.arr][p]
        if self.dz == "strata":
            rows = [r for r in rows if r["n"] >= self.small]
        return sorted(rows, key=lambda r: r["p"])

    def glabel(self, r):
        return self.area_name(r["area_name"]) if self.dz == "areas" else self.labels[r["sd"]]

    def xmax_common(self):
        hi = max(r["p_hi"] for o in self.outcomes for r in self.groups(o["alias"]))
        return math.ceil(hi * 10) / 10

    def panel_svg(self, p, xmax, W):
        rows = self.groups(p)
        FA, FH = 2.04 if self.dz == "areas" else 2.3, 2.48
        cap_ = 0.5 * W
        LW = min(max(23.0 if W >= 80 else 19.0, max(measure(self.glabel(r), FA) for r in rows) + 0.6), cap_)
        sc = Scale(0.0, xmax, LW + 1.2, W - 2.0)
        head = wrap(self.t_head_one(), FH, True, W - 0.5)
        bm = (p + ".bm.value") in self.S
        off = 3.2 if bm else 0.0
        ROW = max(1.76 if self.dz == "areas" else 2.2, ROW_LH * FA)                  # S23 (v1.6.0)
        Y0 = 8.2 + off + (len(head) - 1) * LH * FH
        y_end = Y0 + ROW * len(rows) + 0.6
        H = y_end + 8.4
        o = [f'<svg class="fig" xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{f3(H)}mm" '
             f'viewBox="0 0 {W} {f3(H)}" {sc.attrs()} data-panel="{p}">']
        for t in range(0, int(round(xmax * 100)) + 1, 10):
            x = sc(t / 100)
            o.append(f'<line x1="{f3(x)}" x2="{f3(x)}" y1="{Y0 - 0.6}" y2="{f3(y_end)}" stroke="{GRID}" stroke-width="0.2"/>')
            o.append(f'<line x1="{f3(x)}" x2="{f3(x)}" y1="{f3(y_end + 0.4)}" y2="{f3(y_end + 1.3)}" stroke="{INK}" '
                     f'stroke-width="0.2"/>')
            o.append(text(x, y_end + 3.0, str(t), 2.53, "middle", MUTED, cls="tick"))
        o.append(f'<line x1="{f3(sc(0))}" x2="{f3(sc(xmax))}" y1="{f3(y_end + 0.4)}" y2="{f3(y_end + 0.4)}" '
                 f'stroke="{INK}" stroke-width="0.25"/>')
        o.append(text((sc(0) + sc(xmax)) / 2, y_end + 6.6, esc(self.t_axis(self.cw(p))), 2.64, "middle", INK))

        def top_label(val, y, s_, fill):
            x, w = sc(val / 100), measure(s_, 2.53, True)
            if x + w / 2 > W - 0.3:
                return text(W - 0.3, y, s_, 2.53, "end", fill, 600, halo=True)
            if x - w / 2 < 0.3:
                return text(0.3, y, s_, 2.53, "start", fill, 600, halo=True)
            return text(x, y, s_, 2.53, "middle", fill, 600, halo=True)
        prev = self.v(p + ".prevalence")
        o.append(vline(sc, p + ".prevalence", prev, 3.6 + off, y_end, INK, 0.25, dash="0.9 0.7", unit=100.0))
        o.append(top_label(prev, 2.0, self.pct(p + ".prevalence"), INK))
        if bm:
            b = self.v(p + ".bm.value")
            o.append(vline(sc, p + ".bm.value", b, 3.6 + off, y_end, BM_C, 0.35, unit=100.0))
            o.append(top_label(b, 2.0 + off, self.t_bm(self.pct(p + '.bm.value')), BM_C))
        o.append(text_lines(0, 6.2 + off + (len(head) - 1) * LH * FH / 2, [esc(x) for x in head], FH, "start", MUTED,
                            600, halo=True))                                 # S23: a second line goes down, not up
        for i, r in enumerate(rows):
            y = Y0 + (i + 0.5) * ROW
            sel = {self.sk: r[self.sk]}
            if self.dz == "areas":
                name = self._log(akey("areas", p, sel, "area_name"), self.glabel(r))
            else:
                name = self._log("sd.labels", self.glabel(r))
            o.append(text(LW, y, esc(name), FA, "end", INK))
            o.append(seg(sc, akey(self.arr, p, sel, "p_lo"), r["p_lo"], akey(self.arr, p, sel, "p_hi"), r["p_hi"], y,
                         OTHER_C, 0.3, 0.4))
            o.append(dot(sc, akey(self.arr, p, sel, "p"), r["p"], y, 0.62, OTHER_C))
        o.append("</svg>")
        return "".join(o)

    def t_head_one(self):
        if self.dz == "areas":
            return self.T(f"{self.Ap[0].upper()}{self.Ap[1:]}, ordered by share", "one_head_areas", Gp_cap=svmod.cap(self.Gp))
        return self.T(f"Strata of {self.dimp}, ordered by share", "one_head_strata", dimp=self.dimp)

    def t_gauge_area(self, x):
        return ""

    def gauges_svg(self):
        """The band scale of Sheet.gauges_svg() with coAUC* and coAUC of the groups, and no area alone."""
        W = 184.0
        labs = {oc["alias"]: wrap(self.lab(oc), 2.75, True, 60.0) for oc in self.outcomes}
        LW = max(22.0, max(measure(x, 2.75, True) for v in labs.values() for x in v) + 0.6)
        right = 0.0
        for oc in self.outcomes:
            for m_ in ("AUC_s", "AUC"):
                right = max(right, measure(K.num(self.v(oc["alias"] + "." + m_), 1, lang=self.lang) + K.pct_sign(self.lang),
                                           2.86, True)
                            + measure(" " + self.band_name(str(self.v(oc["alias"] + ".band." + m_))), 2.86))
        X0, X1 = LW + 2.0, min(134.0, W - 0.5 - 3.0 - right)
        sc = Scale(50.0, 100.0, X0, X1)
        gce, da = self.t_gauge_heads()
        o, dy = band_labels(sc, self.band_name, 1.6)                                          # S23
        y = 3.6 + dy
        for meas, head, short in (("AUC_s", gce, "coAUC*"), ("AUC", da, "coAUC")):
            o.append(text(0, y + 1.6, f'<tspan font-weight="700">{head}</tspan><tspan fill="{MUTED}">, {short}</tspan>',
                          2.6, "start", INK))
            y += 4.0
            for oc in self.outcomes:
                p = oc["alias"]
                yc = y + 2.0
                for (a_, b_, _), fill in zip(BANDS, BAND_FILL):
                    o.append(f'<rect x="{f3(sc(a_) + 0.15)}" y="{f3(y)}" width="{f3(sc(b_) - sc(a_) - 0.3)}" height="4.0" fill="{fill}"/>')
                val = self.v(p + "." + meas)
                o.append(text_lines(LW, yc, [esc(x) for x in labs[p]], 2.75, "end", INK, 600))
                o.append(f'<line x1="{f3(sc(val))}" x2="{f3(sc(val))}" y1="{f3(yc - 2.5)}" y2="{f3(yc + 2.5)}" stroke="#ffffff" stroke-width="1.3"/>')
                o.append(vline(sc, p + "." + meas, val, yc - 2.5, yc + 2.5, INK, 0.7))
                o.append(dot(sc, p + "." + meas, val, yc, 1.05, INK, "#ffffff", 0.35))
                band = self.band(p + ".band." + meas)
                o.append(f'<text x="{X1 + 3.0}" y="{f3(yc)}" font-size="2.86" fill="{INK}" dominant-baseline="middle">'
                         f'<tspan font-weight="700">{self.pct(p + "." + meas)}</tspan> {esc(band)}</text>')
                y += max(5.0, len(labs[p]) * LH * 2.75 + 0.6)
            y += 0.6
        for lim in sorted({a_ for a_, _, _ in BANDS} | {b_ for _, b_, _ in BANDS}):
            x = sc(lim)
            o.append(f'<line x1="{f3(x)}" x2="{f3(x)}" y1="{f3(y - 0.6)}" y2="{f3(y + 0.3)}" stroke="{MUTED}" stroke-width="0.2"/>')
            o.append(text(x, y + 1.9, str(lim), 2.37, "middle", MUTED, cls="blim"))
        H = y + 3.4
        return (f'<svg class="gauge" xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{f3(H)}mm" '
                f'viewBox="0 0 {W} {f3(H)}" {sc.attrs()}>' + "".join(o) + "</svg>")

    def legend(self):
        sw = lambda inner: f'<svg class="sw" viewBox="0 0 6 4" width="6mm" height="4mm">{inner}</svg>'
        L = self.legend_texts()
        # the colour of the dots and intervals of the panel (OTHER_C), review of STOP B of v1.5.0, F3
        items = [(sw(f'<line x1="0.6" x2="5.4" y1="2" y2="2" stroke="{OTHER_C}" stroke-width="0.3" stroke-opacity="0.4"/>'
                     f'<circle cx="3" cy="2" r="0.9" fill="{OTHER_C}"/>'), L["share"]),
                 (sw(f'<line x1="3" x2="3" y1="0.2" y2="3.8" stroke="{INK}" stroke-width="0.3" stroke-dasharray="0.9 0.7"/>'),
                  L["overall"])]
        if any(o["alias"] + ".bm.value" in self.S for o in self.outcomes):
            items.append((sw(f'<line x1="3" x2="3" y1="0.2" y2="3.8" stroke="{BM_C}" stroke-width="0.45"/>'), L["bm"]))
        return "<div class='legend'>" + "".join(f"<span class='li'>{s}<span>{esc(t)}</span></span>" for s, t in items) + "</div>"

    def Gw(self, key):
        return self.pl(key, self.G, self.Gp)

    def strata_note(self, p, notes):
        if int(self.v(p + ".build.empty_strata")) == 0:
            return ""
        k_ = p + ".build.empty_strata"
        if self.lang == "sv":
            return notes.mark(p + "empty", self.ph(self.pl(k_, "strata_note_one", "strata_note"), lab=self.lab(self.o(p)),
                                                   n=self.cnt(k_), Sw=self.Gw(k_), Up=self.U["plural"], Pp=self.Pp))
        return notes.mark(p + "empty", f"{self.o(p)['label']} has {self.cnt(k_)} {self.Gw(k_)} without reported "
                                       f"{self.U['plural']}, since {self.pl(k_, 'its', 'their')} cells were masked or zero "
                                       f"in every {self.P}. {self.pl(k_, 'It is', 'They are')} left out.")

    def panel_head(self, p, lab, notes):
        K_ = self.cnt(p + ".K_all") + self.strata_note(p, notes)
        if self.lang == "sv":
            k_ = self.ph("panel_k", N=self.cnt(p + ".N"), Uw=self.pl(p + ".N", self.U["singular"], self.U["plural"]),
                         x=self.pct(p + ".prevalence"), cw=self.cw(p), K=K_, Sw=self.Gw(p + ".K_all"))
        else:
            k_ = (f"{self.cnt(p + '.N')} {self.pl(p + '.N', self.U['singular'], self.U['plural'])} · "
                  f"{self.pct(p + '.prevalence')} {self.cw(p)} · {K_} {self.Gw(p + '.K_all')}")
        return f"<div class='ph'><span class='ph-t'>{esc(lab)}</span><span class='ph-k'>{k_}</span></div>"

    def title(self):
        if self.spec["report"].get("title"):
            return self.spectext("report.sv.title" if self.lang == "sv" else "report.title")
        labs = [self.lab(o) for o in self.outcomes]
        gd = self.A if self.dz == "areas" else self.dimp
        return self.T(f"{andlist(labs)} by {gd}", "one_title", labels=svmod.andlist(labs), gdim=gd)

    def page1(self):
        notes = Notes()
        al0 = self.outcomes[0]["alias"]
        rk = "report.sv.case_definition" if self.lang == "sv" else "report.case_definition"
        cdef = self.spectext(rk) if self.spec["report"].get("case_definition") else ""
        single = len(self.spec["period"]["periods"]) == 1
        if single:
            when = self.period("periods.analysis_first")
        elif self.lang == "sv":
            when = self.ph("when", first=self.period("periods.analysis_first"), last=self.period("periods.analysis_last"))
        else:
            when = f"{self.period('periods.analysis_first')} to {self.period('periods.analysis_last')}"
        n, Gw = self.cnt(al0 + ".K_all"), self.Gw(al0 + ".K_all")
        Up = self.U["plural"]
        if self.lang == "sv":
            sub = self.ph("one_sub_" + self.dz, Up_cap=svmod.cap(Up), n=n, Gw=Gw, when=when, cdef=esc(cdef), dimp=self.dimp)
            if self.spec.get("status") == "preliminary":
                sub = svmod.PHRASES["prelim"] + " " + sub
            h2 = self.ph("one_kpi_h", gdim=self.gdim, cases_q=self.cases_q)
            note = self.ph("one_note", G=self.G, gdim=self.gdim, level=self.level, Up=Up, cases_q=self.cases_q)
            fig_h = self.ph("fig_h", cases_q=self.cases_q)
            small = self.ph("one_cap_small", small=K.n0(self.small, "sv"), Up=Up) if self.dz == "strata" else ""
            cap_ = self.ph("one_cap", cases=self.cases, Gp=self.Gp, small=small)
        else:
            sub = (("Preliminary analysis. " if self.spec.get("status") == "preliminary" else "")
                   + f"{Up[0].upper()}{Up[1:]} in " + (f"the {n} {Gw}" if self.dz == "areas" else
                                                     f"{n} {Gw}, the combinations of {self.dimp}")
                   + f", {when}. {esc(cdef)}")
            h2 = f"How much do {self.gdim} matter for {self.cases}?"
            note = (f"coAUC* gives every {self.G} the same size and shows how strongly {self.gdim} structure {self.level}. "
                    f"coAUC counts {Up} and shows how well {self.gdim} identify the {self.cases}. Both run from 50% (no "
                    f"separation) to 100% (complete separation).")
            fig_h = f"Where are {self.cases} common?"
            cap_ = (f"Share of {self.cases}: the {self.Gp} ordered by their share, with its 95% interval"
                    + (f" (strata with at least {self.small} {Up})" if self.dz == "strata" else "") + ", and the overall share.")
        kpi = f"<section class='kpi'><h2>{esc(h2)}</h2>{self.gauges_svg()}<p class='note'>{esc(note)}</p></section>"
        xmax = self.xmax_common()
        W = {1: 184.0, 2: 89.0, 3: 57.3}[len(self.outcomes)]
        panels = "".join(f"<div class='pn' style='width:{W}mm'>{self.panel_head(o['alias'], self.lab(o), notes)}"
                         f"{self.panel_svg(o['alias'], xmax, W)}</div>" for o in self.outcomes)
        return (f"<section class='page p1'><h1>{esc(self.title())}</h1>"
                f"<p class='sub'>{sub}</p>{kpi}<section class='fig'><h2>{esc(fig_h)}</h2>"
                f"<div class='pns'>{panels}</div>{self.legend()}<p class='cap'>{esc(cap_)}</p>{notes.html()}</section></section>")

    # ---- the answers
    def q1(self, p):
        d = p + ".d."
        if self.dz == "areas":
            nm1 = esc(self._log(d + "crude_min_area", self.area_name(str(self.v(d + "crude_min_area")))))
            nm2 = esc(self._log(d + "crude_max_area", self.area_name(str(self.v(d + "crude_max_area")))))
            t = self.T(f"The overall share of {self.cw(p)} was {self.pct(p + '.prevalence')}. By {self.A} the share ranged "
                       f"from {self.pct(d + 'crude_min')} in {nm1} to {self.pct(d + 'crude_max')} in {nm2}.",
                       "one_q1_areas", cw=self.cw(p), x=self.pct(p + ".prevalence"), Gp=self.Gp, y=self.pct(d + "crude_min"),
                       name1=nm1, z=self.pct(d + "crude_max"), name2=nm2)
        else:
            s1, s2 = self.stratum(d + "sd_pooled_min_sd", "(", ")"), self.stratum(d + "sd_pooled_max_sd", "(", ").")
            t = self.T(f"The overall share of {self.cw(p)} was {self.pct(p + '.prevalence')}. By {self.dimp} the share "
                       f"ranged from {self.pct(d + 'sd_pooled_min')} {s1} to {self.pct(d + 'sd_pooled_max')} {s2}",
                       "one_q1_strata", cw=self.cw(p), x=self.pct(p + ".prevalence"), dimp=self.dimp,
                       s1x=self.pct(d + "sd_pooled_min"), s1=s1, s2x=self.pct(d + "sd_pooled_max"), s2=s2)
        return t + self.q1_benchmark(p)

    def q1_benchmark(self, p):
        if p + ".bm.value" not in self.S:
            return ""
        met = self.v(p + ".bm.met")
        N_, Gw = self.cnt(p + ".K_all"), self.Gw(p + ".K_all")
        zero = self.v(p + ".bm.strata_met") == 0                                          # v1.6.0, 2.1 (D5)
        if self.lang == "sv":
            return self.ph(("q1_bm_met" if met else "q1_bm_not") + ("_none" if zero else ""), x=self.pct(p + ".bm.value"),
                           n="" if zero else self.cnt(p + ".bm.strata_met"), N=N_, Aw=Gw)
        return bm_sentence(self.pct(p + ".bm.value"), met, self.v(p + ".bm.strata_met"),
                           "" if zero else self.cnt(p + ".bm.strata_met"), N_, Gw)

    def q2(self, p):
        return self.T(NOT_APPLICABLE, "one_na")

    q4 = q2

    def q3(self, p):
        bs = self.band(p + ".band.AUC_s")
        return self.T(f"Contextual structuring was {bs}: coAUC* {self.pct(p + '.AUC_s')}. The {self.Gp} held "
                      f"{self.pct(p + '.VPC_ASD_c')} of the variance between {self.U['plural']} (VPC*).",
                      "one_q3", bs=bs, x=self.pct(p + ".AUC_s"), Gp_cap=svmod.cap(self.Gp), z=self.pct(p + ".VPC_ASD_c"),
                      Up=self.U["plural"])

    def q5(self, p):
        bs = self.band(p + ".band.AUC")
        return self.T(f"Discriminatory accuracy was {bs} (coAUC {self.pct(p + '.AUC')}).", "one_q5", bs=bs,
                      x=self.pct(p + ".AUC"))

    def q6(self, p):
        cw, Gp = self.cw(p), self.Gp
        x, y, z = self.pct(p + ".d.flag_share_individuals"), self.pct(p + ".sens"), self.pct(p + ".d.FN_share")
        return self.T(f"High-risk {Gp}, at or above the overall share, held {x} of {self.U['plural']} and {y} of {cw}. The "
                      f"other {z} of {cw} were in {Gp} below the overall share.", "one_q6", Gp_cap=svmod.cap(Gp), Gp=Gp,
                      x=x, Up=self.U["plural"], y=y, cw=cw, z=z)

    def questions(self):
        c = self.cases if self.lang == "en" else self.cases_q
        kw = dict(cases=self.cases, cases_q=getattr(self, "cases_q", self.cases), gdim=self.gdim, Up=self.U["plural"],
                  Gp=self.Gp, dimp=self.dimp, A=self.A, Ap=self.Ap)
        M = (lambda k_, en: self.ph(k_, **kw)) if self.lang == "sv" else (lambda k_, en: en)
        return [("Q1", M("Q1", f"How common are {c}, and where?"), self.q1, M("M1", f"Crude share of {c}")),
                ("Q2", M("one_Q2", "Is the pattern of the strata the same in every area?"), self.q2, ""),
                ("Q3", M("one_Q3", f"How much of the heterogeneity between {self.U['plural']} is structured by {self.gdim}?"),
                 self.q3, M("M3", "General contextual effect: coAUC*, VPC*")),
                ("Q4", M("Q4", "Where do the differences between strata lie?"), self.q4, ""),
                ("Q5", M("one_Q5", f"How well are {c} classified by {self.gdim}?"), self.q5,
                 M("M5", "Discriminatory accuracy: coAUC")),
                ("Q6", M("one_Q6", f"What would be reached, and what would be left out, by a strategy directed at the "
                                   f"high-risk {self.Gp}?"), self.q6,
                 M("M6", "Classification at the overall share: sensitivity, false negatives"))]


class SheetOne(OneGrouping, Sheet):
    def __init__(self, R, spec, outcomes):
        Sheet.__init__(self, R, spec, outcomes)
        self.setup_one()

    def page2(self):
        h = Sheet.page2(self)
        old = (f"Method: Simple-Means MAIHDA, smaihda v{self.R.res['meta']['engine']['version']}. coAUC* gives every "
               f"stratum the same size")
        new = (f"Method: Simple-Means MAIHDA, smaihda v{self.R.res['meta']['engine']['version']}. The analysis has a single "
               f"grouping, the {self.Gp}. coAUC* gives every {self.G} the same size")
        return h.replace(esc(old), esc(new), 1)


class SheetOneSV(OneGrouping, SheetSV):
    def __init__(self, R, spec, outcomes):
        SheetSV.__init__(self, R, spec, outcomes)
        self.setup_one()

    def page2(self):
        h = SheetSV.page2(self)
        ver = self.R.res["meta"]["engine"]["version"]
        old = self.ph("method", ver=ver, Up=self.U["plural"], cases=self.cases)
        new = self.ph("one_method", ver=ver, Up=self.U["plural"], cases=self.cases, Gp=self.Gp, G=self.G)
        return h.replace(esc(old), esc(new), 1)


def sheet_class(lang, spec=None):
    """S17: the sheet of a language; S21: of the design of the spec."""
    if spec is not None and specmod.one_grouping(spec):
        return SheetOneSV if lang == "sv" else SheetOne
    return SheetSV if lang == "sv" else Sheet


class Notes:
    """Footnotes of one page, lettered in order of first use."""

    def __init__(self):
        self.order = []
        self.text = {}

    def mark(self, name, text):
        if name not in self.order:
            self.order.append(name)
            self.text[name] = text
        return f"<sup>{'abcdefgh'[self.order.index(name)]}</sup>"

    def html(self):
        return "".join(f"<p class='fn'><sup>{'abcdefgh'[i]}</sup> {html.escape(self.text[n])}</p>"
                       for i, n in enumerate(self.order))


CSS = """
@page { size: A4; margin: 12mm 13mm; }
:root { --ink: #16181d; --muted: #555a63; --rule: #d9dbe0; --accent: #2b5d9b; }
* { box-sizing: border-box; }
html, body { background: #fff; }
body { font-family: "Carlito", "Liberation Sans", sans-serif; color: var(--ink); margin: 0;
       font-size: 9.2pt; line-height: 1.32; }
svg text { font-family: "Carlito", "Liberation Sans", sans-serif; font-variant-numeric: tabular-nums; }
.page { width: 184mm; }
.p2 { break-before: page; }
h1 { font-size: 15.5pt; line-height: 1.2; margin: 0 0 3pt 0; font-weight: 700; letter-spacing: -0.1pt; }
h2 { font-size: 10.5pt; margin: 0 0 3pt 0; padding-top: 3pt; border-top: 2pt solid var(--accent); }
.sub { color: var(--muted); margin: 0 0 6pt 0; max-width: 170mm; }
.kpi .note { color: var(--muted); font-size: 7.8pt; margin: 2pt 0 6pt 0; }
svg { display: block; }
.pns { display: flex; gap: 6mm; }
.ph { display: flex; flex-direction: column; margin-bottom: 1pt; }
.ph-t { font-weight: 700; font-size: 10pt; }
.ph-k { color: var(--muted); font-size: 8.2pt; }
.legend { display: flex; flex-wrap: wrap; gap: 1pt 10pt; margin: 3pt 0 2pt 0; font-size: 7.8pt; color: var(--ink); }
.li { display: inline-flex; align-items: center; gap: 1pt; }
.sw { display: inline-block; }
.cap { color: var(--muted); font-size: 7.8pt; margin: 0 0 2pt 0; }
.fn { color: var(--muted); font-size: 7.8pt; margin: 0 0 2pt 0; }
.rh { font-size: 8.4pt; color: var(--muted); border-bottom: 0.5pt solid var(--rule); padding-bottom: 3pt; margin-bottom: 7pt; }
table { border-collapse: collapse; width: 100%; table-layout: fixed; }
th { text-align: left; font-weight: 600; color: var(--muted); font-size: 8.6pt; padding: 0 5pt 3pt 0;
     border-bottom: 1pt solid var(--ink); }
td { vertical-align: top; padding: 6pt 6pt 7pt 0; border-bottom: 0.5pt solid var(--rule); font-size: 9.8pt; }
td.q { padding-right: 7pt; }
.qn { display: block; font-weight: 700; color: var(--accent); font-size: 8.8pt; }
.qt { font-weight: 600; }
td.mm { color: var(--muted); font-size: 8.4pt; }
footer { margin-top: 9pt; color: var(--muted); font-size: 8pt; line-height: 1.36; }
footer p { margin: 0 0 3pt 0; }
footer p.prov { font-size: 7.2pt; }
sup { font-size: 0.72em; line-height: 0; }
.nb { white-space: nowrap; }
"""


def render_pdf(html_path, pdf_path):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page()
        pg.goto("file://" + os.path.abspath(html_path))
        pg.pdf(path=pdf_path, format="A4", print_background=True,
               margin=dict(top="12mm", bottom="12mm", left="13mm", right="13mm"))
        b.close()


def stems(spec):
    """S17: the sheets of a spec, as (language, stem of the file names): the English sheet as <ID>_report_sheet; with
    report_language sv the Swedish sheet as <ID>_report_sheet and the English one beside it as <ID>_report_sheet_en
    (Johan, STOP A of 2026-11-23: co-authors who do not read Swedish can follow the analysis)."""
    pid = spec["id"]
    if spec.get("report_language") == "sv":
        return [("sv", f"{pid}_report_sheet"), ("en", f"{pid}_report_sheet_en")]
    return [("en", f"{pid}_report_sheet")]


def run(spec_path, outdir, pdf=True):
    spec = specmod.load(spec_path)
    specmod.check_lock(spec_path, outdir if os.path.exists(specmod.lock_path(spec_path, outdir)) else None)
    pid = spec["id"]
    R = K.load(os.path.join(outdir, f"{pid}_results_locked.json"))
    outs = spec["outcomes"]
    groups = [outs[i:i + 3] for i in range(0, len(outs), 3)]
    files, sheets = {}, []
    for lang, stem in stems(spec):
        used, htmls = {}, []
        for gi, grp in enumerate(groups):
            suffix = "" if len(groups) == 1 else f"-{gi + 1}"
            sh = sheet_class(lang, spec)(R, spec, grp)
            hp = os.path.join(outdir, f"{stem}{suffix}.html")
            with open(hp, "w", encoding="utf-8") as f:
                f.write(sh.document())
            files[f"html{'' if lang == stems(spec)[0][0] else '_' + lang}{suffix}"] = hp
            htmls.append(hp)
            for k, v in sh.USED.items():
                used.setdefault(k, set()).update(v)
            if pdf:
                pp = hp[:-5] + ".pdf"
                render_pdf(hp, pp)
                files[f"pdf{'' if lang == stems(spec)[0][0] else '_' + lang}{suffix}"] = pp
                subprocess.run(["pdftoppm", "-png", "-r", "110", pp, pp[:-4] + "_p"], check=True)
        kp = os.path.join(outdir, f"{stem}_keys.csv")
        with open(kp, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["key", "written_as", "unit", "source"])
            for k in sorted(used):
                sc_ = R.S.get(k, {})
                w.writerow([k, " | ".join(sorted(used[k])), sc_.get("unit", "meta" if k.startswith("meta.") else "text"),
                            sc_.get("source", "results meta" if k.startswith("meta.") else "results arrays")])
        files["keys" if lang == stems(spec)[0][0] else f"keys_{lang}"] = kp
        sheets.append((lang, htmls, kp))
    files["sheets"] = sheets
    return spec, files


def main(argv=None):
    ap = argparse.ArgumentParser(description="The report sheet, two pages")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-pdf", action="store_true")
    a = ap.parse_args(argv)
    try:
        _, files = run(a.spec, a.out, pdf=not a.no_pdf)
    except specmod.SpecError as e:
        print(f"STOP: {e}", file=sys.stderr)
        return 1
    for k, v in files.items():
        print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
