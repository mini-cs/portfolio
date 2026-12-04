"""프로젝트마다 실제 화면 한 장: 글만 이어지는 페이지에 눈이 멈출 곳을 두되, 출처를 캡션에 밝힌다."""
import re

import pytest
from PIL import Image

from page import PAGE, section_html

PUBLIC = PAGE.parent

SHOTS = {
    # 섹션: (그림 파일, 캡션에 꼭 들어갈 말)
    "pyeobom": ("img/pyeobom-answer.jpg", ["2026.12.04", "4.0 kg", "38쪽"]),
    "bookgrow": ("img/bookgrow-search.jpg", ["개발 중", "국립중앙도서관 API", "네이버 API"]),
    "princessmaker": ("img/princessmaker-console.png", ["2026.12.04", "DB 없이", "예시"]),
}


def shot_figure(sec):
    m = re.search(r'<figure class="shot">(.*?)</figure>', section_html(sec), re.S)
    assert m, f"{sec}에 실제 화면 figure 없음"
    return m.group(1)


@pytest.mark.parametrize("sec", list(SHOTS))
def test_project_shows_one_real_screen(sec):
    path, _ = SHOTS[sec]
    fig = shot_figure(sec)
    img = re.search(r"<img ([^>]*)>", fig).group(1)
    attrs = dict(re.findall(r'(\w+)="([^"]*)"', img))
    assert attrs["src"] == path
    assert len(attrs.get("alt", "")) >= 10
    f = PUBLIC / path
    assert f.exists()
    assert f.stat().st_size < 200 * 1024
    # 자리 크기를 미리 잡아 그림이 늦게 떠도 글이 밀리지 않게: width/height는 실제 비율과 같아야 한다
    w, h = Image.open(f).size
    assert abs(int(attrs["width"]) / int(attrs["height"]) - w / h) < 0.01


@pytest.mark.parametrize("sec", list(SHOTS))
def test_screen_caption_says_where_it_came_from(sec):
    _, words = SHOTS[sec]
    cap = re.search(r"<figcaption>(.*?)</figcaption>", shot_figure(sec), re.S).group(1)
    for w in words:
        assert w in cap, (sec, w)


def test_screen_comes_before_the_story():
    for sec in SHOTS:
        h = section_html(sec)
        assert h.index('<figure class="shot">') < h.index('<div class="story">'), sec


def test_footer_shows_contact_and_update_date_but_no_name():
    # 끝까지 읽은 사람이 바로 연락할 수 있게 주소를 글자 그대로, 이름은 명함·목차에 있으므로 넣지 않는다
    foot = re.search(r"<footer>(.*?)</footer>", PAGE.read_text(encoding="utf-8"), re.S).group(1)
    assert '<a href="mailto:blackmindy@naver.com">blackmindy@naver.com</a>' in foot
    assert re.search(r'<a class="ext" href="https://github\.com/mini-cs"[^>]*>github\.com/mini-cs</a>', foot)
    assert re.search(r"<p>\d{4}\.\d{2}\.\d{2} 업데이트</p>", foot)
    assert "임종찬" not in foot


def test_internship_has_no_screens():
    # 회사 내부 시스템 화면은 싣지 않는다
    assert "<img" not in section_html("internship")
