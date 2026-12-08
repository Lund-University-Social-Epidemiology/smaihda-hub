"""
hub/figures/fig1_flow.py: Figure 1 of the ESS article, the flow into the analytical sample, CONSORT style. Main flow
vertical, exclusions to the right: the source and its extract, the published totals, the masked cells left out, the
analytical sample (complete case) and one box per outcome, with the empty strata where there are any.

Starts from SI-6_Figures/fig1_flow_VT.py (VT package v1.9.1). Adaptations: L1. every count and period from the
locked file through Fig.lab() (VT: from VT_build_checks.json and VT_stratum_month.csv); L2. the source, unit, areas,
dimensions, outcomes and period word of the spec, one box per outcome (VT: the two phases); L3. the box on the empty
strata gives their number per outcome (VT: named Gävleborg 0-17 and counted its masked months); L4. the dashed box of
the patient-chosen sensitivity analysis is replaced by one that names the sensitivity analyses of the spec, where
there are any; L5. the output <ID>_fig1_flow.png and .pdf; L6. the outcome labels as the spec gives them, never
lower-cased ("private gp choice" before), and the plural of the period word from the spec (period.plural, V7 of
hub/spec.py; Johan's review of 65c3feb, 2026-11-22), and the area-periods and stratum-periods named by hub/spec.py
combination() (V8; review of f447220); L7. v1.0.1, request 1 (Johan, STOP A of 2026-11-23): with one period the box of
the source leaves out the line of the area-periods reported ("25 of 25 area-tables reported", golden Malmö), and the
excluded cells are the masked strata (rule a and b of hub/spec.py V9); L8. v1.0.1, request 2: a count of one takes the
singular ("1 stratum", "1 individual", "1 area"); L11. v1.5.0 (D5): with one grouping the boxes name the groups, the areas or
the strata of the dimensions, and the masked area-periods in design areas; L9. v1.2.0, item 5: the box of the source names the periods of the
analysis (periods.analysis_*), not those of the source file; L10. v1.2.0, item 4: the box of the units left out also
gives, for an outcome that declares them (outcomes[].outside_grid), the units outside the stratum grid; L12. v1.6.0
(task items 3.1 and 3.2; #9 c and f, G3, G6; D8): the boxes are laid out from the top down, each as high as its lines,
and every line is wrapped at its spaces to the inner width of its box (the Excluded box among them); every arrow ends
on the edge of its box, and with one outcome a single arrow runs from the analytical sample to its box (two before,
one ending in the air); the figure ends below its lowest box; the geometric check of hub/figures/common.py Layout runs
before the figure is saved (G7). Unchanged: the boxes, their texts and their order.
"""
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from hub import spec as specmod
from hub.figures.common import Fig, Layout, outfile, save

FS = 7.8
WIDTH_IN = 7.6                       # the width of the figure; 100 units of x
Y_IN = 8.4 / 92                      # inches per unit of y (v1.5.0: 8.4 in for the 92 units from 8 to 100)
PAD_X = 1.0                          # the inner margin of a box, in units of x
TOP = 99.0
GAP = 6.5                            # the length of an arrow between two boxes, in units of y
SIDE = 10.6                          # the space between the totals and the analytical sample, where the Excluded box sits
FORK = 4.5                           # the stem from the analytical sample to the bar of the outcomes


def step(fs):
    return 2.05 * fs / 8.2


def height(n, fs, pad=2.6):
    return pad + step(fs) * n


