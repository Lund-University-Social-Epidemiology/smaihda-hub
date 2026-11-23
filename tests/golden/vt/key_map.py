"""
The map of the keys of the waiting-time study (VT_results_locked.json, VT package v1.9.1) to the keys of the hub
(hub/catalogue.py). Used by the golden VT test (part 4) and by the writing project of the waiting-time study,
whose drafts use the VT keys.

hub_key(vt_key) returns (hub key or None, status, note):
  same      the key keeps its name
  renamed   the key has a generic name in the hub (rules below)
  removed   the key is not in the hub, with the reason
The outcome aliases of the golden VT spec are fv and tr, the VT phase prefixes, so the prefixes stay.

Run: python tests/golden/vt/key_map.py > tests/golden/vt/key_map.md
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
from hub.build_results import DNAME  # noqa: E402

LOCKED = os.path.join(ROOT, "tests", "golden", "vt", "reference", "VT_results_locked_v1.9.1.json")

GLOBAL = {"months.n": "periods.n", "months.first": "periods.first", "months.last": "periods.last",
          "build.month_count_test_pass": "build.period_count_test_pass", "build.workbook_title": "build.source_title",
          "build.cells_int": "build.cells_count", "build.cells_X": "build.cells_masked", "build.cells_dash": "build.cells_unreported",
          "examples.regions": "examples.areas"}
BUILD = {"over90": "cases", "published_national_over90": "published_national_cases", "region_months": "area_periods",
         "region_months_nonreported": "area_periods_nonreported", "region_months_masking": "area_periods_masking",
         "region_months_reported": "area_periods_reported", "stratum_months_masked": "stratum_periods_masked",
         "masked_contacts": "masked_n", "masked_over90": "masked_cases", "n_months_in_analysis": "n_periods_in_analysis"}
OUTCOME = {"VPC_ASD_share_region": "VPC_ASD_share_area", "t1.pct_women": "t1.pct.sex.2", "n_norra_regions": "n_group_areas",
           "monthly.n_months": "series.n_periods", "monthly.min": "series.min", "monthly.max": "series.max"}
RULES = [
    "The outcome aliases fv and tr of the golden VT spec equal the VT phase prefixes.",
    "region and country become area, month becomes period, over90 becomes cases, contacts become n (individuals), "
    "workbook becomes source.",
    "In the derived quantities (d.*), the size threshold of the text: lt30 becomes small, ge30 becomes large "
    "(settings.small_stratum, 30 by default).",
    "Table 1: t1.pct_women becomes t1.pct.sex.2 and t1.pct_age<k> becomes t1.pct.age6.<k> (dimension name and "
    "position of the category in the spec); n_norra_regions becomes n_group_areas.",
    "The monthly series of SI-8a becomes the national series by period of the data report (series.*).",
    "Sensitivity: AUC_region becomes AUC_area in sens.<v>.change.*.",
    "Random effects: the contexts region become area (re.region.* becomes re.area.*).",
    "Removed: the patient-chosen keys (withdrawn in VT, out of scope) and the league table of the published "
    "indicator (a VT-only addition).",
]


def hub_key(k):
    if k in GLOBAL:
        return GLOBAL[k], "renamed", ""
    if k in ("build.extract_date", "sd.labels", "R.all_agree_8dp", "R.max_interval_limit_diff"):
        return k, "same", ""
    if k.startswith("re."):
        return k, "same", ""
    m = re.match(r"^(fv|tr)\.(.+)$", k)
    if not m:
        return None, "removed", "no rule"
    o, rest = m.groups()
    if rest.startswith(("build.pc_", "build.chosen_")) or rest in ("t1.pct_chosen", "t1.chosen_min", "t1.chosen_max"):
        return None, "removed", "patient-chosen column (withdrawn in VT, out of scope)"
    if rest.startswith("sens.PC."):
        return None, "removed", "patient-chosen sensitivity version (withdrawn in VT, out of scope)"
    if o == "fv" and rest.startswith("sens.max_change"):
        return None, "removed", "the largest change of first visit came from the patient-chosen version, the only one VT ran for it"
    if rest.startswith("league."):
        return None, "removed", "league table of the published indicator (VT only)"
    if rest.startswith("re.region."):
        return f"{o}.re.area.{rest[len('re.region.'):]}", "renamed", ""
    if rest.startswith(("re.", "cluster.", "boot.")):
        return k, "same", ""
    if rest.startswith("build."):
        b = rest[6:]
        return (f"{o}.build.{BUILD[b]}", "renamed", "") if b in BUILD else (k, "same", "")
    if rest in OUTCOME:
        return f"{o}.{OUTCOME[rest]}", "renamed", ""
    mm = re.match(r"^t1\.pct_age(\d)$", rest)
    if mm:
        return f"{o}.t1.pct.age6.{mm.group(1)}", "renamed", ""
    if rest.startswith("d."):
        d = rest[2:]
        return (f"{o}.d.{DNAME[d]}", "renamed", "") if d in DNAME else (k, "same", "")
    if rest.startswith("sens.") and rest.endswith(".AUC_region"):
        return f"{o}.{rest[:-len('AUC_region')]}AUC_area", "renamed", ""
    return k, "same", ""


def markdown():
    with open(LOCKED, encoding="utf-8") as f:
        S = json.load(f)["scalars"]
    rows = [(k, *hub_key(k)) for k in S]
    count = {}
    for _, _, st, _ in rows:
        count[st] = count.get(st, 0) + 1
    L = ["# Keys of the waiting-time study (VT v1.9.1) in the hub", "",
         "Generated by `tests/golden/vt/key_map.py`. The drafts of the waiting-time study use the VT keys; this map "
         "gives the key of `hub/catalogue.py` for each. The golden VT test (part 4) checks that every key marked "
         "same or renamed has the same value in the hub.", "", "Rules:", ""]
    L += [f"- {r}" for r in RULES]
    L += ["", "Counts: " + ", ".join(f"{st} {n}" for st, n in sorted(count.items())) + f", of {len(rows)} keys.", "",
          "| VT key | Hub key | Status | Note |", "|---|---|---|---|"]
    L += [f"| `{k}` | {f'`{h}`' if h else ''} | {st} | {note} |" for k, h, st, note in rows]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    sys.stdout.write(markdown())
