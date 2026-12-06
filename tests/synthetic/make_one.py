"""
The synthetic inputs of the designs with one grouping (v1.5.0, task item c; D5 of the plan), written from the data of
tests/synthetic/data/ into a folder given by the test, with their specifications. Nothing here is random: every count is
a published total of the synthetic long table or of the table of the known structure, regrouped.

  one_areas      design areas: the area totals of tests/synthetic/data/second_long.csv (7 areas, 4 quarters), with the
                 area-quarter of Area E in 2026-Q2 not reported, as in the long table, and that of Area C in 2026-Q3
                 masked; the national totals published. A benchmark stated for the analysed case. The handling H6 runs.
  one_strata     design strata: the national strata of the long table (sex x age group x education, 4 quarters) with
                 their published national margins, and two strata of 2026-Q3 masked. The handling H5 runs.
  equal_areas    design areas: the areas of tests/synthetic/data/known_equal.csv (8 areas, one year, the same share
  equal_strata   everywhere), and design strata: its strata (sex x age group), with the national total.
  minn_areas     design areas: five areas, one of them below settings.minn (10), one period.
  minn_strata    design strata: four strata of sex x age group, one of them below settings.minn, one period.
Run: python tests/synthetic/make_one.py <folder>   (prints the paths of the specs)
"""
import collections
import copy
import csv
import hashlib
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")


def _sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)
    return path


def _spec(sid, design, purpose, csvp, measures, extra):
    s = {"id": sid, "design": design, "purpose": purpose, "level": "standard", "report_language": "en", "status": "final",
         "source": {"profile": "long_table", "dataset": "Synthetic table of the hub tests",
                    "url": "https://github.com/Lund-University-Social-Epidemiology/smaihda-hub", "extract_date": "2026-12-06",
                    "legal_status": "Synthetic data made by the code of the repository", "licence": "MIT",
                    "files": [{"path": os.path.basename(csvp), "sha256": _sha(csvp)}], "measures": measures},
         "units": {"singular": "person", "plural": "persons"},
         "outcomes": [{"alias": "ev", "label": "Event", "case": "cases", "denominator": "total",
                       "direction": "A case is a person with the event. A higher share is worse.", "higher_is_worse": True,
                       "case_words": {"singular": "event", "plural": "events"}}],
         "settings": {"B": 200}, "sensitivity_extra": [], "design_constants": [], "figures": {}, "toolkit": {},
         "report": {"title": f"Synthetic test of design {design}"}}
    s.update(copy.deepcopy(extra))
    return s


def _save(d, name, spec):
    p = os.path.join(d, name + ".yaml")
    with open(p, "w", encoding="utf-8") as f:
        yaml.safe_dump(spec, f, sort_keys=False, allow_unicode=True)
    return p


def long_spec():
    with open(os.path.join(HERE, "second_long.yaml"), encoding="utf-8") as f:
        return yaml.safe_load(f)


def one_areas(d):
    base = long_spec()
    rows = [r for r in csv.DictReader(open(os.path.join(DATA, "second_long.csv"), encoding="utf-8"))
            if r["sex"] == "All" and r["age"] == "All" and r["education"] == "All"]
    out = []
    for r in rows:
        c, t = r["cases"], r["total"]
        if r["area"] == "Area C" and r["quarter"] == "2026-Q3":
            c, t = "X", "X"
        out.append([r["area"], r["quarter"], c, t])
    p = _write_csv(os.path.join(d, "one_areas.csv"), ["area", "quarter", "cases", "total"], out)
    s = _spec("SYN-20261206-areas-quarters", "areas", "Test of design areas over the quarters of a year, with a masked area-quarter.",
              p, ["cases", "total"], {"area": base["area"], "period": base["period"]})
    s["outcomes"][0]["benchmark"] = copy.deepcopy(base["outcomes"][0]["benchmark"])
    return _save(d, "one_areas", s)


def one_strata(d):
    base = long_spec()
    masked = {("Women", "60+", "Higher"), ("Men", "60+", "Higher")}
    out = []
    for r in csv.DictReader(open(os.path.join(DATA, "second_long.csv"), encoding="utf-8")):
        if r["area"] != "All areas":
            continue
        c, t = r["cases"], r["total"]
        if r["quarter"] == "2026-Q3" and (r["sex"], r["age"], r["education"]) in masked:
            c, t = "X", "X"
        out.append([r["sex"], r["age"], r["education"], r["quarter"], c, t])
    p = _write_csv(os.path.join(d, "one_strata.csv"), ["sex", "age", "education", "quarter", "cases", "total"], out)
    s = _spec("SYN-20261206-strata-quarters", "strata", "Test of design strata over the quarters of a year, with masked strata.",
              p, ["cases", "total"], {"sociodemographic": base["sociodemographic"], "period": base["period"]})
    return _save(d, "one_strata", s)


def _equal_rows():
    """The cells of the known structure, without its published margins."""
    return [r for r in csv.DictReader(open(os.path.join(DATA, "known_equal.csv"), encoding="utf-8"))
            if r["area"] != "All areas" and r["sex"] != "All" and r["age"] != "All"]


