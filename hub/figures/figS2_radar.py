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
ESS and VT figure, applied to the stored values; S2. the panels in the order of the figures, four per row (VT: men
in columns 1 and 2, women in 3 and 4, rows by pairs of age groups), each titled with the stratum label and its
shared component; S3. the output <ID>_figS2_<o>.png and .pdf. Unchanged: the spirals, the fill, the markers, the
radial limit (the largest observed or expected value, rounded up to the next 5 points, plus 6) and the legend.
"""
import math

import numpy as np
import matplotlib.pyplot as plt

from hub.figures.common import Fig, akey, outfile, save, sd_order

BLUE, GREEN, ORANGE = "#4c72b0", "#55a868", "#dd8452"


def draw(R, spec, al, outdir, log):
    F = Fig(R, spec, f"figS2_{al}", log)
    A = R.A
    order = [r["cntry"] for r in sorted(A["areas"][al], key=lambda r: r["EAR"])]
    ids, _ = sd_order(spec, [s["sd"] for s in A["sd"][al]])
    cells = {(c["cntry"], c["sd"]): c for c in A["cells"][al]}
    top = max(max(c["p"], c["expected"]) for c in A["cells"][al]) * 100
    rmax = float(np.ceil(top / 5) * 5 + 6)
    ticks = [v for v in range(10, int(rmax), 10)]
    ncol = min(4, len(ids))
    nrow = math.ceil(len(ids) / ncol)
    fig, axes = plt.subplots(nrow, ncol, figsize=(4.1 * ncol, 5.0 * nrow), subplot_kw=dict(polar=True))
    axes = np.array(axes).ravel()
    fs = 7.5
    for ax, s in zip(axes, ids):
        cs = [c for c in order if (c, s) in cells]
        base = [akey(f"cells.{al}", {"cntry": c, "sd": s}) for c in cs]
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
    for ax in axes[len(ids):]:
        ax.set_visible(False)
    h, l = axes[0].get_legend_handles_labels()
    h += [plt.Line2D([], [], marker="o", color="black", ls="", ms=5, label=f"beyond 1.96 SE ({F.A} in bold)"),
          plt.Line2D([], [], marker="o", mfc="white", mec="black", ls="", ms=5, label="within 1.96 SE")]
    fig.legend(h, [x.get_label() for x in h], loc="lower center", ncol=5, frameon=False, fontsize=fs + 1.5, bbox_to_anchor=(0.5, 0.0))
    fig.tight_layout(rect=(0.02, 0.04, 1, 0.98))
    out = outfile(outdir, spec["id"], f"figS2_{al}")
    save(fig, out)
    return out + ".png"
