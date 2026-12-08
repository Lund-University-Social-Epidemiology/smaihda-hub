"""
hub/figures/common.py: what the figures of the full report share.

Every figure draws stored values of the locked results file and nothing else. A value is read with Fig.val(key),
which records the key and the value, and a number printed on a figure is written with Fig.lab(key, spec), which
records the key, the spec and the text. The records of all figures go to <ID>_figures_keys.csv, and
hub/check_report.check_figures() reads every key again from the locked file and compares. The figures order and
colour stored values and choose the axis limits from them. They compute no measure.

Starts from SI-6_Figures/_mapa_comun_VT.py (VT package v1.9.1), itself the waiting-time adaptation of _mapa_comun.py
of the ESS package (SI-6_Figures of S1 File of the ESS preprint). Adaptations (each change from the VT module):
  G1. The values come from the arrays of the locked file (areas, sd, cells, examples, re), not from the stratum
      table: the share, its Wilson interval, the EAR, the stratum ARD, the shared component, the modification
      component and the flags of hub/derived.py are those the engine and SI-2c computed.
  G2. The rows of the grid are the areas of the outcome ordered by their EAR, the columns the sociodemographic strata
      in the order of the figures (figures.category_order of the spec, else the order of the spec); the first
      dimension heads the groups of columns (VT: women and men), and the tick labels name the other dimensions.
  G3. The colour group of the spec (area.group) in place of Norra sjukvårdsregionen; the strata below
      settings.small_stratum have the dotted outline (VT: fewer than 30 contacts).
  G4. Every value drawn and every number printed passes through Fig.val() or Fig.lab() (see above).
  G5. The strata below settings.small_stratum are treated in each figure as SMALL_RULE states (VT and ESS: left out
      of Figure 3a, outlined in Figures 3b, 3c and S1, hollow in Figure S9, drawn as the others in Figures 2 and S2),
      each recorded with Fig.mark_small(), and the sentence of the full report is written from the same rule
      (small_sentence()), so that hub/check_report.check_figures() can compare the sentence, the rule and the
      figures (Johan's review of part 7c, item 1).
  G6. The strata below settings.minn (P7, Johan, 2026-11-21) are treated in each figure that draws the size-standardised
      decomposition as MINN_RULE states, since their stratum ARD, modification component and expected share do not
      exist (hub/derived.py D10): hatched in Figures 3b and 3c, their spoke left out of Figure S2. Each is recorded
      with Fig.mark_minn(), and the sentence of the full report is written from the same rule (minn_sentence()), so
      that hub/check_report.check_figures() compares the sentence, the rule and the figures as for G5. Every other
      figure draws them by their share or their deviation from the crude share, as the other strata (Figures 3a, S1
      and S9, under the rule of G5), and Figure 2 never shows one (hub/build_results.py R14).
  G7. v1.6.0 (task items 3.1 to 3.3; #9 c, d, f, G3, G4, G6; D8 of the plan): Layout, the geometric check of a figure,
      run by Figures 1 and 3a before they are saved: every text of a box lies inside its box and no two boxes overlap;
      every arrowhead ends on the edge of a box and each box but the first receives exactly one; a label that a line
      crosses lies on an opaque white ground drawn above the line. Each check is written to the record of the figures
      as a row with the spec "layout" ("ok" or the problem), and hub/check_report.check_figures() fails a row that is
      not "ok" (C37).
Unchanged: the grid of dibujar() (colour map RdBu_r centred on zero, values in the cells, bold for the flagged cells,
the dotted outline, the extra row of Figure 3b, the line between the groups of columns, the colour bar, the legend),
the colours of Figure 3a (blue for the group, orange for the other areas) and the formats of the cell labels.
"""
import csv
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                   # noqa: E402
from matplotlib.patches import Rectangle                          # noqa: E402

from hub import spec as specmod                                   # noqa: E402

C_GROUP, C_OTHER = "#1f77b4", "#ff7f0e"                           # the colours of Figure 3a (VT, ESS)

