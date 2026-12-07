"""The workflows of GitHub Actions (v1.4.0, E7 of the review of v1.3.0).

.github/workflows/release_assets.yml has the permission contents: write, and while the repository has no rulesets
(docs/maintenance/github_settings.md) only its own lines keep its token from main and the tags. This test checks them:
  1. release_assets.yml is started only by a published release (on: release: types: [published]); it uses no action
     but actions/checkout, pinned to the full SHA of v7.0.1 (PIN below), without kept credentials; its permissions are
     contents: write at the top and nothing at the level of the job; its commands never push, tag, call the API of
     GitHub directly, or create, edit or delete a release, and attach nothing with --clobber.
  2. Every other workflow has read permissions only.
  3. The two steps of release_assets.yml, run with bash and a stand-in for gh on a folder that holds a tagged commit:
     notes stored by the web form (CRLF, no final newline) pass, and the three files are attached; run again, the files
     already attached are compared and not attached again; notes that differ, a file attached that differs from the
     file of the commit, and a tag with no notes file each stop the step with exit 1, and nothing is replaced.
     The stand-in writes the names of the attached files one at a time, each flushed and followed by a pause, and stops
     with exit 141 on a broken pipe, as gh may when its reader closes the pipe early; it refuses to attach a name
     already attached, as gh release upload without --clobber does.
  4. No command of a workflow pipes its output into a reader that stops early (grep -q, --quiet or --silent, grep -m
     or -l, head): under pipefail the writer can then fail with a broken pipe, and the condition is false although the
     line was found (review of STOP B of v1.4.0, item 9).
  5. tests.yml runs only where it is needed (v1.6.0, D20, the minutes of GitHub Actions): its triggers are a push to
     main or of a tag v*, a pull request and a dispatch; its conditions, evaluated for a push to main, to another branch
     and of a tag, a pull request and a dispatch, run the job fast on a pull request and a push to main only, and the job
     golden on a tag and a dispatch only; its concurrency stops an older run of a pull request and no other run.
Planted errors, each against the file itself as the clean control: a push trigger added, the checkout pinned to the tag
@v4, a second action, a git push, permissions at the level of the job, and contents: write in tests.yml; the line of
release_assets.yml of the first STOP B of v1.4.0 (gh release view piped into grep -qxF), and | head -1 in tests.yml,
are each found by 4; in tests.yml, a push of every branch, the condition of fast of v1.5.0 (which runs it on a
dispatch) and cancel-in-progress for every event are each found by 5; and the second step with that line, run on a release with the three files attached, takes a file
attached for missing and stops when gh refuses to attach it again (the race of item 9, reproduced by the stand-in).
Run: python tests/unit/test_workflows.py
"""
import copy
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from types import SimpleNamespace

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WF = os.path.join(ROOT, ".github", "workflows")
RELEASE = os.path.join(WF, "release_assets.yml")
PIN = "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"            # v7.0.1
FORBIDDEN = [(r"\bgit\s+push\b", "git push"), (r"\bgit\s+tag\b", "git tag"),
             (r"\bgh\s+release\s+(create|edit|delete)\b", "gh release create, edit or delete"),
             (r"\bgh\s+api\b", "gh api"), (r"--clobber", "--clobber"), (r"\b(curl|wget)\b", "curl or wget")]
OLD_LINE = """            if gh release view "$TAG" --json assets --jq '.assets[].name' | grep -qxF "$f"; then"""
NEW_LINES = ("""            names=$(gh release view "$TAG" --json assets --jq '.assets[].name')\n"""
             """            if grep -qxF "$f" <<< "$names"; then""")
EARLY = re.compile(r"(?<!\|)\|(?!\|)[ \t]*(?:\\\n[ \t]*)?(?P<cmd>(?:grep|egrep|fgrep|head)\b[^\n;&|)]*)")
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def triggers(wf):
    """The triggers of a workflow; PyYAML reads the key on as True."""
    return wf.get("on", wf.get(True))


