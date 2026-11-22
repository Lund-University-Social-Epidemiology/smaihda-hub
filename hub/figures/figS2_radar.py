"""
hub/figures/figS2_radar.py: Figure S2 of SI-B, the stratum ARD modification components drawn as observed and
expected shares, for one outcome. One panel per sociodemographic stratum, one spoke per area that holds the
stratum, the areas clockwise by EAR; three spirals: the area EAR (blue), the expected share, EAR plus the shared
stratum ARD component (green), and the observed share (black). The area between expected and observed is the
modification component (orange). Expected shares below zero are drawn at zero. Filled dots and area codes in bold:
the observed share differs from the expected share drawn by more than 1.96 standard errors of the stratum, the
standard error computed with (cases + 1)/(n + 2) (gamma_se of the locked file); hollow dots: within it.

Starts from SI-6_Figures/figS2_radar_modification_VT.py (VT package v1.9.1). Adaptations: S1. the EAR, the expected
and observed shares and the standard error from the cells array of the locked file through Fig.val() (VT: from the
stratum table); the comparison of the observed with the expected share drawn (floored at zero) is the rule of the
ESS and VT figure, applied to the stored values; S2. the panels (Johan, 2026-11-21, decision d): when rule D5 forms
a pair for the outcome, the two categories of the twin dimension stand side by side, the first category in columns
1 and 2 and the second in columns 3 and 4 (S2b, Johan, 2026-11-21, at the step 3 STOP: in the order of
figures.category_order where the spec gives one, else in the order of the spec, so that a report keeps one order in
all its figures; VT: women in columns 1 and 2, as in Figures 3b and 3c, where figS2_radar_VT.py put men first), a row per
pair of the other strata in the order of the figures, with a half row at the end when their count is odd; when no
pair is formed, the order of the figures, four per row; each panel titled with the stratum label and its shared
component; S3. the output <ID>_figS2_<o>.png and .pdf; S4. every stratum with individuals is drawn, as in VT, and
those below settings.small_stratum are recorded (hub/figures/common.py, G5); S5. a stratum below settings.minn has no
expected share and no modification component (hub/derived.py D10): its spoke is left out and recorded (G6). Unchanged: the spirals, the fill, the
markers, the radial limit (the largest observed or expected value, rounded up to the next 5 points, plus 6) and the
legend.
"""

import numpy as np
import matplotlib.pyplot as plt

from hub import spec as specmod
from hub.figures.common import Fig, akey, outfile, save, sd_order

BLUE, GREEN, ORANGE = "#4c72b0", "#55a868", "#dd8452"


def layout(R, spec, al, ids):
    """(row, column) of each stratum (S2). ids: the strata in the order of the figures."""
    dim, _ = specmod.twin_dimension(spec)
    twin = R.S.get(f"{al}.d.gamma_msq_twin_sd", {}).get("value")
    if dim is None or twin is None:
        return {s: divmod(i, 4) for i, s in enumerate(ids)}
    dims = spec["sociodemographic"]
    pos = [d["name"] for d in dims].index(dim)
    first, second = ((spec["figures"].get("category_order") or {}).get(dim)                     # S2b
                     or [c["label"] for c in dims[pos]["categories"]])
    _, cats = sd_order(spec, ids)
    others = []
    for s in ids:
        o = tuple(x for i, x in enumerate(cats[s]) if i != pos)
        if o not in others:
            others.append(o)
    by = {(cats[s][pos], tuple(x for i, x in enumerate(cats[s]) if i != pos)): s for s in ids}
    place = {}
    for j, o in enumerate(others):
        r, c = divmod(j, 2)
        if (first, o) in by:
            place[by[(first, o)]] = (r, c)
        if (second, o) in by:
            place[by[(second, o)]] = (r, 2 + c)
    return place


