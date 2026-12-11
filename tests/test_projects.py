"""프로젝트 구역의 새 모양(2026-12-11): 제목, 한 줄 설명, 정보 묶음, 결과 문장 소제목. 문장은 12/11 이력서 사실과 같아야 한다."""
import re

import pytest
from PIL import Image

from page import PAGE, banned_in, facts, flow_steps, section_html, section_text, story_headings

MIGRATED = ["bookgrow", "pyeobom", "princessmaker", "internship"]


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
    for s in ["하위 폴더", "폴더 구조를 출력", "프로젝트가 끝날 때까지 이 자동 배포로 서버에 반영했습니다", "2026.03.23", "GitHub Secrets"]:
        assert s in t, s
    assert ".github/workflows/deploy.yml" in section_html(BG)


def test_bookgrow_has_no_deploy_count():
    # 배포 횟수는 일한 양으로 읽혀 서류에서 뺌(2026-12-11 본인 결정). 숫자는 면접 대비로만 씀
    assert "315" not in section_text(BG)


def test_bookgrow_team_lead():
    t = section_text(BG)
    for s in ["WBS", "마이페이지 컨트롤러", "서비스 계층"]:
        assert s in t, s


def test_bookgrow_has_no_commit_count():
    # 커밋 수는 일한 양으로 읽혀 서류에서 뺌(2026-12-11 본인 승인). 숫자는 면접 대비로만 씀
    t = section_text(BG)
    for s in ["548", "168", "병합 커밋"]:
        assert s not in t, s


PY = "pyeobom"
DECISION = "https://github.com/mini-cs/pyeobom/blob/main/docs/%EA%B2%B0%EC%A0%95%EA%B8%B0%EB%A1%9D/"
DECISION_FILES = {
    "004": "004-%EA%B8%B0%EC%88%A0-%EA%B5%AC%EC%A1%B0.md",
    "005": "005-%EA%B2%80%EC%83%89-%EB%8D%B0%EC%9D%B4%ED%84%B0.md",
    "016": "016-%EC%B6%94%EC%B6%9C-%EB%8F%84%EA%B5%AC-%EC%84%A0%ED%83%9D.md",
    "018": "018-%EB%B0%B0%ED%8F%AC-%EC%A7%80%EC%97%AD.md",
    "043": "043-2%EC%B0%A8-%EA%B5%AC%EC%A1%B0%EC%99%80-DB-%EC%97%B0%EA%B2%B0-%EA%B7%9C%EC%B9%99.md",
}


def test_pyeobom_head():
    f = facts(PY)
    assert f["기간"] == "2026.10.27~2026.12.01, 2차 개발까지 마치고 운영 중"
    assert f["역할"] == "개인 프로젝트, 기획과 개발, 평가"
    assert f["기술"] == "Python, FastAPI, OpenAI API, Neon Postgres, pgvector, Supabase, Vercel"
    t = section_text(PY)
    assert "가전 공식 설명서에서 근거를 찾아 답하고, 근거가 된 쪽수와 원문을 함께 보여 주는 서비스입니다." in t


def test_pyeobom_story_order():
    assert story_headings(PY) == [
        "질문 하나가 답이 되기까지",
        "기술마다 고른 이유와 포기한 점을 결정기록에 남겼습니다",
        "응답 시간을 약 7.8초에서 2.7초로 줄였습니다",
        "2차에서는 사용자가 원하는 모델을 요청하는 기능을 더했습니다",
        "사람이 판정한 25문항 중 22문항을 맞혔습니다",
        "설계와 판정은 제가 맡고 구현은 AI 코딩 도구와 함께 했습니다",
    ]


def test_pyeobom_flow_diagram():
    assert flow_steps("pyeobom-flow") == [(False, "입력 검사"), (False, "질문 바꾸기"), (False, "임베딩"),
                                          (False, "검색"), (False, "답변"), (True, "근거 검증")]
    fig = re.search(r'<figure class="diagram" id="pyeobom-flow">(.*?)</figure>', section_html(PY), re.S).group(1)
    assert '<ol class="flow">' in fig
    assert re.findall(r'<em class="pen-note">(.*?)</em>', fig) == ["지어낸 답을 막는 단계"]
    cap = re.search(r"<figcaption>(.*?)</figcaption>", fig, re.S).group(1)
    assert "파란 테두리" in cap and "LangChain 없이" in cap


def test_pyeobom_why_each_technology():
    h = section_html(PY)
    for num in ["004", "005", "043"]:
        assert f'href="{DECISION}{DECISION_FILES[num]}"' in h, num
    t = section_text(PY)
    for s in ["FastAPI와 Vercel", "RAG에 필요한 설명서 전처리와 평가를 Python으로 하기 때문에", "API 키는 서버 환경 변수에만",
              "Neon Postgres와 pgvector", "고른 모델의 설명서에서만", "영구 저장", "약 0.8초", "Supabase Auth", "RLS", "DB가 둘"]:
        assert s in t, s


