"""
统一的 HTTP + WebSocket 服务器
- 静态文件服务（前端 HTML/JS/CSS）
- WebSocket 服务（/ws 路径，用于 AI agent 通信）

启动:
 python ws_server.py

访问:
 http://localhost:8765
"""
import asyncio
import json
import os
import sys

from aiohttp import web

# ensure agents package on path
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
AGENTS_DIR = os.path.join(ROOT, 'agents')
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
if AGENTS_DIR not in sys.path:
    sys.path.insert(0, AGENTS_DIR)

from agents import agent_random, agent_minmax_2, agent_minmax_3, agent_minmax_4, agent_neural


AGENT_MAP = {
    "random": agent_random.agent_random,
    "minimax2": agent_minmax_2.agent,
    "minimax3": agent_minmax_3.agent,
    "minimax4": agent_minmax_4.agent,
    "neural": agent_neural.agent
}


async def websocket_handler(request):
    """处理 WebSocket 连接"""
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    print("Client connected")

    try:
        async for msg in ws:
            if msg.type == web.WSMsgType.TEXT:
                try:
                    data = json.loads(msg.data)
                except Exception:
                    continue

                t = data.get('type')
                if t == 'request_agent_move':
                    board = data.get('board')
                    mark = data.get('mark', 2)
                    diff = data.get('difficulty', 'random')

                    agent_fn = AGENT_MAP.get(diff, agent_random.agent_random)

                    obs = {"board": board, "mark": mark}
                    conf = {"rows": 6, "columns": 7, "inarow": 4}

                    try:
                        action = agent_fn(obs, conf)
                    except TypeError:
                        try:
                            import numpy as np
                            arr = np.array(board + [mark])
                            action = agent_fn(arr, conf)
                        except Exception as e:
                            print("Agent call failed:", e)
                            action = 0

                    await ws.send_str(json.dumps({"type": "agent_move", "action": int(action)}))

                elif t == 'reset':
                    await ws.send_str(json.dumps({"type": "reset_ack"}))

            elif msg.type == web.WSMsgType.ERROR:
                print(f"WebSocket error: {ws.exception()}")
    except Exception as e:
        print(f"WebSocket handler error: {e}")
    finally:
        print("Client disconnected")

    return ws


def create_app():
    app = web.Application()
    
    # WebSocket 路由
    app.router.add_get('/ws', websocket_handler)
    
    # 静态文件服务（前端）
    app.router.add_static('/assets', os.path.join(HERE, 'assets'), name='assets')
    
    # 根路径返回 index.html
    async def index_handler(request):
        return web.FileResponse(os.path.join(HERE, 'index.html'))
    
    app.router.add_get('/', index_handler)
    
    # 其他静态文件（如 favicon 等）
    app.router.add_static('/', HERE, name='root', show_index=False)
    
    return app


def main():
    port = 8765
    print(f"Starting unified server on http://0.0.0.0:{port}")
    print(f"  - Frontend: http://localhost:{port}/")
    print(f"  - WebSocket: ws://localhost:{port}/ws")
    app = create_app()
    web.run_app(app, host='0.0.0.0', port=port, print=None)


if __name__ == '__main__':
    main()
