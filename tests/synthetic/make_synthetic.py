"""
tests/synthetic/make_synthetic.py: the synthetic data of the tests, written to tests/synthetic/data/ (MIT, with the code).

Every file is drawn with a fixed seed, so that the run gives the same bytes; tests/synthetic/test_synthetic.py
checks their SHA-256 against the specs before it uses them.

Known structure (build prompt, step 3): 8 areas by 8 sociodemographic strata (sex 2 x age 4), one period, 10,000
individuals in every cell, cases drawn binomially:
  known_equal.csv        the same proportion, 0.20, in every cell
  known_additive.csv     the sum of an area term and a stratum term
  known_modified.csv     the additive table with modification placed in two named cells: area A3 by stratum 5
                         (women aged 18-34) +0.10, area A6 by stratum 2 (men aged 35-49) -0.08
Second structure:
  second_long.csv        a long table with 7 areas, 3 dimensions (sex 2 x age 3 x education 2 = 12 strata) and 4
                         periods; cells of fewer than 20 individuals are masked ("X") and one area-period is not
                         reported (".."), with the margins a publisher such as Socialstyrelsen gives: for every
                         area-period the total and the margin of each category of each dimension, and for the nation
                         every stratum, the margins of each category and the total (the national figures of a period
                         leave out the area-period not reported); the masking handlings H2 to H6 need them
  second_microdata.csv   respondent records of 6 areas by 8 strata (sex 2 x age 4), one period, a binary outcome
                         with missing values and a survey weight; second_microdata_table.csv is the stratum table
                         that the records aggregate to, the reference of the test
Run: python tests/synthetic/make_synthetic.py [--out data/synthetic]
"""
import argparse
import csv
import itertools
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SEED = 2026
SEX = ["Men", "Women"]
AGE4 = ["18-34", "35-49", "50-64", "65+"]
AREAS8 = [f"A{i}" for i in range(1, 9)]
MEASURES = ["cases", "total"]


def write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def known(out, rng):
    """The three tables of known structure, each with the margins of the areas and of the nation."""
    strata = list(itertools.product(SEX, AGE4))                       # sd 1..8 in this order
    area_term = np.linspace(0.10, 0.24, len(AREAS8))
    sd_term = np.array([-0.06, -0.02, 0.01, 0.05, -0.04, 0.00, 0.03, 0.08])
    n = 10000
    designs = {"known_equal": lambda a, s: 0.20,
               "known_additive": lambda a, s: area_term[a] + sd_term[s],
               "known_modified": lambda a, s: area_term[a] + sd_term[s] + {(2, 4): 0.10, (5, 1): -0.08}.get((a, s), 0.0)}
    for name, prob in designs.items():
        rows, nat = [], [0, 0]
        for a, area in enumerate(AREAS8):
            tot = [0, 0]
            for s, (sex, age) in enumerate(strata):
                c = int(rng.binomial(n, prob(a, s)))
                rows.append([area, sex, age, "2026", c, n])
                tot[0] += c
                tot[1] += n
            rows.append([area, "All", "All", "2026", tot[0], tot[1]])
            nat[0] += tot[0]
            nat[1] += tot[1]
        rows.append(["All areas", "All", "All", "2026", nat[0], nat[1]])
        write(os.path.join(out, f"{name}.csv"), ["area", "sex", "age", "year", "cases", "total"], rows)


