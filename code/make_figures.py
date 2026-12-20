# -*- coding: utf-8 -*-
"""fig2–fig11 视觉升级版：克制使用专业图型——fig2 为唯一 3D 图（回归平面，双自变量
+ 响应天然三维）；其余为精致 2D：高亮堆叠柱、误差桥双图、核密度、约束廊道+时序条、
时序对照、等高线热图+环形图、渐变包络+余量热条、棒棒糖图、瀑布图。
数据全部来自 common 与 *_results.json，与 make_figures.py 同源。"""
import itertools
import json
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib import colors as mcolors
from scipy.stats import gaussian_kde
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
import common as c
from plot_style import (COLOR_MAIN, COLOR_MAIN_LIGHT, COLOR_MAIN_PALE, ACCENT_ORANGE,
                        ACCENT_PURPLE, ACCENT_CORAL, COLOR_BASELINE, COLOR_INK, NEUTRAL_BG, NEUTRAL_LIGHT,
                        NEUTRAL_MID, NEUTRAL_DARK, COLOR_POSITIVE, FIG_FULL,
                        FS_TITLE, FS_LABEL, FS_TICK, FS_ANNOT, FS_LEGEND,
                        style_axes, add_panel_label, save_fig)

OUT = '../figures/png/'
TEAL = '#33B5A5'
beta = c.load_beta()
Xa = c.design(c.RAIN_A)
ya = np.diff(c.LEVEL_A)
fita = Xa @ beta
resid = ya - fita
q1 = json.load(open('q1_results.json', encoding='utf-8'))
q1p = json.load(open('q1_probe_results.json', encoding='utf-8'))
q2 = json.load(open('q2_results.json', encoding='utf-8'))
q2s = json.load(open('q2_sensitivity_results.json', encoding='utf-8'))
q3 = json.load(open('q3_results.json', encoding='utf-8'))
d = c.design(c.RAIN_F) @ beta


def style3d(ax, elev=22, azim=-55):
    ax.view_init(elev=elev, azim=azim)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor((0.975, 0.983, 0.992, 1.0))
        axis.pane.set_edgecolor('#E2E8F0')
        axis._axinfo['grid']['color'] = '#E3EAF2'
        axis._axinfo['grid']['linewidth'] = 0.5
        axis._axinfo['axisline']['color'] = NEUTRAL_DARK
    ax.tick_params(labelsize=FS_TICK*1.4, colors=COLOR_INK, pad=1)
    for lab in (ax.xaxis.label, ax.yaxis.label, ax.zaxis.label):
        lab.set_fontsize(FS_LABEL*1.4)
    return ax


def bump_axes(ax, s=1.3):
    """紧凑画布插入时补偿坐标轴字号（style_axes 内部字号不随函数内缩放）。"""
    ax.tick_params(labelsize=FS_TICK * s)
    ax.xaxis.label.set_fontsize(FS_LABEL * s)
    ax.yaxis.label.set_fontsize(FS_LABEL * s)


def fig2_reg_plane():
    """三维拟合平面（左）+ 逐时残差棒图（右）：8 个样本残差 ±0.19 cm 内正负交替。"""
    fig = plt.figure(figsize=(6.8, 3.95))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.58, 1.0], wspace=0.30,
                          left=0.005, right=0.975, bottom=0.14, top=0.84)
    ax = fig.add_subplot(gs[0], projection='3d')
    r1 = Xa[:, 0]; r2 = Xa[:, 1]
    g = np.linspace(0, 13.0, 26)
    G1, G2 = np.meshgrid(g, g)
    Z = beta[0] * G1 + beta[1] * G2
    ax.plot_surface(G1, G2, Z, cmap='Blues', alpha=0.38, linewidth=0,
                    antialiased=True, rcount=30, ccount=30, vmin=-2, vmax=4)
    for i in range(len(ya)):
        col = ACCENT_ORANGE if resid[i] >= 0 else '#8C9AAA'
        ax.plot([r1[i], r1[i]], [r2[i], r2[i]], [fita[i], ya[i]], color=col, lw=2.0,
                alpha=0.95, zorder=6)
    ax.scatter(r1, r2, ya, s=46, c='#16283C', edgecolors='white', linewidth=0.9,
               depthshade=False, zorder=8)
    ax.set_xlabel('当小时雨量 rₜ (mm)', labelpad=2)
    ax.set_ylabel('前一小时雨量 rₜ₋₁ (mm)', labelpad=4)
    ax.set_zlabel('Δh (cm)', labelpad=0)
    ax.set_xlim(0, 13.2); ax.set_ylim(0, 13.2); ax.set_zlim(-0.2, 4.0)
    ax.set_xticks([0, 3, 6, 9, 12]); ax.set_yticks([0, 3, 6, 9, 12])
    ax.set_zticks([0, 1, 2, 3, 4])
    style3d(ax, elev=30, azim=-58)
    ax.set_box_aspect((1.25, 1.0, 0.78))
    ax.tick_params(labelsize=FS_TICK * 1.15, pad=0)
    for lab in (ax.xaxis.label, ax.yaxis.label, ax.zaxis.label):
        lab.set_fontsize(FS_LABEL * 1.1)
    ax.set_title('（a）3D 拟合平面与残差垂线', fontsize=FS_TITLE * 0.95, pad=0, y=0.99)

    ax2 = fig.add_subplot(gs[1])
    tt = np.arange(1, 9)
    for h_, v in zip(tt, resid):
        col = ACCENT_ORANGE if v >= 0 else '#8C9AAA'
        ax2.plot([h_, h_], [0, v], color=col, lw=2.2, solid_capstyle='round', zorder=3)
        ax2.scatter([h_], [v], s=34, color=col, edgecolors='white', linewidth=0.8, zorder=4)
        dy = 0.014 if v >= 0 else -0.014
        ax2.text(h_, v + dy, f'{v:+.3f}'.replace('-', '−'), ha='center',
                 va='bottom' if v >= 0 else 'top', fontsize=FS_ANNOT - 1.5, color=col)
    ax2.axhline(0, color=NEUTRAL_DARK, lw=0.9, zorder=2)
    ax2.set_xlim(0.45, 8.55); ax2.set_ylim(-0.25, 0.25)
    ax2.set_xticks(tt)
    ax2.set_yticks([-0.2, -0.1, 0, 0.1, 0.2])
    ax2.set_xlabel('小时 t', fontsize=FS_LABEL)
    ax2.set_ylabel('残差 (cm)', fontsize=FS_LABEL)
    ax2.set_title('（b）逐时残差（橙正·灰负）', fontsize=FS_TITLE * 0.95, pad=6)
    style_axes(ax2, grid='y')

    fig.text(0.015, 0.965, '甲场滞后回归：3D 拟合平面与残差', fontsize=FS_TITLE * 1.2,
             fontweight='bold', color=COLOR_INK, ha='left', va='top')
    fig.text(0.985, 0.963,
             f'R² = {q1["r2_centered"]:.4f}   RMSE = {q1["rmse_a"]:.4f} cm   n = {len(ya)}',
             fontsize=FS_ANNOT * 1.05, color=NEUTRAL_DARK, ha='right', va='top')
    handles = [Line2D([], [], marker='o', ls='', color='#16283C', markersize=5.5,
                      label='实测 Δh'),
               Line2D([], [], color=ACCENT_ORANGE, lw=1.8, label='正残差'),
               Line2D([], [], color='#8C9AAA', lw=1.8, label='负残差'),
               Line2D([], [], color=COLOR_MAIN_LIGHT, lw=7, alpha=0.45, label='拟合平面')]
    fig.legend(handles=handles, loc='lower left', ncol=2, frameon=False,
               fontsize=FS_LEGEND * 1.1, bbox_to_anchor=(0.02, 0.005), handlelength=1.4,
               columnspacing=1.4, labelspacing=0.35)
    save_fig(fig, OUT + 'fig2_q1_fit_resid.png', vector=True)


