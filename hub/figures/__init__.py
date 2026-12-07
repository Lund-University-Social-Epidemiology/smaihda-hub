"""
hub/figures: the figures of the full report, drawn from the locked results file.

  Figure 1    flow into the analytical sample                         fig1_flow.py          every level
  Figure 2    Example 1, the four terms of an observed share         fig2_decomposition.py every level (with examples)
  Figure 3a   shares by area and by stratum (Questions 1 and 2)      fig3a_shares.py       every level
  Figure 3b   stratum ARD, area by stratum (Question 2)              heatmaps.py           publication
  Figure 3c   stratum ARD modification component (Question 2)        heatmaps.py           publication
  Figure S1   deviation from the crude share of the area (SI-B)      heatmaps.py           publication
  Figure S2   modification components as observed and expected       figS2_radar.py        publication
  Figure S9   simple means against random effects (S4 Text)          figS9_shrinkage.py    publication

The level standard draws Figures 1, 2 and 3a; the level publication the full ESS set (project instructions).
run() writes the figures, their PDF versions and <ID>_figures_keys.csv, the record of every value drawn and every
number printed, which hub/check_report.check_figures() checks against the locked file.

Run: python -m hub.figures --spec <spec.yaml> --out <folder>   (after hub/build_results.py)
"""
import json
import os

from hub import keys as K, spec as specmod
from hub.figures import common, fig1_flow, fig2_decomposition, fig3a_shares, figS2_radar, figS9_shrinkage, heatmaps

ORDER = ["fig1", "fig2", "fig3a", "fig3b", "fig3c", "figS1", "figS2", "figS9"]
PUBLICATION_ONLY = {"fig3b", "fig3c", "figS1", "figS2", "figS9"}


def run(spec_path, outdir):
    """Draws the figures of the level of the spec. Returns (spec, list of (id, outcome alias or None, png path),
    path of the keys record)."""
    spec = specmod.load(spec_path)
    specmod.check_lock(spec_path, outdir if os.path.exists(specmod.lock_path(spec_path, outdir)) else None)
    with open(os.path.join(outdir, f"{spec['id']}_results_locked.json"), encoding="utf-8") as f:
        R = K.Results(json.load(f), spec)
    pub = spec.get("level") == "publication"
    log, out = [], []
    out.append(("fig1", None, fig1_flow.draw(R, spec, outdir, log)))
    if specmod.one_grouping(spec):                    # v1.5.0 (D5): Figures 1, 3a and, at level publication, S9
        for o in spec["outcomes"]:
            out.append(("fig3a", o["alias"], fig3a_shares.draw_one(R, spec, o["alias"], outdir, log)))
        if pub:
            p = figS9_shrinkage.draw(R, spec, outdir, log)
            if p:
                out.append(("figS9", None, p))
        kp = common.write_log(log, os.path.join(outdir, f"{spec['id']}_figures_keys.csv"))
        return spec, out, kp
    for o in spec["outcomes"]:
        al = o["alias"]
        if R.A.get("examples", {}).get(al):
            out.append(("fig2", al, fig2_decomposition.draw(R, spec, al, outdir, log)))
    for o in spec["outcomes"]:
        out.append(("fig3a", o["alias"], fig3a_shares.draw(R, spec, o["alias"], outdir, log)))
    if pub:
        for which in ("fig3b", "fig3c", "figS1"):
            for o in spec["outcomes"]:
                out.append((which, o["alias"], heatmaps.draw(R, spec, o["alias"], which, outdir, log)))
        for o in spec["outcomes"]:
            out.append(("figS2", o["alias"], figS2_radar.draw(R, spec, o["alias"], outdir, log)))
        p = figS9_shrinkage.draw(R, spec, outdir, log)
        if p:
            out.append(("figS9", None, p))
    kp = common.write_log(log, os.path.join(outdir, f"{spec['id']}_figures_keys.csv"))
    return spec, out, kp
