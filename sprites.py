"""도트 고래 그림. 24x24 글자 그림을 메모리 안의 PNG로 바꾼다.

HackNyang-Dot-Cat(Apache-2.0)의 sprites.py와 함수 이름, 인자, 상태 이름이 같다. PNG를 만드는 부분은 거기서 가져왔고
고래 그림은 새로 그렸다.
"""
import base64
import struct
import zlib

SIZE = 24

# 글자 하나가 점 하나: . 투명  o 테두리  f 등  l 배  p 볼  e 눈  w 흰색  b 물
WHALE = """
........................
........................
........................
........................
........................
........................
........................
........................
....oooooooo............
..ooffffffffoo..........
.offffffffffffoooo......
offfffffffffffffffo.....
offffffffffffffffffo....
offffffffffffffffffo....
offffffffffffffffffo....
ollllllffffffffffffo....
olllllllllffffffffo.....
.olllllllllllffffo......
..ollllllllllllloo......
...ooooooooooooo........
........................
........................
........................
........................
""".split()

# 덧그리기: (줄, 칸, 글자들). 글자들 안의 빈칸은 "그대로 둔다"는 뜻이다.
TAIL_UP = [(3, 15, "oo   oo"), (4, 14, "offo offo"), (5, 14, "offfoffo"), (6, 15, "offffo"), (7, 16, "offo"),
           (8, 16, "offo"), (9, 16, "offo"), (10, 15, "offffo"), (11, 17, "ffo")]
TAIL_DOWN = [(6, 16, "oo   oo"), (7, 15, "offo offo"), (8, 15, "offfoffo"), (9, 16, "offffo"), (10, 16, "fffo"),
             (11, 17, "ffo")]
EYE_OPEN = [(11, 5, "ee"), (12, 5, "we"), (13, 5, "ee")]
EYE_SHUT = [(12, 4, "e  e"), (13, 5, "ee")]
EYE_HAPPY = [(11, 5, "ee"), (12, 4, "e  e")]
EYE_DOWN = [(12, 5, "ee"), (13, 5, "we")]
CHEEK = [(14, 7, "pp")]
SMILE = [(14, 2, "e"), (15, 1, "ee")]
FIN = [(15, 11, "ooo"), (16, 11, "offo"), (17, 12, "offo"), (18, 13, "oo")]
WAVE_HIGH = [(11, 14, "oo"), (12, 13, "offo"), (13, 12, "offo"), (14, 11, "offo"), (15, 11, "ooo")]
WAVE_LOW = [(13, 14, "ooo"), (14, 12, "ooffo"), (15, 11, "offoo"), (16, 11, "ooo")]
LAPTOP = [(17, 0, "oooooooooo"), (18, 0, "oggggggggo"), (19, 0, "ogggwwgggo"), (20, 0, "oggggggggo"),
          (21, 0, "oooooooooooooo")]
TYPE_A = [(16, 11, "ooo"), (17, 10, "offfo"), (18, 9, "offfo"), (19, 9, "offo"), (20, 9, "oo")]
TYPE_B = [(15, 11, "ooo"), (16, 10, "offfo"), (17, 9, "offfo"), (18, 9, "offo"), (19, 9, "oo")]
SPOUT_A = [(4, 5, "bb bb"), (5, 4, "b  b  b"), (6, 7, "b"), (7, 7, "b")]
SPOUT_B = [(2, 5, "bb bb"), (3, 4, "b  b  b"), (4, 4, "b  b  b"), (5, 7, "b"), (6, 7, "b"), (7, 7, "b")]
CALL = [(1, 7, "rr"), (2, 7, "rr"), (3, 7, "rr"), (4, 7, "rr"), (6, 7, "rr")]
SPARK_A = [(1, 1, "y"), (0, 12, "y"), (7, 0, "y"), (14, 22, "y")]
SPARK_B = [(3, 0, "y"), (1, 13, "y"), (6, 12, "y"), (17, 21, "y")]
SLEEP_A = [(3, 5, "zzzz"), (4, 7, "z"), (5, 6, "z"), (6, 5, "zzzz")]
SLEEP_B = [(1, 8, "zzzz"), (2, 10, "z"), (3, 9, "z"), (4, 8, "zzzz")]
QUESTION = [(1, 6, "zzz"), (2, 5, "z   z"), (3, 8, "zz"), (4, 7, "z"), (6, 7, "z")]
CUT = [(2, 5, "r  r"), (3, 6, "rr"), (4, 6, "rr"), (5, 5, "r  r")]

