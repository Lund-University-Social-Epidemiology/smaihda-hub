"""
hub/tables.py: the tables of the full report, in the layout of Tables 1 to 6 of the ESS preprint (version 2), and
the supplementary tables: Table A (individuals by area and period, S1 File SI-A), Table B (the national series by
period, new, from the data report), Table SI-3 (sensitivity
analyses) and, at level publication, Table SI-5 (intervals) and Table S1 (comparison with random-effects MAIHDA,
S4 Text).

Every number of a table is a key {key|spec} of the locked results file. hub/report_full.py renders the keys and
records them in <ID>_keys.csv, so that hub/check_report.py checks the tables with the rest of the text. The
formulas of Tables 2 to 4 and the limits of the bands of Table 5 are constants of the method, not results. They are
written as <span class="formula">...</span>, and hub/check_report.py accepts such a span only if its text is one
that this module generates for the spec (formula_strings()). Labels that hold digits (an age band) are written
through spec keys ({spec.<path>|t}). Nothing here computes a result: the module chooses which stored value goes in
which cell, and orders rows by stored values where the ESS tables do.

Starts from tables/make_tables_VT.py (VT package v1.9.1).

Adaptations (each change from the VT program):
  T1. The layout of the ESS preprint, version 2, in place of the ESS v1.23 layout that VT followed: Table 2 gives
      the terms of the specific contextual effects with formula and number of values (VT: the four levels of the
      analysis), Table 3 is Example 2 (the stratum with the lowest shared component in the example areas), Table
      4 gives the formulas of the general contextual effect (VT: the components of the variance, whose values
      are in the text of the full report), and Table 6 orders the rows by question (Q1 to Q6).
  T2. Every number is a key of the locked file, not a string formatted by lib/vtfmt.py. Formulas and band limits
      are formula spans (see above).
  T3. Every word of the VT design comes from the spec: the unit, the area label and plural, the outcomes, the
      dimensions and their categories, the case words, the colour group, the source and its licence. The ESS terms
      are used throughout: area ARD*, shared stratum ARD component, stratum ARD modification component, coAUC,
      coAUC* and coAUC*EAR.
  T4. Table 1 and Table A have one panel per outcome, Table 6 one column per outcome; Table 3 is given for each
      outcome. A dimension with two categories shows its second category only (VT: women; ESS: women, income
      difficulty), a dimension with more shows them all.
  T5. Removed: the patient-chosen column and its sensitivity version, the league table (SI-8), the notes in square
      brackets addressed to the VT authors, the Swedish alphabetical order (the areas follow the order of the
      spec).
  T6. Table A writes the masked cells of an area-period as "n (k)" in place of "n Xk", so that k is a number of its
      own; the row for all areas takes the national series by period of the locked file (VT: summed in the
      table program).
  T7. Table SI-5 and Table S1 only at level publication.
  T8. The note of the example table (Table 3a) when no expected share is negative states that, in place of "This
      happens in 0 of the ... strata, which carry 0.0% ..." (Johan, 2026-11-21, step 4 STOP).
  T9. Table 6 counts the modification components of Question 2 against K_std, the strata with at least settings.minn
      individuals, which alone have one (hub/derived.py D10); the note defines K by that rule where an outcome has a
      stratum below minn, and as the occupied strata otherwise, where the two are equal (P7, Johan, 2026-11-21).
  T10. With one period (a cross-section), the note of Table A leaves out the sentences on pooling ("The <periods> are
      pooled, ..." and "The pooled design treats ..."), as the full report does (F10).
  T11. The label of an outcome is written as the spec gives it, never lower-cased (Johan's review of 65c3feb,
      2026-11-22: "Private GP choice" became "private gp choice"): it stands in parentheses (Table 1, the note of
      Table 6), after a colon (the note of Table 2) or as a sentence of its own after the title (Tables 6, A and S1).
      The plural of the period word is that of the spec (period.plural, V7 of hub/spec.py). The note of Table 1 lists
      three or more dimensions with commas ("by sex, age group and education", not "by sex and age group and
      education").
  T12. The combinations of the area and the period are named by hub/spec.py combination() (V8): "region-months" where
      the words are single words, "combinations of European country and census" where a word has more than one word,
      "area-sociodemographic (A-SD) strata" where the area label has more than one word (Johan's review of f447220).
  T13. v1.0.1, request 1 (Johan, STOP A of 2026-11-23): with one period, the note of Table A leaves out the sentence on
      the area-periods not reported ("-- = the area reported no figures for the table (0 area-tables)", golden Malmö),
      and the masked cells are counted in strata and areas (rule a and b of hub/spec.py V9), in the note of Table A and
      in that of Table SI-3 ("the masked strata left out", where "the masked stratum-periods" before).
  T14. v1.0.1, request 2: every count before a fixed plural takes the singular after a count of one (pl()): the note
      of Table A ("1 stratum-month in 1 region-month, 1 individual"), the titles and notes that count areas, strata,
      components and replicates.
  T16. v1.2.0, item 4: the note of Table B says that the published national margin also counts the units outside the
      stratum grid of the outcomes that declare them (outcomes[].outside_grid).
  T15. v1.2.0, item 5: period_text(), in the captions of Tables 1 and 6, names the periods of the analysis
      (periods.analysis_first and periods.analysis_last), not those of the source file.
  T17. v1.3.0, D2 and A1 (task of 2026-11-24, review of STOP A): at level standard the note of Table 6 names the figure
      that the report holds (Figure 3a) and the intervals as those of the ESS preprint, since Figures 3b and 3c and
      Table SI-5 are written at level publication only.
  T18. v1.3.0, B5 (answer 5 of STOP A): with one period, H5 and H6 leave out the same areas; Table SI-3 shows the row
      of H5, named as the same as H6, and leaves out that of H6. The locked results keep both rows.
  T19. v1.3.0, Q2 and Q4: Table A has two panels, the individuals and the share of cases by area and period (tableA.<o>
      share and total_share, the analysed share), and marks an area-period left out on the user's decision ("left out"),
      named in its note.
  T20. v1.4.0, the known defect B3 of v1.2.0 and v1.3.0: where the hub built the totals (build.margins strata or
      records), Table B heads the national series "total", not "published", and its note says that the hub built it;
      the note of Table A says "the margins of the <area>", not "the published margins".
  T21. v1.4.0, Q1: the note of Table B gives the count of area-periods flagged by the rule on the share of cases, for
      each outcome.
  T22. v1.5.0 (task item c; D5 of the plan): BuilderOne writes the tables of a design with one grouping (builder()):
      Table 1 by area in design areas and for the analytical sample in design strata, Table 4 with the VPC* and coAUC* of
      the groups, Table 6 with Questions 2 and 4 not applicable, Table A in design areas only (a masked area-period marked
      "masked"), Table B without the anomaly rules in design strata, Table SI-3 with the measures of D4, Table SI-5
      without the cluster bootstrap in design strata, and Table S1 for the groups. Tables 2 and 3 are not written. The
      rows, the section rows and the note of Table S1 name the groups, not the A-SD strata (found at level publication
      before the release).
Unchanged: the rows and notes of the tables as far as the ESS preprint keeps them, the decimals (shares and
differences to 1, VPC* and coAUC to 2 with their intervals, CCI, G and CMI to 1), and md(), the Markdown of a table.

Run: python -m hub.tables --spec <spec.yaml> --out <folder>   (writes <ID>_tables.md with the keys unrendered)
"""
import argparse
import os
import re
import sys

from hub import keys as K, spec as specmod

FORMULA = re.compile(r'<span class="formula">(.*?)</span>', re.S)
# The readings of hub/derived.py in the words of the ESS preprint and the term rules of hub/check_report.py (a text
# chosen by the stored reading; the floor reading is written as stored).
READING = {"Almost no modification": "Almost no modification component", "Widens the common difference": "Widens the difference",
           "Narrows the common difference": "Narrows the difference"}
MINUS = "−"


def k(key, spec):
    return "{" + key + "|" + spec + "}"


def cap(s):
    return s[:1].upper() + s[1:]


