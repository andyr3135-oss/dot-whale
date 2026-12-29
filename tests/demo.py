# HackNyang-Dot-Cat(Apache-2.0, e29b382)의 파일을 고래 버전으로 고쳤다. NOTICE를 보라.
"""진짜 노드 없이 창을 구경한다: python tests/demo.py"""
import importlib.machinery
import importlib.util
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), HERE]
import config  # noqa: E402
import fake_node  # noqa: E402

config.CONFIG, config.WINDOW = (os.path.join(tempfile.mkdtemp(), n) for n in ("config.json", "window.json"))


def load_app():
    path = os.path.join(os.path.dirname(HERE), "dotwhale.pyw")
    loader = importlib.machinery.SourceFileLoader("dotwhale", path)
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader("dotwhale", loader))
    loader.exec_module(module)
    return module


def nodes(kinds):
    fake_node.start()
    return [{"name": f"node-{kind}", "ssh": f"{kind}@127.0.0.1"} for kind in kinds]


if __name__ == "__main__":
    dotwhale = load_app()
    dotwhale.ctypes.WinDLL("shcore").SetProcessDpiAwareness(1)
    dotwhale.App({"vms": nodes(sys.argv[1:] or ["ok", "hook", "slow", "cut", "down"])}).root.mainloop()
