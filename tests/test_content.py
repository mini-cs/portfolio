import re

from page import PAGE, anchors, html, imgs, page_text, section_html, section_text

PUBLIC_REPOS = {"mini-cs/pyeobom", "2025-EST-BE-13/OMG"}  # Task 7에서 mini-cs/portfolio 추가
BOOKGROW_SITE_UP = False  # notes/facts.md: AWS 프리 티어 만료로 사이트 작동 안 함


def test_intro_headline():
    assert "현업 요청 프로그램을 운영 서버까지 반영해 본" in section_text("intro")


def test_intro_business_card():
    card = re.search(r'<div class="card[^"]*">(.*?)</div>\s*<!-- /card -->', section_html("intro"), re.S)
    assert card, "이름 칸이 명함(.card)으로 따로 묶여 있어야 함"
    body = card.group(1)
    assert "임종찬" in body and "백엔드" in body
    assert 'href="mailto:blackmindy@naver.com"' in body
    assert 'href="https://github.com/mini-cs"' in body


def test_pyeobom_facts():
    t = section_text("pyeobom")
    for s in ["30문항", "25문항 중 22문항", "24곳", "pyeobom.help", "Claude"]:
        assert s in t


def test_bookgrow_facts():
    t = section_text("bookgrow")
    for s in ["14개", "ERD 12개", "국립중앙도서관", "네이버", "2026.02", "2026.04", "팀장"]:
        assert s in t


def test_princessmaker_facts():
    t = section_text("princessmaker")
    for s in ["178", "115", "DAO", "MVC", "팀장", "2026.01"]:
        assert s in t
    assert "EST_Miniproject" not in html()


def test_project_heads_have_two_metrics():
    for sec in ["pyeobom", "bookgrow", "princessmaker"]:
        assert section_html(sec).count('class="metric"') == 2, sec


def test_github_links_are_public():
    repos = {m.group(1) for a in anchors()
             if (m := re.match(r"https://github\.com/([^/]+/[^/#?]+)", a.get("href", "")))}
    assert repos and repos <= PUBLIC_REPOS


def test_bookgrow_service_status():
    assert ("서버 종료" in section_text("bookgrow")) == (not BOOKGROW_SITE_UP)


def test_external_links_open_new_tab():
    external = [a for a in anchors() if a.get("href", "").startswith("http")]
    assert external
    for a in external:
        assert a.get("target") == "_blank" and "noopener" in a.get("rel", ""), a.get("href")


def test_no_stale_table_count():
    assert "11개" not in page_text()


def test_images_exist_with_alt():
    found = imgs()
    assert found
    for i in found:
        assert i.get("alt")
        assert (PAGE.parent / i["src"]).is_file(), i["src"]