# G5: how each figure treats the strata below settings.small_stratum (VT figure programs: fig3a leaves them out,
# fig3b, fig3c and figS1 outline them, fig4_shrinkage draws them hollow, figS2_radar and fig2 draw every stratum
# with individuals as the others).
SMALL_RULE = {"fig2": "drawn", "fig3a": "left out", "fig3b": "outlined", "fig3c": "outlined", "figS1": "outlined",
              "figS2": "drawn", "figS9": "hollow"}
SMALL_WORDS = [("left out", "left out of"), ("outlined", "outlined with a dotted line in"), ("hollow", "drawn hollow in"),
               ("drawn", "drawn as the other strata in")]
# G6: how each figure that draws the size-standardised decomposition treats the strata below settings.minn
MINN_RULE = {"fig3b": "hatched", "fig3c": "hatched", "figS2": "left out"}
MINN_WORDS = [("hatched", "hatched in"), ("left out", "left out of")]
FIG_ORDER = ["fig1", "fig2", "fig3a", "fig3b", "fig3c", "figS1", "figS2", "figS9"]


def fig_label(fids):
    """'Figure 3a' or 'Figures 3b, 3c and S1' for figure ids."""
    n = [f[3:] for f in sorted(fids, key=FIG_ORDER.index)]
    return ("Figure " if len(n) == 1 else "Figures ") + (n[0] if len(n) == 1 else ", ".join(n[:-1]) + " and " + n[-1])


def small_sentence(spec, fids):
    """The sentence of the full report on the small strata, for the figures produced (fids: figure ids), written from
    SMALL_RULE (G5). Empty when no figure of the rule is produced."""
    from hub import spec as specmod
    areas = specmod.design(spec) == "areas"           # v1.5.0 (D5): in design areas Figure 3a draws every area
    have = [f for f in set(fids) if f in SMALL_RULE and not (areas and f == "fig3a")]
    if not have:
        return ""
    parts = []
    for how, words in SMALL_WORDS:
        fs = [f for f in have if SMALL_RULE[f] == how]
        if fs:
            parts.append(f"{words} {fig_label(fs)}")
    body = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]
    subj = spec["area"]["plural"][:1].upper() + spec["area"]["plural"][1:] if areas else "Strata"
    return f"{subj} with fewer than {spec['settings']['small_stratum']} {spec['units']['plural']} are {body}."


def minn_sentence(spec, fids):
    """The sentence of the full report on the strata below settings.minn, for the figures produced (G6). Empty when no
    figure of the rule is produced; the full report writes it only where an outcome has such strata."""
    have = [f for f in set(fids) if f in MINN_RULE]
    if not have:
        return ""
    parts = []
    for how, words in MINN_WORDS:
        fs = [f for f in have if MINN_RULE[f] == how]
        if fs:
            parts.append(f"{words} {fig_label(fs)}")
    body = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]
    mn = spec["settings"]["minn"]                                   # v1.4.0, J5: minn 1 by a rule of the request
    return (f"Strata with fewer than {mn} {spec['units']['singular' if mn == 1 else 'plural']}, which have no stratum ARD, "
            f"modification component or expected share, are {body}.")
plt.rcParams["font.family"] = "DejaVu Sans"


def akey(arr, sel):
    return f"arrays.{arr}[{';'.join(f'{k}={v}' for k, v in sel.items())}]"


class Fig:
    """Key access for one figure. LOG collects (figure, key, spec, written) for every figure of a run."""

    def __init__(self, R, spec, name, log):
        self.R, self.spec, self.name, self.log = R, spec, name, log
        self.A, self.Ap = spec["area"]["label"], spec["area"]["plural"]
        self.U = spec["units"]["plural"]
        self.small = spec["settings"]["small_stratum"]
        self.minn = spec["settings"]["minn"]
        g = spec["area"].get("group")
        self.group_label = g["label"] if g else None

    def val(self, key):
        v = self.R.lookup(key)[0]
        self.log.append((self.name, key, "value", repr(v)))
        return v

    def lab(self, key, spec):
        s = self.R.render(key, spec)[0]
        self.log.append((self.name, key, spec, s))
        return s

    def mark_small(self, key, how):
        """Records a stratum below settings.small_stratum and how the figure treats it (G5); key ends in .n."""
        if how != SMALL_RULE[self.name.split("_")[0]]:
            raise ValueError(f"{self.name}: a small stratum {how}, the rule says {SMALL_RULE[self.name.split('_')[0]]}")
        self.log.append((self.name, key, "small", how))

    def mark_minn(self, key, how):
        """Records a stratum below settings.minn and how the figure treats it (G6); key ends in .n."""
        if how != MINN_RULE[self.name.split("_")[0]]:
            raise ValueError(f"{self.name}: a stratum below minn {how}, the rule says {MINN_RULE[self.name.split('_')[0]]}")
        self.log.append((self.name, key, "minn", how))

    def outcome(self, al):
        return next(o for o in self.spec["outcomes"] if o["alias"] == al)


