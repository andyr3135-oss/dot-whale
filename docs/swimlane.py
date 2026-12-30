"""README의 스윔레인 그림을 만든다. 고래는 프로그램이 쓰는 그림(sprites.py)을 그대로 쓴다.

python docs/swimlane.py [Pretendard 글꼴 파일(woff2)]   (Playwright Chromium 필요)
"""
import base64
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import sprites  # noqa: E402

ICON = {
    "send": "M22 2 11 13M22 2l-7 20-4-9-9-4z",
    "bell": "M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9M10.3 21a2 2 0 0 0 3.4 0",
    "tap": "M9 9l5 12 1.8-5.2L21 14zM7.2 2.2 8 5.1M5.1 8l-2.9-.8M14 4.1 12 6M6 12l-1.9 2",
    "pen": "M12 20h9M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z",
    "check": "M22 11.1V12a10 10 0 1 1-5.9-9.1M22 4 12 14l-3-3",
    "play": "M6 3l14 9-14 9z",
    "change": "M3 12a9 9 0 0 1 15-6.7L21 8M21 3v5h-5M21 12a9 9 0 0 1-15 6.7L3 16M3 21v-5h5",
    "cut": "M2 2l20 20M8.5 16.4a5 5 0 0 1 7 0M5 12.9a10 10 0 0 1 5.2-2.8M19 12.9a10 10 0 0 0-2-1.5M12 20h.01",
    "window": "M3 4h18v16H3zM3 9h18M7 6.5h.01",
    "text": "M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2zM8 8h8M8 12h5",
    "eye": "M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12M12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6",
    "keyboard": "M2 5h20v14H2zM6 9h.01M10 9h.01M14 9h.01M18 9h.01M7 15h10",
    "shield": "M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10M9 12l2 2 4-4",
    "hand": "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20M4.9 4.9l14.2 14.2",
    "key": "M15.5 7.5 19 4l2 2M12 11l3.5-3.5M12 11a5 5 0 1 1-7 7 5 5 0 0 1 7-7",
    "tab": "M3 5h18v14H3zM3 10h18M9 5v5",
    "file": "M14 2H6v20h12V6zM9 13l6 5M15 13l-6 5",
}
X = [98 + 106 * i for i in range(6)]       # 칸의 왼쪽
Y = [96, 204, 312]                         # 줄마다 상자의 위쪽
W, H = 96, 80
LANES = [("나", "일을 맡긴 사람", 88), ("dot-whale", "내 PC의<br>작은 창", 196), ("AI", "Claude Code,<br>ChatGPT,<br>Claude 웹", 304)]
STEPS = ["맡기기", "지켜보기", "부르기", "살펴보기", "답하기", "다시 일하기"]
# (칸, 줄, 그림, 제목, 설명, 번호표, 예외인가)
BOXES = [
    (0, 0, "send", "일 맡기기", "여러 컴퓨터와<br>브라우저 탭에", "", 0),
    (2, 0, "bell", "소식 보기", "하던 일은 그대로", "4 키보드 보호", 0),
    (3, 0, "tap", "고래 누르기", "부른 고래 하나", "", 0),
    (4, 0, "pen", "다음 글 쓰기", "고래 창에서 바로", "", 0),
    (5, 0, "check", "결과 확인", "“들어갔어요!”", "", 0),
    (1, 1, "whale:busy", "상태 읽기", "2초마다,<br>탭은 바뀔 때마다", "1 상태 확인", 0),
    (2, 1, "whale:waiting", "고래로 부르기", "답 기다려요!<br>다 했어요!", "2 헛알림 방지", 0),
    (3, 1, "whale:done", "답 보여 주기", "마지막 답과<br>묻는 내용", "", 0),
    (4, 1, "whale:idle", "보내기 전 확인", "쉬는 중인지,<br>편집기는 없는지", "5 전달 확인", 0),
    (5, 1, "whale:busy", "시작 확인", "일하는 고래로<br>바뀌는지 확인", "7 시작 확인", 0),
    (0, 2, "play", "일 시작", "맡긴 자리에서", "", 0),
    (1, 2, "change", "상태 변화", "끝남, 질문, 오류", "", 0),
    (2, 2, "cut", "연결 끊김", "회색 고래,<br>알림 없음", "3 모름 표시", 1),
    (3, 2, "window", "진짜 창 열기", "허락, 질문과<br>웹 대화는 직접", "", 1),
    (4, 2, "text", "글 받기", "글 칸에만 도착", "6 허락 보호", 0),
    (5, 2, "play", "다시 일하기", "받은 글로 이어서", "", 0),
]
SEVEN = [
    ("eye", "상태 확인", "내 PC와 다른 컴퓨터, 브라우저 탭의<br>상태를 한 창에 모아 표시", 0),
    ("check", "헛알림 방지", "일이 끝나는 모습을 확인한 때만<br>“다 했어요!”", 0),
    ("cut", "모름 표시", "연결이 끊기면 끝났다고 하지 않고<br>회색 고래로 표시", 1),
    ("keyboard", "키보드 보호", "창이 올라와도 쓰던 창의<br>키보드를 뺏지 않음", 0),
    ("shield", "전달 확인", "받을 수 없는 때이거나 편집기가<br>열려 있으면 보내지 않음", 0),
    ("hand", "허락 보호", "보내는 순간 허락 창이 떠도<br>대신 누르지 않음", 0),
    ("play", "시작 확인", "일을 시작한 것을 확인한 뒤에만<br>“들어갔어요!”", 0),
]
KEEP = [(0, 2, "tab", "탭에서는 상태, 제목, 주소만"), (2, 2, "key", "다른 컴퓨터는 SSH 열쇠로만"), (4, 2, "file", "읽은 답은 파일에 남기지 않음")]


