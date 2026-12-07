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
4. The top level of the repository holds only the hub (v1.1.0, item 7; CLAUDE.md from v1.4.0): hub/, engine/, profiles/, templates/, docs/,
   tests/, run_analysis.py, setup.sh, requirements.txt, the README, the licences, the records and the git files.
   Planted error: data/ and third_party/ at the top level are found; the tracked files are the clean control.
5. The Swedish glossary of docs/reporting_rules.md, section 5, equals GLOSSARY of hub/sv.py (v1.1.0, item 6), with a
   planted error ("95 % konfidensintervall").
6. The documents of item 3 of v1.1.0 (README.md, docs/how_the_hub_works.md, docs/user_guide.md, docs/claude/, templates/)
   name no version of the hub, but where the README names the history of the build, with a planted error ("v1.0.0 writes
   the full report ..."). The history, the release notes, CHANGELOG.md, the rules and the prompts date their decisions.
   v1.4.0 (J2): docs/scope.md, docs/reproducing.md and docs/licences.md, which hold what the README held, are current
   documents and are checked by 3 and 6.
7. v1.4.0 (F4 of the review of v1.3.0): every pointer to a section of docs/claude/analysis_guide.md names its number
   and its title (section 8, "Reruns"), and the two agree with the headings of the guide; a pointer of another document
   that follows the path of the guide carries the title. Planted errors: 'section 7, "Reruns"' and a pointer without its
   title are found; the documents of the repository are the clean control.
8. v1.4.0 (J3): the authors of CITATION.cff, the creators of .zenodo.json and the Authors of the README are the same
   people in the same order, with the same ORCID iDs. Planted error: .zenodo.json without its second creator is found.
9. v1.4.0 (E5): the golden job of .github/workflows/tests.yml runs every test, the stress test included, since a local run
   may leave it out with --no-stress. Planted error: the golden job with --no-stress is found.
10. v1.4.0 (J1): CLAUDE.md and docs/claude/project_instructions.md share their section "Rules in every chat" word for
   word, and the project instructions fit the 16,000 characters of the project instructions of Claude Code. CLAUDE.md
   is a current document (item 3), and a path under /mnt/project-files/ names a file of a project of Claude Code: the
   changelog, the registry or the ESS stratum table. Planted errors: a rule changed in either file, and a document that
   names another project file of Claude Code, are found. v1.4.0 (J4): each "Request, section N" of the defaults table
   names a section of templates/request_fields.yaml that holds or describes the field, with a planted error.
11. v1.4.0, the review of STOP B: step 3 of "How to order an analysis" in the README names both modes of the analysis
   chat, stop at exceptions and stop at each step, and the review of the package before the requester receives it
   (item 7); the template of the release checklist (docs/maintenance/release_checklist.md) has the step that pastes
   docs/claude/project_instructions.md at the tag into the instructions of the hub project, which the build chat
   checks (item 8). Planted errors: step 3 of the first STOP B ("You approve the data report and the draft
   specification, and receive the package.") and the template without the step of the paste are each found; the
   README and the template of the repository are the clean controls.
12. v1.5.0 (items f, g, i, j and k of the task, and the adjustment 1 of the review of round 2 of STOP A):
   the records of the stops (docs/releases/v<version>_task.md, _stop_a.md, _stop_b.md) stay outside the manifest, and a
   file of that name outside docs/releases/ is listed (planted); each "section <n> of the request" in a current document
   names a section of templates/request_fields.yaml, and the section that chooses the mode holds analysis.mode (g;
   planted: "Section 1 of the request chooses how"); the diagram docs/figures/hub_overview.svg has a <title>, keeps its
   text in <text> elements, names the three kinds of chat, the two roles and the routes, and README.md and
   docs/maintenance/README.md show it with a relative link and an alt text (i.1; planted: a role missing, an empty alt
   text, the text as a path); the table "When something goes wrong" of docs/maintenance/README.md has its thirteen rows and
   each pointer to the release checklist names a section of it (i.2; planted: a pointer to a missing section); the
   section "Words used here" of docs/user_guide.md has a line for each word of item i.4 (planted: a word removed); the
   project instructions, CLAUDE.md and docs/maintenance/README.md say that a chat reads its prompt itself, with pasting
   as the fallback, the build prompt commits the task and the plan at STOP A, the review prompt clones the branch at
   STOP A, check 2 of the review prompt and step 3 of the release checklist name the report of STOP B, and each prompt
   has its version line (j; a planted error for each); the review prompt has the section "Checks for a plan at STOP A"
   with its eight checks, eleven from v1.6.0 (k; planted: the section removed); step 1 of the release checklist runs the check of the
   tested commit and updates the date of the CHANGELOG.md entry of a tested commit made again (f; planted: each
   removed). Round 2 of the review of STOP B of v1.5.0 (R1): a tested commit made again after a review starts from the
   head of the earlier round and leaves out its checklist and its report of STOP B, in step 1 of the release checklist,
   in release step 1 of the build prompt and its version line, and in check 4 of the review prompt and its version line,
   and the table of mistakes has a row for a record of an earlier round in the tag (planted: each removed).
13. v1.6.0, package 4: the help of the fields of a published PDF in templates/request_fields.yaml names what the
   request needs (the publisher of the article, not the journal; the table and the article without a semicolon; the page
   counted from the first page of the file; where the total stands; the date the PDF was downloaded, printed in its
   margin) (4.2), and the help of the four fields of Appendix B that apply only in design two_level begins "Design
   two_level only." (4.7), each with a planted removal; templates/se_regions.yaml holds the 21 Swedish regions with unique
   county codes and letters and their source, equal to area.categories of the golden BMC Table 5 and BMJ Table 2
   specifications (4.5; planted: a code given twice, a letter changed).
14. v1.6.0, package 5: no current document sends a review outside the project (5.1; planted, the sentence of v1.5.0);
   the setup script of the cloud environment in docs/claude/setup_claude_code.md installs the packages that setup.sh
   installs with apt (5.3; planted, a package removed from either); the rule of the next-build issues stands in both
   files of the rules, both review prompts end with the two texts, and the build prompt reads the issues in step 2 and
   closes them by its pull request (5.5; each planted removed); the analysis guide has a version line (5.6; planted,
   removed). Check k counts eleven checks for a plan at STOP A from v1.6.0 (D23).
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
    if field == "sociodemographic[].label":
        return text == "the name of the dimension" and all(d["label"] == d["name"] for d in word_defaults()["_dims"])
    if field == "twin_dimension":
        sp = golden()
        first2 = S.twin_dimension(sp) == (sp["sociodemographic"][0]["name"], "DEFAULT")
        swapped = dict(sp, sociodemographic=[sp["sociodemographic"][1], sp["sociodemographic"][0]])
        none_ = len(swapped["sociodemographic"][0]["categories"]) != 2 and S.twin_dimension(swapped) == (None, "DEFAULT")
        return text == "the first dimension when it has two categories, otherwise none" and first2 and none_
    if field == "outcomes[].denominator_definition":                           # v1.6.0, V29 (D10): optional, no default
        raw = yaml.safe_load(open(os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml"), encoding="utf-8"))
        return text == "none" and all("denominator_definition" not in o for o in S.with_defaults(raw)["outcomes"])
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
            elif field == "units.person":                                      # v1.4.0, W2
                raw = yaml.safe_load(open(os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml"), encoding="utf-8"))
                raw["units"] = {k_: v_ for k_, v_ in (raw.get("units") or {}).items() if k_ != "person"}
                want = S.unit_is_person(S.with_defaults(raw))
            elif field in ("mode", "rules.no_stratum_reaches_minn", "rules.outside_grid"):   # v1.4.0, J5
                raw = yaml.safe_load(open(os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml"), encoding="utf-8"))
                for k_ in ("mode", "rules", "rules_applied"):
                    raw.pop(k_, None)
                w_ = S.with_defaults(raw)
                want = w_["mode"] if field == "mode" else w_["rules"][field.split(".", 1)[1]]
            elif field == "design":                                            # v1.5.0, V25
                raw = yaml.safe_load(open(os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml"), encoding="utf-8"))
                raw.pop("design", None)
                want = S.with_defaults(raw)["design"]
            elif field == "outcomes[].case_from":                              # v1.5.0, V27 (D15)
                raw = yaml.safe_load(open(os.path.join(ROOT, "tests", "golden", "vt", "spec.yaml"), encoding="utf-8"))
                want = S.case_from(S.with_defaults(raw)["outcomes"][0])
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
    for f in WORDS + ("period.pooled", "twin_dimension", "mode", "rules.no_stratum_reaches_minn", "rules.outside_grid"):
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



def request_sections(text):
    """v1.4.0, J4: each "Request, section N" of the defaults table names a section of templates/request_fields.yaml
    that holds a field informing the row's field, or names it under describes. Returns the problems."""
    sys.path.insert(0, ROOT)
    from hub import request_template as RT
    src, fields = RT.load()
    secs = {}
    for s in src["parts"]:
        m = re.match(r"(\d+)\.", str(s["heading"]))
        if m:
            specs = [x.strip() for fd in fields if fd["part"] == s["heading"] for x in str(fd.get("spec") or "").split(",")]
            secs[int(m.group(1))] = set(specs) | set(s.get("describes") or [])
    probs, n = [], 0
    for m in re.finditer(r"^\| `([^`]+)` \|[^\n]*?Request, section (\d+)", defaults_section(text), re.M):
        n += 1
        field, nr = m.group(1), int(m.group(2))
        if field not in secs.get(nr, set()):
            probs.append(f"{field}: the table names section {nr} of the request, which "
                         + ("does not exist" if nr not in secs else "neither holds nor describes it"))
    return probs if n else ["no row names a section of the request"]


p3 = request_sections(how)
check("defaults: each section of the request that the table names holds or describes the field "
      "(templates/request_fields.yaml; clean control)", not p3, "; ".join(p3))
planted = re.sub(r"(\| `settings\.B` \|[^\n]*?Request, section )6", r"\g<1>7", how)
p4 = request_sections(planted)
check("defaults, planted error: settings.B pointed to section 7 of the request (the rules) is found",
      planted != how and any(x.startswith("settings.B:") for x in p4), "; ".join(p4))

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
PROJECT_FILES = {"", "HUB_changelog.md", "HUB_registry.md", "ESS_tabla_estratos_n_casos.csv"}   # v1.4.0, J1: under /mnt/project-files/


def current_documents():
    out = [os.path.join(ROOT, x) for x in ("README.md", "CLAUDE.md", "CHANGELOG.md", "docs/how_the_hub_works.md",
                                           "docs/scope.md", "docs/reproducing.md", "docs/licences.md",   # v1.4.0, J2
                                           "docs/reporting_rules.md", "docs/user_guide.md", "tests/golden/LICENSES.md",
                                           "hub/third_party/LICENSES.md", "tests/synthetic/data/README.md")]
    out += [os.path.join(ROOT, "tests", "golden", c, "README.md") for c in ("vt", "malmo", "ess", "s8", "pdf")]   # v1.1.0; pdf v1.5.0
    for d in ("docs/claude", "docs/maintenance", "templates"):
        out += [os.path.join(ROOT, d, f) for f in sorted(os.listdir(os.path.join(ROOT, d)))
                if f.endswith((".md", ".yaml", ".yml"))]                         # v1.4.0: not the Word template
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
        if t.startswith("/mnt/project-files/"):          # v1.4.0, J1: the files of a project of Claude Code
            if t[len("/mnt/project-files/"):] not in PROJECT_FILES:
                probs.append(f"{name}: names the project file {t}, which a project of Claude Code does not hold")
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
pl3 = path_problems("Read `/mnt/project-files/HUB_results.md`.", "planted")
check("paths, planted error: a document that names a project file of Claude Code other than the changelog, the "
      "registry and the ESS stratum table is found", len(pl3) == 1, "; ".join(pl3))
pl2 = path_problems("Johan pastes `docs/design/project_instructions.md`.", "planted")
check("paths, planted error: a document that names docs/design/project_instructions.md is found", len(pl2) == 1, "; ".join(pl2))

# ---- 4. the top level of the repository (v1.1.0, item 7) ----------------------------------------------------------------
TOP = {"hub", "engine", "profiles", "templates", "docs", "tests", "run_analysis.py", "setup.sh", "requirements.txt",
       "README.md", "CLAUDE.md", "LICENSE", "LICENSE-docs", "CHANGELOG.md", "CITATION.cff", ".zenodo.json", "VERSION", "MANIFEST.sha256",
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

# ---- 7. the pointers to the sections of the analysis guide (v1.4.0, F4 of the review of v1.3.0) ---------------------------
GUIDE = open(os.path.join(ROOT, "docs", "claude", "analysis_guide.md"), encoding="utf-8").read()
SECTIONS = {m.group(1): m.group(2).replace("`", "").strip() for m in re.finditer(r"(?m)^## (\d+)\. (.+)$", GUIDE)}


def pointer_problems(text, name, guide=False):
    """A pointer to a section of docs/claude/analysis_guide.md names its number and its title, section 8, "Reruns", and
    the two agree. In the guide every titled pointer is one to the guide; elsewhere the pointers that follow the path of
    the guide, which must carry the title."""
    out = []
    pat = r'section (\d+), "([^"]+)"' if guide else r'analysis_guide\.md`, section (\d+), "([^"]+)"'
    for m in re.finditer(pat, text):
        if SECTIONS.get(m.group(1)) != m.group(2):
            out.append(f"{name}: section {m.group(1)}, \"{m.group(2)}\", where section {m.group(1)} is "
                       f"\"{SECTIONS.get(m.group(1))}\"")
    if not guide:
        out += [f"{name}: {m.group(0)} without its title" for m in re.finditer(r'analysis_guide\.md`, section \d+(?!\d|, ")', text)]
    return out


pp = pointer_problems(GUIDE, "docs/claude/analysis_guide.md", guide=True)
for p_ in docs:
    if not p_.endswith("analysis_guide.md"):
        with open(p_, encoding="utf-8") as f:
            pp += pointer_problems(f.read(), os.path.relpath(p_, ROOT))
check(f"pointers: every pointer to a section of the analysis guide names its number and its title, and they agree "
      f"({len(SECTIONS)} sections; clean control)", not pp and len(SECTIONS) >= 8, "; ".join(pp[:4]))
p1 = pointer_problems('A rerun keeps its ID (section 7, "Reruns").', "planted", guide=True)
p2 = pointer_problems("(`docs/claude/analysis_guide.md`, section 8)", "planted")
check("pointers, planted errors: 'section 7, \"Reruns\"' (F4) and a pointer without its title are found",
      len(p1) == 1 and len(p2) == 1, "; ".join(p1 + p2))

# ---- 8. the authors of the hub (v1.4.0, J3) ----------------------------------------------------------------------------
import json  # noqa: E402


def author_problems(cff, zen, readme):
    """The authors of CITATION.cff, the creators of .zenodo.json and the Authors of the README name the same people, in
    the same order, with the same ORCID iDs."""
    a = [(x["family-names"], x["orcid"].rsplit("/", 1)[-1]) for x in cff["authors"]]
    z = [(x["name"].split(",")[0], x.get("orcid")) for x in zen["creators"]]
    sec = re.search(r"(?ms)^## Authors\n(.*?)(?=^## |\Z)", readme)
    r = re.findall(r"(\w+) \(ORCID (\d{4}-\d{4}-\d{4}-\d{3}[\dX])\)", sec.group(1) if sec else "")
    r = [(n, o) for n, o in r]
    rf = [(next((f for f, oo in a if oo == o), None), o) for _, o in r]
    return [] if a == z and rf == a else [f"CITATION.cff {a}, .zenodo.json {z}, README {r}"]


CFF = yaml.safe_load(open(os.path.join(ROOT, "CITATION.cff"), encoding="utf-8"))
ZEN = json.load(open(os.path.join(ROOT, ".zenodo.json"), encoding="utf-8"))
README = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
ap = author_problems(CFF, ZEN, README)
check(f"authors: CITATION.cff, .zenodo.json and the README name the same {len(CFF['authors'])} authors in the same order, "
      f"with their ORCID iDs (clean control)", not ap and len(CFF["authors"]) == 2, "; ".join(ap))
zen1 = copy.deepcopy(ZEN)
zen1["creators"] = zen1["creators"][:1]
check("authors, planted error: .zenodo.json without its second creator is found", len(author_problems(CFF, zen1, README)) == 1)

# ---- 9. the stress test runs in the golden job (v1.4.0, E5 of the review of v1.3.0) --------------------------------------
def golden_runs_stress(workflow):
    """The step of the job golden of the workflow tests that runs the tests runs them all, without --no-stress."""
    m = re.search(r"(?ms)^  golden:\n(.*?)(?=^  \w|\Z)", workflow)
    steps = re.findall(r"run: (bash tests/run_tests\.sh[^\n]*|python3? tests/run_tests\.py[^\n]*)", m.group(1) if m else "")
    return bool(steps) and all(" all" in s and "--no-stress" not in s for s in steps)


WF = open(os.path.join(ROOT, ".github", "workflows", "tests.yml"), encoding="utf-8").read()
check("stress: the golden job of .github/workflows/tests.yml runs every test, the stress test included (clean control)",
      golden_runs_stress(WF))
check("stress, planted error: the golden job with --no-stress is found",
      not golden_runs_stress(WF.replace("bash tests/run_tests.sh all", "bash tests/run_tests.sh all --no-stress")))

# ---- 10. CLAUDE.md and the project instructions share their rules (v1.4.0, J1) ----------------------------------------
def rules_section(text):
    """The section "Rules in every chat" of a text: from its heading to the next heading of the same level or the end."""
    m = re.search(r"^## Rules in every chat\n.*?(?=^## |\Z)", text, re.M | re.S)
    return m.group(0).strip() if m else None


def shared_problems(claude_md, instructions):
    a, b = rules_section(claude_md), rules_section(instructions)
    if a is None or b is None:
        return ["no section Rules in every chat in " + ("CLAUDE.md" if a is None else "docs/claude/project_instructions.md")]
    return [] if a == b else ["the section Rules in every chat of CLAUDE.md differs from that of "
                              "docs/claude/project_instructions.md"]


CMD = open(os.path.join(ROOT, "CLAUDE.md"), encoding="utf-8").read()
PI = open(os.path.join(ROOT, "docs", "claude", "project_instructions.md"), encoding="utf-8").read()
s0 = shared_problems(CMD, PI)
check(f"J1: CLAUDE.md and docs/claude/project_instructions.md share the section Rules in every chat word for word, and "
      f"the instructions fit the 16,000 characters of the project instructions of Claude Code ({len(PI)}; clean control)",
      not s0 and len(PI) <= 16000, "; ".join(s0))
s1 = shared_problems(CMD.replace("never merges into `main`", "never merges into `main` without asking", 1), PI)
s2 = shared_problems(CMD, PI.replace("- Data gate:", "- Data gate, as a rule:", 1))
check("J1, planted errors: a rule changed in CLAUDE.md, and one changed in the project instructions, are each found",
      bool(s1) and bool(s2), f"{s1} {s2}")

# ---- 11. the README names both modes, and the checklist pastes the project instructions (review of STOP B, v1.4.0) ----
def order_step3_problems(readme):
    """Item 7: step 3 of "How to order an analysis" names both modes and the review of the package."""
    m = re.search(r"\*\*How to order an analysis\.\*\*\n(?:.*\n)*?3\. (.*)", readme)
    if not m:
        return ["the README has no step 3 under How to order an analysis"]
    step = m.group(1)
    need = {"stop at exceptions": "the mode stop at exceptions", "stop at each step": "the mode stop at each step",
            "reviewed before you receive it": "the review of the package before the requester receives it"}
    return [f"step 3 of the README does not name {w}" for k, w in need.items() if k not in step.lower()]


def paste_step_problems(template):
    """Item 8: a step of the release checklist pastes docs/claude/project_instructions.md at the tag into the hub
    project, and the build chat checks it."""
    for line in re.split(r"\n(?=\d+\. )", template):
        if ("`docs/claude/project_instructions.md`" in line and "paste" in line.lower() and "at the tag" in line
                and "instructions of the hub project" in line and "build chat checks" in line):
            return []
    return ["the release checklist has no step that pastes docs/claude/project_instructions.md at the tag into the "
            "instructions of the hub project, checked by the build chat"]


RCL = open(os.path.join(ROOT, "docs", "maintenance", "release_checklist.md"), encoding="utf-8").read()
o0, k0 = order_step3_problems(README), paste_step_problems(RCL)
check("review of STOP B, items 7 and 8: step 3 of the README names both modes and the review of the package, and the "
      "template of the release checklist has the step that pastes the project instructions at the tag (clean controls)",
      not o0 and not k0, "; ".join(o0 + k0))
m3 = re.search(r"(?m)^3\. .*$", README)
o1 = order_step3_problems(README.replace(m3.group(0), "3. You approve the data report and the draft specification, and "
                                                      "receive the package.", 1))
m4 = re.search(r"(?m)^4\. If `docs/claude/project_instructions\.md` changed(?:.*\n)*?(?=^5\. )", RCL)
k1 = paste_step_problems(RCL.replace(m4.group(0), "", 1)) if m4 else ["no step 4 found to remove"]
check("review of STOP B, items 7 and 8, planted errors: step 3 of the first STOP B (one mode, no review) and the template "
      "without the step of the paste are each found",
      len(o1) == 3 and k1 == ["the release checklist has no step that pastes docs/claude/project_instructions.md at the tag "
                              "into the instructions of the hub project, checked by the build chat"], f"{o1} {k1}")

# ---- 12. v1.5.0: items f, g, i, j and k ---------------------------------------------------------------------------------
def readf(*parts):
    return open(os.path.join(ROOT, *parts), encoding="utf-8").read()


# 12a. the records of the stops
stops = ["docs/releases/v1.5.0_task.md", "docs/releases/v1.5.0_stop_a.md", "docs/releases/v1.5.0_stop_b.md"]
check("j: the task, the plan of STOP A and the report of STOP B under docs/releases/ are records outside the manifest "
      "(clean control), and a file of that name outside docs/releases/ is listed (planted)",
      all(manifest.is_record(x) for x in stops) and not manifest.is_record("docs/v1.5.0_task.md"))


# 12b. the sections of the request named in the documents (g)
def request_section_keys():
    """{number: set of keys} of the numbered sections of templates/request_fields.yaml."""
    data = yaml.safe_load(readf("templates", "request_fields.yaml"))
    out = {}
    for part in data["parts"]:
        m = re.match(r"(\d+)\. ", part.get("heading", ""))
        if m:
            keys = set()
            for row in part.get("rows", []) or []:
                keys.add(row.get("key"))
            out[int(m.group(1))] = keys
    return out


def request_pointer_problems(text, name, sections):
    probs = []
    text = re.sub(r"[ \t]*\n[ \t]*#[ \t]*", " ", text)          # a comment of the YAML template continued on the next line
    for m in re.finditer(r"[Ss]ection (\d+) of the\s+request", text):
        n = int(m.group(1))
        line = text[max(0, m.start() - 120):m.end() + 40]
        if n not in sections:
            probs.append(f"{name}: section {n} of the request does not exist")
        elif re.search(r"chooses how|how the analysis chat stops|exceptions \| steps", line) and "analysis.mode" not in sections[n]:
            probs.append(f"{name}: section {n} of the request does not choose the mode (analysis.mode)")
    return probs


RSEC = request_section_keys()
g0 = []
for path in current_documents():
    g0 += request_pointer_problems(open(path, encoding="utf-8").read(), os.path.relpath(path, ROOT), RSEC)
g1 = request_pointer_problems("**The mode.** Section 1 of the request chooses how the assistant stops:", "planted", RSEC)
g1 += request_pointer_problems(readf("templates", "spec_template.yaml").replace(
    "how the analysis chat stops, from section 2 of the", "how the analysis chat stops, from section 1 of the", 1),
    "planted, the template", RSEC)
check("g: every 'section <n> of the request' of the current documents names a section of the request, and the one "
      "that chooses the mode holds analysis.mode (clean control)", not g0, "; ".join(g0))
check("g, planted errors: 'Section 1 of the request chooses how the assistant stops' (the user guide) and 'from "
      "section 1 of the request' beside the mode (the specification template) are each found", len(g1) == 2, "; ".join(g1))

# 12c. the diagram (i.1)
SVG = os.path.join(ROOT, "docs", "figures", "hub_overview.svg")
SVG_WORDS = ["Analysis chat", "Build chat", "Review chat", "Requester", "Maintainer", "Route A", "Routes B and C",
             "GitHub", "smaihda-hub", "smaihda"]


def svg_problems(svg):
    probs = []
    if not re.search(r"<title[^>]*>[^<]+</title>", svg):
        probs.append("the diagram has no <title>")
    texts = " ".join(re.findall(r"<text[^>]*>([^<]*)</text>", svg))
    if not texts:
        probs.append("the diagram keeps no text in <text> elements")
    probs += [f"the text of the diagram does not name {w}" for w in SVG_WORDS if w not in texts]
    return probs


def image_link_problems(text, name, base):
    links = re.findall(r"!\[([^\]]*)\]\(([^)]*hub_overview\.svg)\)", text)
    if not links:
        return [f"{name} does not show docs/figures/hub_overview.svg"]
    probs = []
    for alt, target in links:
        if not alt.strip():
            probs.append(f"{name}: the image link has no alt text")
        if target.startswith(("/", "http")) or not os.path.exists(os.path.normpath(os.path.join(base, target))):
            probs.append(f"{name}: the image link {target} is not a relative path to the file")
    if "How the parts fit together" not in text:
        probs.append(f"{name} has no heading How the parts fit together")
    return probs


svg = open(SVG, encoding="utf-8").read() if os.path.exists(SVG) else ""
MREADME = readf("docs", "maintenance", "README.md")
i0 = (svg_problems(svg) if svg else ["docs/figures/hub_overview.svg does not exist"])
i0 += image_link_problems(README, "README.md", ROOT)
i0 += image_link_problems(MREADME, "docs/maintenance/README.md", os.path.join(ROOT, "docs", "maintenance"))
check("i.1: the diagram has a <title>, its text in <text> elements naming the kinds of chat, the roles and the routes, "
      "and README.md and docs/maintenance/README.md show it with a relative link and an alt text (clean control)",
      not i0, "; ".join(i0))
i1 = svg_problems(svg.replace(">Maintainer<", "><"))
i2 = image_link_problems(re.sub(r"!\[[^\]]*\]\((docs/figures/hub_overview\.svg)\)", r"![](\1)", README), "planted", ROOT)
i3 = svg_problems(re.sub(r"<text[^>]*>[^<]*</text>", '<path d="M0 0"/>', svg))
check("i.1, planted errors: a role missing from the diagram, an empty alt text, and the text as paths are each found",
      i1 == ["the text of the diagram does not name Maintainer"] and i2 == ["planted: the image link has no alt text"]
      and "the diagram keeps no text in <text> elements" in i3, f"{i1} {i2} {i3[:1]}")


# 12d. the table of mistakes (i.2)
def mistakes_problems(text, checklist):
    m = re.search(r"^## When something goes wrong\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        return ["docs/maintenance/README.md has no section When something goes wrong"]
    rows = [r for r in m.group(1).splitlines() if r.startswith("| ") and not r.startswith("| The mistake")]
    probs = [] if len(rows) == 13 else [f"the table of mistakes has {len(rows)} rows, not 13"]
    rec = [r for r in rows if r.startswith("| A record of an earlier round in the tag |")]
    if not rec or not all(w in rec[0] for w in ("--tested", "_checklist.md", "_stop_b.md", "names another tested commit",
                                                 "makes the tested commit again")):
        probs.append("the table of mistakes has no row for a record of an earlier round in the tag")
    heads = set(re.findall(r"^## (.+)$", checklist, re.M))
    for sec in re.findall(r'release checklist, "([^"]+)"', m.group(1)):
        if sec not in heads:
            probs.append(f"the table of mistakes points to a missing section of the release checklist: {sec}")
    return probs


m0 = mistakes_problems(MREADME, RCL)
m1 = mistakes_problems(MREADME.replace('(release checklist, "After the release")', '(release checklist, "Publishing")'), RCL)
check("i.2: the table When something goes wrong has its thirteen rows, among them a record of an earlier round in the "
      "tag (round 2 of the review of STOP B of v1.5.0, R1), and each pointer names a section of the release checklist "
      "(clean control)", not m0, "; ".join(m0))
m2 = mistakes_problems(re.sub(r"^\| A record of an earlier round in the tag \|.*\n", "", MREADME, flags=re.M), RCL)
check("R1, planted error: the table of mistakes without the row of a record of an earlier round in the tag is found",
      "the table of mistakes has no row for a record of an earlier round in the tag" in m2, "; ".join(m2))
check("i.2, planted error: a pointer to a missing section of the release checklist is found",
      m1 == ["the table of mistakes points to a missing section of the release checklist: Publishing"], "; ".join(m1))

# 12e. the glossary (i.4)
GLOSSARY_WORDS = ["stratum", "masked cell", "request", "source profile", "specification", "lock", "stage 1 and stage 2",
                  "data report", "locked results", "key", "package", "STOP", "release in force", "workflow",
                  "golden test", "data gate", "route (A, B, C)", "mode (exceptions, steps)", "requester", "maintainer",
                  "repository", "main", "branch", "commit", "SHA", "pull request", "merge commit", "tag", "release",
                  "assets", "Actions", "raw file", "issue"]


def glossary_problems(text):
    m = re.search(r"^## (?:\d+\. )?Words used here\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        return ["docs/user_guide.md has no section Words used here"]
    terms = re.findall(r"^- \*\*(.+?)\*\*:", m.group(1), re.M)
    return [f"Words used here has no line for {w}" for w in GLOSSARY_WORDS if terms.count(w) != 1]


UG = readf("docs", "user_guide.md")
w0 = glossary_problems(UG)
w1 = glossary_problems(re.sub(r"^- \*\*data gate\*\*:.*\n", "", UG, flags=re.M))
check("i.4: Words used here has one line for each word of item i.4 (clean control)", not w0, "; ".join(w0))
check("i.4, planted error: the line of 'data gate' removed is found", w1 == ["Words used here has no line for data gate"],
      "; ".join(w1))


# 12f. how a chat starts and where the stops are (j)
def reads_itself_problems(text, name):
    probs = []
    if not re.search(r"reads its prompt itself", text):
        probs.append(f"{name} does not say that a chat reads its prompt itself")
    if "fallback" not in text:
        probs.append(f"{name} does not give pasting as the fallback")
    return probs


BP = readf("docs", "maintenance", "build_prompt.md")
RP = readf("docs", "maintenance", "review_prompt.md")
ARP = readf("docs", "maintenance", "analysis_review_prompt.md")
j0 = (reads_itself_problems(PI, "docs/claude/project_instructions.md") + reads_itself_problems(CMD, "CLAUDE.md")
      + reads_itself_problems(MREADME, "docs/maintenance/README.md"))


def stop_files_problems(bp, rp, rcl):
    probs = []
    if not ("`docs/releases/v<version>_task.md`" in bp and "`docs/releases/v<version>_stop_a.md`" in bp
            and "Nothing else is committed before the approval" in bp):
        probs.append("the build prompt does not commit the task and the plan at STOP A")
    if "At STOP A and at STOP B, clone the branch under review" not in rp:
        probs.append("the setup of the review prompt does not clone the branch at STOP A")
    c2 = re.search(r"^2\. The diff from the last release.*$", rp, re.M)
    if not c2 or "report of STOP B" not in c2.group(0):
        probs.append("check 2 of the review prompt does not name the report of STOP B")
    s3 = re.search(r"^3\. \*\*The checklist commit, the head of the branch\.\*\*.*$", rcl, re.M)
    if not s3 or "report of STOP B" not in s3.group(0):
        probs.append("step 3 of the release checklist does not name the report of STOP B")
    return probs


def version_line_problems(texts):
    return [f"{n} has no version line" for n, t in texts.items() if not re.search(r"^Version \d+\.\d+ \(", t, re.M)]


j0 += stop_files_problems(BP, RP, RCL)
j0 += version_line_problems({"build_prompt.md": BP, "review_prompt.md": RP, "analysis_review_prompt.md": ARP})
check("j: the project instructions, CLAUDE.md and docs/maintenance/README.md say that a chat reads its prompt itself, "
      "with pasting as the fallback; the build prompt commits the task and the plan at STOP A; the review prompt clones "
      "the branch at STOP A; check 2 and step 3 of the release checklist name the report of STOP B; each prompt has its "
      "version line (clean control)", not j0, "; ".join(j0))
pi_paste = PI.replace("The chat reads its prompt itself from the repository", "The maintainer pastes the prompt", 1)
pl = {
    "a project instruction that names only pasting": reads_itself_problems(pi_paste.replace("fallback", "alternative"), "planted"),
    "a build prompt without the commit at STOP A": stop_files_problems(BP.replace("Nothing else is committed before the approval", "", 1), RP, RCL),
    "a review prompt whose setup does not clone at STOP A": stop_files_problems(BP, RP.replace("At STOP A and at STOP B, clone", "Clone", 1), RCL),
    "a check 2 without the report of STOP B": stop_files_problems(BP, RP.replace("only in the checklist, the report of STOP B (`docs/releases/v<version>_stop_b.md`) and the build log", "only in the checklist and the build log", 1), RCL),
    "a step 3 of the release checklist without it": stop_files_problems(BP, RP, RCL.replace(", the report of STOP B `docs/releases/v<version>_stop_b.md`", "", 1)),
    "a prompt without its version line": version_line_problems({"review_prompt.md": re.sub(r"^Version \d+\.\d+ \(", "Revision (", RP, flags=re.M)}),
}
check("j, planted errors: " + ", ".join(pl) + " are each found", all(len(v) >= 1 for v in pl.values()),
      {k: v for k, v in pl.items() if not v})


# 12g. the checks for a plan at STOP A (k)
def stop_a_checks_problems(rp):
    m = re.search(r"^## Checks for a plan at STOP A\n(.*?)(?=^## |\Z)", rp, re.M | re.S)
    if not m:
        return ["the review prompt has no section Checks for a plan at STOP A"]
    n = len(re.findall(r"^\d+\. ", m.group(1), re.M))
    return [] if n == 11 else [f"Checks for a plan at STOP A holds {n} checks, not 11"]   # 8, and 9 to 11 from v1.6.0 (D23)


k0 = stop_a_checks_problems(RP)
k1 = stop_a_checks_problems(re.sub(r"^## Checks for a plan at STOP A\n.*?(?=^## )", "", RP, flags=re.M | re.S))
check("k: the review prompt has the section Checks for a plan at STOP A with its eleven checks (clean control)",
      not k0, "; ".join(k0))
check("k, planted error: the review prompt without the section is found",
      k1 == ["the review prompt has no section Checks for a plan at STOP A"], "; ".join(k1))


# 12h. the check of the tested commit in step 1 of the release checklist (f), and the rule of round 2 of the review of
# STOP B of v1.5.0 (R1) in the release checklist, the build prompt and the review prompt
RULE_R1 = ("A tested commit made again after a review starts from the head of the earlier round and leaves out its "
           "checklist and its report of STOP B; `python -m hub.manifest --tested` finds either.")
def tested_step_problems(rcl):
    s1 = re.search(r"^1\. \*\*The tested commit\*\*.*$", rcl, re.M)
    step = s1.group(0) if s1 else ""
    probs = []
    if "python -m hub.manifest --tested <tested commit>" not in step:
        probs.append("step 1 of the release checklist does not run the check of the tested commit")
    if "updates the date of its entry" not in step:
        probs.append("step 1 of the release checklist does not update the date of a tested commit made again")
    if RULE_R1 not in step or "no filled checklist and no report of STOP B of its own version" not in step:
        probs.append("step 1 of the release checklist does not leave out the checklist and the report of STOP B of the "
                     "earlier round")
    return probs


f0 = tested_step_problems(RCL)
f1 = tested_step_problems(RCL.replace("`python -m hub.manifest --tested <tested commit>`", "the check", 1)
                          .replace("updates the date of its entry", "keeps its entry", 1))
check("f: step 1 of the release checklist runs python -m hub.manifest --tested and updates the date of the CHANGELOG.md "
      "entry of a tested commit made again (clean control)", not f0, "; ".join(f0))
check("f, planted errors: the step without the check, and without the update of the date, are each found",
      len(f1) == 2, "; ".join(f1))
f2 = tested_step_problems(RCL.replace(" " + RULE_R1, "", 1))
check("R1, planted error: step 1 of the release checklist without the rule of a tested commit made again is found",
      f2 == ["step 1 of the release checklist does not leave out the checklist and the report of STOP B of the earlier "
             "round"], "; ".join(f2))


def r1_prompt_problems(bp, rp):
    """R1: release step 1 of the build prompt holds the rule and its version line names it; check 4 of the review prompt
    names the report of STOP B and its version line names it."""
    probs = []
    s1 = re.search(r"^1\. \*\*The tested commit and its two runs\.\*\*.*$", bp, re.M)
    if not s1 or RULE_R1 not in s1.group(0) or "no filled checklist and no report of STOP B" not in s1.group(0):
        probs.append("release step 1 of the build prompt does not hold the rule of a tested commit made again")
    vl = re.search(r"^Version \d+\.\d+ \(.*$", bp, re.M)
    if not vl or "leaves out the checklist and the report of STOP B" not in vl.group(0):
        probs.append("the version line of the build prompt does not name the rule")
    c4 = re.search(r"^## Checks for a report at STOP B\n(?:.*\n)*?^4\. .*$", rp, re.M)
    if not c4 or "no filled checklist and no report of STOP B of its own version" not in c4.group(0).splitlines()[-1]:
        probs.append("check 4 of the review prompt does not name the report of STOP B")
    vl = re.search(r"^Version \d+\.\d+ \(.*$", rp, re.M)
    if not vl or "check 4: no report of STOP B" not in vl.group(0):
        probs.append("the version line of the review prompt does not name the change of check 4")
    return probs


r0 = r1_prompt_problems(BP, RP)
check("R1: release step 1 of the build prompt holds the rule, check 4 of the review prompt names the report of STOP B, "
      "and the version line of each names the change (clean control)", not r0, "; ".join(r0))
r1 = r1_prompt_problems(BP.replace(" " + RULE_R1, "", 1).replace("leaves out the checklist and the report of STOP B", "", 1),
                        RP.replace("no filled checklist and no report of STOP B of its own version", "no filled checklist "
                                   "of its own version", 1).replace("check 4: no report of STOP B", "", 1))
check("R1, planted errors: the rule removed from the build prompt and from its version line, and the report of STOP B "
      "removed from check 4 of the review prompt and from its version line, are each found", len(r1) == 4, "; ".join(r1))

# ---- 13. v1.6.0, package 4: the help of the request and the regions ----------------------------------------------------
REQ_FIELDS = yaml.safe_load(open(os.path.join(ROOT, "templates", "request_fields.yaml"), encoding="utf-8"))
PDF_POINTS = {                                   # 4.2 (chat 2, d; #9 l; comment 1 of #9): what the request needs of a PDF
    "data.publisher": ("the publisher of the article, not the journal",),
    "data.dataset": ("the table and the article", "without a semicolon"),
    "data.pdf_page": ("counted from the first page of the file",),
    "data.pdf_total": ("where the total stands in the publication",),
    "data.extract_date": ("the date the PDF was downloaded", "printed in its margin"),
}
TWO_LEVEL_ONLY = ("figures.examples", "figures.order", "area.group", "twin_dimension")   # 4.7 (D15)


def request_helps(req):
    return {f["key"]: f.get("help") or "" for part in req["parts"] for f in part.get("rows", [])
            if isinstance(f, dict) and "key" in f}


def pdf_help_problems(req):
    h = request_helps(req)
    return [f"{k}: the help does not say '{w}'" for k, ws in PDF_POINTS.items() for w in ws if w not in h.get(k, "")]


def two_level_problems(req):
    h = request_helps(req)
    return [f"{k}: the help does not begin 'Design two_level only.'" for k in TWO_LEVEL_ONLY
            if not h.get(k, "").startswith("Design two_level only.")]


def planted_help(req, key, old, new):
    r = copy.deepcopy(req)
    for part in r["parts"]:
        for f in part.get("rows", []):
            if isinstance(f, dict) and f.get("key") == key:
                f["help"] = f["help"].replace(old, new, 1)
    return r


hp = pdf_help_problems(REQ_FIELDS)
check(f"v1.6.0 (4.2): the help of the fields of a published PDF names what the request needs, the publisher of the "
      f"article, the table and the article without a semicolon, the page of the file, where the total stands and the "
      f"date the PDF was downloaded ({sum(len(w) for w in PDF_POINTS.values())} points; clean control)", not hp,
      "; ".join(hp))
hp1 = pdf_help_problems(planted_help(REQ_FIELDS, "data.publisher", ", not the journal", ""))
hp2 = pdf_help_problems(planted_help(REQ_FIELDS, "data.pdf_page", ", counted from the first page of the file", ""))
check("v1.6.0 (4.2), planted errors: the help of the publisher without 'not the journal', and of the page without "
      "'counted from the first page of the file', are each found", len(hp1) == 1 and len(hp2) == 1,
      "; ".join(hp1 + hp2))
tp = two_level_problems(REQ_FIELDS)
check("v1.6.0 (4.7): the help of the four fields of Appendix B that apply only in design two_level (example areas, the "
      "order of categories, the group of areas to colour, the dimension of the pair) says so (clean control)", not tp,
      "; ".join(tp))
tp1 = two_level_problems(planted_help(REQ_FIELDS, "area.group", "Design two_level only.", ""))
check("v1.6.0 (4.7), planted error: the help of the group of areas to colour without 'Design two_level only.' is found",
      len(tp1) == 1, "; ".join(tp1))

REGIONS = yaml.safe_load(open(os.path.join(ROOT, "templates", "se_regions.yaml"), encoding="utf-8"))


def region_problems(regions, specs):
    """4.5 (D12): 21 regions with unique codes and letters, equal to area.categories of each golden specification."""
    rows = regions["regions"]
    probs = []
    if len(rows) != 21:
        probs.append(f"{len(rows)} regions, not 21")
    for fld in ("code", "short", "label"):
        vals = [r[fld] for r in rows]
        dup = sorted({str(v) for v in vals if vals.count(v) > 1})
        if dup:
            probs.append(f"the {fld} {', '.join(dup)} given twice")
    if not regions.get("source"):
        probs.append("no source of the identifiers")
    want = [(r["label"], r["code"], r["short"]) for r in rows]
    for name, sp in specs.items():
        got = [(c["label"], c["code"], c["short"]) for c in sp["area"]["categories"]]
        if got != want:
            probs.append(f"{name}: area.categories differ from the list ({sorted(set(got) ^ set(want))[:2]})")
    return probs


GOLDEN_REGION_SPECS = {n: yaml.safe_load(open(os.path.join(ROOT, "tests", "golden", "pdf", "specs", n), encoding="utf-8"))
                       for n in ("bmc_table5.yaml", "bmj_table2.yaml")}
rg = region_problems(REGIONS, GOLDEN_REGION_SPECS)
check("v1.6.0 (4.5): templates/se_regions.yaml holds the 21 Swedish regions with unique county codes and letters and the "
      "source of these identifiers, equal to area.categories of the golden BMC Table 5 and BMJ Table 2 specifications "
      "(clean control)", not rg, "; ".join(rg))
r_dup = copy.deepcopy(REGIONS)
r_dup["regions"][3]["code"] = r_dup["regions"][2]["code"]
r_let = copy.deepcopy(REGIONS)
r_let["regions"][9]["short"] = "L"
rg1, rg2 = region_problems(r_dup, {}), region_problems(r_let, GOLDEN_REGION_SPECS)
check("v1.6.0 (4.5), planted errors: a county code given twice, and a letter changed (Skåne as L), are each found",
      any("given twice" in x for x in rg1) and len(rg2) == 2 and all("differ" in x for x in rg2), "; ".join(rg1 + rg2))

# ---- 14. v1.6.0, package 5: the documents and the way of working ---------------------------------------------------------
SETUP_CC = readf("docs", "claude", "setup_claude_code.md")
SETUP_SH = readf("setup.sh")
OUTSIDE_DOCS = {"CLAUDE.md": CMD, "docs/claude/project_instructions.md": PI, "docs/claude/setup_claude_code.md": SETUP_CC,
                "docs/maintenance/README.md": MREADME, "docs/claude/analysis_guide.md": GUIDE,
                "docs/maintenance/review_prompt.md": RP, "docs/maintenance/analysis_review_prompt.md": ARP,
                "docs/user_guide.md": UG}


def outside_problems(texts):
    """5.1 (#9 i): a review runs in a thread of the project; a document that sends it outside the project is found."""
    return [f"{n}: '{m.group(0)}'" for n, t in texts.items()
            for m in re.finditer(r"[^.\n]*\boutside the project\b[^.\n]*", t)]


o0 = outside_problems(OUTSIDE_DOCS)
o1 = outside_problems({"planted": "- **A review** is a session of its own outside the project, which took no part in the "
                                  "work."})
check("v1.6.0 (5.1): no current document sends a review outside the project (clean control), and the sentence of v1.5.0, "
      "planted, is found", not o0 and len(o1) == 1, "; ".join(o0 + o1)[:400])


def apt_packages(text):
    """The packages of every apt-get install of a text, in order of appearance, as a set."""
    out = set()
    for m in re.finditer(r"apt-get install[^\n]*?--no-install-recommends ([^\n]+)", text):
        out |= {w for w in m.group(1).split() if re.fullmatch(r"[a-z0-9][a-z0-9.+-]+", w)}
    return out


def setup_script_problems(doc, sh):
    """5.3 (R6): the setup script of the cloud environment installs the packages that setup.sh installs with apt."""
    a, b = apt_packages(doc), apt_packages(sh)
    return [] if a and a == b else [f"the setup script of the environment installs {sorted(a)}, setup.sh {sorted(b)}"]


e0 = setup_script_problems(SETUP_CC, SETUP_SH)
e1 = setup_script_problems(SETUP_CC.replace(" fonts-crosextra-carlito", "", 1), SETUP_SH)
e2 = setup_script_problems(SETUP_CC, SETUP_SH.replace(" poppler-utils", "", 1))
check(f"v1.6.0 (5.3): the setup script of the cloud environment in docs/claude/setup_claude_code.md installs the packages "
      f"that setup.sh installs ({', '.join(sorted(apt_packages(SETUP_SH)))}) (clean control)", not e0, "; ".join(e0))
check("v1.6.0 (5.3), planted errors: a package removed from the setup script of the environment, and one removed from "
      "setup.sh, are each found", len(e1) == 1 and len(e2) == 1, "; ".join(e1 + e2))

TWO_TEXTS = ("1. **The reply**", "2. **The proposals for the next build**", "label `next-build`")


def issue_rule_problems(cmd, pi, rp, arp, bp):
    """5.5 (#9 m and n; D16; R11): the rule of the next-build issues in both files of the rules, the two texts in the end
    of both review prompts, the issues read in step 2 of the build prompt and closed by its pull request."""
    probs = []
    for n, t in (("CLAUDE.md", cmd), ("docs/claude/project_instructions.md", pi)):
        r = rules_section(t) or ""
        if "label `next-build`" not in r or "gives the text to Johan, who files it" not in r:
            probs.append(f"{n}: the rules do not hold the next-build issue")
    for n, t in (("review_prompt.md", rp), ("analysis_review_prompt.md", arp)):
        m = re.search(r"^## End of the review\n(.*?)(?=^## |\Z)", t, re.M | re.S)
        if not m or not all(w in m.group(1) for w in TWO_TEXTS):
            probs.append(f"{n}: the end of the review does not give the two texts")
    st2 = re.search(r"^2\. Read in this order:.*$", bp, re.M)
    if not st2 or "labelled `next-build`" not in st2.group(0):
        probs.append("build prompt: step 2 does not read the open next-build issues")
    if "\"Closes #n\"" not in bp:
        probs.append("build prompt: the pull request does not close the next-build issues")
    return probs


i0 = issue_rule_problems(CMD, PI, RP, ARP, BP)
pl5 = {
    "the rule removed from CLAUDE.md": issue_rule_problems(CMD.replace("label `next-build`", "label", 1), PI, RP, ARP, BP),
    "the rule removed from the project instructions": issue_rule_problems(CMD, PI.replace("gives the text to Johan, who "
                                                                                          "files it", "", 1), RP, ARP, BP),
    "the second text removed from the review prompt": issue_rule_problems(CMD, PI, RP.replace(
        "2. **The proposals for the next build**", "2. The rest", 1), ARP, BP),
    "the second text removed from the analysis review prompt": issue_rule_problems(CMD, PI, RP, ARP.replace(
        "2. **The proposals for the next build**", "2. The rest", 1), BP),
    "the issues removed from step 2 of the build prompt": issue_rule_problems(CMD, PI, RP, ARP, BP.replace(
        "labelled `next-build`", "", 1)),
}
check("v1.6.0 (5.5): the rule of the next-build issues stands in both files of the rules, both review prompts end with "
      "the two texts, and the build prompt reads the issues in step 2 and closes them by its pull request (clean control)",
      not i0, "; ".join(i0))
check("v1.6.0 (5.5), planted errors: " + ", ".join(pl5) + " are each found", all(len(v) == 1 for v in pl5.values()),
      {k: v for k, v in pl5.items() if len(v) != 1})
g0 = version_line_problems({"analysis_guide.md": GUIDE})
g1_ = version_line_problems({"analysis_guide.md": re.sub(r"^Version \d+\.\d+ \(", "Revision (", GUIDE, flags=re.M)})
check("v1.6.0 (5.6): the analysis guide has a version line of the form of the prompts (clean control), and a guide without "
      "it, planted, is found", not g0 and len(g1_) == 1, "; ".join(g0 + g1_))

n_ok = sum(ok for _, ok, _ in results)
for name, ok, d in results:
    print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + str(d) if (d and not ok) else ''}")
print(f"unit/test_docs: {n_ok} of {len(results)} checks passed")
sys.exit(0 if n_ok == len(results) else 1)
