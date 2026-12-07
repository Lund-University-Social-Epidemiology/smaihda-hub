"""
The Swedish words of the specs of the tests (v1.1.0, item 6): the sv blocks that make a test spec a spec of a Swedish
report sheet (hub/sv.py), for the golden VT and Malmö cases, the long table and the microdata of the second structure,
and the hand-computed case of minn. Each is added to a copy of the spec by add_sv(); the spec files of the tests are not
changed. The Swedish words are those approved by Johan at STOP S (2026-11-23). The extra word sets of the wording test of the Swedish sheet are in SETS.
"""
import copy

VT = dict(
    units=("kontakt", "kontakter"), area=("region", "regioner"), period=("månad", "månader"),
    group="Norra sjukvårdsregionen",
    outcomes={"fv": ("Första besök", "lång väntetid", "långa väntetider"),
              "tr": ("Behandling", "lång väntetid", "långa väntetider")},
    dims={"sex": "kön", "age6": "ålder"},
    cats={"Män": ("Män", "män"), "Kvinnor": ("Kvinnor", "kvinnor"), "0-17": ("0–17", "0–17 år"),
          "18-34": ("18–34", "18–34 år"), "35-49": ("35–49", "35–49 år"), "50-64": ("50–64", "50–64 år"),
          "65-79": ("65–79", "65–79 år"), "80+": ("80+", "80 år och äldre")},
    report=dict(title="Långa väntetider i svensk specialiserad vård efter region, kön och ålder",
                case_definition="En lång väntetid är en kontakt som genomförts efter mer än 90 dagar, vårdgarantins gräns.",
                data_note=("Enheten är den genomförda vårdkontakten, så en person med flera kontakter räknas en gång per "
                           "kontakt. Lång väntetid är motsatsen till den publicerade indikatorn, som anger andelen som "
                           "genomförts inom 90 dagar.")),
)
MALMO = dict(
    units=("individ", "individer"), area=("område", "områden"), period=("tvärsnitt", "tvärsnitt"),
    dataset="S5 File, stratumtabellen i S-MAIHDA-preprinten (Malmö)",
    outcomes={"ps": ("Psykofarmaka", "användare", "användare"),
              "pr": ("Privat husläkarval", "privat val", "privata val")},
    dims={"sex": "kön", "age3": "åldersgrupp", "income": "inkomst"},
    cats={"Women": ("Kvinnor", "kvinnor"), "Men": ("Män", "män"), "35-44": ("35–44", "35–44 år"),
          "45-54": ("45–54", "45–54 år"), "55-64": ("55–64", "55–64 år"), "Low income": ("Låg inkomst", "med låg inkomst"),
          "High income": ("Hög inkomst", "med hög inkomst")},
    names={f"Area {i}": f"Område {i}" for i in range(1, 26)},
    report=dict(title="Användning av psykofarmaka och privat husläkarval i Malmö efter område, kön, ålder och inkomst"),
)
SECOND_LONG = dict(
    units=("person", "personer"), area=("område", "områden"), period=("kvartal", "kvartal"),
    dataset="Syntetisk lång tabell i hubbens tester",
    outcomes={"ev": ("Händelse", "händelse", "händelser")},
    dims={"sex": "kön", "age": "åldersgrupp", "edu": "utbildning"},
    cats={"Men": ("Män", "män"), "Women": ("Kvinnor", "kvinnor"), "0-29": ("0–29", "0–29 år"), "30-59": ("30–59", "30–59 år"),
          "60+": ("60+", "60 år och äldre"), "Basic": ("Grundläggande", "med grundläggande utbildning"),
          "Higher": ("Högre", "med högre utbildning")},
    names={f"Area {x}": f"Område {x}" for x in "BCDEFGH"},
    report=dict(title="Händelser efter område, kön, ålder och utbildning (syntetiska data)"),
)
SECOND_MICRODATA = dict(
    units=("svarande", "svarande"), area=("region", "regioner"), period=("år", "år"),
    dataset="Syntetiska mikrodata i hubbens tester",
    outcomes={"ph": ("Dålig hälsa", "svarande med dålig hälsa", "svarande med dålig hälsa")},
    dims={"sex": "kön", "age4": "åldersgrupp"},
    cats={"Men": ("Män", "män"), "Women": ("Kvinnor", "kvinnor"), "18-34": ("18–34", "18–34 år"),
          "35-49": ("35–49", "35–49 år"), "50-64": ("50–64", "50–64 år"), "65+": ("65+", "65 år och äldre")},
    names={"North": "Norr", "South": "Söder", "East": "Öster", "West": "Väster", "Centre": "Centrum", "Coast": "Kusten"},
    report=dict(title="Dålig hälsa efter region, kön och ålder (syntetiska data)"),
)
MINN = dict(
    units=("individ", "individer"), area=("område", "områden"), period=("tabell", "tabeller"),
    outcomes={"ty": ("Testutfall", "fall", "fall")},
    dims={"grp": "grupp"},
    cats={f"Group {i}": (f"Grupp {i}", f"i grupp {i}") for i in (1, 2, 3)},
    names={f"Area {x}": f"Område {x}" for x in "ABC"},
    report=dict(title="Handräknat test av minn"),
)
ONE_AREAS = dict(SECOND_LONG, report=dict(title="Händelser efter område (syntetiska data)"))           # v1.5.0
ONE_STRATA = dict(SECOND_LONG, report=dict(title="Händelser efter kön, ålder och utbildning (syntetiska data)"))
CASES = {"golden VT": VT, "golden Malmö": MALMO, "second_long": SECOND_LONG, "second_microdata": SECOND_MICRODATA,
         "minn": MINN, "second_long, one period": SECOND_LONG, "design areas": ONE_AREAS, "design strata": ONE_STRATA}

