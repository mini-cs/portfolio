"""그림 파일 검사 (2026-12-14 서비스 소개서 개편)."""
import re

from page import ROOT, html, imgs

IMG = ROOT / "public" / "img"
NEW = [
    "bookgrow-home.jpg", "bookgrow-ai-summary.jpg", "bookgrow-ai-recommend.jpg",
    "pyeobom-models.jpg", "pyeobom-answer-1214.jpg",
    "pyeobom-notfound.jpg", "pyeobom-request.jpg",
]


def test_new_images_exist():
    missing = [n for n in NEW if not (IMG / n).exists()]
    assert not missing, missing


def test_no_erd_images():
    assert not [p.name for p in IMG.iterdir() if "erd" in p.name.lower()]
    assert not re.search(r'src="img/[^"]*erd', html(), re.I)


def test_images_are_light():
    heavy = [(p.name, p.stat().st_size) for p in IMG.iterdir() if p.stat().st_size > 400_000]
    assert not heavy, heavy


def test_every_img_has_alt_and_size():
    for i in imgs():
        # 링크 앞 로고는 글자와 aria-label이 이름을 말하므로 꾸밈 그림(alt="")으로 둔다
        if i.get("class") not in ("logo", "icon"):
            assert i.get("alt", "").strip(), i.get("src")
        assert i.get("width") and i.get("height"), i.get("src")


def test_every_referenced_image_exists():
    for src in re.findall(r'src="(img/[^"]+)"', html()):
        assert (ROOT / "public" / src).exists(), src


def _size_in_html(name):
    m = re.search(rf'src="img/{re.escape(name)}"[^>]*width="(\d+)" height="(\d+)"', html())
    assert m, name
    return int(m.group(1)), int(m.group(2))


def test_bookgrow_home_has_no_browser_bar():
    # 멘토 12/14 13:06 브라우저 북마크 바가 보여 비율이 어색하다
    from PIL import Image, ImageStat
    im = Image.open(IMG / "bookgrow-home.jpg").convert("L")
    w, h = im.size
    assert h < 532
    assert ImageStat.Stat(im.crop((0, 0, w, 12))).mean[0] >= 248
    assert _size_in_html("bookgrow-home.jpg") == (w, h)


def test_pyeobom_request_has_no_dim_strip():
    # 로그인 창 뒤로 어두워진 화면이 맨 위에 띠로 찍혀 잘린 사진처럼 보였다(12/14 시안 검토)
    from PIL import Image
    im = Image.open(IMG / "pyeobom-request.jpg").convert("L")
    w, h = im.size
    assert min(im.getpixel((x, 0)) for x in range(0, w, 4)) >= 200
    assert _size_in_html("pyeobom-request.jpg") == (w, h)
