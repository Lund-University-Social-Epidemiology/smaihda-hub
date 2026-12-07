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
gives, for an outcome that declares them (outcomes[].outside_grid), the units outside the stratum grid. Unchanged: the layout, the boxes and the arrows.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from hub import spec as specmod
from hub.figures.common import Fig, outfile, save

FS = 7.8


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
    fig = plt.figure(figsize=(7.6, 8.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(8, 100)
    ax.axis("off")

    def box(x, y, w, h, lines, fs=FS, lw=1.0, bold=(), ls="-"):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.6", fc="white",
                                    ec="black", lw=lw, ls=ls))
        step = 2.05 * fs / 8.2
        for kx, l in enumerate(lines):
            yy = y + (len(lines) - 1) * step / 2 - kx * step
            ax.text(x, yy, l, ha="center", va="center", fontsize=fs, fontweight=("bold" if kx in bold else "normal"))

    def arrow(x0, y0, x1, y1, ls="-"):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=11, lw=1.0, color="black",
                                     shrinkA=0, shrinkB=0, ls=ls))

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
    box(X, 89, W, 3.0 + 2.05 * len(src), src, fs=7.4, bold=(0,))
    arrow(X, 89 - (3.0 + 2.05 * len(src)) / 2, X, 76.5)
    built = R.S.get("build.margins", {}).get("value", "published") != "published"       # v1.4.0, B3
    tot = ["Published national totals" if not built else "National totals built by the hub"] + [f"{o['label']} N = {L(o['alias'] + '.build.published_national_total', 'n')}" for o in outs]
    box(X, 72.5, W, 2.6 + 2.05 * len(tot), tot, bold=(0,))
    arrow(X, 72.5 - (2.6 + 2.05 * len(tot)) / 2, X, 57.5)
    arrow(X, 63, XR - WR / 2, 63)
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
    box(XR, 63, WR, 2.6 + 2.05 * len(exc), exc, fs=7.4)
    ns = ", ".join(f"{o['label']} N = {L(o['alias'] + '.N', 'n')}" for o in outs)
    box(X, 53, W, 9, ["Analytical sample (complete case)", ns,
                      grid or f"{L(al0 + '.d.n_areas', 'n')} {pl(al0 + '.d.n_areas', F.A, F.Ap)} x {L(al0 + '.d.n_sd', 'n')} "  # L8
                      f"sociodemographic {pl(al0 + '.d.n_sd', 'stratum', 'strata')}"],
        lw=1.6, bold=(0, 1), fs=7.4)
    Gs, Gps = (G, Gp) if dz != "two_level" else ("stratum", "strata")
    arrow(X, 48.5, X, 44)
    k = len(outs)
    xs = [X - W / 2 + W * (i + 0.5) / k for i in range(k)]
    ax.plot([xs[0], xs[-1]], [44, 44], color="black", lw=1.0)
    for i, (x, o) in enumerate(zip(xs, outs)):
        al = o["alias"]
        arrow(x, 44, x, 39)
        box(x, 34, W / k - 2, 10, [o["label"], f"N = {L(al + '.N', 'n')}, {L(al + '.K_all', 'n')} "                  # L8
                                               f"{pl(al + '.K_all', Gs, Gps)}",
                                  f"{L(al + '.cases', 'n')} {pl(al + '.cases', o['case_words']['singular'], o['case_words']['plural'])}",
                                  f"({L(al + '.prevalence', '1%')})"], fs=7.2, bold=(0,))
    emp = [o for o in outs if R.S[o["alias"] + ".build.empty_strata"]["value"] > 0]
    if emp:
        arrow(X + W / 2, 34, XR - WR / 2, 34)
        box(XR, 34, WR, 2.6 + 2.05 * (len(emp) + 1), ["Empty A-SD strata" if dz == "two_level" else f"Empty {Gp}"] +
            [f"{o['label']}: {L(o['alias'] + '.build.empty_strata', 'n')}, masked or zero in every {P}" for o in emp], fs=7.0)
    vers = [r for r in (R.A.get("sensitivity") or []) if r["tag"] != "H1"]
    if vers:
        tags = sorted({r["tag"] for r in vers})
        arrow(X, 29, X, 22.5, ls="--")
        box(X, 17.5, W + 10, 9, ["Sensitivity analyses (Table SI-3)", ", ".join(tags)], fs=7.6, ls="--", bold=(0,))
    out = outfile(outdir, spec["id"], "fig1_flow")
    save(fig, out, bbox_inches="tight", pad_inches=0.05)
    return out + ".png"
