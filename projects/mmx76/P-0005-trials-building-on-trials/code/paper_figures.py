"""Figures 1 and 2 of the P-0005 manuscript.
Usage: python3 paper_figures.py <results/rediscovery_checks.tsv> <manuscript.md> <figures folder>

Figure 1 (citation) reads the sensitivity table out of the manuscript, because the tables behind the
citation analysis were never saved in this repository. Figure 2 (later trials) reads rediscovery_checks.tsv."""
import re, sys, pathlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt, pandas as pd
CHECKS, MS, OUT = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3]); OUT.mkdir(exist_ok=True)
INK, MUTED, GRID, BLUE, GRAY = '#0b0b0b', '#52514e', '#e4e3df', '#2a78d6', '#a9a8a2'
plt.rcParams.update({'font.size': 9.5, 'axes.edgecolor': '#c9c8c2', 'axes.labelcolor': INK, 'xtick.color': MUTED,
                     'ytick.color': INK, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.spines.left': False, 'ytick.major.size': 0, 'axes.titlesize': 9.5})

# Figure 1: median citation index and odds ratio per doubling, by sample
text = pathlib.Path(MS).read_text(); rows = []
for line in text[text.index('**Table S1.'):].splitlines():
    c = [x.strip() for x in line.strip('|').split('|')]
    if len(c) == 8 and re.match(r'(Main|S\d)', c[0]):
        num = lambda s: [float(x) for x in re.findall(r'\d\.\d+', s)]
        rows.append((c[0].replace('Main', 'Main sample').split(': ')[-1], num(c[3]), num(c[6])))
assert len(rows) == 7
fig, ax = plt.subplots(1, 2, figsize=(7.4, 3.3), sharey=True)
for i, (name, med, odds) in enumerate(rows):
    y = -i
    for a, (m, lo, hi) in zip(ax, (med, odds)):
        a.plot([lo, hi], [y, y], color=BLUE, lw=2, solid_capstyle='round'); a.plot(m, y, 'o', color=BLUE, ms=6)
ax[0].set_yticks([-i for i in range(7)], [r[0][0].upper() + r[0][1:] for r in rows])
ax[0].set_xlim(-0.008, 0.25); ax[0].axvline(0.21, color=MUTED, ls=(0, (4, 3)), lw=1)
ax[0].text(0.206, -5.6, 'Earlier\nestimate, 0.21', ha='right', va='center', color=MUTED, fontsize=8.5)
ax[1].set_xlim(0.5, 1.03); ax[1].axvline(1, color=MUTED, ls=(0, (4, 3)), lw=1)
ax[1].text(0.99, -5.6, 'No\nchange', ha='right', va='center', color=MUTED, fontsize=8.5)
ax[0].set_xlabel('Median share of\ncitable trials cited'); ax[1].set_xlabel('Odds ratio per doubling\nof citable trials')
for a, l in zip(ax, 'ab'):
    a.grid(axis='x', color=GRID, lw=.8); a.set_axisbelow(True); a.set_title(f'({l})', loc='left', fontweight='bold')
fig.tight_layout(); fig.savefig(OUT / 'fig1-citation.png', dpi=200); plt.close(fig)

# Figure 2: participants in later trials, all of them and those of the original comparison 3 or more years later
d = pd.read_csv(CHECKS, sep='\t'); pre = d[d.analysis == 'pre-registered'].set_index('dataset')
sub = d[d.analysis.str.startswith('same comparison')].set_index('dataset')
sets = [('karner2014', 'Tiotropium, COPD'), ('lau1992', 'Streptokinase,\nmyocardial infarction'),
        ('anand1999', 'Oral anticoagulants,\ncoronary artery disease'), ('li2007', 'Magnesium,\nmyocardial infarction'),
        ('damico2009', 'Antibiotics,\nintensive care')]
fig, a = plt.subplots(figsize=(7.4, 3.7)); T = P = 0
for i, (s, name) in enumerate(sets):
    b = sub.loc[s] if s in sub.index else pre.loc[s]
    late = (0, 0) if s == 'li2007' else (int(b.after_3plus_trials), int(b.after_3plus_participants))
    T += late[0]; P += late[1]
    for dy, (t, n), col in ((.19, (int(pre.loc[s].trials_after), int(pre.loc[s].participants_after)), GRAY), (-.19, late, BLUE)):
        a.barh(-i + dy, n / 1000, height=.34, color=col)
        note = f'{t} trials' if t else ('None: crossing not supported' if s == 'li2007' else 'None')
        a.text(n / 1000 + .2, -i + dy, note, va='center', color=INK, fontsize=8.5)
assert (T, P) == (18, 16395)
a.set_yticks([-i for i in range(5)], [n for _, n in sets]); a.set_xlim(0, 22)
a.set_xlabel('Participants in trials published after the evidence crossed the boundary (thousands)')
a.grid(axis='x', color=GRID, lw=.8); a.set_axisbelow(True)
a.legend([plt.Rectangle((0, 0), 1, 1, color=c) for c in (GRAY, BLUE)],
         ['All later trials', 'Original comparison, 3 or more years later'], loc='lower right', frameon=False, fontsize=9)
fig.tight_layout(); fig.savefig(OUT / 'fig2-later-trials.png', dpi=200)