def fig3_lag_bars():
    """高亮堆叠柱：即时/滞后贡献 + 实测菱形；第5小时底色高亮。"""
    fig, ax = plt.subplots(figsize=(6.3, 3.6))
    t = c.T
    imm = beta[0] * c.RAIN_A[t]
    lag = beta[1] * c.RAIN_A[t - 1]
    run_col, lag_col = '#4A7EAF', '#D49A55'
    ax.axvspan(4.5, 5.5, color='#FAF2E6', zorder=0)
    ax.bar(t, imm, width=0.58, color=run_col, edgecolor='white', linewidth=0.9,
           label='即时贡献（当小时雨量）', zorder=3)
    ax.bar(t, lag, width=0.58, bottom=imm, color=lag_col, edgecolor='white',
           linewidth=0.9, label='滞后贡献（前一小时雨量）', zorder=3)
    ax.scatter(t, ya, s=42, marker='D', c='#16283C', edgecolors='white', linewidth=0.8,
               zorder=6, label='实测变化量')
    ax.annotate('第5小时无雨\n涨幅全部来自滞后项', xy=(5, ya[4] + 0.02), xytext=(5.55, 2.52),
                fontsize=FS_ANNOT*1.2, color='#A9752F', ha='left',
                bbox=dict(boxstyle='round,pad=0.28', fc='#FCF6EC', ec='#E3C79F'),
                arrowprops=dict(arrowstyle='->', color='#C08A42', lw=1.2,
                                shrinkA=2, shrinkB=4, connectionstyle='arc3,rad=0.2'))
    ax.set_xlim(0.45, 8.55); ax.set_ylim(0, 4.75)
    ax.set_xticks(range(1, 9))
    ax.set_xlabel('小时序号 t'); ax.set_ylabel('水位变化量贡献 (cm)')
    ax.set_title('甲场逐时涨幅的即时与滞后贡献分解', fontsize=FS_TITLE*1.3)
    style_axes(ax, grid='y'); bump_axes(ax)
    ax.legend(frameon=False, loc='upper left', fontsize=FS_LEGEND*1.08,
              handlelength=1.2, borderaxespad=0.5, labelspacing=0.35)
    save_fig(fig, OUT + 'fig3_q1_lag_contrib.png', vector=True)


def fig4_b_predict():
    """误差桥双图：上=实测/预测轨线与填色，下=带方向配色的误差棒棒糖。"""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.4, 4.2), sharex=True,
                                   gridspec_kw={'height_ratios': [2.9, 1.15], 'hspace': 0.08})
    tt = np.arange(0, 9)
    pred = np.r_[c.LEVEL_B[0], q1['pred_b']]
    obs_col, pred_col = '#4A7EAF', '#D49A55'
    neg_col, pos_col = '#CC7A70', '#4E9E82'
    ax1.fill_between(tt, c.LEVEL_B, pred, color='#B7C9DC', alpha=0.45, zorder=1)
    ax1.plot(tt, c.LEVEL_B, color=obs_col, lw=2.3, marker='o', ms=5.5, mfc='white',
             mew=1.4, label='实测水位', zorder=4)
    ax1.plot(tt, pred, color=pred_col, lw=2.1, ls='--', marker='s', ms=4.5,
             mfc='white', mew=1.2, label='开环递推预测', zorder=5)
    for i in tt[1:]:
        ax1.plot([i, i], [c.LEVEL_B[i], pred[i]], color=neg_col, lw=1.1,
                 alpha=0.85, zorder=3)
    ax1.text(0.02, 0.96, f'MAE = {q1["mae"]:.4f} cm   n = 8', transform=ax1.transAxes,
             va='top', fontsize=FS_ANNOT*1.2, color=NEUTRAL_DARK,
             bbox=dict(boxstyle='round,pad=0.3', fc=NEUTRAL_BG, ec='none'))
    ax1.set_ylabel('水位 (cm)')
    ax1.tick_params(labelbottom=False)
    style_axes(ax1, grid='y'); bump_axes(ax1); add_panel_label(ax1, 'a')
    ax1.legend(frameon=False, loc='lower right', fontsize=FS_LEGEND*1.1,
               labelspacing=0.35)
    err = np.array(q1['pred_b']) - c.LEVEL_B[1:]
    ax2.axhspan(-q1['mae'], q1['mae'], color='#B7C9DC', alpha=0.28, label='±MAE 带')
    ax2.axhline(0, color=COLOR_BASELINE, lw=1.0, ls='--')
    for i, e in zip(tt[1:], err):
        col = neg_col if e < 0 else pos_col
        ax2.plot([i, i], [0, e], color=NEUTRAL_MID, lw=1.1, zorder=2)
        ax2.scatter([i], [e], s=36, color=col, edgecolors='white', linewidth=0.8, zorder=4)
    ax2.text(8.35, 0.044, '±MAE 带', ha='right', va='center', fontsize=FS_ANNOT - 0.6,
             color=NEUTRAL_DARK)
    ax2.set_xlabel('小时序号 t'); ax2.set_ylabel('误差 (cm)')
    ax2.set_xticks(range(0, 9)); ax2.set_xlim(-0.4, 8.4)
    ax2.set_ylim(-0.22, 0.12); ax2.set_yticks([-0.2, -0.1, 0, 0.1])
    style_axes(ax2, grid='y'); bump_axes(ax2); add_panel_label(ax2, 'b')
    save_fig(fig, OUT + 'fig4_q1_b_predict.png', vector=True)