def test_pyeobom_response_time():
    t = section_text(PY)
    for s in ["단계별 시간을 먼저 쟀습니다", "DB 연결에만 약 4초", "싱가포르 지역", "약 45ms", "약 7.8초에서 2.7초"]:
        assert s in t, s
    assert f'href="{DECISION}{DECISION_FILES["018"]}"' in section_html(PY)


def test_pyeobom_phase2():
    t = section_text(PY)
    for s in ["메일 코드와 구글 계정", "RLS로 행 단위 보안", "유니크 제약", "DB 트리거", "Resend", "요청 #44", "FX21", "4개",
              "403 권한 오류", "연결 테스트로 먼저 재현", "읽기 하나만"]:
        assert s in t, s


def test_pyeobom_evaluation():
    t = section_text(PY)
    for s in ["30문항 평가에서 답이 있는 25문항 중 22문항", "함정 5문항", "2026년 11월", "소수점", "pypdfium2", "4개"]:
        assert s in t, s
    assert "24곳" not in t
    assert f'href="{DECISION}{DECISION_FILES["016"]}"' in section_html(PY)


def test_pyeobom_ai_role():
    t = section_text(PY)
    assert "설계 결정과 운영 DB 변경 SQL 실행, 결과 판정은 제가 맡았고" in t
    assert "Claude Code" in t and "작업 가이드라인" in t and "AI 실수 기록" in t


def test_princessmaker():
    f = facts("princessmaker")
    assert f["기간"] == "2026.01"
    assert f["역할"] == "팀장, 총괄과 화면 코드와 DB 접근 코드 개발, DB 설계와 기획, 팀 4명"
    assert f["기술"] == "Java, Oracle, JDBC, MVC 구조"
    t = section_text("princessmaker")
    assert "지금은 교육 과정용 DB가 종료되어 회원가입과 로그인, 저장이 동작하지 않습니다. 동작은 시연 영상으로 볼 수 있습니다." in t
    assert story_headings("princessmaker") == [
        "게임 진행 상황을 DB에 저장하고 다시 불러오게 했습니다",
        "회원가입부터 엔딩까지 DB와 이어지는 게임을 완성해 발표했습니다",
    ]
    for s in ["DAO 파일 5개", "제가 작성하고 고쳤습니다", "MVC", "테이블 4개", "동작했습니다"]:
        assert s in t, s
    # 커밋 수는 일한 양으로 읽혀 BookGrow와 같이 뺌(2026-12-11 본인 승인)
    for s in ["145", "98개", "병합 커밋"]:
        assert s not in t, s
    assert "178" not in t and "115" not in t and "동작합니다." not in t
    h = section_html("princessmaker")
    assert 'href="https://github.com/mini-cs/EST_Miniproject_PrincessMaker_w_Java/tree/main/princessMaker/src/DAO"' in h


def test_internship_matches_the_records():
    assert section_html("internship").count('<h2 class="title">효성전기 IT팀 장기현장실습</h2>') == 1
    f = facts("internship")
    assert f["기간"] == "2023.09~2023.12" and f["역할"] == "IT팀 실습생"
    assert f["기술"] == "전자정부프레임워크, MyBatis, Oracle, 다우오피스 Works 앱 제작 기능"
    assert flow_steps("hyosung-release") == [(False, "로컬"), (False, "테스트 서버"), (False, "운영 서버")]
    fig = re.search(r'<figure class="diagram" id="hyosung-release">(.*?)</figure>', section_html("internship"), re.S).group(1)
    for step in ["조회 화면과 SQL을 개발하고 확인", "테스트 서버에서 다시 확인", "구매팀이 쓰는 시스템에 반영"]:
        assert step in fig, step
    assert "올려" not in fig  # 기록상 직접 올렸다고 쓰지 않는다
    assert section_html("internship").count('<div class="prog">') == 2
    assert story_headings("internship") == [
        "협력업체 조회 프로그램을 개발해 운영 서버에 반영했습니다",
        "전산기기 관리 앱을 만들어 기기 400대 이상을 등록했습니다",
    ]
    t = section_text("internship")
    for s in ["구매팀이 협력업체 정보를 찾아볼 때 쓰는 사내 조회 프로그램", "전자정부프레임워크와 MyBatis, Oracle",
              "구매팀원이 직접 보고 준 피드백", "글자 크기와 간격, 박스 크기, 보여 주는 순서",
              "조회 SQL을 MyBatis 매퍼에 직접 작성", "e-Pro", "UPDATE 쿼리",
              "SQL 누락", "다우오피스 Works의 앱 제작 기능", "400대 이상", "IP와 시리얼 번호", "고객센터", "미니탭"]:
        assert s in t, s
    for s in ["HR", "등록·조회", "등록과 조회", "삭제", "계속 쓰였", "단독", "IT 지원", "오류 원인을 코드로", "직접 운영 서버에 올", "업무 전체가 멈", "현업", "한 번 더 개선"]:
        assert s not in t, s
