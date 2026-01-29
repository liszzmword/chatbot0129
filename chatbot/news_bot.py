# -*- coding: utf-8 -*-
"""
키워드로 구글 뉴스를 검색하고 10개 기사를 요약해 주는 챗봇
(표준 라이브러리만 사용 - 패키지 설치 불필요)
"""

import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import re
import ssl


def build_news_rss_url(keyword: str, lang: str = "ko", country: str = "KR") -> str:
    """구글 뉴스 검색 RSS URL 생성"""
    keyword = (keyword or "").strip().lstrip("?")
    if not keyword:
        return ""
    base = "https://news.google.com/rss/search"
    if lang == "ko":
        hl = "ko-KR"
    else:
        hl = "en-US" if country == "US" else f"{lang}-{country}"
    params = {
        "q": keyword,
        "hl": hl,
        "gl": country,
        "ceid": f"{country}:{lang}",
    }
    return f"{base}?{urllib.parse.urlencode(params)}"


def _strip_html(text: str) -> str:
    if not text:
        return ""
    return re.sub(r"<[^>]+>", "", text).strip()


def _parse_rss_items(data: str, max_items: int) -> list[dict]:
    """RSS/Atom XML 문자열에서 기사 목록을 파싱합니다."""
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return []

    results = []
    for elem in root.iter():
        tag = elem.tag.split("}")[-1] if "}" in elem.tag else elem.tag
        if tag != "entry" and tag != "item":
            continue

        title = ""
        link = ""
        published = ""
        summary = ""
        source = ""

        for child in elem:
            ctag = child.tag.split("}")[-1] if "}" in child.tag else child.tag
            if ctag == "title":
                raw = (child.text or "").strip() or "".join(child.itertext())
                title = _strip_html(raw).strip() or raw.strip()
            elif ctag == "link":
                link = child.get("href", "").strip() or (child.text or "").strip()
            elif ctag in ("published", "pubDate", "updated"):
                published = (child.text or "").strip()
            elif ctag in ("summary", "description", "content"):
                raw = (child.text or "").strip() or "".join(child.itertext())
                summary = _strip_html(raw).strip() or raw.strip()
            elif ctag == "source":
                for sub in child:
                    stag = sub.tag.split("}")[-1] if "}" in sub.tag else sub.tag
                    if stag == "title":
                        stxt = (sub.text or "").strip() or "".join(sub.itertext())
                        if stxt:
                            source = stxt.strip()
                            break

        if not title:
            continue
        if not summary:
            summary = "(요약 없음 - 링크에서 확인하세요)"

        results.append({
            "title": title or "(제목 없음)",
            "link": link,
            "published": published,
            "source": source,
            "summary": _strip_html(summary) or summary,
        })
        if len(results) >= max_items:
            break

    return results


def fetch_news_stdlib(keyword: str, max_items: int = 10) -> list[dict]:
    """
    표준 라이브러리만 사용해 구글 뉴스 RSS에서 기사 목록을 가져옵니다.
    한글 로케일에서 결과가 없으면 영어 로케일로 재시도합니다.
    """
    keyword = (keyword or "").strip().lstrip("?")
    if not keyword:
        return []

    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    headers = {
        "User-Agent": user_agent,
        "Accept": "application/atom+xml, application/rss+xml, application/xml, text/xml, */*",
        "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
    }
    ctx = ssl.create_default_context()

    def _fetch(url: str) -> str:
        if not url:
            return ""
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=20, context=ctx) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                if raw.lstrip().startswith(("<!", "<html")):
                    return ""
                return raw
        except Exception:
            return ""

    # 1) 영어 로케일로 먼저 시도 (구글 뉴스 RSS가 더 안정적으로 응답)
    url_en = build_news_rss_url(keyword, lang="en", country="US")
    data = _fetch(url_en)
    results = _parse_rss_items(data, max_items)

    # 2) 결과가 없으면 한글 로케일로 재시도
    if not results:
        url_ko = build_news_rss_url(keyword, lang="ko", country="KR")
        data = _fetch(url_ko)
        results = _parse_rss_items(data, max_items)

    return results


def fetch_news(keyword: str, max_items: int = 10) -> list[dict]:
    """
    키워드로 구글 뉴스 RSS에서 기사 목록을 가져옵니다.
    항상 표준 라이브러리로 요청·파싱해 브라우저와 같은 헤더를 사용합니다.
    """
    return fetch_news_stdlib(keyword, max_items)


def run_bot():
    """챗봇 대화형 실행"""
    print("\n" + "=" * 60)
    print("  뉴스 요약 챗봇 - 키워드를 입력하면 구글 뉴스 10건을 검색·요약합니다.")
    print("  종료하려면 'quit' 또는 'q'를 입력하세요.")
    print("=" * 60 + "\n")

    while True:
        try:
            keyword = input("키워드 입력> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n종료합니다.")
            break

        if not keyword:
            print("키워드를 입력해 주세요.\n")
            continue
        if keyword.lower() in ("quit", "q", "exit"):
            print("종료합니다.")
            break

        print(f"\n'{keyword}' 검색 중...\n")
        articles = fetch_news(keyword, max_items=10)

        if not articles:
            print("검색 결과가 없습니다. 키워드를 바꿔 보세요.\n")
            continue

        for i, a in enumerate(articles, 1):
            print(f"[{i}] {a['title']}")
            if a.get("source"):
                print(f"    출처: {a['source']}")
            if a.get("published"):
                print(f"    날짜: {a['published']}")
            print(f"    요약: {a['summary']}")
            print(f"    링크: {a['link']}")
            print()

        print("-" * 60 + "\n")


if __name__ == "__main__":
    run_bot()
