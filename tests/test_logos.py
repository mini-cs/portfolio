"""GitHub, Notion 링크 앞 공식 로고 (2026-12-14, 사용자 B안)와 메일, 시연 영상 링크 앞 아이콘 (사용자 요청 같은 날).

- 로고 파일은 각 회사가 배포한 것을 그대로 쓴다. GitHub는 brand.github.com의 GitHub_Logos.zip에 든
  GitHub_Invertocat_Black.svg, Notion은 Notion Brand Guidelines의 Logos 페이지 Mono Black Block 그림
  (1081px)에서 로고 둘레의 흰 여백만 잘라 64px 정사각형으로 줄인 것
- 두 회사 모두 모양 바꾸기를 금지하므로 화면에서 가로세로 비율이 원본과 같아야 한다
- 글자는 남기고 로고는 글자 앞에 붙인다. 맨 아래 연락처 줄의 github.com/mini-cs는 주소라 글자로 둔다
- Notion 상표 가이드라인은 Notion 상표임을 밝히라고 하므로 맨 아래에 상표 표기를 한 줄 둔다
- 메일과 시연 영상은 회사 로고가 아니라 직접 그린 일반 아이콘(봉투, 재생 버튼)을 쓴다. 두 로고처럼 검은 면 모양
"""
import hashlib
import re

import pytest

from page import PAGE, ROOT, html

sync_api = pytest.importorskip("playwright.sync_api")

IMG = ROOT / "public" / "img"
GH = '<img class="logo" src="img/github-mark.svg" alt="" width="98" height="96">'
NT = '<img class="logo" src="img/notion-logo.png" alt="" width="64" height="64">'
VI = '<img class="icon" src="img/icon-video.svg" alt="" width="24" height="24">'
MA = '<img class="icon" src="img/icon-mail.svg" alt="" width="24" height="24">'
MARKS = '<p class="wrap marks">GitHub 로고와 Notion 로고는 각 회사의 상표입니다.</p>'


def links() -> list[tuple[str, str]]:
    return re.findall(r'<a ([^>]*)>(.*?)</a>', html(), re.S)


def test_logo_files_are_the_official_files():
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    assert sha(IMG / "github-mark.svg") == "693d7abe6f899646cc2e96856723b45e95f71885a54910b2749f6decdf7e1ee1"
    assert sha(IMG / "notion-logo.png") == "e6ff2a6d6d098f65f09984d047be3129e9433ee26dd378f1d895677c700ffe83"


def test_every_github_link_starts_with_the_github_logo():
    gh = [(a, body) for a, body in links() if re.sub(r"<[^>]+>", "", body) == "GitHub"]
    assert len(gh) == 4
    for a, body in gh:
        assert 'href="https://github.com/' in a and body == GH + "GitHub", (a, body)


def test_every_notion_link_starts_with_the_notion_logo():
    nt = [(a, body) for a, body in links() if 'href="https://app.notion.com/' in a]
    assert len(nt) == 4
    for a, body in nt:
        text = re.sub(r"<[^>]+>", "", body)
        assert text in ("Notion", "데일리 리플렉션") and body == NT + text, (a, body)


def test_every_demo_video_link_starts_with_the_play_icon():
    vi = [(a, body) for a, body in links() if re.sub(r"<[^>]+>", "", body) == "시연 영상"]
    assert len(vi) == 3
    for a, body in vi:
        assert body == VI + "시연 영상", (a, body)


def test_intro_mail_link_starts_with_the_mail_icon():
    assert '<a href="mailto:blackmindy@naver.com">' + MA + '메일</a>' in html()


def test_icon_files_are_plain_svgs():
    for name in ("icon-video.svg", "icon-mail.svg"):
        s = (IMG / name).read_text(encoding="utf-8")
        assert s.startswith("<svg") and 'viewBox="0 0 24 24"' in s, name
        assert not re.search(r"<(script|image|a)\b|href=", s), name


def test_logos_only_where_named():
    assert html().count('class="logo"') == 8
    assert html().count('class="icon"') == 4
    assert '<a href="mailto:blackmindy@naver.com">blackmindy@naver.com</a>' in html()
    assert '<a class="ext" href="https://github.com/mini-cs">github.com/mini-cs</a>' in html()


def test_footer_names_the_trademarks():
    foot = re.search(r"<footer>(.*?)</footer>", html(), re.S).group(1)
    assert foot.endswith(MARKS), foot


@pytest.mark.parametrize("width", [1280, 390])
def test_logos_keep_their_shape_and_sit_at_text_size(width):
    with sync_api.sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": width, "height": 900})
        pg.goto(PAGE.as_uri())
        pg.wait_for_load_state("load")
        got = pg.eval_on_selector_all(".logo, .icon", """els => els.map(e => {
            const r = e.getBoundingClientRect(), a = e.closest('a');
            return [e.getAttribute('src'), e.naturalWidth, e.naturalHeight, r.width, r.height,
                    parseFloat(getComputedStyle(a).fontSize), a.getBoundingClientRect().width > r.width + 20];
        })""")
        b.close()
    check_logos(got, 12)


def test_logos_sit_at_text_size_in_the_pdf():
    # PDF는 웹 스타일 대신 print/print.css로 짠다(make_pdf.compose). 첫 화면 링크 줄(.acts)은 PDF에서 숨긴다
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import make_pdf
    with sync_api.sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        pg.emulate_media(media="print")
        pg.goto(PAGE.as_uri())
        make_pdf.compose(pg)
        got = pg.eval_on_selector_all(".logo, .icon", """els => els.filter(e => e.getClientRects().length).map(e => {
            const r = e.getBoundingClientRect(), a = e.closest('a');
            return [e.getAttribute('src'), e.naturalWidth, e.naturalHeight, r.width, r.height,
                    parseFloat(getComputedStyle(a).fontSize), a.getBoundingClientRect().width > r.width + 20];
        })""")
        b.close()
    check_logos(got, 10)


def check_logos(got, n):
    assert len(got) == n
    for src, nw, nh, w, h, fs, has_text in got:
        assert nw and nh, src
        assert abs((w / h) - (nw / nh)) < 0.01, (src, w, h)
        assert 0.95 * fs <= h <= 1.15 * fs, (src, h, fs)
        assert has_text, src
