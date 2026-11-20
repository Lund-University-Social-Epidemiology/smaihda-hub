"""Figure S1 of SI-B. Deviation of each country-sociodemographic stratum from the crude
prevalence of its country, in percentage points, poor or very poor health.

The crude prevalence carries the composition of the country, so the deviations of a
country do not average zero but its composition gap, the composition-standardised minus
the crude prevalence. Figure 3b of the article gives the deviations from the
composition-standardised prevalence, which is the level used in the decomposition.
Bold: the Wilson interval of the stratum, shifted by the crude prevalence of its
country, excludes zero (the same criterion as the engine output, STEP 4).
Dotted outline: strata with fewer than 30 individuals. In brackets, the crude
prevalence of the country, which is the reference of the deviations.
Reads the published stratum table; writes figS1_deviations_crude_heatmap.png/.pdf.
Run: python figS1_deviations_crude_heatmap.py
"""
import os
import sys
sys.dont_write_bytecode = True     # no __pycache__ inside the SI folders
import numpy as np
from _mapa_comun import datos, rejilla, dibujar, NOMBRE, Z, AQUI
OUTCOME = "salud_mala"
SALIDA = "figS1_deviations_crude_heatmap"

t, crudo, ear = datos(OUTCOME)
t["dev"] = 100 * (t.p - t.cntry.map(crudo))
k, n = t.cases, t.n
c = (t.p + Z**2 / (2 * n)) / (1 + Z**2 / n)
h = Z * np.sqrt(t.p * (1 - t.p) / n + Z**2 / (4 * n * n)) / (1 + Z**2 / n)
pc = t.cntry.map(crudo)
t["sig"] = (pc < c - h) | (pc > c + h)
filas = ear.sort_values().index.tolist()
M = rejilla(t, "dev", filas)
S = rejilla(t, "sig", filas).astype(bool)
N = rejilla(t, "n", filas)
etiq = ["%s (%.1f)" % (NOMBRE[x], 100 * crudo[x]) for x in filas]
lim = 30
dibujar(M, S, N, filas, etiq, lim,
        "Deviation from the crude prevalence of the country (percentage points)",
        os.path.join(AQUI, SALIDA), list(range(-lim, lim + 1, 10)))
print(OUTCOME, "| Figure S1: %d cells | significant %d of %d (n>=30: %d of %d) | range %.1f to %.1f | scale +-%d"
      % (M.size, S.sum(), S.size, S[N >= 30].sum(), (N >= 30).sum(), M.min(), M.max(), lim))
