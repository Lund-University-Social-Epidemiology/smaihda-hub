#!/usr/bin/env python3
"""SI-7. Build the stratum table from the five ESS integrated files.

The original ESS records are not published. Anyone can download them free of
charge from the ESS Data Portal (ess.sikt.no), in the editions and with the
digital object identifiers listed in SI-A (A7). This program reads the
integrated files of rounds 7 to 11, in CSV format, as downloaded, either
zipped or unzipped:

    ESS7e02_3   ESS8e02_3   ESS9e03_3   ESS10e03_3   ESS11e04_2

It applies the selection and the exclusions of the article (Section 2.1, SI-A
A5, Figure 1), defines the stratum variables (Section 2.2) and writes the
published table, ESS_tabla_estratos_n_casos.csv. The table has one row per
country-sociodemographic stratum and outcome, with the number of individuals
(n) and the number with the outcome (cases). For the weighted sensitivity
analysis of SI-3 it also holds, for two weights, the sums that every weighted
measure needs:
    w_post_*       post-stratification weight, anweight divided by its mean
                   within country and round, among the individuals with
                   information on the outcome
    w_anweight_*   anweight as released by the ESS
    *_sum, *_cases, *_noncases   sum of the weights over all individuals, over
                                 those with the outcome and over those without it
    *_sq_cases, *_sq_noncases    sum of the squared weights over those with the
                                 outcome and over those without it
With these sums the effective size of each weighted proportion follows by
linearisation (SI-B, B.7), so SI-3 runs from the table.

With --individual the program also writes dataset-ess-individual.csv, one row
per respondent, with the stratum variables, the round, anweight and the three
outcomes. It is the input of the check SI-3b. It is written next to the ESS
files, outside the supplementary information, and it is not published.

The program prints the flow of Figure 1, so that it can be checked, and which
rounds include the design variables psu and stratum. The outcome names are
those of the published table: salud_mala, poor or very poor self-rated health;
salud_regular_mala, fair, poor or very poor; limitacion, activity limitation.

Run:
    python SI-7_build_stratum_table.py <folder with the ESS files> [--individual]
                                       [--out <folder>]
Without --out the table is written next to this program.
"""
import argparse
import pathlib
import zipfile

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
FILES = ["ESS7e02_3", "ESS8e02_3", "ESS9e03_3", "ESS10e03_3", "ESS11e04_2"]
COLS = ["essround", "cntry", "gndr", "agea", "brncntr", "health", "hlthhmp",
        "hincfel", "anweight"]
EU27 = set("AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT "
           "RO SK SI ES SE".split())
EU15 = set("AT BE DK FI FR DE GR IE IT LU NL PT ES SE".split())
OUTCOMES = ["limitacion", "salud_mala", "salud_regular_mala"]