def fig5_noise_density():
    """核密度 + 直方图 + 90% 区间阴影。"""
    rng = np.random.default_rng(c.SEED)
    Xb = c.design(c.RAIN_B)
    maes = []
    for _ in range(5000):
        yy = np.diff(c.LEVEL_A + rng.uniform(-0.05, 0.05, 9))
        bb, *_ = np.linalg.lstsq(Xa, yy, rcond=None)
        pb = c.LEVEL_B[0] + np.cumsum(Xb @ bb)
        maes.append(np.abs(pb - c.LEVEL_B[1:]).mean())
    maes = np.array(maes)
    pr = q1p['noise']
    fig, ax = plt.subplots(figsize=(6.3, 3.6))
    xs = np.linspace(0.05, 0.14, 300)
    dens = gaussian_kde(maes)(xs)
    ax.hist(maes, bins=40, density=True, color='#B9CBDD', alpha=0.72,
            edgecolor='white', linewidth=0.5, zorder=1)
    ax.fill_between(xs, dens, color='#A9C0D8', alpha=0.32, zorder=2)
    ax.plot(xs, dens, color='#4A7EAF', lw=2.2, zorder=4)
    p5, p95 = pr['mae_p5'], pr['mae_p95']
    mask = (xs >= p5) & (xs <= p95)
    ax.fill_between(xs[mask], dens[mask], color='#7F9FBE', alpha=0.26, zorder=3)
    ax.axvline(q1['mae'], color='#C89343', lw=2.2, zorder=6)
    ax.axvline(p5, color='#8C9AAA', lw=1.0, ls=':', zorder=5)
    ax.axvline(p95, color='#8C9AAA', lw=1.0, ls=':', zorder=5)
    ax.set_xlim(0.055, 0.135)
    ax.set_ylim(0, dens.max() * 1.22)
    ax.set_xlabel('乙场 MAE (cm)'); ax.set_ylabel('概率密度')
    ax.set_title('读数噪声下乙场 MAE 的核密度分布（5000 次重抽样）', fontsize=FS_TITLE*1.3)
    style_axes(ax, grid='y'); bump_axes(ax)
    h = [Line2D([], [], color='#4A7EAF', lw=2.2, label='核密度曲线'),
         Line2D([], [], color='#8C9AAA', lw=1.0, ls=':',
                label=f'90% 区间 [{p5:.3f}, {p95:.3f}]'),
         Line2D([], [], color='#C89343', lw=2.2,
                label=f'OLS = {q1["mae"]:.3f}（第 {pr["ols_percentile"]*100:.0f} 百分位）')]
    ax.legend(handles=h, loc='upper right', bbox_to_anchor=(0.995, 0.80), frameon=True,
              facecolor='white', edgecolor='none', framealpha=0.93,
              fontsize=FS_LEGEND*1.15, labelspacing=0.45)
    ax.text(0.985, 0.96, 'OLS 落于噪声分布中部\n规则内无改进空间', transform=ax.transAxes,
            fontsize=FS_ANNOT*1.15, color=NEUTRAL_DARK, ha='right', va='top',
            bbox=dict(boxstyle='round,pad=0.3', fc='#F8FAFC', ec='#D8E2EC'))
    save_fig(fig, OUT + 'fig5_q1_noise_hist.png', vector=True)