def sd_order(spec, sd_ids):
    """The sociodemographic strata in the order of the figures (G2), and for each its category labels by dimension."""
    order = spec["figures"].get("category_order") or {}
    dims = spec["sociodemographic"]
    pos = {}
    for d in dims:
        labs = order.get(d["name"]) or [c["label"] for c in d["categories"]]
        pos[d["name"]] = {lab: i for i, lab in enumerate(labs)}
    idx = specmod.sociodem_index(spec)
    cats = {v["sd"]: labs for labs, v in idx.items()}
    keyf = lambda s: tuple(pos[d["name"]][lab] for d, lab in zip(dims, cats[s]))
    ids = sorted(sd_ids, key=keyf)
    return ids, cats


def display(spec, dim_i, label):
    c = next(c for c in spec["sociodemographic"][dim_i]["categories"] if c["label"] == label)
    return str(c.get("display", c["label"]))


def columns(spec, sd_ids):
    """(ordered ids, tick labels, groups) of the grid: groups are (first column, last column, label of the first
    dimension)."""
    ids, cats = sd_order(spec, sd_ids)
    ndim = len(spec["sociodemographic"])
    ticks = ["\n".join(display(spec, i, cats[s][i]) for i in range(1, ndim)) if ndim > 1 else display(spec, 0, cats[s][0])
             for s in ids]
    groups = []
    if ndim > 1:
        for j, s in enumerate(ids):
            lab = display(spec, 0, cats[s][0])
            if groups and groups[-1][2] == lab:
                groups[-1][1] = j
            else:
                groups.append([j, j, lab])
    return ids, ticks, groups


def fmt_cell(F, key):
    """The label of a heat-map cell: the value in percentage points with its sign, 0.0 near zero (VT _fmt)."""
    return F.lab(key, "+1")


