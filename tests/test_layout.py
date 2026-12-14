import pytest

from page import PAGE, ROOT

sync_api = pytest.importorskip("playwright.sync_api")

SCREENS = ROOT / "notes" / "screens"


@pytest.fixture(scope="module")
def page():
    with sync_api.sync_playwright() as p:
        browser = p.chromium.launch()
        pg = browser.new_page()
        yield pg
        browser.close()


def test_small_headings_are_bolder_than_body(page):
    # 훑어볼 때 눈이 멈출 곳: 작은 소제목은 본문(400)보다 굵게
    page.set_viewport_size({"width": 1280, "height": 900})
    page.goto(PAGE.as_uri())
    for sel in [".story h3", ".facts dt", ".name", ".sub"]:
        w = page.eval_on_selector(sel, "el => getComputedStyle(el).fontWeight")
        assert int(w) >= 600, (sel, w)
    body = page.eval_on_selector(".story p", "el => getComputedStyle(el).fontWeight")
    assert int(body) == 400
    assert page.eval_on_selector(".name", "el => getComputedStyle(el).fontSize") == "64px"
    assert page.eval_on_selector(".story p", "el => getComputedStyle(el).fontSize") == "17px"


def test_pretendard_actually_renders(page):
    page.set_viewport_size({"width": 1280, "height": 900})
    page.goto(PAGE.as_uri())
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(300)
    loaded = page.evaluate(
        "[...document.fonts].filter(f => f.family.replace(/[\"']/g, '') === 'Pretendard Variable'"
        " && f.status === 'loaded').length"
    )
    assert loaded >= 1


@pytest.mark.parametrize("width", [320, 375, 768, 1280])
def test_no_horizontal_overflow(page, width):
    page.set_viewport_size({"width": width, "height": 900})
    page.goto(PAGE.as_uri())
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    SCREENS.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(SCREENS / f"{width}.png"), full_page=True)



@pytest.mark.parametrize("width", [320, 375])
def test_top_bar_links_do_not_overlap_on_phones(page, width):
    # 휴대폰에서 링크 줄은 옆으로 밀어 보되, 글자끼리 겹치면 안 된다(2026-12-11 화면 확인에서 발견)
    page.set_viewport_size({"width": width, "height": 800})
    page.goto(PAGE.as_uri())
    links = page.eval_on_selector_all(".bar nav a", "els => els.map(e => { const r = e.getBoundingClientRect(); return [e.innerText, r.left, r.right, e.scrollWidth, e.clientWidth]; })")
    assert len(links) == 5
    for text, _l, _r, scroll_w, client_w in links:
        assert scroll_w <= client_w, (text, scroll_w, client_w)  # 글자가 제 상자 밖으로 넘치지 않는다
    for (_t1, _l1, r1, *_), (_t2, l2, *_rest) in zip(links, links[1:]):
        assert r1 <= l2, (r1, l2)


SECTION_COLORS = {"bookgrow": "rgb(30, 90, 70)", "pyeobom": "rgb(43, 78, 168)", "princessmaker": "rgb(22, 24, 29)", "internship": "rgb(47, 58, 76)"}


def test_section_titles_carry_their_tile_color(page):
    # 타일과 아래 구역을 같은 색 막대로 잇는다(2026-12-11 디자인 13번)
    page.set_viewport_size({"width": 1280, "height": 900})
    page.goto(PAGE.as_uri())
    for sec, color in SECTION_COLORS.items():
        bar = page.eval_on_selector(f"#{sec} .title", "el => { const s = getComputedStyle(el, '::before'); return [s.content, s.backgroundColor, s.height]; }")
        assert bar[0] != "none" and bar[1] == color and bar[2] == "6px", (sec, bar)
    # 모서리는 역할에 따라 나눈다: 큰 판(타일, 프로그램 판)은 각지게, 그림과 상자는 4px, 누르는 버튼만 6px(2026-12-11 AI 티 점검)
    radius = lambda sel: page.eval_on_selector(sel, "el => getComputedStyle(el).borderTopLeftRadius")
    assert radius(".tile") == "0px" and radius(".prog") == "0px"
    assert radius("#bookgrow-deploy .flow li") == "4px" and radius(".shot img") == "4px" and radius(".tile .pic img") == "4px"
    assert radius(".acts .pdf") == "6px"


