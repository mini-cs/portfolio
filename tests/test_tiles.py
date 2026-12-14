"""첫 화면 아래 프로젝트 타일 네 장(2026-12-11 사용자 결정, 8번 컬러 타일형): 누르면 아래 구역으로 간다."""
import re

from PIL import Image

from page import PAGE, banned_in, html

TILES = [
    # (구역 id, 색 클래스, 이름, 한 줄, 기간, 그림)
    ("bookgrow", "t-bookgrow", "BookGrow", "Spring Boot 독서 관리 서비스, 5명 팀 팀장", "2026.02~2026.04", "img/bookgrow-search.jpg"),
    ("pyeobom", "t-pyeobom", "펴봄", "설명서 Q&amp;A 서비스, 개인 운영", "2026.10~2026.12, 운영 중", "img/pyeobom-answer-1214.jpg"),
    ("princessmaker", "t-princess", "프린세스 메이커", "Java와 Oracle 콘솔 게임, 4명 팀 팀장", "2026.01", "img/princessmaker-console.png"),
    ("internship", "t-hyosung", "효성전기 IT팀", "협력사 조회 프로그램 개발, 운영 서버 반영", "2023.09~2023.12", None),
]
COLORS = {"t-bookgrow": "#1e5a46", "t-pyeobom": "#2b4ea8", "t-princess": "#16181d", "t-hyosung": "#e9ecf1"}


def tiles_block():
    m = re.search(r'</section>\s*<nav class="tiles" aria-label="프로젝트 바로가기">(.*?)</nav>\s*<section id="bookgrow"', html(), re.S)
    assert m, "첫 화면과 BookGrow 구역 사이에 타일 묶음 없음"
    return m.group(1)


def test_four_tiles_link_to_their_sections_in_order():
    tiles = re.findall(r'<a class="tile ([\w-]+)" href="#(\w+)">(.*?)</a>', tiles_block(), re.S)
    assert [(sec, cls) for cls, sec, _ in tiles] == [(t[0], t[1]) for t in TILES]
    for (cls, sec, body), (_, _, name, one, when, img) in zip(tiles, TILES):
        assert f'<b>{name}</b>' in body, name
        assert f'<span>{one}</span>' in body, one
        assert f'<span class="when">{when}</span>' in body, when
        if img:
            tag = re.search(rf'<img src="{re.escape(img)}" ([^>]*)>', body)
            assert tag, img
            attrs = dict(re.findall(r'(\w+)="([^"]*)"', tag.group(1)))
            assert len(attrs.get("alt", "")) >= 6 and not banned_in(attrs["alt"])
            w, h = Image.open(PAGE.parent / img).size
            assert abs(int(attrs["width"]) / int(attrs["height"]) - w / h) < 0.01
        else:
            assert "<img" not in body
            mini = re.findall(r'<span(?: class="on")?>(.*?)</span>', re.search(r'<span class="mini">(.*?)</span></span>', body, re.S).group(1) + "</span>")
            assert mini[:3] == ["로컬", "테스트 서버", "운영 서버"], mini
            assert '<span class="on">운영 서버</span>' in body
            assert '<span class="stack">전자정부프레임워크, MyBatis, Oracle</span>' in body


def test_tile_colors():
    css = re.search(r"<style>(.*?)</style>", html(), re.S).group(1)
    for cls, color in COLORS.items():
        assert re.search(rf"\.{cls} \{{[^}}]*background: {color};", css), cls


def test_tile_text_has_no_banned_marks():
    text = re.sub(r"<[^>]+>", " ", tiles_block()).replace("&amp;", "&")
    assert not banned_in(text)