def svg(name, size=17):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="{ICON[name]}"/></svg>'


def picture(name):
    if name.startswith("whale:"):
        return f'<img src="data:image/png;base64,{sprites.png(name[6:], 0, sprites.FURS[0], 4).decode()}">'
    return svg(name)


def at(x, y, w, h, kind, body="", more=""):
    return f'<div class="{kind}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{more}">{body}</div>'


def arrows():
    mid = [x + W / 2 for x in X]
    side = lambda a, b, lane: f"M{X[a] + W} {Y[lane] + 34}H{X[b] - 3}"                       # noqa: E731
    down = lambda c, a, b, dx=0: f"M{mid[c] + dx} {Y[a] + H}V{Y[b] - 3}"                     # noqa: E731
    up = lambda c, a, b, dx=0: f"M{mid[c] + dx} {Y[a]}V{Y[b] + H + 3}"                       # noqa: E731
    solid = [down(0, 0, 2), side(0, 1, 2), up(1, 2, 1), side(1, 2, 1), up(2, 1, 0), side(2, 3, 0), down(3, 0, 1, -34), up(3, 1, 0, 34), side(3, 4, 0),
             down(4, 0, 1), down(4, 1, 2, -40), side(4, 5, 2), up(5, 2, 1), up(5, 1, 0)]
    odd = [side(1, 2, 2), up(2, 2, 1, 41), down(3, 1, 2), f"M{mid[3]} {Y[2] + H}V{Y[2] + H + 15}H{mid[5]}V{Y[2] + H + 3}"]
    line = lambda d, k: f'<path d="{d}" class="{k}" marker-end="url(#{k})"/>'                # noqa: E731
    head = lambda k, c: f'<marker id="{k}" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse"><path d="M0 0L8 4L0 8z" fill="{c}"/></marker>'  # noqa: E731
    return ('<svg class="lines" width="1000" height="520"><defs>' + head("solid", "#2458b8") + head("odd", "#c2334d") + "</defs>"
            + "".join(line(d, "solid") for d in solid) + "".join(line(d, "odd") for d in odd) + "</svg>")


def page(font):
    face = f"@font-face{{font-family:P;src:url(data:font/woff2;base64,{base64.b64encode(Path(font).read_bytes()).decode()});font-weight:45 920}}" if font else ""
    out = ['<h1>일을 맡긴 AI가 나를 부르고 다시 일하는 순서</h1>',
           '<div class="legend"><i></i>일의 순서<i class="o"></i>예외 상황</div>', at(8, 46, 984, 462, "frame")]
    out += [at(X[i], 56, W, 24, "step", f"<b>{i + 1}</b>{s}") for i, s in enumerate(STEPS)]
    for name, note, y in LANES:
        out += [at(16, y, 74, 100, "who", f"<b>{name}</b><small>{note}</small>"), at(94, y, 642, 100, "lane")]
    out.append(arrows())
    for c, lane, pic, title, note, tag, odd in BOXES:
        out.append(at(X[c], Y[lane], W, H, "box" + " odd" * odd, f"{picture(pic)}<b>{title}</b><small>{note}</small>" + (f"<em>{tag}</em>" if tag else "")))
    out += [at(16, 424, 74, 74, "who keep", "<b>지키는 것</b><small>개인 정보</small>"), at(94, 424, 642, 74, "lane keep")]
    out += [at(X[c], 441, 106 * n - 10, 40, "saved", f"{svg(i, 16)}<b>{t}</b>") for c, n, i, t in KEEP]
    out.append(at(746, 56, 238, 24, "step side", "안심하고 맡기는 일곱 가지"))
    out += [at(746, 88 + 58.9 * i, 238, 56, "seven" + " odd" * odd, f"<p><em>{i + 1}</em>{svg(ic, 15)}<b>{t}</b></p><small>{n}</small>") for i, (ic, t, n, odd) in enumerate(SEVEN)]
    return f"<meta charset=utf-8><style>{face}{CSS}</style>" + "".join(out)


