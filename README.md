# ConnectX AI 游戏平台

<p align="center">
  <a href="./README.md">简体中文</a> |
  <a href="./docs/README_EN.md">English</a>
</p>

一个基于 Web 的 ConnectX（四子棋）游戏平台，支持人机对战，集成多种 AI 代理，包括随机策略、Minimax 算法和神经网络模型。

## ✨ 功能特性

- 🎮 **可视化游戏界面** - 基于 Vue/Vite 构建的现代化 Web 前端
- 🤖 **多种 AI 代理** - 支持不同难度级别的 AI 对手
  - `random` - 随机策略（带基本威胁检测）
  - `minimax2` - Minimax 算法（深度 2）
  - `minimax3` - Minimax 算法（深度 3）
  - `minimax4` - Minimax 算法（深度 4）
  - `neural` - 基于深度学习的神经网络代理
- 🌐 **WebSocket 通信** - 前后端实时通信
- ☁️ **Cloudflare 隧道支持** - 可将本地服务映射到公网

![项目界面展示](assets/show.jpg)

## 🏗️ 项目结构

```
game/
├── index.html          # 前端入口
├── script.py           # 启动脚本（含 Cloudflare 隧道）
├── ws_server.py        # HTTP + WebSocket 统一服务器
├── assets/             # 前端静态资源   vite6-react-ts
│   ├── index-*.css
│   ├── index-*.js
│   └── show.jpg        # 项目展示图
├── agents/             # AI 代理模块
│   ├── __init__.py
│   ├── ConnectXState.py    # 游戏状态管理类
│   ├── agent_random.py     # 随机策略代理
│   ├── agent_minmax.py     # Minimax 基础实现
│   ├── agent_minmax_2.py   # Minimax 深度 2
│   ├── agent_minmax_3.py   # Minimax 深度 3
│   ├── agent_minmax_4.py   # Minimax 深度 4
│   ├── agent_neural.py     # 神经网络代理
│   └── models/
│       └── connectx_neural.pth  # 预训练神经网络模型
└── docs/
    └── README_EN.md    # English Documentation
```

## 📋 依赖前置

### Python 依赖

本项目需要 Python 3.8+ 以及以下依赖库：

```bash
pip install aiohttp numpy torch
```

| 库名 | 用途 |
|------|------|
| `aiohttp` | 异步 HTTP/WebSocket 服务器 |
| `numpy` | 数值计算与棋盘状态处理 |
| `torch` (PyTorch) | 神经网络模型推理 |

### Cloudflare Tunnel（可选）

如需将本地服务映射到公网（适用于远程访问或 Kaggle 环境），需要安装 Cloudflare Tunnel：

#### Linux (Debian/Ubuntu)

```bash
# 下载并安装 cloudflared
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared-linux-amd64.deb
```

#### Windows

从 [Cloudflare Releases](https://github.com/cloudflare/cloudflared/releases) 下载 `cloudflared-windows-amd64.exe`，并将其添加到系统 PATH 环境变量中。

#### macOS

```bash
brew install cloudflare/cloudflare/cloudflared
```

> **注意**: 如果不安装 Cloudflare，程序仍可正常运行，只是不会创建公网隧道，仅能本地访问。

## 🚀 启动方式

### 方式一：直接启动服务器

```bash
python ws_server.py
```

启动后访问：
- 前端界面：http://localhost:8765
- WebSocket 端点：ws://localhost:8765/ws

### 方式二：使用启动脚本（含公网隧道）

```bash
python script.py
```

此方式会：
1. 启动统一的 HTTP + WebSocket 服务器
2. 自动创建 Cloudflare 隧道（如已安装）
3. 在控制台输出公网访问地址

## 🎯 游戏规则

ConnectX 是经典的四子棋游戏：
- 两位玩家轮流在 6×7 的棋盘上落子
- 棋子会落到所选列的最底部空位
- 先在水平、垂直或对角方向连成 4 子的玩家获胜

## 🧠 AI 代理说明

### 随机代理 (Random)
- 基本的随机落子策略
- 包含简单的威胁检测：优先赢棋和阻挡对手

### Minimax 代理
- 使用 Alpha-Beta 剪枝优化的 Minimax 算法
- 支持不同搜索深度（2/3/4）
- 包含位置评估函数和威胁检测
- 状态缓存优化性能

### 神经网络代理 (Neural)
- 策略-价值网络架构（类似 AlphaGo）
- 输入：3 通道棋盘状态（当前玩家、对手、空位）
- 输出：动作概率分布 + 状态价值评估
- 残差网络结构，支持自动加载预训练模型

## 🔧 开发说明

### 前端
前端基于 React + Vite 构建，已编译的静态文件位于 `assets/` 目录。

### 后端架构
- 使用 `aiohttp` 实现异步 HTTP 和 WebSocket 服务
- 统一端口同时提供静态文件服务和 WebSocket API
- WebSocket 消息类型：
  - `request_agent_move` - 请求 AI 落子
  - `reset` - 重置游戏

## 📄 许可证

本项目仅供学习和研究使用。
