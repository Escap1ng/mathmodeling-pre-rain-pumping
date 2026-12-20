# -*- coding: utf-8 -*-
"""问题二：8小时泵调度全枚举（2^8=256），最迟首泵 + 最低费用"""
import json
import numpy as np
import common as c

beta = c.load_beta()
d = c.design(c.RAIN_F) @ beta
nopump = np.cumsum(d)

print('降雨涨幅 d_t (cm):', np.round(d, 6).tolist())
print('不开泵水位轨迹:', np.round(nopump, 6).tolist())

results = c.enumerate_feasible(d, h0=0.0)
print(f'可行方案数: {len(results)} / 256')

# 最迟首泵：首泵在第s小时 => x[0..s-2]=0 且 x[s-1]=1
latest = None
for s in range(8, 0, -1):
    cand = [r for r in results
            if all(v == 0 for v in r['x'][:s - 1]) and r['x'][s - 1] == 1]
    if cand:
        latest = (s, cand)
        break
s, cand = latest
print(f'最迟首泵: 第{s}小时, 该约束下可行方案数={len(cand)}')
ex = min(cand, key=lambda r: r['cost'])
print('示例可行方案 x =', ex['x'], ' 费用 =', ex['cost'])
print('示例水位 =', np.round(ex['levels'], 6).tolist())
if s < 8:
    print(f'首泵若推迟到第{s+1}小时: 前{s}小时全停, 第{s}小时末水位='
          f'{nopump[s-1]:.6f} > 10, 必然越限')

best = min(r['cost'] for r in results)
ties = [r for r in results if abs(r['cost'] - best) < 1e-9]
print(f'最低总费用 = {best}, 并列最优方案数 = {len(ties)}')
for r in ties:
    print('x =', r['x'], f"运行费={r['run']}, 启动次数={r['starts']}, "
          f"总费用={r['cost']}")
    print('  水位 =', np.round(r['levels'], 6).tolist())

json.dump({'d': d.tolist(), 'nopump': nopump.tolist(),
           'n_feasible': len(results), 'latest_first_pump': s,
           'best_cost': best,
           'optimal': [{'x': list(r['x']), 'levels': r['levels'],
                        'run': r['run'], 'starts': r['starts']} for r in ties]},
          open('q2_results.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=2)
print('结果已存 q2_results.json')