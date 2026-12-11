"""프로젝트 구역의 새 모양(2026-12-11): 제목, 한 줄 설명, 정보 묶음, 결과 문장 소제목. 문장은 12/11 이력서 사실과 같아야 한다."""
import re

import pytest
from PIL import Image

from page import PAGE, banned_in, facts, flow_steps, section_html, section_text, story_headings

MIGRATED = ["bookgrow"]


@pytest.mark.parametrize("sec", MIGRATED)
def test_project_head_shape(sec):
    h = section_html(sec)
    assert re.search(r'<h2 class="title">[^<]+</h2>\s*<p class="desc">', h)
    assert '<dl class="facts">' in h
    for gone in ['class="chip"', 'class="metric', 'class="dim"', 'class="status"', 'class="lede"', 'class="meta"', 'class="k"']:
        assert gone not in h, (sec, gone)
    assert not banned_in(section_text(sec)), sec
    for alt in re.findall(r'alt="([^"]*)"', h):
        assert not banned_in(alt), alt


BG = "bookgrow"


def test_bookgrow_head():
    f = facts(BG)
    assert f["기간"] == "2026.02~2026.04"
    assert f["역할"] == "팀장, 백엔드 개발과 DB 설계, 팀 5명"
    assert f["기술"] == "Java, Spring Boot, JPA, Spring Security, MySQL, AWS EC2, AWS S3, GitHub Actions"
    assert re.search(r'href="https://github\.com/2025-EST-BE-13/OMG"[^>]*aria-label="BookGrow GitHub 저장소">GitHub</a>', f["링크"])
    assert re.search(r'href="https://app\.notion\.com/p/BookGrow-2f898ed17e8881c0bac0c173b9f7293a"[^>]*>Notion</a>', f["링크"])
    assert re.search(r'<a class="ext" href="https://drive\.google\.com/file/d/1jdhhAwa8tlz5ZpeWbXC9OHKVh-jLbGBO/view"'
                     r' target="_blank" rel="noopener noreferrer"[^>]*>시연 영상</a>', f["링크"])
    t = section_text(BG)
    assert "국립중앙도서관 사서 추천 도서 공공데이터로 만든 어린이와 청소년 독서 관리 서비스입니다." in t
    assert "과정에서 배운 Java와 Spring Boot, JPA를 활용한 5명 팀 프로젝트였습니다" in t
    assert "지금은 AWS 프리 티어 기간이 끝나 서비스 주소가 열리지 않습니다. 동작은 시연 영상으로 볼 수 있습니다." in t


def test_bookgrow_story_order():
    assert story_headings(BG) == [
        "도서명을 직접 입력하던 독서기록에 검색 목록을 붙였습니다",
        "MySQL 테이블 14개를 설계하고 공공데이터를 옮겼습니다",
        "push하면 서버까지 자동으로 배포되게 연결했습니다",
        "팀장으로 일정과 코드 구조를 챙겼습니다",
    ]


def test_bookgrow_search():
    t = section_text(BG)
    for s in ["자동완성 대신 DB에서 비슷한 제목을 목록으로 보여 주자고", "네이버 API로 채워 저장", "3단계 흐름을 설계했고 구현은 팀원과 나눴습니다",
              "로컬 DB에 저장", "ISBN", "제목과 저자", "표지 이미지나 소개 글", "앨런 AI", "3권 추천"]:
        assert s in t, s
    assert "처음 작성했습니다" not in t
    h = section_html(BG)
    for f in ["BookSearchService", "NLService", "NaverService"]:
        assert f"service/{f}.java" in h, f


def test_bookgrow_data_modeling():
    t = section_text(BG)
    for s in ["처음 ERD에서 12개 테이블을 설계", "게시판 테이블 2개를 더해 14개", "엔티티 14개", "공공데이터 JSON을 파싱"]:
        assert s in t, s
    assert "11개" not in t


def test_bookgrow_erd_figure():
    h = section_html(BG)
    fig = re.search(r'<figure>\s*<a href="img/bookgrow-erd\.jpg"[^>]*>\s*<img ([^>]*)>.*?<figcaption>(.*?)</figcaption>', h, re.S)
    assert fig, "ERD 그림 없음"
    attrs = dict(re.findall(r'(\w+)="([^"]*)"', fig.group(1)))
    f = PAGE.parent / "img" / "bookgrow-erd.jpg"
    assert f.stat().st_size < 200 * 1024
    w, hh = Image.open(f).size
    assert abs(int(attrs["width"]) / int(attrs["height"]) - w / hh) < 0.01
    assert "설계 단계 ERD" in fig.group(2) and "게시판 테이블 2개" in fig.group(2)


def test_bookgrow_deploy_diagram():
    assert flow_steps("bookgrow-deploy") == [
        (False, "push"), (True, "GitHub Actions 빌드"), (True, "EC2로 jar 복사"), (False, "서버에서 다시 실행")]
    fig = re.search(r'<figure class="diagram" id="bookgrow-deploy">(.*?)</figure>', section_html(BG), re.S).group(1)
    assert '<ol class="flow row">' in fig
    notes = re.findall(r'<em class="pen-note">(.*?)</em>', fig)
    assert notes == ["빌드 위치를 BookGrow 폴더로 맞춤", "복사 경로를 BookGrow/target으로 맞춤"]
    cap = re.search(r"<figcaption>(.*?)</figcaption>", fig, re.S).group(1)
    assert "파란 테두리" in cap and "deploy.yml" in cap


def test_bookgrow_deploy_story():
    t = section_text(BG)
    for s in ["하위 폴더", "폴더 구조를 출력", "315번", "2026.03.23", "GitHub Secrets"]:
        assert s in t, s
    assert ".github/workflows/deploy.yml" in section_html(BG)


def test_bookgrow_team_lead():
    t = section_text(BG)
    for s in ["WBS", "마이페이지 컨트롤러", "서비스 계층", "병합 커밋을 빼면", "548개 중 168개"]:
        assert s in t, s
