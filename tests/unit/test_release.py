"""
Unit test of the check of the tested commit, python -m hub.manifest --tested <SHA> (v1.5.0, item f; decision 4 of the
review of STOP A). The check is run on a commit named by its SHA, never on HEAD, in a temporary git repository built
here, so that the test needs no history of the clone (GitHub Actions clones one commit).

Clean controls:
- a tested commit whose tree holds the filled checklist and the report of STOP B of an earlier version (v1.4.0 on
  v1.5.0), and whose
  CHANGELOG.md dates v1.5.0 with the committer date of the commit, gives no problem;
- the date is the committer date in the commit's own time zone (git log -1 --format=%cs): a commit made at 00:30 on
  2026-12-07 in +01:00 (23:30 on 2026-12-06 in UTC) dated 2026-12-07 gives no problem.
Planted errors:
- the tree holds docs/releases/v1.5.0_checklist.md, the checklist of its own version (item 11 of the review of STOP B
  of v1.4.0);
- the tree holds docs/releases/v1.5.0_stop_b.md, the report of STOP B of its own version (round 2 of the review of
  STOP B of v1.5.0, R1: a tested commit made again from the head of the earlier round kept it);
- the CHANGELOG.md entry is dated one day before the commit (item 12: a tested commit made again after a review that
  kept the date of the first);
- a CHANGELOG.md without a heading for the version;
- a SHA that names no commit.
Run: python tests/unit/test_release.py
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from hub import manifest  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def git(repo, *args, date=None):
    env = dict(os.environ, GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="test@example.org",
               GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="test@example.org")
    if date:
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = date
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True, env=env).stdout.strip()


def commit(repo, files, date):
    """Writes the files (path: text; None removes the file), commits them at the date given and returns the SHA."""
    for path, text in files.items():
        full = os.path.join(repo, path)
        if text is None:
            if os.path.exists(full):
                git(repo, "rm", "-q", path)
            continue
        os.makedirs(os.path.dirname(full) or repo, exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(text)
        git(repo, "add", path)
    git(repo, "commit", "-q", "-m", "a commit", date=date)
    return git(repo, "rev-parse", "HEAD")


def changelog(date):
    return f"# Changelog\n\n## v1.5.0 ({date})\n\nA minor version.\n\n## v1.4.0 (2026-12-06)\n\nThe release before.\n"


def main():
    repo = tempfile.mkdtemp(prefix="test_release_")
    git(repo, "init", "-q")
    base = {"VERSION": "1.5.0\n", "docs/releases/v1.4.0_checklist.md": "The checklist of v1.4.0.\n",
            "docs/releases/v1.4.0_stop_b.md": "The report of STOP B of v1.4.0.\n",
            "CHANGELOG.md": changelog("2026-12-08")}
    clean = commit(repo, base, "2026-12-08T14:00:00+01:00")
    v, dated, committed, p = manifest.tested_problems(clean, root=repo)
    check("clean control: the checklist and the report of STOP B of an earlier version in the tree and the CHANGELOG.md "
          "dated with the commit give no problem", v == "1.5.0" and dated == committed == "2026-12-08" and not p, p)

    late = commit(repo, {"CHANGELOG.md": changelog("2026-12-07")}, "2026-12-07T00:30:00+01:00")
    v, dated, committed, p = manifest.tested_problems(late, root=repo)
    check("clean control: the date is the committer date in the commit's own time zone (00:30 on 2026-12-07 at +01:00, "
          "23:30 on 2026-12-06 in UTC)", committed == "2026-12-07" and not p, f"{committed} {p}")

    own = commit(repo, {"CHANGELOG.md": changelog("2026-12-09"), "docs/releases/v1.5.0_checklist.md": "Filled.\n"},
                 "2026-12-09T10:00:00+01:00")
    _, _, _, p = manifest.tested_problems(own, root=repo)
    check("planted error: the tree holds docs/releases/v1.5.0_checklist.md, the checklist of its own version",
          len(p) == 1 and "v1.5.0_checklist.md" in p[0], p)

    stopb = commit(repo, {"docs/releases/v1.5.0_checklist.md": None, "docs/releases/v1.5.0_stop_b.md": "Round 1.\n"},
                   "2026-12-09T11:00:00+01:00")
    _, _, _, p = manifest.tested_problems(stopb, root=repo)
    check("planted error: the tree holds docs/releases/v1.5.0_stop_b.md, the report of STOP B of its own version (a "
          "tested commit made again from the head of an earlier round; round 2 of the review of STOP B of v1.5.0, R1)",
          len(p) == 1 and "v1.5.0_stop_b.md" in p[0], p)

    again = commit(repo, {"docs/releases/v1.5.0_stop_b.md": None}, "2026-12-10T09:00:00+01:00")
    _, dated, committed, p = manifest.tested_problems(again, root=repo)
    check("planted error: a tested commit made again a day later that kept the date of its CHANGELOG.md entry",
          dated == "2026-12-09" and committed == "2026-12-10" and len(p) == 1 and "dates v1.5.0 2026-12-09" in p[0], p)

    nohead = commit(repo, {"CHANGELOG.md": "# Changelog\n\n## v1.4.0 (2026-12-06)\n"}, "2026-12-10T10:00:00+01:00")
    _, _, _, p = manifest.tested_problems(nohead, root=repo)
    check("planted error: a CHANGELOG.md without a heading for v1.5.0", len(p) == 1 and "no heading" in p[0], p)

    _, _, _, p = manifest.tested_problems("0123456789abcdef0123456789abcdef01234567", root=repo)
    check("planted error: a SHA that names no commit", len(p) == 1 and "is not a commit" in p[0], p)

    n_ok = sum(ok for _, ok, _ in results)
    for name, ok, d in results:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + str(d) if (d and not ok) else ''}")
    print(f"unit/test_release: {n_ok} of {len(results)} checks passed")
    return 0 if n_ok == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
