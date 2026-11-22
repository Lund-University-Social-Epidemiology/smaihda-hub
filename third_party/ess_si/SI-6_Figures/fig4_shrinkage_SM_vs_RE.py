"""Figure 4. Observed stratum proportions (simple means) and shrunken predictions of the
random-effects MAIHDA for the 384 country-sociodemographic strata, for the three outcomes.

The random-intercept logistic model is fitted by SI-4b_compare_re_R.R (SI-4) from the
published stratum table, in binomial form; this program draws the observed proportion and
the shrunken prediction of every stratum. It needs R with the lme4 package.

Run: python fig4_shrinkage_SM_vs_RE.py
Writes fig4_shrinkage_SM_vs_RE.png next to this program.
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

AQUI = os.path.dirname(os.path.abspath(__file__))
TABLA = os.path.join(AQUI, "..", "SI-7_Data", "ESS_tabla_estratos_n_casos.csv")
SI9 = os.path.join(AQUI, "..", "SI-4_R", "SI-4b_compare_re_R.R")
OUTCOMES = ["salud_mala", "salud_regular_mala", "limitacion"]
TITLES = ["Poor or very poor SRH", "Fair, poor or very poor SRH", "Activity limitation"]
SMALL_N = 30

rs = shutil.which("Rscript") or (sorted(glob.glob(r"C:\Program Files\R\R-*\bin\Rscript.exe")) or [None])[-1]
if not rs:
    raise SystemExit("Rscript not found. The random-effects model is fitted in R (lme4).")


def rpath(p):
    return os.path.abspath(p).replace("\\", "/")


panels = []
with tempfile.TemporaryDirectory() as td:
    code = ['source("%s")' % rpath(SI9)]
    for oc in OUTCOMES:
        code += ['invisible(capture.output(r <- compare_re("%s", "%s", "stratum", 7)))' % (rpath(TABLA), oc),
                 's <- r$strata; s$prevalence <- r$prevalence',
                 'write.csv(s, "%s", row.names = FALSE)' % rpath(os.path.join(td, "s_%s.csv" % oc))]
    rfile = os.path.join(td, "fig4.R")
    open(rfile, "w", encoding="utf-8").write("\n".join(code) + "\n")
    res = subprocess.run([rs, "--vanilla", rfile], capture_output=True, text=True)
    if res.returncode != 0:
        raise SystemExit("Error in R:\n" + res.stderr[-2000:])
    for oc in OUTCOMES:
        panels.append((oc, pd.read_csv(os.path.join(td, "s_%s.csv" % oc))))

k = len(panels)
fig, axes = plt.subplots(1, k, figsize=(5.2 * k, 4.6), sharey=False)
axes = np.atleast_1d(axes)
for ax, (oc, t), i in zip(axes, panels, range(k)):
    t = t.sort_values(["p_re", "p_sm"]).reset_index(drop=True)
    x = np.arange(1, len(t) + 1)
    sm = t["p_sm"] * 100
    re = t["p_re"] * 100
    prev = t["prevalence"].iloc[0] * 100
    big = t["n"] >= SMALL_N
    ax.vlines(x, np.minimum(sm, re), np.maximum(sm, re), color="0.7", lw=0.6, zorder=1)
    ax.axhline(prev, color="0.25", lw=0.9, ls="--", zorder=2)
    ax.plot(x[big], sm[big], "o", ms=2.6, color="black", zorder=3,
            label=f"Observed proportion (SM), n \u2265 {SMALL_N}")
    ax.plot(x[~big], sm[~big], "o", ms=3.2, mfc="white", mec="black", mew=0.8, zorder=3,
            label=f"Observed proportion (SM), n < {SMALL_N}")
    ax.plot(x[big], re[big], "o", ms=2.6, color="#d95f02", zorder=4, label="Shrunken prediction (RE)")
    ax.plot(x[~big], re[~big], "o", ms=3.2, mfc="white", mec="#d95f02", mew=0.8, zorder=4)
    ax.set_xlabel("Country-sociodemographic strata, ordered by shrunken prediction")
    ax.set_ylabel("Prevalence (%)")
    ax.set_title(f"{TITLES[i]}  (prevalence {prev:.1f}%)", fontsize=10)
    ax.text(len(t) * 0.02, prev, "population prevalence", fontsize=7, color="0.25", va="bottom")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0, len(t) + 1)
    ax.text(0.02, 0.97, f"n < {SMALL_N}: {int((~big).sum())} of {len(t)} strata", transform=ax.transAxes,
            fontsize=7.5, va="top")
    print(f"{oc}: {len(t)} strata, {int((~big).sum())} with n < {SMALL_N}, prevalence {prev:.1f}%")
axes[0].legend(loc="upper left", bbox_to_anchor=(0, 0.92), fontsize=7.5, frameon=False)
fig.tight_layout()
fig.savefig(os.path.join(AQUI, "fig4_shrinkage_SM_vs_RE.png"), dpi=300, bbox_inches="tight")
print("written fig4_shrinkage_SM_vs_RE.png")
