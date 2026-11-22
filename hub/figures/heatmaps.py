"""
hub/figures/heatmaps.py: the grids of areas by sociodemographic strata, for one outcome.
  Figure 3b  the stratum ARD, Δ, of each A-SD stratum: its deviation from the EAR of its area, with the shared
             stratum ARD component of each SD stratum in a row below. Bold: the Wilson interval of the stratum,
             shifted by the EAR of its area, excludes zero (dev_std_sig).
  Figure 3c  the stratum ARD modification component, γ. Bold: |γ| beyond 1.96 standard errors, computed with
             (cases + 1)/(n + 2) (gamma_sig).
  Figure S1  the deviation from the crude share of the area, which carries its composition. Bold: the engine's rule
             with the Wilson interval shifted by the crude share (dev_crude_sig).
Rows: the areas ordered by EAR, with the EAR (3b, 3c) or the crude share (S1) in brackets.

Starts from SI-6_Figures/fig3b_deviations_heatmap_VT.py, fig3c_modification_heatmap_VT.py and
figS1_deviations_crude_heatmap_VT.py (VT package v1.9.1). Adaptations: H1. the values and the flags from the cells,
areas and sd arrays of the locked file through Fig.val() (VT: computed from the stratum table with the same rules,
which hub/derived.py now applies); H2. the grid of hub/figures/common.py (areas and strata of the spec); H3. the
output <ID>_fig3b_<o>, <ID>_fig3c_<o>, <ID>_figS1_<o> (.png, .pdf); H4. a stratum below settings.minn has no stratum
ARD and no modification component (hub/derived.py D10): hatched in Figures 3b and 3c (G6 of hub/figures/common.py), drawn
in Figure S1, whose deviation from the crude share counts every stratum. Unchanged: the colour limits (the next ten
points above the largest absolute value, five for Figure 3c), the labels of the colour bars, the row in brackets.
"""
import numpy as np

from hub.figures.common import Fig, akey, columns, heatmap, outfile

WHAT = {
    "fig3b": ("Delta", "dev_std_sig", "EAR", 10, "Deviation from the EAR of the {A}, the stratum ARD (percentage points)"),
    "fig3c": ("gamma", "gamma_sig", "EAR", 5, "Stratum ARD modification component, observed minus expected (percentage points)"),
    "figS1": ("d", "dev_crude_sig", "p", 10, "Deviation from the crude share of the {A} (percentage points)"),
}


def draw(R, spec, al, which, outdir, log):
    field, flag, ref, step, bar = WHAT[which]
    F = Fig(R, spec, f"{which}_{al}", log)
    A = R.A
    areas = sorted(A["areas"][al], key=lambda r: r["EAR"])
    ids, ticks, groups = columns(spec, [s["sd"] for s in A["sd"][al]])
    cells = {(c["cntry"], c["sd"]): c for c in A["cells"][al]}
    M = np.full((len(areas), len(ids)), np.nan)
    B = np.zeros(M.shape, bool)
    N = np.full(M.shape, np.inf)
    keys = [[None] * len(ids) for _ in areas]
    below = [[None] * len(ids) for _ in areas]
    for i, r in enumerate(areas):
        for j, s in enumerate(ids):
            if (r["cntry"], s) not in cells:
                continue
            base = akey(f"cells.{al}", {"cntry": r["cntry"], "sd": s})
            if which != "figS1" and cells[(r["cntry"], s)].get("below_minn"):                    # H4
                below[i][j] = base + ".n"
                N[i, j] = F.val(base + ".n")
                continue
            keys[i][j] = base + "." + field
            M[i, j] = 100 * F.val(keys[i][j])
            B[i, j] = bool(F.val(base + "." + flag))
            N[i, j] = F.val(base + ".n")
    rl = []
    for r in areas:
        b = akey(f"areas.{al}", {"cntry": r["cntry"]})
        rl.append(f"{F.lab(b + '.area_name', 't')} ({F.lab(b + '.' + ref, '1')})")
    rg = [bool(r.get("group")) for r in areas]
    extra = None
    if which == "fig3b":
        ek = [akey(f"sd.{al}", {"sd": s}) + ".delta" for s in ids]
        extra = ("Shared stratum\nARD component", [100 * F.val(x) for x in ek], ek)
    lim = int(np.ceil(np.nanmax(np.abs(M)) / step) * step)
    out = outfile(outdir, spec["id"], f"{which}_{al}")
    heatmap(F, M, keys, B, N, rl, rg, ticks, groups, lim, bar.replace("{A}", F.A), out, extra=extra,
            below=below if which != "figS1" else None)
    return out + ".png"
