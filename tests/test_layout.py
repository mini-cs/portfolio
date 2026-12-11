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
    for sel in [".story h3", ".step h3", ".facts dt", ".name", ".sub"]:
        w = page.eval_on_selector(sel, "el => getComputedStyle(el).fontWeight")
        assert int(w) >= 600, (sel, w)
    body = page.eval_on_selector(".story p", "el => getComputedStyle(el).fontWeight")
    assert int(body) == 400
    assert page.eval_on_selector(".name", "el => getComputedStyle(el).fontSize") == "42px"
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


@pytest.mark.parametrize("width", [768, 1280])
def test_secrets_steps_stack_in_one_column(page, width):
    # 3단계 글이 1, 2단계보다 두 배 넘게 길어 세 칸으로 나누면 두 칸 절반이 비었다(최종 리뷰 2026-12-11)
    page.set_viewport_size({"width": width, "height": 900})
    page.goto(PAGE.as_uri())
    cols = page.eval_on_selector(".steps", "el => getComputedStyle(el).gridTemplateColumns")
    assert len(cols.split()) == 1, cols
