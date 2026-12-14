"""사이트 문장을 12/14 저녁 사람인 원고와 맞춘다(장원진 멘토 12/14 피드백, notes/2026-12-14-cards-design.md 7번)."""
from page import html, section_text


def test_bookgrow_recommend_has_no_book_limit():
    # 멘토 07:07 작은 숫자는 꼬리 질문을 부른다
    assert "최대 10권" not in section_text("bookgrow")


def test_bookgrow_layering_is_offered_not_pointed_out():
    # 멘토 07:21 '짚었다'는 세게 들린다
    assert "역할을 계층별로 나누는 방법을 제시했" in section_text("bookgrow")
    assert "문제를 짚었" not in html()


def test_pyeobom_price_is_reasonable():
    # 멘토 10:33
    assert "가격이 합리적인 gpt-6-luna" in section_text("pyeobom")
    assert "20분의 1" not in html()


def test_pyeobom_has_no_response_time_story():
    # 멘토 11:06 성능 줄은 빼기
    assert "7.8초" not in html()
    assert "리전" not in section_text("pyeobom")


def test_pyeobom_request_uses_rate_limit_name():
    # 멘토 11:39
    t = section_text("pyeobom")
    assert "사용자별 레이트 리밋" in t
    assert "24시간" not in t


def test_internship_matches_resume():
    # 멘토 02:21 스칼라 서브쿼리는 빼기, 03:40 MyBatis 중복, 04:02 일관성, 05:57 권한 줄
    t = section_text("internship")
    assert "스칼라" not in html()
    for s in ["한 번에 조회하도록 쿼리를 하나로 결합", "누락된 SQL을 찾아 보완", "협력사 데이터의 일관성과 정확성",
              "사용자 권한별로 접근 범위를 나누고", "IP와 시리얼 번호 같은 민감 항목"]:
        assert s in t, s
