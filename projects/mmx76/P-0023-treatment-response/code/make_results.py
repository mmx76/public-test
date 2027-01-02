"""Summary tables and figures for RESULTS.md. Usage: python make_results.py rows.csv folder_with_outputs_of_analyze_and_psychiatry ../results"""
import json, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import analyze as A
from after_results import NAMED

INK, SOFT, GRID, BLUE, GRAY = '#191919', '#666666', '#e6e6e6', '#257de0', '#a8a8a8'
plt.rcParams.update({'font.family': ['Inter', 'DejaVu Sans'], 'font.size': 11, 'axes.edgecolor': GRID, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT,
                     'text.color': INK, 'axes.spines.top': False, 'axes.spines.right': False, 'svg.fonttype': 'path', 'svg.hashsalt': 'p-0023'})
TICKS = [.6, .8, 1, 1.25, 1.6]


def ratio_axis(ax, which, ticks=TICKS):
    a = ax.xaxis if which == 'x' else ax.yaxis
    getattr(ax, f'set_{which}scale')('log'); a.set_major_locator(matplotlib.ticker.FixedLocator(ticks)); a.set_minor_locator(matplotlib.ticker.NullLocator())
    a.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f'{v:g}'))


def save(f, out, name):
    f.savefig(f'{out}/{name}.svg', bbox_inches='tight', metadata={'Date': None}); f.savefig(f'/tmp/{name}.png', dpi=150, bbox_inches='tight'); plt.close(f)


def repeat_figure(t, d, out):
    """Real drugs, next to one made-up study in which the typical drug changes the spread by 10%."""
    from scipy.stats import spearmanr
    rng, tau, studies = np.random.default_rng(7), .24, []
    groups = [d[d.drug == drug].sort_values(['posted', 'nct']).v.values for drug in t.drug]
    for _ in range(501):
        made = []
        for v in groups:
            y = rng.normal(0, .10) + rng.normal(0, np.sqrt(v + tau ** 2)); w = 1 / (v + tau ** 2); h = len(v) // 2
            made.append((np.average(y[:h], weights=w[:h]), np.average(y[h:], weights=w[h:])))
        studies.append((spearmanr(*np.array(made).T)[0], made))
    r, made = sorted(studies, key=lambda x: x[0])[250]                    # the middle one of 501, so that it is typical
    made = np.array(made); print('made-up study: correlation', r)
    f, ax = plt.subplots(1, 2, figsize=(9, 4.7), sharex=True, sharey=True)
    lim = (.42, 2.4)
    for a, (x, y), title in zip(ax, ((t.early, t.late), made.T), ('Real trials', 'Made-up trials where drugs differ')):
        x, y = np.exp(x), np.exp(y); print(title, 'outside the picture:', int(((x < lim[0]) | (x > lim[1]) | (y < lim[0]) | (y > lim[1])).sum()))
        a.axhline(1, color=GRID, lw=1.2, zorder=0); a.axvline(1, color=GRID, lw=1.2, zorder=0)
        a.scatter(x, y, s=38, color=BLUE if title == 'Real trials' else GRAY, edgecolor='white', lw=.8, zorder=2)
        for w in 'xy':
            ratio_axis(a, w, [.5, .75, 1, 1.5, 2])
        a.set_xlim(lim); a.set_ylim(lim); a.set_aspect('equal'); a.set_title(title, fontsize=12, loc='left', color=INK, pad=10)
        a.set_xlabel('Ratio in the earlier trials')
    ax[0].set_ylabel('Ratio in the later trials')
    f.tight_layout(w_pad=2.5); save(f, out, 'figure-1')


def drugs_figure(t, out):
    t = t.sort_values('ratio').reset_index(drop=True); hot = t.drug.isin(NAMED)
    f, a = plt.subplots(figsize=(9, 4.9)); a.axhline(1, color=SOFT, lw=1, zorder=0)
    lo, hi = .42, 2.4
    for on, c, z in ((False, GRAY, 1), (True, BLUE, 3)):
        g = t[hot == on]
        a.vlines(g.index, g.ratio_lo.clip(lo), g.ratio_hi.clip(upper=hi), color=c, lw=2 if on else 1.1, zorder=z, alpha=1 if on else .7)
        a.scatter(g.index, g.ratio, s=34 if on else 14, color=c, edgecolor='white' if on else 'none', lw=.8, zorder=z + 1)
    place = {'metformin': (4, .50, 'left'), 'dexmedetomidine': (1, 1.52, 'left'), 'mometasone': (73, .66, 'center'), 'semaglutide': (80, .58, 'center'), 'lubiprostone': (87, .51, 'center'),
             'deoxycholic acid': (84, 1.98, 'right'), 'exenatide': (93, .64, 'center')}
    for i, r in t[hot].iterrows():
        x, y, ha = place[r.drug]
        a.annotate(r.drug.capitalize(), (i, r.ratio_lo if y < 1 else r.ratio_hi), (x, y), ha=ha, va='center', fontsize=10, color=INK, arrowprops=dict(arrowstyle='-', color=SOFT, lw=.7, shrinkB=1, shrinkA=1))
    ratio_axis(a, 'y', [.5, .75, 1, 1.5, 2]); a.set_ylim(lo, hi); a.set_xlim(-1.5, len(t) + .5); a.set_xticks([])
    a.spines['bottom'].set_visible(False); a.set_ylabel('Spread on the drug divided by\nspread on placebo'); a.set_xlabel(f'{len(t)} drugs, from the lowest ratio to the highest')
    f.tight_layout(); save(f, out, 'figure-2')