def heatmap(F, M, keys, bold, n, row_labels, row_group, ticks, groups, lim, bar_label, out, extra=None, below=None):
    """dibujar() of the VT module: M (rows x columns) in percentage points, keys of the cells (None where empty),
    bold flags, sizes, row labels, the group flag of each row, the column ticks and groups, the colour limit, the
    label of the colour bar, the output path without extension, an extra row (label, values, keys), and the cells
    below settings.minn whose value does not exist (G6: hatched, recorded with mark_minn)."""
    R_, C_ = M.shape
    fig = plt.figure(figsize=(max(7.3, 0.42 * C_ + 2.6), max(8.2, 0.33 * R_ + 1.3)))
    ax = fig.add_axes([0.235, 0.215, 0.75, 0.735])
    cmap = plt.get_cmap("RdBu_r").copy()
    cmap.set_bad("white")
    if extra is None:
        Mv, rows_ax, labels_ax = M, R_, list(row_labels)
    else:
        Mv = np.vstack([M, np.full((1, C_), np.nan), np.asarray(extra[1], float)[None, :]])
        rows_ax, labels_ax = R_ + 2, list(row_labels) + ["", extra[0]]
    im = ax.imshow(Mv, cmap=cmap, vmin=-lim, vmax=lim, aspect="auto")
    for i in range(R_):
        for j in range(C_):
            v = M[i, j]
            if below is not None and below[i][j]:                                              # G6
                ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, fc="0.97", ec="0.55", hatch="////", lw=0, zorder=0.5))
                F.mark_minn(below[i][j], "hatched")
                if n[i, j] < F.small:
                    ax.add_patch(Rectangle((j - 0.43, i - 0.40), 0.86, 0.80, fill=False, ls=(0, (1, 1)), ec="0.1", lw=0.8))
                    F.mark_small(below[i][j], "outlined")
                continue
            if v != v:
                ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, fc="0.9", ec="none", zorder=0.5))
                ax.text(j, i, "no\ndata", ha="center", va="center", fontsize=4.6, color="0.1")
                continue
            ax.text(j, i, fmt_cell(F, keys[i][j]), ha="center", va="center", fontsize=6.0,
                    fontweight="bold" if bold[i, j] else "normal", color="white" if abs(v) > 0.55 * lim else "0.1")
            if n[i, j] < F.small:
                ax.add_patch(Rectangle((j - 0.43, i - 0.40), 0.86, 0.80, fill=False, ls=(0, (1, 1)), ec="0.1", lw=0.8))
                F.mark_small(keys[i][j].rsplit(".", 1)[0] + ".n", "outlined")
    if extra is not None:
        for j in range(C_):
            v = Mv[R_ + 1, j]
            ax.text(j, R_ + 1, fmt_cell(F, extra[2][j]), ha="center", va="center", fontsize=6.0,
                    color="white" if abs(v) > 0.55 * lim else "0.1")
    ax.set_xticks(np.arange(-0.5, C_, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, rows_ax, 1), minor=True)
    ax.grid(which="minor", color="white", lw=1.0)
    ax.tick_params(which="minor", length=0)
    for g0, g1, glab in groups:
        if g0 > 0:
            if extra is None:
                ax.axvline(g0 - 0.5, color="black", lw=1.3)
            else:
                ax.vlines(g0 - 0.5, -0.5, R_ - 0.5, color="black", lw=1.3)
                ax.vlines(g0 - 0.5, R_ + 0.5, R_ + 1.5, color="black", lw=1.3)
        ax.text((g0 + g1) / 2, -0.8, glab, ha="center", va="bottom", fontsize=8.5, fontweight="bold")
    ax.set_xticks(range(C_), ticks, fontsize=6.3)
    ax.set_yticks(range(rows_ax), labels_ax, fontsize=7.3)
    if extra is not None:
        ax.get_yticklabels()[-1].set_fontweight("bold")
    ax.tick_params(axis="x", length=0, pad=2)
    ax.tick_params(axis="y", length=0, pad=14)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    if F.group_label:
        for i, g in enumerate(row_group):
            ax.plot(-0.8, i, marker="s", ms=4.0, color=C_GROUP if g else C_OTHER, clip_on=False, zorder=5)
    ax.set_xlim(-0.5, C_ - 0.5)
    ax.set_ylim(rows_ax - 0.5, -0.5)
    cax = fig.add_axes([0.235, 0.10, 0.75, 0.016])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=list(range(-lim, lim + 1, 10 if lim >= 10 else 5)))
    cb.ax.tick_params(labelsize=7, length=2)
    cb.set_label(bar_label, fontsize=7.5)
    cb.outline.set_visible(False)
    h = []
    if F.group_label:
        h += [plt.Line2D([], [], marker="s", ls="", color=C_OTHER, ms=5, label=f"Other {F.Ap}"),
              plt.Line2D([], [], marker="s", ls="", color=C_GROUP, ms=5, label=F.group_label)]
    h += [Rectangle((0, 0), 1, 1, fill=False, ls=(0, (1, 1)), ec="0.1", lw=0.8, label=f"Fewer than {F.small} {F.U}")]
    if below is not None and any(any(r) for r in below):                                       # G6
        h += [Rectangle((0, 0), 1, 1, fc="0.97", ec="0.55", hatch="////", lw=0,
                        label=f"Fewer than {F.minn} {F.U}: no value (minn)")]
    fig.legend(handles=h, loc="lower center", ncol=4 if len(h) > 3 else 3, frameon=False, fontsize=7, bbox_to_anchor=(0.59, 0.005))
    save(fig, out)


