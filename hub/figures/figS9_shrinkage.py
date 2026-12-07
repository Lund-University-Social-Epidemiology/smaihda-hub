"""
hub/figures/figS9_shrinkage.py: Figure S9 of S4 Text (level publication). Observed stratum shares (simple means,
black) and the shrunken predictions of the random-effects MAIHDA (orange) of the A-SD strata, ordered by the
shrunken prediction, one panel per outcome. Each vertical segment joins the two values of a stratum. Hollow
markers: strata below settings.small_stratum. Dashed line: the overall share, the threshold of the classification.

Starts from SI-6_Figures/fig4_shrinkage_SM_vs_RE_VT.py (VT package v1.9.1). Adaptations: W1. the predictions from the
array re.<o>.strata of the locked file through Fig.val(), which hub/re_compare.R wrote with compare_re() of the ESS
package (VT: compare_re() run again by the figure program); the overall share from <o>.prevalence; W2. the outcomes
and words of the spec; W3. the output <ID>_figS9.png and .pdf. Unchanged: the ordering, the segments, the markers,
the dashed line and the legend.
"""
import numpy as np
import matplotlib.pyplot as plt

from hub import spec as specmod
from hub.figures.common import Fig, akey, outfile, save


def draw(R, spec, outdir, log):
    F = Fig(R, spec, "figS9", log)
    outs = [o for o in spec["outcomes"] if f"{o['alias']}.strata" in (R.A.get("re") or {})]
    if not outs:
        return None
    fig, axes = plt.subplots(1, len(outs), figsize=(5.2 * len(outs), 4.6))
    axes = np.atleast_1d(axes)
    for ax, o in zip(axes, outs):
        al = o["alias"]
        rows = R.A["re"][f"{al}.strata"]
        base = [akey(f"re.{al}.strata", {"lab": r["lab"]}) for r in rows]
        sm = np.array([100 * F.val(b + ".p_sm") for b in base])
        re_ = np.array([100 * F.val(b + ".p_re") for b in base])
        n = np.array([F.val(b + ".n") for b in base])
        for b, nn in zip(base, n):
            if nn < F.small:
                F.mark_small(b + ".n", "hollow")
        order = np.lexsort((sm, re_))
        sm, re_, n = sm[order], re_[order], n[order]
        x = np.arange(1, len(sm) + 1)
        big = n >= F.small
        prev = F.val(f"{al}.prevalence")
        ax.vlines(x, np.minimum(sm, re_), np.maximum(sm, re_), color="0.7", lw=0.6, zorder=1)
        ax.axhline(prev, color="0.25", lw=0.9, ls="--", zorder=2)
        ax.plot(x[big], sm[big], "o", ms=2.6, color="black", zorder=3, label=f"Observed share (SM), n ≥ {F.small}")
        ax.plot(x[~big], sm[~big], "o", ms=3.2, mfc="white", mec="black", mew=0.8, zorder=3, label=f"Observed share (SM), n < {F.small}")
        ax.plot(x[big], re_[big], "o", ms=2.6, color="#d95f02", zorder=4, label="Shrunken prediction (RE)")
        ax.plot(x[~big], re_[~big], "o", ms=3.2, mfc="white", mec="#d95f02", mew=0.8, zorder=4)
        ax.set_xlabel(("A-SD strata" if not specmod.one_grouping(spec) else                         # v1.5.0, D5
                       specmod.group_words(spec)[1][:1].upper() + specmod.group_words(spec)[1][1:])
                      + ", ordered by the shrunken prediction")
        cw = o["case_words"]["plural"]
        ax.set_ylabel(f"{cw[:1].upper()}{cw[1:]} (%)")
        ax.set_title(o["label"], fontsize=11, fontweight="bold")
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.legend(frameon=False, fontsize=7.5, loc="upper left")
    fig.tight_layout()
    out = outfile(outdir, spec["id"], "figS9")
    save(fig, out)
    return out + ".png"
