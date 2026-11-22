# Figure 3a: prevalence of poor or very poor SRH with the three levels of the SCE in one figure.
# Top band: the 24 countries, one row each, ordered by crude prevalence: filled dot = crude (Wilson CI), open dot =
# composition-standardised prevalence (EAR); the segment between them is the composition gap. Below: the 16
# sociodemographic strata with their country dots (Wilson CI; n>=30), a black tick at the pooled EU prevalence of the
# stratum, the two countries of Figure 2 (SE, HR) labelled, and the countries at the two ends of each band labelled.
# Reads the published stratum table. Output: fig3a_prevalences.png/.pdf, next to this script.
# With an outcome as argument (salud_regular_mala or limitacion) it draws the same figure for that outcome
# (SI-C), with a wider horizontal axis, and writes fig3a_prevalences_<outcome>.png/.pdf.
import numpy as np, pandas as pd, matplotlib, os, sys

import os as _os
# The stratum table and the labels are located relative to this file, and the
# figures are written next to it, so the script runs from any directory.
# The figure needs only the n and the cases of each stratum.
_AQUI = _os.path.dirname(_os.path.abspath(__file__))
_TABLA = _os.path.join(_AQUI, "..", "SI-7_Data", "ESS_tabla_estratos_n_casos.csv")
_LABELS = _os.path.join(_AQUI, "labels_sd_A.csv")
OUTCOMES = ('salud_mala', 'salud_regular_mala', 'limitacion')
OUTCOME = sys.argv[1] if len(sys.argv) > 1 else 'salud_mala'
if OUTCOME not in OUTCOMES:
    raise SystemExit('The outcome must be one of: ' + ', '.join(OUTCOMES))
_SUF = '' if OUTCOME == 'salud_mala' else '_' + OUTCOME


matplotlib.use('Agg'); import matplotlib.pyplot as plt
EU15 = set('AT BE DK FI FR DE GR IE IT LU NL PT ES SE'.split())
C_BLUE, C_ORANGE = '#1f77b4', '#ff7f0e'
_t = pd.read_csv(_TABLA)
tab = (_t[_t.outcome == OUTCOME][['cntry', 'strata_sociodem_id', 'sex', 'age4', 'inc2', 'n', 'cases']]
       .rename(columns={'n': 'N', 'cases': 'n'}).reset_index(drop=True))
p_pop = tab.n.sum() / tab.N.sum(); tab['p'] = tab.n / tab.N
def wilson(n, N, z=1.96):
    p = n / N; den = 1 + z**2 / N
    c = (p + z**2 / (2 * N)) / den; h = z * np.sqrt(p * (1 - p) / N + z**2 / (4 * N**2)) / den
    return c - h, c + h
cn = tab.groupby('cntry').agg(N=('N', 'sum'), n=('n', 'sum')); cn['p'] = cn.n / cn.N
cn['lo'], cn['hi'] = wilson(cn.n.astype(float), cn.N.astype(float)); cn['ear'] = tab.groupby('cntry').p.mean()
cn = cn.sort_values('p')
age = {1: '15-29', 2: '30-44', 3: '45-59', 4: '60+'}
tab['sd_lab'] = tab.sex.map({1: 'M', 2: 'W'}) + ', ' + tab.age4.map(age) + ', ' + tab.inc2.map({1: 'no diff.', 2: 'difficulty'})
orden = [f'{s}, {a}, {r}' for s in ['W', 'M'] for a in ['15-29', '30-44', '45-59', '60+'] for r in ['no diff.', 'difficulty']]
pooled = tab.groupby('sd_lab').apply(lambda x: x.n.sum() / x.N.sum(), include_groups=False)
big = tab[tab.N >= 30].copy(); big['lo'], big['hi'] = wilson(big.n.astype(float), big.N.astype(float))
big['lo'] = np.minimum(big.lo, big.p); big['hi'] = np.maximum(big.hi, big.p)
# horizontal axis: to 50% for poor or very poor SRH, as in Figure 3a; for the other outcomes, to the next tenth
# above the largest upper limit, with the label offsets in proportion
XMAX = 0.5 if OUTCOME == 'salud_mala' else float(np.ceil(max(big.hi.max(), cn.hi.max()) * 10) / 10)
S = XMAX / 0.5

