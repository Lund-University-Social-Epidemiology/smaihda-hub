"""
Test of the geometric check of the figures and of the panel of the report sheet (v1.6.0, task items 3.1 to 3.4; #9 c, d
and f, comment 1 of #9, p; G3, G4, G6, G9; D7, D8; R1, R13 of the review of STOP A).

1. Three runs end to end (run_analysis.run, without the PDF and the package): the toy example of S8 File (two_level, one
   outcome, tests/golden/s8/), and the synthetic designs areas and strata of tests/synthetic/make_one.py. Clean
   controls: every run passes every check; the record of the figures holds the rows of the layout of Figures 1 and 3a,
   each "ok" (hub/figures/common.py Layout, G7; C37); check 7 of the English sheet finds no two labels of a panel and
   no two band labels that overlap (C38), and every label inside its column.
2. The order (D7, R1): the rows of the panel of the sheet, from the top down, are the rows of Figure 3a from the top down,
   in each of the three designs. Planted: the order of Figure 3a of v1.5.0 in design areas (draw_one, the lowest share
   at the bottom) differs from that of the panel.
3. Planted errors of the figures, each found by Layout and by check_figures(): Figure 1 with one outcome as v1.5.0 drew
   it (an arrow from the analytical sample that ends in the air at the height of the bar, and a second from there to the
   box, G3); a long line in the box Excluded, not wrapped (G6); the label of the overall share of Figure 3a with no
   ground, crossed by its dashed line (G4). Clean: the same label on the white ground of v1.6.0.
4. Planted errors of the sheet, each found by check 7: the panel of the toy drawn with the pitch of v1.5.0 (1.76 mm for
   labels of 2.04 mm, G9); the Swedish band labels on one line on a narrow scale, where "obefintlig" and "mycket liten"
   touch (R13). Clean: band_labels() on the same scale, which puts them on two lines.
Run: python tests/unit/test_figures.py [--out <folder>]
"""
import argparse
import csv
import html
import json
import os
import re
import sys
import tempfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                               # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch                # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests", "synthetic"))
sys.path.insert(0, os.path.join(ROOT, "tests", "golden", "s8"))
import run_analysis  # noqa: E402
from hub import check_report as C, keys as K, report_sheet as RS, spec as specmod  # noqa: E402
from hub.figures import common, fig3a_shares  # noqa: E402

res = []


def chk(name, ok, detail=""):
    res.append((name, bool(ok), detail))


def runs(out):
    """The three runs: {design: (spec path, run folder)}."""
    import make_one
    import test_toy
    got = {}
    d = os.path.join(out, "toy")
    os.makedirs(d, exist_ok=True)
    got["two_level"] = test_toy.write_inputs(test_toy.workbook(), d)
    one = make_one.write(os.path.join(out, "one"), ["one_areas", "one_strata"])
    got["areas"], got["strata"] = one["one_areas"], one["one_strata"]
    out_ = {}
    for dz, sp in got.items():
        o = os.path.join(os.path.dirname(sp), f"run_{dz}")
        try:
            run_analysis.run(sp, o, pdf=False, package=False, skip_manifest=True)
            chk(f"1 {dz}: the run passes every check", True)
            out_[dz] = (sp, o)
        except Exception as e:                                                       # noqa: BLE001
            chk(f"1 {dz}: the run passes every check", False, str(e)[:300])
    return out_


def layout_rows(o, pid):
    with open(os.path.join(o, f"{pid}_figures_keys.csv"), encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r["spec"] == "layout"]


def panel_order(html_text, al, R, field):
    """The rows of the first panel of al, from the top down, as the texts that Figure 3a writes for them."""
    m = re.search(r'<svg[^>]*data-panel="' + re.escape(al) + r'">(.*?)</svg>', html_text, re.S)
    rows = []
    for c in re.finditer(r'<circle[^>]*cy="([\d.]+)"[^>]*data-k="([^"]+)"', m.group(1)):
        k = html.unescape(c.group(2))
        if re.fullmatch(r"arrays\.(areas|sd)\." + re.escape(al) + r"\[[^\]]+\]\.p", k):
            rows.append((float(c.group(1)), R.render(k[:-2] + "." + field, "t")[0]))
    return [t for _, t in sorted(rows)]


def figure_order(draw, R, spec, al, out):
    """The rows of Figure 3a of al from the top down: the labels of the top band (two_level) or the tick labels
    (draw_one), captured before the figure is saved."""
    cap = {}
    orig = fig3a_shares.save
    fig3a_shares.save = lambda fig, path, **kw: cap.setdefault("fig", fig)
    try:
        draw(R, spec, al, out, [])
    finally:
        fig3a_shares.save = orig
    ax = cap["fig"].axes[0]
    if draw is fig3a_shares.draw_one:
        lab = [(t.get_position()[1], t.get_text()) for t in ax.get_yticklabels()]
    else:
        names = {str(r["cntry"]) for r in R.A["areas"][al]}
        lab = [(t.get_position()[1], t.get_text()) for t in ax.texts if t.get_text() in names and t.get_ha() == "right"]
    plt.close(cap["fig"])
    return [t for _, t in sorted(lab, key=lambda x: -x[0])]


