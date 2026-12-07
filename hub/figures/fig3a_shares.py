"""
hub/figures/fig3a_shares.py: Figure 3a of the ESS article, Questions 1 and 2, for one outcome. Top band: one row per
area, ordered by its crude share: filled dot, crude share with its Wilson 95% interval; open dot, the EAR; the
segment between them is the composition gap. Lower bands: one band per sociodemographic stratum, a dot for each
area with its Wilson interval (strata of at least settings.small_stratum individuals), sorted by share, and a black
tick at the share of the stratum in all areas pooled. The dashed line marks the overall share.

Starts from SI-6_Figures/fig3a_prevalences_VT.py (VT package v1.9.1). Adaptations: F1. the values from the arrays
of the locked file through Fig.val() (areas, cells, sd) and the overall share from <o>.prevalence (VT: computed from
the stratum table); F2. the areas, strata, labels, unit and case words of the spec, the strata in the order of the
figures; F3. the labelled areas are the example areas of the spec after the first (VT: Skåne and Västerbotten, the
parts of Sweden and Croatia) and the areas at the two ends of each band; F4. the colour group of the spec; F5. the
output <ID>_fig3a_<o>.png and .pdf; F6. v1.6.0 (task items 3.3 and 3.4; #9 d, G4; D7): the label of the overall share
on an opaque white ground above its dashed line, as the labels of the strata are, checked by hub/figures/common.py
Layout (G7); in the designs with one grouping (draw_one) the lowest share at the top, as in the top band of the
two-level figure and in the panel of the report sheet. Unchanged: the geometry, the axis rule of the ESS program for its secondary
outcomes (the next tenth above the largest upper limit), the marks and the legend.
"""
import numpy as np
import matplotlib.pyplot as plt

from hub.figures.common import C_GROUP, C_OTHER, Fig, Layout, akey, outfile, save, sd_order

WHITE = dict(boxstyle="square,pad=0.12", fc="white", ec="none", alpha=1.0)             # F6 (v1.6.0)


def draw(R, spec, al, outdir, log):
    F = Fig(R, spec, f"fig3a_{al}", log)
    o = F.outcome(al)
    A = R.A
    areas = A["areas"][al]
    ak = lambda r, f: F.val(akey(f"areas.{al}", {"cntry": r["cntry"]}) + "." + f)
    cn = sorted(areas, key=lambda r: r["p"])
    ids, cats = sd_order(spec, [s["sd"] for s in A["sd"][al]])
    big = [c for c in A["cells"][al] if c["n"] >= F.small]
    for c in A["cells"][al]:
        if c["n"] < F.small:
            F.mark_small(akey(f"cells.{al}", {"cntry": c["cntry"], "sd": c["sd"]}) + ".n", "left out")
    ck = lambda c, f: F.val(akey(f"cells.{al}", {"cntry": c["cntry"], "sd": c["sd"]}) + "." + f)
    xmax = float(np.ceil(max([c["p_hi"] for c in big] + [r["p_hi"] for r in areas]) * 10) / 10)
    S = xmax / 0.5
    ex = list(spec["figures"].get("examples") or [])[1:]
    H_C, H_SD, GAP = 4.2, 1.0, 0.2
    heights = [H_C] + [H_SD] * len(ids)
    tops = np.concatenate([[0], -np.cumsum(np.array(heights) + GAP)])[:-1]
    centres = tops - np.array(heights) / 2
    fig, ax = plt.subplots(figsize=(10.5, 3.6 + 0.95 * len(ids)))
    ys = centres[0] + np.linspace(H_C * 0.46, -H_C * 0.46, len(cn))
    for r, y in zip(cn, ys):
        col = C_GROUP if r.get("group") else C_OTHER
        p, lo, hi, ear = ak(r, "p"), ak(r, "p_lo"), ak(r, "p_hi"), ak(r, "EAR")
        ax.hlines(y, lo, hi, color=col, lw=1.0, alpha=0.35, zorder=1)
        ax.plot([p, ear], [y, y], color=col, lw=1.2, alpha=0.9, zorder=2)
        ax.plot(p, y, "o", ms=4.5, color=col, zorder=3)
        ax.plot(ear, y, "o", ms=4.5, color=col, mfc="white", mew=1.2, zorder=3)
        ax.text(min(p, ear) - 0.004 * S, y, F.lab(akey(f"areas.{al}", {"cntry": r["cntry"]}) + ".cntry", "t"),
                fontsize=6.3, va="center", ha="right", color="0.15", zorder=4)
    ax.axhline(tops[0] - H_C - GAP / 2, color="black", lw=1.0, zorder=0)
    labels = []
    for b, s in enumerate(ids, start=1):
        x = sorted([c for c in big if c["sd"] == s], key=lambda c: c["p"])
        c0 = centres[b]
        ys = c0 + np.linspace(H_SD * 0.42, -H_SD * 0.42, len(x)) if x else []
        if x:
            p_min, p_max = x[0]["p"], x[-1]["p"]
            ext_lo = [c["cntry"] for c in x if c["p"] == p_min and c["cntry"] not in ex]
            ext_hi = [c["cntry"] for c in x if c["p"] == p_max and c["cntry"] not in ex]
        for c, y in zip(x, ys):
            col = C_GROUP if next(r for r in areas if r["cntry"] == c["cntry"]).get("group") else C_OTHER
            p, lo, hi = ck(c, "p"), ck(c, "p_lo"), ck(c, "p_hi")
            ax.hlines(y, lo, hi, color=col, lw=1.0, alpha=0.35, zorder=1)
            ax.plot(p, y, "o", ms=4.5, color=col, zorder=3)
            name = None
            if c["cntry"] in ex:
                name = c["cntry"]
            elif ext_lo and c["cntry"] == ext_lo[0]:
                name = ", ".join(ext_lo)
            elif ext_hi and c["cntry"] == ext_hi[0]:
                name = ", ".join(ext_hi)
            if name:
                ax.text(p + 0.003 * S, y, name, fontsize=6.2, va="center", ha="left", color="0.15", zorder=4,
                        bbox=dict(boxstyle="square,pad=0.08", fc="white", ec="none", alpha=0.85))
        tick = F.val(akey(f"sd.{al}", {"sd": s}) + ".p")
        ax.plot([tick] * 2, [c0 - H_SD * 0.5, c0 + H_SD * 0.5], color="black", lw=1.6, zorder=2)
        if b < len(ids):
            ax.axhline(tops[b] - H_SD - GAP / 2, color="0.85", lw=0.7, zorder=0)
        labels.append(F.lab(akey(f"sd.{al}", {"sd": s}) + ".label", "t"))
    prev = F.val(f"{al}.prevalence") / 100
    vl = ax.axvline(prev, color="k", ls="--", lw=1, zorder=0)
    lab = ax.text(prev, tops[0] + 0.35, F.lab(f"{al}.prevalence", "1%"), ha="center", va="bottom", fontsize=10, zorder=5,
                  bbox=WHITE)                                                                          # F6
    ax.set_yticks(centres, [f"{F.Ap[:1].upper()}{F.Ap[1:]}\ncrude (filled)\nstandardised (open)"] + labels, fontsize=10)
    cw = o["case_words"]["plural"]
    ax.set_xlabel(f"{cw[:1].upper()}{cw[1:]} (%)", fontsize=12)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f}")
    ax.set_xlim(-0.012 * S, xmax)
    ax.set_ylim(centres[-1] - H_SD * 0.6, tops[0] + 0.9)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(left=False)
    h = []
    if F.group_label:
        h += [plt.Line2D([], [], marker="o", ls="", color=C_GROUP, label=F.group_label),
              plt.Line2D([], [], marker="o", ls="", color=C_OTHER, label=f"Other {F.A}")]
    h += [plt.Line2D([], [], marker="o", ls="", color="0.3", mfc="white", label=f"{F.A[:1].upper()}{F.A[1:]}, standardised for composition (EAR)"),
          plt.Line2D([], [], color="black", lw=1.6, label=f"Stratum, all {F.Ap} pooled")]
    ax.legend(handles=h, frameon=False, loc="upper right", fontsize=9.5)
    fig.tight_layout()
    lay = Layout(F, fig, ax)                                                                             # G7
    lay.label_on_line("the overall share", lab, vl)
    lay.check()
    out = outfile(outdir, spec["id"], f"fig3a_{al}")
    save(fig, out)
    return out + ".png"


