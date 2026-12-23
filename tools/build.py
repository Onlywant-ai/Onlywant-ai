"""프로필 노선도와 저장소 대표 이미지를 만든다.

새 작품을 추가할 때
1. 가로 사진을 tools/photos/ 에 넣는다.
2. WORKS 맨 뒤에 한 줄을 더한다. 마지막 작품이 주황색 '최근 역'이 된다.
3. python tools/build.py 를 실행하고, README.md 에 역과 카드를 하나씩 더한다.
   역이 N개면 노선도 조각의 width 는 100/N % 이다.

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
    dict(id="yunagi", repo="yunagi-station", name="유나기역", short="유나기역", photo="yunagi", cover="yunagi", cover_top=0.25),
    dict(id="plaza", repo="cheongju-cheoldanggan", name="철당간 광장", short="철당간<br>광장", photo="plaza", cover="plaza-night", cover_top=0.08),
    dict(id="haemu", repo="haemu-baths", name="해무 수영장", short="해무<br>수영장", photo="haemu", cover="haemu", cover_top=0.6),
    dict(id="street", repo="cheoldanggan-street", name="비 갠 성안길", short="비 갠<br>성안길", photo="street", cover="street", cover_top=0.75),
    dict(id="cheongmyeong", repo="cheongmyeong-station", name="청명역", short="청명역", photo="cheongmyeong", cover="cheongmyeong-river", cover_top=1.0),
]

BOARD, INK, TEAL, ORANGE = "#F4F4F0", "#2B3236", "#329289", "#E0703A"
BASE = f"""*{{box-sizing:border-box;margin:0}}body{{font-family:Pretendard,'Malgun Gothic',sans-serif;color:{INK};word-break:keep-all}}
.sign{{position:relative;background:{BOARD};border:2px solid {INK};overflow:hidden}}
.row{{position:absolute;left:-2px;right:-2px;display:flex}}.row>div{{flex:1;position:relative;text-align:center;font-weight:600}}
.dot{{position:absolute;left:50%;transform:translate(-50%,-50%);background:#fff;border-radius:50%}}
.now{{position:absolute;left:50%;transform:translate(-50%,-50%);background:{ORANGE}}}
.now:after{{content:'';position:absolute;inset:0;margin:auto;background:#fff;border-radius:9px;width:52%;height:22%}}"""


def line_sign(w, h, title, size, y, label, thick, dot, now, gap, key):
    """제목과 노선이 있는 표지판. y = 선의 가운데 높이."""
    n = len(WORKS)
    cells = ""
    for i, k in enumerate(WORKS):
        mark = (f'<i class="now" style="top:{y}px;width:{now[0]}px;height:{now[1]}px;border-radius:{now[1]*.2}px"></i>' if i == n - 1 else
                f'<i class="dot" style="top:{y}px;width:{dot}px;height:{dot}px;border:{thick*.45}px solid {TEAL}"></i>')
        cells += f'<div>{mark}<span style="position:absolute;left:0;right:0;top:{y+gap}px;font-size:{label}px;line-height:1.22">{k[key]}</span></div>'
    inset = w * .022 if w > 600 else 6
    head = thick * (1.5 if w > 600 else 1.1)
    rail = (f'<svg style="position:absolute;left:-2px;top:-2px" width="{w}" height="{h}"><rect x="{inset}" y="{y-thick/2}" width="{w-2*inset-head}" height="{thick}" fill="{TEAL}"/>'
            f'<path d="M{w-inset-head-1} {y-thick*1.25}L{w-inset} {y}L{w-inset-head-1} {y+thick*1.25}Z" fill="{TEAL}"/></svg>')
    return (f'<div class="sign" style="width:{w}px;height:{h}px"><h1 style="text-align:center;font-weight:800;letter-spacing:-.02em;'
            f'font-size:{size}px;line-height:1.25;padding-top:{size*.5}px">{title}</h1>{rail}<div class="row" style="top:-2px">{cells}</div></div>')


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

        def cut(im, top, n, stem, suffix):
            """윗부분은 한 장, 아래는 n칸으로 자른다."""
            if top:
                im.crop((0, 0, im.width, top)).save(ASSETS / f"{stem}-title{suffix}.png", optimize=True)
            step = im.width / n
            for i in range(n):
                im.crop((round(i * step), top, round((i + 1) * step), im.height)).save(ASSETS / f"{stem}-{i+1}{suffix}.png", optimize=True)

        title = "걸어 들어갈 수 있는 장소를 만듭니다"
        n = len(WORKS)
        cut(shot(line_sign(850, 176, title, 40, 108, 21, 12, 25, (66, 26), 23, "name"), 2), 84 * 2, n, "line", "")
        cut(shot(line_sign(340, 170, "걸어 들어갈 수 있는<br>장소를 만듭니다", 25, 104, 13.5, 8, 17, (30, 17), 16, "short"), 3), 86 * 3, n, "line", "-m")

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