def psychiatry_figure(k, c, out):
    f, a = plt.subplots(figsize=(8, 8.6)); a.axvline(1, color=SOFT, lw=1, zorder=0)
    y, ticks = 0, []
    for title, t in (('Drug classes', k), ('Conditions', c)):
        for studied, sub in (('no', 'tested'), ('yes', 'studied before, not tested')):
            g = t[(t.studied == studied) & t.ratio.notna()].sort_values('ratio')
            a.text(.405, y, f'{title}, {sub}', fontsize=10.5, fontweight='bold', color=INK, va='center'); y += 1
            for _, r in g.iterrows():
                col = BLUE if studied == 'no' else GRAY
                a.hlines(y, r.lo, r.hi, color=col, lw=2); a.scatter(r.ratio, y, s=42, color=col, edgecolor='white', lw=.8, zorder=3)
                a.text(.405, y, f'   {r["name"]}', va='center', fontsize=10, color=INK); a.text(1.47, y, f'{int(r.trials)}', va='center', ha='right', fontsize=10, color=SOFT); y += 1
            y += .5
    a.text(1.47, -1, 'Trials', ha='right', va='center', fontsize=10, color=SOFT)
    ratio_axis(a, 'x', [.7, .8, .9, 1, 1.1, 1.25]); a.set_xlim(.40, 1.48); a.set_ylim(y - .3, -1.5); a.set_yticks([]); a.spines['left'].set_visible(False)
    a.set_xlabel('Spread on the drug divided by spread on placebo', x=.68); f.tight_layout(); save(f, out, 'figure-3')


def main(src, outputs, out):
    d, _ = A.clean_rows(pd.read_csv(src)); d = d[d.role == 'main']
    t = pd.read_csv(f'{outputs}/drugs.csv'); s = json.load(open(f'{outputs}/summary.json')); p = json.load(open(f'{outputs}/psychiatry.json'))
    k, c = pd.read_csv(f'{outputs}/classes_out.csv'), pd.read_csv(f'{outputs}/conditions_out.csv')
    keep = t.assign(early_ratio=np.exp(t.early), late_ratio=np.exp(t.late), physical_ratio=np.exp(t.physical_est)).rename(
        columns=dict(k='trials', k_physical='trials_physical', k_pct='trials_percentage_checkable', q='p_corrected', effect_size='average_effect_in_placebo_sds', tau='sd_between_trials'))
    keep['people'] = keep.people
    keep[['drug', 'trials', 'people', 'ratio', 'ratio_lo', 'ratio_hi', 'p', 'p_corrected', 'early_ratio', 'late_ratio', 'trials_physical', 'physical_ratio', 'trials_percentage_checkable',
          'sd_between_trials', 'average_effect_in_placebo_sds', 'shown']].sort_values('p').round(4).to_csv(f'{out}/drugs.csv', index=False)
    k.round(4).to_csv(f'{out}/classes.csv', index=False); c[c.name != 'Other psychiatric conditions'].round(4).to_csv(f'{out}/conditions.csv', index=False)
    rows = [dict(check=n, **{x: r.get(x) for x in ('drugs', 'r', 'lo', 'hi', 'p', 'verdict', 'shown')}) for n, r in
            [('H1', s['H1']), ('H2', s['H2']), ('H3', s['H3']), ('H1, like with like', s['H1_within_kind_and_area'])] + [('H1, ' + n, r) for n, r in s['other_choices'].items()]]
    pd.DataFrame(rows).round(4).to_csv(f'{out}/predictions.csv', index=False)
    rows = [dict(what=n, trials=x['k'], ratio=np.exp(x['est']), lo=np.exp(x['lo']), hi=np.exp(x['hi']), sd_between_trials=x['tau']) for n, x in
            (('all drugs', s['all_drugs']), ('rating scales, psychiatric trials', p['scales_psychiatric']), ('rating scales, other trials', p['scales_other']))]
    rows += [dict(what='antipsychotics, ' + n, trials=x['trials'], ratio=x.get('ratio'), lo=x.get('lo'), hi=x.get('hi'), sd_between_trials=x.get('tau')) for n, x in p['antipsychotics'].items()]
    pd.DataFrame(rows).round(4).to_csv(f'{out}/averages.csv', index=False)
    repeat_figure(t, d, out); drugs_figure(t, out); psychiatry_figure(k, c, out)


if __name__ == '__main__':
    main(*sys.argv[1:4])