class Builder:
    """The tables of one analysis, as templates with keys. R is the locked file (keys.Results with the spec)."""

    def __init__(self, R, spec):
        self.R, self.spec = R, spec
        self.formulas = set()
        self.A, self.Ap = spec["area"]["label"], spec["area"]["plural"]
        self.U = spec["units"]["plural"]
        self.U1 = spec["units"]["singular"]
        self.outs = spec["outcomes"]
        self.dims = spec["sociodemographic"]
        self.level = spec.get("level", "standard")
        self.tables = []

    # ---- helpers -------------------------------------------------------------------------------------------------
    def pl(self, key, singular, plural):
        """T14: the singular after a count of one, else the plural."""
        return singular if self.R.S[key]["value"] == 1 else plural

    def f(self, text):
        """A formula or a constant of the method (T2)."""
        self.formulas.add(text)
        return f'<span class="formula">{text}</span>'

    def cat_key(self, i, j):
        c = self.dims[i]["categories"][j]
        return k(f"spec.sociodemographic.{i}.categories.{j}.{'display' if 'display' in c else 'label'}", "t")

    def shown_categories(self):
        """(dimension index, category index) of the columns of Table 1 (T4)."""
        out = []
        for i, d in enumerate(self.dims):
            js = [1] if len(d["categories"]) == 2 else range(len(d["categories"]))
            out += [(i, j) for j in js]
        return out

    @staticmethod
    def andlist(xs):
        xs = list(xs)
        return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]

    def period_text(self):
        """T15 (v1.2.0, item 5): the periods of the analysis, not those of the source file."""
        if len(self.spec["period"]["periods"]) == 1:                 # a single period is named once
            return k("periods.analysis_first", "period")
        return f"{k('periods.analysis_first', 'period')} to {k('periods.analysis_last', 'period')}"

    def source_sentence(self):
        lic = self.spec["source"]["licence"]                       # v1.6.0, 2.3 (D6) and the full stop of 1.3 (C35)
        return (f"Source: {k('spec.source.dataset', 't')}, {specmod.source_verb(self.spec)} "
                f"{k('build.extract_date', 'date')}, licence {k('spec.source.licence', 't')}{specmod.full_stop(lic)}")

    def table(self, tid, title, head, body, note, part="main"):
        self.tables.append(dict(id=tid, title=title, head=head, body=body, note=note, part=part))

    def group(self):
        return self.spec["area"].get("group")

    # ---- Table 1 -------------------------------------------------------------------------------------------------
    def table1(self):
        cols = self.shown_categories()
        cw = {o["case_words"]["plural"] for o in self.outs}
        head = [[(cap(self.A), 1), ("N", 1)] + [(self.cat_key(i, j), 1) for i, j in cols] +
                [(cap(cw.pop()) if len(cw) == 1 else "Cases", 1)]]
        body = []
        g = self.group()
        for n_, o in enumerate(self.outs):
            al = o["alias"]
            if len(self.outs) > 1:
                body.append({"section": f"{chr(65 + n_)}. {o['label']}"})
            rows = self.R.A["table1"][al]
            for r in rows:
                sel = f"arrays.table1.{al}[area={r['area']}]"
                if r["area"] == 0:
                    name = f"All {self.Ap}"
                else:
                    name = k(sel + ".area_name", "t")
                    if r["cntry"] and str(r["cntry"]) not in str(r["area_name"]):        # Area 18 (18) is not repeated
                        name += f" ({k(sel + '.cntry', 't')})"
                    if g and r.get("group") == 1:
                        name += "<sup>a</sup>"
                cells = [name, k(sel + ".N", "n")]
                for i, j in cols:
                    cells.append(k(f"{sel}.pct.{self.dims[i]['name']}.{j + 1}", "1"))
                cells.append(k(sel + ".pct_cases", "1"))
                body.append(cells)
        ns = ", ".join(f"{o['label']} N = {k(o['alias'] + '.N', 'n')}" for o in self.outs)                       # T11
        n_a = self.outs[0]['alias'] + '.d.n_areas'                                                            # T14
        title = (f"Table 1. Distribution of the variables used in the {k(n_a, 'n')} {self.pl(n_a, self.A, self.Ap)}, "
                 f"{self.period_text()}. Analytical sample ({ns}).")
        dimtxt = self.andlist(d["label"] for d in self.dims)                                              # T11
        note = (f"N is the number of {self.U}. The other columns are percentages of the {self.U} of the {self.A}, by {dimtxt}, "
                f"and the share of cases, the outcome of the panel")
        cdef = self.spec["report"].get("case_definition")
        note += (". " + k("spec.report.case_definition", "t")) if cdef else "."
        if g:
            note += f" <sup>a</sup> {k('spec.area.group.label', 't')}, the group of {self.Ap} marked in the figures."
        note += " " + self.source_sentence()
        self.table("Table1", title, head, body, note)

    # ---- Table 2 -------------------------------------------------------------------------------------------------
    def table2(self):
        A, Ac, al = self.A, cap(self.A), self.outs[0]["alias"]
        n_a, n_sd = k(al + ".d.n_areas", "n"), k(al + ".d.n_sd", "n")
        kk = " and ".join(k(o["alias"] + ".K_all", "n") for o in self.outs)
        head = [[("SCE term (ARD, probability scale)", 1), ("Formula", 1), ("N", 1)]]
        f = self.f
        body = [
            ["Overall share", f("p = cases / n"), f("1")],
            ["Overall standardised share (EAR), the reference", f("p* = (1/K) Σ p<sub>stratum</sub>"), f("1")],
            [f"{Ac} share", f(f"p<sub>{A}</sub> = cases / n"), n_a],
            [f"{Ac} standardised share (EAR)", f(f"p*<sub>{A}</sub> = (1/S) Σ<sub>SD</sub> p<sub>stratum</sub>"), n_a],
            [f"{Ac} standardised ARD", f(f"{A} ARD* = p*<sub>{A}</sub> {MINUS} p*"), n_a],
            ["Stratum ARD", f(f"Δ<sub>stratum</sub> = p<sub>stratum</sub> {MINUS} p*<sub>{A}</sub>"), kk],
            ["Shared stratum ARD component", f(f"δ<sub>SD</sub> = mean of Δ<sub>stratum</sub> over the {self.Ap}"), n_sd],
            ["Stratum ARD modification component", f(f"γ<sub>stratum</sub> = Δ<sub>stratum</sub> {MINUS} δ<sub>SD</sub> = O {MINUS} E"), kk],
            ["Expected stratum share (E)", f(f"E = p*<sub>{A}</sub> + δ<sub>SD</sub> = p* + {A} ARD* + δ<sub>SD</sub>"), kk],
            ["Observed stratum share (O)", f(f"p<sub>stratum</sub> = cases / n = p* + {A} ARD* + δ<sub>SD</sub> + γ<sub>stratum</sub>"), kk],
        ]
        title = ("Table 2. Specific contextual effects (SCE): crude and standardised shares (p) and absolute risk differences "
                 "(ARD, here differences of shares), with the formula and the number of values (N) of each term.")
        note = (f"K is the number of occupied {specmod.asd_words(self.spec)} (A-SD) strata and S the number of sociodemographic (SD) strata "
                f"of the {A}. An asterisk (*) marks a standardised quantity, computed as if all strata had the same size. For a "
                f"share this is the equivalent average rate (EAR): applied to the strata of the {A}, it gives the {A} EAR, "
                f"p*<sub>{A}</sub>, the share standardised for composition. The crude share of the {A} keeps its strata at their "
                f"observed sizes. p<sub>stratum</sub> is observed and carries no asterisk. Δ<sub>stratum</sub>, δ<sub>SD</sub> and "
                f"γ<sub>stratum</sub> are measured from references with an asterisk.")
        if len(self.outs) > 1:
            note += (" Where a cell of N holds a value for each outcome, the values follow the order of the outcomes: "  # T11
                     + self.andlist(o["label"] for o in self.outs) + ".")
        self.table("Table2", title, head, body, note)

    # ---- Table 3 -------------------------------------------------------------------------------------------------
    def table3(self):
        if "examples" not in self.R.A or not self.R.A["examples"]:
            return
        A, Ac = self.A, cap(self.A)
        f = self.f
        for n_, o in enumerate(self.outs):
            al = o["alias"]
            ex = self.R.A["examples"][al]["table3"]["cells"]
            base = f"arrays.examples.{al}.table3.cells"
            sel = [f"{base}[cntry={c['cntry']}]" for c in ex]
            names = [k(s + ".area_name", "t") for s in sel]
            head = [[("Quantity", 1), ("Formula", 1)] + [(nm, 1) for nm in names]]
            row = lambda lab, form, fld, sp: [lab, form] + [k(f"{s}.{fld}", sp) for s in sel]
            body = [
                row("Reference, p* (%)", f("p* = plain average of the K stratum shares"), "pstar", "1"),
                row(f"{Ac} EAR (%)", f(f"p*<sub>{A}</sub> = plain average of the S stratum shares of the {A}"), "EAR", "1"),
                row(f"{Ac} ARD* (percentage points)", f(f"p*<sub>{A}</sub> {MINUS} p*"), "ARD", "+1"),
                row("Shared stratum ARD component (percentage points)",
                    f(f"δ<sub>SD</sub> = deviation from the {A} EAR, averaged over the {self.Ap}"), "delta", "+1"),
                row("Expected (E) share (%)", f(f"E = p*<sub>{A}</sub> + δ<sub>SD</sub>"), "expected", "1"),
                ["Observed (O) share (%)", f("O = p<sub>stratum</sub>, cases/n")] +
                [f"{k(s + '.p', '1')} ({k(s + '.cases', 'n')}/{k(s + '.n', 'n')})" for s in sel],
                row("Stratum ARD (percentage points)", f(f"Δ<sub>stratum</sub> = p<sub>stratum</sub> {MINUS} p*<sub>{A}</sub>"), "Delta", "+1"),
                row("Stratum ARD modification component (percentage points)",
                    f(f"γ<sub>stratum</sub> = O {MINUS} E = Δ<sub>stratum</sub> {MINUS} δ<sub>SD</sub>"), "gamma", "+1"),
                ["Reading", ""] + [READING.get(c["reading"], k(s + ".reading", "t")) for c, s in zip(ex, sel)],
            ]
            letter = "" if len(self.outs) == 1 else "abcdefghij"[n_]
            title = (f"Table 3{letter}. Second example. {k(al + '.d.delta_min_sd', 'stratumlab')}, the sociodemographic stratum with the "
                     f"lowest shared stratum ARD component, in {names[0]}, {names[1]} and {names[2]}: the terms of the "
                     f"observed share and the floor of the probability scale. {o['label']}. Figure 2 shows another stratum, "
                     f"{k(al + '.d.delta_max_sd', 'stratum')}.")
            note = (f"{cap(self.Ap)} ordered as in the spec. Each observed share is the exact sum of its terms, before rounding. "
                    f"A share cannot fall below zero, so the stratum ARD cannot be lower than minus the EAR of its {A}. When the "
                    f"expected share is negative, the modification component is partly the floor of the scale rather than an "
                    f"effect of the {A}. " + (
                        f"This happens in {k(al + '.d.floor_cells', 'n')} of the {k(al + '.K_all', 'n')} "       # T14
                        f"{self.pl(al + '.K_all', 'stratum', 'strata')}, which {self.pl(al + '.d.floor_cells', 'carries', 'carry')} "
                        f"{k(al + '.d.floor_share_Vcmi', '1')}% of the variance of the modification components (S2 Text, B.3)."
                        if self.R.S[al + '.d.floor_cells']['value'] else
                        f"No expected share is negative in the {k(al + '.K_all', 'n')} "                          # T14
                        f"{self.pl(al + '.K_all', 'stratum', 'strata')}, so the floor of the scale "
                        f"does not enter the modification components (S2 Text, B.3)."))                         # T8
            if not any(c["expected"] < 0 for c in ex):
                note += (f" No expected share of this stratum is negative in the {self.Ap} of the example, so the table shows "
                         f"the decomposition without the floor.")
            note += (f" Reading, by the rule of the ESS readings: a negative expected share is the floor, a modification "
                     f"component within 1.96 standard errors is almost no modification component, and otherwise a component "
                     f"with the sign of the shared component widens the difference and a component of the opposite sign "
                     f"narrows it. Shares in %, differences in percentage points.")
            self.table(f"Table3{letter}", title, head, body, note)

    # ---- Table 4 -------------------------------------------------------------------------------------------------
    def table4(self):
        A, Ac = self.A, cap(self.A)
        f = self.f
        head = [[("GCE measure", 1), ("Formula", 1)]]
        body = [{"section": "Probability scale"},
                [f"VPC* of the {A}, VPC*<sub>{A}</sub>", f(f"VPC*<sub>{A}</sub> = V*<sub>A</sub> / V*")],
                ["VPC* of the A-SD strata, VPC*<sub>A-SD</sub>", f("VPC*<sub>A-SD</sub> = (V*<sub>A</sub> + V*<sub>SD</sub>) / V*")],
                ["Contextual clustering of inequalities, CCI", f("CCI = V*<sub>A</sub> / (V*<sub>A</sub> + V*<sub>SD</sub>)")],
                ["Additive shared gradient, G", f("G = V*<sub>G</sub> / (V*<sub>A</sub> + V*<sub>SD</sub>)")],
                ["Contextual modification of inequalities, CMI",
                 f("CMI = V*<sub>CMI</sub> / (V*<sub>A</sub> + V*<sub>SD</sub>), with CCI + G + CMI = 100%")],
                {"section": "Discrimination scale"},
                ["coAUC* of the A-SD strata",
                 f("coAUC* = Σ<sub>k</sub> Σ<sub>l</sub> p<sub>k</sub> (1 − p<sub>l</sub>) h<sub>kl</sub> / "
                   "[Σ<sub>k</sub> p<sub>k</sub> Σ<sub>l</sub> (1 − p<sub>l</sub>)], with p<sub>k</sub> = p<sub>stratum</sub>, k = 1, …, K")],
                [f"coAUC* of the {A}", f(f"The same with p<sub>k</sub> = p<sub>{A}</sub>, k = 1, …, number of {self.Ap}")],
                [f"coAUC*EAR of the {A}", f(f"The same with p<sub>k</sub> = p*<sub>{A}</sub> (EAR), k = 1, …, number of {self.Ap}")]]
        title = ("Table 4. General contextual effect (GCE): standardised variance partition coefficients (VPC*), shares of the "
                 "inequality between strata (CCI, G and CMI) and the coAUC*, with the formula of each measure.")
        note = (f"V*, the total individual variance of the outcome, {f(f'V* = p*(1 {MINUS} p*)')}. It splits into V*<sub>A</sub>, the variance of the "
                f"{A} ARD* values, between {self.Ap}, V*<sub>SD</sub>, that of the stratum ARDs, Δ<sub>stratum</sub>, between strata "
                f"within {self.Ap}, and V*<sub>I</sub>, the variance within strata. V*<sub>SD</sub> splits in turn into V*<sub>G</sub>, "
                f"the variance of the shared stratum ARD components, δ<sub>SD</sub>, and V*<sub>CMI</sub>, that of the stratum ARD "
                f"modification components, γ<sub>stratum</sub> (Table 2). V*<sub>A</sub> + V*<sub>SD</sub> is the inequality between "
                f"the strata. Each variance between contexts is corrected for its expected binomial noise, which is added to "
                f"V*<sub>I</sub> so that the total does not change (S2 Text, B.3). In the coAUC*, every context enters with the same "
                f"size, a share p<sub>k</sub> of its {self.U} with the outcome and the rest without it, and "
                f"{f('h<sub>kl</sub> = 1 if p<sub>k</sub> &gt; p<sub>l</sub>, ½ if they are equal, 0 otherwise')}. The asterisk marks a measure computed as if "
                f"all contexts had the same size, and the subscript EAR that each {A} is represented by its equivalent average rate.")
        self.table("Table4", title, head, body, note)

    # ---- Table 5 -------------------------------------------------------------------------------------------------
    def table5(self):
        f = self.f
        head = [[("VPC, latent scale (%)", 1), ("coAUC* or coAUC (%)", 1), ("Contextual structuring", 1)]]
        rows = [("0 to 1", "50 to 55", "Absent"), ("1 to 5", "55 to 61", "Very small"), ("5 to 10", "61 to 66", "Small"),
                ("10 to 20", "66 to 72", "Moderate"), ("20 to 30", "72 to 77", "Large"), ("30 to 100", "77 to 100", "Very large")]
        body = [[f(a), f(b), c] for a, b, c in rows]
        title = ("Table 5. Epidemiological categorisation of the VPC and of the area under the ROC curve, after Merlo, Wagner "
                 "and Leckie, as Table 1 of the S-MAIHDA preprint gives it.")
        note = ("The bands are an approximate guide, not thresholds. They were proposed for the VPC on the latent scale of a "
                "multilevel logistic model and for the equivalent area under the ROC curve. Here they rate the general contextual effect through the "
                "coAUC* and the discriminatory accuracy through the coAUC. The VPC* on the probability scale depends on the "
                "share of the outcome and is not rated.")
        self.table("Table5", title, head, body, note)

    # ---- Table 6 -------------------------------------------------------------------------------------------------
    def table6(self):
        A, Ac = self.A, cap(self.A)
        head = [[("Measure", 1)] + [(o["label"], 1) for o in self.outs]]
        R6 = lambda name, fn: [name] + [fn(o["alias"]) for o in self.outs]
        rng = lambda a, b: (lambda p: f"{k(p + '.d.' + a, '+1')} to {k(p + '.d.' + b, '+1')}")
        al0 = self.outs[0]["alias"]
        body = [R6("Q1. Overall share (%)", lambda p: k(p + ".prevalence", "1")),
                {"section": "Specific contextual effects (SCE), Questions 1 and 2"},
                R6("Q1. Reference, p* (%)", lambda p: k(p + ".pstar", "1")),
                R6(f"Q1. {Ac} ARD*, range over the {self.Ap} (percentage points)", rng("ard_min", "ard_max")),
                R6("Q1. Shared stratum ARD components, range over the SD strata (percentage points)", rng("delta_min", "delta_max")),
                R6("Q2. Stratum ARD modification components more than 1.96 SE from zero (n of K)",
                   lambda p: f"{k(p + '.d.gamma_sig', 'n')} of {k(p + '.d.K_std', 'n')}"),                     # T9
                {"section": "General contextual effect (GCE), Questions 3 and 4"},
                R6("Q3. VPC*, A-SD strata (%)", lambda p: k(p + ".VPC_ASD_c", "ci2")),
                R6(f"Q3. VPC*, {A} (%)", lambda p: k(p + ".VPC_A_c", "ci2")),
                R6("Q3. coAUC*, A-SD strata (%)", lambda p: k(p + ".AUC_s", "ci2")),
                R6(f"Q3. coAUC*, {A}, {self.Ap} as if of the same size (%)", lambda p: k(p + ".AUC_area_s", "ci2")),
                R6(f"Q3. coAUC*EAR, {A}, {self.Ap} and strata as if of the same size (%)", lambda p: k(p + ".coAUC_EAR", "ci2")),
                R6("Q4. CCI, contextual clustering of inequalities (%)", lambda p: k(p + ".CCI", "ci1")),
                R6("Q4. G, additive shared gradient (%)", lambda p: k(p + ".G", "ci1")),
                R6("Q4. CMI, contextual modification of inequalities (%)", lambda p: k(p + ".CMI", "ci1")),
                {"section": "Discriminatory accuracy (DA), Questions 5 and 6"},
                R6("Q5. coAUC, A-SD strata (%)", lambda p: k(p + ".AUC", "ci2")),
                R6(f"Q5. coAUC, {A} (%)", lambda p: k(p + ".AUC_area", "ci2")),
                R6("Q6. Sensitivity (%)", lambda p: k(p + ".sens", "1")),
                R6("Q6. Specificity (%)", lambda p: k(p + ".spec", "1")),
                R6("Q6. Positive predictive value (%)", lambda p: k(p + ".ppv", "1")),
                R6("Q6. False negatives (%)", lambda p: k(p + ".d.FN_share", "1")),
                R6("Q6. False positives (%)", lambda p: k(p + ".d.FP_share", "1"))]
        title = (f"Table 6. Simple-Means MAIHDA summary measures by question. {self.andlist(o['label'] for o in self.outs)}, "  # T11
                 f"{k(al0 + '.d.n_areas', 'n')} {self.pl(al0 + '.d.n_areas', self.A, self.Ap)}, {self.period_text()}.")   # T14
        chance = " and ".join(f"about {k(o['alias'] + '.d.gamma_sig_chance', '0')} of the {k(o['alias'] + '.d.K_std', 'n')} "
                              f"{self.pl(o['alias'] + '.d.K_std', 'stratum', 'strata')} ({o['label']})" for o in self.outs)
        below = any(self.R.S[o["alias"] + ".d.n_below_minn"]["value"] for o in self.outs)             # T9
        mn = self.spec["settings"]["minn"]                          # v1.4.0, J5: minn 1 by a rule of the request
        kdef = (f"K, the number of A-SD strata with at least {mn} {self.U1 if mn == 1 else self.U}, those of the "
                f"size-standardised decomposition" if below else "K, the number of occupied A-SD strata")
        note = (f"Q1 to Q6, the question of Section 2.3.2 of the ESS preprint that each row answers. An asterisk marks a measure "
                f"computed as if all contexts had the same size, that is, all A-SD strata or, for the coAUC* of the {A}, all "
                f"{self.Ap}. The subscript EAR marks that each {A} is also represented by its equivalent average rate (EAR), the "
                f"share standardised for composition. SCE, specific contextual effects. GCE, general contextual effect. DA, "
                f"discriminatory accuracy. p*, the reference, the plain mean of the stratum shares. ARD, absolute risk difference, "
                f"here a difference of shares. {cap(A)} ARD*, {A} EAR minus p*. Shared stratum ARD component, the mean over the "
                f"{self.Ap} of the deviation of an SD stratum from the EAR of its {A}. VPC*, standardised variance partition "
                f"coefficient. coAUC, contextual area under the ROC curve, with the strata at their observed sizes. CCI, "
                f"contextual clustering of inequalities. G, additive shared gradient. CMI, contextual modification of "
                f"inequalities. SE, standard error. {kdef}. 95% confidence intervals in "
                f"parentheses, from the within-context bootstrap ({self.Ap} and strata fixed, {self.U} resampled within each "
                f"cell, B = {k('meta.settings.B', 'n')}, recentred and truncated percentile intervals, "
                + ("S2 Text, S1 File, SI-5). The SCE rows are point estimates, shown stratum by stratum in Figures 3a to 3c. "
                   if self.level == "publication" else                                              # T17 (v1.3.0, D2, A1)
                   "S2 Text of the ESS preprint). The SCE rows are point estimates, shown stratum by stratum in Figure 3a. ")
                + f"By chance alone, {chance} "
                f"would lie more than 1.96 SE from zero. High-risk strata are those at or above the overall share. The "
                f"classification measures are point estimates of a deterministic rule.")
        self.table("Table6", title, head, body, note)

    # ---- Table A ---------------------------------------------------------------------------------------------------
    def tableA(self):
        A, P = self.A, self.spec["period"].get("label", "period")
        Pp = specmod.period_words(self.spec)[1]                                              # T11
        AP, APp = specmod.area_period(self.spec)                                                     # T12, V8
        SP, SPp = specmod.stratum_period(self.spec)
        periods = [str(p) for p in self.spec["period"]["periods"]]
        nsd = len(specmod.sociodem_index(self.spec))
        for n_, o in enumerate(self.outs):
            al = o["alias"]
            have = {s["period"] for s in self.R.A["series"][al]}
            pers = [p for p in periods if p in have]
            head = [[(cap(self.A), 1)] + [(k(f"arrays.series.{al}[period={p}].period", "period"), 1) for p in pers] + [("Total", 1)]]
            cw = o["case_words"]["plural"]
            body = [{"section": cap(self.U)}]                                                     # T19 (v1.3.0, Q2)
            share = [{"section": f"Share of {cw} (%)"}]
            lo_any = False
            for r in self.R.A["tableA"][al]:
                sel = f"arrays.tableA.{al}[area={r['area']}]"
                cells = [k(sel + ".area_name", "t")]
                sh = [k(sel + ".area_name", "t")]
                for p in pers:
                    c = r["periods"][p]
                    if c.get("left_out"):                                                         # T19 (Q4)
                        cells.append("left out"); sh.append("left out"); lo_any = True
                    elif c["unreported"]:
                        cells.append("--"); sh.append("--")
                    else:
                        x = k(f"{sel}.periods.{p}.n", "n")
                        if c["masked"]:
                            x += f" ({k(f'{sel}.periods.{p}.masked', 'n')})"
                        cells.append(x)
                        sh.append(k(f"{sel}.periods.{p}.share", "1") if c.get("share") is not None else "--")
                cells.append(k(sel + ".total", "n"))
                sh.append(k(sel + ".total_share", "1") if r.get("total_share") is not None else "--")
                body.append(cells)
                share.append(sh)
            body.append([f"All {self.Ap}"] + [k(f"arrays.series.{al}[period={p}].n", "n") for p in pers] + [k(al + ".tA.total", "n")])
            share.append([f"All {self.Ap}"] + [k(f"arrays.series.{al}[period={p}].share", "1") for p in pers]
                         + [k(al + ".prevalence", "1")])
            body += share
            letter = "" if len(self.outs) == 1 else str(n_ + 1)
            title = (f"Table A{letter} (SI-A). {cap(self.U)} in the analytical sample and the share of {cw} by {self.A} "   # T11, T19
                     f"and {P}. {o['label']}.")
            one = len(self.spec["period"]["periods"]) == 1                                          # T10
            b = al + ".build."
            note = "" if one else (f"The {Pp} are pooled, so that each A-SD stratum combines the {self.U} of the "
                                   f"{k(b + 'n_periods_in_analysis', 'n')} {self.pl(b + 'n_periods_in_analysis', P, Pp)}. ")
            if not one:                                                                             # T13, V9 rule a
                note += (f"-- = the {A} reported no figures for the {P} ({k(b + 'area_periods_nonreported', 'n')} "
                         f"{self.pl(b + 'area_periods_nonreported', AP, APp)}")
                if self.R.S[b + "area_periods_nonreported"]["value"]:
                    note += f": {k(b + 'nonreported_list', 'aplist')}"
                note += "). "
            if lo_any:                                                                              # T19 (Q4)
                note += (f"left out = the {AP} was left out on the decision of the user, with its reason and source in "
                         f"the Analysis summary ({k(b + 'left_out_list', 'aplist')}). ")
            note += (f"n (k) = k of the {nsd} sociodemographic cells of the {AP} were masked by the publisher and are not "   # T14
                     f"in the analytical sample ({k(b + 'stratum_periods_masked', 'n')} "
                     f"{self.pl(b + 'stratum_periods_masked', SP, SPp)} in {k(b + 'area_periods_masking', 'n')} "
                     f"{self.pl(b + 'area_periods_masking', AP, APp)}, {k(b + 'masked_n', 'n')} "
                     f"{self.pl(b + 'masked_n', self.U1, self.U)} derived from the "
                     f"{'published ' if self.R.S.get('build.margins', {}).get('value', 'published') == 'published' else ''}"
                     f"margins of the {A}).")                                                       # v1.4.0, B3
            if not one:
                note += (f" The pooled design treats the {Pp} as repeated observations of the same {self.Ap} and does not "
                         f"model change over time.")
            note = note.replace(f"of the {nsd} sociodemographic", "of the sociodemographic")
            self.table(f"TableA{letter}", title, head, body, note, part="SI-A")

    # ---- Table B: the national series by period (new, from the data report) ---------------------------------------
    def tableB(self):
        P = self.spec["period"].get("label", "period")
        if len(self.spec["period"]["periods"]) < 2:
            return
        bm = self.R.S.get("build.margins", {}).get("value", "published")                     # v1.4.0, B3
        pw = "published" if bm == "published" else "total"
        head = [[(cap(P), 1)] + [(f"{o['label']}, {w}", 1) for o in self.outs for w in
                                 (f"{pw} n", f"{pw} share (%)", "analysed n", "analysed share (%)")]]
        pers = [s_["period"] for s_ in self.R.A["series"][self.outs[0]["alias"]]]
        body = []
        for p in pers:
            row = [k(f"arrays.series.{self.outs[0]['alias']}[period={p}].period", "period")]
            for o in self.outs:
                sel = f"arrays.series.{o['alias']}[period={p}]"
                if any(s_["period"] == p for s_ in self.R.A["series"][o["alias"]]):
                    row += [k(sel + ".n_published", "n"), k(sel + ".share_published", "1"), k(sel + ".n", "n"), k(sel + ".share", "1")]
                else:
                    row += ["--"] * 4
            body.append(row)
        title = (f"Table B (SI-A). The national series by {P}: {'published' if bm == 'published' else 'total'} and "
                 f"analysed {self.U} and the share of cases.")
        ogs = [o for o in self.outs if f"{o['alias']}.build.outside_grid_n" in self.R.S]                    # T16
        incl = f"the masked {self.U}" + ("" if not ogs else f" and the {self.U} outside the stratum grid"
                                         + ("" if len(ogs) == len(self.outs) else
                                            f" ({self.andlist(o['label'] for o in ogs)})"))
        note = ((f"Published = the national margin of the source for the {P}, which includes {incl}. " if bm == "published" else
                 f"Total = the national total of the {P}, built by the hub as the sum of the "
                 f"{'strata' if bm == 'strata' else 'records'}, since the source publishes none. ") + f"Analysed = the "
                f"complete-case strata of the {P}. The anomaly rule of the data report compares the share of each {self.A} in "
                f"the national total of the {P} with its median share, so that a change common to all {self.Ap} in this series "
                f"is not flagged. -- = the {P} is not in the analysis.")
        AP_, APp_ = specmod.area_period(self.spec)
        note += (" The rule on the share of cases flags " + ", ".join(                                        # v1.4.0, Q1
            f"{k(o['alias'] + '.build.anomaly_share_flags', 'n')} {self.pl(o['alias'] + '.build.anomaly_share_flags', AP_, APp_)}"
            + (f" ({o['label']})" if len(self.outs) > 1 else "") for o in self.outs)
            + " whose difference from the national share of the same " + P + " departs from its median by the limits of "
              "the data report, so that a change common to all " + self.Ap + " is not flagged either. These flags are "
              "reported, not acted on.")
        self.table("TableB", title, head, body, note, part="SI-A")

    # ---- Table SI-3 ------------------------------------------------------------------------------------------------
    MEAS = [("prevalence", "Share (%)", "2"), ("VPC_ASD_crude", "VPC A-SD, crude", "2"), ("CCI_crude", "CCI, crude", "2"),
            ("VPC_ASD_std_corr", "VPC* A-SD, corrected", "2"), ("CCI_std_corr", "CCI*, corrected", "2"), ("AUC", "coAUC A-SD", "2"),
            ("AUC_area", "coAUC {A}", "2"), ("decomp_CCI", "CCI", "1"), ("decomp_G", "G", "1"), ("decomp_CMI", "CMI", "1")]

    def tableSI3(self):
        rows = self.R.A.get("sensitivity") or []
        if not any(r["tag"] != "H1" for r in rows):
            return
        head = [[("Outcome", 1), ("Version", 1), ("N", 1), ("K", 1)] + [(lab.replace("{A}", self.A), 1) for _, lab, _ in self.MEAS]]
        lab = {o["alias"]: o["label"] for o in self.outs}
        body = []
        one = specmod.single_period(self.spec)                       # T18 (v1.3.0, B5): with one period H6 equals H5
        both = {r["outcome"] for r in rows if r["tag"] == "H5"} & {r["outcome"] for r in rows if r["tag"] == "H6"}
        P = self.spec["period"].get("label", "period")
        for r in rows:
            if one and r["tag"] == "H6" and r["outcome"] in both:
                continue
            sel = f"arrays.sensitivity[outcome={r['outcome']};tag={r['tag']}]"
            ver = k(sel + ".version", "t")
            if one and r["tag"] == "H5" and r["outcome"] in both:
                ver += f", the same as H6 with a single {P}"
            body.append([lab[r["outcome"]], ver, k(sel + ".N", "n"), k(sel + ".K", "n")] +
                        [k(f"{sel}.{m}", d) for m, _, d in self.MEAS])
        tags = {r["tag"] for r in rows}
        parts = [f"Main analysis = complete case (H1), the masked {specmod.stratum_period(self.spec, generic=True)[1]} left out."]  # T13
        H = {"H2": f"H2 = the masked {self.U} allocated to the cells of the {specmod.area_period(self.spec, generic=True)[0]} by iterative proportional fitting to the published margins.",
             "H3": "H3 and H4 = extreme allocations, low-risk or high-risk strata first.",
             "H5": f"H5 = the {specmod.area_period(self.spec, generic=True)[1]} with masking dropped.",
             "H6": f"H6 = the {self.Ap} with masking dropped."}
        parts += [t for h, t in H.items() if h in tags]
        for x in self.spec.get("sensitivity_extra") or []:
            parts.append(f"{x['tag']} = {x['label']}.")
        for w in (self.spec.get("weights") or []):
            parts.append(f"{w.get('label', w.get('prefix'))}: the weighted version.")
        title = (f"Table SI-3. Sensitivity analyses: the summary measures under the handlings of the masked cells and the other "
                 f"versions of the spec.")
        note = (" ".join(parts) + f" Outcomes without masked cells have no handling. Values as printed by hub/sensitivity.py. "
                f"The changes from the main analysis and the estimates at full precision are in the locked file "
                f"(sens.&lt;version&gt;.change and sens.&lt;version&gt;.est of each outcome).")
        self.table("TableSI3", title, head, body, note, part="SI-3")

    # ---- Table SI-5 (publication) ----------------------------------------------------------------------------------
    def tableSI5(self):
        rows = self.R.A.get("bootstrap") or []
        if self.level != "publication" or not rows:
            return
        lab = {o["alias"]: o["label"] for o in self.outs}
        head = [[("Outcome", 1), ("Measure", 1), ("Estimate", 1), ("Within-context, recentred", 1), ("Shift", 1),
                 ("Within-context, raw", 1), (f"Cluster bootstrap by {self.A}", 1)]]
        body = []
        for r in rows:
            sel = f"arrays.bootstrap[outcome={r['outcome']};key={r['key']}]"
            meas = re.sub(r"(?<!co)AUC", "coAUC", r["measure"])         # the engine label in the terms of the report
            body.append([lab[r["outcome"]], meas if meas != r["measure"] else k(sel + ".measure", "t"), k(sel + ".estimate", "2"),
                         f"{k(sel + '.within_recentred_lo', '2')} to {k(sel + '.within_recentred_hi', '2')}", k(sel + ".shift", "2"),
                         f"{k(sel + '.within_raw_lo', '2')} to {k(sel + '.within_raw_hi', '2')}",
                         f"{k(sel + '.cluster_lo', '2')} to {k(sel + '.cluster_hi', '2')}"])
        title = ("Table SI-5. The intervals of the summary measures: within-context percentile intervals recentred on the estimate "
                 "and truncated (used throughout), the raw percentile intervals, and the cluster bootstrap that resamples the "
                 f"{self.Ap}.")
        note = (f"B = {k('meta.settings.B', 'n')} {'replicate' if self.spec['settings']['B'] == 1 else 'replicates'}, seed {k('meta.settings.seed', 't')}. Shift = mean of the replicates "
                f"minus the estimate. The cluster bootstrap treats the {self.Ap} as exchangeable draws, the assumption that "
                f"Simple-Means MAIHDA declines, and is shown for comparison only (S2 Text, B.6). Values in percent, as printed by "
                f"hub/bootstrap_compare.py.")
        self.table("TableSI5", title, head, body, note, part="SI-5")

    # ---- Table S1 (publication) ------------------------------------------------------------------------------------
    def tableS1(self):
        if self.level != "publication" or not any(k_.endswith(".re.strata.tau2") for k_ in self.R.S):
            return
        head = [[("Measure", 1)] + [(f"{o['label']}, {w}", 1) for o in self.outs for w in ("simple means", "random effects")]]
        q = lambda p: f"{p}.re.strata"
        both = lambda fn: [x for o in self.outs for x in fn(o["alias"])]
        body = [[cap(self.U)] + both(lambda p: [k(p + ".N", "n"), ""]),
                ["Overall share (%)"] + both(lambda p: [k(p + ".prevalence", "1"), ""]),
                {"section": "Random-effects model, logit scale"},
                ["Variance between strata"] + both(lambda p: ["", k(q(p) + ".tau2", "3")]),
                ["Intraclass correlation (%)"] + both(lambda p: ["", k(q(p) + ".icc_latent", "1")]),
                {"section": "General contextual effect, probability scale (%)"},
                ["VPC A-SD strata, crude"] + both(lambda p: [k(p + ".VPC_ASD", "2"), ""]),
                ["VPC* A-SD strata, uncorrected"] + both(lambda p: [k(p + ".VPC_ASD_s", "2"), ""]),
                ["VPC* A-SD strata, corrected"] + both(lambda p: [k(p + ".VPC_ASD_c", "2"), ""]),
                ["VPC, random effects (simulation)"] + both(lambda p: ["", k(q(p) + ".VPC_re", "2")]),
                {"section": "Stratum predictions (A-SD strata)"},
                ["Lowest predicted share (%)"] + both(lambda p: [k(q(p) + ".sm.min", "2"), k(q(p) + ".re.min", "2")]),
                ["Highest predicted share (%)"] + both(lambda p: [k(q(p) + ".sm.max", "2"), k(q(p) + ".re.max", "2")]),
                ["Range of the predictions (percentage points)"] + both(lambda p: [k(q(p) + ".sm.range", "2"), k(q(p) + ".re.range", "2")]),
                ["Range compression, random effects as % of simple means"] + both(lambda p: ["", k(q(p) + ".compress", "1")]),
                ["SD of the predictions (percentage points)"] + both(lambda p: [k(q(p) + ".sm.sd", "2"), k(q(p) + ".re.sd", "2")]),
                ["Mean absolute attenuation (percentage points)"] + both(lambda p: ["", k(q(p) + ".atten_mean", "2")]),
                ["Largest absolute attenuation (percentage points), size of the stratum"] +
                both(lambda p: ["", f"{k(q(p) + '.atten_max', '2')} (n = {k(q(p) + '.atten_max_n', 'n')})"]),
                {"section": "Discrimination and classification"},
                ["coAUC, A-SD strata (%)"] + both(lambda p: [k(q(p) + ".AUC_sm", "2"), k(q(p) + ".AUC_re", "2")]),
                ["Strata classified as high risk"] + both(lambda p: [k(q(p) + ".sm.flag", "n"), k(q(p) + ".re.flag", "n")]),
                ["Sensitivity (%)"] + both(lambda p: [k(q(p) + ".sm.sens", "1"), k(q(p) + ".re.sens", "1")]),
                ["Specificity (%)"] + both(lambda p: [k(q(p) + ".sm.spec", "1"), k(q(p) + ".re.spec", "1")]),
                ["Positive predictive value (%)"] + both(lambda p: [k(q(p) + ".sm.ppv", "1"), k(q(p) + ".re.ppv", "1")]),
                [f"False negatives ({self.U})"] + both(lambda p: [k(q(p) + ".sm.FN", "n"), k(q(p) + ".re.FN", "n")])]
        title = f"Table S1 (S4 Text). Simple-means against random-effects MAIHDA. {self.andlist(o['label'] for o in self.outs)}."   # T11
        note = (f"Random-effects model: logistic regression with a random intercept per A-SD stratum, no covariates, adaptive "
                f"quadrature (R {k('meta.R', 't')}, lme4), fitted to the stratum table in binomial form. VPC = variance partition "
                f"coefficient on the probability scale. VPC* = standardised VPC. For the random-effects model the VPC is obtained by "
                f"simulation (Goldstein, Browne and Rasbash, method B). Range compression = range of the shrunken predictions as a "
                f"share of the range of the observed shares. Absolute attenuation = the absolute difference of the observed and the "
                f"shrunken share of a stratum. Classification at the overall share. SD = standard deviation.")
        self.table("TableS1", title, head, body, note, part="S4 Text")

    def build(self):
        self.table1(); self.table2(); self.table3(); self.table4(); self.table5(); self.table6()
        self.tableA(); self.tableB(); self.tableSI3(); self.tableSI5(); self.tableS1()
        return self.tables


