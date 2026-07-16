#!/usr/bin/env python3
"""Generate A3 Seven Dollars Figure 1 -- The Divergence Map.

Committed exhibit source (AD-017 exhibit triple: caption .md + source .py +
rendered .png). Writes A3_figure1_divergence_map.png alongside this script.

Coordinates use paper-authoritative values (manuscript Section 3 CLII x-axis,
Section 4 Collateral Eligibility y-axis). USDe has no CLII score (Section 3
scope boundary, qualitative only) so it is plotted with an open marker and an
asterisk. The three brown links are the SVB-confirmed contagion dependencies
(two solid in-set links from USDC; one dashed indirect DAI-OUSG shared-Ethereum
link, Scenario C). Arrowheads are drawn OUTSIDE the destination markers
(shrinkB > marker radius) so the on-plot direction is visible, not only the
legend glyph.
"""

import os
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
    ('USDC',  0.92, 0.777, '#333333', 'center',  0.00,   0.114, 'filled'),
    ('PYUSD', 0.83, 0.753, '#555555', 'right',  -0.08,   0.00, 'filled'),
    ('USDT',  0.52, 0.657, '#777777', 'right',  -0.08,   0.00, 'filled'),
    ('USDe*', 0.06, 0.604, '#BBBBBB', 'center',  0.00,   0.14, 'open'),
    ('DAI',   0.15, 0.589, '#AAAAAA', 'center',  0.00,  -0.14, 'filled'),
    ('USDG',  0.83, 0.495, '#555555', 'left',    0.08,   0.00, 'filled'),
    ('OUSG',  0.61, 0.295, '#666666', 'center',  0.00,  -0.14, 'filled'),
]

coords = {}
for name, x, y, fill, lha, ldx, ldy, marker in products:
    key = name.rstrip('*')
    coords[key] = (x, y)
    if marker == 'open':
        ax.scatter(x, y, s=500, facecolors='white', edgecolors='black',
                   linewidths=1.8, zorder=5)
    else:
        ax.scatter(x, y, s=500, c=fill, edgecolors='black',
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
arrow_kw = dict(arrowstyle='-|>', color='#8B4513', linewidth=2.5, zorder=3,
                connectionstyle='arc3,rad=0.15', mutation_scale=20,
                shrinkA=14, shrinkB=17)

ax.add_patch(FancyArrowPatch(coords['USDC'], coords['DAI'], **arrow_kw))
ax.add_patch(FancyArrowPatch(coords['USDC'], coords['OUSG'], **arrow_kw))

# DAI -> OUSG is the INDIRECT shared-infrastructure link (Scenario C: DAI and
# OUSG share Ethereum settlement infrastructure), distinct from the two DIRECT
# contagion links above. Drawn DASHED to mark it indirect, with a SOLID head so
# direction reads cleanly.
#
# Both the dashed shaft and the solid head are sampled from the SAME quadratic
# Bezier (the arc3 curve) in DISPLAY space, so they are tangent-continuous at the
# join: the shaft ends exactly at the head's base, and the head points along the
# curve's LOCAL tangent there (not the endpoint tangent), which is what a prior
# fix got wrong and left a kink. Distance-based parameterisation via cumulative
# arc length keeps the offsets (points) independent of the non-equal axis aspect.
_P0 = np.array(coords['DAI'], float)
_P1 = np.array(coords['OUSG'], float)
_M = (_P0 + _P1) / 2.0
_d = _P1 - _P0
_ctrl = _M + 0.15 * np.array([_d[1], -_d[0]])   # arc3 rad=0.15 control point (data)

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

# solid head: short straight arrow base->tip; the base is exactly where the shaft
# ends and base->tip is the curve's local tangent, so the join is seamless
ax.add_patch(FancyArrowPatch(tuple(_inv(_bez(_t_base))), tuple(_inv(_bez(_t_tip))),
             arrowstyle='-|>', color='#8B4513', linewidth=1.5, zorder=3,
             mutation_scale=20))

# ---------- SVB callout: right of USDC, two lines so it fits inside chart ----------
ax.text(0.965, 0.78, 'Broke\nduring SVB', fontsize=8.5, fontstyle='italic',
        color='#888888', ha='left', va='center', zorder=7,
        bbox=dict(boxstyle='square,pad=0.1', facecolor='white',
                  edgecolor='none', alpha=0.9))

# ---------- title block ----------
fig.text(0.50, 0.97, 'Seven Dollars', fontsize=22, fontweight='bold', color='black',
         ha='center', va='top')
fig.text(0.50, 0.897, 'A Comparative Framework for Major Dollar-Denominated Digital Products',
         fontsize=12, color='#555555', ha='center', va='top')

# ---------- tagline (inside axes, upper right -- clear of all data) ----------
ax.text(0.53, 1.003, 'Regulation ≠ Equivalence', fontsize=16, fontweight='bold',
        color='#333333', ha='center', va='center', zorder=8,
        bbox=dict(boxstyle='round,pad=0.5', facecolor='#F5F5F5',
                  edgecolor='#DDDDDD', linewidth=0.6))

# ---------- key (bottom-right) ----------
leg_kw = dict(fontsize=7.5, color='#888888', va='center_baseline',
              transform=ax.transAxes)

# row 1: fill shade
ax.scatter([0.955], [0.155], s=40, c='#666666', edgecolors='black', linewidths=0.5,
           transform=ax.transAxes, zorder=8, clip_on=False)
ax.text(0.935, 0.155, 'Darker = more regulated', ha='right', **leg_kw)

# row 2: direct contagion arrow (solid)
ax.annotate('', xy=(0.970, 0.115), xytext=(0.940, 0.115), xycoords='axes fraction',
            arrowprops=dict(arrowstyle='-|>', color='#8B4513', linewidth=1.2,
                            mutation_scale=10))
ax.text(0.935, 0.115, 'Direct contagion (reserve / infrastructure)', ha='right', **leg_kw)

# row 3: indirect shared-infrastructure link (dashed line, solid head)
ax.plot([0.940, 0.9625], [0.065, 0.065], linestyle='dashed', color='#8B4513',
        linewidth=1.1, transform=ax.transAxes, clip_on=False)
ax.annotate('', xy=(0.970, 0.065), xytext=(0.9625, 0.065), xycoords='axes fraction',
            arrowprops=dict(arrowstyle='-|>', color='#8B4513', linewidth=1.1,
                            mutation_scale=10))
ax.text(0.935, 0.065, 'Indirect shared-infrastructure link', ha='right', **leg_kw)

# row 4: dashed diagonal
ax.plot([0.940, 0.970], [0.015, 0.015], linestyle='--', color='#BBBBBB', linewidth=0.9,
        transform=ax.transAxes, clip_on=False)
ax.text(0.935, 0.015, 'No-divergence expectation', ha='right', **leg_kw)

# USDe asterisk note (above legend rows)
ax.text(0.935, 0.215, '* USDe CLII unscored', ha='right', **leg_kw)

# ---------- layout ----------
plt.subplots_adjust(left=0.11, right=0.96, top=0.86, bottom=0.13)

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

# ---------- save social crop (1200x630); scratch surface, not committed ----------
social_path = os.environ.get('A3_SOCIAL_OUT', '/tmp/A3_cover_social.png')
img = Image.open(hires_path)
w, h = img.size
scale = 1200 / w
img_resized = img.resize((1200, int(h * scale)), Image.LANCZOS)
img_resized.crop((0, 10, 1200, 640)).save(social_path, dpi=(300, 300))
print(f'Saved social crop: {social_path}')

plt.close()
print('Done.')
