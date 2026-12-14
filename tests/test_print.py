"""지원서 첨부용 PDF: 웹 화면을 찍지 않고 A4 전용 문서로 짠다(2026-12-09 설계).

- 문장은 웹 페이지 것만 쓴다(차례 같은 PDF 전용 글은 data-print-only로 표시)
- 가장 작은 글씨도 9pt(12px) 이상
- 프로젝트마다 새 쪽에서 시작하고, 차례의 쪽 번호가 실제 쪽과 맞는다
"""
import re
import subprocess
import sys

import pytest

from page import PAGE, ROOT

sys.path.insert(0, str(ROOT / "tools"))
import make_pdf  # noqa: E402

sync_api = pytest.importorskip("playwright.sync_api")

PDF = PAGE.parent / "portfolio.pdf"


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


@pytest.fixture(scope="module")
def browser():
    with sync_api.sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture(scope="module")
def printed(browser):
    pg = browser.new_page()
    pg.emulate_media(media="print")
    pg.goto(PAGE.as_uri())
    make_pdf.compose(pg)
    yield pg
    pg.close()


@pytest.fixture(scope="module")
def pages():
    return [norm(t) for t in make_pdf.page_texts(PDF)]


def test_print_stylesheet_lives_outside_public():
    assert (ROOT / "print" / "print.css").is_file()
    assert not list((ROOT / "public").glob("print*"))


def test_print_document_adds_no_sentences(browser, printed):
    web = browser.new_page()
    web.goto(PAGE.as_uri())
    # 공백은 빼고 비교한다(줄 바꿈 대신 가로로 늘어놓아도 글자 순서는 같아야 한다)
    web_text = re.sub(r"\s+", "", web.evaluate("document.body.innerText"))
    web.close()
    lines = printed.evaluate("""() => {
        const c = document.body.cloneNode(true);
        c.querySelectorAll('[data-print-only]').forEach(e => e.remove());
        document.body.after(c); const t = c.innerText; c.remove(); return t.split('\\n');
    }""")
    extra = [norm(l) for l in lines if norm(l) and re.sub(r"\s+", "", l) not in web_text]
    assert not extra, extra[:5]


def test_print_only_text_is_marked(printed):
    # 표지의 차례처럼 PDF에만 있는 글은 표시해 둔다(위 테스트에서 빼려고)
    assert printed.locator("[data-print-only]").count() >= 1
    assert "차례" in printed.locator("[data-print-only]").first.inner_text()


def test_print_text_is_at_least_9pt(printed):
    small = printed.evaluate("""() => {
        const out = [];
        for (const el of document.body.querySelectorAll('*')) {
            const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
            if (!own || !el.getClientRects().length) continue;
            const px = parseFloat(getComputedStyle(el).fontSize);
            if (px < 12) out.push([el.tagName, el.className, px, el.textContent.trim().slice(0, 20)]);
        }
        return out;
    }""")
    assert not small, small[:5]


def test_body_text_is_10_5pt(printed):
    px = printed.eval_on_selector(".story p", "el => parseFloat(getComputedStyle(el).fontSize)")
    assert px == 14, px


def test_pdf_has_reasonable_length(pages):
    assert 2 <= len(pages) <= 20, len(pages)


def test_every_page_has_name_and_page_number(pages):
    total = len(pages)
    for i, t in enumerate(pages, 1):
        assert f"임종찬 {i} / {total}" in t, (i, t[-60:])


def first_page_with(pages, title):
    return next(i for i, t in enumerate(pages) if i > 0 and title in t)


def test_projects_start_on_their_own_page(pages):
    for sec_id, _name, title, new_page in make_pdf.TOC:
        if not new_page:
            continue
        hits = [i for i, t in enumerate(pages) if i > 0 and t.startswith(title)]
        assert hits, (sec_id, title)


def test_table_of_contents_page_numbers_are_right(pages):
    # 차례는 줄 모양을 살려 읽는다. 기본 pdftotext는 번호가 모두 한 자리일 때 번호 열과 이름 열을 따로 묶어 읽는다(2026-12-14 8쪽 PDF에서 발견)
    cover = subprocess.run(["pdftotext", "-layout", "-f", "1", "-l", "1", str(PDF), "-"],
                           capture_output=True, text=True, check=True).stdout
    for sec_id, name, title, _new in make_pdf.TOC:
        actual = first_page_with(pages, title) + 1
        m = re.search(rf"^\s*(\d+)\s+{re.escape(name)}\s*$", cover, re.M)
        assert m, (name, cover[:300])
        assert int(m.group(1)) == actual, (name, m.group(1), actual)


def test_cover_shows_addresses_as_text(pages):
    cover = pages[0]
    for s in ["blackmindy@naver.com", "github.com/mini-cs", "portfolio.mini-cs.workers.dev"]:
        assert s in cover, s


def test_print_toc_has_no_subtitles(printed):
    # 차례는 쪽 번호와 이름만: 한 줄 설명을 잘라 붙이지 않는다
    assert printed.locator(".print-toc li").count() == len(make_pdf.TOC)
    assert printed.locator(".print-toc .sb").count() == 0


def test_print_hides_top_links(printed):
    # 맨 위로 링크는 웹에서만 쓴다(2026-12-14)
    assert printed.locator(".totop").count() >= 1
    shown = printed.eval_on_selector_all(".totop", "els => els.map(e => getComputedStyle(e).display !== 'none')")
    assert not any(shown), shown


def test_toc_has_no_secrets_section():
    assert "secrets" not in [t[0] for t in make_pdf.TOC]


def test_feature_rows_keep_picture_and_text_together(printed):
    rows = printed.eval_on_selector_all(".feat", "els => els.map(e => getComputedStyle(e).breakInside)")
    assert rows and all(r == "avoid" for r in rows), rows


def test_print_hides_viewer(printed):
    # 그림 크게 보기 창은 웹 전용
    shown = printed.evaluate("() => { const d = document.querySelector('dialog.viewer'); d.showModal(); const s = getComputedStyle(d).display; d.close(); return s; }")
    assert shown == "none", shown


def test_print_tiles_two_columns_with_whole_pictures(printed):
    # A안 타일을 종이에도 2열로 두되, 웹처럼 아래를 자르지 않고 그림 전체를 보인다(PDF에서는 눌러 볼 수 없다)
    for sec, n in [("bookgrow", 2), ("pyeobom", 4)]:
        cells = printed.eval_on_selector_all(f"#{sec} .feats > *", "els => els.map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top)]; })")
        assert len(cells) == n and len({l for l, _ in cells}) == 2, (sec, cells)
        pics = printed.eval_on_selector_all(f"#{sec} .feats img", """els => els.map(e => {
            const i = e.getBoundingClientRect(), a = e.closest('a').getBoundingClientRect();
            return [i.top >= a.top - 1, i.bottom <= a.bottom + 1, i.width, i.height]; })""")
        for inside_top, inside_bottom, w, h in pics:
            assert inside_top and inside_bottom and 0 < w <= 160 and h > 0, (sec, pics)


def test_print_feature_cards_are_bordered(printed):
    # 웹 B안처럼 종이에서도 사진과 설명을 테두리 하나로 묶는다
    ws = printed.eval_on_selector_all("#bookgrow .feats > *, #pyeobom .feats > *, #bookgrow .feat.wide", "els => els.map(e => getComputedStyle(e).borderTopWidth)")
    assert len(ws) == 7 and set(ws) == {"1px"}, ws
