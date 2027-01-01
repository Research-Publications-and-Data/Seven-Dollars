#!/usr/bin/env python3
"""Generate A3 Seven Dollars Figure 1 -- The Divergence Map.

Committed exhibit source (AD-017 exhibit triple: caption .md + source .py +
rendered .png). Writes A3_figure1_divergence_map.png alongside this script.

Coordinates use paper-authoritative values (manuscript Section 3 CLII x-axis,
Section 7.2 Collateral Eligibility y-axis). USDe's operator has no CLII score
(Section 3), so USDe is plotted with an open marker and an asterisk. The brown
links are the dependencies of Table 5. The heavy solid link
(USDC to DAI) is the one that production has tested to the point of impairment
(SVB, March 2023). The light solid links (USDC to OUSG; USDC, USDT and PYUSD to
USDe) have not been. One dashed link is the indirect DAI-OUSG shared-Ethereum
link (Scenario C). Arrowheads are drawn OUTSIDE the destination markers
(shrinkB > marker radius) so the on-plot direction is visible, not only the
legend glyph.

The coordinates are typed below, so the script reads the seven points back from
the finished drawing and compares them with data/collateral_eligibility.csv and
data/clii_scores.csv of the replication package. It stops with an error, and
writes no picture, when one of them is not where the data put it.
"""

import csv
import os
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- font defaults ----------
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Liberation Serif', 'Times New Roman', 'DejaVu Serif']

# ---------- canvas ----------
fig, ax = plt.subplots(figsize=(6.5, 4.333), dpi=300)
fig.patch.set_facecolor('white')
ax.set_facecolor('white')

# ---------- axes: minimal ----------
ax.set_xlim(-0.04, 1.10)
ax.set_ylim(-0.04, 1.10)
ax.set_xticks(np.arange(0, 1.2, 0.2))
ax.set_yticks(np.arange(0, 1.2, 0.2))
ax.tick_params(axis='both', labelsize=8, colors='#888888', length=3, width=0.5)
# x-axis names the CLII directly so the axis matches the caption and the paper
# (candidate (a) of the a3_polish Figure 1 caption-precision items).
ax.set_xlabel('Regulatory Intensity (CLII) →', fontsize=11, color='black', labelpad=8)
ax.set_ylabel('Collateral Eligibility →', fontsize=11, color='black', labelpad=8)
for spine in ax.spines.values():
    spine.set_color('#CCCCCC')
    spine.set_linewidth(0.5)

# ---------- diagonal line ----------
ax.plot([0, 1.05], [0, 1.05], linestyle='--', color='#BBBBBB', linewidth=1.2, zorder=1)

# ---------- data points ----------
products = [
    # name,    x,    y,     fill,      label_ha, label_dx, label_dy, marker
    ('USDC',  0.92, 0.926, '#333333', 'center',  0.00,   0.114, 'filled'),
    ('PYUSD', 0.83, 0.856, '#555555', 'right',  -0.045,  -0.065, 'filled'),
    ('USDT',  0.52, 0.806, '#777777', 'center',  0.00,  -0.105, 'filled'),
    ('USDe*', 0.06, 0.646, '#BBBBBB', 'center',  0.00,   0.105, 'open'),
    ('DAI',   0.15, 0.574, '#AAAAAA', 'center',  0.00,  -0.105, 'filled'),
    ('USDG',  0.83, 0.624, '#555555', 'left',    0.055,  0.00, 'filled'),
    ('OUSG',  0.61, 0.313, '#666666', 'left',    0.055,  0.00, 'filled'),
]

coords, marks = {}, {}
for name, x, y, fill, lha, ldx, ldy, marker in products:
    key = name.rstrip('*')
    coords[key] = (x, y)
    if marker == 'open':
        marks[key] = ax.scatter(x, y, s=500, facecolors='white', edgecolors='black',
                                linewidths=1.8, zorder=5)
    else:
        marks[key] = ax.scatter(x, y, s=500, c=fill, edgecolors='black',
                                linewidths=1.8, zorder=5)
    ax.text(x + ldx, y + ldy, name, fontsize=10.5, fontweight='bold',
            ha=lha, va='center', color='black', zorder=7,
            bbox=dict(boxstyle='square,pad=0.2', facecolor='white',
                      edgecolor='none', alpha=1.0))

# ---------- contagion arrows ----------
# shrinkA/shrinkB (in points) pull each endpoint back past the s=500 markers
# (radius ~12.6 pt) so the arrowhead lands OUTSIDE the destination circle and is
# visible on-plot rather than hidden under the marker (zorder 5 > arrow zorder 3).
# Candidate (b) of the a3_polish Figure 1 caption-precision items.
HEAVY = dict(arrowstyle='-|>', color='#8B4513', linewidth=2.8, zorder=4,
             mutation_scale=20, shrinkA=14, shrinkB=17)
LIGHT = dict(arrowstyle='-|>', color='#C4875A', linewidth=1.3, zorder=3,
             mutation_scale=13, shrinkA=14, shrinkB=16)


