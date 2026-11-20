# Figure S2 of SI-B, a spider-web figure. One panel per sociodemographic stratum; 24 spokes, one per country,
# ordered clockwise by the EAR of the country (its composition-standardised prevalence); three open spirals: country
# EAR (blue), additive expectation (EAR + shared ARD component, green) and observed prevalence (black). The area between
# expected and observed is the modification of the ARD, orange in both directions (observed outside the
# expected: the country widens the difference; inside: it narrows it). Expected values below zero are drawn at
# zero (floor of the scale). Countries whose modification exceeds 1.96 binomial standard errors of the cell are
# in bold with a filled marker; the others in plain type with a hollow marker.
# Run: python figS2_radar_modification.py. Output: figS2_radar_modification.png/.pdf, next to this script.
import os, sys, numpy as np, pandas as pd, matplotlib

import os as _os
# The table and the labels are located relative to this file, and the figure is
# written next to it, so the script runs from any directory.
# The figure needs only the n and the cases of each stratum.
_AQUI = _os.path.dirname(_os.path.abspath(__file__))
_TABLA = _os.path.join(_AQUI, "..", "SI-7_Data", "ESS_tabla_estratos_n_casos.csv")
_LABELS = _os.path.join(_AQUI, "labels_sd_A.csv")


matplotlib.use('Agg'); import matplotlib.pyplot as plt
mode = 'all'
t = pd.read_csv(_TABLA); y = 'salud_mala'; t = t[t.outcome == y]
g = t.groupby(['cntry', 'strata_sociodem_id']).agg(n=('n', 'sum'), cases=('cases', 'sum')).reset_index()
g['p'] = g.cases / g.n; g = g.drop(columns='cases')
ear = g.groupby('cntry').p.mean() * 100; g['D'] = g.p * 100 - g.cntry.map(ear); delta = g.groupby('strata_sociodem_id').D.mean()
# the column of the labels file keeps its original name
lab = pd.read_csv(_LABELS).set_index('sd_A').label
BLUE, GREEN, ORANGE = '#4c72b0', '#55a868', '#dd8452'
order = ear.sort_values().index
# 'all': columns 1-2 men, 3-4 women; rows 1-2 no difficulty, 3-4 difficulty; within each 2x2 block the four age groups
# (15-29, 30-44 / 45-59, 60+). strata_sociodem_id = 2*age + 1 (no difficulty) or 2*age + 2 (difficulty), + 8 for women.
def cell(r, c):
    age = 2 * (r % 2) + (c % 2); return 2 * age + (1 if r < 2 else 2) + (8 if c >= 2 else 0)
STRATA = {'two': [16, 1], 'four': [16, 8, 14, 6], 'all': [cell(r, c) for r in range(4) for c in range(4)]}[mode]
ncol = {'two': 2, 'four': 2, 'all': 4}[mode]; nrow = int(np.ceil(len(STRATA) / ncol))
size = {'two': (13, 6.8), 'four': (12, 12.5), 'all': (16.5, 17.5)}[mode]
fig, axes = plt.subplots(nrow, ncol, figsize=size, subplot_kw=dict(polar=True)); axes = np.array(axes).ravel()
fs = 7.5 if mode == 'all' else 10
for ax, s in zip(axes, STRATA):
    sub = g[g.strata_sociodem_id == s].set_index('cntry').loc[order]
    lev = ear.loc[sub.index].values; exp = np.maximum(lev + delta[s], 0); obs = sub.p.values * 100
    K = len(sub); th = np.linspace(0, 2 * np.pi, K, endpoint=False)
    ax.fill_between(th, exp, obs, color=ORANGE, alpha=0.5, lw=0)
    ax.plot(th, lev, color=BLUE, lw=1.5, label='country EAR')
    ax.plot(th, exp, color=GREEN, lw=1.5, label='expected = country EAR + shared ARD component')
    ax.plot(th, obs, color='black', lw=1.8, label='observed')
    # binomial SE with the Agresti-Coull adjustment (cases + 1)/(n + 2), so that cells with no cases do not get SE = 0
    pa = (sub.p.values * sub.n.values + 1) / (sub.n.values + 2); se = np.sqrt(pa * (1 - pa) / sub.n.values) * 100
    concl = np.abs(obs - exp) > 1.96 * se
    ms = 10 if mode == 'all' else 16
    ax.scatter(th[concl], obs[concl], color='black', s=ms, zorder=5)
    ax.scatter(th[~concl], obs[~concl], facecolor='white', edgecolor='black', s=ms, lw=0.8, zorder=5)
    ax.set_xticks(th); ax.set_xticklabels(sub.index, fontsize=fs)
    for t, c in zip(ax.get_xticklabels(), concl): t.set_fontweight('bold' if c else 'normal')
    ax.set_theta_zero_location('N'); ax.set_theta_direction(-1)
    ax.set_ylim(0, 46); ax.set_yticks([10, 20, 30, 40]); ax.set_rlabel_position(10); ax.tick_params(axis='y', labelsize=fs - 1)
    ttl = lab[s].split(', ')[1] + ' years' if mode == 'all' else lab[s]
    ax.set_title(f'{ttl}\nshared ARD component {delta[s]:+.1f} points', fontsize=fs + 2.5, pad=14 if mode == 'all' else 18)
for ax in axes[len(STRATA):]: ax.set_visible(False)
if mode == 'all':
    fig.text(0.27, 0.965, 'Men', ha='center', fontsize=14, fontweight='bold'); fig.text(0.75, 0.965, 'Women', ha='center', fontsize=14, fontweight='bold')
    fig.text(0.008, 0.72, 'No income difficulty', va='center', rotation=90, fontsize=13, fontweight='bold')
    fig.text(0.008, 0.28, 'Income difficulty', va='center', rotation=90, fontsize=13, fontweight='bold')
    fig.add_artist(plt.Line2D([0.505, 0.505], [0.04, 0.95], color='0.3', lw=1.2, transform=fig.transFigure))
    fig.add_artist(plt.Line2D([0.02, 0.99], [0.50, 0.50], color='0.3', lw=1.2, transform=fig.transFigure))
h, l = axes[0].get_legend_handles_labels()
h += [plt.Line2D([], [], marker='o', color='black', ls='', ms=5, label='|modification| > 1.96 SE (country in bold)'),
      plt.Line2D([], [], marker='o', mfc='white', mec='black', ls='', ms=5, label='within 1.96 SE')]
l = [x.get_label() for x in h]
fig.legend(h, l, loc='lower center', ncol=5, frameon=False, fontsize=fs + 1.5, bbox_to_anchor=(0.5, 0.0))
if mode != 'all': fig.suptitle('Poor or very poor self-rated health (%) by country, one sociodemographic stratum per panel.', fontsize=fs + 2, y=0.995)
fig.tight_layout(rect=(0.02, 0.04, 1, 0.955)); out = _os.path.join(_AQUI, 'figS2_radar_modification')
fig.savefig(out + '.png', dpi=300); fig.savefig(out + '.pdf'); print('ok', out)
