"""프로젝트 구역(2026-12-14 서비스 소개서 모양): 제목, 한 줄 설명, 정보 묶음, 대표 화면, 화면과 한두 문장으로 된 기능 줄.
문장은 12/14 사람인 이력서 사실과 같아야 한다(notes/2026-12-14-service-intro-design.md)."""
import re

import pytest

from page import banned_in, facts, flow_steps, section_html, section_text, story_headings

PROJECTS = ["bookgrow", "pyeobom", "princessmaker", "internship"]


def feats(sec):
    """기능 줄마다 (그림 영역 html, 소제목 글)."""
    return [(fig, re.sub(r"<[^>]+>", "", h3).strip()) for fig, h3 in re.findall(
        r'<div class="feat[^"]*">\s*<figure class="feat-pic">(.*?)</figure>\s*<div class="feat-txt">\s*<h3>(.*?)</h3>',
        section_html(sec), re.S)]


def hero(sec):
    m = re.search(r'<figure class="shot">(.*?)</figure>', section_html(sec), re.S)
    assert m, f"{sec}에 대표 화면 없음"
    return m.group(1)


@pytest.mark.parametrize("sec", PROJECTS)
def test_project_head_shape(sec):
    h = section_html(sec)
    assert re.search(r'<h2 class="title">[^<]+</h2>\s*<p class="desc">', h)
    assert '<dl class="facts">' in h
    for gone in ['class="chip"', 'class="metric', 'class="dim"', 'class="status"', 'class="lede"', 'class="meta"', 'class="k"', 'class="why"']:
        assert gone not in h, (sec, gone)
    assert not banned_in(section_text(sec)), sec
    for alt in re.findall(r'alt="([^"]*)"', h):
        assert not banned_in(alt), alt


@pytest.mark.parametrize("sec", PROJECTS)
def test_no_code_file_or_decision_record_links(sec):
    # 멘토 12/11 41:11 코드와 아키텍처 내용은 안 본다. 저장소 링크는 정보 줄에만 둔다
    h = section_html(sec)
    assert "/blob/" not in h and "/tree/" not in h, sec
    assert "결정기록" not in section_text(sec)


@pytest.mark.parametrize("sec", ["bookgrow", "princessmaker"])
def test_no_outage_note(sec):
    # 멘토 12/11 39:16 "이런 거 쓰지 마요"(AWS 프리 티어 안내 줄)
    assert 'class="note"' not in section_html(sec)
    t = section_text(sec)
    assert "프리 티어" not in t and "종료되어" not in t


BG = "bookgrow"


def test_bookgrow_head():
    f = facts(BG)
    assert f["기간"] == "2026.02~2026.04"
    assert f["역할"] == "팀장, 백엔드 개발과 DB 설계, 팀 5명"
    assert f["기술"] == "Java, Spring Boot, JPA, Spring Security, MySQL, AWS EC2, AWS S3, GitHub Actions"
    assert re.search(r'href="https://github\.com/2025-EST-BE-13/OMG"[^>]*aria-label="BookGrow GitHub 저장소"><img class="logo" src="img/github-mark\.svg"[^>]*>GitHub</a>', f["링크"])
    assert re.search(r'href="https://app\.notion\.com/p/BookGrow-2f898ed17e8881c0bac0c173b9f7293a"[^>]*><img class="logo" src="img/notion-logo\.png"[^>]*>Notion</a>', f["링크"])
    assert re.search(r'href="https://drive\.google\.com/file/d/1jdhhAwa8tlz5ZpeWbXC9OHKVh-jLbGBO/view"[^>]*><img class="icon" src="img/icon-video\.svg"[^>]*>시연 영상</a>', f["링크"])
    t = section_text(BG)
    assert "국립중앙도서관 사서 추천 도서 공공데이터로 만든 어린이와 청소년 독서 관리 서비스입니다." in t


def test_bookgrow_hero_and_features():
    assert 'src="img/bookgrow-home.jpg"' in hero(BG)
    fs = feats(BG)
    assert len(fs) >= 3
    srcs = [re.search(r'src="([^"]+)"', fig).group(1) for fig, _ in fs]
    assert srcs[:3] == ["img/bookgrow-search.jpg", "img/bookgrow-ai-recommend.jpg", "img/bookgrow-ai-summary.jpg"]
    for fig, h3 in fs:
        assert fig.count("<img") == 1 and h3, h3


def test_bookgrow_matches_resume():
    t = section_text(BG)
    for s in ["키워드만", "3단계 검색", "국립중앙도서관 API", "네이버 API", "ISBN", "개인화 도서 추천", "최대 10권", "JSON",
              "앨런 AI", "줄거리", "GitHub Actions", "EC2", "GitHub Secrets", "폴더 구조를 출력", "WBS", "마이페이지 컨트롤러", "서비스 계층"]:
        assert s in t, s
    # 멘토 12/11 28:04 세 권, 28:46 테이블 14개, 32:31 구현 분담, 12/11 본인 결정 배포 횟수와 커밋 수
    for s in ["14개", "3권", "세 권", "팀원과 나눴", "315", "548", "168", "ERD"]:
        assert s not in t, s


def test_bookgrow_deploy_diagram():
    assert flow_steps("bookgrow-deploy") == [
        (False, "push"), (True, "GitHub Actions 빌드"), (True, "EC2로 jar 복사"), (False, "서버에서 다시 실행")]
    fig = re.search(r'<figure class="diagram" id="bookgrow-deploy">(.*?)</figure>', section_html(BG), re.S).group(1)
    assert '<ol class="flow row">' in fig
    assert re.findall(r'<em class="pen-note">(.*?)</em>', fig) == ["빌드 위치를 BookGrow 폴더로 맞춤", "복사 경로를 BookGrow/target으로 맞춤"]
    assert "파란 테두리" in re.search(r"<figcaption>(.*?)</figcaption>", fig, re.S).group(1)