# geometry: heights per band, gap between bands
H_C, H_SD, GAP = 4.2, 1.0, 0.2
heights = [H_C] + [H_SD] * 16
tops = np.concatenate([[0], -np.cumsum(np.array(heights) + GAP)])[:-1]
centres = tops - np.array(heights) / 2
fig, ax = plt.subplots(figsize=(10.5, 15))
# --- country band
k = len(cn); ys = centres[0] + np.linspace(H_C * 0.46, -H_C * 0.46, k)
for (c, r), y in zip(cn.iterrows(), ys):
    colr = C_ORANGE if c in EU15 else C_BLUE
    ax.hlines(y, r.lo, r.hi, color=colr, lw=1.0, alpha=0.35, zorder=1)
    ax.plot([r.p, r.ear], [y, y], color=colr, lw=1.2, alpha=0.9, zorder=2)
    ax.plot(r.p, y, 'o', ms=4.5, color=colr, zorder=3)
    ax.plot(r.ear, y, 'o', ms=4.5, color=colr, mfc='white', mew=1.2, zorder=3)
    ax.text(min(r.p, r.ear) - 0.004 * S, y, c, fontsize=6.3, va='center', ha='right', color='0.15', zorder=4)
ax.axhline(tops[0] - H_C - GAP / 2, color='black', lw=1.0, zorder=0)
# --- stratum bands
for b, lab in enumerate(orden, start=1):
    x = big[big.sd_lab == lab].sort_values('p'); k = len(x); c0 = centres[b]
    ys = c0 + np.linspace(H_SD * 0.42, -H_SD * 0.42, k)
    # the countries at the two ends of the band; if tied, all the tied countries
    p_min, p_max = x.p.min(), x.p.max()
    ext_lo = [c for c in x.cntry[x.p == p_min] if c not in ('SE', 'HR')]
    ext_hi = [c for c in x.cntry[x.p == p_max] if c not in ('SE', 'HR')]
    for (_, r), y in zip(x.iterrows(), ys):
        colr = C_ORANGE if r.cntry in EU15 else C_BLUE
        ax.hlines(y, r.lo, r.hi, color=colr, lw=1.0, alpha=0.35, zorder=1)
        ax.plot(r.p, y, 'o', ms=4.5, color=colr, zorder=3)
        texto = None
        if r.cntry in ('SE', 'HR'):
            texto = r.cntry
        elif ext_lo and r.cntry == ext_lo[0]:
            texto = ', '.join(ext_lo)
        elif ext_hi and r.cntry == ext_hi[0]:
            texto = ', '.join(ext_hi)
        if texto:
            ax.text(r.p + 0.003 * S, y, texto, fontsize=6.2, va='center', ha='left', color='0.15', zorder=4,
                    bbox=dict(boxstyle='square,pad=0.08', fc='white', ec='none', alpha=0.85))
    ax.plot([pooled[lab]] * 2, [c0 - H_SD * 0.5, c0 + H_SD * 0.5], color='black', lw=1.6, zorder=2)
    if b < 16: ax.axhline(tops[b] - H_SD - GAP / 2, color='0.85', lw=0.7, zorder=0)
ax.axvline(p_pop, color='k', ls='--', lw=1, zorder=0)
ax.text(p_pop, tops[0] + 0.35, f'{p_pop*100:.1f}%', ha='center', va='bottom', fontsize=10)
ax.set_yticks(centres, ['Countries\ncrude (filled)\nstandardised (open)'] + orden, fontsize=10)
ax.set_xlabel('Prevalence (%)', fontsize=12); ax.xaxis.set_major_formatter(lambda v, _: f'{v*100:.0f}')
ax.set_xlim(-0.012 * S, XMAX); ax.set_ylim(centres[-1] - H_SD * 0.6, tops[0] + 0.9)
for s in ['top', 'right', 'left']: ax.spines[s].set_visible(False)
ax.tick_params(left=False)
h = [plt.Line2D([], [], marker='o', ls='', color=C_BLUE, label='Post-2004 country'),
     plt.Line2D([], [], marker='o', ls='', color=C_ORANGE, label='EU-15 country'),
     plt.Line2D([], [], marker='o', ls='', color='0.3', mfc='white', label='Country, composition-standardised (EAR)'),
     plt.Line2D([], [], color='black', lw=1.6, label='Stratum, all countries pooled')]
ax.legend(handles=h, frameon=False, loc='upper right', fontsize=9.5)
fig.tight_layout(); fig.savefig(_os.path.join(_AQUI, 'fig3a_prevalences' + _SUF + '.png'), dpi=200); fig.savefig(_os.path.join(_AQUI, 'fig3a_prevalences' + _SUF + '.pdf'))
print('ok', OUTCOME, len(big), 'strata with n>=30; pop prev', round(p_pop*100, 2), '| axis to', XMAX)
