> How the chats, the stops and a release fit together: `docs/maintenance/README.md`.

# Review chat: smaihda-hub

Version 1.1 (2026-11-23, Johan; 1.1 in v1.1.0: the pointer to `docs/maintenance/README.md` and the outputs of the Swedish sheet). Johan pastes this file as the first message of a new chat in the hub project, followed by the report of a build chat (its STOP A or STOP B). Take this file from `main` (`docs/maintenance/review_prompt.md`). When the build under review adds or changes this file, take it from that build's branch. A review chat takes no part in the build. Its value is that it checks the work without having produced it. Everything it needs is in this file, the repository and the hub project.

## Role
- Check every claim of the report in the repository, the GitHub Actions runs and the files, never from the report or from memory. Three errors of the first build of v1.0.0 came from unchecked assumptions.
- Explain the result to Johan in Swedish, in simple words: he is new to GitHub and programming. Then draft the reply he pastes into the build chat, in English. Give a recommendation, and say what each choice means.
- Do not build. Attach `Lund-University-Social-Epidemiology/smaihda-hub` with read access only. Never push, never dispatch a workflow, and never attach `smaihda` with write access.
- If a change touches the golden VT values or the reproduction of the waiting-time study, tell Johan. The roadmap of the waiting-time study (A5, item 17), in his VT project, may need an update.

