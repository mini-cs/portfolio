"""지원서 첨부용 PDF(public/portfolio.pdf)를 만든다.

웹 화면을 그대로 찍지 않고, public/index.html의 글을 print/print.css(A4 전용 스타일)로 다시 짜서 찍는다.
- 표지에 차례와 연락처를 넣는다(PDF에만 있는 글은 data-print-only로 표시)
- 차례의 쪽 번호는 한 번 찍어 각 구역이 시작하는 쪽을 찾은 뒤, 두 번째로 찍을 때 채운다
- 쪽 아래에 이름과 쪽 번호를 넣는다

페이지를 고친 뒤에는 이 스크립트를 다시 돌려야 한다(tests/test_pdf.py가 날짜로 확인).
실행: python tools/make_pdf.py
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
CSS = ROOT / "print" / "print.css"
OUT = PUBLIC / "portfolio.pdf"
SITE = "https://portfolio.mini-cs.workers.dev"

# (구역 id, 차례에 쓸 이름, 구역 제목 첫 줄, 구역 맨 위 칩, 새 쪽에서 시작하는지) — 칩과 제목은 웹 페이지 글 그대로
# 프로젝트와 실무 경험은 새 쪽에서 시작하고, 비밀 값 관리와 교육과 기술은 앞 구역에 이어 붙인다
TOC = [
    ("pyeobom", "펴봄", "펴봄.", "개인 프로젝트 · 2026.10~", True),
    ("bookgrow", "BookGrow", "BookGrow.", "팀 프로젝트 · 2026.02~2026.04", True),
    ("princessmaker", "프린세스 메이커", "프린세스 메이커.", "팀 프로젝트 · 2026.01", True),
    ("secrets", "비밀 값 관리", "비밀 값 관리.", "세 프로젝트를 이어 본 기록", False),
    ("internship", "효성전기 IT팀", "효성전기 IT팀.", "실무 경험 · 2023.09~2023.12", True),
    ("education", "교육과 기술", "교육과 기술.", "교육과 기술", False),
]

FOOTER = (
    '<div style="width:100%;padding:0 18mm;box-sizing:border-box;text-align:right;'
    "font-family:'Noto Sans CJK KR',sans-serif;font-size:9pt;color:#66625d;\">"
    '임종찬 <span class="pageNumber"></span> / <span class="totalPages"></span></div>'
)

_COMPOSE_JS = """async ({css, toc, pages, markers, site}) => {
    document.querySelectorAll('style').forEach(s => s.remove());
    const link = document.createElement('link');
    link.rel = 'stylesheet'; link.href = css;
    const loaded = new Promise(r => { link.onload = r; link.onerror = r; });
    document.head.append(link);
    // 상대 주소 링크(그림 원본, PDF 받기)는 PDF 안에서 이 컴퓨터의 file:// 주소가 되므로 뺀다
    document.querySelectorAll('a[href]').forEach(a => {
        if (!/^(https?:|mailto:|#)/.test(a.getAttribute('href'))) a.removeAttribute('href');
    });
    const cover = document.querySelector('#intro .wrap');
    const nav = document.createElement('nav');
    nav.className = 'print-toc'; nav.setAttribute('data-print-only', '');
    const h = document.createElement('h2'); h.textContent = '차례'; nav.append(h);
    const ol = document.createElement('ol');
    for (const [id, name] of toc) {
        const li = document.createElement('li');
        const no = document.createElement('span'); no.className = 'no';
        no.textContent = pages && pages[id] ? String(pages[id]) : '00';
        const nm = document.createElement('a'); nm.className = 'nm'; nm.href = '#' + id; nm.textContent = name;
        const sb = document.createElement('span'); sb.className = 'sb';
        sb.textContent = document.querySelector('#' + id + ' .title span:last-child').textContent;
        li.append(no, nm, sb); ol.append(li);
    }
    nav.append(ol); cover.append(nav);
    const contact = document.createElement('p');
    contact.className = 'print-contact'; contact.setAttribute('data-print-only', '');
    for (const [href, text] of [['mailto:blackmindy@naver.com', 'blackmindy@naver.com'],
                                ['https://github.com/mini-cs', 'github.com/mini-cs'],
                                [site, site.replace('https://', '')]]) {
        const a = document.createElement('a'); a.href = href; a.textContent = text; contact.append(a);
    }
    cover.append(contact);
    if (markers) for (const [id] of toc) {
        const m = document.createElement('span');
        m.className = 'marker'; m.setAttribute('data-print-only', ''); m.textContent = '@@' + id + '@@';
        document.getElementById(id).prepend(m);
    }
    await loaded;
}"""


def compose(page: Page, pages: dict[str, int] | None = None, markers: bool = False) -> None:
    """index.html이 열린 page를 A4 인쇄 문서로 바꾼다."""
    page.evaluate(_COMPOSE_JS, {"css": CSS.as_uri(), "toc": [[t[0], t[1]] for t in TOC],
                                "pages": pages, "markers": markers, "site": SITE})
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(300)


def _render(browser, path: Path, pages: dict[str, int] | None, markers: bool) -> None:
    page = browser.new_page()
    page.emulate_media(media="print")
    page.goto((PUBLIC / "index.html").as_uri())
    page.evaluate("document.fonts.ready")
    compose(page, pages, markers)
    page.pdf(path=str(path), prefer_css_page_size=True, print_background=True,
             display_header_footer=True, header_template="<span></span>", footer_template=FOOTER)
    page.close()


def page_texts(pdf: Path) -> list[str]:
    """쪽마다 글자를 뽑는다(pdftotext는 쪽 사이를 \\f로 나눈다)."""
    out = subprocess.run(["pdftotext", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    return out.split("\f")[:-1]


def section_pages(pdf: Path) -> dict[str, int]:
    """1차 PDF에서 각 구역 표시(@@id@@)가 처음 나오는 쪽(1부터)을 찾는다."""
    texts = page_texts(pdf)
    found = {}
    for sec_id, *_ in TOC:
        found[sec_id] = next(i for i, t in enumerate(texts, 1) if f"@@{sec_id}@@" in t)
    return found


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch()
        with tempfile.TemporaryDirectory() as d:
            first = Path(d) / "pass1.pdf"
            _render(browser, first, None, markers=True)
            pages = section_pages(first)
        _render(browser, OUT, pages, markers=False)
        browser.close()
    print("쪽 번호:", pages)


if __name__ == "__main__":
    main()
