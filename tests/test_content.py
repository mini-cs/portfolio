import re

from page import PAGE, anchors, html, imgs, page_text, section_html, section_text

PUBLIC_REPOS = {"mini-cs/pyeobom", "2025-EST-BE-13/OMG", "mini-cs/EST_Miniproject_PrincessMaker_w_Java"}
BOOKGROW_SITE_UP = False  # notes/facts.md: AWS 프리 티어 만료로 사이트 작동 안 함


def test_pyeobom_facts():
    t = section_text("pyeobom")
    for s in ["30문항", "25문항 중 22문항", "24곳", "pyeobom.help", "Claude"]:
        assert s in t
    # 결정기록 016: 1차 pdfplumber·MarkItDown, 재비교 pdfplumber·pypdf·pdftotext·pypdfium2
    for s in ["MarkItDown", "pypdf", "pdftotext", "pypdfium2", "4개"]:
        assert s in t
    assert "3개" not in t and "세 가지" not in t
    assert "pdftotext와 pypdfium2" in t      # 둘 다 소수점을 지켰다(결정기록 016 부록)
    assert "2026.11 측정" in t and "kg" in t
    assert "Claude Code" in t and "검증" in t  # 누가 코드를 썼는지 밝힌다(펴봄 노션 역할 분담)


def test_princessmaker_facts():
    t = section_text("princessmaker")
    # 커밋 수는 GitHub 기여 그래프처럼 병합 커밋을 뺀 값으로 쓴다(전체 178/115는 병합 포함)
    for s in ["145", "98", "병합 커밋 제외", "DAO", "MVC", "팀장", "2026.01"]:
        assert s in t
    assert "178" not in t and "115" not in t
    assert "대화 중에" not in t
    sec = section_html("princessmaker")
    assert 'href="https://github.com/mini-cs/EST_Miniproject_PrincessMaker_w_Java"' in sec
    assert 'href="https://github.com/mini-cs/EST_Miniproject_PrincessMaker_w_Java/tree/main/princessMaker/src/DAO"' in sec
    assert "비공개" not in t


def test_project_heads_have_two_metrics():
    for sec in ["pyeobom", "princessmaker"]:
        assert section_html(sec).count('class="metric"') == 2, sec


def test_github_links_are_public():
    repos = {m.group(1) for a in anchors()
             if (m := re.match(r"https://github\.com/([^/]+/[^/#?]+)", a.get("href", "")))}
    assert repos and repos <= PUBLIC_REPOS


def test_external_links_open_new_tab():
    external = [a for a in anchors() if a.get("href", "").startswith("http")]
    assert external
    for a in external:
        assert a.get("target") == "_blank" and "noopener" in a.get("rel", ""), a.get("href")


def test_no_stale_table_count():
    assert "11개" not in page_text()


def test_images_exist_with_alt():
    found = imgs()
    assert found
    for i in found:
        assert i.get("alt")
        assert (PAGE.parent / i["src"]).is_file(), i["src"]


NOTION = {
    "pyeobom": "https://app.notion.com/p/Q-A-4068ea8ed10081a69794cddee580935c",
    "bookgrow": "https://app.notion.com/p/BookGrow-2f898ed17e8881c0bac0c173b9f7293a",
}
REFLECTIONS = [
    "https://app.notion.com/p/2b18ea8ed100812f8282ef627f1c8beb",  # 이스트소프트 오르미 백엔드 13회차
    "https://app.notion.com/p/7608ea8ed1008332a17d01b1bea4cf78",  # 원티드랩 캠프 2기
]


def test_project_notion_links():
    for sec, url in NOTION.items():
        assert re.search(rf'href="{re.escape(url)}"[^>]*>Notion</a>', section_html(sec)), sec
    assert "Notion 정리" not in html()


def test_reflection_links_in_education():
    edu = section_html("education")
    for url in REFLECTIONS:
        assert f'href="{url}"' in edu
    assert "source=copy_link" not in html()


SKILL_GROUPS = {
    # 묶음: [(기술, 숙련도(사람인 표기), 쓴 곳)]
    "언어": [("Java", "초급", "프린세스 메이커, BookGrow"), ("Python", "입문", "펴봄")],
    "프레임워크": [("Spring Boot", "초급", "BookGrow"), ("MyBatis", "초급", "현장실습 (사내 프로그램 개발)")],
    "DB": [("Oracle", "초급", "프린세스 메이커, 현장실습"), ("MySQL", "초급", "BookGrow"),
           ("PostgreSQL", "기초", "펴봄 (검색용 DB 구축)")],
    "인프라": [("AWS", "기초", "BookGrow (배포용 서버)")],
}


