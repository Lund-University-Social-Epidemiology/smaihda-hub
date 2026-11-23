"""
Golden Malmö test: the stratum table of S5 File of the S-MAIHDA preprint (tests/golden/malmo/input/, CC BY 4.0).

  1. The pinned R engine on the table reproduces the output published in S6 Text
     (tests/golden/malmo/reference/S6_Text_R_output_Malmo.txt, engine v1.9.0, B = 2000, seed 2026) line by line; the only
     line allowed to differ is the version line (v1.9.0 published, v1.10.0 pinned; step 1.6 found the two versions
     identical on this table apart from it).
  2. text_numbers_decomposition.py of S6 File, run unchanged on the table, confirms the numbers of Sections 2.2,
     3.1.3 and 3.2.2 of the preprint ("all numbers agree with the text").
  3. The hub, run end to end from tests/golden/malmo/spec.yaml (profile stratum_table, a second structure: 25 areas,
     three dimensions), passes every check of the run (Python and R to 8 decimals, the full report, the figures,
     the report sheet), and its locked results give the numbers that text_numbers_decomposition.py checks: the
     composition gap of the areas, the strata with a negative expected share and their share of the variance of
     the modification components, and the observed shares of low-income men aged 35 to 44 in areas 18, 24 and 21
     (private GP choice).
  4. The report sheet is rendered as PDF, and every label of it lies inside its column and the page
     (hub/check_report.check_sheet_layout(), P2: build chat 5 found the stratum labels of three dimensions and the
     outcome label "Psychotropic medication" clipped at the left).
  5. v1.0.1, request 1 (Johan, 2026-11-22 and STOP A of 2026-11-23): Malmö has one period, so no generated text names
     the combination of the area and the period or the anomaly rule (hub/check_report.check_wording(), CROSS-SECTION).
     Clean control: the full report, the report sheet, the data report, the analysis log and the lines of Figure 1 of
     the run hold none. Planted error: the sentence of v1.0.0, "Psychotropic medication: no cells were masked and 0
     area-tables were not reported.", put back on the report sheet, is found.
This test runs in GitHub Actions. Run: python tests/golden/malmo/test_malmo.py [--out <folder>]
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, ROOT)
import run_analysis  # noqa: E402
from hub import check_report as C, keys as K, spec as specmod  # noqa: E402

TABLE = os.path.join(ROOT, "tests", "golden", "malmo", "input", "dataset-smaihda_stratum_table.csv")
S6 = os.path.join(ROOT, "tests", "golden", "malmo", "reference")
SPEC = os.path.join(HERE, "spec.yaml")
R_ENGINE = os.path.join(ROOT, "engine", "r", "S3_File_smaihda_R.R")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="malmo_")
    os.makedirs(out, exist_ok=True)
    res = []
    chk = lambda name, ok, detail="": res.append((name, bool(ok), detail))

    # 1. the R engine against S6 Text
    env = {k: v for k, v in os.environ.items() if k != "SMAIHDA_B"}
    p = subprocess.run(["Rscript", R_ENGINE, TABLE, "psycmed", "private"], capture_output=True, text=True, env=env, cwd=out)
    got = p.stdout.replace("\r\n", "\n").rstrip("\n").split("\n")
    with open(os.path.join(S6, "S6_Text_R_output_Malmo.txt"), encoding="utf-8-sig") as f:
        want = f.read().replace("\r\n", "\n").rstrip("\n").split("\n")
    with open(os.path.join(out, "malmo_R_output.txt"), "w", encoding="utf-8") as f:
        f.write(p.stdout)
    diff = [i for i, (x, y) in enumerate(zip(got, want)) if x != y]
    chk("R engine: as many lines as S6 Text", len(got) == len(want), f"{len(got)} and {len(want)}")
    chk("R engine: every line equal to S6 Text but the version line", diff == [0], f"differing lines {[i + 1 for i in diff]}")
    chk("R engine: the version line differs only in the version",
        got[0].replace("v1.10.0", "v1.9.0") == want[0], f"{got[0]!r}")

    # 2. text_numbers_decomposition.py, unchanged, in the folder layout it expects
    lay = os.path.join(out, "s6_layout")
    shutil.rmtree(lay, ignore_errors=True)
    os.makedirs(os.path.join(lay, "S6_File"))
    os.makedirs(os.path.join(lay, "S5_File_stratum_table"))
    shutil.copy2(os.path.join(S6, "text_numbers_decomposition.py"), os.path.join(lay, "S6_File"))
    shutil.copy2(TABLE, os.path.join(lay, "S5_File_stratum_table"))
    p = subprocess.run([sys.executable, "-I", os.path.join(lay, "S6_File", "text_numbers_decomposition.py")],
                       capture_output=True, text=True)
    chk("text_numbers_decomposition.py: the numbers of the text", p.returncode == 0 and "all numbers agree with the text" in p.stdout,
        p.stdout.strip().splitlines()[-1] if p.stdout.strip() else p.stderr.strip()[-200:])

    # 3. the hub end to end
    hub_out = os.path.join(out, "hub")
    shutil.rmtree(hub_out, ignore_errors=True)
    try:
        r = run_analysis.run(SPEC, hub_out, pdf=True, skip_manifest=True)
        chk("hub run: every check passes and the package is built", r["package"] is not None, os.path.basename(r["package"]))
    except Exception as e:                                                  # noqa: BLE001
        chk("hub run: every check passes and the package is built", False, str(e)[:300])
        return report(res, out)
    with open(os.path.join(hub_out, "S5-20260817-malmo_results_locked.json"), encoding="utf-8") as f:
        L = json.load(f)
    S, A = L["scalars"], L["arrays"]
    chk("hub: Python and R agree to 8 decimals", S["R.all_agree_8dp"]["value"] == 1)
    with open(os.path.join(hub_out, "S5-20260817-malmo_checks.txt"), encoding="utf-8") as f:
        lay = [x.strip() for x in f if x.startswith("7. layout")]
    chk("hub: every label and every word of the text of the report sheet lie inside their column and the page (P2 and P2, text)",
        len(lay) == 1 and lay[0].endswith(" 0 outside"), "; ".join(lay))
    # 5. v1.0.1, request 1: one period, no sentence on the area-periods and no anomaly rule
    spec = specmod.load(SPEC)
    texts = {}
    for name, fn in (("full report", "S5-20260817-malmo_full_report.md"), ("data report", "S5-20260817-malmo_data_report.md"),
                     ("analysis log", "S5-20260817-malmo_analysis_log.md")):
        with open(os.path.join(hub_out, fn), encoding="utf-8") as f:
            texts[name] = f.read()
    with open(os.path.join(hub_out, "S5-20260817-malmo_report_sheet.html"), encoding="utf-8") as f:
        texts["report sheet"] = sheet_text(f.read())
    texts["Figure 1"] = ". ".join(figure1_lines(K.Results(L, spec), spec))
    aside = [o["direction"] for o in spec["outcomes"]] + [spec["purpose"]]
    cs = {n: [x for x in C.check_wording(spec, t, set_aside=aside)[1][1:] if x.strip().startswith("CROSS-SECTION")]
          for n, t in texts.items()}
    chk("request 1, clean control: the full report, the report sheet, the data report, the analysis log and Figure 1 "
        "name no area-period and no anomaly rule", not any(cs.values()) and "were masked" in texts["report sheet"],
        "; ".join(f"{n}: {v[0].strip()}" for n, v in cs.items() if v))
    planted = texts["report sheet"].replace(
        "Psychotropic medication: no cells were masked.",
        "Psychotropic medication: no cells were masked and 0 area-tables were not reported.", 1)
    found = [x for x in C.check_wording(spec, planted, set_aside=aside)[1][1:] if x.strip().startswith("CROSS-SECTION")]
    chk("request 1, planted error: '0 area-tables were not reported' on the report sheet is found",
        planted != texts["report sheet"] and len(found) == 1, "; ".join(x.strip() for x in found))
    r1 = lambda x: round(float(x), 1)
    for al, gap_mean in (("ps", 0.6), ("pr", 1.2)):
        gaps = [abs(x["gap"]) * 100 for x in A["areas"][al]]
        chk(f"hub {al}: mean composition gap {gap_mean} points (Section 3.1.3)", r1(sum(gaps) / len(gaps)) == gap_mean,
            f"{sum(gaps) / len(gaps):.3f}")
    gaps = [abs(x["gap"]) * 100 for x in A["areas"]["pr"]]
    chk("hub pr: largest composition gap 4.2 points (Section 3.1.3)", r1(max(gaps)) == 4.2, f"{max(gaps):.3f}")
    chk("hub ps: no stratum with a negative expected share (Section 3.2.2)", S["ps.d.floor_cells"]["value"] == 0)
    chk("hub pr: 2 strata with a negative expected share (Section 3.2.2)", S["pr.d.floor_cells"]["value"] == 2)
    chk("hub pr: their share of the variance of the modification components 0.5% (Section 3.2.2)",
        r1(S["pr.d.floor_share_Vcmi"]["value"]) == 0.5, f"{S['pr.d.floor_share_Vcmi']['value']:.4f}")
    for area, obs in ((18, 10.0), (24, 15.9), (21, 3.5)):
        c = next(x for x in A["cells"]["pr"] if int(x["area"]) == area and int(x["sd"]) == 7)
        chk(f"hub pr: low-income men aged 35 to 44 in area {area}, observed share {obs}% (Section 3.1.3)",
            r1(100 * c["p"]) == obs, f"{100 * c['p']:.3f}")
    return report(res, out)


def sheet_text(h):
    """The text of a report sheet outside its figures, as tests/wording/test_wording.py reads it."""
    import html
    import re
    t = re.sub(r"<style.*?</style>", " ", h, flags=re.S)
    t = re.sub(r"<svg.*?</svg>", " ", t, flags=re.S)
    t = re.sub(r"<sup>.*?</sup>", " ", t, flags=re.S)
    t = t.replace("</span><span", "</span> <span")                 # v1.0.1: adjacent spans read as two words
    t = re.sub(r"</(?:p|td|th|h1|h2|div|span class='qt')>", ". ", t)
    return html.unescape(re.sub(r"<[^>]+>", "", t))


def figure1_lines(R, spec):
    """The lines of text of Figure 1 (hub/figures/fig1_flow.py), drawn into a temporary folder."""
    from hub.figures import fig1_flow
    got, keep = [], fig1_flow.save

    def grab(fig, out, **kw):
        got.extend(t.get_text() for ax in fig.axes for t in ax.texts)
        import matplotlib.pyplot as plt
        plt.close(fig)
    fig1_flow.save = grab
    try:
        fig1_flow.draw(R, spec, tempfile.mkdtemp(prefix="fig1_"), [])
    finally:
        fig1_flow.save = keep
    return got


def report(res, out):
    n_ok = sum(ok for _, ok, _ in res)
    for name, ok, d in res:
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + d if d else ''}")
    print(f"golden/malmo/test_malmo: {n_ok} of {len(res)} checks passed (output in {out})")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
