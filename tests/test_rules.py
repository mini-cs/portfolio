import re

import pytest

from page import ROOT, html, page_text, section_html, section_text


def test_secrets_three_steps():
    t = section_text("secrets")
    for s in ["프린세스 메이커", "BookGrow", "펴봄", "GitHub Secrets", ".env.example"]:
        assert s in t
    assert len(re.findall(r'class="step"', section_html("secrets"))) == 3


def test_secrets_bookgrow_step_is_honest():
    # BookGrow는 개발 중 키가 커밋됐다가 2026-03-23에 분리됐다(notes/facts.md). "GitHub Secrets"만 쓰면 사실보다 좋게 보인다.
    t = section_text("secrets")
    assert "2026.03.23" in t and "커밋" in t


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


def test_secrets_pyeobom_step_dates_the_push_check():
    # push 전 점검은 2026-11-25에 CLAUDE.md에 들어갔다. "처음부터"라고 쓰면 링크한 기록과 어긋난다
    t = section_text("secrets")
    assert "2026.11.25" in t and "처음부터" not in t


def test_labels_do_not_run_into_text():
    h = html()
    assert not re.search(r"</b>[^\s<]", h)
    assert not re.search(r"[^\s>]<span class=\"(lv|why)\"", h)
    assert not re.search(r"<span class=\"k\">[^<]*</span>[^\s<]", h)


def test_secrets_princessmaker_step_says_password_was_removed():
    t = section_text("secrets")
    assert "공개하지 않았습니다" not in t
    assert "커밋 기록에서" in t and "지웠습니다" in t


def test_secrets_pyeobom_step_adds_the_automated_check():
    t = section_text("secrets")
    for s in ["2026.12.04", "pre-push 훅", "PR마다", "GitHub Actions", "강사님"]:
        assert s in t, s


def test_secrets_and_education_heads():
    for sec, title in [("secrets", "비밀 값 관리"), ("education", "교육과 기술")]:
        h = section_html(sec)
        assert f'<h2 class="title">{title}</h2>' in h
        assert 'class="chip"' not in h and 'class="dim"' not in h
    labels = re.findall(r'<p class="step-label">(.*?)</p>', section_html("secrets"))
    assert [re.sub(r"<[^>]+>", "", l) for l in labels] == [
        "1단계 프린세스 메이커, 2026.01", "2단계 BookGrow, 2026.02~2026.04", "3단계 펴봄, 2026.10~"]
