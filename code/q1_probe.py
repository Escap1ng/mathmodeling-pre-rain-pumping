# -*- coding: utf-8 -*-
"""问题一探针：估计准则替代方案(L1) + 水位读数分辨率(0.1cm)噪声下限"""
import json
import numpy as np
from scipy.optimize import linprog
import common as c

X = c.design(c.RAIN_A)
y = np.diff(c.LEVEL_A)
Xb = c.design(c.RAIN_B)


def predict_b(beta):
    return c.LEVEL_B[0] + np.cumsum(Xb @ beta)


def mae_b(beta):
    return float(np.abs(predict_b(beta) - c.LEVEL_B[1:]).mean())


b_ols, *_ = np.linalg.lstsq(X, y, rcond=None)

# L1（最小绝对偏差）：min sum(u+v) s.t. Xβ + u - v = y, u,v>=0
n = len(y)
obj = np.r_[np.zeros(2), np.ones(2 * n)]
Aeq = np.hstack([X, np.eye(n), -np.eye(n)])
res = linprog(obj, A_eq=Aeq, b_eq=y,
              bounds=[(None, None)] * 2 + [(0, None)] * (2 * n), method='highs')
assert res.status == 0, res.message
b_l1 = res.x[:2]

print('准则      b1        b2        甲RMSE    甲MAE     乙MAE')
metrics = {}
for name, b in (('OLS', b_ols), ('L1', b_l1)):
    r = y - X @ b
    row = {'b1': float(b[0]), 'b2': float(b[1]),
           'rmse_a': float(np.sqrt((r ** 2).mean())),
           'mae_a': float(np.abs(r).mean()), 'mae_b': mae_b(b)}
    metrics[name] = row
    print(f'{name:4s}  {b[0]:.6f}  {b[1]:.6f}  '
          f'{row["rmse_a"]:.6f}  {row["mae_a"]:.6f}  {row["mae_b"]:.6f}')

# 噪声下限：真实水位=读数+U(-0.05,0.05)，重抽样重拟合
rng = np.random.default_rng(c.SEED)
maes, b1s, b2s = [], [], []
for _ in range(5000):
    yy = np.diff(c.LEVEL_A + rng.uniform(-0.05, 0.05, 9))
    bb, *_ = np.linalg.lstsq(X, yy, rcond=None)
    maes.append(mae_b(bb)); b1s.append(bb[0]); b2s.append(bb[1])
maes = np.array(maes)
p5, p95 = np.percentile(maes, [5, 95])
b1q = np.percentile(b1s, [5, 95]); b2q = np.percentile(b2s, [5, 95])
print()
print('读数分辨率噪声探针（5000次，seed=%d）:' % c.SEED)
print(f'乙MAE分布: 中位数={np.median(maes):.4f}  5%分位={p5:.4f}  95%分位={p95:.4f}')
print(f'b1: {b1q[0]:.4f} ~ {b1q[1]:.4f}  b2: {b2q[0]:.4f} ~ {b2q[1]:.4f}')
print(f'当前OLS的乙MAE={mae_b(b_ols):.4f} 在该分布中的分位='
      f'{(maes < mae_b(b_ols)).mean()*100:.1f}%')

json.dump({'metrics': metrics,
           'noise': {'mae_median': float(np.median(maes)),
                     'mae_p5': float(p5), 'mae_p95': float(p95),
                     'b1_p5': float(b1q[0]), 'b1_p95': float(b1q[1]),
                     'b2_p5': float(b2q[0]), 'b2_p95': float(b2q[1]),
                     'ols_percentile': float((maes < mae_b(b_ols)).mean())}},
          open('q1_probe_results.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=2)
print('结果已存 q1_probe_results.json')