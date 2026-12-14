"""프로젝트 화면 배치: 회색 판과 2열 타일(본인 A안 2026-12-14, notes/2026-12-14-cards-design.md).

가로로 넓은 화면은 한 줄을 다 쓰고, 세로로 긴 휴대폰 화면은 같은 크기 타일 2열에 놓는다.
모든 화면은 같은 옅은 회색 판 위에 둔다(멘토 12/14 14:17 그림 크게, 15:27 한쪽이 비는 비대칭 없애기, 16:01 그림 먼저).
"""
import re

import pytest

from page import PAGE, section_html

sync_api = pytest.importorskip("playwright.sync_api")

MAT = "rgb(241, 241, 240)"


@pytest.fixture(scope="module")
def page():
    with sync_api.sync_playwright() as p:
        browser = p.chromium.launch()
        pg = browser.new_page()
        yield pg
        browser.close()


def box(page, sel):
    return page.eval_on_selector(sel, "e => { const r = e.getBoundingClientRect(); return {l: r.left, r: r.right, t: r.top, b: r.bottom, w: r.width, h: r.height}; }")


def boxes(page, sel):
    return page.eval_on_selector_all(sel, "els => els.map(e => { const r = e.getBoundingClientRect(); return {l: r.left, r: r.right, t: r.top, b: r.bottom, w: r.width, h: r.height}; })")


def open_at(page, width):
    page.set_viewport_size({"width": width, "height": 900})
    page.goto(PAGE.as_uri())


def tile_pics(sec):
    # 타일 칸의 그림 판: 기능 타일은 .feat-pic a, 펴봄 첫 칸은 .shot > a
    return f"#{sec} .feats > .feat .feat-pic > a, #{sec} .feats > .shot > a"


@pytest.mark.parametrize("sec", ["bookgrow", "princessmaker"])
def test_wide_shots_sit_on_full_width_mat(page, sec):
    open_at(page, 1440)
    wrap = box(page, f"#{sec} .wrap")
    mat = box(page, f"#{sec} .shot > a")
    assert abs(mat["w"] - wrap["w"]) <= 1, (mat, wrap)
    assert page.eval_on_selector(f"#{sec} .shot > a", "e => getComputedStyle(e).backgroundColor") == MAT
    img = page.eval_on_selector(f"#{sec} .shot img", "e => [getComputedStyle(e).borderTopWidth, getComputedStyle(e).borderTopLeftRadius, e.getBoundingClientRect().width]")
    assert img[0] == "0px" and img[1] == "4px", img
    assert img[2] >= wrap["w"] - 80, img  # 판 안쪽 여백만큼만 줄어든다
    assert page.eval_on_selector(f"#{sec} .shot > a", "e => getComputedStyle(e).borderTopLeftRadius") == "0px"


def test_search_row_side_by_side_on_wide(page):
    open_at(page, 1440)
    pic = box(page, "#bookgrow .feat.wide .feat-pic > a")
    txt = box(page, "#bookgrow .feat.wide .feat-txt")
    wrap = box(page, "#bookgrow .wrap")
    assert pic["r"] < txt["l"], (pic, txt)
    assert abs(txt["r"] - wrap["r"]) <= 1 and abs(pic["l"] - wrap["l"]) <= 1
    assert page.eval_on_selector("#bookgrow .feat.wide .feat-pic > a", "e => getComputedStyle(e).backgroundColor") == MAT
    # 글은 그림 높이 가운데에 둔다
    assert abs((txt["t"] + txt["b"]) / 2 - (pic["t"] + pic["b"]) / 2) <= 4


def test_search_row_stacks_on_medium(page):
    # 768~899px에서 나란히 두면 글 칸이 쪼그라든다
    open_at(page, 820)
    pic = box(page, "#bookgrow .feat.wide .feat-pic > a")
    txt = box(page, "#bookgrow .feat.wide .feat-txt")
    assert pic["b"] <= txt["t"], (pic, txt)


