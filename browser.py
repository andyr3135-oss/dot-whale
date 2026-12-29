"""브라우저의 ChatGPT와 Claude 탭. extension/ 확장 프로그램이 알려 주는 상태를 이 PC 안에서만 받는다.

받는 것은 사이트, 탭 번호, 상태, 대화 제목, 대화 주소뿐이다. 대화 내용은 오지 않고, 파일에 적거나 밖으로 보내지 않는다.
"""
import json
import os
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import sessions

PORT = 47613                     # extension/background.js, manifest.json과 같아야 한다
SITES = {"chatgpt": "ChatGPT", "claude": "Claude 웹"}
FORGET = 150                     # 초. 오래 가려진 탭은 1분에 한 번만 소식을 보낸다. 이만큼 없으면 닫힌 것으로 본다
CLICK = 5                        # 초. 누른 지 이보다 오래됐으면 탭을 열지 않는다. 뒤늦게 튀어나오면 방해된다
BLOCK = "browser"                # Session.block. 글은 넣지 못하고, 누르면 탭이 열린다
KEY = re.compile(r"[a-z]{1,12}-\d{1,12}")


class Tabs:
    """탭들의 마지막 소식. 서버 스레드와 읽는 스레드가 함께 쓴다."""

    def __init__(self):
        self.lock, self.tabs, self.clicked, self.wakes = threading.Lock(), {}, {}, {}
        self.server, self.broken = None, ""

    def start(self, port=PORT):
        try:
            self.server = Server(("127.0.0.1", port), Handler)
        except OSError:
            self.broken = f"{port}번 포트를 열지 못했어요"
            return
        self.server.tabs = self
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        if self.server:
            self.server.shutdown()
            self.server.server_close()

    def hear(self, news):
        """확장 프로그램의 소식 하나. 이 탭을 앞으로 가져와야 하면 True. 모르는 모양이면 ValueError."""
        if not isinstance(news, dict):
            raise ValueError
        key, state = news.get("key"), news.get("state")
        if not isinstance(key, str) or not KEY.fullmatch(key) or state not in ("busy", "idle", "gone"):
            raise ValueError
        with self.lock:
            if state == "gone":
                old = self.tabs.pop(key, None)
                self.clicked.pop(key, None)
                site, changed, focus = old and old[0], bool(old), False
            else:
                site, title, talk = (news.get(name) for name in ("site", "title", "talk"))
                if site not in SITES or not isinstance(title, str) or not isinstance(talk, str):
                    raise ValueError
                title = re.sub(r"[\s/\\]+", " ", title).strip()  # 빗금이 있으면 이름표가 폴더로 읽는다
                title = title[:23] + "…" if len(title) > 24 else title
                old = self.tabs.get(key)
                self.tabs[key] = site, state, title or "새 대화", talk[:200], time.monotonic()
                changed = not old or old[:4] != self.tabs[key][:4]
                focus = time.monotonic() - self.clicked.pop(key, float("-inf")) < CLICK
        if changed and site in self.wakes:
            self.wakes[site].set()   # 기다리지 않고 바로 읽게 한다
        return focus

    def click(self, key):
        with self.lock:
            self.clicked[key] = time.monotonic()

    def of(self, site):
        if self.broken:
            raise sessions.ProbeError("unknown", self.broken)
        with self.lock:
            now = time.monotonic()
            self.tabs = {k: t for k, t in self.tabs.items() if now - t[4] < FORGET}
            return [sessions.Session(SITES[site], key, state, title, pid=1, block=BLOCK, talk=talk)
                    for key, (s, state, title, talk, _) in self.tabs.items() if s == site]


class Source:
    """Watcher가 2초마다 묻는 곳. 사이트마다 하나."""

    def __init__(self, tabs, site):
        self.tabs, self.site = tabs, site

    def ask(self):
        return self.tabs.of(self.site)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"  # Windows에서는 켜 두면 남이 쓰는 포트도 열린다


class Handler(BaseHTTPRequestHandler):
    timeout = 5

    def do_POST(self):
        # 웹 페이지는 Origin을 속일 수 없다. 확장 프로그램이 보낸 것만 받는다.
        if not self.headers.get("Origin", "").startswith("chrome-extension://") or self.path != "/tab":
            return self.answer(403)
        try:
            size = int(self.headers.get("Content-Length", ""))
            if not 0 < size <= 4096:
                raise ValueError
            focus = self.server.tabs.hear(json.loads(self.rfile.read(size)))
        except (ValueError, RecursionError):
            return self.answer(400)
        self.answer(200, {"focus": focus})

    def answer(self, code, body=None):
        data = json.dumps(body or {}).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass  # pythonw에는 찍을 곳이 없다. 찍으면 오류가 난다
