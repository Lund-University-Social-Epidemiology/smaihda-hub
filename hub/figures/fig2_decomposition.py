"""
hub/figures/fig2_decomposition.py: Figure 2 of the ESS article (Example 1), for one outcome. The same
sociodemographic position, the stratum with the largest shared stratum ARD component, in the example areas of the
spec: each observed share (white bar) is the exact sum of the four terms to its left, the reference p*, the area
ARD*, the shared stratum ARD component and the stratum ARD modification component. The CCI, G and CMI labels point
at the components whose variances they summarise.

Starts from SI-6_Figures/fig2_didactic_decomposition_VT.py (VT package v1.9.1). Adaptations: D1. the terms from the
array examples.<o>.fig2 of the locked file through Fig.val() and their labels through Fig.lab() (VT: computed from
the stratum table); D2. the example areas of the spec (figures.examples) and their names; the stratum is the one
build_results.py chose by the same rule (largest shared component); D3. the words of the spec and the terms of the
ESS preprint ("Reference", "ARD*", "Shared ARD component", "ARD modification component"); D4. the output
<ID>_fig2_<o>.png and .pdf; D5. the outcome label in the title as the spec gives it, never lower-cased
(Johan's review of 65c3feb, 2026-11-22). Unchanged: the bars, the dotted joins, the vertical axis computed from the values, the
CCI, G and CMI labels on the last panel.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from hub.figures.common import Fig, akey, outfile, save

COL = {"ref": "0.75", "area": "#4c72b0", "add": "#55a868", "mod": "#dd8452"}


def draw(R, spec, al, outdir, log):
    F = Fig(R, spec, f"fig2_{al}", log)
    o = F.outcome(al)
    cells = R.A["examples"][al]["fig2"]["cells"]
    base = [akey(f"examples.{al}.fig2.cells", {"cntry": c["cntry"]}) for c in cells]
    v = lambda b, f: 100 * F.val(b + "." + f)
    for b, c in zip(base, cells):
        if c["n"] < F.small:
            F.mark_small(b + ".n", "drawn")
    top = max(max(v(b, "pstar"), v(b, "EAR"), v(b, "expected"), v(b, "p")) for b in base)
    ymax = float(np.ceil((top + 5) / 5) * 5)
    fig, axes = plt.subplots(1, len(base), figsize=(4.6 * len(base), 5.2), sharey=True)
    axes = np.atleast_1d(axes)
    A = F.A[:1].upper() + F.A[1:]
    for n_, (ax, b) in enumerate(zip(axes, base)):
        comp = [("Reference,\np*", b + ".pstar", "1", "ref"), (f"{A}\nARD*", b + ".ARD", "+1", "area"),
                ("Shared\nARD\ncomponent", b + ".delta", "+1", "add"), ("ARD\nmodification\ncomponent", b + ".gamma", "+1", "mod")]
        level = 0
        lv = []
        for kx, (lab, key, sp, col) in enumerate(comp):
            val = 100 * F.val(key)
            if col == "ref":
                ax.add_patch(Rectangle((kx - 0.35, 0), 0.7, val, fc=COL[col], ec="black", lw=0.8))
                level = val
                ax.text(kx, val + ymax * 0.026, F.lab(key, sp), ha="center", fontsize=10.5)
            else:
                y0 = level if val >= 0 else level + val
                ax.add_patch(Rectangle((kx - 0.35, y0), 0.7, abs(val), fc=COL[col], ec="black", lw=0.8))
                ax.plot([kx - 1 + 0.35, kx - 0.35], [level, level], color="black", lw=0.7, ls=":")
                ax.text(kx, max(level, level + val) + ymax * 0.026, F.lab(key, sp), ha="center", fontsize=10.5)
                level += val
            lv.append(level)
        p = 100 * F.val(b + ".p")
        ax.add_patch(Rectangle((4 - 0.35, 0), 0.7, p, fc="white", ec="black", lw=1.4))
        ax.plot([3.35, 4 - 0.35], [level, level], color="black", lw=0.7, ls=":")
        ax.text(4, p + ymax * 0.026, F.lab(b + ".p", "1"), ha="center", fontsize=11, fontweight="bold")
        if n_ == len(base) - 1:
            arr = dict(arrowstyle="-", color="0.25", lw=0.9, shrinkA=0, shrinkB=0)
            for kk, (share, col) in enumerate((("CCI", "area"), ("G", "add"), ("CMI", "mod")), start=1):
                mid = (lv[kk - 1] + lv[kk]) / 2
                ax.annotate(share, xy=(kk - 0.25, mid), xytext=(kk - 0.7, min(max(lv[kk - 1], lv[kk]) + ymax * 0.16, ymax * 0.96)),
                            fontsize=10.5, fontweight="bold", color=COL[col], ha="center", arrowprops=arr)
        ax.set_xticks(range(5))
        ax.set_xticklabels([c[0] for c in comp] + [f"Observed\nshare\n(n = {F.lab(b + '.n', 'n')})"], fontsize=9)
        ax.set_title(F.lab(b + ".area_name", "t"), fontsize=12, fontweight="bold")
        ax.tick_params(axis="y", labelsize=10)
        ax.set_xlim(-0.65, 4.65)
        ax.set_ylim(0, ymax)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    cw = o["case_words"]["plural"]
    axes[0].set_ylabel(f"{cw[:1].upper()}{cw[1:]} (%)", fontsize=10.5)
    fig.suptitle(f"The same sociodemographic position in the example {F.Ap}: {F.lab(al + '.d.delta_max_sd', 'stratum')} "
                 f"({o['label']})", fontsize=10.5, y=0.995)                      # D5
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    out = outfile(outdir, spec["id"], f"fig2_{al}")
    save(fig, out)
    return out + ".png"
