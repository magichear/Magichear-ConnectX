# ConnectX AI Game Platform

<p align="center">
  <a href="../README.md">简体中文</a> |
  <a href="./README_EN.md">English</a>
</p>

A web-based ConnectX (Connect Four) game platform featuring human vs AI gameplay with multiple AI agents including random strategy, Minimax algorithm, and neural network models.

## ✨ Features

- 🎮 **Visual Game Interface** - Modern web frontend built with Vue/Vite
- 🤖 **Multiple AI Agents** - AI opponents with different difficulty levels
  - `random` - Random strategy (with basic threat detection)
  - `minimax2` - Minimax algorithm (depth 2)
  - `minimax3` - Minimax algorithm (depth 3)
  - `minimax4` - Minimax algorithm (depth 4)
  - `neural` - Deep learning-based neural network agent
- 🌐 **WebSocket Communication** - Real-time frontend-backend communication
- ☁️ **Cloudflare Tunnel Support** - Map local services to public internet

![Project Screenshot](../assets/show.jpg)

## 🏗️ Project Structure

```
game/
├── index.html          # Frontend entry
├── script.py           # Startup script (with Cloudflare tunnel)
├── ws_server.py        # Unified HTTP + WebSocket server
├── assets/             # Frontend static assets   vite6-react-ts
│   ├── index-*.css
│   ├── index-*.js
│   └── show.jpg        # Project screenshot
├── agents/             # AI agent modules
│   ├── __init__.py
│   ├── ConnectXState.py    # Game state management class
│   ├── agent_random.py     # Random strategy agent
│   ├── agent_minmax.py     # Minimax base implementation
│   ├── agent_minmax_2.py   # Minimax depth 2
│   ├── agent_minmax_3.py   # Minimax depth 3
│   ├── agent_minmax_4.py   # Minimax depth 4
│   ├── agent_neural.py     # Neural network agent
│   └── models/
│       └── connectx_neural.pth  # Pre-trained neural network model
└── docs/
    └── README_EN.md    # English Documentation
```

## 📋 Prerequisites

### Python Dependencies

This project requires Python 3.8+ and the following dependencies:

```bash
pip install aiohttp numpy torch
```

| Package | Purpose |
|---------|---------|
| `aiohttp` | Async HTTP/WebSocket server |
| `numpy` | Numerical computation and board state processing |
| `torch` (PyTorch) | Neural network model inference |

### Cloudflare Tunnel (Optional)

To map local services to public internet (useful for remote access or Kaggle environment), install Cloudflare Tunnel:

#### Linux (Debian/Ubuntu)

```bash
# Download and install cloudflared
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared-linux-amd64.deb
```

#### Windows

Download `cloudflared-windows-amd64.exe` from [Cloudflare Releases](https://github.com/cloudflare/cloudflared/releases) and add it to your system PATH.

#### macOS

```bash
brew install cloudflare/cloudflare/cloudflared
```

> **Note**: The program will run normally without Cloudflare installed; it just won't create a public tunnel, limiting access to local only.

## 🚀 Getting Started

### Option 1: Direct Server Start

```bash
python ws_server.py
```

After starting, access:
- Frontend: http://localhost:8765
- WebSocket endpoint: ws://localhost:8765/ws

### Option 2: Using Startup Script (with Public Tunnel)

```bash
python script.py
```

This will:
1. Start the unified HTTP + WebSocket server
2. Automatically create a Cloudflare tunnel (if installed)
3. Print the public access URL to console

## 🎯 Game Rules

ConnectX is the classic Connect Four game:
- Two players take turns placing pieces on a 6×7 board
- Pieces fall to the lowest empty position in the selected column
- The first player to connect 4 pieces horizontally, vertically, or diagonally wins

## 🧠 AI Agent Description

### Random Agent
- Basic random placement strategy
- Includes simple threat detection: prioritizes winning and blocking opponent

### Minimax Agent
- Minimax algorithm optimized with Alpha-Beta pruning
- Supports different search depths (2/3/4)
- Includes position evaluation function and threat detection
- State caching for performance optimization

### Neural Network Agent
- Policy-Value network architecture (similar to AlphaGo)
- Input: 3-channel board state (current player, opponent, empty)
- Output: Action probability distribution + state value evaluation
- Residual network structure with automatic pre-trained model loading

## 🔧 Development Notes

### Frontend
Frontend is built with React + Vite; compiled static files are in the `assets/` directory.

### Backend Architecture
- Uses `aiohttp` for async HTTP and WebSocket services
- Single port serves both static files and WebSocket API
- WebSocket message types:
  - `request_agent_move` - Request AI move
  - `reset` - Reset game

## 📄 License

This project is for learning and research purposes only.

