"""Figure 3c. Modification of the ARD by the country, gamma, for each
country-sociodemographic stratum, poor or very poor health, in percentage points.

gamma = observed prevalence minus the expected one, where the expected one is the
level of the country (its composition-standardised prevalence, EAR) plus the
shared ARD of the stratum.
Bold: |gamma| exceeds 1.96 binomial standard errors of the cell, computed with
(cases + 1)/(n + 2) so that a cell without cases does not get a zero error; this
is the criterion with which the text counts 20 of the 48. Dotted outline: fewer
than 30 individuals. In brackets, the EAR of the country.
Reads the published stratum table; writes fig3c_modification_heatmap.png/.pdf.
Run: python fig3c_modification_heatmap.py
With an outcome as argument (salud_regular_mala or limitacion) it draws the same figure for that
outcome (SI-C), with the colour scale widened to the next five points above the largest modification,
and writes fig3c_modification_heatmap_<outcome>.png/.pdf.
"""
import os
import sys
sys.dont_write_bytecode = True     # no __pycache__ inside the SI folders
import numpy as np
from _mapa_comun import datos, rejilla, dibujar, NOMBRE, AQUI
OUTCOMES = ("salud_mala", "salud_regular_mala", "limitacion")
OUTCOME = sys.argv[1] if len(sys.argv) > 1 else "salud_mala"
if OUTCOME not in OUTCOMES:
    raise SystemExit("The outcome must be one of: " + ", ".join(OUTCOMES))
SALIDA = "fig3c_modification_heatmap" + ("" if OUTCOME == "salud_mala" else "_" + OUTCOME)

t, crudo, ear = datos(OUTCOME)
t["D"] = 100 * (t.p - t.cntry.map(ear))
t["gam"] = t.D - t.groupby(["sex", "age4", "inc2"]).D.transform("mean")
pa = (t.cases + 1) / (t.n + 2)
t["sig"] = t.gam.abs() > 1.96 * 100 * np.sqrt(pa * (1 - pa) / t.n)
filas = ear.sort_values().index.tolist()
M = rejilla(t, "gam", filas)
S = rejilla(t, "sig", filas).astype(bool)
N = rejilla(t, "n", filas)
etiq = ["%s (%.1f)" % (NOMBRE[x], 100 * ear[x]) for x in filas]
lim = 16 if OUTCOME == "salud_mala" else int(np.ceil(np.abs(M).max() / 5) * 5)
dibujar(M, S, N, filas, etiq, lim,
        "Modification of the ARD, observed minus expected (percentage points)",
        os.path.join(AQUI, SALIDA),
        [-15, -10, -5, 0, 5, 10, 15] if OUTCOME == "salud_mala" else list(range(-lim, lim + 1, 10)))
fila = M.mean(axis=1)
c60 = t[(t.age4 == 4) & (t.inc2 == 2)]
print(OUTCOME, "| Figure 3c: %d cells | |gamma|>1.96 SE: %d | 60+ with difficulties: %d of %d | range %.1f to %.1f | largest row mean %.1e"
      % (M.size, S.sum(), c60.sig.sum(), len(c60), M.min(), M.max(), np.abs(fila).max()))
