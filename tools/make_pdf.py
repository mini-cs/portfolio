"""public/index.html을 인쇄용 CSS로 렌더링해 public/portfolio.pdf를 만든다.

페이지를 고친 뒤에는 이 스크립트를 다시 돌려야 한다(tests/test_pdf.py가 날짜로 확인).
실행: python tools/make_pdf.py
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

PUBLIC = Path(__file__).resolve().parents[1] / "public"


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.emulate_media(media="print")
        page.goto((PUBLIC / "index.html").as_uri())
        page.evaluate("document.fonts.ready")
        page.wait_for_timeout(500)
        page.pdf(
            path=str(PUBLIC / "portfolio.pdf"),
            prefer_css_page_size=True,
            print_background=True,
            scale=0.85,
        )
        browser.close()


if __name__ == "__main__":
    main()