def link(a, b, rad, style):
    ax.add_patch(FancyArrowPatch(coords[a], coords[b], connectionstyle=f'arc3,rad={rad}', **style))


link('USDC', 'DAI', -0.44, HEAVY)     # tested to impairment: SVB, March 2023
link('USDC', 'OUSG', 0.04, LIGHT)    # limited availability on March 27, 2025, no impairment at OUSG
link('USDT', 'USDe', 0.10, LIGHT)   # USDe holds USDT, PYUSD and USDC as backing
link('PYUSD', 'USDe', 0.17, LIGHT)
link('USDC', 'USDe', 0.19, LIGHT)

# DAI -> OUSG is the INDIRECT shared-infrastructure link (Scenario C: DAI and
# OUSG share Ethereum settlement infrastructure), distinct from the DIRECT
# dependencies above. Drawn DASHED to mark it indirect, with a SOLID head so
# direction reads cleanly.
#
# Both the dashed shaft and the solid head are sampled from the SAME quadratic
# Bezier (the arc3 curve) in DISPLAY space, so the head follows the curve from the
# point where the shaft ends (not the endpoint tangent, which left a kink before).
# The head is a straight arrow between two points of the curve, and matplotlib
# shortens it by two points at each end, so in the picture the two stand about two
# points and two degrees apart. Distance-based parameterisation via cumulative arc
# length keeps the offsets (points) independent of the non-equal axis aspect.
_P0 = np.array(coords['DAI'], float)
_P1 = np.array(coords['OUSG'], float)
_M = (_P0 + _P1) / 2.0
_d = _P1 - _P0
_ctrl = _M + 0.24 * np.array([_d[1], -_d[0]])   # arc3 rad=0.24 control point (data)

_tr = ax.transData.transform
_inv = ax.transData.inverted().transform
_P0d, _Cd, _P1d = _tr(_P0), _tr(_ctrl), _tr(_P1)


def _bez(t):
    return (1 - t) ** 2 * _P0d + 2 * (1 - t) * t * _Cd + t ** 2 * _P1d


_ppx = fig.dpi / 72.0
_start_px = 14 * _ppx   # begin this far past the DAI marker
_tip_px = 17 * _ppx     # head tip this far before OUSG centre (outside the marker)
_head_px = 24 * _ppx    # solid head length

# dense sample + cumulative arc length (display px) for distance-based params
_ts = np.linspace(0.0, 1.0, 600)
_pts = np.array([_bez(t) for t in _ts])
_cum = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(_pts, axis=0).T))])
_total = _cum[-1]
_t_of = lambda L: float(np.interp(np.clip(L, 0, _total), _cum, _ts))

_t_start = _t_of(_start_px)
_t_base = _t_of(_total - (_tip_px + _head_px))
_t_tip = _t_of(_total - _tip_px)

# dashed shaft: polyline sampled along the curve, back into data coords
_shaft = np.array([_inv(_bez(t)) for t in np.linspace(_t_start, _t_base, 90)])
ax.plot(_shaft[:, 0], _shaft[:, 1], color='#8B4513', linewidth=1.5, zorder=3,
        linestyle=(0, (5, 3)), solid_capstyle='round')

# solid head: short straight arrow from the point where the shaft ends to a point
# farther along the same curve
ax.add_patch(FancyArrowPatch(tuple(_inv(_bez(_t_base))), tuple(_inv(_bez(_t_tip))),
             arrowstyle='-|>', color='#8B4513', linewidth=1.5, zorder=3,
             mutation_scale=20))

# ---------- SVB callout: right of USDC, two lines so it fits inside chart ----------
ax.text(0.965, 0.926, 'Broke\nduring SVB', fontsize=8.5, fontstyle='italic',
        color='#888888', ha='left', va='center', zorder=7,
        bbox=dict(boxstyle='square,pad=0.1', facecolor='white',
                  edgecolor='none', alpha=0.9))

# ---------- title block ----------
fig.text(0.50, 0.97, 'Seven Dollars', fontsize=22, fontweight='bold', color='black',
         ha='center', va='top')
fig.text(0.50, 0.897, 'A Comparative Framework for Major Dollar-Denominated Digital Products',
         fontsize=12, color='#555555', ha='center', va='top')

# ---------- tagline (inside axes, upper right -- clear of all data) ----------
ax.text(0.245, 0.085, 'Regulation ≠ Equivalence', fontsize=16, fontweight='bold',
        color='#333333', ha='center', va='center', zorder=8,
        bbox=dict(boxstyle='round,pad=0.5', facecolor='#F5F5F5',
                  edgecolor='#DDDDDD', linewidth=0.6))

# ---------- key (bottom-right) ----------
leg_kw = dict(fontsize=7.5, color='#888888', va='center_baseline',
              transform=ax.transAxes)

# row 1: fill shade
ax.scatter([0.955], [0.200], s=40, c='#666666', edgecolors='black', linewidths=0.5,
           transform=ax.transAxes, zorder=8, clip_on=False)