def draw(R, spec, al, outdir, log):
    F = Fig(R, spec, f"figS2_{al}", log)
    A = R.A
    order = [r["cntry"] for r in sorted(A["areas"][al], key=lambda r: r["EAR"])]
    ids, _ = sd_order(spec, [s["sd"] for s in A["sd"][al]])
    cells = {(c["cntry"], c["sd"]): c for c in A["cells"][al]}
    top = max(max(c["p"], c["expected"]) for c in A["cells"][al] if not c.get("below_minn")) * 100
    rmax = float(np.ceil(top / 5) * 5 + 6)
    ticks = [v for v in range(10, int(rmax), 10)]
    place = layout(R, spec, al, ids)
    ncol = 4 if len(ids) >= 4 else len(ids)
    nrow = max(r for r, _ in place.values()) + 1
    fig, axes = plt.subplots(nrow, ncol, figsize=(4.1 * ncol, 5.0 * nrow), subplot_kw=dict(polar=True))
    axes = np.array(axes).reshape(nrow, ncol)
    used = set(place.values())
    fs = 7.5
    for s in ids:
        ax = axes[place[s]]
        for c in order:                                                                       # S5
            if (c, s) in cells and cells[(c, s)].get("below_minn"):
                F.mark_minn(akey(f"cells.{al}", {"cntry": c, "sd": s}) + ".n", "left out")
        cs = [c for c in order if (c, s) in cells and not cells[(c, s)].get("below_minn")]
        base = [akey(f"cells.{al}", {"cntry": c, "sd": s}) for c in cs]
        for c, b in zip(cs, base):
            if cells[(c, s)]["n"] < F.small:
                F.mark_small(b + ".n", "drawn")
        lev = np.array([100 * F.val(b + ".EAR") for b in base])
        exp = np.maximum(np.array([100 * F.val(b + ".expected") for b in base]), 0)
        obs = np.array([100 * F.val(b + ".p") for b in base])
        se = np.array([100 * F.val(b + ".gamma_se") for b in base])
        concl = np.abs(obs - exp) > 1.96 * se
        th = np.linspace(0, 2 * np.pi, len(cs), endpoint=False)
        ax.fill_between(th, exp, obs, color=ORANGE, alpha=0.5, lw=0)
        ax.plot(th, lev, color=BLUE, lw=1.5, label=f"{F.A} EAR")
        ax.plot(th, exp, color=GREEN, lw=1.5, label=f"expected = {F.A} EAR + shared component")
        ax.plot(th, obs, color="black", lw=1.8, label="observed")
        ax.scatter(th[concl], obs[concl], color="black", s=10, zorder=5)
        ax.scatter(th[~concl], obs[~concl], facecolor="white", edgecolor="black", s=10, lw=0.8, zorder=5)
        ax.set_xticks(th)
        ax.set_xticklabels(cs, fontsize=fs)
        for tl, c in zip(ax.get_xticklabels(), concl):
            tl.set_fontweight("bold" if c else "normal")
        ax.set_theta_zero_location("N")
        ax.set_theta_direction(-1)
        ax.set_ylim(0, rmax)
        ax.set_yticks(ticks)
        ax.set_rlabel_position(10)
        ax.tick_params(axis="y", labelsize=fs - 1)
        sk = akey(f"sd.{al}", {"sd": s})
        ax.set_title(f"{F.lab(sk + '.label', 't')}\nshared component {F.lab(sk + '.delta', '+1')} points", fontsize=fs + 2, pad=14)
    for r in range(nrow):
        for c in range(ncol):
            if (r, c) not in used:
                axes[r, c].set_visible(False)
    h, l = axes[place[ids[0]]].get_legend_handles_labels()
    h += [plt.Line2D([], [], marker="o", color="black", ls="", ms=5, label=f"beyond 1.96 SE ({F.A} in bold)"),
          plt.Line2D([], [], marker="o", mfc="white", mec="black", ls="", ms=5, label="within 1.96 SE")]
    fig.legend(h, [x.get_label() for x in h], loc="lower center", ncol=5, frameon=False, fontsize=fs + 1.5, bbox_to_anchor=(0.5, 0.0))
    fig.tight_layout(rect=(0.02, 0.04, 1, 0.98))
    out = outfile(outdir, spec["id"], f"figS2_{al}")
    save(fig, out)
    return out + ".png"
