"""
Unit test of the documents of the repository against the code (v1.0.1, decisions 5 to 7 of Johan, 2026-11-23).

1. The defaults table of docs/how_the_hub_works.md ("Defaults of the specification") against hub/spec.py: every
   default in backticks equals the value of the code (DEFAULT_SETTINGS, DEFAULT_MASKING, the defaults of the words that
   with_defaults() sets, period.pooled), every default in words holds as a rule of the code (period.plural,
   sociodemographic[].label, twin_dimension), every key of DEFAULT_SETTINGS and DEFAULT_MASKING has a row, and the
   list "Required without a default" equals spec.REQUIRED. Planted errors: a table with settings.minn changed to 12,
   and one without the row of settings.seed, are each found; the table of the repository is the clean control.
2. The records stay outside MANIFEST.sha256 (hub/manifest.py): TEST_REPORT.md, docs/build_log.md and every file under
   docs/releases/ are records, and the documents of docs/maintenance/, docs/claude/, docs/history/ and the reporting
   rules are not, so that main stays valid against the manifest after each release.
3. The paths named in backticks in the current documents (README.md, CHANGELOG.md, docs/how_the_hub_works.md,
   docs/reporting_rules.md, docs/claude/, docs/maintenance/, templates/) exist in the repository, and the only
   documents of the hub project they name are claude/HUB_changelog.md and claude/HUB_registry.md. docs/history/,
   docs/design/ and docs/releases/ keep the paths of their time and are not checked (Johan, STOP A of 2026-11-23).
   A path with a placeholder (<ID>, <version>) or a wildcard is not checked, and a path in the work folder of
   tests/run_tests.py (review prompt) must begin with the folder of one of its tests. Planted errors: a document that names
   claude/00_START_HERE.md, and one that names docs/design/project_instructions.md, are each found; the documents of
   the repository are the clean control. v1.1.0: the user guide, the README and LICENSES.md of the golden cases, the
   licence note of hub/third_party/ and of the synthetic data are current documents too, and a path in a document may
   also be given from the document's own folder (input/ of a golden case).
4. The top level of the repository holds only the hub (v1.1.0, item 7): hub/, engine/, profiles/, templates/, docs/,
   tests/, run_analysis.py, setup.sh, requirements.txt, the README, the licences, the records and the git files.
   Planted error: data/ and third_party/ at the top level are found; the tracked files are the clean control.
5. The Swedish glossary of docs/reporting_rules.md, section 5, equals GLOSSARY of hub/sv.py (v1.1.0, item 6), with a
   planted error ("95 % konfidensintervall").
6. The documents of item 3 of v1.1.0 (README.md, docs/how_the_hub_works.md, docs/user_guide.md, docs/claude/, templates/)
   name no version of the hub, but where the README names the history of the build, with a planted error ("v1.0.0 writes
   the full report ..."). The history, the release notes, CHANGELOG.md, the rules and the prompts date their decisions.
Run: python tests/unit/test_docs.py
"""
import copy
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from hub import manifest, spec as S  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


# ---- 1. the defaults table --------------------------------------------------------------------------------------------
HOW = os.path.join(ROOT, "docs", "how_the_hub_works.md")
WORDS = ("period.label", "period.plural", "units", "outcomes[].case_words", "sociodemographic[].label")


def defaults_section(text):
    m = re.search(r"^## Defaults of the specification\n(.*?)(?=^## )", text, re.S | re.M)
    return m.group(1) if m else ""


def table_rows(section):
    """{field: default cell} of the table of the section."""
    rows = {}
    for line in section.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or not cells[0].startswith("`"):
            continue
        rows[cells[0].strip("`")] = cells[1]
    return rows


