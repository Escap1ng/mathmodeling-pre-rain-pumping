# -*- coding: utf-8 -*-
"""fig1 问题分析技术路线图 —— 严格仿 2026 国赛优秀论文 B091 图1 版式：
三栏逐问（窄左栏问题卡 → 宽中栏方法卡 → 宽右栏产出卡），每卡两行居中同字号黑体；
左栏浅蓝底、中/右栏近白蓝底，统一深青灰细描边；行间竖箭头 + 居中承接说明（白底破线）；
底栏虚线外改为同风格实线卡：交叉验证。门禁：渲染后真实 bbox 不出卡。"""
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

W, H = 1280, 680
FONT = 'Microsoft YaHei'
INK = '#14212B'            # 卡片文字（近黑藏青）
SLATE = '#3E5964'          # 描边 / 箭头 / 承接说明
FILL_L = '#E5EFF8'         # 左栏（问题卡）
FILL_M = '#F5F9FC'         # 中/右栏
WHITE = '#FFFFFF'
FS = 17.5                  # 卡片两行同字号
FS_NOTE = 15.5
plt.rcParams['mathtext.fontset'] = 'stix'


def setup():
    fig = Figure(figsize=(W / 100, H / 100), dpi=100)
    FigureCanvasAgg(fig)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis('off')
    return fig, ax


def card(ax, x, y, w, h, fill):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
        boxstyle='round,pad=0,rounding_size=7', fc=fill, ec=SLATE,
        lw=1.4, ls='solid', zorder=2))


def arrow(ax, p0, p1, lw=1.4, scale=14):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle='-|>', mutation_scale=scale,
                 color=SLATE, lw=lw, shrinkA=0, shrinkB=0, zorder=5))


def T(ax, reg, x, y, s, fs, color=INK, ha='center', box=None, pad=6, tag='',
      bg=None, z=4):
    kw = {}
    if bg:
        kw['bbox'] = dict(boxstyle='square,pad=0.18', fc=bg, ec='none')
    t = ax.text(x, y, s, ha=ha, va='center', fontsize=fs, color=color,
                family=FONT, zorder=z, **kw)
    if box is not None:
        reg.append((t, box, pad, tag or str(s)[:12]))
    return t


