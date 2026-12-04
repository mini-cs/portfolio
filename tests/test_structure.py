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
