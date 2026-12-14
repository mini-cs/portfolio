import re

from page import anchors, html, section_ids

SECTION_IDS = ["intro", "bookgrow", "pyeobom", "princessmaker", "internship", "education"]


def test_sections_in_order():
    assert section_ids() == SECTION_IDS


def test_lang_and_viewport():
    assert '<html lang="ko">' in html()
    assert 'name="viewport"' in html()


def test_nav_anchors_resolve():
    internal = [a["href"][1:] for a in anchors() if a.get("href", "").startswith("#")]
    assert set(SECTION_IDS) <= set(internal)
    assert set(internal) <= set(section_ids())


def test_no_external_resources():
    h = html()
    # 그림 크게 보기 창(멘토 12/14 13:14)의 짧은 인라인 스크립트만 둔다. 바깥 스크립트 파일은 쓰지 않는다
    assert not re.search(r"<script[^>]*\bsrc=", h) and "@import" not in h
    assert not re.search(r'<link[^>]+href="https?://', h)
    assert not re.search(r'src="https?://', h)


def test_korean_line_breaking():
    assert "word-break: keep-all" in html()



def test_smooth_scroll_respects_reduced_motion():
    # 목차를 눌렀을 때의 부드러운 이동은, 움직임 줄이기를 켠 사람에게는 끈다
    h = html()
    assert "scroll-behavior: smooth" in h
    assert re.search(r"@media \(prefers-reduced-motion: reduce\) \{\s*html \{ scroll-behavior: auto; \}", h)


def test_no_wheel_scroll_takeover():
    # 마우스 휠 속도·방향을 바꾸는 스크립트(스크롤 하이재킹)는 넣지 않는다.
    # 스크립트는 그림 크게 보기 창 하나뿐이고 휠과 스크롤을 다루지 않는다(2026-12-14 A안)
    scripts = re.findall(r"<script>(.*?)</script>", html(), re.S)
    assert len(scripts) == 1 and "dialog.viewer" in scripts[0]
    assert "wheel" not in scripts[0] and "scroll" not in scripts[0].lower()