def release_problems(wf):
    """The problems of release_assets.yml, parsed."""
    p = []
    if triggers(wf) != {"release": {"types": ["published"]}}:
        p.append(f"trigger: {triggers(wf)!r}, not only a published release")
    if wf.get("permissions") != {"contents": "write"}:
        p.append(f"permissions: {wf.get('permissions')!r}, not contents: write alone")
    for jn, job in (wf.get("jobs") or {}).items():
        if "permissions" in job:
            p.append(f"job {jn}: permissions at the level of the job ({job['permissions']!r})")
        for st in job.get("steps") or []:
            if "uses" in st:
                u = str(st["uses"])
                if not u.startswith("actions/checkout@"):
                    p.append(f"job {jn}: the action {u}, other than actions/checkout")
                elif not re.fullmatch(r"actions/checkout@[0-9a-f]{40}", u):
                    p.append(f"job {jn}: {u} is not pinned to a full commit SHA")
                elif u != PIN:
                    p.append(f"job {jn}: {u} is not the pinned commit of v7.0.1")
                if (st.get("with") or {}).get("persist-credentials") is not False:
                    p.append(f"job {jn}: actions/checkout keeps its credentials (persist-credentials not false)")
            for pat, what in FORBIDDEN:
                if re.search(pat, str(st.get("run") or "")):
                    p.append(f"job {jn}, step {st.get('name', '?')!r}: {what}")
    return p


def early_reader(cmd):
    """True if the command stops reading before the end of its input: grep -q, --quiet or --silent, grep -m or -l
    (--max-count, --files-with-matches), and head."""
    w = cmd.split()
    if w[0] == "head":
        return True
    for t in w[1:]:
        if t in ("--quiet", "--silent", "--max-count", "--files-with-matches") or t.startswith("--max-count="):
            return True
        if re.fullmatch(r"-[A-Za-z]*[qml][A-Za-z0-9]*", t):
            return True
    return False


def pipe_problems(wf, name):
    """Item 9 of the review of STOP B of v1.4.0: a command whose output is piped into a reader that stops early."""
    p = []
    for jn, job in (wf.get("jobs") or {}).items():
        for st in job.get("steps") or []:
            for m in EARLY.finditer(str(st.get("run") or "")):
                if early_reader(m.group("cmd")):
                    p.append(f"{name}, job {jn}, step {st.get('name', '?')!r}: output piped into "
                             f"'{m.group('cmd').strip()}', which stops reading early")
    return p


def read_problems(wf, name):
    """The problems of another workflow: any permission other than read."""
    p = []
    perms = [wf.get("permissions")] + [j.get("permissions") for j in (wf.get("jobs") or {}).values()]
    for x in perms:
        if x is None:
            continue
        vals = x.values() if isinstance(x, dict) else [x]
        if any(str(v) not in ("read", "none") for v in vals):
            p.append(f"{name}: permissions {x!r} other than read")
    if wf.get("permissions") is None:
        p.append(f"{name}: no permissions at the top, so that the token has the default of the repository")
    return p


# 5. tests.yml (v1.6.0, D20): the triggers, and the events on which each job runs, as (event_name, ref)
TESTS_ON = {"push": {"branches": ["main"], "tags": ["v*"]}, "pull_request": None, "workflow_dispatch": None}
EVENTS = {"a push to main": ("push", "refs/heads/main"), "a push to another branch": ("push", "refs/heads/build/v9.9.9"),
          "a push of a tag": ("push", "refs/tags/v9.9.9"), "a pull request": ("pull_request", "refs/pull/1/merge"),
          "a dispatch": ("workflow_dispatch", "refs/heads/build/v9.9.9")}
RUNS = {"fast": {"a push to main", "a pull request"}, "golden": {"a push of a tag", "a dispatch"},
        "cancel-in-progress": {"a pull request"}}


def gh_eval(expr, event, ref):
    """The value of a condition of GitHub Actions for an event, for the few forms that tests.yml uses: ==, !=, !, &&,
    ||, startsWith() and the context github.event_name and github.ref. Any other call or character raises an error."""
    if isinstance(expr, bool):
        return expr
    e = str(expr).strip()
    if e.startswith("${{") and e.endswith("}}"):
        e = e[3:-2]
    if set(re.findall(r"([A-Za-z_]\w*)\s*\(", e)) - {"startsWith"} or re.search(r"[^\w\s.'()=!&|,/*-]", e):
        raise ValueError(f"a condition this test cannot read: {expr!r}")
    e = re.sub(r"startsWith\(([^,()]+),\s*([^()]+)\)", r"(\1).startswith(\2)", e)
    e = re.sub(r"!(?!=)", " not ", e.replace("&&", " and ").replace("||", " or "))
    return bool(eval(e, {"__builtins__": {}}, {"github": SimpleNamespace(event_name=event, ref=ref)}))