NOT_APPLICABLE = "Not applicable: the source does not report the strata by area."          # D5 (USER, decision 3)


class BuilderOne(Builder):
    """T22 (v1.5.0, task item c; D5 of the plan): the tables of a design with one grouping, the areas alone or the
    sociodemographic strata alone: Tables 1, 4, 5 and 6, Table A in design areas, Tables B, SI-3, SI-5 and S1. The groups
    are the cells of the engine; Questions 2 and 4 read NOT_APPLICABLE in Table 6, and no table holds a measure of the level
    held at one value or of the decomposition."""

    def __init__(self, R, spec):
        super().__init__(R, spec)
        self.dz = specmod.design(spec)
        self.G, self.Gp = specmod.group_words(spec)

    def table1(self):
        cw = {o["case_words"]["plural"] for o in self.outs}
        ccol = cap(cw.pop()) if len(cw) == 1 else "Cases"
        body = []
        ns = ", ".join(f"{o['label']} N = {k(o['alias'] + '.N', 'n')}" for o in self.outs)
        if self.dz == "areas":
            head = [[(cap(self.A), 1), ("N", 1), (ccol, 1)]]
            for n_, o in enumerate(self.outs):
                al = o["alias"]
                if len(self.outs) > 1:
                    body.append({"section": f"{chr(65 + n_)}. {o['label']}"})
                for r in self.R.A["table1"][al]:
                    sel = f"arrays.table1.{al}[area={r['area']}]"
                    name = f"All {self.Ap}" if r["area"] == 0 else k(sel + ".area_name", "t")
                    body.append([name, k(sel + ".N", "n"), k(sel + ".pct_cases", "1") if r["N"] else "masked"])
            n_a = self.outs[0]["alias"] + ".d.n_areas"
            title = (f"Table 1. The analytical sample in the {k(n_a, 'n')} {self.pl(n_a, self.A, self.Ap)}, "
                     f"{self.period_text()} ({ns}).")
            note = f"N is the number of {self.U}. The last column is the share of cases, the outcome of the panel"
        else:
            cols = self.shown_categories()
            head = [[("", 1), ("N", 1)] + [(self.cat_key(i, j), 1) for i, j in cols] + [(ccol, 1)]]
            for n_, o in enumerate(self.outs):
                al = o["alias"]
                r = [x for x in self.R.A["table1"][al] if x["area"] == 0][0]
                sel = f"arrays.table1.{al}[area=0]"
                body.append([o["label"] if len(self.outs) > 1 else "Analytical sample", k(sel + ".N", "n")]
                            + [k(f"{sel}.pct.{self.dims[i]['name']}.{j + 1}", "1") for i, j in cols]
                            + [k(sel + ".pct_cases", "1")])
            title = f"Table 1. Distribution of the variables used, {self.period_text()}. Analytical sample ({ns})."
            note = (f"N is the number of {self.U}. The other columns are percentages of the {self.U}, by "
                    f"{self.andlist(d['label'] for d in self.dims)}, and the share of cases, the outcome")
        cdef = self.spec["report"].get("case_definition")
        note += (". " + k("spec.report.case_definition", "t")) if cdef else "."
        note += " " + self.source_sentence()
        self.table("Table1", title, head, body, note)

    def table4(self):
        f, G, Gp = self.f, self.G, self.Gp
        head = [[("GCE measure", 1), ("Formula", 1)]]
        body = [{"section": "Probability scale"},
                [f"VPC* of the {Gp}", f("VPC* = V*<sub>between</sub> / V*")],
                {"section": "Discrimination scale"},
                [f"coAUC* of the {Gp}",
                 f("coAUC* = Σ<sub>k</sub> Σ<sub>l</sub> p<sub>k</sub> (1 − p<sub>l</sub>) h<sub>kl</sub> / "
                   "[Σ<sub>k</sub> p<sub>k</sub> Σ<sub>l</sub> (1 − p<sub>l</sub>)], k = 1, …, K")]]
        title = ("Table 4. General contextual effect (GCE): the standardised variance partition coefficient (VPC*) and the "
                 "coAUC*, with the formula of each measure.")
        note = (f"V*, the total individual variance of the outcome, {f(f'V* = p*(1 {MINUS} p*)')}, with p* the plain mean of the "
                f"shares of the {Gp}. V*<sub>between</sub> is the variance of the shares of the {Gp}, as if all had the same "
                f"size, corrected for its expected binomial noise (S2 Text, B.3). In the coAUC*, every {G} enters with the "
                f"same size, a share p<sub>k</sub> of its {self.U} with the outcome and the rest without it, and "
                f"{f('h<sub>kl</sub> = 1 if p<sub>k</sub> &gt; p<sub>l</sub>, ½ if they are equal, 0 otherwise')}. K is the "
                f"number of {Gp}. The asterisk marks a measure computed as if all {Gp} had the same size.")
        self.table("Table4", title, head, body, note)

    def table6(self):
        Gp = self.Gp
        head = [[("Measure", 1)] + [(o["label"], 1) for o in self.outs]]
        R6 = lambda name, fn: [name] + [fn(o["alias"]) for o in self.outs]
        if self.dz == "areas":
            rng = lambda p: f"{k(p + '.d.crude_min', '1')} to {k(p + '.d.crude_max', '1')}"
        else:
            rng = lambda p: f"{k(p + '.d.sd_pooled_min', '1')} to {k(p + '.d.sd_pooled_max', '1')}"
        body = [R6("Q1. Overall share (%)", lambda p: k(p + ".prevalence", "1")),
                R6(f"Q1. Share of the {Gp}, range (%)", rng),
                R6(f"Q1. Reference, p*, the plain mean of the shares of the {Gp} (%)", lambda p: k(p + ".pstar", "1")),
                R6("Q2", lambda p: NOT_APPLICABLE),
                {"section": "General contextual effect (GCE), Question 3"},
                R6(f"Q3. VPC*, {Gp} (%)", lambda p: k(p + ".VPC_ASD_c", "ci2")),
                R6(f"Q3. coAUC*, {Gp} (%)", lambda p: k(p + ".AUC_s", "ci2")),
                R6("Q4", lambda p: NOT_APPLICABLE),
                {"section": "Discriminatory accuracy (DA), Questions 5 and 6"},
                R6(f"Q5. coAUC, {Gp} (%)", lambda p: k(p + ".AUC", "ci2")),
                R6("Q6. Sensitivity (%)", lambda p: k(p + ".sens", "1")),
                R6("Q6. Specificity (%)", lambda p: k(p + ".spec", "1")),
                R6("Q6. Positive predictive value (%)", lambda p: k(p + ".ppv", "1")),
                R6("Q6. False negatives (%)", lambda p: k(p + ".d.FN_share", "1")),
                R6("Q6. False positives (%)", lambda p: k(p + ".d.FP_share", "1"))]
        al0 = self.outs[0]["alias"]
        title = (f"Table 6. Simple-Means MAIHDA summary measures by question. {self.andlist(o['label'] for o in self.outs)}, "
                 f"{k(al0 + '.K_all', 'n')} {self.pl(al0 + '.K_all', self.G, Gp)}, {self.period_text()}.")
        note = (f"Q1 to Q6, the question of Section 2.3.2 of the ESS preprint that each row answers. The analysis has a single "
                f"grouping, the {Gp}. An asterisk marks a measure computed as if all {Gp} had the same size. VPC*, "
                f"standardised variance partition coefficient. coAUC, contextual area under the ROC curve, with the {Gp} at "
                f"their observed sizes. 95% confidence intervals in parentheses, from the within-context bootstrap ({Gp} "
                f"fixed, {self.U} resampled within each {self.G}, B = {k('meta.settings.B', 'n')}, recentred and truncated "
                f"percentile intervals, S2 Text of the ESS preprint). High-risk {Gp} are those at or above the overall share. "
                f"The classification measures are point estimates of a deterministic rule.")
        self.table("Table6", title, head, body, note)

    def tableA(self):
        if self.dz != "areas":
            return
        A, P = self.A, self.spec["period"].get("label", "period")
        Pp = specmod.period_words(self.spec)[1]
        AP, APp = specmod.area_period(self.spec)
        periods = [str(p) for p in self.spec["period"]["periods"]]
        one = len(periods) == 1
        for n_, o in enumerate(self.outs):
            al = o["alias"]
            have = {s["period"] for s in self.R.A["series"][al]}
            pers = [p for p in periods if p in have]
            head = [[(cap(A), 1)] + [(k(f"arrays.series.{al}[period={p}].period", "period"), 1) for p in pers] + [("Total", 1)]]
            cw = o["case_words"]["plural"]
            body, share = [{"section": cap(self.U)}], [{"section": f"Share of {cw} (%)"}]
            for r in self.R.A["tableA"][al]:
                sel = f"arrays.tableA.{al}[area={r['area']}]"
                cells, sh = [k(sel + ".area_name", "t")], [k(sel + ".area_name", "t")]
                for p in pers:
                    c = r["periods"][p]
                    if c["unreported"]:
                        cells.append("--"); sh.append("--")
                    elif c["masked"]:
                        cells.append("masked"); sh.append("masked")
                    else:
                        cells.append(k(f"{sel}.periods.{p}.n", "n"))
                        sh.append(k(f"{sel}.periods.{p}.share", "1") if c.get("share") is not None else "--")
                cells.append(k(sel + ".total", "n"))
                sh.append(k(sel + ".total_share", "1") if r.get("total_share") is not None else "--")
                body.append(cells); share.append(sh)
            body.append([f"All {self.Ap}"] + [k(f"arrays.series.{al}[period={p}].n", "n") for p in pers] + [k(al + ".tA.total", "n")])
            share.append([f"All {self.Ap}"] + [k(f"arrays.series.{al}[period={p}].share", "1") for p in pers]
                         + [k(al + ".prevalence", "1")])
            body += share
            letter = "" if len(self.outs) == 1 else str(n_ + 1)
            b = al + ".build."
            note = "" if one else (f"The {Pp} are pooled. -- = the {A} reported no figures for the {P}. ")
            note += (f"masked = the {AP} was masked by the publisher and is not in the analytical sample "
                     f"({k(b + 'area_periods_masking', 'n')} {self.pl(b + 'area_periods_masking', AP, APp)}, "
                     f"{k(b + 'masked_n', 'n')} {self.pl(b + 'masked_n', self.U1, self.U)} derived from the national total).")
            self.table(f"TableA{letter}", f"Table A{letter} (SI-A). {cap(self.U)} in the analytical sample and the share of "
                       f"{cw} by {A} and {P}. {o['label']}.", head, body, note, part="SI-A")

    def tableB(self):
        P = self.spec["period"].get("label", "period")
        if len(self.spec["period"]["periods"]) < 2:
            return
        bm = self.R.S.get("build.margins", {}).get("value", "published")
        pw = "published" if bm == "published" else "total"
        head = [[(cap(P), 1)] + [(f"{o['label']}, {w}", 1) for o in self.outs for w in
                                 (f"{pw} n", f"{pw} share (%)", "analysed n", "analysed share (%)")]]
        body = []
        for p in [s_["period"] for s_ in self.R.A["series"][self.outs[0]["alias"]]]:
            row = [k(f"arrays.series.{self.outs[0]['alias']}[period={p}].period", "period")]
            for o in self.outs:
                sel = f"arrays.series.{o['alias']}[period={p}]"
                row += [k(sel + ".n_published", "n"), k(sel + ".share_published", "1"), k(sel + ".n", "n"), k(sel + ".share", "1")]
            body.append(row)
        note = ((f"Published = the national margin of the source for the {P}, which includes the masked {self.U}. "
                 if bm == "published" else f"Total = the national total of the {P}, built by the hub as the sum of the "
                 f"{'strata' if bm == 'strata' else 'records'}, since the source publishes none. ")
                + f"Analysed = the {self.Gp} of the {P} in the analysis (complete case).")
        if self.dz == "areas":
            AP_, APp_ = specmod.area_period(self.spec)
            note += (f" The anomaly rule of the data report compares the share of each {self.A} in the national total of "
                     f"the {P} with its median share, and the rule on the share of cases flags " + ", ".join(
                         f"{k(o['alias'] + '.build.anomaly_share_flags', 'n')} "
                         f"{self.pl(o['alias'] + '.build.anomaly_share_flags', AP_, APp_)}"
                         + (f" ({o['label']})" if len(self.outs) > 1 else "") for o in self.outs)
                     + f" whose difference from the national share of the same {P} departs from its median, so that a change "
                       f"common to all {self.Ap} is not flagged. These flags are reported, not acted on.")
        self.table("TableB", f"Table B (SI-A). The national series by {P}: {pw} and analysed {self.U} and the share of cases.",
                   head, body, note, part="SI-A")

    def tableSI3(self):
        rows = self.R.A.get("sensitivity") or []
        if not any(r["tag"] != "H1" for r in rows):
            return
        Gp = self.Gp
        meas = [("prevalence", "Share (%)", "2"), ("VPC_ASD_crude", f"VPC {Gp}, crude", "2"),
                ("VPC_ASD_std_corr", f"VPC* {Gp}, corrected", "2"), ("AUC", f"coAUC {Gp}", "2"), ("AUC_s", f"coAUC* {Gp}", "2")]
        head = [[("Outcome", 1), ("Version", 1), ("N", 1), ("K", 1)] + [(lab, 1) for _, lab, _ in meas]]
        lab = {o["alias"]: o["label"] for o in self.outs}
        body = []
        for r in rows:
            sel = f"arrays.sensitivity[outcome={r['outcome']};tag={r['tag']}]"
            body.append([lab[r["outcome"]], k(sel + ".version", "t"), k(sel + ".N", "n"), k(sel + ".K", "n")] +
                        [k(f"{sel}.{m}", d) for m, _, d in meas])
        tags = {r["tag"] for r in rows}
        parts = [f"Main analysis = complete case (H1), the masked cells left out."]
        if "H5" in tags:
            parts.append(f"H5 = the {self.spec['period'].get('plural', 'periods')} with a masked stratum dropped.")
        if "H6" in tags:
            parts.append(f"H6 = the {self.Ap} with masking dropped.")
        for x in self.spec.get("sensitivity_extra") or []:
            parts.append(f"{x['tag']} = {x['label']}.")
        for w in (self.spec.get("weights") or []):
            parts.append(f"{w.get('label', w.get('prefix'))}: the weighted version.")
        note = (" ".join(parts) + " Values as printed by hub/sensitivity.py. The changes from the main analysis and the "
                "estimates at full precision are in the locked file (sens.&lt;version&gt;.change and sens.&lt;version&gt;.est "
                "of each outcome).")
        self.table("TableSI3", "Table SI-3. Sensitivity analyses: the summary measures under the versions of the spec.",
                   head, body, note, part="SI-3")

    def tableSI5(self):
        rows = self.R.A.get("bootstrap") or []
        if self.level != "publication" or not rows:
            return
        lab = {o["alias"]: o["label"] for o in self.outs}
        cl = self.dz == "areas"
        head = [[("Outcome", 1), ("Measure", 1), ("Estimate", 1), ("Within-context, recentred", 1), ("Shift", 1),
                 ("Within-context, raw", 1)] + ([(f"Cluster bootstrap by {self.A}", 1)] if cl else [])]
        body = []
        for r in rows:
            sel = f"arrays.bootstrap[outcome={r['outcome']};key={r['key']}]"
            meas = re.sub(r"(?<!co)AUC", "coAUC", r["measure"])
            body.append([lab[r["outcome"]], meas if meas != r["measure"] else k(sel + ".measure", "t"), k(sel + ".estimate", "2"),
                         f"{k(sel + '.within_recentred_lo', '2')} to {k(sel + '.within_recentred_hi', '2')}", k(sel + ".shift", "2"),
                         f"{k(sel + '.within_raw_lo', '2')} to {k(sel + '.within_raw_hi', '2')}"]
                        + ([f"{k(sel + '.cluster_lo', '2')} to {k(sel + '.cluster_hi', '2')}"] if cl else []))
        note = (f"B = {k('meta.settings.B', 'n')} {'replicate' if self.spec['settings']['B'] == 1 else 'replicates'}, seed "
                f"{k('meta.settings.seed', 't')}. Shift = mean of the replicates minus the estimate. "
                + (f"The cluster bootstrap treats the {self.Ap} as exchangeable draws, the assumption that Simple-Means MAIHDA "
                   f"declines, and is shown for comparison only (S2 Text, B.6). " if cl else
                   "The cluster bootstrap resamples the areas and is not run, since the analysis has no areas. ")
                + "Values in percent, as printed by hub/bootstrap_compare.py.")
        self.table("TableSI5", "Table SI-5. The intervals of the summary measures: within-context percentile intervals "
                   "recentred on the estimate and truncated (used throughout) and the raw percentile intervals"
                   + (f", and the cluster bootstrap that resamples the {self.Ap}." if cl else "."), head, body, note, part="SI-5")

    def tableS1(self):
        n0 = len(self.tables)
        super().tableS1()
        if len(self.tables) > n0:
            t = self.tables[-1]
            # T22: the words of the A-SD strata become those of the groups, in the cells, the section rows and the note;
            # in design areas the rows that name the strata name the areas (found in a run at level publication)
            pairs = [("Stratum predictions (A-SD strata)", f"Predictions of the {self.Gp}"), ("A-SD strata", self.Gp),
                     ("per A-SD stratum", f"per {self.G}"),
                     ("the shrunken share of a stratum", f"the shrunken share, per {self.G}")]
            if self.dz == "areas":
                pairs += [("Variance between strata", f"Variance between {self.Gp}"),
                          ("Strata classified as high risk", f"{cap(self.Gp)} classified as high risk"),
                          ("size of the stratum", f"size of the {self.G}")]

            def sw(x):
                if not isinstance(x, str):
                    return x
                for a_, b_ in pairs:
                    x = x.replace(a_, b_)
                return x
            t["body"] = [[sw(c) for c in r] if isinstance(r, list) else
                         ({**r, "section": sw(r["section"])} if isinstance(r, dict) and "section" in r else r) for r in t["body"]]
            t["note"] = sw(t["note"])

    def build(self):
        self.table1(); self.table4(); self.table5(); self.table6()
        self.tableA(); self.tableB(); self.tableSI3(); self.tableSI5(); self.tableS1()
        return self.tables


