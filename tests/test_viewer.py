"""그림 크게 보기 창(멘토 12/14 13:14: 그림을 누르면 그림 파일로 넘어가 ESC로 닫히지 않았다).

그림을 누르면 페이지 위 창으로 전체 그림이 뜨고 ESC, 바깥 누르기, 닫기 버튼으로 닫힌다.
닫으면 누른 그림 링크로 포커스가 돌아온다. 스크립트가 안 돌면 지금처럼 그림 파일로 간다.
"""
import pytest

from page import PAGE

sync_api = pytest.importorskip("playwright.sync_api")

FIRST = "#bookgrow .shot > a"
TILE = "#pyeobom .feats .feat:nth-of-type(1) .feat-pic > a"


@pytest.fixture(scope="module")
def browser():
    with sync_api.sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture
def page(browser):
    pg = browser.new_page(viewport={"width": 1440, "height": 900})
    pg.goto(PAGE.as_uri())
    yield pg
    pg.close()


def is_open(page):
    return page.evaluate("() => !!document.querySelector('dialog.viewer[open]')")


def test_picture_opens_in_viewer_and_escape_closes(page):
    url = page.url
    href = page.get_attribute(TILE, "href")
    page.click(TILE)
    assert is_open(page)
    assert page.url == url
    assert page.eval_on_selector("dialog.viewer img", "e => e.getAttribute('src')") == href
    alt = page.get_attribute(TILE + " img", "alt")
    assert page.get_attribute("dialog.viewer img", "alt") == alt
    page.keyboard.press("Escape")
    assert not is_open(page)
    assert page.evaluate("() => document.activeElement.getAttribute('href')") == href


def test_viewer_closes_on_backdrop_and_button(page):
    page.click(FIRST)
    assert is_open(page)
    page.mouse.click(5, 5)  # 창 바깥(어두운 바탕)
    assert not is_open(page)
    page.click(FIRST)
    assert is_open(page)
    page.click("dialog.viewer button")
    assert not is_open(page)


def test_close_button_is_reachable_by_keyboard(page):
    page.focus(TILE)
    page.keyboard.press("Enter")
    assert is_open(page)
    assert page.evaluate("() => document.activeElement.textContent.trim()") == "닫기"
    page.keyboard.press("Enter")
    assert not is_open(page)


def test_links_still_point_to_images_without_script(browser):
    pg = browser.new_page(viewport={"width": 1440, "height": 900}, java_script_enabled=False)
    pg.goto(PAGE.as_uri())
    href = pg.get_attribute(TILE, "href")
    pg.click(TILE)
    pg.wait_for_load_state()
    assert pg.url.endswith(href)
    pg.close()
