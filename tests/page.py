"""포트폴리오 페이지(public/index.html)를 읽는 테스트용 도구."""
from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "public" / "index.html"

_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


def html() -> str:
    return PAGE.read_text(encoding="utf-8")


class _Collector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.sections: list[str] = []
        self.anchors: list[dict[str, str]] = []
        self.imgs: list[dict[str, str]] = []
        self.text: dict[str, list[str]] = {}
        self.all_text: list[str] = []
        self._stack: list[str | None] = []  # 열린 태그마다 그 태그가 속한 섹션 id
        self._skip = 0
        self._a: dict[str, str] | None = None  # 지금 열려 있는 <a>(글자를 모은다)

    def _current(self) -> str | None:
        return next((s for s in reversed(self._stack) if s), None)

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "a":
            a["_text"] = ""
            self.anchors.append(a)
            self._a = a
        if tag == "img":
            self.imgs.append(a)
        if tag in ("style", "script"):
            self._skip += 1
        if tag in _VOID:
            return
        sec = a.get("id") if tag == "section" and a.get("id") else None
        if sec:
            self.sections.append(sec)
            self.text.setdefault(sec, [])
        self._stack.append(sec)

    def handle_endtag(self, tag):
        if tag == "a" and self._a is not None:
            self._a["_text"] = re.sub(r"\s+", " ", self._a["_text"]).strip()
            self._a = None
        if tag in ("style", "script"):
            self._skip = max(0, self._skip - 1)
        if tag in _VOID or not self._stack:
            return
        self._stack.pop()

    def handle_data(self, data):
        if self._skip:
            return
        self.all_text.append(data)
        if self._a is not None:
            self._a["_text"] += data
        cur = self._current()
        if cur:
            self.text[cur].append(data)


def _parse() -> _Collector:
    c = _Collector()
    c.feed(html())
    return c


def _squash(parts: list[str]) -> str:
    return re.sub(r"\s+", " ", " ".join(parts)).strip()


def section_ids() -> list[str]:
    return _parse().sections


def section_html(sec_id: str) -> str:
    m = re.search(rf'<section[^>]*\bid="{re.escape(sec_id)}"[^>]*>(.*?)</section>', html(), re.S)
    return m.group(1) if m else ""


def section_text(sec_id: str) -> str:
    return _squash(_parse().text.get(sec_id, []))


def page_text() -> str:
    return _squash(_parse().all_text)


def anchors() -> list[dict[str, str]]:
    return _parse().anchors


def imgs() -> list[dict[str, str]]:
    return _parse().imgs


BANNED = ["·", "(", ")", "→", "↗", "—", "–", "“", "”", '"', "‘", "’", "'", "혼자", "신입"]


def banned_in(text: str) -> list[str]:
    return [b for b in BANNED if b in text]


def facts(sec: str) -> dict[str, str]:
    m = re.search(r'<dl class="facts">(.*?)</dl>', section_html(sec), re.S)
    assert m, f"{sec}에 dl.facts 없음"
    return {re.sub(r"<[^>]+>", "", k).strip(): v.strip()
            for k, v in re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", m.group(1), re.S)}


def story_headings(sec: str) -> list[str]:
    story = re.search(r'<div class="story">(.*)', section_html(sec), re.S).group(1)
    return [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", h)).strip() for h in re.findall(r"<h3>(.*?)</h3>", story, re.S)]


def flow_steps(fig_id: str) -> list[tuple[bool, str]]:
    m = re.search(rf'<figure class="diagram" id="{re.escape(fig_id)}">(.*?)</figure>', html(), re.S)
    assert m, f"figure#{fig_id} 없음"
    ol = re.search(r'<ol class="flow[^"]*">(.*?)</ol>', m.group(1), re.S)
    assert ol, f"{fig_id}에 ol.flow 없음"
    return [(cls == "pen", name) for cls, name in re.findall(r'<li(?: class="(\w+)")?><b>(.*?)</b>', ol.group(1))]