def fig6_traj_lanes():
    """约束廊道主图 + 最优/最迟方案开泵时序条（同 x 轴对齐）。"""
    fig = plt.figure(figsize=(6.5, 4.3))
    gs = fig.add_gridspec(3, 1, height_ratios=[5, 0.5, 0.5], hspace=0.18,
                          left=0.12, right=0.97, top=0.90, bottom=0.14)
    ax = fig.add_subplot(gs[0])
    tt = np.arange(0, 9)
    nopump = np.r_[0, q2['nopump']]
    opt = np.r_[0, q2['optimal'][0]['levels']]
    late = np.r_[0, c.levels((0, 0, 0, 0, 1, 1, 0, 0), d)]
    blue_col, orange_col, gray_col = '#4A7EAF', '#D49A55', '#8C9AAA'
    hi_col, lo_col = '#CC7A70', '#4A7EAF'
    ax.axhspan(c.LO, c.HI, color='#F3F7FB', zorder=0)
    ax.axhline(c.HI, color=hi_col, lw=1.1, ls='--', zorder=1)
    ax.axhline(c.LO, color=lo_col, lw=1.1, ls='--', zorder=1)
    ax.plot(tt, nopump, color=gray_col, lw=1.6, ls='--', label='不开泵', zorder=2)
    ax.plot(tt, late, color=orange_col, lw=2.0, marker='s', ms=5, mfc='white', mew=1.3,
            label='最迟首泵（第5、6小时开）', zorder=3)
    ax.plot(tt, opt, color=blue_col, lw=2.4, marker='o', ms=5.5, mfc='white', mew=1.5,
            label='最优 28 元（第1、2小时开）', zorder=4)
    ax.annotate('第4小时末 9.97 贴上限', xy=(4, late[4]), xytext=(0.9, 11.9),
                fontsize=FS_ANNOT*1.2, color='#A9752F',
                bbox=dict(boxstyle='round,pad=0.28', fc='#FCF6EC', ec='#E3C79F'),
                arrowprops=dict(arrowstyle='->', color='#C08A42', lw=1.1,
                                connectionstyle='arc3,rad=-0.15'))
    ax.text(8.35, c.HI + 0.25, '上限 10', fontsize=FS_ANNOT*1.2, color=hi_col,
            ha='right')
    ax.text(0.15, c.LO + 0.25, '下限 −4', fontsize=FS_ANNOT*1.2, color=lo_col)
    ax.set_xlim(0, 8.5); ax.set_ylim(-4.6, 14.9)
    ax.set_xticks(range(0, 9))
    ax.set_ylabel('水位 (cm)')
    ax.set_title('问题二：三种方案水位轨迹与开泵时序', fontsize=FS_TITLE*1.3)
    style_axes(ax, grid='y'); bump_axes(ax)
    ax.legend(frameon=True, loc='lower right', bbox_to_anchor=(0.99, 0.11),
              facecolor='white', edgecolor='none', framealpha=0.93,
              fontsize=FS_LEGEND*1.12, labelspacing=0.4)
    for row, (name, x, col) in enumerate([
            ('最优', (1, 1, 0, 0, 0, 0, 0, 0), blue_col),
            ('最迟', (0, 0, 0, 0, 1, 1, 0, 0), orange_col)]):
        axs = fig.add_subplot(gs[row + 1], sharex=ax)
        for i in range(8):
            on = x[i] == 1
            axs.barh(0, 0.86, left=i + 0.57, height=0.78,
                     color=col if on else '#E9EFF5', edgecolor='white', linewidth=1.0)
        axs.set_xlim(0, 8.5); axs.set_ylim(-0.5, 0.5)
        axs.set_yticks([]); axs.set_xticks(range(0, 9))
        axs.tick_params(axis='x', labelsize=FS_TICK*1.25, labelbottom=(row == 1),
                        length=0)
        for sp in ('top', 'right', 'left'):
            axs.spines[sp].set_visible(False)
        axs.spines['bottom'].set_visible(False)
        axs.text(-0.35, 0, name, ha='right', va='center', fontsize=FS_ANNOT*1.2,
                 color=NEUTRAL_DARK)
    ax.tick_params(labelbottom=False)
    fig.text(0.52, 0.02, '小时序号 t（色块=开泵）', ha='center', fontsize=FS_LABEL*1.3,
             color=COLOR_INK)
    save_fig(fig, OUT + 'fig6_q2_traj.png', vector=True)


def fig7_timing():
    """三套方案开泵时序 × 逐时降雨涨幅 × 时段单价 × 费用构成对照图。"""
    blue_col, orange_col, teal_col = '#4A7EAF', '#D49A55', '#5DA79B'
    schemes = [('最优方案\n第 1–2 小时', q2['optimal'][0]['x'], blue_col),
               ('最迟首泵示例\n第 5–6 小时', (0, 0, 0, 0, 1, 1, 0, 0), orange_col),
               ('鲁棒方案 C\n第 2–4 小时', q3['recommended']['x'], teal_col)]
    hours = c.T
    fig = plt.figure(figsize=(6.6, 3.9))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.25, 2.35], hspace=0.12,
                          left=0.155, right=0.795, top=0.90, bottom=0.13)

    ax = fig.add_subplot(gs[0])
    ax.bar(hours, d, width=0.62, color=NEUTRAL_LIGHT, edgecolor='white', lw=0.7, zorder=2)
    for h_, v in zip(hours, d):
        ax.text(h_, v + 0.14, f'{v:.2f}', ha='center', va='bottom',
                fontsize=FS_ANNOT - 1.2, color=NEUTRAL_DARK)
    ax.set_xlim(0.5, 8.5); ax.set_ylim(0, 4.8)
    ax.set_yticks([0, 2, 4])
    ax.set_ylabel('降雨涨幅 dₜ (cm)', fontsize=FS_LABEL)
    ax.set_xticks(hours); ax.tick_params(labelbottom=False)
    ax.set_title('三套方案开泵时序与时段费用对照', fontsize=FS_TITLE)
    style_axes(ax, grid='y')

    ax2 = fig.add_subplot(gs[1], sharex=ax)
    bw = 0.84
    for yi, (_, x, col) in zip([3, 2, 1], schemes):
        for i, on in enumerate(x):
            h0 = hours[i]
            if on:
                ax2.add_patch(plt.Rectangle((h0 - bw / 2, yi - 0.34), bw, 0.68,
                                            fc=col, ec='white', lw=1.0, zorder=3))
                ax2.text(h0, yi, '开泵', ha='center', va='center', color='white',
                         fontsize=FS_ANNOT, fontweight='bold', zorder=4)
            else:
                ax2.add_patch(plt.Rectangle((h0 - bw / 2, yi - 0.34), bw, 0.68,
                                            fc='#EDF2F7', ec='white', lw=1.0, zorder=2))
        tot, run, st = c.total_cost(x)
        ax2.text(8.68, yi + 0.13, f'总费用 {tot:.0f} 元', ha='left', va='center',
                 fontsize=FS_ANNOT + 0.5, fontweight='bold', color=COLOR_INK, clip_on=False)
        ax2.text(8.68, yi - 0.20, f'运行 {run:.0f} ＋启动 {c.START_FEE * st:.0f}',
                 ha='left', va='center', fontsize=FS_ANNOT - 1, color=NEUTRAL_DARK,
                 clip_on=False)
    for i, price in enumerate(c.COST_H):
        h0 = hours[i]
        ax2.add_patch(plt.Rectangle((h0 - bw / 2, -0.34), bw, 0.68,
                                    fc='#F5F5F5', ec='white', lw=1.0, zorder=2))
        ax2.text(h0, 0, f'{price:.0f}', ha='center', va='center', color=NEUTRAL_DARK,
                 fontsize=FS_ANNOT + 0.5, fontweight='bold', zorder=4)
    ax2.set_ylim(-0.6, 3.55)
    ax2.set_yticks([3, 2, 1, 0])
    ax2.set_yticklabels([s[0] for s in schemes] + ['时段单价\n(元/小时)'],
                        fontsize=FS_ANNOT + 0.5, linespacing=1.35)
    ax2.tick_params(axis='y', length=0, pad=6)
    ax2.set_xlabel('小时序号 t', fontsize=FS_LABEL)
    ax2.tick_params(axis='x', labelsize=FS_TICK + 0.5)
    style_axes(ax2, grid='')
    ax2.spines['left'].set_visible(False)
    save_fig(fig, OUT + 'fig7_q2_gantt.png', vector=True)


