"""Figure 3b. Deviation of each country-sociodemographic stratum from the EAR of its
country, in percentage points, poor or very poor health.

The EAR of the country is its composition-standardised prevalence, the plain
mean of its 16 stratum proportions, so the deviations of every country average zero.
Bottom row: the shared ARD component of each sociodemographic stratum, the mean of its column
over the 24 countries. Subtracting it from the deviations gives the modification of
Figure 3c.
Bold: the Wilson interval of the stratum, shifted by the EAR of its country,
excludes zero. Dotted outline: strata with fewer than 30 individuals. In brackets,
the EAR of the country.
Reads the published stratum table; writes fig3b_deviations_heatmap.png/.pdf.
Run: python fig3b_deviations_heatmap.py
With an outcome as argument (salud_regular_mala or limitacion) it draws the same figure for that
outcome (SI-C), with the colour scale widened to the next ten points above the largest deviation,
and writes fig3b_deviations_heatmap_<outcome>.png/.pdf.
Figure S1 of SI-B (figS1_deviations_crude_heatmap.py) draws the deviations from the crude
prevalence of the country instead.
"""
import os
import sys
sys.dont_write_bytecode = True     # no __pycache__ inside the SI folders
import numpy as np
from _mapa_comun import datos, rejilla, dibujar, NOMBRE, Z, AQUI
OUTCOMES = ("salud_mala", "salud_regular_mala", "limitacion")
OUTCOME = sys.argv[1] if len(sys.argv) > 1 else "salud_mala"
if OUTCOME not in OUTCOMES:
    raise SystemExit("The outcome must be one of: " + ", ".join(OUTCOMES))
SALIDA = "fig3b_deviations_heatmap" + ("" if OUTCOME == "salud_mala" else "_" + OUTCOME)

t, crudo, ear = datos(OUTCOME)
t["dev"] = 100 * (t.p - t.cntry.map(ear))
n = t.n
c = (t.p + Z**2 / (2 * n)) / (1 + Z**2 / n)
h = Z * np.sqrt(t.p * (1 - t.p) / n + Z**2 / (4 * n * n)) / (1 + Z**2 / n)
pe = t.cntry.map(ear)
t["sig"] = (pe < c - h) | (pe > c + h)
filas = ear.sort_values().index.tolist()
M = rejilla(t, "dev", filas)
S = rejilla(t, "sig", filas).astype(bool)
N = rejilla(t, "n", filas)
comun = M.mean(axis=0)                  # the shared ARD component of each sociodemographic stratum
etiq = ["%s (%.1f)" % (NOMBRE[x], 100 * ear[x]) for x in filas]
lim = 30 if OUTCOME == "salud_mala" else int(np.ceil(np.abs(M).max() / 10) * 10)
dibujar(M, S, N, filas, etiq, lim,
        "Deviation from the EAR of the country (percentage points)",
        os.path.join(AQUI, SALIDA), list(range(-lim, lim + 1, 10)),
        fila_extra=("Shared ARD\ncomponent", comun))
print(OUTCOME, "| Figure 3b: %d cells | significant %d of %d (n>=30: %d of %d) | range %.1f to %.1f | "
      "largest row mean %.1e | shared ARD component %.1f to %.1f | scale +-%d"
      % (M.size, S.sum(), S.size, S[N >= 30].sum(), (N >= 30).sum(), M.min(), M.max(),
         np.abs(M.mean(axis=1)).max(), comun.min(), comun.max(), lim))
