# -*- coding: utf-8 -*-
"""公共数据、常量与函数。所有脚本统一从此模块取数，避免重复与漂移。"""
import json
import itertools
import numpy as np

SEED = 42                      # 全局随机种子（唯一出处）
AREA = 10000.0                 # 湖面面积 m^2
PUMP = 300.0 / AREA * 100      # 泵排水能力折合水位 3 cm/h
LO, HI = -4.0, 10.0            # 水位约束区间 cm（含端点）
START_FEE = 4.0                # 每次停->开启动费 元
TOL = 1e-12                    # 可行性判定容差

# 表1：两场降雨（序号0为观测前一小时，雨量0；序号1..8为当小时）
RAIN_A = np.array([0, 1, 4, 13, 8, 0, 9, 3, 0], float)
LEVEL_A = np.array([-2.5, -2.4, -1.4, 1.7, 4.4, 5.3, 7.0, 8.6, 8.9])
RAIN_B = np.array([0, 0, 3, 15, 8, 2, 6, 4, 0], float)
LEVEL_B = np.array([-2.0, -2.0, -1.3, 1.8, 5.0, 6.3, 7.5, 9.1, 9.4])
# 表2：未来8小时预报（序号0..8）与逐小时运行费（第1..8小时）
RAIN_F = np.array([0, 1.7, 10.4, 13.7, 11.5, 7.7, 3.8, 0.2, 0.0])
COST_H = np.array([12, 12, 16, 16, 14, 14, 6, 6], float)
T = np.arange(1, 9)


def design(rain):
    """无截距设计矩阵：列为当小时雨量与前一小时雨量。"""
    return np.column_stack([rain[T], rain[T - 1]])


def load_beta(path='q1_results.json'):
    d = json.load(open(path, encoding='utf-8'))
    return np.array([d['b1'], d['b2']])


def levels(x, d, h0=0.0):
    """逐小时末水位：h_t = h0 + sum_{s<=t}(d_s - PUMP*x_s)。"""
    return h0 + np.cumsum(d) - PUMP * np.cumsum(x)


def feasible(lv, lo=LO, hi=HI):
    return bool(lv.min() >= lo - TOL and lv.max() <= hi + TOL)


def total_cost(x):
    """返回 (总费用, 运行费, 启动次数)。启动费按停->开跳变计。"""
    x = np.asarray(x)
    run = float(COST_H @ x)
    prev = np.r_[0, x[:-1]]
    starts = int(((x == 1) & (prev == 0)).sum())
    return run + START_FEE * starts, run, starts


def enumerate_feasible(d, h0=0.0):
    """全枚举 2^8 方案，返回可行方案列表。"""
    out = []
    for x in itertools.product((0, 1), repeat=8):
        lv = levels(x, d, h0)
        if feasible(lv):
            c, run, starts = total_cost(x)
            out.append({'x': x, 'levels': lv.tolist(),
                        'cost': c, 'run': run, 'starts': starts})
    return out