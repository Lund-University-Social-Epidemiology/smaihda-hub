"""
hub/sv.py: the Swedish report sheet, its glossary, its fixed phrases and the Swedish words of a spec.

New in v1.1.0 (item 6 of the task of 2026-11-23; the design of the sv blocks, the grammar rules and the number format
approved by Johan at STOP A, 2026-11-23, the glossary with "95 %-intervall"; the phrases corrected and approved at STOP S,
2026-11-23). report_language: sv writes the report sheet
in Swedish: both pages, the labels of its figures, its notes and its footer. The full report, the data report, the
analysis log and the keys files stay in English, and the package holds the English sheet beside the Swedish one.

The words of the spec appear in English in the full report and in Swedish on the sheet. The spec gives the Swedish
words in an sv block beside each word field (sv_problems() of hub/spec.py requires them with sv):
  units.sv: singular, plural                          area.sv: label, plural
  outcomes[].sv: label                                outcomes[].case_words.sv: singular, plural
  sociodemographic[].sv: label                        sociodemographic[].categories[].sv: display, text
  period.sv: label, plural                            area.group.sv: label (where a group is given)
  report.sv: title, case_definition, data_note (each where the English one is given)
  area.categories[].sv: name (optional; default the published name)
  source.sv: dataset (optional; default the published name of the dataset, in the footer of the sheet)

Grammar (Johan, STOP A): no fixed word assumes what a word of the spec is. A word of the spec stands only in the forms the
spec gives, its base form and its indefinite plural, never after an article (en, ett, den, det) or with a definite ending
(regionen, länet), since en and ett nouns, plurals such as län and words of more than one word (lång väntetid) differ in
these forms. Adjectives stand in the plural (vanliga, ordnade), which is the same for en and ett nouns, or agree with the
nouns of the sheet itself (andel, strukturering, förmåga: en nouns). A quantity is written with alla, varje, övriga or a
number. The combination of the area and the period is "kombination av <area> och <period>", since a Swedish compound of
two words of the spec may need a joining s (länskvartal). check_wording_sv() of hub/check_report.py checks these rules on
the generated sheets of the tests.

Numbers: hub/keys.py num(lang="sv"): a decimal comma, a non-breaking space between the groups of thousands and before the
percent sign (16,5 %, 2 665 119), the Unicode minus; months in lower case (juli 2025, 17 september 2026).

PHRASES holds every fixed Swedish sentence and phrase of the sheet, with the places of the words of the spec and of the
numbers in braces; hub/report_sheet.py SheetSV writes the sheet from them, and VOCAB, the closed vocabulary of the check
of a Swedish sheet (hub/check_report.py check_sheet(), lang sv), is built from them. GLOSSARY is the glossary of
docs/reporting_rules.md, section 5, which tests/unit/test_docs.py compares with it.

Run: python -m hub.sv     (prints every fixed phrase of the Swedish sheet)
"""
import re
import sys

from hub.keys import CITATION

NB = " "                       # the non-breaking space of the Swedish numbers (hub/keys.py NBSP)
PC = NB + "%"

# ---- the glossary (docs/reporting_rules.md, section 5; approved by Johan at STOP A, 2026-11-23) -------------------------
BANDS = {"absent": "obefintlig", "very small": "mycket liten", "small": "liten", "moderate": "måttlig", "large": "stor",
         "very large": "mycket stor"}
