import re

from page import anchors, html, section_ids

SECTION_IDS = ["intro", "pyeobom", "bookgrow", "princessmaker", "secrets", "internship", "education"]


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
    assert "<script" not in h and "@import" not in h
    assert not re.search(r'<link[^>]+href="https?://', h)
    assert not re.search(r'src="https?://', h)


def test_korean_line_breaking():
    assert "word-break: keep-all" in html()


def test_two_tone_headings_keep_a_space_between_parts():
    # 두 톤 제목은 줄을 나눠 보여도, 글자로 읽힐 때(검색 미리보기·낭독기)는 낱말이 붙으면 안 된다
    assert "</span><span" not in html()
