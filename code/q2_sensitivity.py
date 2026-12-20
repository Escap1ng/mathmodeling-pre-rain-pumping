# -*- coding: utf-8 -*-
"""问题二敏感性：β 在估计置信区间内扰动时，28元方案是否仍可行/仍最优；
最迟首泵结论是否稳定。β 联合样本来自问题一同款读数分辨率重抽样(seed=SEED)。"""
import json
import itertools
import numpy as np
import common as c

Xb = c.design(c.RAIN_F)
NOM = (1, 1, 0, 0, 0, 0, 0, 0)
beta_nom = c.load_beta()

ALL_X = np.array(list(itertools.product((0, 1), repeat=8)))
CUMX = np.cumsum(ALL_X, axis=1)
RUN = ALL_X @ c.COST_H
prev = np.hstack([np.zeros((256, 1)), ALL_X[:, :-1]])
STARTS = ((ALL_X == 1) & (prev == 0)).sum(axis=1)
COST = RUN + c.START_FEE * STARTS
NOM_IDX = int(np.where((ALL_X == np.array(NOM)).all(axis=1))[0][0])
FIRST = {s: (ALL_X[:, :s - 1] == 0).all(axis=1) & (ALL_X[:, s - 1] == 1)
         for s in range(1, 9)}


def enum(beta):
    cumd = np.cumsum(Xb @ beta)
    LV = cumd[None, :] - c.PUMP * CUMX
    feas = (LV.min(axis=1) >= c.LO - c.TOL) & (LV.max(axis=1) <= c.HI + c.TOL)
    idx = np.where(feas)[0]
    best_i = idx[np.argmin(COST[idx])]
    latest = 0
    for s in range(8, 0, -1):
        if (feas & FIRST[s]).any():
            latest = s
            break
    return (len(idx), float(COST[best_i]),
            tuple(int(v) for v in ALL_X[best_i]), latest, bool(feas[NOM_IDX]))


# 重建 β 联合样本（与 q1_probe 完全一致）
Xa = c.design(c.RAIN_A)
rng = np.random.default_rng(c.SEED)
B = np.array([np.linalg.lstsq(
    Xa, np.diff(c.LEVEL_A + rng.uniform(-0.05, 0.05, 9)), rcond=None)[0]
    for _ in range(5000)])
b1lo, b1hi = np.percentile(B[:, 0], [5, 95])
b2lo, b2hi = np.percentile(B[:, 1], [5, 95])
print(f'β 90%置信矩形: β1∈[{b1lo:.6f},{b1hi:.6f}]  β2∈[{b2lo:.6f},{b2hi:.6f}]')

print('\n角点全枚举:')
print('β1        β2        可行数  最优费用  最优x              最迟首泵  28元方案可行?')
corners = []
for b1, b2 in [(b1lo, b2lo), (b1lo, b2hi), (b1hi, b2lo), (b1hi, b2hi)]:
    n, best, bx, lat, ok = enum(np.array([b1, b2]))
    corners.append({'b1': float(b1), 'b2': float(b2), 'n_feasible': n,
                    'best_cost': best, 'best_x': list(bx),
                    'latest_first_pump': lat, 'nom_feasible': ok})
    print(f'{b1:.6f}  {b2:.6f}  {n:4d}   {best:5.1f}   {str(bx):20s}  {lat}        {ok}')

lv_lo = c.levels(NOM, Xb @ [b1lo, b2lo])
lv_hi = c.levels(NOM, Xb @ [b1hi, b2hi])
margin_lo = float(lv_lo.min() - c.LO)
margin_hi = float(c.HI - lv_hi.max())
print(f'\n28元方案最坏下余量 = {margin_lo:.4f} cm (h2={lv_lo[1]:.4f})')
print(f'28元方案最坏上余量 = {margin_hi:.4f} cm (h8={lv_hi[-1]:.4f})')

# 联合抽样统计（向量化批量）
CUMD = np.cumsum(B @ Xb.T, axis=1)
LV = CUMD[:, None, :] - c.PUMP * CUMX[None, :, :]
feas = (LV.min(axis=2) >= c.LO - c.TOL) & (LV.max(axis=2) <= c.HI + c.TOL)
nom_feas = float(feas[:, NOM_IDX].mean())
best_idx = np.where(feas, COST[None, :], np.inf).argmin(axis=1)
nom_opt = float((best_idx == NOM_IDX).mean())
lat = np.zeros(len(B), int)
for s in range(8, 0, -1):
    hit = (feas & FIRST[s][None, :]).any(axis=1) & (lat == 0)
    lat[hit] = s
best_cost = COST[best_idx]
lat_dist = {s: float((lat == s).mean()) for s in range(1, 9) if (lat == s).any()}
cost_dist = {float(v): float((best_cost == v).mean()) for v in np.unique(best_cost)}
print(f'\n联合抽样 {len(B)} 组:')
print(f'28元方案仍可行: {nom_feas*100:.2f}%   仍最优: {nom_opt*100:.2f}%')
print('最迟首泵分布:', {k: f'{v*100:.1f}%' for k, v in lat_dist.items()})
print('最优费用分布:', {k: f'{v*100:.1f}%' for k, v in cost_dist.items()})

h4_nom = float(37.3 * beta_nom[0] + 25.8 * beta_nom[1])
h4_hi = float(37.3 * b1hi + 25.8 * b2hi)
print(f'\n不开泵第4小时末水位 = 37.3*β1 + 25.8*β2')
print(f'名义值 = {h4_nom:.4f} cm')
print(f'置信矩形上角 = {h4_hi:.4f} cm (>10 则首泵须提前到第4小时)')

json.dump({'ci': {'b1_lo': float(b1lo), 'b1_hi': float(b1hi),
                  'b2_lo': float(b2lo), 'b2_hi': float(b2hi)},
           'corners': corners, 'margin_lo': margin_lo, 'margin_hi': margin_hi,
           'nom_feasible_frac': nom_feas, 'nom_optimal_frac': nom_opt,
           'latest_dist': lat_dist, 'cost_dist': cost_dist,
           'h4_nominal': h4_nom, 'h4_upper': h4_hi},
          open('q2_sensitivity_results.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=2)
print('结果已存 q2_sensitivity_results.json')