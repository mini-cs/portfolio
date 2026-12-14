import re

import pytest

from page import ROOT, html, page_text, section_html, section_text




def test_education():
    t = section_text("education")
    for s in ["728시간", "2025.11", "2026.04", "경성대학교", "2024.02", "중급"]:
        assert s in t


def test_excluded_items():
    t = page_text()
    for s in ["정보처리기사", "학점", "생년월일", "C#", "WinForm"]:
        assert s not in t
    assert not re.search(r"01[016789][- .]?\d{3,4}[- .]?\d{4}", t)


def test_forbidden_strings_absent():
    f = ROOT / "notes" / "forbidden.txt"
    if not f.exists():
        pytest.skip("notes/forbidden.txt 없음")
    lines = [l.strip() for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
    found = [n for n, l in enumerate(lines, 1) if l in html()]
    assert not found, f"forbidden.txt {found}번째 줄 문자열이 페이지에 있음(값은 출력하지 않음)"



def test_labels_do_not_run_into_text():
    h = html()
    assert not re.search(r"</b>[^\s<]", h)
    assert not re.search(r"[^\s>]<span class=\"(lv|why)\"", h)
    assert not re.search(r"<span class=\"k\">[^<]*</span>[^\s<]", h)


def test_education_head():
    h = section_html("education")
    assert '<h2 class="title">교육과 기술</h2>' in h
    assert 'class="chip"' not in h and 'class="dim"' not in h


def test_secrets_section_is_gone():
    # 글 위주이고 자소서 4번과 겹쳐 뺌(2026-12-14 사용자 승인)
    assert 'id="secrets"' not in html() and 'href="#secrets"' not in html()
    assert 'class="step' not in html()


@pytest.mark.parametrize("sec", ["bookgrow", "pyeobom", "princessmaker", "internship", "education"])
def test_each_section_has_back_to_top(sec):
    # 같은 탭으로 바꾼 뒤 긴 페이지에서 길을 잃지 않게(39:11 본인: 돌아가는 기능을 안 만들었다)
    assert re.search(r'<a class="totop" href="#intro">맨 위로</a>\s*</div>\s*$', section_html(sec)), sec


def test_removed_phrases():
    t = page_text()
    for s in ["AWS 프리 티어", "14개", "3권", "세 권", "팀원과 나눴", "Works", "ERD", "결정기록", "비밀 값 관리"]:
        assert s not in t, s
