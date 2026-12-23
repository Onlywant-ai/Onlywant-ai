"""작품 카드 사진과 저장소 대표 이미지를 만든다.

새 작품을 추가할 때
1. 가로 사진을 tools/photos/ 에 넣는다.
2. WORKS 맨 뒤에 한 줄을 더한다. 마지막 작품의 사진은 가로 전체 폭으로 만들어진다.
3. python tools/build.py 를 실행하고, README.md 에 카드를 하나 더한다.

필요한 것: pip install playwright pillow, Microsoft Edge, Pretendard 글꼴
"""
import base64
import io
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PHOTOS, ASSETS, COVERS = ROOT / "tools/photos", ROOT / "assets", ROOT / "covers"

# cover_top: 대표 이미지에서 사진을 위에서부터 얼마나 내려 자를지 (0 = 맨 위, 1 = 맨 아래)
WORKS = [
    dict(id="yunagi", repo="yunagi-station", name="유나기역", photo="yunagi", cover="yunagi", cover_top=0.25),
    dict(id="plaza", repo="cheongju-cheoldanggan", name="철당간 광장", photo="plaza", cover="plaza-night", cover_top=0.08),
    dict(id="haemu", repo="haemu-baths", name="해무 수영장", photo="haemu", cover="haemu", cover_top=0.6),
    dict(id="street", repo="cheoldanggan-street", name="비 갠 성안길", photo="street", cover="street", cover_top=0.75),
    dict(id="cheongmyeong", repo="cheongmyeong-station", name="청명역", photo="cheongmyeong", cover="cheongmyeong-river", cover_top=1.0),
]

BOARD, INK, TEAL = "#F4F4F0", "#2B3236", "#329289"
BASE = f"*{{box-sizing:border-box;margin:0}}body{{font-family:Pretendard,'Malgun Gothic',sans-serif;color:{INK};word-break:keep-all}}"


def cover(top, name, number):
    num = (f'<b style="border:5px solid {TEAL};border-radius:16px;width:82px;height:66px;display:flex;align-items:center;justify-content:center;'
           f'font-size:36px;font-weight:800">{number:02d}</b>')
    return (f'<div style="width:1280px;height:640px;background:{BOARD};position:relative;overflow:hidden">{top}'
            f'<svg style="position:absolute;left:0;top:484px" width="1280" height="68"><rect y="24" width="1236" height="20" fill="{TEAL}"/><path d="M1234 8L1264 34L1234 60Z" fill="{TEAL}"/></svg>'
            f'<div style="position:absolute;left:44px;top:544px;height:84px;display:flex;align-items:center;gap:26px;font-size:62px;font-weight:800;letter-spacing:-.02em">{num}{name}</div></div>')


def photo_top(name, ratio):
    im = Image.open(PHOTOS / f"{name}.jpg").convert("RGB")
    im = im.resize((1280, round(im.height * 1280 / im.width)), Image.LANCZOS)
    y = round((im.height - 508) * ratio)
    buf = io.BytesIO()
    im.crop((0, y, 1280, y + 508)).save(buf, "PNG")
    return f'<img style="display:block;width:1280px;height:508px" src="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}">'


def main():
    for d in (ASSETS, COVERS):
        d.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)

        def shot(html, scale):
            page = browser.new_page(device_scale_factor=scale, viewport={"width": 1300, "height": 700})
            page.set_content(f"<meta charset=utf-8><style>{BASE}</style>{html}")
            page.evaluate("document.fonts.ready")
            png = page.locator("body > div").screenshot()
            page.close()
            return Image.open(io.BytesIO(png)).convert("RGB")

        for i, k in enumerate(WORKS, 1):
            shot(cover(photo_top(k["cover"], k["cover_top"]), k["name"], i), 1).save(COVERS / f"{i:02d}-{k['repo']}.jpg", quality=90, optimize=True)
        browser.close()

    for k in WORKS:
        im = Image.open(PHOTOS / f"{k['photo']}.jpg").convert("RGB")
        if k is WORKS[-1]:  # 최근 작품은 가로 전체 폭
            h = round(im.width / 2.4)
            y = round((im.height - h) * .4)
            im = im.crop((0, y, im.width, y + h)).resize((1700, 708), Image.LANCZOS)
        else:
            im = im.resize((900, 506), Image.LANCZOS)
        im.save(ASSETS / f"{k['id']}.jpg", quality=86, optimize=True, progressive=True)


if __name__ == "__main__":
    main()
