from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

def find_portfolio_root():
    for candidate in Path(__file__).resolve().parents:
        if (candidate / 'index.html').is_file() and (candidate / 'assets').is_dir():
            return candidate
    raise RuntimeError('Could not locate portfolio root from chart source script.')

ROOT = find_portfolio_root()
OUT = ROOT / 'assets' / 'images'
OUT.mkdir(parents=True, exist_ok=True)
BLUE = '#4779A8'
GREEN = '#3F806B'
RED = '#A86B6B'
INK = '#252525'
MUTED = '#686868'
GRID = '#EAEAEA'

plt.rcParams.update({
    'font.family': 'DejaVu Sans',
    'font.size': 12,
    'axes.edgecolor': '#DADADA',
    'axes.labelcolor': MUTED,
    'xtick.color': MUTED,
    'ytick.color': MUTED,
    'text.color': INK,
    'axes.titleweight': 'bold',
    'figure.facecolor': 'white',
    'axes.facecolor': 'white',
})

# 1) Weekly ROAS: leave the tiny-spend partial week off the plotting scale and call it out explicitly.
labels = ['Sep 7–13', 'Sep 14–20', 'Sep 21–27', 'Sep 28–30*']
roas = [4.72, 2.86, 3.08, 3.12]
spend = ['$1,702.65', '$6,551.71', '$4,805.73', '$1,751.71']
fig, ax = plt.subplots(figsize=(16, 7.2), dpi=100)
bars = ax.bar(labels, roas, color=[BLUE, RED, BLUE, BLUE], width=0.58)
ax.set_ylim(0, 5.5)
ax.set_ylabel('Blended ROAS (reported revenue ÷ recorded spend)', labelpad=12)
ax.set_xlabel('Reporting period')
ax.set_yticks(np.arange(0, 5.6, 1))
ax.grid(axis='y', color=GRID, linewidth=1)
ax.set_axisbelow(True)
for b, v, s in zip(bars, roas, spend):
    ax.text(b.get_x()+b.get_width()/2, v+0.12, f'{v:.2f}x', ha='center', va='bottom', fontsize=15, fontweight='bold', color=INK)
    ax.text(b.get_x()+b.get_width()/2, 0.16, s, ha='center', va='bottom', fontsize=10, color='white' if v<3 else '#FFFFFF', fontweight='bold')
ax.text(0.01, 0.98, 'Sep 1–6 partial week: 546.70x on only $13.94 spend — excluded from this scale',
        transform=ax.transAxes, ha='left', va='top', fontsize=12, color=RED,
        bbox=dict(boxstyle='round,pad=0.5', facecolor='#FBF5F5', edgecolor='#E8D6D6'))
ax.text(0.99, -0.18, '*Three-day partial period; not directly comparable with full weeks.',
        transform=ax.transAxes, ha='right', va='top', fontsize=10, color=MUTED)
for side in ['top','right','left']:
    ax.spines[side].set_visible(False)
ax.spines['bottom'].set_color('#DADADA')
ax.tick_params(axis='y', length=0)
ax.tick_params(axis='x', length=0, pad=12)
fig.subplots_adjust(left=.09, right=.98, top=.90, bottom=.22)
fig.savefig(OUT/'ad-weekly-roas.png', dpi=100, facecolor='white')
plt.close(fig)

# 2) Concentration: anonymised account groupings; residual contains smaller and unresolved/combined-ID rows.
groups = ['Primary account group', 'Second account group', 'Smaller + combined-ID rows']
spend_share = [66.60, 28.17, 5.23]
revenue_share = [53.14, 24.55, 22.31]
y = np.arange(len(groups))
h = 0.30
fig, ax = plt.subplots(figsize=(16, 7.2), dpi=100)
ax.barh(y-h/2, spend_share, height=h, color=BLUE, label='Share of total spend')
ax.barh(y+h/2, revenue_share, height=h, color=GREEN, label='Share of reported revenue')
for yy, v in zip(y-h/2, spend_share):
    ax.text(v+1, yy, f'{v:.1f}%', va='center', fontsize=13, fontweight='bold', color=INK)
for yy, v in zip(y+h/2, revenue_share):
    ax.text(v+1, yy, f'{v:.1f}%', va='center', fontsize=13, fontweight='bold', color=INK)
ax.set_yticks(y, groups)
ax.invert_yaxis()
ax.set_xlim(0, 82)
ax.set_xlabel('Share of September total (%)')
ax.grid(axis='x', color=GRID, linewidth=1)
ax.set_axisbelow(True)
ax.legend(loc='lower right', frameon=False, ncol=2, fontsize=11)
for side in ['top','right','left']:
    ax.spines[side].set_visible(False)
ax.spines['bottom'].set_color('#DADADA')
ax.tick_params(axis='both', length=0, pad=10)
fig.subplots_adjust(left=.22, right=.98, top=.90, bottom=.18)
fig.savefig(OUT/'ad-account-concentration.png', dpi=100, facecolor='white')
plt.close(fig)

# 3) Dates with zero spend, using original daily workbook records.
dates = ['Sep 2', 'Sep 3', 'Sep 5', 'Sep 6', 'Sep 7', 'Sep 8', 'Sep 9']
rev = [0.00, 2164.30, 899.94, 886.57, 1170.70, 185.84, 277.95]
fig, ax = plt.subplots(figsize=(16, 7.2), dpi=100)
y = np.arange(len(dates))
colors = [GRID if x == 0 else RED for x in rev]
ax.barh(y, rev, color=colors, height=.56)
for yy, v in zip(y, rev):
    label = '$0' if v == 0 else f'${v:,.2f}'
    ax.text(max(v+35, 35), yy, label, va='center', ha='left', fontsize=12, color=INK, fontweight='bold')
ax.set_yticks(y, dates)
ax.invert_yaxis()
ax.set_xlim(0, 2700)
ax.set_xlabel('Reported revenue on a day with $0 recorded ad spend (USD)')
ax.grid(axis='x', color=GRID, linewidth=1)
ax.set_axisbelow(True)
ax.text(0.99, 0.98, '6 of 7 days recorded revenue: $5,585.30 (10.2% of monthly reported revenue)',
        transform=ax.transAxes, ha='right', va='top', fontsize=12, color=RED,
        bbox=dict(boxstyle='round,pad=0.5', facecolor='#FBF5F5', edgecolor='#E8D6D6'))
for side in ['top','right','left']:
    ax.spines[side].set_visible(False)
ax.spines['bottom'].set_color('#DADADA')
ax.tick_params(axis='both', length=0, pad=10)
fig.subplots_adjust(left=.12, right=.98, top=.90, bottom=.18)
fig.savefig(OUT/'ad-zero-spend-revenue.png', dpi=100, facecolor='white')
plt.close(fig)

print('Created:')
for p in sorted(OUT.glob('ad-*.png')):
    print(p.name, p.stat().st_size)
