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