def fig8_contour():
    """β 置信矩形上的 h4 等高线热图 + 10 cm 等值线，右附首泵小时环形图。"""
    ci = q2s['ci']
    A = c.RAIN_F[1:5].sum(); B = c.RAIN_F[0:4].sum()
    px = 0.04 * (ci['b1_hi'] - ci['b1_lo']); py = 0.04 * (ci['b2_hi'] - ci['b2_lo'])
    b1 = np.linspace(ci['b1_lo'] - px, ci['b1_hi'] + px, 130)
    b2 = np.linspace(ci['b2_lo'] - py, ci['b2_hi'] + py, 130)
    B1, B2 = np.meshgrid(b1, b2)
    Z = A * B1 + B * B2
    fig = plt.figure(figsize=(6.9, 4.2))
    gs = fig.add_gridspec(1, 2, width_ratios=[2.7, 1.0], wspace=0.32,
                          left=0.11, right=0.97, top=0.88, bottom=0.16)
    ax = fig.add_subplot(gs[0])
    cmap = mcolors.LinearSegmentedColormap.from_list(
        'h4map', ['#2C7BB6', '#7FCDBB', '#FFFFBF', '#FDAE61', '#D7191C'])
    cf = ax.contourf(B1, B2, Z, levels=18, cmap=cmap, alpha=0.92)
    cs = ax.contour(B1, B2, Z, levels=[10.0], colors=['#B30000'], linewidths=1.8)
    ax.clabel(cs, fmt={10.0: 'h₄ = 10 cm'}, fontsize=FS_ANNOT, colors='#B30000')
    ax.scatter([beta[0]], [beta[1]], s=80, c='#111111', edgecolors='white',
               linewidth=1.2, zorder=6)
    ax.annotate('名义 9.973', xy=(beta[0], beta[1]), xytext=(0.19425, 0.0962),
                fontsize=FS_ANNOT, color=COLOR_INK,
                bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='#CCCCCC'),
                arrowprops=dict(arrowstyle='->', color='#333333', lw=1.0, shrinkA=3, shrinkB=9))
    ax.scatter([ci['b1_hi']], [ci['b2_hi']], s=80, marker='X', c='#B30000',
               edgecolors='white', linewidth=1.0, zorder=6)
    ax.annotate('上角 10.253', xy=(ci['b1_hi'], ci['b2_hi']), xytext=(0.1987, 0.1030),
                fontsize=FS_ANNOT, color='#B30000',
                bbox=dict(boxstyle='round,pad=0.25', fc='white', ec='#E6B3B3'),
                arrowprops=dict(arrowstyle='->', color='#B30000', lw=1.0, shrinkA=3, shrinkB=8))
    ax.set_xticks([0.194, 0.195, 0.196, 0.197, 0.198, 0.199, 0.200, 0.201, 0.202])
    ax.set_yticks([0.096, 0.097, 0.098, 0.099, 0.100, 0.101, 0.102, 0.103, 0.104])
    ax.set_xlabel('β₁'); ax.set_ylabel('β₂')
    ax.set_title('第4小时末水位对 (β₁, β₂) 的响应', fontsize=FS_TITLE)
    style_axes(ax, grid=None)
    cb = fig.colorbar(cf, ax=ax, pad=0.02, fraction=0.045)
    cb.set_ticks([9.7, 9.8, 9.9, 10.0, 10.1, 10.2])
    cb.set_label('第4小时末水位 (cm)', fontsize=FS_ANNOT)
    cb.ax.tick_params(labelsize=FS_TICK)
    cb.outline.set_visible(False)
    ax2 = fig.add_subplot(gs[1])
    ld = q2s['latest_dist']
    vals = [ld['5'] * 100, ld['4'] * 100]
    cols = [COLOR_MAIN, COLOR_MAIN_LIGHT]
    w, _ = ax2.pie(vals, colors=cols, startangle=90, counterclock=False, radius=0.95,
                   wedgeprops=dict(width=0.33, edgecolor='white', linewidth=1.5))
    ax2.text(0, 0.08, '最迟首泵', ha='center', va='center', fontsize=FS_ANNOT,
             color=NEUTRAL_DARK)
    ax2.text(0, -0.16, '72% / 28%', ha='center', va='center', fontsize=FS_ANNOT,
             color=COLOR_INK, fontweight='bold')
    ax2.legend(w, ['第5小时 72%', '第4小时 28%'], loc='lower center',
               bbox_to_anchor=(0.5, -0.27), frameon=False, fontsize=FS_ANNOT,
               handlelength=1.0, labelspacing=0.42)
    ax2.set_title('β 扰动下的首泵小时', fontsize=FS_TITLE, pad=10)
    save_fig(fig, OUT + 'fig8_q2_sensitivity.png', vector=True)