def planted_figures(out):
    """3: the planted layouts, drawn with the boxes and arrows of hub/figures/fig1_flow.py and checked by Layout."""
    def setup(name):
        log = []
        F = common.Fig.__new__(common.Fig)
        F.name, F.log = name, log
        fig = plt.figure(figsize=(7.6, 8.4))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, 100)
        ax.set_ylim(8, 100)
        ax.axis("off")
        return F, fig, ax, common.Layout(F, fig, ax)

    def box(ax, lay, name, x, y, w, h, lines, receives=True):
        p = FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.6", fc="white", ec="black")
        ax.add_patch(p)
        ts = [ax.text(x, y + (len(lines) - 1) * 0.9 - 1.85 * i, t, ha="center", va="center", fontsize=7.4)
              for i, t in enumerate(lines)]
        lay.box(name, p, ts, receives)

    def arrow(ax, lay, x0, y0, x1, y1):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=11, shrinkA=0, shrinkB=0))
        lay.arrow(x1, y1)

    # v1.5.0 with one outcome: the analytical sample (48.5 to 57.5), an arrow to 44, another from 44 to the box (29 to 39)
    F, fig, ax, lay = setup("fig1")
    box(ax, lay, "analytical sample", 34, 53, 54, 9, ["Analytical sample (complete case)"], receives=False)
    box(ax, lay, "outcome", 34, 34, 52, 10, ["Toy outcome"])
    arrow(ax, lay, 34, 48.5, 34, 44)
    arrow(ax, lay, 34, 44, 34, 39)
    found = lay.check()
    chk("3 PLANTED: Figure 1 with one outcome as v1.5.0 drew it (two arrowheads, one in the air) is found by Layout (G3)",
        any(k == "arrowheads" and "ends on no box" in x for k, x in found), str(found))
    clean = setup("fig1")
    box(clean[2], clean[3], "analytical sample", 34, 53, 54, 9, ["Analytical sample (complete case)"], receives=False)
    box(clean[2], clean[3], "outcome", 34, 34, 52, 10, ["Toy outcome"])
    arrow(clean[2], clean[3], 34, 48.5, 34, 39)
    chk("3 clean control: one arrow from the analytical sample to the box of its one outcome passes Layout",
        clean[3].check() == [], str(clean[3].problems()))
    plt.close(fig)
    plt.close(clean[1])
    # a long line in the box Excluded (64 to 98), not wrapped
    F2, fig2, ax2, lay2 = setup("fig1")
    box(ax2, lay2, "excluded", 81, 63, 34, 6, ["Excluded: masked combinations of European country and census reported"],
        receives=False)
    found2 = lay2.check()
    chk("3 PLANTED: a long line in the box Excluded, not wrapped, is found by Layout (G6)",
        any(k == "text in box" for k, _ in found2), str(found2))
    plt.close(fig2)
    # the label of the overall share of Figure 3a, crossed by its line, with no ground and with the white ground
    for ground in (False, True):
        log = []
        F3 = common.Fig.__new__(common.Fig)
        F3.name, F3.log = "fig3a_ty", log
        fig3, ax3 = plt.subplots(figsize=(8.5, 3))
        ax3.set_xlim(0, 1)
        ax3.set_ylim(-0.8, 3.6)
        vl = ax3.axvline(0.3, color="k", ls="--", lw=1, zorder=0)
        kw = dict(zorder=5, bbox=fig3a_shares.WHITE) if ground else {}
        lab = ax3.text(0.3, 2.8, "12.0%", ha="center", va="bottom", fontsize=9.5, **kw)
        lay3 = common.Layout(F3, fig3, ax3)
        lay3.label_on_line("the overall share", lab, vl)
        f3 = lay3.check()
        if ground:
            chk("3 clean control: the label of the overall share on the white ground of v1.6.0 passes Layout", f3 == [], str(f3))
        else:
            chk("3 PLANTED: the label of the overall share of Figure 3a with no ground, crossed by its line, is found (G4)",
                any(k == "label on line" for k, _ in f3) and any(r[3] != "ok" for r in log), str(f3))
            # check_figures() reads the row and fails it (C37)
            kp = os.path.join(out, "planted_layout_figures_keys.csv")
            common.write_log(log, kp)
            fails, lines = C.check_figures(None, kp)
            chk("3 PLANTED: check_figures() fails the row of the layout that is not 'ok' (C37)",
                fails == 1 and any("LAYOUT fig3a_ty label on line" in x for x in lines), "; ".join(lines))
        plt.close(fig3)


