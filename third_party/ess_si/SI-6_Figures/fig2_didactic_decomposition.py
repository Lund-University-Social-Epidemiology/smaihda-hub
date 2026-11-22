# Figure 2: the observed prevalence of three C-SD strata (the same sociodemographic position in three
# countries, ordered by country level) split into the EU reference, the country ARD*, the shared ARD component and the ARD
# modification component. The first two terms are country terms (they add up to the level of the country, its EAR), the last two
# stratum terms (they add up to the deviation of the stratum in that country); the dashed line marks the expected
# prevalence (07-10-2026). Values from the stratum table (../SI-7_Data/ESS_tabla_estratos_n_casos.csv), poor or very poor SRH.
# Output: fig2_didactic_decomposition.png and fig_didactic_decomposition.pdf/.svg, next to this script.
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import pandas as pd, os

import os as _os
# The table and the labels are located relative to this file, and the figures are
# written next to it, so the script runs from any directory.
# The figure needs only the n and the cases of each stratum.
_AQUI = _os.path.dirname(_os.path.abspath(__file__))
_TABLA = _os.path.join(_AQUI, "..", "SI-7_Data", "ESS_tabla_estratos_n_casos.csv")
_LABELS = _os.path.join(_AQUI, "labels_sd_A.csv")


t = pd.read_csv(_TABLA); t = t[t.outcome == "salud_mala"]
g = t.groupby(["cntry", "strata_sociodem_id"]).agg(n=("n", "sum"), cases=("cases", "sum")).reset_index()
g["p"] = g.cases / g.n; g = g.drop(columns="cases")
m = g.p.mean(); pc = g.groupby("cntry").p.mean(); g["dA"] = g.p - g.cntry.map(pc)
delta = g.groupby("strata_sociodem_id").dA.mean(); g["gamma"] = g.dA - g.strata_sociodem_id.map(delta)
SD = 16; cells = [("GR", "Greece"), ("SE", "Sweden"), ("HR", "Croatia")]
plt.rcParams["font.family"] = "DejaVu Sans"
fig, axes = plt.subplots(1, 3, figsize=(16.0, 6.3), sharey=True)
COL = {"ref": "0.75", "country": "#4c72b0", "add": "#55a868", "mod": "#dd8452"}
for ax, (cc, name) in zip(axes, cells):
    r = g[(g.cntry == cc) & (g.strata_sociodem_id == SD)].iloc[0]
    comp = [("EU\nreference\n$p^*$", m * 100, "ref"),
            ("Country\nARD*", (pc[cc] - m) * 100, "country"),
            ("Shared\nARD\ncomponent\n$\\delta_{SD}$", delta[SD] * 100, "add"),
            ("ARD\nmodification\ncomponent\n$\\gamma_{stratum}$", r.gamma * 100, "mod")]
    x = 0; level = 0
    for k, (lab, val, key) in enumerate(comp):
        if key == "ref":
            ax.add_patch(Rectangle((k - 0.35, 0), 0.7, val, fc=COL[key], ec="black", lw=0.8)); level = val
            ax.text(k, val + 1.2, f"{val:.1f}", ha="center", fontsize=10.5)
        else:
            y0 = level if val >= 0 else level + val
            ax.add_patch(Rectangle((k - 0.35, y0), 0.7, abs(val), fc=COL[key], ec="black", lw=0.8))
            ax.plot([k - 1 + 0.35, k - 0.35], [level, level], color="black", lw=0.7, ls=":")
            ax.text(k, max(level, level + val) + 1.2, "0.0" if abs(val) < 0.05 else f"{val:+.1f}", ha="center", fontsize=10.5)
            level += val
    k = 4
    ax.add_patch(Rectangle((k - 0.35, 0), 0.7, r.p * 100, fc="white", ec="black", lw=1.4))
    ax.plot([3.35, k - 0.35], [level, level], color="black", lw=0.7, ls=":")
    ax.text(k, r.p * 100 + 1.2, f"{r.p*100:.1f}", ha="center", fontsize=11, fontweight="bold")
    expected = (pc[cc] + delta[SD]) * 100      # the level of the country plus the shared ARD component
    ax.plot([k - 0.45, k + 0.45], [expected, expected], color="black", lw=1.3, ls=(0, (4, 2)), zorder=5)
    ax.text(k + 0.47, expected, f"expected\n{expected:.1f}", ha="left", va="center", fontsize=8.5)
    # two blocks (07-10-2026): country terms and stratum terms
    for x0, x1, txt in ((-0.35, 1.35, "Country terms\n= $p^*_{country}$ (EAR)"),
                        (1.65, 3.35, "Stratum ARD, $\\Delta_{stratum}$\n= $\\delta_{SD} + \\gamma_{stratum}$")):
        yb = 50
        ax.plot([x0, x0, x1, x1], [yb - 1.0, yb, yb, yb - 1.0], color="0.2", lw=1.0, clip_on=False)
        ax.text((x0 + x1) / 2, yb + 0.6, txt, ha="center", va="bottom", fontsize=8.6, color="0.15")
    if cc == "HR":   # the three variance shares, each pointing at its coloured component
        arr = dict(arrowstyle="-", color="0.25", lw=0.9, shrinkA=0, shrinkB=0)
        ax.annotate("CCI", xy=(0.75, 10.7), xytext=(0.3, 20), fontsize=10.5, fontweight="bold", color=COL["country"], ha="center", arrowprops=arr)
        ax.annotate("G", xy=(1.7, 24), xytext=(1.05, 33), fontsize=10.5, fontweight="bold", color=COL["add"], ha="center", arrowprops=arr)
        ax.annotate("CMI", xy=(2.7, 37), xytext=(2.0, 43.5), fontsize=10.5, fontweight="bold", color=COL["mod"], ha="center", arrowprops=arr)
    ax.set_xticks(range(5)); ax.set_xticklabels([c[0] for c in comp] + [f"Observed\nprevalence\n$p_{{stratum}}$\n(n = {int(r.n)})"], fontsize=8.8)
    ax.set_title(name, fontsize=12, fontweight="bold")
    ax.tick_params(axis="y", labelsize=10)
    ax.set_xlim(-0.65, 5.0); ax.set_ylim(0, 56)
    for s in ["top", "right"]: ax.spines[s].set_visible(False)
axes[0].set_ylabel("Poor health (%)", fontsize=10.5)
fig.suptitle("The same intersectional position in three countries: women aged 60 or over in a household with income difficulties", fontsize=10.5, y=0.995)
fig.tight_layout(rect=(0, 0, 1, 0.96))
fig.savefig(_os.path.join(_AQUI, "fig2_didactic_decomposition.png"), dpi=300); fig.savefig(_os.path.join(_AQUI, "fig_didactic_decomposition.pdf")); fig.savefig(_os.path.join(_AQUI, "fig_didactic_decomposition.svg"))
print("ok", round(m*100,2), round(delta[SD]*100,2))
