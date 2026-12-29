"""고래 그림을 한 장에 모아 본다:  python3 preview.py  (Pillow가 있어야 한다)"""
import base64
import io

from PIL import Image, ImageDraw, ImageFont

import sprites

LABEL = {"waiting": "답 기다려요!", "done": "다 했어요!", "busy": "일하는 중", "idle": "쉬는 중",
         "stopped": "멈췄어요", "unknown": "모름", "lost": "연결 끊김"}
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def whale(state, frame, fur, scale):
    return Image.open(io.BytesIO(base64.b64decode(sprites.png(state, frame, fur, scale))))


try:
    font = ImageFont.truetype(FONT, 18)
except OSError:
    font = ImageFont.load_default()
for state in sprites.FRAMES:
    for frame in 0, 1:
        assert {len(r) for r in sprites.draw(state, frame)} == {24} and len(sprites.draw(state, frame)) == 24, state
sheet = Image.new("RGB", (7 * 190 + 10, 550), "#fbf8f3")
pen = ImageDraw.Draw(sheet)
for i, (state, text) in enumerate(LABEL.items()):
    for frame in 0, 1:
        picture = whale(state, frame, sprites.FURS[0], 7)
        sheet.paste(picture, (15 + i * 190, 10 + frame * 180), picture)
    pen.text((20 + i * 190, 370), text, fill="#1f2f56", font=font)
for i, fur in enumerate(sprites.FURS):
    picture = whale("done", 0, fur, 4)
    sheet.paste(picture, (15 + i * 160, 430), picture)
sheet.save("docs/screenshots/states.png")