def second_long(out, rng):
    areas = [f"Area {c}" for c in "BCDEFGH"]
    ages = ["0-29", "30-59", "60+"]
    edu = ["Basic", "Higher"]
    periods = ["2026-Q1", "2026-Q2", "2026-Q3", "2026-Q4"]
    strata = list(itertools.product(SEX, ages, edu))
    a_eff = rng.normal(0, 0.35, len(areas))
    s_eff = np.array([0.0, -0.3, 0.4, 0.1, 0.6, 0.2, -0.2, -0.5, 0.3, 0.0, 0.7, 0.4])
    size = rng.integers(8, 260, size=(len(areas), len(strata)))
    unrep = (3, "2026-Q2")                                            # Area E, second quarter, not reported

    def margins(label, vals, dots=False):
        """The total and the one-way margins of a set of cells (sex, age, edu, cases, n)."""
        out = []
        for j, cats in ((0, SEX), (1, ages), (2, edu)):
            for cat in cats:
                c = sum(v[3] for v in vals if v[j] == cat)
                n = sum(v[4] for v in vals if v[j] == cat)
                key = ["All", "All", "All"]
                key[j] = cat
                out.append([label] + key + [".." if dots else c, ".." if dots else n])
        out.append([label, "All", "All", "All", ".." if dots else sum(v[3] for v in vals), ".." if dots else sum(v[4] for v in vals)])
        return out
    rows = []
    for pi, per in enumerate(periods):
        nat = []
        for a, area in enumerate(areas):
            vals = []
            for s, (sex, age, ed) in enumerate(strata):
                n = int(rng.poisson(size[a, s]))
                lp = -1.6 + a_eff[a] + s_eff[s] + rng.normal(0, 0.12)
                c = int(rng.binomial(n, 1 / (1 + np.exp(-lp)))) if n else 0
                vals.append((sex, age, ed, c, n))
            if (a, per) == unrep:
                rows += [[area, sex, age, ed, per, "..", ".."] for sex, age, ed, _, _ in vals]
                rows += [m[:4] + [per] + m[4:] for m in margins(area, vals, dots=True)]
                continue
            nat += vals
            for sex, age, ed, c, n in vals:
                masked = n < 20
                rows.append([area, sex, age, ed, per, "X" if masked else c, "X" if masked else n])
            rows += [m[:4] + [per] + m[4:] for m in margins(area, vals)]
        for sex, age, ed in strata:
            rows.append(["All areas", sex, age, ed, per, sum(v[3] for v in nat if v[:3] == (sex, age, ed)),
                         sum(v[4] for v in nat if v[:3] == (sex, age, ed))])
        rows += [m[:4] + [per] + m[4:] for m in margins("All areas", nat)]
    write(os.path.join(out, "second_long.csv"), ["area", "sex", "age", "education", "quarter", "cases", "total"], rows)


def second_microdata(out, rng):
    areas = ["North", "South", "East", "West", "Centre", "Coast"]
    strata = list(itertools.product(["1", "2"], ["1", "2", "3", "4"]))    # codes of sex and age group
    a_eff = np.array([-0.4, 0.3, 0.0, 0.5, -0.2, 0.2])
    s_eff = np.array([-0.5, -0.2, 0.1, 0.6, -0.3, 0.0, 0.3, 0.8])
    recs, table = [], {}
    rid = 0
    for a, area in enumerate(areas):
        for s, (sex, age) in enumerate(strata):
            n = int(rng.integers(40, 160))
            p = 1 / (1 + np.exp(-(-1.0 + a_eff[a] + s_eff[s])))
            nv = nc = 0
            for _ in range(n):
                rid += 1
                w = round(float(rng.gamma(4.0, 0.25)), 4)
                if rng.random() < 0.03:
                    y = "NA"                                             # missing outcome: left out
                else:
                    y = "1" if rng.random() < p else "0"
                    nv += 1
                    nc += y == "1"
                recs.append([rid, area, sex, age, y, w])
            table[(area, sex, age)] = (nv, nc)
    recs.append([rid + 1, "Elsewhere", "1", "1", "1", 1.0])               # an area not in the spec: left out
    write(os.path.join(out, "second_microdata.csv"), ["id", "region", "sex", "agegroup", "poorhealth", "weight"], recs)
    write(os.path.join(out, "second_microdata_table.csv"), ["region", "sex", "agegroup", "n", "cases"],
          [[a, s, g, n, c] for (a, s, g), (n, c) in table.items()])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "tests", "synthetic", "data"))
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    rng = np.random.default_rng(SEED)
    known(a.out, rng)
    second_long(a.out, rng)
    second_microdata(a.out, rng)
    for f in sorted(os.listdir(a.out)):
        print(f)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
