"""
Synthetic exports in the layout of Socialstyrelsen's statistical database (v1.2.0, items 1, 2, 4 and 5), written by the
tests at run time into their work folder; no data file is committed. The numbers are drawn from a seeded generator and
describe no real source.

The layout is that of an export of the statistical database (profiles socialstyrelsen_sdb and socialstyrelsen_sdb_year):
the title in row 1, the year in row 2 (merged over the measure columns of its block), the month in row 3 for a monthly
export, the measure row with the names of the index columns (Region, Kön, Ålder), the data rows, and a footer line
"Socialstyrelsens statistikdatabas <date>" with every other cell empty. Six regions by sex (2) and age group (3), the
months 2025-01 to 2025-06, three measures with the identity within + over = total, as in the primary-care table.

Options of write_export():
  monthly    one block per month (True) or one block for the year, the sum of the months (False, the annual twin);
  margins    the published totals (Alla regioner, Alla kön, Alla åldrar and their combinations) or the strata only;
  outside    units outside the stratum grid: {(region, month): {"sex": {age: (n, cases)}, "age": {sex: (n, cases)}}}, the
             units with no published sex (counted in the age margin of their age and in the totals) and with no published
             age group (counted in the sex margin of their sex and in the totals), as in the full-year export of the
             primary-care table (task v1.2.0, item 4);
  masked     stratum cells written "X": {(region, month, sex, age)}, their units kept in the published margins;
  unreported region-months written "--" in every row of the region: {(region, month)}, left out of the national rows;
  partial    stratum cells written "--" alone: {(region, month, sex, age)} (a region-month partly not reported);
  national   with margins, the national rows (Alla regioner) as well (True) or the region margins only (False).
write_long_csv() writes the strata of the months as a long table (one row per region, sex, age group and month), for the
reader long_csv with margins.generate.
spec() writes the specification of an export for the tests, with its Swedish words.

Run: python tests/synthetic/make_sdb.py <folder>   (writes the clean monthly and annual exports, for a look)
"""
import collections
import os
import random
import sys

import openpyxl
import yaml

TITLE = "Väntetider i syntetisk primärvård"
FOOTER = "Socialstyrelsens statistikdatabas 2026-11-24"
REGIONS = ["Region A", "Region B", "Region C", "Region D", "Region E", "Region F"]
ALL_R, ALL_S, ALL_A = "Alla regioner", "Alla kön", "Alla åldrar"
SEXES = ["Män", "Kvinnor"]
AGES = ["0–17", "18–64", "65+"]              # with an en dash, as the database writes them (label_normalisation)
MONTHS = ["2025-01", "2025-02", "2025-03", "2025-04", "2025-05", "2025-06"]
MONTH_NAMES = ["Januari", "Februari", "Mars", "April", "Maj", "Juni", "Juli", "Augusti", "September", "Oktober",
               "November", "December"]
MEASURES = ["Antal med väntetid inom 3 dagar", "Antal med väntetid över 3 dagar", "Totalt antal"]
INDEX = ["Region", "Kön", "Ålder"]


def strata_counts(seed=11):
    """(n, cases) of every region, month, sex and age group; the share of cases differs by region and stratum."""
    rng = random.Random(seed)
    out = {}
    for i, r in enumerate(REGIONS):
        for m in MONTHS:
            for j, s in enumerate(SEXES):
                for k, a in enumerate(AGES):
                    n = rng.randint(60, 400)
                    p = 0.10 + 0.03 * i + 0.04 * j + 0.05 * k + rng.uniform(-0.03, 0.03)
                    out[(r, m, s, a)] = (n, max(1, min(n - 1, round(n * p))))
    return out


def _vals(n, c):
    return [n - c, c, n]