def draw_one(R, spec, al, outdir, log):
    """v1.5.0 (task item c; D5 of the plan): Figure 3a of a design with one grouping, Question 1: a row for each group,
    the areas (array areas) or the strata (array sd), ordered by share, with its Wilson 95% interval, and the overall share
    as a dashed line. In design strata a stratum below settings.small_stratum is not drawn, as in the bands of the strata
    of Figure 3a; every area is drawn, as in its top band."""
    from hub import spec as specmod
    F = Fig(R, spec, f"fig3a_{al}", log)
    o = F.outcome(al)
    areas = specmod.design(spec) == "areas"
    arr, sk, lk = (("areas", "cntry", "area_name") if areas else ("sd", "sd", "label"))
    rows = R.A[arr][al]
    key = lambda r, f: akey(f"{arr}.{al}", {sk: r[sk]}) + "." + f
    if not areas:
        for r in rows:
            if r["n"] < F.small:
                F.mark_small(key(r, "n"), "left out")
        rows = [r for r in rows if r["n"] >= F.small]
    rows = sorted(rows, key=lambda r: r["p"])
    xmax = float(np.ceil(max(r["p_hi"] for r in rows) * 10) / 10)
    fig, ax = plt.subplots(figsize=(8.5, 1.6 + 0.22 * len(rows)))
    ys = np.arange(len(rows))[::-1]                                     # F6 (D7): the lowest share at the top
    for r, y in zip(rows, ys):
        p, lo, hi = F.val(key(r, "p")), F.val(key(r, "p_lo")), F.val(key(r, "p_hi"))
        ax.hlines(y, lo, hi, color=C_OTHER, lw=1.2, alpha=0.45, zorder=1)
        ax.plot(p, y, "o", ms=4.5, color=C_OTHER, zorder=3)
    ax.set_yticks(ys, [F.lab(key(r, lk), "t") for r in rows], fontsize=8.5)
    prev = F.val(f"{al}.prevalence") / 100
    vl = ax.axvline(prev, color="k", ls="--", lw=1, zorder=0)
    lab = ax.text(prev, len(rows) - 0.2, F.lab(f"{al}.prevalence", "1%"), ha="center", va="bottom", fontsize=9.5,
                  zorder=5, bbox=WHITE)                                                                # F6
    cw = o["case_words"]["plural"]
    ax.set_xlabel(f"{cw[:1].upper()}{cw[1:]} (%)", fontsize=11)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f}")
    ax.set_xlim(0, xmax)
    ax.set_ylim(-0.8, len(rows) + 0.6)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    lay = Layout(F, fig, ax)                                                                             # G7
    lay.label_on_line("the overall share", lab, vl)
    lay.check()
    out = outfile(outdir, spec["id"], f"fig3a_{al}")
    save(fig, out)
    return out + ".png"