class Layout:
    """G7 (v1.6.0, D8): the geometric check of a figure. Register the boxes with their texts (box()), the arrows by the
    point where their head ends (arrow()) and the labels that a line crosses (label_on_line()); check() measures them
    with the renderer of the figure, in pixels, and writes one row per check to the record of the figures."""
    TOL = 1.0                                                     # px at the dpi of the figure

    def __init__(self, F, fig, ax):
        self.F, self.fig, self.ax = F, fig, ax
        self.boxes, self.arrows, self.crossed = [], [], []

    def box(self, name, patch, texts, receives=True):
        """A box (a patch), the texts drawn in it, and whether an arrow must end at it (the first box of a flow does not)."""
        self.boxes.append((name, patch, list(texts), receives))

    def arrow(self, x1, y1):
        """The point, in data coordinates, where the head of an arrow ends."""
        self.arrows.append((x1, y1))

    def label_on_line(self, name, text, line):
        self.crossed.append((name, text, line))

    def problems(self):
        """The problems found, as (check, text): 'text in box', 'boxes overlap', 'arrowheads', 'label on line'."""
        r = self.fig.canvas.get_renderer()
        t, out = self.TOL, []
        ext = {name: patch.get_window_extent(r) for name, patch, _, _ in self.boxes}
        for name, patch, texts, _ in self.boxes:
            b = ext[name]
            for tx in texts:
                e = tx.get_window_extent(r)
                if e.x0 < b.x0 - t or e.x1 > b.x1 + t or e.y0 < b.y0 - t or e.y1 > b.y1 + t:
                    out.append(("text in box", f"{name}: {tx.get_text()[:50]!r} outside its box by "
                                               f"{max(b.x0 - e.x0, e.x1 - b.x1, b.y0 - e.y0, e.y1 - b.y1):.1f} px"))
        names = [b[0] for b in self.boxes]
        for i, a in enumerate(names):
            for b_ in names[i + 1:]:
                A, B = ext[a], ext[b_]
                if min(A.x1, B.x1) - max(A.x0, B.x0) > t and min(A.y1, B.y1) - max(A.y0, B.y0) > t:
                    out.append(("boxes overlap", f"{a} and {b_}"))
        heads = {name: 0 for name in names}
        for x1, y1 in self.arrows:
            X, Y = self.ax.transData.transform((x1, y1))
            on = [name for name in names
                  if ext[name].x0 - t <= X <= ext[name].x1 + t and ext[name].y0 - t <= Y <= ext[name].y1 + t
                  and not (ext[name].x0 + t < X < ext[name].x1 - t and ext[name].y0 + t < Y < ext[name].y1 - t)]
            if len(on) != 1:
                out.append(("arrowheads", f"an arrowhead at ({x1:.1f}, {y1:.1f}) ends on no box"))
            for name in on:
                heads[name] += 1
        for name, _, _, receives in self.boxes:
            if heads[name] != (1 if receives else 0):
                out.append(("arrowheads", f"{name}: {heads[name]} arrowheads end at it, {1 if receives else 0} expected"))
        for name, tx, line in self.crossed:
            e = tx.get_window_extent(r)
            xy = line.get_transform().transform(line.get_xydata())
            crosses = (min(xy[:, 0]) <= e.x1 and max(xy[:, 0]) >= e.x0 and min(xy[:, 1]) <= e.y1 and max(xy[:, 1]) >= e.y0)
            bp = tx.get_bbox_patch()
            ground = (bp is not None and bp.get_facecolor()[:3] == (1.0, 1.0, 1.0) and bp.get_facecolor()[3] >= 0.99
                      and tx.get_zorder() > line.get_zorder())
            if crosses and not ground:
                out.append(("label on line", f"{name}: {tx.get_text()!r} is crossed by its line"))
        return out

    def check(self):
        """Writes one row per check to the record of the figures: 'ok' or the problems found."""
        found = self.problems()
        for c in ("text in box", "boxes overlap", "arrowheads", "label on line"):
            if c == "label on line" and not self.crossed or c != "label on line" and not self.boxes:
                continue
            bad = [x for k, x in found if k == c]
            self.F.log.append((self.F.name, "layout." + c.replace(" ", "_"), "layout", "; ".join(bad) or "ok"))
        return found


def save(fig, out, **kw):
    fig.savefig(out + ".png", dpi=200, **kw)
    fig.savefig(out + ".pdf", **kw)
    plt.close(fig)


def write_log(log, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["figure", "key", "spec", "written"])
        w.writerows(log)
    return path


def pct_axis(ax):
    ax.xaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f}")


def outfile(outdir, pid, name):
    return os.path.join(outdir, f"{pid}_{name}")