def rows_of(month, S, outside, masked, unreported, partial, margins, national=True):
    """The rows of one month: (Region, Kön, Ålder) and the list of the three values (counts or codes)."""
    out = collections.OrderedDict()
    zero = (0, 0)
    add = lambda a, b: (a[0] + b[0], a[1] + b[1])
    nat = collections.defaultdict(lambda: zero)
    for r in REGIONS:
        o = outside.get((r, month), {})
        sx, ag = o.get("sex", {}), o.get("age", {})
        cells = {(s, a): S[(r, month, s, a)] for s in SEXES for a in AGES}
        sexm = {s: add(sum_(cells[(s, a)] for a in AGES), ag.get(s, zero)) for s in SEXES}
        agem = {a: add(sum_(cells[(s, a)] for s in SEXES), sx.get(a, zero)) for a in AGES}
        tot = add(add(sum_(cells.values()), sum_(sx.values())), sum_(ag.values()))
        rep = (r, month) not in unreported
        for s in [ALL_S] + SEXES:
            for a in [ALL_A] + AGES:
                if s == ALL_S and a == ALL_A:
                    v = tot
                elif s == ALL_S:
                    v = agem[a]
                elif a == ALL_A:
                    v = sexm[s]
                else:
                    v = cells[(s, a)]
                margin = s == ALL_S or a == ALL_A
                if margin and not margins:
                    continue
                if not rep:
                    out[(r, s, a)] = ["--"] * 3
                    continue
                if not margin and (r, month, s, a) in masked:
                    out[(r, s, a)] = ["X"] * 3
                elif not margin and (r, month, s, a) in partial:
                    out[(r, s, a)] = ["--"] * 3
                else:
                    out[(r, s, a)] = _vals(*v)
                nat[(s, a)] = add(nat[(s, a)], v)
    if margins and national:
        nrows = collections.OrderedDict(((ALL_R, s, a), _vals(*nat[(s, a)])) for s in [ALL_S] + SEXES
                                        for a in [ALL_A] + AGES)
        nrows.update(out)
        out = nrows
    return out


def sum_(xs):
    n = c = 0
    for x in xs:
        n += x[0]
        c += x[1]
    return n, c


def write_export(path, monthly=True, margins=True, outside=None, masked=(), unreported=(), partial=(), seed=11,
                 title=TITLE, months=MONTHS, national=True, fourth=None, share_jump=None, share_level=None,
                 share_add=None):
    """Writes the export; returns the path. fourth (v1.4.0, R2): (name, value) of a fourth index column after the three,
    with one value in every row, as the phase of the export of specialised care. share_jump and share_level (v1.4.0,
    Q1): {(region, month): factor} multiplies the cases of every stratum of the region in that month, or in that month
    and every later one, by the factor, at the same counts, so that the share of cases jumps or shifts in level while
    the units do not change. share_add (v1.4.0, the review of STOP B): {(region, month): percentage points} adds the
    points to the share of cases of every stratum of the region in that month, at the same counts, so that a swing in
    percentage points common to all regions can be planted."""
    index = list(INDEX) + ([fourth[0]] if fourth else [])
    S = strata_counts(seed)
    for (r_, m_), f_ in list((share_jump or {}).items()) + list((share_level or {}).items()):
        later = (r_, m_) in (share_level or {})
        for (r2, m2, s2, a2), (n2, c2) in list(S.items()):
            if r2 == r_ and (m2 == m_ or (later and m2 > m_)):
                S[(r2, m2, s2, a2)] = (n2, max(1, min(n2 - 1, round(c2 * f_))))
    for (r_, m_), pp in (share_add or {}).items():
        for (r2, m2, s2, a2), (n2, c2) in list(S.items()):
            if r2 == r_ and m2 == m_:
                S[(r2, m2, s2, a2)] = (n2, max(1, min(n2 - 1, round(c2 + pp / 100 * n2))))
    outside, masked, unreported, partial = outside or {}, set(masked), set(unreported), set(partial)
    per_month = {m: rows_of(m, S, outside, masked, unreported, partial, margins, national) for m in months}
    keys = list(per_month[months[0]])
    if monthly:
        blocks = [(m[:4], MONTH_NAMES[int(m[5:]) - 1], per_month[m]) for m in months]
    else:
        year = {}
        for k in keys:
            vs = [per_month[m][k] for m in months]
            num = [v for v in vs if not isinstance(v[0], str)]
            if not num:
                year[k] = vs[0]
            elif any(v[0] == "X" for v in vs):
                year[k] = ["X"] * 3
            else:
                year[k] = [sum(v[i] for v in num) for i in range(3)]
        blocks = [(months[0][:4], None, year)]
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Tabell"
    ws.cell(1, 1, title)
    mrow = 4 if monthly else 3
    for i, name in enumerate(index):
        ws.cell(mrow, i + 1, name)
    col = len(index) + 1
    for b, (y, mname, _) in enumerate(blocks):
        c0 = col + b * len(MEASURES)
        ws.cell(2, c0, y)
        if mname:
            ws.cell(3, c0, mname)
        for j, m in enumerate(MEASURES):
            ws.cell(mrow, c0 + j, m)
    if monthly:                                  # the year merged over its months, the month over its measures
        ws.merge_cells(start_row=2, start_column=col, end_row=2, end_column=col + len(blocks) * len(MEASURES) - 1)
        for b in range(len(blocks)):
            c0 = col + b * len(MEASURES)
            ws.merge_cells(start_row=3, start_column=c0, end_row=3, end_column=c0 + len(MEASURES) - 1)
    else:
        ws.merge_cells(start_row=2, start_column=col, end_row=2, end_column=col + len(MEASURES) - 1)
    r = mrow + 1
    for k in keys:
        for i, x in enumerate(tuple(k) + ((fourth[1],) if fourth else ())):
            ws.cell(r, i + 1, x)
        for b, (_, _, rows) in enumerate(blocks):
            for j, v in enumerate(rows[k]):
                ws.cell(r, col + b * len(MEASURES) + j, v)
        r += 1
    ws.cell(r, 1, FOOTER)
    wb.save(path)
    return path


