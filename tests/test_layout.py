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


@pytest.mark.parametrize("width", [375, 768, 1280])
def test_no_horizontal_overflow(page, width):
    page.set_viewport_size({"width": width, "height": 900})
    page.goto(PAGE.as_uri())
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    SCREENS.mkdir(parents=True, exist_ok=True)
    page.screenshot(path=str(SCREENS / f"{width}.png"), full_page=True)
