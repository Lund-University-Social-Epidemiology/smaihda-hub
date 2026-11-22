"""Shared parts of Figures 3b and 3c and of Figure S1: the grid of 24 countries by 16 strata.

Rows: the countries ordered by their composition-standardised prevalence (EAR),
from lowest to highest.
Columns: the 16 sociodemographic strata, women on the left and men on the right,
by age and, within each age group, without and with income difficulties.
Everything is computed from the published stratum table (SI/SI-7_Data), with the n
and the cases of each stratum.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

AQUI = os.path.dirname(os.path.abspath(__file__))
TABLA = os.path.join(AQUI, "..", "SI-7_Data", "ESS_tabla_estratos_n_casos.csv")
EU15 = set("AT BE DK FI FR DE GR IE IT LU NL PT ES SE".split())
C_EU15, C_POST = "#ff7f0e", "#1f77b4"          # the colours of Figure 3a
NOMBRE = dict(AT="Austria", BE="Belgium", BG="Bulgaria", HR="Croatia", CY="Cyprus",
              CZ="Czechia", DK="Denmark", EE="Estonia", FI="Finland", FR="France",
              DE="Germany", GR="Greece", HU="Hungary", IE="Ireland", IT="Italy",
              LV="Latvia", LT="Lithuania", NL="Netherlands", PL="Poland",
              PT="Portugal", SK="Slovakia", SI="Slovenia", ES="Spain", SE="Sweden")
EDAD = {1: "15-29", 2: "30-44", 3: "45-59", 4: "60+"}
Z = 1.959963984540054


def datos(outcome="salud_mala"):
    t = pd.read_csv(TABLA)
    t = t[t.outcome == outcome].copy()
    t["p"] = t.cases / t.n
    g = t.groupby("cntry")
    crudo = g.apply(lambda d: d.cases.sum() / d.n.sum(), include_groups=False)
    ear = g.p.mean()
    return t, crudo, ear


def columnas():
    """(sex, age, income) in the order of the columns, and their labels."""
    cols = [(s, a, r) for s in (2, 1) for a in (1, 2, 3, 4) for r in (1, 2)]
    etiq = ["%s\n%s" % (EDAD[a], "no diff." if r == 1 else "diff.") for s, a, r in cols]
    return cols, etiq


def rejilla(t, valor, orden_filas):
    cols, _ = columnas()
    k = t.set_index(["cntry", "sex", "age4", "inc2"])
    M = np.array([[k.loc[(c, s, a, r), valor] for (s, a, r) in cols] for c in orden_filas])
    return M


def _fmt(v):
    return "0.0" if abs(v) < 0.05 else "%+.1f" % v


def dibujar(M, negrita, n, filas, etiq_fila, lim, rotulo_barra, salida, ticks, fila_extra=None):
    """fila_extra = (label, values): one more row below the grid, after a blank row.
    Figure 3b uses it for the shared ARD component of each sociodemographic stratum."""
    cols, etiq = columnas()
    R, C = M.shape
    fig = plt.figure(figsize=(7.3, 8.2))
    ax = fig.add_axes([0.205, 0.215, 0.78, 0.735])
    if fila_extra is None:
        Mv, filas_eje, etiq_eje, cmap = M, R, list(etiq_fila), "RdBu_r"
    else:
        Mv = np.vstack([M, np.full((1, C), np.nan), np.asarray(fila_extra[1], float)[None, :]])
        filas_eje, etiq_eje = R + 2, list(etiq_fila) + ["", fila_extra[0]]
        cmap = plt.get_cmap("RdBu_r").copy()
        cmap.set_bad("white")
    im = ax.imshow(Mv, cmap=cmap, vmin=-lim, vmax=lim, aspect="auto")
    for i in range(R):
        for j in range(C):
            v = M[i, j]
            ax.text(j, i, _fmt(v), ha="center", va="center", fontsize=6.0,
                    fontweight="bold" if negrita[i, j] else "normal",
                    color="white" if abs(v) > 0.55 * lim else "0.1")
            if n[i, j] < 30:
                # small cell: a dotted outline, which does not hide the value
                ax.add_patch(Rectangle((j - 0.43, i - 0.40), 0.86, 0.80, fill=False,
                                       ls=(0, (1, 1)), ec="0.1", lw=0.8))
    if fila_extra is not None:
        for j in range(C):
            v = Mv[R + 1, j]
            ax.text(j, R + 1, _fmt(v), ha="center", va="center", fontsize=6.0,
                    color="white" if abs(v) > 0.55 * lim else "0.1")
    # a white gap between the cells and a line between women and men
    ax.set_xticks(np.arange(-0.5, C, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, filas_eje, 1), minor=True)
    ax.grid(which="minor", color="white", lw=1.0)
    ax.tick_params(which="minor", length=0)
    if fila_extra is None:
        ax.axvline(7.5, color="black", lw=1.3)
    else:
        ax.vlines(7.5, -0.5, R - 0.5, color="black", lw=1.3)
        ax.vlines(7.5, R + 0.5, R + 1.5, color="black", lw=1.3)
    ax.set_xticks(range(C), etiq, fontsize=6.3)
    ax.set_yticks(range(filas_eje), etiq_eje, fontsize=7.3)
    if fila_extra is not None:
        ax.get_yticklabels()[-1].set_fontweight("bold")
    ax.tick_params(axis="x", length=0, pad=2)
    ax.tick_params(axis="y", length=0, pad=12)
    for lado in ("top", "right", "left", "bottom"):
        ax.spines[lado].set_visible(False)
    for x, texto in ((3.5, "Women"), (11.5, "Men")):
        ax.text(x, -0.8, texto, ha="center", va="bottom", fontsize=8.5, fontweight="bold")
    # EU-15 or post-2004: a coloured mark between the name and the grid
    for i, c in enumerate(filas):
        ax.plot(-0.8, i, marker="s", ms=4.0, color=C_EU15 if c in EU15 else C_POST,
                clip_on=False, zorder=5)
    ax.set_xlim(-0.5, C - 0.5)
    ax.set_ylim(filas_eje - 0.5, -0.5)
    cax = fig.add_axes([0.205, 0.10, 0.78, 0.016])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=ticks)
    cb.ax.tick_params(labelsize=7, length=2)
    cb.set_label(rotulo_barra, fontsize=7.5)
    cb.outline.set_visible(False)
    h = [plt.Line2D([], [], marker="s", ls="", color=C_EU15, ms=5, label="EU-15"),
         plt.Line2D([], [], marker="s", ls="", color=C_POST, ms=5, label="Post-2004 accession"),
         Rectangle((0, 0), 1, 1, fill=False, ls=(0, (1, 1)), ec="0.1", lw=0.8,
                   label="Fewer than 30 individuals")]
    fig.legend(handles=h, loc="lower center", ncol=3, frameon=False, fontsize=7,
               bbox_to_anchor=(0.59, 0.005))
    fig.savefig(salida + ".png", dpi=300)
    fig.savefig(salida + ".pdf")
    plt.close(fig)