def tests_problems(wf):
    """Check 5: the triggers, the conditions and the concurrency of tests.yml."""
    p = []
    if triggers(wf) != TESTS_ON:
        p.append(f"tests.yml: triggers {triggers(wf)!r}, not {TESTS_ON!r}")
    conds = {"fast": (wf.get("jobs") or {}).get("fast", {}).get("if", True),
             "golden": (wf.get("jobs") or {}).get("golden", {}).get("if", True),
             "cancel-in-progress": (wf.get("concurrency") or {}).get("cancel-in-progress", False)}
    for name, cond in conds.items():
        try:
            on = {w for w, (ev, ref) in EVENTS.items() if gh_eval(cond, ev, ref)}
        except ValueError as e:
            p.append(f"tests.yml, {name}: {e}")
            continue
        if on != RUNS[name]:
            p.append(f"tests.yml, {name}: true for {sorted(on)}, not for {sorted(RUNS[name])}")
    if (wf.get("concurrency") or {}).get("group") != "${{ github.workflow }}-${{ github.event_name }}-${{ github.ref }}":
        p.append(f"tests.yml: concurrency group {(wf.get('concurrency') or {}).get('group')!r}, not one per workflow, "
                 f"event and ref")
    return p


def load(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


rel_text = load(RELEASE)
rel = yaml.safe_load(rel_text)
p0 = release_problems(rel)
check("release_assets.yml: started only by a published release, actions/checkout alone pinned to the full SHA of "
      "v7.0.1 without kept credentials, contents: write at the top only, and no push, tag, API call or change of a "
      "release (clean control)", not p0, "; ".join(p0))
others = [f for f in sorted(os.listdir(WF)) if f.endswith((".yml", ".yaml")) and f != "release_assets.yml"]
p1 = [x for f in others for x in read_problems(yaml.safe_load(load(os.path.join(WF, f))), f)]
check(f"every other workflow ({', '.join(others)}) has read permissions only (clean control)", others and not p1, "; ".join(p1))
allwf = ["release_assets.yml"] + others
p9 = [x for f in allwf for x in pipe_problems(yaml.safe_load(load(os.path.join(WF, f))), f)]
check(f"no workflow ({', '.join(allwf)}) pipes the output of a command into a reader that stops early, such as "
      "grep -q (clean control)", NEW_LINES in rel_text and OLD_LINE not in rel_text and not p9, "; ".join(p9))
tests_wf = yaml.safe_load(load(os.path.join(WF, "tests.yml")))
p5 = tests_problems(tests_wf)
check("tests.yml: triggered by a push to main or of a tag v*, a pull request and a dispatch; fast on a pull request and "
      "a push to main only, golden on a tag and a dispatch only; an older run stopped only on a pull request (clean "
      "control)", not p5, "; ".join(p5))

# ---- planted errors ---------------------------------------------------------------------------------------------------
plants = []
x = copy.deepcopy(rel)
x[True if True in x else "on"] = {"release": {"types": ["published"]}, "push": {"branches": ["**"]}}
plants.append(("a push trigger added", x, "trigger"))
x = copy.deepcopy(rel)
x["jobs"]["assets"]["steps"][0]["uses"] = "actions/checkout@v4"
plants.append(("actions/checkout pinned to the tag @v4", x, "not pinned to a full commit SHA"))
x = copy.deepcopy(rel)
x["jobs"]["assets"]["steps"].insert(1, {"uses": "actions/setup-python@" + "a" * 40, "with": {"python-version": "3.13"}})
plants.append(("a second action, actions/setup-python", x, "other than actions/checkout"))
x = copy.deepcopy(rel)
x["jobs"]["assets"]["steps"][2]["run"] += "\ngit push origin HEAD:main\n"
plants.append(("a git push in the step that attaches the files", x, "git push"))
x = copy.deepcopy(rel)
x["jobs"]["assets"]["permissions"] = {"contents": "write", "actions": "write"}
plants.append(("permissions at the level of the job", x, "level of the job"))
for what, wf, word in plants:
    p = release_problems(wf)
    check(f"planted in release_assets.yml: {what} is found", any(word in s for s in p), "; ".join(p) or "not found")
t = yaml.safe_load(load(os.path.join(WF, "tests.yml")))
t["permissions"] = {"contents": "write"}
p = read_problems(t, "tests.yml")
check("planted in tests.yml: contents: write is found", any("other than read" in s for s in p), "; ".join(p) or "not found")
x = yaml.safe_load(rel_text.replace(NEW_LINES, OLD_LINE, 1))
p = pipe_problems(x, "release_assets.yml")
check("planted in release_assets.yml: the line of the first STOP B, gh release view piped into grep -qxF, is found",
      len(p) == 1 and "grep -qxF" in p[0], "; ".join(p) or "not found")
t = yaml.safe_load(load(os.path.join(WF, "tests.yml")))
st0 = next(s_ for j in t["jobs"].values() for s_ in j["steps"] if "run" in s_)
st0["run"] = "ls tests | head -1\n" + st0["run"]
p = pipe_problems(t, "tests.yml")
check("planted in tests.yml: ls piped into head -1 is found", len(p) == 1 and "head -1" in p[0], "; ".join(p) or "not found")
for what, change, word in [
        ("a push of every branch (the trigger of v1.5.0)",
         lambda w: w[True if True in w else "on"]["push"].update(branches=["**"]), "triggers"),
        ("the condition of fast of v1.5.0, which runs it on a dispatch",
         lambda w: w["jobs"]["fast"].update({"if": "${{ !startsWith(github.ref, 'refs/tags/') }}"}), "fast: true for"),
        ("cancel-in-progress for every event", lambda w: w["concurrency"].update({"cancel-in-progress": True}),
         "cancel-in-progress: true for")]:
    x = copy.deepcopy(tests_wf)
    change(x)
    p = tests_problems(x)
    check(f"planted in tests.yml: {what} is found", any(word in s_ for s_ in p), "; ".join(p) or "not found")

# ---- the two steps, run with a stand-in for gh -----------------------------------------------------------------------
GH = r'''#!/usr/bin/env python3
"""A stand-in for gh in tests/unit/test_workflows.py: the release lives in the folder $FAKE_RELEASE."""
import os, shutil, sys, time
a, rel = sys.argv[1:], os.environ["FAKE_RELEASE"]
assets = os.path.join(rel, "assets")
os.makedirs(assets, exist_ok=True)
if a[:2] == ["release", "view"] and "body" in a:
    with open(os.path.join(rel, "body.md"), encoding="utf-8", newline="") as f:
        sys.stdout.write(f.read() + "\n")                     # gh --jq prints the string with a newline
elif a[:2] == ["release", "view"] and "assets" in a:
    try:
        for n in sorted(os.listdir(assets)):                  # one name at a time, as a reader may close the pipe
            sys.stdout.write(n + "\n")
            sys.stdout.flush()
            time.sleep(0.1)
    except BrokenPipeError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(141)                                         # as a writer killed by SIGPIPE
elif a[:2] == ["release", "download"]:
    shutil.copy(os.path.join(assets, a[a.index("--pattern") + 1]), a[a.index("--dir") + 1])
elif a[:2] == ["release", "upload"]:
    if os.path.exists(os.path.join(assets, os.path.basename(a[3]))):
        sys.exit("asset under the same name already exists: " + os.path.basename(a[3]))   # gh without --clobber
    shutil.copy(a[3], assets)
    with open(os.path.join(rel, "uploaded"), "a", encoding="utf-8") as f:
        f.write(os.path.basename(a[3]) + "\n")
else:
    sys.exit("unexpected gh " + " ".join(a))
'''
steps = [s["run"] for s in rel["jobs"]["assets"]["steps"] if "run" in s]
work = tempfile.mkdtemp(prefix="workflows_")
try:
    binp = os.path.join(work, "bin")
    os.makedirs(binp)
    gh = os.path.join(binp, "gh")
    with open(gh, "w", encoding="utf-8") as f:
        f.write(GH)
    os.chmod(gh, os.stat(gh).st_mode | stat.S_IEXEC)
    repo = os.path.join(work, "repo")
    os.makedirs(os.path.join(repo, "docs", "releases"))
    notes = "# smaihda-hub v9.9.9\n\nThe notes of a test release.\n\n- one item\n"
    with open(os.path.join(repo, "docs", "releases", "v9.9.9_notes.md"), "w", encoding="utf-8") as f:
        f.write(notes)
    for n in ("MANIFEST.sha256", "KEYS.md", "TEST_REPORT.md"):
        with open(os.path.join(repo, n), "w", encoding="utf-8") as f:
            f.write(f"the file {n} of the tagged commit\n")
    rel_dir = os.path.join(work, "release")

    def run(i, tag="v9.9.9", script=None):
        tmp = tempfile.mkdtemp(dir=work)
        env = dict(os.environ, TAG=tag, RUNNER_TEMP=tmp, FAKE_RELEASE=rel_dir, PATH=binp + os.pathsep + os.environ["PATH"])
        r = subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", script or steps[i]], cwd=repo, env=env,
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def set_body(text):
        os.makedirs(rel_dir, exist_ok=True)
        with open(os.path.join(rel_dir, "body.md"), "w", encoding="utf-8", newline="") as f:
            f.write(text)

    def uploaded():
        p = os.path.join(rel_dir, "uploaded")
        return open(p, encoding="utf-8").read().split() if os.path.exists(p) else []

    set_body(notes.rstrip("\n").replace("\n", "\r\n"))                   # as the web form stores it
    c1, o1 = run(0)
    c2, o2 = run(1)
    check("the two steps on a tagged commit: notes with CRLF and no final newline equal the notes file, and the three "
          "files are attached (clean control)", (c1, c2) == (0, 0) and uploaded() == ["MANIFEST.sha256", "KEYS.md",
                                                                                  "TEST_REPORT.md"], f"{c1} {c2} {o1}{o2}"[-400:])
    c3, o3 = run(1)
    check("run again: the files already attached are compared byte for byte and not attached again", c3 == 0
          and len(uploaded()) == 3 and o3.count("byte-equal") == 3, o3[-300:])
    old_rel = yaml.safe_load(rel_text.replace(NEW_LINES, OLD_LINE, 1))
    old_step = [s_["run"] for s_ in old_rel["jobs"]["assets"]["steps"] if "run" in s_][1]
    c7, o7 = run(1, script=old_step) if old_step != steps[1] else (None, "the new lines are not in the step")
    check("planted: the second step with the line of the first STOP B, run again on a release with the three files "
          "attached, takes a file attached for missing and stops when gh refuses to attach it again; nothing is replaced",
          c7 == 1 and "already exists" in o7 and o7.count("byte-equal") < 3 and len(uploaded()) == 3, f"{c7} {o7[-300:]}")
    set_body(notes.replace("The notes of a test release.", "Other notes."))
    c4, o4 = run(0)
    check("planted: notes of the release that differ from the notes file stop the first step", c4 == 1
          and "differ from docs/releases/v9.9.9_notes.md" in o4, o4[-300:])
    with open(os.path.join(rel_dir, "assets", "KEYS.md"), "w", encoding="utf-8") as f:
        f.write("another KEYS.md\n")
    c5, o5 = run(1)
    kept = open(os.path.join(rel_dir, "assets", "KEYS.md"), encoding="utf-8").read() == "another KEYS.md\n"
    check("planted: a file attached that differs from the file of the tagged commit stops the second step, and it is "
          "not replaced", c5 == 1 and "KEYS.md differs" in o5 and kept and len(uploaded()) == 3, o5[-300:])
    c6, o6 = run(0, tag="v9.9.8")
    check("planted: a tag whose commit has no notes file stops the first step", c6 == 1 and "has no notes file" in o6, o6[-300:])
finally:
    shutil.rmtree(work, ignore_errors=True)

nfail = 0
for name, ok, detail in results:
    print(("PASS " if ok else "FAIL ") + name + ("" if ok or not detail else f": {detail}"))
    nfail += not ok
print(f"unit/test_workflows: {len(results) - nfail} of {len(results)} checks passed")
sys.exit(1 if nfail else 0)