def draw(R, spec, outdir, log):
    F = Fig(R, spec, "fig1", log)
    outs = spec["outcomes"]
    P = spec["period"].get("label", "period")
    Pp = specmod.period_words(spec)[1]                                     # L6
    (AP, APp), (SP, SPp) = specmod.area_period(spec), specmod.stratum_period(spec)   # L6, V8, V9
    al0 = outs[0]["alias"]
    L = F.lab
    U1 = spec["units"]["singular"]
    pl = lambda key, sg, plural: sg if R.S[key]["value"] == 1 else plural                         # L8
    fig = plt.figure(figsize=(WIDTH_IN, 8.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.axis("off")
    rend = fig.canvas.get_renderer()
    lay = Layout(F, fig, ax)

    def width_units(s, fs, bold):
        w = rend.get_text_width_height_descent(s, FontProperties(size=fs, weight="bold" if bold else "normal"),
                                               ismath=False)[0]
        return w / fig.dpi / WIDTH_IN * 100

    def wrap(lines, w, fs, bold=()):
        """L12: each line wrapped to the inner width of the box, after a comma where a part fits, else at its spaces;
        a bold line stays bold on each of its lines. Returns (lines, bold indices)."""
        out, bout = [], []
        for kx, l in enumerate(lines):
            b = kx in bold
            l = l.replace(" = ", "\u00a0=\u00a0")                         # "N = <n>" is not broken
            parts = [x + ("," if i < l.count(", ") else "") for i, x in enumerate(l.split(", "))]
            words = []
            for x in parts:
                words += x.split(" ") if width_units(x, fs, b) > w - 2 * PAD_X else [x]
            cur = ""
            for word in words:
                cand = word if not cur else cur + " " + word
                if cur and width_units(cand, fs, b) > w - 2 * PAD_X:
                    out.append(cur)
                    bout.append(b)
                    cur = word
                else:
                    cur = cand
            out.append(cur)
            bout.append(b)
        return out, {i for i, b in enumerate(bout) if b}

    def box(name, x, top, w, lines, fs=FS, lw=1.0, bold=(), ls="-", receives=True, h=None, yc=None, pad=2.6):
        """A box of width w whose top edge is at top (or centred on yc), as high as its wrapped lines (or h). Returns
        (bottom, top)."""
        lines, bold = wrap(lines, w, fs, bold)
        h = max(h or 0, height(len(lines), fs, pad))
        y = yc if yc is not None else top - h / 2
        patch = FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.6", fc="white",
                               ec="black", lw=lw, ls=ls)
        ax.add_patch(patch)
        texts = []
        for kx, l in enumerate(lines):
            yy = y + (len(lines) - 1) * step(fs) / 2 - kx * step(fs)
            texts.append(ax.text(x, yy, l, ha="center", va="center", fontsize=fs,
                                 fontweight=("bold" if kx in bold else "normal")))
        lay.box(name, patch, texts, receives)
        return y - h / 2, y + h / 2

    def arrow(x0, y0, x1, y1, ls="-"):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=11, lw=1.0, color="black",
                                     shrinkA=0, shrinkB=0, ls=ls))
        lay.arrow(x1, y1)

    def line(x0, y0, x1, y1):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-", lw=1.0, color="black", shrinkA=0, shrinkB=0))

    X, W, XR, WR = 34, 54, 81, 34
    dims = " x ".join(d["label"] for d in spec["sociodemographic"])
    dz = specmod.design(spec)                                                  # L11 (v1.5.0): one grouping
    G, Gp = specmod.group_words(spec)
    if dz == "strata":
        AP, APp = P, Pp
    if dz == "areas":
        grid = f"{L(al0 + '.d.n_areas', 'n')} {pl(al0 + '.d.n_areas', F.A, F.Ap)}"
    elif dz == "strata":
        grid = f"{L(al0 + '.build.table_rows', 'n')} {pl(al0 + '.build.table_rows', 'stratum', 'strata')} of {dims}"
    else:
        grid = None
    src = [L("spec.source.dataset", "t"), f"{specmod.source_verb(spec)} {L('build.extract_date', 'date')}",   # v1.6.0, D6
           (f"{L('periods.analysis_first', 'period')} to {L('periods.analysis_last', 'period')} "               # v1.2.0, item 5
            f"({L('periods.analysis_n', 'n')} {pl('periods.analysis_n', P, Pp)})"
            if len(spec["period"]["periods"]) > 1 else f"{P} {L('periods.analysis_first', 'period')}"),
           grid or f"{L(al0 + '.d.n_areas', 'n')} {pl(al0 + '.d.n_areas', F.A, F.Ap)} x {dims}"]                  # L8, L11
    for o in outs if not specmod.single_period(spec) else []:                       # L7, V9 rule a
        al = o["alias"]
        src.append(f"{o['label']}: {L(al + '.build.area_periods_reported', 'n')} of {L(al + '.build.area_periods', 'n')} "
                   f"{AP if R.S[al + '.build.area_periods']['value'] == 1 else APp} reported")
    b_src, _ = box("source", X, TOP, W, src, fs=7.4, bold=(0,), receives=False, pad=3.0)
    built = R.S.get("build.margins", {}).get("value", "published") != "published"       # v1.4.0, B3
    tot = ["Published national totals" if not built else "National totals built by the hub"] + [f"{o['label']} N = {L(o['alias'] + '.build.published_national_total', 'n')}" for o in outs]
    arrow(X, b_src, X, b_src - GAP)
    b_tot, _ = box("totals", X, b_src - GAP, W, tot, bold=(0,))
    y_side, t_an = b_tot - SIDE / 2, b_tot - SIDE
    mk, MW, MWp = ((".build.area_periods_masking", AP, APp) if dz == "areas" else
                   (".build.stratum_periods_masked", SP, SPp))                                              # L11
    exc = ["Excluded: masked " + MWp]
    for o in outs:
        al = o["alias"]
        if R.S[al + ".build.masked_n"]["value"] > 0:
            exc.append(f"{o['label']}: {L(al + mk, 'n')} "                                                     # L8
                       f"{pl(al + mk, MW, MWp)},")
            exc.append(f"{L(al + '.build.masked_n', 'n')} {pl(al + '.build.masked_n', U1, F.U)} "
                       f"({L(al + '.build.masked_share', '2%')})")
        else:
            exc.append(f"{o['label']}: none")
    ogs = [o for o in outs if R.S.get(o["alias"] + ".build.outside_grid_n")]                     # L10
    if ogs:
        exc.append("Outside the stratum grid:")
        for o in ogs:
            al = o["alias"]
            exc.append(f"{o['label']}: {L(al + '.build.outside_grid_n', 'n')} {pl(al + '.build.outside_grid_n', U1, F.U)}")
            exc.append(f"({L(al + '.build.outside_grid_share', '2%')})")
    arrow(X, b_tot, X, t_an)
    arrow(X, y_side, XR - WR / 2, y_side)
    b_exc, t_exc = box("excluded", XR, None, WR, exc, fs=7.4, yc=y_side)                          # L12 (G6)
    ns = ", ".join(f"{o['label']} N = {L(o['alias'] + '.N', 'n')}" for o in outs)
    b_an, _ = box("analytical sample", X, t_an, W, ["Analytical sample (complete case)", ns,
                  grid or f"{L(al0 + '.d.n_areas', 'n')} {pl(al0 + '.d.n_areas', F.A, F.Ap)} x {L(al0 + '.d.n_sd', 'n')} "  # L8
                  f"sociodemographic {pl(al0 + '.d.n_sd', 'stratum', 'strata')}"],
                  lw=1.6, bold=(0, 1), fs=7.4, h=9)
    Gs, Gps = (G, Gp) if dz != "two_level" else ("stratum", "strata")
    k = len(outs)
    t_out = b_an - 2 * FORK - 0.5
    xs = [X - W / 2 + W * (i + 0.5) / k for i in range(k)]
    wo = W / k - 2
    cont = []
    for o in outs:
        al = o["alias"]
        cont.append([o["label"], f"N = {L(al + '.N', 'n')}, {L(al + '.K_all', 'n')} {pl(al + '.K_all', Gs, Gps)}",   # L8
                     f"{L(al + '.cases', 'n')} {pl(al + '.cases', o['case_words']['singular'], o['case_words']['plural'])}",
                     f"({L(al + '.prevalence', '1%')})"])
    h_out = max(10, max(height(len(wrap(c, wo, 7.2, (0,))[0]), 7.2) for c in cont))                    # one height for all
    if k == 1:                                                                                          # L12 (G3)
        arrow(X, b_an, X, t_out)
    else:
        y_bar = b_an - FORK
        line(X, b_an, X, y_bar)
        line(xs[0], y_bar, xs[-1], y_bar)
        for x in xs:
            arrow(x, y_bar, x, t_out)
    bottoms = []
    for i, (x, o, c) in enumerate(zip(xs, outs, cont)):
        bottoms.append(box(f"outcome {o['label']}", x, t_out, wo, c, fs=7.2, bold=(0,), h=h_out)[0])
    b_out, y_out = min(bottoms), t_out - h_out / 2
    low = [b_out, b_exc]
    emp = [o for o in outs if R.S[o["alias"] + ".build.empty_strata"]["value"] > 0]
    if emp:
        arrow(xs[-1] + wo / 2, y_out, XR - WR / 2, y_out)
        low.append(box("empty strata", XR, None, WR, ["Empty A-SD strata" if dz == "two_level" else f"Empty {Gp}"] +
                       [f"{o['label']}: {L(o['alias'] + '.build.empty_strata', 'n')}, masked or zero in every {P}"
                        for o in emp], fs=7.0, yc=y_out)[0])
    vers = [r for r in (R.A.get("sensitivity") or []) if r["tag"] != "H1"]
    if vers:
        tags = sorted({r["tag"] for r in vers})
        arrow(X, b_out, X, b_out - GAP, ls="--")
        low.append(box("sensitivity analyses", X, b_out - GAP, W + 10, ["Sensitivity analyses (Table SI-3)", ", ".join(tags)],
                       fs=7.6, ls="--", bold=(0,), h=9)[0])
    y0, y1 = min(low) - 1.5, max(TOP, t_exc) + 1.0                                   # L12: the figure ends below its lowest box
    ax.set_ylim(y0, y1)
    fig.set_size_inches(WIDTH_IN, (y1 - y0) * Y_IN)
    lay.check()                                                                       # G7
    out = outfile(outdir, spec["id"], "fig1_flow")
    save(fig, out, bbox_inches="tight", pad_inches=0.05)
    return out + ".png"