def equal_areas(d):
    by = collections.OrderedDict()
    for r in _equal_rows():
        t = by.setdefault(r["area"], [0, 0])
        t[0] += int(r["cases"]); t[1] += int(r["total"])
    rows = [[a, "2026", c, t] for a, (c, t) in by.items()] + [["All areas", "2026", sum(v[0] for v in by.values()),
                                                               sum(v[1] for v in by.values())]]
    p = _write_csv(os.path.join(d, "equal_areas.csv"), ["area", "year", "cases", "total"], rows)
    area = {"variable": "area", "label": "area", "plural": "areas", "margin": "All areas",
            "categories": [{"label": a, "code": i + 1, "short": a} for i, a in enumerate(by)]}
    s = _spec("SYN-20261206-equal-areas", "areas", "Known structure in design areas: the same share in every area.", p,
              ["cases", "total"], {"area": area, "period": {"variable": "year", "label": "year", "plural": "years",
                                                            "periods": ["2026"], "pooled": True}})
    return _save(d, "equal_areas", s)


def equal_strata(d):
    by = collections.OrderedDict()
    for r in _equal_rows():
        t = by.setdefault((r["sex"], r["age"]), [0, 0])
        t[0] += int(r["cases"]); t[1] += int(r["total"])
    rows = [[sx, ag, "2026", c, t] for (sx, ag), (c, t) in by.items()]
    rows.append(["All", "All", "2026", sum(v[0] for v in by.values()), sum(v[1] for v in by.values())])
    p = _write_csv(os.path.join(d, "equal_strata.csv"), ["sex", "age", "year", "cases", "total"], rows)
    dims = [{"variable": "sex", "name": "sex", "label": "sex", "margin": "All",
             "categories": [{"label": "Men", "text": "men"}, {"label": "Women", "text": "women"}]},
            {"variable": "age", "name": "age", "label": "age group", "margin": "All",
             "categories": [{"label": x, "display": x.replace("-", "–"), "text": "aged " + x.replace("-", "–")}
                            for x in ("18-34", "35-49", "50-64", "65+")]}]
    s = _spec("SYN-20261206-equal-strata", "strata", "Known structure in design strata: the same share in every stratum.", p,
              ["cases", "total"], {"sociodemographic": dims, "period": {"variable": "year", "label": "year",
                                                                        "plural": "years", "periods": ["2026"],
                                                                        "pooled": True}})
    return _save(d, "equal_strata", s)


def minn_areas(d):
    rows = [["Area 1", "2026", 40, 200], ["Area 2", "2026", 21, 150], ["Area 3", "2026", 50, 180], ["Area 4", "2026", 2, 8],
            ["Area 5", "2026", 66, 220]]
    rows.append(["All areas", "2026", sum(r[2] for r in rows), sum(r[3] for r in rows)])
    p = _write_csv(os.path.join(d, "minn_areas.csv"), ["area", "year", "cases", "total"], rows)
    area = {"variable": "area", "label": "area", "plural": "areas", "margin": "All areas",
            "categories": [{"label": f"Area {i}", "code": i, "short": str(i)} for i in range(1, 6)]}
    s = _spec("SYN-20261206-minn-areas", "areas", "Design areas with an area below minn.", p, ["cases", "total"],
              {"area": area, "period": {"variable": "year", "label": "year", "plural": "years", "periods": ["2026"],
                                        "pooled": True}})
    return _save(d, "minn_areas", s)


def minn_strata(d):
    rows = [["Men", "Young", "2026", 30, 160], ["Men", "Old", "2026", 3, 7], ["Women", "Young", "2026", 25, 170],
            ["Women", "Old", "2026", 60, 210]]
    rows.append(["All", "All", "2026", sum(r[3] for r in rows), sum(r[4] for r in rows)])
    p = _write_csv(os.path.join(d, "minn_strata.csv"), ["sex", "age", "year", "cases", "total"], rows)
    dims = [{"variable": "sex", "name": "sex", "label": "sex", "margin": "All",
             "categories": [{"label": "Men", "text": "men"}, {"label": "Women", "text": "women"}]},
            {"variable": "age", "name": "age", "label": "age group", "margin": "All",
             "categories": [{"label": "Young", "text": "young"}, {"label": "Old", "text": "old"}]}]
    s = _spec("SYN-20261206-minn-strata", "strata", "Design strata with a stratum below minn.", p, ["cases", "total"],
              {"sociodemographic": dims, "period": {"variable": "year", "label": "year", "plural": "years",
                                                    "periods": ["2026"], "pooled": True}})
    return _save(d, "minn_strata", s)


MAKERS = {"one_areas": one_areas, "one_strata": one_strata, "equal_areas": equal_areas, "equal_strata": equal_strata,
          "minn_areas": minn_areas, "minn_strata": minn_strata}


def write(d, names=None):
    """Writes the inputs and specs named (all by default) into d. Returns {name: spec path}."""
    os.makedirs(d, exist_ok=True)
    return {n: MAKERS[n](d) for n in (names or MAKERS)}


if __name__ == "__main__":
    for n, p in write(sys.argv[1]).items():
        print(n, p)