@pytest.mark.parametrize("width", [1440, 820])
def test_phone_tiles_two_columns(page, width):
    open_at(page, width)
    bg = boxes(page, tile_pics("bookgrow"))
    py = boxes(page, tile_pics("pyeobom"))
    assert len(bg) == 2 and len(py) == 4, (len(bg), len(py))
    assert abs(bg[0]["t"] - bg[1]["t"]) <= 1 and bg[0]["r"] < bg[1]["l"]
    assert len({round(b["t"]) for b in py}) == 2 and len({round(b["l"]) for b in py}) == 2
    widths = [b["w"] for b in bg + py]
    assert max(widths) - min(widths) <= 1, widths
    wrap = box(page, "#pyeobom .wrap")
    assert widths[0] >= (wrap["w"] - 28) / 2 - 3, (widths, wrap)  # 칸이 그리드 한 칸을 다 쓴다(카드 테두리 1px씩 안쪽)
    # 휴대폰 화면은 칸 폭의 54%로 칸 가운데, 위에서 36px
    imgs = boxes(page, "#bookgrow .feats img, #pyeobom .feats img")
    assert len(imgs) == 6
    for pic, img in zip(bg + py, imgs):
        assert abs(img["w"] - pic["w"] * 0.54) <= 1, (pic, img)
        assert abs((img["l"] + img["r"]) / 2 - (pic["l"] + pic["r"]) / 2) <= 1 and abs(img["t"] - pic["t"] - 36) <= 1, (pic, img)
    for b in bg + py:
        assert b["h"] == 400, b
    cols = page.eval_on_selector_all(tile_pics("bookgrow") + ", " + tile_pics("pyeobom"), "els => els.map(e => getComputedStyle(e).backgroundColor)")
    assert set(cols) == {MAT}, cols


def test_pyeobom_hero_is_first_tile():
    h = section_html("pyeobom")
    m = re.search(r'<div class="feats">\s*<figure class="shot">(.*?)</figure>', h, re.S)
    assert m, "펴봄 타일 묶음의 첫 칸이 대표 화면이 아님"
    assert "<figcaption><b>운영 화면</b> " in m.group(1)
    assert h.index('<div class="feats">') < h.index('<div class="story">')


@pytest.mark.parametrize("width", [320, 375])
def test_tiles_single_column_on_phones(page, width):
    # 휴대폰에서 그림 칸이 한 화면을 다 덮어 무슨 기능인지 늦게 알던 문제(12/14 최종 검토)를 그림 칸 높이 제한으로 막는다
    open_at(page, width)
    for sec in ["bookgrow", "pyeobom"]:
        pics = boxes(page, tile_pics(sec))
        assert len({round(b["l"]) for b in pics}) == 1, (sec, pics)
        for b in pics:
            assert b["h"] <= 420 and b["w"] >= width - 60, (sec, b)
        heads = boxes(page, f"#{sec} .feats > .feat .feat-txt h3, #{sec} .feats > .shot figcaption b")
        assert len(heads) == len(pics)
        for p, hd in zip(pics, heads):
            assert 0 <= hd["t"] - p["b"] <= 40, (sec, p, hd)


CARDS = "#bookgrow .feats > *, #pyeobom .feats > *, #bookgrow .feat.wide"


@pytest.mark.parametrize("width", [1440, 820, 375])
def test_picture_and_text_are_one_card(page, width):
    # 본인 12/14 '사진만 나눠진 느낌' → 사진과 설명을 얇은 테두리 하나로 묶는다(B안). 사진 칸은 회색, 설명 칸은 흰색
    open_at(page, width)
    cards = page.eval_on_selector_all(CARDS, """els => els.map(e => {
        const s = getComputedStyle(e), r = e.getBoundingClientRect();
        const te = e.querySelector('.feat-txt, figcaption'), t = te.getBoundingClientRect(), ts = getComputedStyle(te);
        // 글자가 놓이는 안쪽 상자(안쪽 여백을 뺀 자리)
        return {bw: s.borderTopWidth, bc: s.borderTopColor, bg: s.backgroundColor, rad: s.borderTopLeftRadius,
                l: r.left, r: r.right, b: r.bottom,
                tl: t.left + parseFloat(ts.paddingLeft), tr: t.right - parseFloat(ts.paddingRight), tb: t.bottom - parseFloat(ts.paddingBottom)}; })""")
    assert len(cards) == 7
    for c in cards:
        assert (c["bw"], c["bc"], c["bg"], c["rad"]) == ("1px", "rgb(226, 226, 226)", "rgb(255, 255, 255)", "0px"), c
        assert c["tl"] >= c["l"] + 20 or width >= 900, c  # 넓은 화면의 검색 줄은 글이 그림 오른쪽
        assert c["tr"] <= c["r"] - 20 and c["tb"] <= c["b"] - 20, c
    lines = page.eval_on_selector_all("#bookgrow .feats > .feat .feat-pic > a, #pyeobom .feats > .feat .feat-pic > a, #pyeobom .feats > .shot > a",
                                      "els => els.map(e => getComputedStyle(e).borderBottomWidth)")
    assert set(lines) == {"1px"}, lines


def test_cards_in_a_row_are_the_same_height(page):
    open_at(page, 1440)
    for sec in ["bookgrow", "pyeobom"]:
        cs = boxes(page, f"#{sec} .feats > *")
        rows = {}
        for c in cs:
            rows.setdefault(round(c["t"]), []).append(c["h"])
        for hs in rows.values():
            assert max(hs) - min(hs) <= 1, (sec, rows)
