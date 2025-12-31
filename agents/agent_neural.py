"""
ConnectX 神经网络 Agent
使用数据集训练的策略-价值网络进行决策
"""

import os
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
import re


class ConnectXNet(nn.Module):
    """
    ConnectX 策略-价值网络
    输入: 棋盘状态 (3, 6, 7) - 三个通道分别表示当前玩家棋子、对手棋子、空位
    输出: 
        - 策略头: 7个动作的概率分布
        - 价值头: 当前状态的价值评估
    """
    
    def __init__(self, rows=6, columns=7, num_res_blocks=4, num_channels=64):
        super().__init__()
        self.rows = rows
        self.columns = columns
        
        # 输入卷积层
        self.conv_input = nn.Sequential(
            nn.Conv2d(3, num_channels, kernel_size=3, padding=1),
            nn.BatchNorm2d(num_channels),
            nn.ReLU()
        )
        
        # 残差块
        self.res_blocks = nn.ModuleList([
            ResidualBlock(num_channels) for _ in range(num_res_blocks)
        ])
        
        # 策略头 - 输出每个列的选择概率
        self.policy_head = nn.Sequential(
            nn.Conv2d(num_channels, 32, kernel_size=1),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.Flatten(),
            nn.Linear(32 * rows * columns, columns)
        )
        
        # 价值头 - 输出当前状态的评估值
        self.value_head = nn.Sequential(
            nn.Conv2d(num_channels, 32, kernel_size=1),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.Flatten(),
            nn.Linear(32 * rows * columns, 64),
            nn.ReLU(),
            nn.Linear(64, 1),
            nn.Tanh()  # 输出范围 [-1, 1]
        )
    
    def forward(self, x):
        # 共享特征提取
        x = self.conv_input(x)
        for block in self.res_blocks:
            x = block(x)
        
        # 分别输出策略和价值
        policy = self.policy_head(x)
        value = self.value_head(x)
        
        return policy, value