def golden():
    return S.load(os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml"))


def word_defaults():
    """The defaults of the words, from with_defaults() on the golden VT spec without them."""
    sp = yaml.safe_load(open(os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml"), encoding="utf-8"))
    sp.pop("units", None)
    sp["period"] = {k: v for k, v in sp["period"].items() if k not in ("label", "plural")}
    for o in sp["outcomes"]:
        o.pop("case_words", None)
    for d in sp["sociodemographic"]:
        d.pop("label", None)
    w = S.with_defaults(sp)
    return {"period.label": w["period"]["label"], "period.plural": w["period"]["plural"], "units": w["units"],
            "outcomes[].case_words": w["outcomes"][0]["case_words"], "_dims": w["sociodemographic"]}


def pooled_default():
    """True when a spec without period.pooled validates and one with pooled false is refused: the default is true."""
    sp = golden()
    del sp["period"]["pooled"]
    try:
        S.validate(sp, os.path.join(ROOT, "tests", "golden", "vt"))
        ok_without = True
    except S.SpecError:
        ok_without = False
    sp["period"]["pooled"] = False
    try:
        S.validate(sp, os.path.join(ROOT, "tests", "golden", "vt"))
        refused = False
    except S.SpecError:
        refused = True
    return ok_without and refused


def rule_holds(field, text):
    """A default in words, checked as the rule of the code that it states."""
    if field == "period.plural":
        sp = golden()
        sp["period"] = {k: v for k, v in sp["period"].items() if k != "plural"}
        sp["period"]["label"] = "quarter"
        return text == "the label with an s" and S.with_defaults(sp)["period"]["plural"] == "quarters"
    if field == "sociodemographic[].label":
        return text == "the name of the dimension" and all(d["label"] == d["name"] for d in word_defaults()["_dims"])
    if field == "twin_dimension":
        sp = golden()
        first2 = S.twin_dimension(sp) == (sp["sociodemographic"][0]["name"], "DEFAULT")
        swapped = dict(sp, sociodemographic=[sp["sociodemographic"][1], sp["sociodemographic"][0]])
        none_ = len(swapped["sociodemographic"][0]["categories"]) != 2 and S.twin_dimension(swapped) == (None, "DEFAULT")
        return text == "the first dimension when it has two categories, otherwise none" and first2 and none_
    return False


def check_defaults(text):
    """Returns the problems of the defaults table of a text of docs/how_the_hub_works.md."""
    probs = []
    sec = defaults_section(text)
    rows = table_rows(sec)
    if not rows:
        return ["no defaults table"]
    words = word_defaults()
    for field, cell in rows.items():
        m = re.fullmatch(r"`([^`]*)`", cell)
        if m:
            val = yaml.safe_load(m.group(1))
            if field.startswith("settings."):
                want = S.DEFAULT_SETTINGS.get(field.split(".", 1)[1], "<missing>")
            elif field.startswith("masking."):
                want = S.DEFAULT_MASKING.get(field.split(".", 1)[1], "<missing>")
            elif field in WORDS:
                want = words.get(field, "<missing>")
            elif field == "period.pooled":
                want = True if pooled_default() else "<not the default>"
            elif field == "status":                                            # v1.3.0, S1
                raw = yaml.safe_load(open(os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml"), encoding="utf-8"))
                raw.pop("status", None)
                want = S.with_defaults(raw)["status"]
            else:
                want = "<a field the test does not know>"
            if val != want:
                probs.append(f"{field}: the table gives {val!r}, the code {want!r}")
        elif not rule_holds(field, cell):
            probs.append(f"{field}: the rule {cell!r} does not hold in the code")
    for k in S.DEFAULT_SETTINGS:
        if f"settings.{k}" not in rows:
            probs.append(f"settings.{k}: no row")
    for k in S.DEFAULT_MASKING:
        if f"masking.{k}" not in rows:
            probs.append(f"masking.{k}: no row")
    for f in WORDS + ("period.pooled", "twin_dimension"):
        if f not in rows:
            probs.append(f"{f}: no row")
    m = re.search(r"Required without a default: ([^.]*)\.", sec)
    req = re.findall(r"`([^`]+)`", m.group(1)) if m else []
    if sorted(req) != sorted(S.REQUIRED):
        probs.append(f"required without a default: the table gives {req}, the code {S.REQUIRED}")
    return probs


with open(HOW, encoding="utf-8") as f:
    how = f.read()
p0 = check_defaults(how)
n_rows = len(table_rows(defaults_section(how)))
check(f"defaults: the table of docs/how_the_hub_works.md ({n_rows} rows) equals hub/spec.py (clean control)",
      not p0 and n_rows >= 17, "; ".join(p0))
planted = re.sub(r"(\| `settings\.minn` \| )`10`", r"\1`12`", how)
p1 = check_defaults(planted)
check("defaults, planted error: settings.minn changed to 12 in the table is found",
      planted != how and any(x.startswith("settings.minn:") for x in p1), "; ".join(p1))
planted = "\n".join(line for line in how.splitlines() if not line.startswith("| `settings.seed`"))
p2 = check_defaults(planted)
check("defaults, planted error: the row of settings.seed removed is found",
      planted != how and "settings.seed: no row" in p2, "; ".join(p2))

# ---- 2. the records outside the manifest -------------------------------------------------------------------------------
records = ["TEST_REPORT.md", "docs/build_log.md", "docs/releases/v1.0.0_notes.md", "docs/releases/v1.0.0_checklist.md",
           "docs/releases/v1.0.1_notes.md", "docs/releases/v1.0.1_checklist.md"]
listed = ["docs/maintenance/build_prompt.md", "docs/maintenance/review_prompt.md", "docs/maintenance/release_checklist.md",
          "docs/claude/analysis_guide.md", "docs/claude/project_instructions.md", "docs/history/build_log_v1.0.0.md",
          "docs/reporting_rules.md", "docs/how_the_hub_works.md", "CHANGELOG.md", "README.md"]
check("records: TEST_REPORT.md, docs/build_log.md and docs/releases/ are outside the manifest",
      all(manifest.is_record(x) for x in records), [x for x in records if not manifest.is_record(x)])
check("records: the documents of docs/maintenance/, docs/claude/, docs/history/ and the rules are in the manifest",
      not any(manifest.is_record(x) for x in listed), [x for x in listed if manifest.is_record(x)])
tr = set(manifest.tracked())
check("records: every listed document is tracked and listed by hub.manifest.tracked()",
      all(x in tr for x in listed), [x for x in listed if x not in tr])

# ---- 3. the paths named in the current documents ---------------------------------------------------------------------
PROJECT_DOCS = {"claude/HUB_changelog.md", "claude/HUB_registry.md"}


def current_documents():
    out = [os.path.join(ROOT, x) for x in ("README.md", "CHANGELOG.md", "docs/how_the_hub_works.md",
                                           "docs/scope.md", "docs/reproducing.md", "docs/licences.md",   # v1.4.0, J2
                                           "docs/reporting_rules.md", "docs/user_guide.md", "tests/golden/LICENSES.md",
                                           "hub/third_party/LICENSES.md", "tests/synthetic/data/README.md")]
    out += [os.path.join(ROOT, "tests", "golden", c, "README.md") for c in ("vt", "malmo", "ess", "s8")]   # v1.1.0
    for d in ("docs/claude", "docs/maintenance", "templates"):
        out += [os.path.join(ROOT, d, f) for f in sorted(os.listdir(os.path.join(ROOT, d)))]
    return [x for x in out if os.path.exists(x)]


def work_folders():
    """The folders that tests/run_tests.py gives each test in its work folder (the test id with _ for /)."""
    import importlib.util
    sp = importlib.util.spec_from_file_location("run_tests", os.path.join(ROOT, "tests", "run_tests.py"))
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return {t[0].replace("/", "_") for t in m.TESTS}


WORK = work_folders()


def path_problems(text, name, base=None):
    """base: the folder of the document; a path that exists from it (input/ of a golden case) is not broken."""
    probs = []
    for tok in re.findall(r"`([^`\n]+)`", text):
        t = tok.strip()
        if " " in t or any(c in t for c in "<>*{}$") or "://" in t or t.startswith(("-", "Lund-University", "build/", "origin/")):
            continue
        if "/" not in t:                             # a bare file name (KEYS.md, HANDOFF.md of a package): not a path
            continue
        if t.startswith("claude/"):
            if t not in PROJECT_DOCS:
                probs.append(f"{name}: names the project document {t}, which the project no longer holds")
            continue
        if t.split("/")[0] in WORK:                  # a folder of the work folder of tests/run_tests.py (review prompt)
            continue
        if not os.path.exists(os.path.join(ROOT, t.rstrip("/"))) and not (base and os.path.exists(os.path.join(base, t.rstrip("/")))):
            probs.append(f"{name}: names {t}, which does not exist")
    return probs


docs = current_documents()
probs = []
for p in docs:
    with open(p, encoding="utf-8") as f:
        probs += path_problems(f.read(), os.path.relpath(p, ROOT), os.path.dirname(p))
check(f"paths: every path named in the {len(docs)} current documents exists, and the only project documents named are "
      f"claude/HUB_changelog.md and claude/HUB_registry.md (clean control)", not probs, "; ".join(probs[:8]))
pl1 = path_problems("Read `claude/00_START_HERE.md` first.", "planted")
check("paths, planted error: a document that names claude/00_START_HERE.md is found", len(pl1) == 1, "; ".join(pl1))
pl2 = path_problems("Johan pastes `docs/design/project_instructions.md`.", "planted")
check("paths, planted error: a document that names docs/design/project_instructions.md is found", len(pl2) == 1, "; ".join(pl2))

# ---- 4. the top level of the repository (v1.1.0, item 7) ----------------------------------------------------------------
TOP = {"hub", "engine", "profiles", "templates", "docs", "tests", "run_analysis.py", "setup.sh", "requirements.txt",
       "README.md", "LICENSE", "LICENSE-docs", "CHANGELOG.md", "CITATION.cff", ".zenodo.json", "VERSION", "MANIFEST.sha256",
       "KEYS.md", "TEST_REPORT.md", ".github", ".gitignore", ".gitattributes", ".gitmodules"}


def top_level_problems(paths):
    """The entries of the top level that are not the hub's (the folders, programs and records of TOP)."""
    return sorted({x.split("/")[0] for x in paths} - TOP)


import subprocess  # noqa: E402
tracked = subprocess.run(["git", "-C", ROOT, "ls-files"], capture_output=True, text=True, check=True).stdout.splitlines()
tp = top_level_problems(tracked)
check(f"top level: the {len({x.split('/')[0] for x in tracked})} entries of the top level are the hub's: hub/, engine/, "
      f"profiles/, templates/, docs/, tests/, the programs and the records (clean control)", not tp, str(tp))
tp1 = top_level_problems(tracked + ["data/malmo/dataset-smaihda_stratum_table.csv", "third_party/LICENSES.md"])
check("top level, planted error: data/ and third_party/ at the top level are found", tp1 == ["data", "third_party"], str(tp1))

# ---- 5. the Swedish glossary (v1.1.0, item 6) --------------------------------------------------------------------------
import html as htmlmod  # noqa: E402
from hub import sv as svmod  # noqa: E402


def glossary_rows(text):
    """(English, Svenska) of the table of section 5 of docs/reporting_rules.md."""
    m = re.search(r"^## 5\. The report sheet in Swedish\n(.*?)(?=^## )", text, re.S | re.M)
    rows = []
    for line in (m.group(1) if m else "").splitlines():
        c = [htmlmod.unescape(x.strip()) for x in line.strip().strip("|").split("|")]
        if len(c) == 2 and c[0] not in ("English", "---") and not c[0].startswith("---"):
            rows.append((c[0], c[1]))
    return rows


RULES = open(os.path.join(ROOT, "docs", "reporting_rules.md"), encoding="utf-8").read()
gr = glossary_rows(RULES)
check(f"glossary: the {len(gr)} rows of the Swedish glossary of docs/reporting_rules.md equal hub/sv.py GLOSSARY "
      f"(clean control)", gr == list(svmod.GLOSSARY), str([x for x in gr if x not in svmod.GLOSSARY][:3]))
pl = glossary_rows(RULES.replace("| 95% interval | 95 %-intervall |", "| 95% interval | 95 % konfidensintervall |"))
check("glossary, planted error: '95 % konfidensintervall' in the table of the rules is found", pl != list(svmod.GLOSSARY))

# ---- 6. no current document describes the hub by a version number (v1.1.0, item 3) ---------------------------------------
NAMES_A_RELEASE = re.compile(r"build_log_v1\.0\.0\.md` for v1\.0\.0 and in|from v1\.0\.1 on")   # the history of the README
SCOPE_DOCS = ("README.md", "docs/how_the_hub_works.md", "docs/user_guide.md", "docs/claude/", "templates/",   # item 3
              "docs/scope.md", "docs/reproducing.md", "docs/licences.md")                                    # v1.4.0, J2


def version_problems(text, name):
    """A version of the hub (v1.0.0, v1.0.x, v1.1.0; not an engine version such as v1.10.0) where it does not name a
    release (the history, the release notes, the dated notes of the changes)."""
    out = []
    for m in re.finditer(r"\bv1\.[01]\.(?:\d+|x)\b", text):
        ctx = text[max(0, m.start() - 30):m.end() + 30]
        if not NAMES_A_RELEASE.search(ctx):
            out.append(f"{name}: ...{ctx.strip()}...")
    return out


vp = []
for p in docs:
    if not os.path.relpath(p, ROOT).startswith(SCOPE_DOCS):
        continue
    with open(p, encoding="utf-8") as f:
        vp += version_problems(f.read(), os.path.relpath(p, ROOT))
check(f"version: the README, docs/how_the_hub_works.md, the user guide, docs/claude/ and templates/ describe the hub "
      f"without a version number (clean control)", not vp, "; ".join(vp[:6]))
pv = version_problems("v1.0.0 writes the full report and the report sheet in English.", "planted")
check("version, planted error: 'v1.0.0 writes the full report ...' is found", len(pv) == 1, "; ".join(pv))

n_ok = sum(ok for _, ok, _ in results)
for name, ok, d in results:
    print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + str(d) if (d and not ok) else ''}")
print(f"unit/test_docs: {n_ok} of {len(results)} checks passed")
sys.exit(0 if n_ok == len(results) else 1)