GLOSSARY = [
    ("How common are <cases>, and where?", "Hur vanliga är <fall>, och var?"),
    ("Is the pattern of <dimensions> the same in every <area>?", "Är mönstret efter <dimensioner> detsamma i varje <område>?"),
    ("How much of the heterogeneity between <units> is structured by the <area> and the strata of <dimensions>?",
     "Hur mycket av variationen mellan <enheter> struktureras av <områden> och av strata efter <dimensioner>?"),
    ("Where do the differences between strata lie?", "Var ligger skillnaderna mellan strata?"),
    ("How well are <cases> classified by the <area> and the strata of <dimensions>?",
     "Hur väl klassificeras <fall> av <områden> och av strata efter <dimensioner>?"),
    ("What would be reached, and what would be left out, by a strategy directed at the high-risk strata?",
     "Vad skulle nås, och vad skulle missas, med en strategi riktad mot högriskstrata?"),
    ("How much do <area and dimensions> matter for <cases>?", "Hur mycket betyder <område och dimensioner> för <fall>?"),
    ("Where are <cases> common?", "Var är <fall> vanliga?"),
    ("Question", "Fråga"), ("Measure", "Mått"), ("questions and answers", "frågor och svar"),
    ("absent", "obefintlig"), ("very small", "mycket liten"), ("small", "liten"), ("moderate", "måttlig"), ("large", "stor"),
    ("very large", "mycket stor"),
    ("share", "andel"), ("overall share", "total andel"), ("crude", "ojusterad"), ("standardised", "standardiserad"),
    ("stratum, strata", "stratum, strata"), ("high-risk strata", "högriskstrata"), ("false negatives", "falskt negativa"),
    ("sensitivity", "sensitivitet"), ("benchmark", "målnivå"), ("general contextual effect", "generell kontextuell effekt"),
    ("discriminatory accuracy", "diskriminerande förmåga"), ("contextual structuring", "kontextuell strukturering"),
    ("variance between", "variansen mellan"), ("stratum ARD modification component (γ)", "modifieringskomponent (γ) i stratumets ARD"),
    ("shares of the variance between strata", "andelar av variansen mellan strata"), ("95% interval", "95 %-intervall"),
    ("standard errors", "standardfel (SE)"), ("<area> alone", "endast <områden>"),
    ("<area> alone, in the answers", "med <områden> som enda kontext"), ("masked", "maskerade"),
    ("not reported", "inte rapporterade"), ("complete case", "fullständiga fall (complete case)"), ("pooled", "sammanslagna"),
    ("an approximate guide", "en ungefärlig vägledning"),
    # v1.5.0 (task item c; D5): the designs with one grouping, the groups being the areas or the strata
    ('Not applicable: the source does not report the strata by area.', 'Ej tillämplig: källan redovisar inte strata uppdelade på områden.'),
    ('Is the pattern of the strata the same in every area?', 'Är mönstret mellan strata detsamma i varje område?'),
    ('How much of the heterogeneity between <units> is structured by <groups>?', 'Hur mycket av variationen mellan <enheter> struktureras av <grupper>?'),
    ('How well are <cases> classified by <groups>?', 'Hur väl klassificeras <fall> av <grupper>?'),
    ('high-risk <groups>', '<grupper> med hög risk'),
]
KEEP = ["coAUC*", "coAUC", "coAUC*EAR", "VPC*", "CCI", "G", "CMI", "EAR", "ARD", "SE", "Simple-Means MAIHDA", "smaihda",
        "smaihda-hub", "γ"]