def read(folder, stem):
    """Look for <stem>.csv or <stem>.zip in the folder and its subfolders."""
    for p in sorted(folder.rglob(stem + ".csv")):
        return pd.read_csv(p, usecols=COLS, dtype={"cntry": str}, low_memory=False)
    for p in sorted(folder.rglob(stem + ".zip")):
        with zipfile.ZipFile(p) as z, z.open(stem + ".csv") as fh:
            return pd.read_csv(fh, usecols=COLS, dtype={"cntry": str}, low_memory=False)
    raise SystemExit("Cannot find %s.csv or %s.zip in %s" % (stem, stem, folder))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ess_folder")
    ap.add_argument("--individual", action="store_true")
    ap.add_argument("--out", default=str(HERE))
    a = ap.parse_args()
    ess, out = pathlib.Path(a.ess_folder), pathlib.Path(a.out)

    # which rounds include the design variables (header only)
    for f in FILES:
        head = None
        for p in sorted(ess.rglob(f + ".csv")):
            head = pd.read_csv(p, nrows=0).columns; break
        if head is None:
            for p in sorted(ess.rglob(f + ".zip")):
                with zipfile.ZipFile(p) as z, z.open(f + ".csv") as fh:
                    head = pd.read_csv(fh, nrows=0).columns
                break
        print("  %-11s psu: %-3s stratum: %-3s dweight: %-3s pspwght: %s"
              % (f, *("yes" if v in head else "no" for v in ("psu", "stratum", "dweight", "pspwght"))))

    d = pd.concat([read(ess, f) for f in FILES], ignore_index=True)
    for c in COLS:
        if c != "cntry":
            d[c] = pd.to_numeric(d[c], errors="coerce")

    # ---- selection and exclusions, in the order of Figure 1 -----------------
    d = d[d.cntry.isin(EU27)].copy()
    print("Interviews in the %d EU-27 countries present: %d" % (d.cntry.nunique(), len(d)))
    excluded = pd.Series(False, index=d.index)
    for reason, bad in [("self-rated health", ~d.health.between(1, 5)),
                        ("country of birth", ~d.brncntr.isin([1, 2])),
                        ("sex", ~d.gndr.isin([1, 2])),
                        ("age", ~d.agea.between(15, 110)),
                        ("non-positive weight", ~(d.anweight > 0))]:
        print("  excluded for %-19s %5d" % (reason, (bad & ~excluded).sum()))
        excluded |= bad
    d = d[~excluded].copy()
    print("Complete in health, country of birth, sex and age: %d" % len(d))
    no_income = ~d.hincfel.between(1, 4)
    print("  excluded for missing financial situation: %d" % no_income.sum())
    d = d[~no_income].copy()
    print("Analytical sample: %d" % len(d))

    # ---- stratum variables and outcomes (Section 2.2) ------------------------
    d["sex"] = d.gndr.astype(int)                           # 1 men, 2 women
    d["age4"] = pd.cut(d.agea, [14, 29, 44, 59, 200], labels=[1, 2, 3, 4]).astype(int)
    d["inc2"] = np.where(d.hincfel <= 2, 1, 2)             # 2 = income difficulties
    d["salud_mala"] = d.health.isin([4, 5]).astype(int)
    d["salud_regular_mala"] = d.health.isin([3, 4, 5]).astype(int)
    d["limitacion"] = np.where(d.hlthhmp.isin([1, 2]), 1.0,
                               np.where(d.hlthhmp == 3, 0.0, np.nan))
    print("  activity limitation missing: %d" % d.limitacion.isna().sum())
    countries = sorted(d.cntry.unique())
    d["area"] = d.cntry.map({c: i + 1 for i, c in enumerate(countries)})
    d["strata_sociodem_id"] = (d.sex - 1) * 8 + (d.age4 - 1) * 2 + d.inc2
    d["strata_global_id"] = d.area * 100 + d.strata_sociodem_id
    d["eu15"] = d.cntry.isin(EU15).astype(int)

    # ---- the table ---------------------------------------------------------
    key = ["area", "cntry", "strata_sociodem_id", "strata_global_id", "eu15",
           "sex", "age4", "inc2"]
    WEIGHTS = ["w_post_sum", "w_post_cases", "w_anweight_sum", "w_anweight_cases",
               "w_post_noncases", "w_post_sq_cases", "w_post_sq_noncases",
               "w_anweight_noncases", "w_anweight_sq_cases", "w_anweight_sq_noncases"]
    parts = []
    for y in OUTCOMES:
        x = d[d[y].notna()].copy()
        # post-stratification weight: anweight normalised within country and
        # round, among the individuals with information on this outcome (the
        # population-size factor is constant within country and round)
        x["w_post"] = x.anweight / x.groupby(["cntry", "essround"]).anweight.transform("mean")
        x["w_post_y"] = x.w_post * x[y]
        x["w_an_y"] = x.anweight * x[y]
        # sums separated by outcome, for the linearised effective size
        x["w_post_n"] = x.w_post * (1 - x[y])
        x["w_post_2y"] = x.w_post ** 2 * x[y]
        x["w_post_2n"] = x.w_post ** 2 * (1 - x[y])
        x["w_an_n"] = x.anweight * (1 - x[y])
        x["w_an_2y"] = x.anweight ** 2 * x[y]
        x["w_an_2n"] = x.anweight ** 2 * (1 - x[y])
        t = (x.groupby(key)
              .agg(n=(y, "size"), cases=(y, "sum"),
                   w_post_sum=("w_post", "sum"), w_post_cases=("w_post_y", "sum"),
                   w_anweight_sum=("anweight", "sum"), w_anweight_cases=("w_an_y", "sum"),
                   w_post_noncases=("w_post_n", "sum"), w_post_sq_cases=("w_post_2y", "sum"),
                   w_post_sq_noncases=("w_post_2n", "sum"),
                   w_anweight_noncases=("w_an_n", "sum"), w_anweight_sq_cases=("w_an_2y", "sum"),
                   w_anweight_sq_noncases=("w_an_2n", "sum"))
              .reset_index())
        t["outcome"] = y
        parts.append(t)
    table = pd.concat(parts, ignore_index=True)
    table["cases"] = table.cases.astype(int)
    table[WEIGHTS] = table[WEIGHTS].round(6)
    table = table.sort_values(["area", "strata_sociodem_id", "outcome"])
    table = table[key + ["outcome", "n", "cases"] + WEIGHTS]
    out.mkdir(parents=True, exist_ok=True)
    table.to_csv(out / "ESS_tabla_estratos_n_casos.csv", index=False)
    print("\nTable: %d rows, %d strata -> %s"
          % (len(table), table.groupby(["area", "strata_sociodem_id"]).ngroups,
             out / "ESS_tabla_estratos_n_casos.csv"))
    for y in OUTCOMES:
        s = table[table.outcome == y]
        print("  %-19s N = %d, cases = %d (%.1f%%)"
              % (y, s.n.sum(), s.cases.sum(), 100.0 * s.cases.sum() / s.n.sum()))
    print("  weight columns: %s" % ", ".join(WEIGHTS))

    if a.individual:
        ind = d[key + ["essround", "anweight"] + OUTCOMES]
        # the respondent records stay next to the ESS files; they are not published
        ind.to_csv(ess / "dataset-ess-individual.csv", index=False)
        print("Respondent records for SI-3b: %d rows -> %s (not published)"
              % (len(ind), ess / "dataset-ess-individual.csv"))


if __name__ == "__main__":
    main()