CSS = """
*{box-sizing:border-box;margin:0}body{width:1000px;height:516px;background:#fff;color:#1b2a4e;font-family:P,"Noto Sans CJK KR",sans-serif;position:relative;letter-spacing:-.02em}
h1{position:absolute;left:10px;top:4px;font-size:25px;font-weight:800;letter-spacing:-.04em}
.legend{position:absolute;right:14px;top:16px;font-size:12px;color:#44526f;display:flex;align-items:center;gap:7px}.legend i{width:26px;border-top:2px solid #2458b8;margin-left:12px}.legend .o{border-top:2px dashed #c2334d}
div[style]{position:absolute}.lines{position:absolute;left:0;top:0;fill:none}.lines path.solid{stroke:#2458b8;stroke-width:1.7}.lines path.odd{stroke:#c2334d;stroke-width:1.7;stroke-dasharray:5 3.5}
.frame{border:2px solid #2458b8;border-radius:7px}
.step{background:linear-gradient(90deg,#1c3f8c,#2f6fdc);color:#fff;border-radius:12px;font-size:12.5px;font-weight:700;display:flex;align-items:center;justify-content:center;gap:5px;white-space:nowrap}
.step b{background:#fff;color:#1c3f8c;border-radius:50%;width:15px;height:15px;font-size:10.5px;display:grid;place-items:center}.step.side{background:linear-gradient(90deg,#23708a,#2f94a8);border-radius:5px}
.who{background:#d5e4fb;border-radius:7px;text-align:center;display:flex;flex-direction:column;justify-content:center;gap:3px}.who b{font-size:13.5px}.who small{font-size:10px;color:#5a6a8a;line-height:1.3}
.lane{background:#f1f6fe;border-radius:7px}.who.keep{background:#d9eef1}.lane.keep{background:#eff8f9}
.box{background:#fff;border:1.6px solid #6f9be6;border-radius:7px;box-shadow:0 1px 3px #1c3f8c26;display:flex;flex-direction:column;align-items:center;padding-top:7px;text-align:center;color:#2458b8}
.box b{font-size:12.5px;color:#1b2a4e;margin-top:3px;line-height:1.25;white-space:nowrap}.box small{font-size:10px;line-height:1.28;color:#5a6a8a;margin-top:1px}
.box img{height:31px;width:31px;margin:-10px 0 -2px;image-rendering:pixelated}
.box em{position:absolute;bottom:-9px;background:#2458b8;color:#fff;font:700 10.5px P,"Noto Sans CJK KR",sans-serif;border-radius:9px;padding:2px 8px;white-space:nowrap}
.box.odd{border:1.6px dashed #c2334d;background:#fff4f6;color:#c2334d;box-shadow:none}.box.odd em{background:#fbd3da;color:#8d1d33}
.saved{background:#fff;border:1.4px solid #7dbcc7;border-radius:6px;display:flex;align-items:center;justify-content:center;gap:6px;color:#23708a}.saved b{font-size:12px;color:#1b2a4e;white-space:nowrap}
.seven{background:#eff8f9;border:1px solid #cfe6ea;border-radius:6px;padding:4px 9px;color:#23708a}.seven p{display:flex;align-items:center;gap:5px}.seven b{font-size:12.5px;color:#1b2a4e}
.seven em{font:700 10.5px P,sans-serif;background:#2458b8;color:#fff;border-radius:8px;padding:1px 7px}.seven small{display:block;font-size:10.5px;line-height:1.3;color:#44526f;margin-top:1px}
.seven.odd{background:#fff4f6;border:1px dashed #c2334d;color:#c2334d}.seven.odd em{background:#fbd3da;color:#8d1d33}
"""
JS = """async d => {
  const im = await createImageBitmap(new Blob([Uint8Array.from(atob(d), c => c.charCodeAt(0))]))
  const c = Object.assign(document.createElement('canvas'), {width: im.width, height: im.height})
  c.getContext('2d').drawImage(im, 0, 0)
  return c.toDataURL('image/webp', .84).split(',')[1]
}"""

if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch()
        view = browser.new_page(viewport={"width": 1000, "height": 516}, device_scale_factor=2)
        view.set_content(page(sys.argv[1] if len(sys.argv) > 1 else ""))
        view.evaluate("document.fonts.ready")
        view.wait_for_timeout(300)
        over = view.evaluate("[...document.querySelectorAll('.box,.seven,.saved,.step,.who')].filter(e => e.scrollWidth > e.clientWidth + 1 || [...e.children].some(c => c.tagName != 'EM' && c.getBoundingClientRect().bottom > e.getBoundingClientRect().bottom)).map(e => e.innerText)")
        shot = base64.b64encode(view.screenshot()).decode()
        out = ROOT / "docs/screenshots/swimlane.webp"
        out.write_bytes(base64.b64decode(view.evaluate(JS, shot)))
        print(out.name, out.stat().st_size // 1024, "KB · 넘친 글", over)
        browser.close()
