import re

from page import anchors, banned_in, html, imgs, page_text, section_html, section_text
from test_typography import contrast

TOKENS = {"paper": "#ffffff", "ink": "#000000", "body": "#333333", "faint": "#666666", "line": "#e2e2e2", "pen": "#1f3fbf"}
NAV = ["BookGrow", "펴봄", "프린세스 메이커", "효성전기", "교육과 기술"]


def root_block():
    return re.search(r":root \{(.*?)\}", html(), re.S).group(1)


def test_color_tokens():
    root = root_block()
    for name, value in TOKENS.items():
        assert re.search(rf"--{name}:\s*{value}\s*;", root, re.I), name
    for name in ["body", "faint", "pen"]:
        assert contrast(TOKENS[name], TOKENS["paper"]) >= 4.5, name


def test_pen_color_only_in_button_diagrams_and_focus():
    css = re.search(r"<style>(.*?)</style>", html(), re.S).group(1)
    users = [sel.strip() for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css) if "var(--pen)" in body]
    assert users
    for sel in users:
        assert ".flow" in sel or ":focus-visible" in sel or ".pdf" in sel, sel
    assert re.search(r":focus-visible\s*\{[^}]*outline:[^;]*var\(--pen\)", css)


def test_no_alternating_bands_or_link_arrows():
    h = html()
    assert ".band.alt {" not in h and "↗" not in h
    assert 'class="band alt"' not in h


def test_title_and_description():
    h = html()
    assert "<title>임종찬 개발자 포트폴리오</title>" in h
    assert ('<meta name="description" content="개발자 임종찬의 포트폴리오, '
            'BookGrow와 펴봄, 프린세스 메이커, 효성전기 IT팀 현장실습">') in h
    assert not banned_in(re.search(r"<title>(.*?)</title>", h).group(1))


def test_top_bar_has_name_and_section_links():
    h = html()
    assert 'class="toc"' not in h
    bar = re.search(r'<header class="bar">(.*?)</header>', h, re.S)
    assert bar, "맨 위 막대 없음"
    assert '<a class="home" href="#intro">임종찬</a>' in bar.group(1)
    nav = re.search(r'<nav aria-label="목차">(.*?)</nav>', bar.group(1), re.S).group(1)
    assert [re.sub(r"<[^>]+>", "", a).strip() for a in re.findall(r"<a [^>]*>(.*?)</a>", nav)] == NAV


INTRO = ("효성전기 IT팀 현장실습에서 사내 조회 프로그램을 운영 서버에 반영했고, BookGrow에서는 5명 팀의 팀장으로 "
         "DB 설계와 자동 배포를 맡았습니다. 지금은 가전 설명서 Q&A 서비스 펴봄을 직접 운영하고 있습니다.")


def test_intro_is_name_role_two_sentences_and_actions():
    h = section_html("intro")
    assert '<h1 class="name">임종찬</h1>' in h and '<p class="role">사내 시스템, 웹 서비스, AI 서비스를 만들어 본 개발자</p>' in h
    for gone in ['class="card', 'class="dim"', 'class="headline"', 'class="points"', 'class="links"']:
        assert gone not in h, gone
    t = section_text("intro")
    assert t.startswith("임종찬 사내 시스템, 웹 서비스, AI 서비스를 만들어 본 개발자 " + INTRO), t[:120]
    assert "Java 백엔드" not in html()  # 지원 방향(ERP, 백엔드, AI)을 아직 정하지 않아 직무를 하나로 못박지 않는다(사용자 2026-12-11)
    assert not banned_in(t)
    acts = re.search(r'<div class="acts">(.*?)</div>', h, re.S).group(1)
    assert '<a class="pdf" href="portfolio.pdf" download="임종찬_포트폴리오.pdf">PDF 내려받기</a>' in acts
    assert ('<a class="ext" href="https://github.com/mini-cs" '
            'aria-label="임종찬 GitHub 프로필"><img class="logo" src="img/github-mark.svg" alt="" width="98" height="96">GitHub</a>') in acts
    assert '<a href="mailto:blackmindy@naver.com"><img class="icon" src="img/icon-mail.svg" alt="" width="24" height="24">메일</a>' in acts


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