def fig9_ribbon_heat():
    """双包络安全带 + 逐时安全余量热条。"""
    rec = q3['recommended']
    fig, (ax, axb) = plt.subplots(2, 1, figsize=(6.4, 3.9), sharex=True,
                                  gridspec_kw={'height_ratios': [5, 1], 'hspace': 0.14})
    tt = np.arange(0, 9)
    hi = np.r_[1.0, rec['hi']]; lo = np.r_[-1.0, rec['lo']]
    blue_col, sand_col, coral_col, amber_col = '#4A7EAF', '#D49A55', '#CC7A70', '#A9752F'
    ax.axhspan(c.LO, c.HI, color='#F4F6F8', alpha=0.9, zorder=0)
    ax.axhline(c.HI, color=coral_col, lw=1.1, ls='--')
    ax.axhline(c.LO, color=blue_col, lw=1.1, ls='--')
    ax.fill_between(tt, lo, hi, color='#C2D3E4', alpha=0.55, zorder=1)
    ax.fill_between(tt, hi, c.HI, color=coral_col, alpha=0.12, zorder=1)
    ax.fill_between(tt, c.LO, lo, color=blue_col, alpha=0.10, zorder=1)
    ax.plot(tt, hi, color=blue_col, lw=2.3, marker='o', ms=5, mfc='white', mew=1.4,
            label='上包络（h₀=+1，雨量×1.1）', zorder=4)
    ax.plot(tt, lo, color=sand_col, lw=2.1, marker='s', ms=4.5, mfc='white', mew=1.3,
            label='下包络（h₀=−1，雨量×0.9）', zorder=4)
    ax.annotate(f'峰值 {hi.max():.2f}', xy=(int(hi.argmax()), hi.max()),
                xytext=(7.95, 9.2), ha='right', va='center',
                fontsize=FS_ANNOT*1.3, color=blue_col,
                arrowprops=dict(arrowstyle='->', color=blue_col, lw=1.0, shrinkB=3))
    ax.annotate(f'谷值 {lo.min():.2f}'.replace('-', '−'), xy=(int(lo.argmin()), lo.min()),
                xytext=(2.8, -3.25), fontsize=FS_ANNOT*1.3, color=amber_col,
                arrowprops=dict(arrowstyle='->', color='#C08A42', lw=1.0))
    ax.text(0.15, c.HI + 0.3, '上限 10', fontsize=FS_ANNOT*1.3, color=coral_col)
    ax.text(0.15, c.LO + 0.3, '下限 −4', fontsize=FS_ANNOT*1.3, color=blue_col)
    ax.set_ylim(-4.6, 10.7); ax.set_xlim(0, 8.35)
    ax.set_ylabel('水位 (cm)')
    ax.set_title('方案C：双包络与逐时余量', fontsize=FS_TITLE*1.3)
    style_axes(ax, grid='y'); bump_axes(ax)
    ax.legend(frameon=False, loc='upper left', bbox_to_anchor=(0.13, 0.99),
              fontsize=FS_LEGEND*1.18, labelspacing=0.35)
    m_up = np.r_[c.HI, c.HI - np.array(rec['hi'])]
    m_lo = np.r_[c.LO, np.array(rec['lo']) - c.LO]
    margin = np.minimum(m_up[1:], m_lo[1:])
    axb.imshow(margin[None, :], aspect='auto', cmap='YlGnBu', vmin=0,
               vmax=max(margin.max(), 3.0), extent=[0.5, 8.5, 0, 1])
    axb.set_yticks([])
    for i, m in enumerate(margin):
        axb.text(i + 1, 0.5, f'{m:.2f}', ha='center', va='center',
                 fontsize=FS_ANNOT*1.3 - 1, color='white' if m > 1.8 else COLOR_INK)
    axb.set_xticks(range(0, 9)); axb.set_xlabel('小时序号 t', fontsize=FS_LABEL*1.3)
    axb.set_ylabel('逐时\n余量', fontsize=FS_ANNOT*1.3, rotation=0, labelpad=18, va='center')
    for sp in ('top', 'right', 'left'):
        axb.spines[sp].set_visible(False)
    axb.tick_params(axis='x', labelsize=FS_TICK*1.3, colors=COLOR_INK)
    axb.tick_params(axis='y', length=0)
    save_fig(fig, OUT + 'fig9_q3_envelope.png', vector=True)


