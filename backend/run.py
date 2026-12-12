import os
import threading

from app import create_app

flask_app = create_app()


def watch_quit():
    """后台监听按键：按 q 退出后端。

    Windows 下用 msvcrt 读单键（无需回车）；其他平台退化为 input + 回车。
    """
    try:
        import msvcrt
    except ImportError:
        while True:
            try:
                cmd = input()
            except EOFError:
                return
            if cmd.strip().lower() in ("q", "quit", "exit"):
                os._exit(0)
        return

    while True:
        if msvcrt.kbhit():
            ch = msvcrt.getch()
            if ch in (b"q", b"Q"):
                print("\n[后端] 收到 q，正在退出...", flush=True)
                os._exit(0)


if __name__ == "__main__":
    print("[后端] 启动于 http://127.0.0.1:5000  （按 q 退出）", flush=True)
    threading.Thread(target=watch_quit, daemon=True).start()
    # 关闭 reloader，否则按键监听在 reloader 子进程里读不到
    flask_app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
