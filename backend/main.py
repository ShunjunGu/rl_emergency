from flask import Flask, request, jsonify
from flask_cors import CORS
import torch
import torch.nn as nn
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
import random

app = Flask(__name__)
CORS(app)

# 强化学习模型定义
class RL调度模型(nn.Module):
    def __init__(self, state_dim, action_dim, hidden_dim=64):
        super(RL调度模型, self).__init__()
        self.fc1 = nn.Linear(state_dim, hidden_dim)
        self.fc2 = nn.Linear(hidden_dim, hidden_dim)
        self.fc3 = nn.Linear(hidden_dim, action_dim)
        self.relu = nn.ReLU()
        self.softmax = nn.Softmax(dim=-1)
    
    def forward(self, x):
        x = self.relu(self.fc1(x))
        x = self.relu(self.fc2(x))
        x = self.fc3(x)
        return self.softmax(x)

# 初始化模型
state_dim = 10  # 状态维度：物资库存、灾害等级、交通状况等
action_dim = 8  # 动作维度：不同的调度策略
model = RL调度模型(state_dim, action_dim)

# 动作空间定义
动作空间 = {
    0: "优先保障医疗物资",
    1: "优先保障生活物资",
    2: "均衡分配策略",
    3: "最小化运输时间",
    4: "最小化运输成本",
    5: "最大化物资利用率",
    6: "分级响应策略",
    7: "跨区域协同策略"
}

# 奖励函数定义
def 计算奖励(调度方案, 物资数据, 灾害数据, 交通数据):
    # 多目标优化：时间、成本、物资利用率
    时间奖励 = 100 - (调度方案["预计时间"] / 120) * 50  # 时间越短奖励越高
    成本奖励 = 100 - (调度方案["总成本"] / 5000) * 50  # 成本越低奖励越高
    
    # 计算物资利用率
    总库存 = sum(物资数据.values())
    总分配 = sum(调度方案["物资分配"].values())
    利用率 = 总分配 / 总库存 if 总库存 > 0 else 0
    利用率奖励 = 利用率 * 100  # 利用率越高奖励越高
    
    # 灾害等级加权
    灾害权重 = 灾害数据["等级"] / 5
    
    # 综合奖励
    总奖励 = (时间奖励 + 成本奖励 + 利用率奖励) * 灾害权重
    
    return 总奖励

# 模拟数据生成
def 生成模拟数据():
    # 生成模拟的物资库存数据
    物资数据 = {
        "帐篷": random.randint(100, 500),
        "食品": random.randint(500, 2000),
        "水": random.randint(1000, 5000),
        "医疗用品": random.randint(200, 1000),
        "救援设备": random.randint(50, 200)
    }
    
    # 生成模拟的灾害数据
    灾害数据 = {
        "等级": random.randint(1, 5),
        "影响范围": random.randint(10, 100),
        "受灾人口": random.randint(100, 10000),
        "持续时间": random.randint(1, 7)
    }
    
    # 生成模拟的交通数据
    交通数据 = {
        "道路畅通度": random.uniform(0.1, 1.0),
        "平均速度": random.randint(20, 80),
        "拥堵路段数": random.randint(0, 10)
    }
    
    return 物资数据, 灾害数据, 交通数据