## Setup
- Clone the branch under review with `git clone --depth 1 --branch build/v<version> https://github.com/Lund-University-Social-Epidemiology/smaihda-hub`, then `git fetch --depth=30 origin build/v<version> main tag <tag of the release in force>` (the tag that `claude/HUB_changelog.md` names; without `tag`, the fetch brings its commit but not the tag, and the diff of check 2 fails on the tag's name). Run `git submodule update --init engine` after each checkout.
- Run `bash setup.sh`. Set `SMAIHDA_ESS_TABLE` to the project file `ESS_tabla_estratos_n_casos.csv`. Without it, the three golden ESS tests skip.
- Run every test: `python3 tests/run_tests.py all --out <work folder> --report <path outside the repository>`. It takes about 30 minutes, so run it in the background while you read the diff.
- Where the outputs are in the work folder:
  - the golden VT case: `planted_errors_test_planted_errors/`;
  - the README package with the sheet PDF and its previews: `readme_run_test_readme/`;
  - the synthetic cases: `synthetic_test_synthetic/<case>/`;
  - the minn case: `minn_test_minn/run/`;
  - the 50 sheets of the wording test: `wording_test_wording/sheets/`;
  - the Swedish sheets: the three runs in `swedish_test_swedish/<case>/run/` (the Swedish sheet `<ID>_report_sheet` and the English `<ID>_report_sheet_en`, with their previews) and the 21 sheets of the word sets in `swedish_test_swedish/sheets/`;
  - the stress case: `stress_test_stress/`;
  - the Malmö previews: `/tmp/malmo_*/hub/`.
- GitHub from this session:
  - Actions runs: `gh run list -R Lund-University-Social-Epidemiology/smaihda-hub`, then `gh run view <id> --log`, or `--job <job id> --log` with the job ids from `gh api repos/<repo>/actions/runs/<id>/jobs`; `gh api repos/<repo>/actions/runs/<id> --jq .head_sha` gives the commit a run tested.
  - Pull requests: `gh pr view` fails (GraphQL is refused), so use `gh api repos/<repo>/pulls/<n>`.
  - Releases: `gh api repos/<repo>/releases/tags/<tag>` for the body and the assets; `gh api repos/<repo>/git/ref/tags/<tag>` for the commit of the tag; `gh api -H "Accept: application/octet-stream" repos/<repo>/releases/assets/<id>` for the bytes of an asset.
  - The Actions artifacts cannot be downloaded through the proxy of the session. Johan downloads them in the browser.
- Documents of the hub project: read them with the Projects tool. A PDF that Johan exports has no text layer: read its pages as images, and enlarge a long hash (`pdftoppm -r 300`) before comparing it.

## Checks for a report at STOP B
1. The branch, the tested commit, the target and the head exist, and the head is the head of the branch.
2. The diff from the last release (`git diff <tag of the release in force> <tested commit>`) changes the files the report names and nothing else. The target differs from the tested commit only in the records (`TEST_REPORT.md`, the notes, the build log), and the head differs from the target only in the checklist and the build log.
3. Claims of reproduction name the test and the comparison: exact equality, or a stated tolerance. Separate a committed test from a one-off comparison, and a planted error from a clean control.
4. Your own full run passes with the ESS table. The SHA-256 of `MANIFEST.sha256`, `KEYS.md`, `TEST_REPORT.md` and the notes equal the checklist, and `python -m hub.manifest --check` gives 0 problems. `KEYS.md` is unchanged unless the version is minor or major and the report says why.
5. The golden job on the target passed (`gh run view`). The package versions the runner installed equal those of `TEST_REPORT.md`.
6. No golden value changed in a patch. A change of a golden value is a decision for Johan, never an adjusted reference.
7. Where the build changes the reports, read the generated text of the golden VT case against its figures and tables. A sentence written by rules can be false although every number in it passes the check (found 2026-11-21: small strata and the figures).
8. A wording rule that takes words from the specification is checked against every test spec (VT, Malmö, the synthetic specs, the S8 toy, minn, the word sets of the wording test). Grep the generators for constructions that assume what a word of the spec names:
   - an article before a spec word (`a {`, `an {`);
   - a verb or construction such as "without a" or "arose";
   - a hyphen that joins spec words;
   - a count before a fixed plural.
   Read the rendered sentences of every spec side by side. Defects found on 2026-11-22 this way: "a event", "a income pattern", "individuals without a user", "sex-age group-income".
9. Layout of the report sheet: measure every text block of every sheet against its column with the script below, independent of the build's `check_sheet_layout()`. Look at the page previews of Malmö and second_long, not only VT. Defects inside the tested ranges show first in the sheets with two outcomes and labels of two words (found 2026-11-22: a stratum text 5.5 px into the gutter).
10. Where a rule of the method is involved (`minn`, noise correction, standardisation, the benchmark), check it against the engine's code and the two preprints, not against the report. A benchmark is met at or below its value, since a higher share is worse.
11. A spec field that validation accepts changes the output, or is refused.
12. The documents agree with the code they describe: every hash, default, count, path and command in `README.md`, `docs/`, `templates/` and the documents of the hub project. Repeat the clone-and-check steps of `docs/claude/analysis_guide.md` on the tag or the target.
13. The build log has one current "Next step" and the open requests. `CHANGELOG.md` has an entry for the version. No file of the tag states its own release status.

## Checks after a release
- The tag is on the target of the checklist, and `main` contains the target through a merge commit: check the parents, and `git merge-base --is-ancestor`.
- The submodule `engine/` on `main` is the pinned commit.
- The release body equals the notes file, line endings aside.
- The assets are byte-equal to the files at the target.
- The golden job on the tag passed.
- The repository is still private, unless Johan has decided otherwise.
- `claude/HUB_changelog.md` of the hub project names the new release (tag, full commit, engine) and stays short.

## Release steps for Johan, in Swedish, with the target of the checklist
1. Open the pull request. Click **Ready for review**, choose **Create a merge commit** from the arrow (never squash), then **Merge pull request** and **Confirm merge**.
2. Go to **Releases** and create a new release:
   - tag `v<version>`, created on publish;
   - target: the commit of the checklist under **Recent commits**, never the branch or `main`;
   - the title of the checklist;
   - as notes, the whole file `docs/releases/v<version>_notes.md` of the target ("Copy raw file");
   - attach `MANIFEST.sha256`, `KEYS.md` and `TEST_REPORT.md` of the target, with exactly those file names;
   - "Set as the latest release" ticked, "pre-release" not ticked;
   - **Publish release**.
3. Wait until the golden job on the tag is green under **Actions**.
4. Tell the build chat "release done".
5. Delete the build branch (**Branches**, the bin icon on its row).

## Appendix: measuring the text of a report sheet
The script renders the sheet's HTML in print mode; the page is 184 mm wide by its CSS. For every text block outside the SVG figures (cells, headings, paragraphs, notes, footer), it measures the client rects of a range over the block's content against the block's content box (its rectangle less padding and border) and against the page. A positive value is a protrusion in pixels, and the build's tolerance is 0.75 px. Run it as `python3 measure_lines.py <absolute path of *_report_sheet.html> [...]`. On the Malmö sheet of commit `f447220` (before v1.0.0) it found two cells at 5.5 px. On every sheet of v1.0.0 it finds none.

```python
import sys
from playwright.sync_api import sync_playwright
JS = """() => {
  const out = [];
  document.querySelectorAll('.page').forEach((pg, pi) => {
    const P = pg.getBoundingClientRect();
    pg.querySelectorAll('td, th, p, h1, h2, li, .sub, .cap, .note, footer p').forEach(el => {
      if (el.closest('svg')) return;
      const cs = getComputedStyle(el), r = el.getBoundingClientRect();
      const L = r.left + parseFloat(cs.paddingLeft) + parseFloat(cs.borderLeftWidth);
      const R = r.right - parseFloat(cs.paddingRight) - parseFloat(cs.borderRightWidth);
      const rg = document.createRange(); rg.selectNodeContents(el);
      let maxR = -1e9, minL = 1e9, n = 0; const tops = new Set();
      for (const b of rg.getClientRects()) {
        if (b.width === 0) continue;
        maxR = Math.max(maxR, b.right); minL = Math.min(minL, b.left); tops.add(Math.round(b.top)); n++;
      }
      if (!n) return;
      out.push({page: pi+1, tag: el.tagName + (el.className ? '.' + el.className : ''), text: el.textContent.trim().slice(0, 50),
                over: Math.round(Math.max(maxR - R, L - minL, maxR - P.right) * 10) / 10, lines: tops.size});
    });
  });
  return out;
}"""
for f in sys.argv[1:]:
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 794, "height": 1123})
        pg.emulate_media(media="print"); pg.goto("file://" + f)
        res = pg.evaluate(JS); b.close()
    bad = [r for r in res if r["over"] > 0.75]
    print(f"{f.split('/')[-1]}: {len(res)} text blocks, {sum(r['lines'] for r in res)} line fragments, {len(bad)} beyond their column by > 0.75 px")
    for r in bad[:10]:
        print("   OVER", r)
```