PY = "pyeobom"


def test_pyeobom_head():
    f = facts(PY)
    assert f["기간"] == "2026.10.27~2026.12.01, 2차 개발까지 마치고 운영 중"
    assert f["역할"] == "개인 프로젝트, 기획과 개발, 평가"
    assert f["기술"] == "Python, FastAPI, OpenAI API, Neon Postgres, pgvector, Supabase, Vercel"
    assert "가전 공식 설명서에서 근거를 찾아 답하고, 근거가 된 쪽수와 원문을 함께 보여 주는 서비스입니다." in section_text(PY)


def test_pyeobom_hero_and_features():
    h = hero(PY)
    assert 'src="img/pyeobom-answer-1214.jpg"' in h
    cap = re.search(r"<figcaption>(.*?)</figcaption>", h, re.S).group(1)
    for w in ["2026.12.14", "4 kg", "22쪽"]:
        assert w in cap, w
    fs = feats(PY)
    assert len(fs) >= 3
    srcs = [re.search(r'src="([^"]+)"', fig).group(1) for fig, _ in fs]
    assert srcs[:3] == ["img/pyeobom-models.jpg", "img/pyeobom-notfound.jpg", "img/pyeobom-request.jpg"]


def test_pyeobom_matches_resume():
    t = section_text(PY)
    for s in ["제조사 약관", "800자", "100자", "text-embedding-3-small", "pgvector", "코사인 거리", "gpt-6-luna", "20분의 1",
              "찾지 못했다", "DB 연결에만 약 4초", "약 7.8초에서 2.7초", "Supabase", "RLS", "DB 트리거", "24시간",
              "실패하는 테스트를 먼저 커밋", "PR", "미리보기 배포", "승인한 것만", "push 직전 훅", "되돌리기 어려운"]:
        assert s in t, s
    # 작은 평가 숫자와 요청 번호는 꼬리 질문을 부르므로 빼고(멘토 12/10 40:35, 45:25) 이력서와 맞춤
    for s in ["22문항", "25문항", "88%", "#44"]:
        assert s not in t, s


def test_pyeobom_flow_diagram():
    assert flow_steps("pyeobom-flow") == [(False, "입력 검사"), (False, "질문 바꾸기"), (False, "임베딩"),
                                          (False, "검색"), (False, "답변"), (True, "근거 검증")]
    fig = re.search(r'<figure class="diagram" id="pyeobom-flow">(.*?)</figure>', section_html(PY), re.S).group(1)
    assert '<ol class="flow">' in fig
    assert re.findall(r'<em class="pen-note">(.*?)</em>', fig) == ["지어낸 답을 막는 단계"]


PM = "princessmaker"


def test_princessmaker():
    f = facts(PM)
    assert f["기간"] == "2026.01"
    assert f["역할"] == "팀장, 총괄과 화면 코드와 DB 접근 코드 개발, DB 설계와 기획, 팀 4명"
    assert f["기술"] == "Java, Oracle, JDBC, MVC 구조"
    assert story_headings(PM) == [
        "게임 진행 상황을 DB에 저장하고 다시 불러오게 했습니다",
        "회원가입부터 엔딩까지 DB와 이어지는 게임을 완성해 발표했습니다",
    ]
    t = section_text(PM)
    for s in ["MVC", "DAO", "제가 작성하고 고쳤습니다", "동작했습니다"]:
        assert s in t, s
    for s in ["테이블 4개", "DAO 파일 5개", "145", "98개", "병합 커밋", "ERD"]:
        assert s not in t, s
    assert "<figure>" not in section_html(PM)  # ERD 그림 자리 없음


IN = "internship"


def test_internship_matches_resume():
    assert section_html(IN).count('<h2 class="title">효성전기 IT팀 장기현장실습</h2>') == 1
    f = facts(IN)
    assert f["기간"] == "2023.09~2023.12" and f["역할"] == "IT팀 실습생"
    assert f["기술"] == "전자정부프레임워크, MyBatis, Oracle"
    assert flow_steps("hyosung-release") == [(False, "로컬"), (False, "테스트 서버"), (False, "운영 서버")]
    assert section_html(IN).count('<div class="prog">') == 2
    assert story_headings(IN) == [
        "협력사 정보를 통합 조회하는 프로그램을 운영 서버에 반영했습니다",
        "흩어진 IT 자산 관리를 앱 하나로 모았습니다",
    ]
    t = section_text(IN)
    for s in ["구매팀", "스칼라 서브쿼리", "하나의 쿼리로 통합 조회", "MyBatis 매퍼", "누락되는 결함", "e-Pro", "UPDATE 쿼리",
              "400대 이상", "직접 만들었습니다", "접근 통제", "IP와 시리얼 번호", "미니탭"]:
        assert s in t, s
    # 멘토 12/11 07:46 구매팀원 피드백과 가독성 줄, 15:34 Works 표기, 12/10 고객센터 줄
    for s in ["Works", "다우오피스", "고객센터", "구매팀원이 직접 보고", "글자 크기", "HR", "업무 전체가 멈", "직접 운영 서버에 올", "현업"]:
        assert s not in t, s


def test_bookgrow_secrets_sentence_keeps_its_date():
    # 최종 검토 2026-12-14: 키는 2026.02.19~03.18에 커밋됐다가 2026.03.23에 분리됨(notes/facts.md). 날짜가 없으면 처음부터 분리한 것처럼 읽힘
    t = section_text(BG)
    assert "2026.03.23부터" in t and "GitHub Secrets" in t