def fig10_lollipop():
    """四方案最坏安全余量棒棒糖图，C 高亮并标注推荐。"""
    opt = q3['optimal']
    names = ['A  4–6 连开', 'B  2、5、6', 'C  2–4 连开', 'D  1、5、6']
    margins = [r['margin'] for r in opt]
    fig, ax = plt.subplots(figsize=(6.4, 3.3))
    y = np.arange(4)[::-1]
    base_col, hi_col = '#A7B6C6', COLOR_MAIN
    ax.axhspan(y[2] - 0.42, y[2] + 0.42, color='#F1F5FA', zorder=0, lw=0)
    for i in range(4):
        hi_peak = max(opt[i]['hi']); lo_min = min(opt[i]['lo'])
        is_c = i == 2
        col = hi_col if is_c else base_col
        ax.plot([0, margins[i]], [y[i], y[i]], color=col, lw=2.4 if is_c else 2.2,
                alpha=0.75 if is_c else 0.85, zorder=2, solid_capstyle='round')
        ax.scatter(margins[i], y[i], s=200 if is_c else 130, color=col, edgecolors='white',
                   linewidth=1.8, zorder=4)
        ax.text(margins[i] + 0.08, y[i] + 0.23, f'{margins[i]:.2f} cm', va='center',
                fontsize=FS_ANNOT + 0.5, color=hi_col if is_c else NEUTRAL_DARK,
                fontweight='bold' if is_c else 'normal')
        sub = f'峰值 {hi_peak:.2f} · 谷值 {lo_min:.2f} · 启动 {opt[i]["starts"]} 次'
        ax.text(0.02, y[i] - 0.31, sub.replace('-', '−'),
                fontsize=FS_ANNOT - 1.2, color='#8C9AAA', va='center')
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=FS_LABEL + 0.5)
    ax.get_yticklabels()[2].set_color(hi_col)
    ax.get_yticklabels()[2].set_fontweight('bold')
    ax.text(1.93, y[2] + 0.50, '★ 推荐', ha='center', va='center', fontsize=FS_ANNOT - 0.3,
            color='#A9752F', fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.28', fc='#FCF6EC', ec='#E3C79F', lw=0.7))
    ax.set_xlim(0, 2.45); ax.set_ylim(-0.55, 3.55)
    ax.set_xlabel('最坏安全余量 (cm)')
    ax.set_title('问题三：并列最优方案安全余量对比', fontsize=FS_TITLE)
    ax.text(2.43, 3.47, '总费用均 48 元', ha='right', va='top',
            fontsize=FS_ANNOT, color='#8C9AAA')
    style_axes(ax, grid='x')
    ax.grid(axis='x', color=NEUTRAL_LIGHT, lw=0.55, alpha=0.9)
    ax.tick_params(axis='y', length=0)
    ax.spines['left'].set_visible(False)
    save_fig(fig, OUT + 'fig10_q3_margin.png', vector=True)


def fig11_waterfall():
    """鲁棒代价瀑布图：确定性最优 28 元 → 运行费 +20 元 → 启动费 ±0 元 → 鲁棒推荐 C 48 元。"""
    tot0, run0, st0 = c.total_cost(q2['optimal'][0]['x'])
    tot1, run1, st1 = c.total_cost(q3['recommended']['x'])
    d_run = run1 - run0
    pct = (tot1 - tot0) / tot0 * 100
    start0, start1 = c.START_FEE * st0, c.START_FEE * st1

    run_col, start_col, delta_col = '#4A7EAF', '#D49A55', '#CC7A70'
    fig, ax = plt.subplots(figsize=(6.4, 3.3))
    w = 0.58
    for xc, run_v, st_v in [(0, run0, start0), (3, run1, start1)]:
        ax.add_patch(plt.Rectangle((xc - w / 2, 0), w, run_v, fc=run_col, ec='white',
                                   lw=1.0, zorder=3))
        ax.add_patch(plt.Rectangle((xc - w / 2, run_v), w, st_v, fc=start_col,
                                   ec='white', lw=1.0, zorder=3))
        ax.text(xc, run_v / 2, f'运行 {run_v:.0f}', ha='center', va='center', color='white',
                fontsize=FS_ANNOT + 0.3, fontweight='bold', zorder=5)
        ax.text(xc, run_v + st_v / 2, f'启动 {st_v:.0f}', ha='center', va='center',
                color='white', fontsize=FS_ANNOT - 1.2, fontweight='bold', zorder=5)
    ax.add_patch(plt.Rectangle((1 - w / 2, tot0), w, d_run, fc=delta_col, ec='white',
                               lw=1.0, alpha=0.92, zorder=3))
    ax.text(1, tot0 + d_run / 2, f'鲁棒代价\n+{d_run:.0f} 元', ha='center', va='center',
            color='white', fontsize=FS_ANNOT + 0.5, fontweight='bold', linespacing=1.25,
            zorder=5)
    for x0, x1, y in [(w / 2, 1 - w / 2, tot0), (1 + w / 2, 2 - w / 2, tot1),
                      (2 + w / 2, 3 - w / 2, tot1)]:
        ax.plot([x0, x1], [y, y], color=NEUTRAL_MID, lw=1.0, ls=(0, (3, 2)), zorder=2)
    ax.add_patch(plt.Rectangle((2 - w / 2, tot1 - 0.9), w, 1.8, fc='white',
                               ec=NEUTRAL_MID, lw=1.1, zorder=4))

    mask = dict(boxstyle='square,pad=0.12', facecolor='white', edgecolor='none')
    ax.text(0, tot0 + 1.7, f'{tot0:.0f} 元', ha='center', va='bottom',
            fontsize=FS_LABEL + 0.3, fontweight='bold', color=COLOR_INK, bbox=mask)
    ax.text(1, tot1 + 1.7, f'+{pct:.1f}%', ha='center', va='bottom',
            fontsize=FS_LABEL + 0.3, fontweight='bold', color=delta_col, bbox=mask)
    ax.text(2, tot1 + 1.7, '±0 元', ha='center', va='bottom',
            fontsize=FS_LABEL + 0.3, fontweight='bold', color=NEUTRAL_DARK, bbox=mask)
    ax.text(3, tot1 + 1.7, f'{tot1:.0f} 元', ha='center', va='bottom',
            fontsize=FS_LABEL + 0.3, fontweight='bold', color=COLOR_INK, bbox=mask)

    ax.set_xticks([0, 1, 2, 3])
    ax.set_xticklabels(['确定性最优\n（问题二）', '运行费变化', '启动费变化',
                        '鲁棒推荐 C\n（问题三）'], fontsize=FS_TICK + 0.5)
    ax.tick_params(axis='x', length=0)
    ax.set_xlim(-0.55, 3.55)
    ax.set_ylim(0, 60)
    ax.set_yticks([0, 10, 20, 30, 40, 50])
    ax.set_ylabel('总费用 (元)')
    ax.set_title('鲁棒代价分解：28 元 → 48 元，增量全部来自运行费', fontsize=FS_TITLE)
    style_axes(ax, grid='y')
    save_fig(fig, OUT + 'fig11_robust_price.png', vector=True)


def fig12_scheme_space():
    """全枚举 256 方案的“总费用—最坏安全余量”散点：鲁棒可行前沿、名义/鲁棒分界与并列最优。"""
    d_hi, d_lo = 1.1 * d, 0.9 * d
    cats = {'rob': [], 'detonly': [], 'none': []}
    for xs in itertools.product((0, 1), repeat=8):
        lv = c.levels(xs, d, 0.0)
        hi = c.levels(xs, d_hi, 1.0)
        lo = c.levels(xs, d_lo, -1.0)
        md = min(c.HI - lv.max(), lv.min() - c.LO)
        mr = min(c.HI - hi.max(), lo.min() - c.LO)
        cost, _, _ = c.total_cost(xs)
        key = 'rob' if mr >= -1e-12 else ('detonly' if md >= -1e-12 else 'none')
        cats[key].append((mr, cost, xs))

    fig, ax = plt.subplots(figsize=(6.6, 3.55))
    ax.axvline(0, color=NEUTRAL_DARK, lw=0.9, ls=(0, (4, 3)), zorder=1)
    ax.scatter(*zip(*[(p[0], p[1]) for p in cats['none']]), marker='x', s=16,
               color=NEUTRAL_MID, linewidths=0.9, alpha=0.8, zorder=2)
    ax.scatter(*zip(*[(p[0], p[1]) for p in cats['detonly']]), marker='o', s=19,
               color=ACCENT_ORANGE, alpha=0.55, edgecolors='none', zorder=2.5)
    ax.scatter(*zip(*[(p[0], p[1]) for p in cats['rob']]), marker='o', s=24,
               color=COLOR_MAIN, alpha=0.82, edgecolors='white', linewidths=0.4, zorder=3)

    opt28 = next(p for p in cats['detonly'] if p[1] == 28.0)
    ax.scatter([opt28[0]], [opt28[1]], marker='D', s=78, color=ACCENT_CORAL,
               edgecolors='white', linewidths=1.1, zorder=6)
    ax.annotate('问题二最优 28 元\n余量 −1.07 cm（越限）',
                xy=(opt28[0] - 0.1, opt28[1] - 1.5), xytext=(-3.55, 12.0),
                fontsize=FS_ANNOT, color=ACCENT_CORAL, fontweight='bold',
                arrowprops=dict(arrowstyle='-|>', color=ACCENT_CORAL, lw=1.1,
                                shrinkA=1, shrinkB=3, connectionstyle='arc3,rad=-0.15'),
                zorder=6)

    for k, idx in {'A': 0, 'B': 1, 'C': 2, 'D': 3}.items():
        r = q3['optimal'][idx]
        is_c = k == 'C'
        ax.scatter([r['margin']], [48.0], marker='*' if is_c else 'o',
                   s=170 if is_c else 95, facecolors=ACCENT_PURPLE if is_c else 'none',
                   edgecolors='white' if is_c else ACCENT_PURPLE,
                   linewidths=0.8 if is_c else 1.6, zorder=5)
    ax.annotate('D 0.30', xy=(0.304, 46.6), xytext=(0.06, 40.5),
                fontsize=FS_ANNOT, color=COLOR_INK,
                arrowprops=dict(arrowstyle='-', color=ACCENT_PURPLE, lw=0.7, alpha=0.65),
                zorder=6)
    ax.annotate('A/B 1.03', xy=(1.05, 46.6), xytext=(1.10, 40.5),
                fontsize=FS_ANNOT, color=COLOR_INK,
                arrowprops=dict(arrowstyle='-', color=ACCENT_PURPLE, lw=0.7, alpha=0.65),
                zorder=6)
    ax.annotate('C（推荐）1.93', xy=(1.932, 49.6), xytext=(1.42, 53.6),
                fontsize=FS_ANNOT, color=ACCENT_PURPLE, fontweight='bold',
                arrowprops=dict(arrowstyle='-', color=ACCENT_PURPLE, lw=0.7, alpha=0.65),
                zorder=6)

    ax.hlines(48, 0, 3.55, colors=COLOR_MAIN, lw=0.9, linestyles=(0, (2, 2)), zorder=1.5)
    ax.text(0.14, 32.0, '鲁棒可行最低费用 48 元（4 套并列）', fontsize=FS_ANNOT + 0.5,
            color=COLOR_MAIN, fontweight='bold')
    ax.text(-8.1, 102.5, '← 角点包络下越限（鲁棒不可行）', fontsize=FS_ANNOT,
            color=NEUTRAL_DARK, ha='left')
    ax.text(0.18, 102.5, '鲁棒可行 →', fontsize=FS_ANNOT, color=COLOR_MAIN,
            ha='left', fontweight='bold')

    handles = [
        Line2D([], [], marker='o', ls='', color=COLOR_MAIN, markersize=5,
               label='鲁棒可行（93）'),
        Line2D([], [], marker='o', ls='', color=ACCENT_ORANGE, alpha=0.75, markersize=5,
               label='名义可行、鲁棒越限（126）'),
        Line2D([], [], marker='x', ls='', color=NEUTRAL_MID, markersize=5,
               label='名义即不可行（37）'),
        Line2D([], [], marker='D', ls='', markerfacecolor=ACCENT_CORAL,
               markeredgecolor='white', markersize=6, label='问题二最优 28 元'),
        Line2D([], [], marker='o', ls='', markerfacecolor='none',
               markeredgecolor=ACCENT_PURPLE, markeredgewidth=1.4, markersize=7,
               label='并列最优 A–D（48 元）'),
    ]
    ax.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.5, -0.165),
              ncol=3, fontsize=FS_ANNOT, handletextpad=0.4, columnspacing=1.0,
              labelspacing=0.35)
    ax.set_xlim(-8.2, 3.75); ax.set_ylim(-2, 108)
    ax.set_xticks([-8, -6, -4, -2, 0, 2])
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.set_xlabel('最坏情形安全余量 (cm)')
    ax.set_ylabel('总费用 (元)')
    ax.set_title('256 个调度方案的费用—安全余量分布', fontsize=FS_TITLE)
    style_axes(ax, grid='y')
    save_fig(fig, OUT + 'fig12_scheme_space.png', vector=True)


if __name__ == '__main__':
    for fn in [fig2_reg_plane, fig3_lag_bars, fig4_b_predict, fig5_noise_density,
               fig6_traj_lanes, fig7_timing, fig8_contour, fig9_ribbon_heat,
               fig10_lollipop, fig11_waterfall, fig12_scheme_space]:
        fn()
        print('done', fn.__name__)
    print('升级版数据图已生成至', OUT)
