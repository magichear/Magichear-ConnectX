# 安装cloudflare
# !wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
# !sudo dpkg -i cloudflared-linux-amd64.deb

import subprocess
import threading
import time
import socket
import os
import sys
import shutil


def wait_for_port(port, timeout=60):
    """等待本地端口就绪，返回 True 表示就绪，False 表示超时。"""
    start = time.time()
    while time.time() - start < timeout:
        time.sleep(0.5)
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('127.0.0.1', port))
        sock.close()
        if result == 0:
            return True
    return False


def cloudflared_tunnel(port, label="service"):
    """
    等待本地端口就绪后启动 cloudflared，将本地服务映射到公网。
    label 用于区分前端/后端等不同服务的日志。
    """
    if not wait_for_port(port):
        print(f"\n[{label}] 端口 {port} 超时未就绪，跳过 cloudflared 隧道。")
        return

    print(f"\n[{label}] 端口 {port} 已就绪，尝试启动 cloudflared 隧道...")

    # 检查 cloudflared 是否可用
    cf = shutil.which('cloudflared')
    if not cf:
        print(f"[{label}] 未找到 'cloudflared' 可执行文件，跳过公网隧道启动。请安装 cloudflared 或将其加入 PATH。")
        return

    p = subprocess.Popen([cf, "tunnel", "--url", f"http://127.0.0.1:{port}"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    # 打印 stderr 中包含 trycloudflare 的行（通常包含公开 URL）
    for line in p.stderr:
        try:
            l = line.decode(errors='ignore')
        except Exception:
            l = str(line)
        if "trycloudflare.com" in l or "trycloudflare" in l:
            idx = l.find("http")
            if idx >= 0:
                print(f"[{label}] 公网访问地址: {l[idx:].strip()}")
        # 可选：打印其他 stderr 信息以便调试
        # print(l, end='')


def start_backend_script(script_path):
    """以独立进程启动后端脚本（例如 ws_server.py）。返回 subprocess.Popen 对象。"""
    if not os.path.exists(script_path):
        print(f"后端脚本未找到：{script_path}")
        return None
    cmd = [sys.executable, script_path]
    print(f"启动后端脚本: {cmd}")
    # 不捕获输出，直接输出到终端，便于看到错误信息
    return subprocess.Popen(cmd)


if __name__ == '__main__':
    # 统一服务端口（前端 + WebSocket 都在同一端口）
    SERVER_PORT = 8765

    # 当前目录
    CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

    # 启动后端脚本（ws_server.py 现在同时提供前端静态文件和 WebSocket）
    backend_script = os.path.join(CURRENT_DIR, 'ws_server.py')
    backend_proc = start_backend_script(backend_script)

    # 只需要一个 cloudflared 隧道
    threading.Thread(target=cloudflared_tunnel, daemon=True, args=(SERVER_PORT, "服务器")).start()

    print(f"统一服务器已请求启动，端口：{SERVER_PORT}")
    print(f"本地访问: http://127.0.0.1:{SERVER_PORT}")
    print("按 Ctrl+C 可终止此脚本。")

    # 保持主线程运行
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("收到中断信号，退出。")
        try:
            if backend_proc and backend_proc.poll() is None:
                backend_proc.terminate()
        except Exception:
            pass