def builder(R, spec):
    """T22: the builder of the tables of the design of the spec."""
    return BuilderOne(R, spec) if specmod.one_grouping(spec) else Builder(R, spec)


def tables(R, spec):
    """The tables of an analysis as templates: a list of dicts id, title, head, body, note, part."""
    return builder(R, spec).build()


def formula_strings(R, spec):
    """The texts of every formula span that the tables of this analysis hold (hub/check_report.py)."""
    b = builder(R, spec)
    b.build()
    return b.formulas


def md(t):
    """A table as Markdown (from make_tables_VT.py): bold title, the head (two rows of head flattened), the body with
    the section rows in italics, the note."""
    out = [f"**{t['title']}**", ""]
    ncol = sum(c[1] for c in t["head"][0])
    if len(t["head"]) == 1:
        hdr = []
        for txt, span in t["head"][0]:
            hdr += [txt] + [""] * (span - 1)
    else:
        top = [x for txt, sp in t["head"][0] for x in [txt] * sp]
        hdr = [" / ".join(x for x in (a, b) if x) for a, b in zip(top, [c[0] for c in t["head"][1]])]
    out.append("| " + " | ".join(hdr) + " |")
    out.append("|" + "---|" * ncol)
    for r in t["body"]:
        if isinstance(r, dict):
            out.append("| *" + r["section"] + "* |" + " |" * (ncol - 1))
        else:
            out.append("| " + " | ".join(r) + " |")
    out += ["", t["note"], ""]
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="The tables of the full report, with keys unrendered")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    spec = specmod.load(a.spec)
    with open(os.path.join(a.out, f"{spec['id']}_results_locked.json"), encoding="utf-8") as f:
        import json
        R = K.Results(json.load(f), spec)
    T = tables(R, spec)
    path = os.path.join(a.out, f"{spec['id']}_tables.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(md(t) for t in T))
    print(f"{len(T)} tables written to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
