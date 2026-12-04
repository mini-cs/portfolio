import re

from page import PAGE, html

PUBLIC = PAGE.parent
FONT_CSS = PUBLIC / "fonts" / "pretendardvariable-dynamic-subset.css"


def css_var(name):
    m = re.search(rf"--{name}:\s*(#[0-9a-fA-F]{{3,6}})\s*;", html())
    assert m, f"--{name} 없음"
    return m.group(1)


def luminance(hex_color):
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    la, lb = sorted([luminance(a), luminance(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


def test_pretendard_is_bundled_with_the_page():
    # 설치 안 된 PC(Windows 맑은 고딕)에서도 같은 글꼴로 보이게, 공식 배포 파일을 같은 사이트에서 준다
    assert '<link rel="stylesheet" href="fonts/pretendardvariable-dynamic-subset.css">' in html()
    css = FONT_CSS.read_text(encoding="utf-8")
    urls = re.findall(r"url\(['\"]?([^'\")]+)['\"]?\)", css)
    assert len(urls) >= 90
    for u in urls:
        assert not u.startswith("http"), u
        assert (FONT_CSS.parent / u).exists(), u
    assert (PUBLIC / "fonts" / "LICENSE.txt").exists()
    assert re.search(r'--sans:\s*"Pretendard Variable", "Pretendard",', html())


def test_small_text_colors_meet_wcag_aa_on_both_backgrounds():
    for name in ["mute", "gray", "ink-2"]:
        for bg in ["#ffffff", css_var("band")]:
            assert contrast(css_var(name), bg) >= 4.5, (name, bg, round(contrast(css_var(name), bg), 2))


def test_step_labels_are_not_monospace_and_have_no_dash_chains():
    rule = re.search(r"\.step-label \{[^}]*\}", html()).group(0)
    assert "var(--mono)" not in rule
    labels = re.findall(r'<p class="step-label">(.*?)</p>', html())
    assert len(labels) == 3
    for label in labels:
        assert " — " not in label
