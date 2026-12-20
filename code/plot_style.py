# -*- coding: utf-8 -*-
"""统一绘图样式（取自 math-modeling-helper skill 第4章 Nature 规范）。
颜色只承担身份/方向/层级三职责；字号取 FS_*、尺寸取 FIG_*；种子复用 common.SEED。"""
import os
import warnings
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap, to_hex, to_rgb
from common import SEED  # 全局种子唯一出处在 common

# ===== 身份色 =====
COLOR_MAIN = '#1A6FC4'
COLOR_MAIN_LIGHT = '#5B9BD5'
COLOR_MAIN_PALE = '#B4D4F0'
ACCENT_ORANGE = '#E28E2C'
ACCENT_PURPLE = '#7B5FD6'
ACCENT_TEAL = '#33B5A5'
ACCENT_CORAL = '#D9544D'
ACCENT_LAVENDER = '#B89BD9'
IDENTITY_PALETTE = (COLOR_MAIN, ACCENT_ORANGE, ACCENT_PURPLE,
                    ACCENT_TEAL, ACCENT_CORAL, ACCENT_LAVENDER)
# ===== 基准色（恒灰）=====
COLOR_BASELINE = '#767676'
COLOR_BASELINE_DARK = '#4D4D4D'
# ===== 方向色（只标增减）=====
COLOR_POSITIVE = '#2E9E44'
COLOR_NEGATIVE = '#E53935'
# ===== 中性色 =====
NEUTRAL_BG = '#F5F5F5'
NEUTRAL_LIGHT = '#D8D8D8'
NEUTRAL_MID = '#A8A8A8'
NEUTRAL_DARK = '#606060'
COLOR_INK = '#333333'
TONE_RAMP = (COLOR_MAIN, COLOR_MAIN_LIGHT, COLOR_MAIN_PALE, NEUTRAL_MID)
LINE_PALETTE = [COLOR_MAIN, ACCENT_ORANGE, ACCENT_PURPLE, COLOR_BASELINE]
FILL_ALPHA = 0.15
HATCH_SEQUENCE = ('', '---', '|||')

DIVERGENT_CMAP = LinearSegmentedColormap.from_list(
    'academic_div', [(0.0, COLOR_MAIN), (0.5, '#F7F7F7'), (1.0, ACCENT_CORAL)])
SURFACE_CMAP = DIVERGENT_CMAP
SEQUENTIAL_CMAP = LinearSegmentedColormap.from_list(
    'academic_seq', [(0.0, '#F7FBFF'), (0.55, COLOR_MAIN_LIGHT), (1.0, COLOR_MAIN)])

FS_TITLE, FS_LABEL, FS_TICK, FS_LEGEND, FS_ANNOT, FS_PANEL = 10.5, 9.5, 8.5, 8.5, 8.0, 12.0
AX_LINEW, TICK_LEN, TICK_PAD = 0.7, 3.2, 3.0
GRID_LINESTYLE = (0, (4, 3))

FIG_FULL = (6.3, 4.0)
FIG_TALL = (6.3, 5.5)
FIG_SQUARE = (5.6, 4.6)
FIG_HALF = (3.1, 2.6)

_INSTALLED_FONTS = {f.name for f in font_manager.fontManager.ttflist}


def pick_cjk_font(candidates=('Microsoft YaHei', 'SimHei', 'Noto Sans CJK SC', 'WenQuanYi Micro Hei')):
    for name in candidates:
        if name in _INSTALLED_FONTS:
            return name
    warnings.warn('未找到中文字体，图中中文将显示为方框！')
    return 'sans-serif'


def pick_font_stack(latin=('Arial', 'Helvetica', 'Liberation Sans')):
    stack = [name for name in latin if name in _INSTALLED_FONTS]
    stack += ['DejaVu Sans', pick_cjk_font()]
    return stack


def identity_color(i):
    return IDENTITY_PALETTE[i % len(IDENTITY_PALETTE)]


def tint(color, amount=0.35):
    r, g, b = to_rgb(color)
    return to_hex((r + (1 - r) * amount, g + (1 - g) * amount, b + (1 - b) * amount))


def delta_annotation(base, value, digits=0):
    if base == 0:
        return '—', COLOR_BASELINE
    pct = (value - base) / abs(base) * 100
    arrow, color = (('↑', COLOR_POSITIVE) if pct > 0
                    else ('↓', COLOR_NEGATIVE) if pct < 0 else ('=', COLOR_BASELINE))
    return f'{arrow}{abs(pct):.{digits}f}%', color