class ResidualBlock(nn.Module):
    """残差块"""
    def __init__(self, num_channels):
        super().__init__()
        self.conv1 = nn.Conv2d(num_channels, num_channels, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm2d(num_channels)
        self.conv2 = nn.Conv2d(num_channels, num_channels, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm2d(num_channels)
    
    def forward(self, x):
        residual = x
        x = F.relu(self.bn1(self.conv1(x)))
        x = self.bn2(self.conv2(x))
        x = F.relu(x + residual)
        return x


def board_to_tensor(board, current_player, rows=6, columns=7):
    """
    将棋盘状态转换为神经网络输入张量
    Args:
        board: 一维列表或字符串，长度42
        current_player: 当前玩家 (1 或 2)
    Returns:
        tensor: shape (3, 6, 7)
    """
    if isinstance(board, str):
        board = [int(c) for c in board]
    
    board_array = np.array(board).reshape(rows, columns)
    opponent = 3 - current_player
    
    # 三个通道
    current_plane = (board_array == current_player).astype(np.float32)
    opponent_plane = (board_array == opponent).astype(np.float32)
    empty_plane = (board_array == 0).astype(np.float32)
    
    tensor = np.stack([current_plane, opponent_plane, empty_plane], axis=0)
    return torch.from_numpy(tensor)


def get_valid_actions(board, columns=7):
    """获取有效动作（未满的列）"""
    if isinstance(board, str):
        board = [int(c) for c in board]
    return [c for c in range(columns) if board[c] == 0]


class NeuralAgent:
    """神经网络 Agent 封装类"""
    
    def __init__(self, model_path=None, device=None):
        self.device = device or torch.device("cuda" if torch.cuda.is_available() else "cpu")
        # 默认构建（如果 checkpoint 匹配则直接 load）
        self.model = ConnectXNet().to(self.device)
        self.model.eval()

        if model_path and os.path.exists(model_path):
            checkpoint = torch.load(model_path, map_location=self.device, weights_only=True)
            # 支持两种 checkpoint 格式: 直接 state_dict 或 包含 'model_state_dict' 的 dict
            state_dict = checkpoint['model_state_dict'] if isinstance(checkpoint, dict) and 'model_state_dict' in checkpoint else checkpoint

            try:
                self.model.load_state_dict(state_dict)
                print(f"模型已从 {model_path} 加载")
            except RuntimeError:
                # 如果加载失败，尝试从 state_dict 推断超参数并重建模型
                print("检测到模型参数与当前网络结构不匹配，尝试自动推断超参数并重建模型...")

                # 推断 num_channels：检查 conv_input 的权重 shape -> out_channels
                num_channels = None
                for k, v in state_dict.items():
                    if k.startswith('conv_input.0.weight'):
                        num_channels = v.shape[0]
                        break

                # 推断 num_res_blocks：扫描 res_blocks.<idx> 的索引
                res_idxs = set()
                for k in state_dict.keys():
                    m = re.match(r'res_blocks\.(\d+)\.', k)
                    if m:
                        res_idxs.add(int(m.group(1)))
                num_res_blocks = max(res_idxs) + 1 if res_idxs else None

                # 使用推断值（若未推断出则回退到默认）
                kwargs = {}
                if num_channels is not None:
                    kwargs['num_channels'] = int(num_channels)
                if num_res_blocks is not None:
                    kwargs['num_res_blocks'] = int(num_res_blocks)

                # 重新构建模型并加载权重
                self.model = ConnectXNet(**kwargs).to(self.device)
                self.model.load_state_dict(state_dict)
                print(f"已重建模型并从 {model_path} 加载（num_channels={kwargs.get('num_channels', 'default')}, num_res_blocks={kwargs.get('num_res_blocks', 'default')})")
    
    def predict(self, board, current_player):
        """
        预测最佳动作
        Returns:
            action: 最佳动作（列索引）
            policy: 动作概率分布
            value: 状态价值
        """
        with torch.no_grad():
            # 转换输入
            state = board_to_tensor(board, current_player).unsqueeze(0).to(self.device)
            
            # 前向传播
            policy_logits, value = self.model(state)
            
            # 获取有效动作并屏蔽无效动作
            valid_actions = get_valid_actions(board)
            
            # 使用 softmax 获取概率
            policy = F.softmax(policy_logits, dim=1).squeeze(0).cpu().numpy()
            
            # 屏蔽无效动作
            mask = np.zeros(7)
            mask[valid_actions] = 1
            masked_policy = policy * mask
            
            # 重新归一化
            if masked_policy.sum() > 0:
                masked_policy = masked_policy / masked_policy.sum()
            else:
                # 如果所有动作都被屏蔽，均匀分布
                masked_policy = mask / mask.sum()
            
            # 选择概率最高的动作
            best_action = valid_actions[np.argmax(masked_policy[valid_actions])]
            
            return best_action, masked_policy, value.item()


# 全局模型实例（懒加载）
_agent_instance = None


def get_model_path():
    """获取模型文件路径"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(current_dir, "models", "connectx_neural.pth")


def agent_neural(observation, configuration):
    """
    神经网络 Agent 入口函数
    兼容 Kaggle 环境和 NumPy 数组格式
    """
    global _agent_instance
    
    # 解析输入
    if isinstance(observation, np.ndarray):
        # 训练环境（NumPy 数组）
        board = observation[:-1].tolist()
        current_player = int(observation[-1])
    elif isinstance(observation, dict):
        # Kaggle 评估环境（字典）
        board = observation["board"]
        current_player = observation["mark"]
    else:
        raise ValueError("Unsupported observation format")
    
    # 懒加载模型
    if _agent_instance is None:
        model_path = get_model_path()
        _agent_instance = NeuralAgent(model_path)
    
    # 获取预测
    action, _, _ = _agent_instance.predict(board, current_player)
    
    return int(action)


# 为 Kaggle 兼容性提供 agent 函数别名
def agent(observation, configuration):
    return agent_neural(observation, configuration)


if __name__ == "__main__":
    # 简单测试
    print("测试神经网络 Agent...")
    
    # 模拟空棋盘
    test_board = [0] * 42
    test_obs = {"board": test_board, "mark": 1}
    test_config = {"columns": 7, "rows": 6, "inarow": 4}
    
    # 检查模型是否存在
    model_path = get_model_path()
    if os.path.exists(model_path):
        action = agent_neural(test_obs, test_config)
        print(f"空棋盘推荐动作: {action}")
    else:
        print(f"模型文件不存在: {model_path}")
        print("请先运行 train_neural.py 进行训练")