def build():
    reg = []
    fig, ax = setup()

    # -------- 几何（按 B091 图1 比例） --------
    x1, w1 = 73, 230
    x2, w2 = 355, 400
    x3, w3 = 807, 400
    cx2 = x2 + w2 / 2            # 中栏中线（行间箭头与说明同此轴）
    rows = [48, 236, 424]
    rh = 104
    bar_y, bar_h = 584, 56

    def two_line_card(x, y, w, h, fill, l1, l2, tag):
        box = (x, y, x + w, y + h)
        card(ax, x, y, w, h, fill)
        # 两行同字号、垂直居中：行槽 24 + 间距 6 + 行槽 24
        top = y + (h - (24 + 6 + 24)) / 2
        T(ax, reg, x + w / 2, top + 12, l1, FS, INK, box=box, pad=6, tag=tag + '.1')
        T(ax, reg, x + w / 2, top + 24 + 6 + 12, l2, FS, INK, box=box, pad=6, tag=tag + '.2')

    # -------- 行 1：问题一 --------
    two_line_card(x1, rows[0], w1, rh, FILL_L, '问题一', '滞后回归与检验', 'r1.c1')
    two_line_card(x2, rows[0], w2, rh, FILL_M,
                  '模型 I  滞后降雨–水位回归',
                  r'$\Delta h_t = \beta_1 r_t + \beta_2 r_{t-1}$', 'r1.c2')
    two_line_card(x3, rows[0], w3, rh, FILL_M,
                  '回归参数估计', '乙场开环递推检验', 'r1.c3')

    # -------- 行 2：问题二 --------
    two_line_card(x1, rows[1], w1, rh, FILL_L, '问题二', '确定性 0–1 调度', 'r2.c1')
    two_line_card(x2, rows[1], w2, rh, FILL_M,
                  '模型 II  全枚举 + MILP', '水位约束 [−4, 10] · 最小总费用', 'r2.c2')
    two_line_card(x3, rows[1], w3, rh, FILL_M,
                  '最优排水方案', '开停时序 · 总费用 · 水位校核', 'r2.c3')

    # -------- 行 3：问题三 --------
    two_line_card(x1, rows[2], w1, rh, FILL_L, '问题三', '区间不确定性调度', 'r3.c1')
    two_line_card(x2, rows[2], w2, rh, FILL_M,
                  '模型 III  角点归约双包络', '初始 ±1 cm · 雨量 90%–110%', 'r3.c2')
    two_line_card(x3, rows[2], w3, rh, FILL_M,
                  '鲁棒排水方案', '最坏情形逐时可行 · 安全余量', 'r3.c3')

    # -------- 横向箭头 --------
    for y0 in rows:
        yc = y0 + rh / 2
        arrow(ax, (x1 + w1 + 2, yc), (x2 - 2, yc))
        arrow(ax, (x2 + w2 + 2, yc), (x3 - 2, yc))

    # -------- 行间竖箭头 + 居中承接说明（白底破线，同 B091） --------
    notes = [
        (rows[0] + rh + 2, rows[1] - 2, '回归参数供问题二、三计算逐时降雨涨幅'),
        (rows[1] + rh + 2, rows[2] - 2, '确定性最优方案未计误差，转入不确定性下的鲁棒寻优'),
    ]
    for y_top, y_bot, txt in notes:
        arrow(ax, (cx2, y_top), (cx2, y_bot), lw=1.5, scale=15)
        ym = (y_top + y_bot) / 2
        T(ax, reg, cx2, ym, txt, FS_NOTE, SLATE, bg=WHITE,
          box=(60, y_top, W - 60, y_bot), pad=2, tag='note', z=6)

    # -------- 底栏：交叉验证（同卡风格） --------
    bar = (x1, bar_y, x3 + w3, bar_y + bar_h)
    card(ax, x1, bar_y, x3 + w3 - x1, bar_h, FILL_M)
    T(ax, reg, W / 2, bar_y + bar_h / 2,
      '交叉验证：全枚举 vs MILP · 角点包络 vs 蒙特卡洛 · β 置信区间敏感性',
      FS_NOTE, INK, box=bar, pad=10, tag='bar')
    arrow(ax, (cx2, rows[2] + rh + 2), (cx2, bar_y - 2), lw=1.5, scale=15)

    # -------- 渲染后 bbox 门禁 --------
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    errs = []
    for t, (bx0, by0, bx1, by1), pad, tag in reg:
        bb = t.get_window_extent(r)
        x0, x1_ = bb.x0, bb.x1
        yt, yb = H - bb.y1, H - bb.y0
        if x0 < bx0 + pad or x1_ > bx1 - pad or yt < by0 + 2 or yb > by1 - 2:
            errs.append(f'{tag}: text [{x0:.1f},{yt:.1f},{x1_:.1f},{yb:.1f}] '
                        f'outside [{bx0},{by0},{bx1},{by1}]')
    if errs:
        print(f'[X] post-render gate failed ({len(errs)}):')
        for e in errs:
            print('  -', e)
        raise SystemExit(2)
    return fig


if __name__ == '__main__':
    import os
    os.makedirs('../figures/png', exist_ok=True)
    os.makedirs('../figures/pdf', exist_ok=True)
    fig = build()
    fig.savefig('../figures/png/fig1_problem_flow.png', dpi=300, bbox_inches='tight',
                pad_inches=0.12, facecolor='white')
    fig.savefig('../figures/pdf/fig1_problem_flow.pdf', bbox_inches='tight',
                pad_inches=0.12, facecolor='white')
    print('fig1 重绘完成（B091 三栏逐问版）')