FLOW_WIDTHS = [320, 375, 600, 667, 740, 768, 800, 860, 900, 1024, 1280]


def test_tile_flow_boxes_fit_their_text(page):
    # 600~767px에서 효성전기 타일의 흐름 상자가 글자보다 좁아져 글자가 넘쳤음(12/11 최종 검토)
    for w in FLOW_WIDTHS:
        page.set_viewport_size({"width": w, "height": 900})
        page.goto(PAGE.as_uri())
        boxes = page.evaluate(
            "() => [...document.querySelectorAll('.mini, .mini span')]"
            ".map(e => [e.textContent.trim() || 'mini', e.scrollWidth, e.clientWidth])"
        )
        assert boxes, w
        for name, sw, cw in boxes:
            assert sw <= cw, (w, name, sw, cw)


def test_bar_name_stays_on_one_line_and_links_fit(page):
    # 600~622px에서 막대 이름이 두 줄로 꺾이고 링크 줄이 제 상자를 넘었음(12/11 최종 검토)
    for w in [320, 375, 600, 610, 622, 667, 740, 768, 1024, 1280]:
        page.set_viewport_size({"width": w, "height": 900})
        page.goto(PAGE.as_uri())
        lines = page.evaluate(
            "() => { const r = document.createRange(); r.selectNodeContents(document.querySelector('.bar .home'));"
            " return new Set([...r.getClientRects()].map(x => Math.round(x.top))).size; }"
        )
        assert lines == 1, (w, lines)
        nav = page.evaluate(
            "() => { const n = document.querySelector('.bar nav'); const s = getComputedStyle(n);"
            " return [s.overflowX, n.scrollWidth, n.clientWidth]; }"
        )
        if nav[0] == "visible":
            assert nav[1] <= nav[2], (w, nav)


def test_vertical_flow_arrow_is_centered(page):
    # 멘토 12/11 41:54 "화살표 왼쪽에 있어요": 세로 흐름의 선과 화살촉을 상자 가운데로
    page.set_viewport_size({"width": 375, "height": 900})
    page.goto(PAGE.as_uri())
    off = page.eval_on_selector("#pyeobom-flow li:nth-child(2)", """li => {
        const r = li.getBoundingClientRect();
        const s = getComputedStyle(li, '::before');
        const a = getComputedStyle(li, '::after');
        const line = parseFloat(s.left) + parseFloat(s.width) / 2;
        const head = parseFloat(a.left) + (parseFloat(a.borderLeftWidth) + parseFloat(a.borderRightWidth)) / 2;
        return [Math.abs(line - r.width / 2), Math.abs(head - r.width / 2)];
    }""")
    assert off[0] <= 2 and off[1] <= 2, off


@pytest.mark.parametrize("width", [1280])
def test_feature_pictures_are_not_much_taller_than_needed(page, width):
    # 최종 검토 2026-12-14: 세로로 긴 휴대폰 캡처가 글 옆에 600~800px로 서 있어 빈 칸이 컸다
    page.set_viewport_size({"width": width, "height": 900})
    page.goto(PAGE.as_uri())
    heights = page.eval_on_selector_all(".feat-pic img", "els => els.map(e => [e.getAttribute('src'), e.getBoundingClientRect().height])")
    assert heights
    for src, h in heights:
        assert h <= 480, (src, h)


@pytest.mark.parametrize("width", [320, 375])
def test_feature_heading_comes_before_picture_on_phones(page, width):
    # 최종 검토 2026-12-14: 휴대폰에서 그림이 한 화면 넘게 먼저 나와 무슨 기능인지 늦게 알았다
    page.set_viewport_size({"width": width, "height": 800})
    page.goto(PAGE.as_uri())
    tops = page.eval_on_selector_all(".feat", "els => els.map(e => [e.querySelector('h3').getBoundingClientRect().top, e.querySelector('img').getBoundingClientRect().top])")
    assert tops
    for h3_top, img_top in tops:
        assert h3_top < img_top, (h3_top, img_top)