# ---- the fixed phrases of the Swedish sheet ---------------------------------------------------------------------------
# Places: {cases_q} the case words shared by the outcomes of the sheet, or "fallen" in the questions and headings where
# they differ (Johan, STOP S of 2026-11-23); {cases} the same after "andel", where "fall" stands for them;
# {A} {Ap} the area, singular and plural; {Aw} the area after a count; {Up} the units, plural; {Uw} the unit after a
# count; {P} {Pp} the period; {cw} the case words of the outcome, plural; {cases} the case words shared by the outcomes of the
# sheet; {dimp} the dimensions; {adim} the area and the dimensions; {Sw} stratum or strata after a count; {APp} {APw} the
# combination of the area and the period; {x} {y} {z} {n} {N} {K} numbers; the rest are named.
PHRASES = {
    # page 1
    "title": "{labels} efter {adim}",
    "sub": "{Up_cap} i {n} {Aw}, {when}. {cdef} Strata är kombinationerna av {adim}.",
    "when": "{first} till {last}",
    "kpi_h": "Hur mycket betyder {adim} för {cases_q}?",
    "note": ("coAUC* ger varje stratum samma storlek och visar hur starkt {adim} strukturerar {level}. coAUC räknar {Up} och "
             "visar hur väl {adim} identifierar {cases_q}. Båda går från 50" + PC + " (ingen åtskillnad) till 100" + PC +
             " (fullständig åtskillnad). Endast {Ap}: samma mått med {Ap} som enda kontext."),
    "level_shared": "andelen {cases}",
    "level_mixed": "utfallens nivå",
    "cases_mixed": "fall",
    "cases_mixed_q": "fallen",
    "gauge_gce": "Generell kontextuell effekt",
    "gauge_da": "Diskriminerande förmåga",
    "gauge_area": "endast {Ap} {x}",
    "fig_h": "Var är {cases_q} vanliga?",
    "panel_k": "{N} {Uw} · {x} {cw} · {K} {Sw}",
    "strata_note": ("{lab} har {n} {Sw} utan rapporterade {Up}, eftersom deras celler var maskerade eller noll under alla "
                    "{Pp}. De utelämnas."),
    "strata_note_one": "{lab} har {n} {Sw} som utelämnas, eftersom dess celler var maskerade eller noll under alla {Pp}.",
    "head_areas": "{Ap_cap}, ordnade efter andel",
    "head_strata": "Strata efter {dimp}, en punkt för varje {A}",
    "axis": "{cw_cap} (%)",
    "bm_label": "Målnivå {x}",
    "legend_other": "Övriga {Ap}",
    "legend_share": "Andel med 95" + PC + "-intervall",
    "legend_std": "Andel standardiserad för {dimp}",
    "legend_stratum": "Stratumets andel i alla {Ap}",
    "legend_overall": "Total andel",
    "legend_bm": "Målnivå, uppnås vid eller under",
    "cap": ("Andel {cases} efter {A} och efter {dimp}. Överst i varje panel: {Ap} ordnade efter sin andel, ojusterad (fylld "
            "punkt) och standardiserad för {dimp} (öppen punkt). Nedanför: andelen i varje stratum efter {dimp}, en punkt "
            "för varje {A} (strata med minst {small} {Up}), och stratumets andel i alla {Ap}."),
    # page 2
    "p2_head": "{title}: frågor och svar",
    "th_q": "Fråga",
    "th_m": "Mått",
    "Q1": "Hur vanliga är {cases_q}, och var?",
    "Q2": "Är mönstret efter {dimp} detsamma i varje {A}?",
    "Q3": "Hur mycket av variationen mellan {Up} struktureras av {Ap} och av strata efter {dimp}?",
    "Q4": "Var ligger skillnaderna mellan strata?",
    "Q5": "Hur väl klassificeras {cases_q} av {Ap} och av strata efter {dimp}?",
    "Q6": "Vad skulle nås, och vad skulle missas, med en strategi riktad mot högriskstrata?",
    "M1": "Ojusterad andel {cases}",
    "M2": "Modifieringskomponenter (γ) i stratumens ARD som avviker mer än 1,96 SE. Stratum med störst medelkvadrat av γ",
    "M3": "Generell kontextuell effekt: coAUC*, VPC*",
    "M4": "Andelar av variansen mellan strata: CCI, G, CMI",
    "M5": "Diskriminerande förmåga: coAUC",
    "M6": "Klassificering vid den totala andelen: sensitivitet, falskt negativa",
    "q1": ("Den totala andelen {cw} var {x}. Mellan {Ap} varierade andelen från {y} i {name1} till {z} i {name2}, och "
           "mellan strata efter {dimp} från {s1x} {s1} till {s2x} {s2}"),
    "q1_bm_met": " Målnivån, högst {x}, uppnåddes totalt och i {n} av {N} {Aw}.",
    "q1_bm_not": " Målnivån, högst {x}, uppnåddes inte totalt men i {n} av {N} {Aw}.",
    "q1_bm_met_none": " Målnivån, högst {x}, uppnåddes totalt men inte i någon av {N} {Aw}.",      # v1.6.0, 2.1 (D5)
    "q1_bm_not_none": " Målnivån, högst {x}, uppnåddes inte totalt och inte i någon av {N} {Aw}.",
    "q2": ("I {n} av {K} {Sw} avvek den lokala skillnaden efter {dimp} från den gemensamma skillnaden för alla {Ap} med "
           "mer än 1,96 standardfel, medan {x} kunde väntas av slumpen. Avvikelserna var störst för {s1}"),
    "q2_prep": ("I {n} av {K} {Sw} avvek den lokala skillnaden efter {dimp} från den gemensamma skillnaden för alla {Ap} "   # W1
                "med mer än 1,96 standardfel, medan {x} kunde väntas av slumpen. Avvikelserna var störst i stratumet {s1}"),
    "q3_same": ("Den kontextuella struktureringen var {bs}: coAUC* {x} för strata och {y} med {Ap} som enda kontext. Strata "
                "stod för {z} av variansen mellan {Up} (VPC*)."),
    "q3_diff": ("Den kontextuella struktureringen var {bs} för strata och {br} med {Ap} som enda kontext: coAUC* {x} "
                "respektive {y}. Strata stod för {z} av variansen mellan {Up} (VPC*)."),
    "q4": "Den största delen av skillnaderna mellan strata låg {p1} ({x}). Övriga delar låg {p2} ({y}) och {p3} ({z}).",
    "q4_CCI": "mellan {Ap}",
    "q4_G": "i ett mönster efter {dimp} som är gemensamt för alla {Ap}",
    "q4_CMI": "i mönster efter {dimp} som är specifika för varje {A}",
    "q5_same": "Den diskriminerande förmågan var {bs} både för strata (coAUC {x}) och med {Ap} som enda kontext (coAUC {y}).",
    "q5_diff": "Den diskriminerande förmågan var {bs} för strata (coAUC {x}) och {br} med {Ap} som enda kontext (coAUC {y}).",
    "q6": ("Högriskstrata, med en andel vid eller över den totala andelen, omfattade {x} av alla {Up} och {y} av alla {cw}. "
           "Övriga {z} av alla {cw} fanns i strata under den totala andelen."),
    "data": "Data: {dataset}, {got} den {date}, {pooled}licens {lic}{dot} {note} {missing}",      # v1.6.0: uttag or hämtad
    "got_extract": "uttag",                                    # v1.6.0, 2.3 (D6): the date of a source other than a PDF
    "got_pdf": "hämtad",                                       # the date of a table read from a published PDF
    "pooled": "{n} {Pp} sammanslagna, ",
    "missing_head": "Celler som maskerats för små tal och {APp} som inte rapporterats utelämnas (fullständiga fall, complete case).",
    "missing_head_one": "Celler som maskerats för små tal utelämnas (fullständiga fall, complete case).",
    "missing_masked": "{N} {Uw} ({x}) maskerades",
    "missing_none": "inga celler maskerades",
    "missing_outcome": "{lab}: {m} och {n} {APw} rapporterades inte.",
    "missing_outcome_one": "{lab}: {m}.",
    "missing_outcome_og": "{lab}: {m}, {n} {APw} rapporterades inte och {og}.",          # v1.2.0, item 4
    "missing_outcome_one_og": "{lab}: {m} och {og}.",
    "missing_og": "{N} {Uw} ({x}) i {k} {APw} hörde inte till något stratum och analyserades inte",
    "combination": "kombination av {A} och {P}",
    "combinations": "kombinationer av {A} och {P}",
    "method": ("Metod: Simple-Means MAIHDA, smaihda v{ver}. coAUC* ger varje stratum samma storlek och anger den generella "
               "kontextuella effekten. coAUC räknar {Up} och anger den diskriminerande förmågan. Båda graderas med "
               "kategorierna obefintlig, mycket liten, liten, måttlig, stor och mycket stor, en ungefärlig vägledning. Total "
               "andel: andelen {cases} bland alla {Up} i utfallet. 95" + PC + "-intervallen för varje mått finns i den "
               "fullständiga rapporten, som är skriven på engelska."),
    "prov": "Analys {id}, smaihda-hub {ver}, resultaten låsta {date}.",
    "stratum_sg": "stratum",
    "stratum_pl": "strata",
    "prelim": "Preliminär analys.",                                                  # v1.3.0, S1
    "left_out_head": "Utelämnat efter beslut av användaren:",                         # v1.3.0, Q4
    "breaks_head": "Kända brott i rapporteringen:",                                   # v1.3.0, Q3
    "break_item": "Från {period}, i {where}: {event}",
    "every_area": "alla {Ap}",
    "every_period": "alla {Pp}",                                                        # v1.4.0, B6
    "not_person": "Talen räknar {Up}, inte personer.",                                  # v1.4.0, W2
    # v1.5.0 (task item c; D5): the sheet of a design with one grouping, the areas alone ({G} {Gp} the area) or the strata
    # alone ({G} {Gp} stratum, strata); {gdim} the areas in the plural or the dimensions; {Gw} the groups after a count
    "one_title": "{labels} efter {gdim}",
    "one_sub_areas": "{Up_cap} i {n} {Gw}, {when}. {cdef}",
    "one_sub_strata": "{Up_cap} i {n} {Gw}, kombinationerna av {dimp}, {when}. {cdef}",
    "one_kpi_h": "Hur mycket betyder {gdim} för {cases_q}?",
    "one_note": ("coAUC* ger varje {G} samma storlek och visar hur starkt {gdim} strukturerar {level}. coAUC räknar {Up} "
                 "och visar hur väl {gdim} identifierar {cases_q}. Båda går från 50" + PC + " (ingen åtskillnad) till 100"
                 + PC + " (fullständig åtskillnad)."),
    "one_head_areas": "{Gp_cap}, ordnade efter andel",
    "one_head_strata": "Strata efter {dimp}, ordnade efter andel",
    "one_cap": "Andel {cases}: {Gp} ordnade efter sin andel, med 95" + PC + "-intervall{small}, och den totala andelen.",
    "one_cap_small": " (strata med minst {small} {Up})",
    "one_q1_areas": "Den totala andelen {cw} var {x}. Mellan {Gp} varierade andelen från {y} i {name1} till {z} i {name2}.",
    "one_q1_strata": "Den totala andelen {cw} var {x}. Mellan strata efter {dimp} varierade andelen från {s1x} {s1} till {s2x} {s2}",
    "one_Q2": "Är mönstret mellan strata detsamma i varje område?",
    "one_na": "Ej tillämplig: källan redovisar inte strata uppdelade på områden.",
    "one_Q3": "Hur mycket av variationen mellan {Up} struktureras av {gdim}?",
    "one_q3": "Den kontextuella struktureringen var {bs}: coAUC* {x}. {Gp_cap} stod för {z} av variansen mellan {Up} (VPC*).",
    "one_Q5": "Hur väl klassificeras {cases_q} av {gdim}?",
    "one_q5": "Den diskriminerande förmågan var {bs} (coAUC {x}).",
    "one_Q6": "Vad skulle nås, och vad skulle missas, med en strategi riktad mot {Gp} med hög risk?",
    "one_q6": ("{Gp_cap} med hög risk, med en andel vid eller över den totala andelen, omfattade {x} av alla {Up} och {y} av "
               "alla {cw}. Övriga {z} av alla {cw} fanns i {Gp} under den totala andelen."),
    "one_method": ("Metod: Simple-Means MAIHDA, smaihda v{ver}. Analysen har en gruppering: {Gp}. coAUC* ger varje {G} samma "
                   "storlek och anger den generella kontextuella effekten. coAUC räknar {Up} och anger den diskriminerande "
                   "förmågan. Båda graderas med kategorierna obefintlig, mycket liten, liten, måttlig, stor och mycket stor, en "
                   "ungefärlig vägledning. Total andel: andelen {cases} bland alla {Up} i utfallet. 95" + PC + "-intervallen "
                   "för varje mått finns i den fullständiga rapporten, som är skriven på engelska."),
}
MONTHS = ["januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti", "september", "oktober", "november",
          "december"]


