# -*- coding: utf-8 -*-
"""问题一：无截距二元线性回归（甲场）+ 乙场开环递推预测"""
import json
import numpy as np
import common as c

X = c.design(c.RAIN_A)
y = np.diff(c.LEVEL_A)
beta, *_ = np.linalg.lstsq(X, y, rcond=None)
b1, b2 = beta

fit = X @ beta
resid = y - fit
sse = float(resid @ resid)
rmse = float(np.sqrt(sse / len(y)))
r2_centered = 1 - sse / float(((y - y.mean()) ** 2).sum())
r2_uncentered = 1 - sse / float((y ** 2).sum())

print('=== 问题一(1) 甲场回归 ===')
print(f'b1 (当小时雨量系数) = {b1!r}')
print(f'b2 (前一小时雨量系数) = {b2!r}')
print(f'SSE={sse:.6f}  RMSE={rmse:.6f} cm')
print(f'R2(中心化)={r2_centered:.6f}  R2(未中心化)={r2_uncentered:.6f}')
print('t  r_t  r_{t-1}  实测dh  拟合dh  残差')
for i, ti in enumerate(c.T):
    print(f'{ti}  {c.RAIN_A[ti]:4.0f}  {c.RAIN_A[ti-1]:6.0f}  '
          f'{y[i]:6.2f}  {fit[i]:7.4f}  {resid[i]:+7.4f}')
print()
print('第5小时解释: r5=0, r4=8 -> 拟合dh5 = b2*8 =', repr(float(b2 * 8)),
      ' 实测dh5 =', y[4])

# (2) 乙场开环递推：参数冻结，h0=LEVEL_B[0]，不用乙场实测水位修正
Xb = c.design(c.RAIN_B)
pred = c.LEVEL_B[0] + np.cumsum(Xb @ beta)
err = pred - c.LEVEL_B[1:]
mae = float(np.abs(err).mean())

print()
print('=== 问题一(2) 乙场递推预测 ===')
print('t  预测水位  实测水位  误差')
for i, ti in enumerate(c.T):
    print(f'{ti}  {pred[i]:8.4f}  {c.LEVEL_B[ti]:8.2f}  {err[i]:+8.4f}')
print(f'MAE = {mae!r} cm')

json.dump({'b1': float(b1), 'b2': float(b2), 'pred_b': pred.tolist(),
           'mae': mae, 'rmse_a': rmse, 'r2_centered': r2_centered},
          open('q1_results.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=2)
print('结果已存 q1_results.json')