# 根据动作生成调度方案
def 根据动作生成调度方案(action, 物资数据, 灾害数据, 交通数据):
    # 根据不同动作生成不同的调度方案
    分配比例 = {
        0: {"帐篷": 0.5, "食品": 0.5, "水": 0.6, "医疗用品": 0.95, "救援设备": 0.7},  # 优先医疗
        1: {"帐篷": 0.8, "食品": 0.9, "水": 0.95, "医疗用品": 0.6, "救援设备": 0.5},  # 优先生活
        2: {"帐篷": 0.7, "食品": 0.7, "水": 0.8, "医疗用品": 0.8, "救援设备": 0.7},  # 均衡分配
        3: {"帐篷": 0.6, "食品": 0.6, "水": 0.7, "医疗用品": 0.8, "救援设备": 0.8},  # 最小时间
        4: {"帐篷": 0.5, "食品": 0.5, "水": 0.6, "医疗用品": 0.7, "救援设备": 0.6},  # 最小成本
        5: {"帐篷": 0.8, "食品": 0.8, "水": 0.9, "医疗用品": 0.9, "救援设备": 0.8},  # 最大利用率
        6: {"帐篷": 0.7, "食品": 0.6, "水": 0.7, "医疗用品": 0.9, "救援设备": 0.75}, # 分级响应
        7: {"帐篷": 0.65, "食品": 0.65, "水": 0.75, "医疗用品": 0.85, "救援设备": 0.7}  # 跨区域协同
    }
    
    # 生成物资分配
    物资分配 = {}
    for 物资 in 物资数据:
        物资分配[物资] = int(物资数据[物资] * 分配比例[action][物资])
    
    # 计算预计时间和成本
    if action == 3:  # 最小化运输时间
        预计时间 = int(80 * 交通数据["道路畅通度"])  # 更快
        总成本 = int(6000 * (1 - 交通数据["道路畅通度"]))  # 但成本更高
    elif action == 4:  # 最小化运输成本
        预计时间 = int(150 * 交通数据["道路畅通度"])  # 更慢
        总成本 = int(4000 * (1 - 交通数据["道路畅通度"]))  # 但成本更低
    else:
        预计时间 = int(120 * 交通数据["道路畅通度"])
        总成本 = int(5000 * (1 - 交通数据["道路畅通度"]))
    
    # 生成运输路径
    if action == 7:  # 跨区域协同
        运输路径 = [f"区域仓库{i}→灾区{j}" for i, j in zip(range(5), range(5))]
    else:
        运输路径 = [f"仓库{i}→灾区{j}" for i, j in zip(range(3), range(3))]
    
    return {
        "策略类型": 动作空间[action],
        "物资分配": 物资分配,
        "运输路径": 运输路径,
        "预计时间": 预计时间,
        "总成本": 总成本
    }

# 调度算法实现
def 应急物资调度(物资数据, 灾害数据, 交通数据):
    # 将数据转换为模型输入
    state = np.array([
        物资数据["帐篷"], 物资数据["食品"], 物资数据["水"],
        物资数据["医疗用品"], 物资数据["救援设备"],
        灾害数据["等级"], 灾害数据["影响范围"],
        灾害数据["受灾人口"], 交通数据["道路畅通度"],
        交通数据["平均速度"]
    ])
    
    # 标准化处理
    scaler = StandardScaler()
    state = scaler.fit_transform(state.reshape(1, -1))
    
    # 使用模型预测最佳调度策略
    with torch.no_grad():
        state_tensor = torch.FloatTensor(state)
        action_probs = model(state_tensor)
        action = torch.argmax(action_probs).item()
    
    # 根据动作生成调度方案
    调度方案 = 根据动作生成调度方案(action, 物资数据, 灾害数据, 交通数据)
    
    # 计算奖励
    奖励 = 计算奖励(调度方案, 物资数据, 灾害数据, 交通数据)
    调度方案["奖励值"] = round(奖励, 2)
    
    return 调度方案

# API 端点
@app.route('/api/调度', methods=['POST'])
def 调度接口():
    data = request.json
    物资数据 = data.get('物资数据')
    灾害数据 = data.get('灾害数据')
    交通数据 = data.get('交通数据')
    
    if not all([物资数据, 灾害数据, 交通数据]):
        # 如果没有提供数据，使用模拟数据
        物资数据, 灾害数据, 交通数据 = 生成模拟数据()
    
    调度方案 = 应急物资调度(物资数据, 灾害数据, 交通数据)
    
    return jsonify({
        "status": "success",
        "物资数据": 物资数据,
        "灾害数据": 灾害数据,
        "交通数据": 交通数据,
        "调度方案": 调度方案
    })

@app.route('/api/模拟数据', methods=['GET'])
def 模拟数据接口():
    物资数据, 灾害数据, 交通数据 = 生成模拟数据()
    return jsonify({
        "物资数据": 物资数据,
        "灾害数据": 灾害数据,
        "交通数据": 交通数据
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
