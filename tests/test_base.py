import re

from page import anchors, banned_in, html, imgs, page_text, section_html, section_text
from test_typography import contrast

TOKENS = {"paper": "#ffffff", "ink": "#000000", "body": "#333333", "faint": "#666666", "line": "#e2e2e2", "pen": "#1f3fbf"}
NAV = ["임종찬", "BookGrow", "펴봄", "프린세스 메이커", "효성전기", "비밀 값 관리", "교육과 기술"]


def root_block():
    return re.search(r":root \{(.*?)\}", html(), re.S).group(1)


def test_color_tokens():
    root = root_block()
    for name, value in TOKENS.items():
        assert re.search(rf"--{name}:\s*{value}\s*;", root, re.I), name
    for name in ["body", "faint", "pen"]:
        assert contrast(TOKENS[name], TOKENS["paper"]) >= 4.5, name


def test_pen_color_only_in_diagrams_and_focus():
    css = re.search(r"<style>(.*?)</style>", html(), re.S).group(1)
    users = [sel.strip() for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css) if "var(--pen)" in body]
    assert users
    for sel in users:
        assert ".flow" in sel or ":focus-visible" in sel, sel
    assert re.search(r":focus-visible\s*\{[^}]*outline:[^;]*var\(--pen\)", css)


def test_no_alternating_bands_or_link_arrows():
    h = html()
    assert ".band.alt {" not in h and "↗" not in h
    assert 'class="band alt"' not in h


def test_title_and_description():
    h = html()
    assert "<title>임종찬 Java 백엔드 개발자 포트폴리오</title>" in h
    assert ('<meta name="description" content="Java 백엔드 개발자 임종찬의 포트폴리오, '
            'BookGrow와 펴봄, 프린세스 메이커, 효성전기 IT팀 현장실습">') in h
    assert not banned_in(re.search(r"<title>(.*?)</title>", h).group(1))


def test_nav_follows_new_order():
    nav = re.search(r'<nav class="toc"[^>]*>(.*?)</nav>', html(), re.S).group(1)
    assert [re.sub(r"<[^>]+>", "", a).strip() for a in re.findall(r"<a [^>]*>(.*?)</a>", nav)] == NAV


def test_intro_is_name_summary_and_links():
    h = section_html("intro")
    assert '<h1 class="name">임종찬</h1>' in h
    for gone in ['class="card', 'class="dim"', 'class="headline"', 'class="points"']:
        assert gone not in h, gone
    t = section_text("intro")
    assert t.startswith("임종찬 Java와 Spring Boot를 주력으로 하는 백엔드 개발자입니다.")
    for s in ["전자정부프레임워크와 MyBatis, Oracle로 된 사내 시스템에 협력업체 조회 프로그램을 개발해 운영 서버에 반영했습니다",
              "5명 팀의 팀장으로 Spring Boot와 JPA를 써서 BookGrow를 만들고 AWS EC2에 배포했습니다",
              "펴봄을 운영하며 DB 권한 설계와 응답 시간 개선을 다뤘습니다"]:
        assert s in t, s
    assert "수료" not in t and not banned_in(t)
    links = re.search(r'<ul class="links">(.*?)</ul>', h, re.S).group(1)
    assert '<a href="mailto:blackmindy@naver.com">메일</a>' in links
    assert ('<a class="ext" href="https://github.com/mini-cs" target="_blank" rel="noopener noreferrer" '
            'aria-label="임종찬 GitHub 프로필">GitHub</a>') in links
    assert '<a class="pdf" href="portfolio.pdf" download="임종찬_포트폴리오.pdf">PDF 내려받기</a>' in links


def test_whole_page_has_no_banned_marks_or_words():
    assert not banned_in(page_text())
    for i in imgs():
        assert not banned_in(i["alt"]), i["alt"]


def test_old_template_pieces_are_gone():
    h = html()
    for gone in ['class="chip"', 'class="metric', 'class="card', 'class="dim"', 'class="status"', 'class="points',
                 "--band", "--mute", "--gray", "--ink-2", ".chip", ".metric", ".card", ".status"]:
        assert gone not in h, gone


def test_toc_has_no_sticky_target_highlight():
    # :target 강조는 누른 뒤 다른 구역으로 스크롤해도 남아 지금 구역을 틀리게 보여 준다(최종 리뷰 2026-12-11)
    assert ":target)" not in html()
