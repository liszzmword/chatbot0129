# -*- coding: utf-8 -*-
"""
Google Gemini API (재미나이) 클라이언트 - REST API 사용
요약, 대화 기능
"""

import json
import urllib.request
import urllib.error
import os

# API 키: 환경변수 GEMINI_API_KEY 우선, 없으면 기본값
DEFAULT_API_KEY = "AIzaSyALgy9ugpQXHqLKkVOxRI3E_t0tdo_6NV8"
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", DEFAULT_API_KEY)
GEMINI_MODEL = "gemini-pro"  # 무료 API 키로 가장 안정적
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1/models/{GEMINI_MODEL}:generateContent"


def _call_gemini(contents: list, system_instruction=None) -> str:
    """
    Gemini API generateContent 호출.
    contents: [{"role": "user", "parts": [{"text": "..."}]}, ...]
    """
    body = {"contents": contents}
    if system_instruction:
        body["systemInstruction"] = {"parts": [{"text": system_instruction}]}
    body["generationConfig"] = {
        "temperature": 0.7,
        "maxOutputTokens": 2048,
    }
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        GEMINI_URL,
        data=data,
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": GEMINI_API_KEY,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            res = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Gemini API 오류: {e.code} - {err_body}")
    except Exception as e:
        raise RuntimeError(f"Gemini API 호출 실패: {e}")

    try:
        text = res["candidates"][0]["content"]["parts"][0]["text"]
        return text.strip()
    except (KeyError, IndexError):
        raise RuntimeError("Gemini 응답 형식 오류")


def summarize_news(articles: list[dict]) -> str:
    """
    수집한 뉴스 목록을 하나의 요약문으로 요약합니다.
    """
    if not articles:
        return "요약할 뉴스가 없습니다."
    lines = []
    for i, a in enumerate(articles, 1):
        title = a.get("title", "")
        summary = a.get("summary", "")
        source = a.get("source", "")
        lines.append(f"[{i}] 제목: {title}\n출처: {source}\n요약: {summary}")
    news_text = "\n\n".join(lines)
    prompt = f"""아래는 특정 키워드로 검색한 뉴스 기사 목록입니다.
이 뉴스들을 읽고, 전체를 3~5문단 정도로 요약해 주세요.
핵심 이슈와 흐름을 한국어로 간결하게 정리해 주세요.

--- 뉴스 목록 ---
{news_text}
---"""
    contents = [{"role": "user", "parts": [{"text": prompt}]}]
    return _call_gemini(contents)


def chat_with_news(
    keyword: str,
    articles: list[dict],
    chat_history: list[dict],
    user_message: str,
) -> str:
    """
    수집한 뉴스 맥락으로 사용자 메시지에 답합니다.
    chat_history: [{"role": "user", "parts": [{"text": "..."}]}, {"role": "model", "parts": [{"text": "..."}]}, ...]
    """
    lines = []
    for i, a in enumerate(articles, 1):
        title = a.get("title", "")
        summary = a.get("summary", "")
        lines.append(f"[{i}] {title}\n{summary}")
    news_context = "\n\n".join(lines)

    system = f"""당신은 사용자가 검색한 뉴스 기사들을 바탕으로 대화하는 도우미입니다.
검색 키워드: {keyword}

아래는 해당 키워드로 수집한 뉴스 기사 목록입니다. 사용자의 질문에 이 뉴스 내용을 참고해 답변하세요.
뉴스에 없는 내용은 추측하지 말고, "해당 뉴스에서는 다루지 않았습니다" 등으로 답하세요.
답변은 한국어로 간결하게 작성하세요.

--- 수집된 뉴스 ---
{news_context}
---"""

    contents = []
    for h in chat_history:
        role = "user" if h.get("role") == "user" else "model"
        text = (h.get("parts") or [{}])[0].get("text", "")
        if text:
            contents.append({"role": role, "parts": [{"text": text}]})
    contents.append({"role": "user", "parts": [{"text": user_message}]})

    return _call_gemini(contents, system_instruction=system)