def style_axes(ax, grid='y'):
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_visible(True)
        ax.spines[side].set_linewidth(AX_LINEW)
        ax.spines[side].set_color(NEUTRAL_DARK)
    ax.tick_params(axis='both', which='both', direction='out', length=TICK_LEN,
                   width=AX_LINEW, color=NEUTRAL_DARK, colors=COLOR_INK,
                   labelsize=FS_TICK, pad=TICK_PAD)
    for axis in (ax.xaxis, ax.yaxis):
        axis.label.set_fontsize(FS_LABEL)
        axis.label.set_color(COLOR_INK)
    if grid in ('x', 'y', 'both'):
        ax.grid(axis=grid, color=NEUTRAL_LIGHT, linewidth=0.6, linestyle=GRID_LINESTYLE)
        ax.set_axisbelow(True)
    return ax


def add_panel_label(ax, label, x=-0.11, y=1.02, fontsize=FS_PANEL):
    ax.text(x, y, label, transform=ax.transAxes, fontsize=fontsize,
            fontweight='bold', color=COLOR_INK, va='bottom', ha='left')
    return ax


def annotate_bars(ax, bars, fmt='{:.2f}', orient='v', fontsize=FS_ANNOT, color=NEUTRAL_DARK):
    lo, hi = (ax.get_ylim() if orient == 'v' else ax.get_xlim())
    step = (hi - lo) * 0.015
    for bar in bars:
        if orient == 'v':
            value = bar.get_height()
            x = bar.get_x() + bar.get_width() / 2
            y = bar.get_y() + value + (step if value >= 0 else -step)
            ax.text(x, y, fmt.format(value), ha='center',
                    va='bottom' if value >= 0 else 'top', fontsize=fontsize, color=color)
        else:
            value = bar.get_width()
            x = bar.get_x() + value + (step if value >= 0 else -step)
            y = bar.get_y() + bar.get_height() / 2
            ax.text(x, y, fmt.format(value), va='center',
                    ha='left' if value >= 0 else 'right', fontsize=fontsize, color=color)
    return ax


def apply_style():
    sns.set_theme(style='ticks', palette=LINE_PALETTE, font_scale=1.0,
                  rc={'axes.axisbelow': True, 'axes.edgecolor': NEUTRAL_DARK,
                      'axes.labelcolor': COLOR_INK, 'axes.spines.top': False,
                      'axes.spines.right': False, 'xtick.color': COLOR_INK,
                      'ytick.color': COLOR_INK, 'figure.frameon': False})
    plt.rcParams.update({
        'font.family': pick_font_stack(),
        'axes.unicode_minus': False,
        'svg.fonttype': 'none',
        'pdf.fonttype': 42,
        'figure.dpi': 100,
        'savefig.dpi': 300,
        'savefig.facecolor': 'white',
        'font.size': FS_LABEL,
        'axes.titlesize': FS_TITLE,
        'axes.titleweight': 'bold',
        'axes.titlecolor': COLOR_INK,
        'axes.titlepad': 10,
        'axes.labelsize': FS_LABEL,
        'axes.linewidth': AX_LINEW,
        'xtick.labelsize': FS_TICK,
        'ytick.labelsize': FS_TICK,
        'xtick.direction': 'out',
        'ytick.direction': 'out',
        'xtick.major.size': TICK_LEN,
        'ytick.major.size': TICK_LEN,
        'legend.fontsize': FS_LEGEND,
        'legend.frameon': False,
        'legend.handlelength': 1.8,
        'legend.borderaxespad': 0.4,
        'lines.markersize': 4.5,
        'patch.linewidth': 0.8,
    })


def save_fig(fig, path, vector=False, close=True, dpi=300, tight=True):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    bbox = 'tight' if tight else None
    fig.savefig(path, dpi=dpi, bbox_inches=bbox, pad_inches=0.1,
                pil_kwargs={'optimize': True} if path.rsplit('.', 1)[-1].lower()
                in ('png', 'jpg', 'jpeg', 'gif', 'webp', 'tif', 'tiff') else None)
    if vector:
        pdf = path.rsplit('.', 1)[0] + '.pdf'
        head, tail = os.path.split(pdf)
        if os.path.basename(head) == 'png':      # figures/png/x.png -> figures/pdf/x.pdf
            pdf = os.path.join(os.path.dirname(head), 'pdf', tail)
        pd = os.path.dirname(pdf)
        if pd:
            os.makedirs(pd, exist_ok=True)
        fig.savefig(pdf, bbox_inches=bbox)
    if close:
        plt.close(fig)


apply_style()