# Word sets of the wording test of the Swedish sheet (item 6, grammar): en and ett nouns, plurals equal to the singular,
# words of more than one word, case words that name a person and an event, and a count of one (rendered separately).
SETS = {
    "ETT": dict(units=("besök", "besök"), cases=("vårdtillfälle", "vårdtillfällen"), labels=["Akut vårdtillfälle"],
                area=("län", "län"), period=("kvartal", "kvartal"), dims=["kön", "utbildningsnivå", "åldersgrupp"]),
    "EN": dict(units=("patient", "patienter"), cases=("återinskrivning", "återinskrivningar"), labels=["Återinskrivning"],
               area=("kommun", "kommuner"), period=("månad", "månader"), dims=["ålder", "kön", "inkomst"]),
    "PERSON": dict(units=("inskriven patient", "inskrivna patienter"), cases=("arbetslös person", "arbetslösa personer"),
                   labels=["Arbetslöshet"], area=("europeiskt land", "europeiska länder"), period=("läsår", "läsår"),
                   dims=["yrkesgrupp", "hushållstyp"]),
    "EVENT": dict(units=("vårdkontakt", "vårdkontakter"), cases=("lång väntetid", "långa väntetider"),
                  labels=["Lång väntetid"], area=("vårdenhet", "vårdenheter"), period=("vecka", "veckor"),
                  dims=["kön", "åldersgrupp", "födelseland"]),
}


def add_sv(spec, case):
    """A copy of spec with the sv blocks of the case and report_language sv."""
    w = CASES[case]
    s = copy.deepcopy(spec)
    s["report_language"] = "sv"
    s["units"] = dict(s["units"], sv=dict(singular=w["units"][0], plural=w["units"][1]))
    if s.get("area") and not s["area"].get("internal"):            # v1.5.0: no area in design strata
        s["area"]["sv"] = dict(label=w["area"][0], plural=w["area"][1])
        if s["area"].get("group"):
            s["area"]["group"]["sv"] = dict(label=w["group"])
        for c in s["area"]["categories"]:
            if c["label"] in w.get("names", {}):
                c["sv"] = dict(name=w["names"][c["label"]])
    s["period"]["sv"] = dict(label=w["period"][0], plural=w["period"][1])
    if w.get("dataset"):
        s["source"]["sv"] = dict(dataset=w["dataset"])
    for o in s["outcomes"]:
        lab, sg, pl = w["outcomes"][o["alias"]]
        o["sv"] = dict(label=lab)
        o["case_words"] = dict(o.get("case_words") or {"singular": "case", "plural": "cases"}, sv=dict(singular=sg, plural=pl))
    for d in s.get("sociodemographic") or []:
        d["sv"] = dict(label=w["dims"][d["name"]])
        for c in d["categories"]:
            disp, text = w["cats"][c["label"]]
            c["sv"] = dict(display=disp, text=text)
    rep = s.get("report") or {}
    sv = {k: v for k, v in w["report"].items() if rep.get(k)}
    if sv:
        rep["sv"] = sv
        s["report"] = rep
    return s


def with_sv_words(spec, ws):
    """A copy of a Swedish spec with the Swedish words of a word set (unit, case words and labels of the outcomes, area,
    period, dimension labels); the categories keep the words of the base."""
    s = copy.deepcopy(spec)
    s["units"]["sv"] = dict(singular=ws["units"][0], plural=ws["units"][1])
    for i, o in enumerate(s["outcomes"]):
        o["case_words"]["sv"] = dict(singular=ws["cases"][0], plural=ws["cases"][1])
        o["sv"] = dict(label=ws["labels"][i % len(ws["labels"])] + ("" if len(s["outcomes"]) == 1 else f" {'ABC'[i]}"))
    if not s["area"].get("internal"):                                 # v1.5.0: no area in design strata
        s["area"]["sv"] = dict(label=ws["area"][0], plural=ws["area"][1])
    s["period"]["sv"] = dict(label=ws["period"][0], plural=ws["period"][1])
    for i, d in enumerate(s["sociodemographic"]):
        d["sv"]["label"] = ws["dims"][i % len(ws["dims"])]
    if (s.get("report") or {}).get("sv"):
        s["report"]["sv"] = dict(s["report"]["sv"], title="Test av ordalydelsen")
    return s
