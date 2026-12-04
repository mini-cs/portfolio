import re

from page import PAGE, anchors, html, imgs, page_text, section_html, section_text

PUBLIC_REPOS = {"mini-cs/pyeobom", "2025-EST-BE-13/OMG"}  # Task 7에서 mini-cs/portfolio 추가
BOOKGROW_SITE_UP = False  # notes/facts.md: AWS 프리 티어 만료로 사이트 작동 안 함


def test_intro_headline():
    assert "운영 서버 반영부터 AI 서비스 평가까지 해 본 신입 백엔드 개발자" in section_text("intro")


def test_intro_business_card():
    card = re.search(r'<div class="card[^"]*">(.*?)</div>\s*<!-- /card -->', section_html("intro"), re.S)
    assert card, "이름 칸이 명함(.card)으로 따로 묶여 있어야 함"
    body = card.group(1)
    assert "임종찬" in body and "백엔드" in body
    assert re.search(r'<a [^>]*href="mailto:blackmindy@naver\.com"[^>]*>Email</a>', body)
    assert re.search(r'<a [^>]*href="https://github\.com/mini-cs"[^>]*>GitHub</a>', body)


def test_pyeobom_facts():
    t = section_text("pyeobom")
    for s in ["30문항", "25문항 중 22문항", "24곳", "pyeobom.help", "Claude"]:
        assert s in t
    # 결정기록 016: 1차 pdfplumber·MarkItDown, 재비교 pdfplumber·pypdf·pdftotext·pypdfium2
    for s in ["MarkItDown", "pypdf", "pdftotext", "pypdfium2", "4개"]:
        assert s in t
    assert "3개" not in t and "세 가지" not in t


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


NOTION = {
    "pyeobom": "https://app.notion.com/p/Q-A-4068ea8ed10081a69794cddee580935c",
    "bookgrow": "https://app.notion.com/p/BookGrow-2f898ed17e8881c0bac0c173b9f7293a",
}
REFLECTIONS = [
    "https://app.notion.com/p/2b18ea8ed100812f8282ef627f1c8beb",  # 이스트소프트 오르미 백엔드 13회차
    "https://app.notion.com/p/7608ea8ed1008332a17d01b1bea4cf78",  # 원티드랩 캠프 2기
]


def test_project_notion_links():
    for sec, url in NOTION.items():
        assert f'href="{url}"' in section_html(sec), sec


def test_reflection_links_in_education():
    edu = section_html("education")
    for url in REFLECTIONS:
        assert f'href="{url}"' in edu
    assert "source=copy_link" not in html()
