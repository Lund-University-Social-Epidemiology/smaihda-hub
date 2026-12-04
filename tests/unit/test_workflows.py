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
Planted errors, each against the file itself as the clean control: a push trigger added, the checkout pinned to the tag
@v4, a second action, a git push, permissions at the level of the job, and contents: write in tests.yml.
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

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WF = os.path.join(ROOT, ".github", "workflows")
RELEASE = os.path.join(WF, "release_assets.yml")
PIN = "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"            # v7.0.1
FORBIDDEN = [(r"\bgit\s+push\b", "git push"), (r"\bgit\s+tag\b", "git tag"),
             (r"\bgh\s+release\s+(create|edit|delete)\b", "gh release create, edit or delete"),
             (r"\bgh\s+api\b", "gh api"), (r"--clobber", "--clobber"), (r"\b(curl|wget)\b", "curl or wget")]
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

# ---- the two steps, run with a stand-in for gh -----------------------------------------------------------------------
GH = r'''#!/usr/bin/env python3
"""A stand-in for gh in tests/unit/test_workflows.py: the release lives in the folder $FAKE_RELEASE."""
import os, shutil, sys
a, rel = sys.argv[1:], os.environ["FAKE_RELEASE"]
assets = os.path.join(rel, "assets")
os.makedirs(assets, exist_ok=True)
if a[:2] == ["release", "view"] and "body" in a:
    with open(os.path.join(rel, "body.md"), encoding="utf-8", newline="") as f:
        sys.stdout.write(f.read() + "\n")                     # gh --jq prints the string with a newline
elif a[:2] == ["release", "view"] and "assets" in a:
    for n in sorted(os.listdir(assets)):
        print(n)
elif a[:2] == ["release", "download"]:
    shutil.copy(os.path.join(assets, a[a.index("--pattern") + 1]), a[a.index("--dir") + 1])
elif a[:2] == ["release", "upload"]:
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

    def run(i, tag="v9.9.9"):
        tmp = tempfile.mkdtemp(dir=work)
        env = dict(os.environ, TAG=tag, RUNNER_TEMP=tmp, FAKE_RELEASE=rel_dir, PATH=binp + os.pathsep + os.environ["PATH"])
        r = subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", steps[i]], cwd=repo, env=env,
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