ax.text(0.935, 0.200, 'Darker = more regulated', ha='right', **leg_kw)

# row 2: dependency tested to impairment (heavy solid)
ax.annotate('', xy=(0.972, 0.155), xytext=(0.938, 0.155), xycoords='axes fraction',
            arrowprops=dict(arrowstyle='-|>', color='#8B4513', linewidth=2.2,
                            mutation_scale=11))
ax.text(0.935, 0.155, 'Direct contagion, seen in SVB', ha='right', **leg_kw)

# row 3: dependency not impaired so far (light solid)
ax.annotate('', xy=(0.972, 0.115), xytext=(0.938, 0.115), xycoords='axes fraction',
            arrowprops=dict(arrowstyle='-|>', color='#C4875A', linewidth=1.1,
                            mutation_scale=9))
ax.text(0.935, 0.115, 'Direct dependency, no contagion seen so far', ha='right', **leg_kw)

# row 4: indirect shared-infrastructure link (dashed line, solid head)
ax.plot([0.940, 0.9625], [0.075, 0.075], linestyle='dashed', color='#8B4513',
        linewidth=1.1, transform=ax.transAxes, clip_on=False)
ax.annotate('', xy=(0.972, 0.075), xytext=(0.9625, 0.075), xycoords='axes fraction',
            arrowprops=dict(arrowstyle='-|>', color='#8B4513', linewidth=1.1,
                            mutation_scale=10))
ax.text(0.935, 0.075, 'Indirect shared-infrastructure link', ha='right', **leg_kw)

# row 5: dashed diagonal
ax.plot([0.940, 0.970], [0.035, 0.035], linestyle='--', color='#BBBBBB', linewidth=0.9,
        transform=ax.transAxes, clip_on=False)
ax.text(0.935, 0.035, 'Equal values on the two scales', ha='right', **leg_kw)

# USDe asterisk note (above legend rows)
ax.text(0.935, 0.245, '* USDe CLII unscored', ha='right', **leg_kw)

# ---------- layout ----------
plt.subplots_adjust(left=0.11, right=0.96, top=0.86, bottom=0.13)

# ---------- the points as drawn, against the data files ----------
_data = next((d for d in (os.path.join(HERE, '..', 'data'), os.path.join(HERE, '..', 'replication', 'data'))
              if os.path.isfile(os.path.join(d, 'collateral_eligibility.csv'))), None)
if _data is None:
    print('The data files are not beside this copy of the script, so the drawn points were not compared with them.')
else:
    def _rows(name):
        with open(os.path.join(_data, name), newline='', encoding='utf-8') as f:
            return list(csv.DictReader(f))

    _y = {r['product']: float(r['composite']) for r in _rows('collateral_eligibility.csv') if r['in_primary_analysis'] == 'yes'}
    _x = {r['product']: float(r['clii']) for r in _rows('clii_scores.csv')}
    _x['PYUSD'] = _x['USDG']                 # the same operator, Paxos
    _x['USDe'] = coords['USDe'][0]           # its operator has no CLII score, so its place on the x-axis is free
    _drawn = {k: tuple(float(v) for v in m.get_offsets()[0]) for k, m in marks.items() if m.get_offset_transform() == ax.transData}
    _wrong = [f'{k} is drawn at {_drawn.get(k)}, the data files have {(_x.get(k), _y[k])}' for k in sorted(set(_y) - {'USDS'})
              if not (k in _drawn and k in _x and abs(_drawn[k][0] - _x[k]) < 1e-9 and abs(_drawn[k][1] - _y[k]) < 1e-9)]
    if _wrong or len(_drawn) != len(_y) - 1:
        sys.exit('Figure 1 check FAILED: ' + '; '.join(_wrong or [f'{len(_drawn)} points are drawn']))
    print(f'Figure 1 check PASSED: {len(_drawn)} points drawn where the data files put them')

# ---------- save high-res (repo exhibit) ----------
hires_path = os.path.join(HERE, 'A3_figure1_divergence_map.png')
fig.savefig(hires_path, dpi=300, facecolor='white')

img_hr = Image.open(hires_path)
w, h = img_hr.size
if w != 1950 or h != 1300:
    canvas = Image.new('RGB', (1950, 1300), (255, 255, 255))
    canvas.paste(img_hr, ((1950 - w) // 2, (1300 - h) // 2))
    canvas.save(hires_path, dpi=(300, 300))
print(f'Saved: {hires_path}')

# ---------- save social crop (1200x630) when A3_SOCIAL_OUT is set ----------
social_path = os.environ.get('A3_SOCIAL_OUT', '')
if social_path:
    img = Image.open(hires_path)
    w, h = img.size
    scale = 1200 / w
    img_resized = img.resize((1200, int(h * scale)), Image.LANCZOS)
    img_resized.crop((0, 10, 1200, 640)).save(social_path, dpi=(300, 300))
    print(f'Saved social crop: {social_path}')

plt.close()
print('Done.')