def band_page(texts, W):
    return ("<!doctype html><html><head><meta charset='utf-8'><style>" + RS.CSS + "</style></head><body><div class='page'>"
            f"<svg class='gauge' xmlns='http://www.w3.org/2000/svg' width='{W}mm' height='12mm' viewBox='0 0 {W} 12'>"
            + "".join(texts) + "</svg></div></body></html>")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or tempfile.mkdtemp(prefix="figures_")
    os.makedirs(out, exist_ok=True)

    # ---- 1. the runs -----------------------------------------------------------------------------------------------
    done = runs(out)
    field = {"two_level": "cntry", "areas": "area_name", "strata": "label"}
    for dz, (sp_path, o) in done.items():
        spec = specmod.load(sp_path)
        pid, al = spec["id"], spec["outcomes"][0]["alias"]
        lr = layout_rows(o, pid)
        want = {("fig1", "layout.text_in_box"), ("fig1", "layout.boxes_overlap"), ("fig1", "layout.arrowheads"),
                (f"fig3a_{al}", "layout.label_on_line")}
        chk(f"1 {dz}: the record of the figures holds the rows of the layout of Figures 1 and 3a, each 'ok' (G7, C37)",
            {(r["figure"], r["key"]) for r in lr} == want and all(r["written"] == "ok" for r in lr),
            str([(r["figure"], r["key"], r["written"]) for r in lr]))
        hp = os.path.join(o, f"{pid}_report_sheet.html")
        fails, lines = C.check_sheet_layout([hp])
        chk(f"1 {dz}: check 7 of the sheet finds no two labels that overlap and every label inside its column (C38)",
            fails == 0 and any("0 pairs of labels that overlap" in x for x in lines), "; ".join(lines)[:400])
        # ---- 2. the order (D7) ---------------------------------------------------------------------------------------
        R = K.load(os.path.join(o, f"{pid}_results_locked.json"))
        with open(hp, encoding="utf-8") as f:
            h = f.read()
        po = panel_order(h, al, R, field[dz])
        draw = fig3a_shares.draw if dz == "two_level" else fig3a_shares.draw_one
        fo = figure_order(draw, R, spec, al, os.path.join(out, f"order_{dz}"))
        chk(f"2 {dz}: the rows of the panel of the sheet, top down, are those of Figure 3a, top down, the lowest share at "
            f"the top (D7)", po == fo and len(po) > 1, f"panel {po}; Figure 3a {fo}")
        if dz == "areas":
            chk("2 PLANTED: the order of Figure 3a of v1.5.0 in design areas (the lowest share at the bottom) differs from "
                "that of the panel", list(reversed(fo)) != po, f"{list(reversed(fo))}")
        # ---- 4. the pitch of v1.5.0 ------------------------------------------------------------------------------------
        if dz == "two_level":
            keep = RS.ROW_LH
            RS.ROW_LH = 1.76 / 2.04
            try:
                doc = RS.sheet_class("en", spec)(R, spec, spec["outcomes"][:3]).document()
            finally:
                RS.ROW_LH = keep
            pp = os.path.join(out, "planted_pitch_v150.html")
            with open(pp, "w", encoding="utf-8") as f:
                f.write(doc)
            fails, lines = C.check_sheet_layout([pp])
            chk("4 PLANTED: the panel drawn with the pitch of v1.5.0 (1.76 mm for labels of 2.04 mm) is found by check 7 (C38)",
                fails > 0 and any("LABELS OVERLAP" in x for x in lines), "; ".join(lines)[:400])

    # ---- 3. the planted layouts of the figures ----------------------------------------------------------------------
    planted_figures(out)

    # ---- 4. the band labels on a narrow scale (Swedish) --------------------------------------------------------------
    from hub import sv as svmod
    W = 184.0
    sc = RS.Scale(50.0, 100.0, 62.6, 134.0)                         # the outcome label at its widest, 60 mm
    name_of = lambda n: svmod.BANDS[n]
    one = [RS.text((sc(a_) + sc(b_)) / 2, 1.6, name_of(n), RS.BAND_FS, "middle", RS.MUTED, cls="band")
           for a_, b_, n in RS.BANDS]
    two, dy = RS.band_labels(sc, name_of, 1.6)
    for name, texts, want in (("PLANTED: the Swedish band labels on one line on a narrow scale", one, 1),
                              ("clean control: band_labels() on the same scale", two, 0)):
        pp = os.path.join(out, f"bands_{want}.html")
        with open(pp, "w", encoding="utf-8") as f:
            f.write(band_page(texts, W))
        fails, lines = C.check_sheet_layout([pp])
        over = [x for x in lines if "LABELS OVERLAP" in x]
        chk(f"4 {name}: {'found by check 7 (C38)' if want else 'no two labels overlap, on two lines'}",
            (bool(over) and any("obefintlig" in x for x in over)) if want else (not over and dy > 0), "; ".join(lines)[:400])

    nfail = 0
    for name, ok, detail in res:
        print(("PASS " if ok else "FAIL ") + name + ("" if ok or not detail else f": {detail}"))
        nfail += not ok
    print(f"unit/test_figures: {len(res) - nfail} of {len(res)} checks passed (output in {out})")
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
