"""휴대폰에서 쓰기 편하게: 그림은 눌러서 원본으로, 누르는 링크는 넉넉하게, 같은 이름 링크는 낭독기에서 구분되게."""
import re
import subprocess

import pytest

from page import PAGE, anchors, html

sync_api = pytest.importorskip("playwright.sync_api")


def test_every_figure_image_opens_full_size():
    figs = [f for f in re.findall(r"<figure[^>]*>(.*?)</figure>", html(), re.S) if "<img" in f]
    assert len(figs) == 5
    for f in figs:
        m = re.search(r'<a href="(img/[^"]+)" target="_blank" rel="noopener noreferrer">\s*<img [^>]*src="([^"]+)"', f)
        assert m, f[:80]
        assert m.group(1) == m.group(2)


def test_pdf_has_no_local_file_links():
    # 그림 링크(상대 주소)가 PDF 안에서 작업 컴퓨터의 file:// 주소로 바뀌면 안 된다
    raw = (PAGE.parent / "portfolio.pdf").read_bytes()
    assert b"file://" not in raw


def test_same_text_links_have_distinct_names_that_keep_the_visible_text():
    groups = {}
    for a in anchors():
        text = a.get("_text", "")
        groups.setdefault(text, []).append(a)
    for text, items in groups.items():
        if not text:
            continue  # 그림 링크: 이름은 그림의 alt(서로 다름)에서 온다
        if len({a["href"] for a in items}) < 2:
            continue
        labels = [a.get("aria-label", "") for a in items]
        assert all(text in lab for lab in labels), (text, labels)  # 보이는 글자가 이름에 들어 있어야 한다
        assert len(set(labels)) == len(labels), (text, labels)


@pytest.mark.parametrize("width", [320, 375])
def test_standalone_links_are_easy_to_tap(width):
    with sync_api.sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": width, "height": 800})
        pg.goto(PAGE.as_uri())
        small = pg.evaluate("""() => [...document.querySelectorAll('.toc a, .links a, .meta a, .facts a')]
            .map(a => [a.innerText.trim(), a.getBoundingClientRect().height])
            .filter(([t, h]) => h < 28)""")
        b.close()
    assert small == []