FACE = CHEEK + SMILE
FRAMES = {  # 상태마다 두 장
    "busy": [TAIL_DOWN + EYE_DOWN + FACE + LAPTOP + TYPE_A, TAIL_DOWN + EYE_DOWN + FACE + LAPTOP + TYPE_B],
    "waiting": [TAIL_UP + EYE_OPEN + FACE + WAVE_HIGH + CALL, TAIL_DOWN + EYE_OPEN + FACE + WAVE_LOW + CALL],
    "done": [TAIL_UP + EYE_HAPPY + FACE + FIN + SPOUT_A + SPARK_A, TAIL_DOWN + EYE_HAPPY + FACE + FIN + SPOUT_B + SPARK_B],
    "idle": [TAIL_DOWN + EYE_SHUT + FACE + FIN + SLEEP_A, TAIL_DOWN + EYE_SHUT + FACE + FIN + SLEEP_B],
    "stopped": [TAIL_DOWN + EYE_SHUT + CHEEK + FIN] * 2,
    "unknown": [TAIL_DOWN + EYE_OPEN + FIN + QUESTION] * 2,
    "lost": [TAIL_DOWN + EYE_SHUT + FIN + CUT] * 2,
}

FURS = [  # (등, 배). 창이 등 색으로 짝을 찾으므로 등 색은 서로 달라야 한다
    ("#4f8fe8", "#e3f0ff"), ("#2f5fb8", "#cfe0fa"), ("#46b3c9", "#ddf6f8"), ("#7d8fd9", "#e6e9fc"),
    ("#9a86dc", "#ece6fd"), ("#4fae94", "#dcf4ea"), ("#6f8aa6", "#e2eaf2"), ("#e58fa6", "#fde6ec"),
]
GREY = ("#c9c9c9", "#e6e6e6")
COLORS = {"o": "#1f2f56", "p": "#f59fb0", "e": "#16213f", "w": "#ffffff", "g": "#7c8aa0",
          "y": "#f5b301", "z": "#6c7a99", "r": "#e2574c", "b": "#58b7f0"}


def fur_for(name):
    """같은 이름이면 언제 켜도 같은 색."""
    return FURS[zlib.crc32(name.encode("utf-8")) % len(FURS)]


FIXED = {"ChatGPT": "#4fae94", "Claude 웹": "#6f8aa6"}  # 브라우저 고래의 색
SPARE = ["#4f8fe8", "#9a86dc", "#46b3c9", "#e58fa6", "#2f5fb8", "#4fae94", "#6f8aa6", "#7d8fd9"]  # 겹칠 때 고르는 차례


def free_fur(name, used):
    """이 이름의 등 색. 다른 고래가 이미 쓰고 있으면 남는 색을 준다. 다 쓰였으면 겹친다."""
    mine = FIXED.get(name) or fur_for(name)[0]
    return next((color for color in [mine, *SPARE] if color not in used), mine)


def draw(state, frame):
    """점 글자의 24x24 목록."""
    rows = [list(row) for row in WHALE]
    for y, x, dots in FRAMES[state][frame]:
        for i, dot in enumerate(dots):
            if dot != " ":
                rows[y][x + i] = dot
    return rows


def png(state, frame, fur, scale):
    """tkinter의 PhotoImage(data=...)에 그대로 넣을 수 있는 PNG."""
    if state in ("unknown", "lost"):
        fur = GREY
    colors = dict(COLORS, f=fur[0], l=fur[1])
    rgba = {dot: bytes.fromhex(c[1:]) + b"\xff" for dot, c in colors.items()}
    rgba["."] = b"\0\0\0\0"
    raw = b""
    for row in draw(state, frame):
        raw += (b"\0" + b"".join(rgba[dot] * scale for dot in row)) * scale

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    side = SIZE * scale
    return base64.b64encode(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", side, side, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b""))