def words_of_text(s):
    """The words of a text, for the closed vocabulary: letters, with the characters of the abbreviations."""
    return re.findall(r"[^\W\d_](?:[\w*\-]*[^\W_])?\*?", CITATION.sub(" ", s))     # C34 (v1.6.0): citations only


VOCAB = set()
for _t in list(PHRASES.values()) + list(BANDS.values()) + MONTHS + KEEP:
    VOCAB |= {w.lower() for w in words_of_text(re.sub(r"\{[^{}]*\}", " ", _t))}    # the placeholders of a phrase


def phrase(key, **kw):
    return PHRASES[key].format(**kw)


# ---- the Swedish words of a spec --------------------------------------------------------------------------------------
def andlist(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " och " + xs[-1]


def cap(x):
    return x[:1].upper() + x[1:]


class Words:
    """The Swedish words of a spec (validated by hub/spec.py sv_problems() with report_language sv)."""

    def __init__(self, spec):
        self.spec = spec
        a = spec["area"]
        if a.get("internal"):                    # v1.5.0, V25: design strata has no area, and no Swedish word of it
            self.A, self.Ap = "", ""
        else:
            self.A, self.Ap = a["sv"]["label"], a["sv"]["plural"]
        self.U, self.Up = spec["units"]["sv"]["singular"], spec["units"]["sv"]["plural"]
        self.P, self.Pp = spec["period"]["sv"]["label"], spec["period"]["sv"]["plural"]
        self.dims = [d["sv"]["label"] for d in spec["sociodemographic"]]
        self.dimp = " och ".join(self.dims) if len(self.dims) <= 2 else ", ".join(self.dims[:-1]) + " och " + self.dims[-1]
        self.adim = andlist(([self.A] if self.A else []) + self.dims) if (self.A or self.dims) else ""
        self.group = (a.get("group") or {}).get("sv", {}).get("label")
        self.names = {} if a.get("internal") else {c["label"]: (c.get("sv") or {}).get("name", c["label"])
                                                   for c in a["categories"]}
        self.outcome = {o["alias"]: dict(label=o["sv"]["label"], sg=o["case_words"]["sv"]["singular"],
                                         pl=o["case_words"]["sv"]["plural"]) for o in spec["outcomes"]}
        rep = spec.get("report") or {}
        self.report = rep.get("sv") or {}

    def name(self, label):
        """The Swedish name of an area, by default its published name."""
        return self.names.get(label, label)

    def combination(self, plural=False):
        return phrase("combinations" if plural else "combination", A=self.A, P=self.P)

    def spec_texts(self):
        """Every Swedish word of the spec, for the closed vocabulary of the check."""
        out = [self.A, self.Ap, self.U, self.Up, self.P, self.Pp, self.group or ""] + self.dims
        out += [x for o in self.outcome.values() for x in o.values()] + list(self.names.values())
        out += [str(v) for v in self.report.values()]
        out += [str(((self.spec.get("source") or {}).get("sv") or {}).get("dataset", ""))]
        out += [str((b.get("sv") or {}).get("event", "")) for b in (self.spec.get("source") or {}).get("breaks") or []]   # v1.3.0
        out += [str((x.get("sv") or {}).get("reason", "")) for x in self.spec.get("exclude_area_periods") or []]
        for d in self.spec["sociodemographic"]:
            for c in d["categories"]:
                out += [str(c["sv"].get("display", "")), str(c["sv"].get("text", ""))]
        return out


def vocabulary(spec):
    """The closed vocabulary of a Swedish sheet: the words of PHRASES, of the glossary and of the Swedish words of the
    spec, in lower case."""
    v = set(VOCAB)
    for t in Words(spec).spec_texts():
        v |= {w.lower() for w in words_of_text(t)}
    return v


def main():
    for k, v in PHRASES.items():
        print(f"{k}: {v.replace(NB, ' ')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