def test_skills_are_grouped_with_where_they_were_used():
    h = section_html("education")
    block = re.search(r'<dl class="skills">(.*?)</dl>', h, re.S)
    assert block, "기술 묶음(dl.skills) 없음"
    groups = re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", block.group(1), re.S)
    assert [g for g, _ in groups] == list(SKILL_GROUPS)
    for (name, items_html), expected in zip(groups, SKILL_GROUPS.values()):
        items = re.findall(
            r'<li><b>(.*?)</b> <span class="lv">(.*?)</span> <span class="used">(.*?)</span></li>', items_html)
        assert items == expected, name
    assert 'class="why"' not in h


def test_princessmaker_says_it_does_not_run_now():
    # 교육 과정용 DB가 종료되어 지금은 로그인부터 막힌다: BookGrow처럼 상태를 밝히고 결과는 과거형으로
    h = section_html("princessmaker")
    assert '<p class="status">현재 실행 불가 · 교육 과정용 DB가 종료되어 회원가입·로그인·저장이 동작하지 않습니다.' in h
    assert "동작했습니다" in h and "동작합니다." not in h


def test_princessmaker_links_its_demo_video_because_it_cannot_run():
    h = section_html("princessmaker")
    assert re.search(
        r'<a class="ext" href="https://drive\.google\.com/file/d/1lNuPwulXkdzGljxSCBKSNlnScTQvGTa2/view"'
        r' target="_blank" rel="noopener noreferrer"[^>]*>시연 영상</a>', h)
    assert "동작은 시연 영상으로 볼 수 있습니다" in h


def test_pyeobom_links_its_v2_demo_video():
    # 2차(요청·로그인·메일 알림) 흐름은 화면 하나로 보이지 않아 시연 영상(Google Vids, 링크 공유)으로 보여 준다
    h = section_html("pyeobom")
    assert re.search(
        r'<a class="ext" href="https://docs\.google\.com/videos/d/1K51ltGYCj1-XOealQtzqDZE2C57DyaD3t9toan2CH6o/view"'
        r' target="_blank" rel="noopener noreferrer" aria-label="펴봄 시연 영상">시연 영상</a>', h)
    links = re.search(r"<dt>링크</dt><dd>(.*?)</dd>", h).group(1)
    assert links.index("pyeobom.help") < links.index("시연 영상")


FLOW_STEPS = ["입력 검사", "질문 바꾸기", "임베딩", "검색", "답변", "근거 검증"]


def test_pyeobom_shows_how_a_question_becomes_an_answer():
    # 리뷰어의 첫 질문 "어떻게 돌아가요?"에 답하는 그림: README·코드에 있는 순서 그대로, 근거 검증만 강조
    h = section_html("pyeobom")
    flow = re.search(r'<ol class="flow">(.*?)</ol>', h, re.S)
    assert flow, "구조 그림 없음"
    steps = re.findall(r"<li(?: class=\"(\w+)\")?><b>(.*?)</b>", flow.group(1))
    assert [s for _, s in steps] == FLOW_STEPS
    assert [s for cls, s in steps if cls == "key"] == ["근거 검증"]
    assert h.index('<ol class="flow">') < h.index('<span class="k">문제</span>')
    assert "LangChain 없이" in h


def test_pyeobom_mentions_phase2_backend_features():
    t = section_text("pyeobom")
    for s in ["2차", "로그인", "RLS", "Resend", "FX21", "4개"]:
        assert s in t, s


DECISION_LINKS = {
    "004": "004-%EA%B8%B0%EC%88%A0-%EA%B5%AC%EC%A1%B0.md",
    "005": "005-%EA%B2%80%EC%83%89-%EB%8D%B0%EC%9D%B4%ED%84%B0.md",
    "043": "043-2%EC%B0%A8-%EA%B5%AC%EC%A1%B0%EC%99%80-DB-%EC%97%B0%EA%B2%B0-%EA%B7%9C%EC%B9%99.md",
}


def test_pyeobom_explains_why_each_technology():
    # 멘토 공통 수정 사항(2026-12-09): 기술을 나열만 하지 말고 고른 이유를 쓴다. 이유는 결정기록 004·005·043에 있는 것만
    h = section_html("pyeobom")
    assert h.index('<ol class="flow">') < h.index('<span class="k">기술 선택</span>') < h.index('<span class="k">문제</span>')
    why = re.search(r'<span class="k">기술 선택</span>(.*?)<h3>', h, re.S).group(1)
    for num, path in DECISION_LINKS.items():
        assert f'href="https://github.com/mini-cs/pyeobom/blob/main/docs/%EA%B2%B0%EC%A0%95%EA%B8%B0%EB%A1%9D/{path}"' in why, num
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", why))
    for s in ["FastAPI + Vercel", "API 키는 서버 환경 변수에만", "Neon Postgres + pgvector", "고른 모델의 설명서에서만",
              "영구 저장", "약 0.8초", "Supabase Auth", "RLS", "DB가 둘"]:
        assert s in text, s
