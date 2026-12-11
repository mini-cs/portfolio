"""맨 위 명함 칸의 PDF 받기: 미리 만든 파일을 내려받는다(스크립트 없이, 어느 브라우저에서도 같은 파일)."""
import re
import subprocess

from page import PAGE, html, section_html

PDF = PAGE.parent / "portfolio.pdf"


def pdf_text():
    return subprocess.run(["pdftotext", "-layout", str(PDF), "-"], capture_output=True, text=True).stdout


def test_intro_has_pdf_download_link():
    acts = re.search(r'<div class="acts">(.*?)</div>', section_html("intro"), re.S).group(1)
    assert '<a class="pdf" href="portfolio.pdf" download="임종찬_포트폴리오.pdf">PDF 내려받기</a>' in acts


def test_pdf_file_is_a_real_short_pdf():
    assert PDF.read_bytes()[:5] == b"%PDF-"
    info = subprocess.run(["pdfinfo", str(PDF)], capture_output=True, text=True).stdout
    pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    assert 2 <= pages <= 20, pages  # 쪽수는 맞추지 않는다(2026-12-09), 지나치게 길어지는 것만 막는다
    assert PDF.stat().st_size < 4 * 1024 * 1024


def test_pdf_matches_the_current_page():
    # 페이지를 고치고 PDF를 다시 만들지 않으면 실패: 맨 아래 업데이트 날짜와 첫 화면 제목이 같아야 한다
    date = re.search(r"<footer>.*?<p>(\d{4}\.\d{2}\.\d{2}) 업데이트</p>.*?</footer>", html(), re.S).group(1)
    t = re.sub(r"\s+", " ", pdf_text())
    assert f"{date} 업데이트" in t
    assert "임종찬 사내 시스템, 웹 서비스, AI 서비스를 만들어 본 개발자" in t and "사내 조회 프로그램을 운영 서버에 반영했고" in t


def test_print_hides_navigation_and_the_pdf_link():
    m = re.search(r"@media print \{(.*?)\n\}", html(), re.S)
    assert m, "@media print 없음"
    rule = m.group(1)
    assert ".bar" in rule and ".tiles" in rule and ".acts" in rule and "display: none" in rule
