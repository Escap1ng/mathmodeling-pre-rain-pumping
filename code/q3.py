# -*- coding: utf-8 -*-
"""问题三：区间鲁棒泵调度。角点归约(系数全正) + 全枚举 + 蒙特卡洛复核"""
import json
import itertools
import numpy as np
import common as c

beta = c.load_beta()
assert beta[0] > 0 and beta[1] > 0, '系数须全正，角点归约才成立'
d = c.design(c.RAIN_F) @ beta
d_hi, d_lo = 1.1 * d, 0.9 * d

results = []
for x in itertools.product((0, 1), repeat=8):
    hi = c.levels(x, d_hi, +1.0)   # 上界最坏: 初始+1, 雨量全1.1倍
    lo = c.levels(x, d_lo, -1.0)   # 下界最坏: 初始-1, 雨量全0.9倍
    if hi.max() <= c.HI + c.TOL and lo.min() >= c.LO - c.TOL:
        cost, run, starts = c.total_cost(x)
        results.append({'x': x, 'hi': hi.tolist(), 'lo': lo.tolist(),
                        'cost': cost, 'run': run, 'starts': starts})

print(f'鲁棒可行方案数: {len(results)} / 256')
best = min(r['cost'] for r in results)
ties = [r for r in results if abs(r['cost'] - best) < 1e-9]
print(f'最低总费用 = {best}, 并列最优方案数 = {len(ties)}')
for r in ties:
    print('x =', r['x'], f"运行费={r['run']}, 启动次数={r['starts']}")
    print('  上包络 =', np.round(r['hi'], 6).tolist())
    print('  下包络 =', np.round(r['lo'], 6).tolist())

# 并列最优中按"最坏情形安全余量最大"推荐
for r in ties:
    r['margin'] = min(c.HI - max(r['hi']), min(r['lo']) - c.LO)
print('并列方案最坏安全余量:',
      {str(r['x']): round(r['margin'], 4) for r in ties})
rec = max(ties, key=lambda r: r['margin'])
print(f"推荐方案 x = {rec['x']}  最坏余量 = {rec['margin']:.4f} cm")

# 蒙特卡洛复核：推荐方案在随机误差组合下是否恒满足约束
rng = np.random.default_rng(c.SEED)
x = rec['x']
viol = 0
worst_hi, worst_lo = -np.inf, np.inf
for _ in range(20000):
    h0 = rng.uniform(-1, 1)
    rr = c.RAIN_F[c.T] * rng.uniform(0.9, 1.1, 8)
    dd = beta[0] * rr + beta[1] * np.r_[0.0, rr[:-1]]
    lv = c.levels(x, dd, h0)
    worst_hi = max(worst_hi, lv.max())
    worst_lo = min(worst_lo, lv.min())
    if lv.max() > c.HI + 1e-9 or lv.min() < c.LO - 1e-9:
        viol += 1
print(f'蒙特卡洛20000组(推荐方案): 越限次数={viol}, '
      f'样本最高水位={worst_hi:.6f}, 样本最低水位={worst_lo:.6f}')

json.dump({'n_feasible': len(results), 'best_cost': best,
           'optimal': [{'x': list(r['x']), 'hi': r['hi'], 'lo': r['lo'],
                        'run': r['run'], 'starts': r['starts'],
                        'margin': r['margin']} for r in ties],
           'recommended': {'x': list(rec['x']), 'margin': rec['margin'],
                           'hi': rec['hi'], 'lo': rec['lo']},
           'mc': {'scheme': list(x), 'violations': viol,
                  'worst_hi': float(worst_hi), 'worst_lo': float(worst_lo)}},
          open('q3_results.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=2)
print('结果已存 q3_results.json')