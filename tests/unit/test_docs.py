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
    out += [os.path.join(ROOT, "tests", "golden", c, "README.md") for c in ("vt", "malmo", "ess", "s8")]   # v1.1.0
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

n_ok = sum(ok for _, ok, _ in results)
for name, ok, d in results:
    print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + str(d) if (d and not ok) else ''}")
print(f"unit/test_docs: {n_ok} of {len(results)} checks passed")
sys.exit(0 if n_ok == len(results) else 1)