def write_long_csv(path, unreported=(), partial=(), masked=(), seed=11, months=MONTHS):
    """The strata of the months as a long CSV table: Region, Kön, Ålder, period and the three measures; the codes "--"
    (not reported) and "X" (masked) as write_export() places them."""
    import csv
    S = strata_counts(seed)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(INDEX + ["period"] + MEASURES)
        for m in months:
            for r in REGIONS:
                for s in SEXES:
                    for a in AGES:
                        if (r, m) in set(unreported) or (r, m, s, a) in set(partial):
                            v = ["--"] * 3
                        elif (r, m, s, a) in set(masked):
                            v = ["X"] * 3
                        else:
                            v = _vals(*S[(r, m, s, a)])
                        w.writerow([r, s, a, m] + v)
    return path


def spec(path, periods, profile, sid="SYN-20261124-sdb-month", outside_grid=None, sv=True, level="standard",
         purpose="Test of the hub on a synthetic export of the statistical database."):
    """The specification of an export for the tests (a dictionary); path relative to the folder of the spec."""
    import hashlib
    with open(path, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    o = dict(alias="wt", label="Wait for assessment", case=MEASURES[1], denominator=MEASURES[2],
             direction="A contact is a case when the wait was over 3 days. A higher share is worse.",
             higher_is_worse=True, case_words={"singular": "long wait", "plural": "long waits"})
    if sv:
        o["sv"] = {"label": "Väntan på bedömning"}
        o["case_words"]["sv"] = {"singular": "lång väntan", "plural": "långa väntetider"}
    if outside_grid:
        o["outside_grid"] = outside_grid
    area = dict(variable="Region", label="region", plural="regions", margin=ALL_R,
                categories=[dict(label=r, code=i + 1, short=r[-1]) for i, r in enumerate(REGIONS)])
    sex = dict(variable="Kön", name="sex", label="sex", margin=ALL_S,
               categories=[dict(label="Män", text="men"), dict(label="Kvinnor", text="women")])
    age = dict(variable="Ålder", name="age", label="age group", margin=ALL_A,
               categories=[dict(label="0-17", display="0–17", text="aged 0–17"),
                           dict(label="18-64", display="18–64", text="aged 18–64"),
                           dict(label="65+", display="65+", text="aged 65 and over")])
    yearly = len(periods) == 1 and len(str(periods[0])) == 4
    per = dict(variable="period", label="year" if yearly else "month", plural="years" if yearly else "months",
               periods=list(periods), pooled=True)
    s = dict(id=sid, purpose=purpose, level=level, report_language="sv" if sv else "en",
             source=dict(profile=profile, dataset="Synthetic waiting times of the hub tests", title_startswith=TITLE,
                         url="https://github.com/Lund-University-Social-Epidemiology/smaihda-hub",
                         extract_date="2026-11-24", legal_status="Synthetic data made by the code of the repository",
                         licence="MIT", files=[dict(path=os.path.basename(path), sha256=sha)], measures=list(MEASURES),
                         identities=[f"{MEASURES[0]} + {MEASURES[1]} = {MEASURES[2]}"]),
             units={"singular": "contact", "plural": "contacts"}, outcomes=[o], area=area,
             sociodemographic=[sex, age], period=per, settings={"B": 200},
             masking={"primary": "complete_case", "sensitivity": ["H2", "H3", "H4", "H5", "H6"]},
             figures={"examples": ["B", "D", "E"]}, report={"title": "Long waits by region, sex and age group (synthetic)"})
    if sv:
        s["units"]["sv"] = {"singular": "kontakt", "plural": "kontakter"}
        area["sv"] = {"label": "region", "plural": "regioner"}
        sex["sv"] = {"label": "kön"}
        sex["categories"][0]["sv"] = {"display": "Män", "text": "män"}
        sex["categories"][1]["sv"] = {"display": "Kvinnor", "text": "kvinnor"}
        age["sv"] = {"label": "åldersgrupp"}
        for c, t in zip(age["categories"], ("0–17 år", "18–64 år", "65 år och äldre")):
            c["sv"] = {"display": c["display"], "text": t}
        per["sv"] = {"label": "år", "plural": "år"} if yearly else {"label": "månad", "plural": "månader"}
        s["report"]["sv"] = {"title": "Lång väntan efter region, kön och åldersgrupp (syntetiska data)"}
    return s


def record_fields(s, sv=False):
    """v1.4.0 (F2 of the review of v1.3.0): the fields of S1, S2, Q3 and Q4 of v1.3.0 on a spec of a monthly export
    analysed for February to May: status preliminary, rerun_of, two known breaks (every region, and two regions) and a
    left-out region-month, with their Swedish words where the spec has them. v1.4.0 (W2): also units.person false, since
    a contact is not a person. v1.4.0 (J5): mode exceptions, with both rules of the request applied (minn 1, and the
    units outside the grid declared where the spec declares them), so that their sentences are rendered with every
    word set. Returns the spec."""
    periods = [str(p) for p in s["period"]["periods"]]
    s["status"] = "preliminary"
    s["units"] = dict(s["units"], person=False)
    s["mode"] = "exceptions"
    s["rules"] = {"no_stratum_reaches_minn": "minn_1"}
    s.setdefault("settings", {})["minn"] = 1
    s["rules_applied"] = [{"rule": "no_stratum_reaches_minn",
                           "case": "An invented case of the tests, in which a stratum is below the minimum size in every "
                                   "region."}]
    if any(o.get("outside_grid") for o in s["outcomes"]):
        s["rules"]["outside_grid"] = "declare"
        s["rules_applied"].append({"rule": "outside_grid", "case": "The published totals count contacts that belong to "
                                                                   "no stratum, in an invented case of the tests."})
    s["rerun_of"] = dict(spec_sha256="0" * 64, release="v1.3.0", delivered="2026-11-24", run=1,
                         changes="The status and the left-out month, after an invented answer of the publisher.")
    s["source"]["breaks"] = [
        dict(areas="all", first_period=periods[-1], event="The regions began to report to a new national database.",
             source="An invented note of the hub tests."),
        dict(areas=["Region D", "Region E"], first_period=periods[0], event="A new record system in these regions.",
             source="An invented note of the hub tests.")]
    x = dict(area="Region B", period=periods[2], reason="The publisher reports that the figures of the month are wrong.",
             source="An invented answer of the publisher, in the tests.")
    if sv:
        s["source"]["breaks"][0]["sv"] = {"event": "Regionerna började rapportera till en ny nationell databas."}
        s["source"]["breaks"][1]["sv"] = {"event": "Ett nytt journalsystem i dessa regioner."}
        x["sv"] = {"reason": "Utgivaren meddelar att månadens siffror är fel."}
    s["exclude_area_periods"] = [x]
    return s


def write_spec(spec_dict, path):
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(spec_dict, f, sort_keys=False, allow_unicode=True)
    return path


if __name__ == "__main__":
    d = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(d, exist_ok=True)
    print(write_export(os.path.join(d, "sdb_month.xlsx")))
    print(write_export(os.path.join(d, "sdb_year.xlsx"), monthly=False))
