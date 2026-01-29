# -*- coding: utf-8 -*-
"""
뉴스 요약 챗봇 - 웹 버전
키워드 검색, AI 요약, 뉴스와 대화, 검색 저장
"""

import uuid
from flask import Flask, render_template, request, jsonify

from news_bot import fetch_news
from gemini_client import summarize_news, chat_with_news
from storage import save_search, get_saved_searches, get_saved_search

app = Flask(__name__)

# 세션: session_id -> { keyword, articles, chat_history }
# chat_history: [ {"role": "user", "parts": [{"text": "..."}]}, {"role": "model", "parts": [{"text": "..."}]}, ... ]
_sessions: dict = {}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/search", methods=["GET", "POST"])
def search():
    keyword = request.args.get("q") or (request.form.get("q") if request.form else None) or ""
    keyword = keyword.strip()
    print(f"[DEBUG] Received keyword: '{keyword}', len={len(keyword)}")
    if not keyword:
        return jsonify({"ok": False, "error": "키워드를 입력해 주세요.", "articles": []})

    try:
        articles = fetch_news(keyword, max_items=10)
        print(f"[DEBUG] fetch_news returned {len(articles)} articles")
    except Exception as e:
        print(f"[DEBUG] fetch_news EXCEPTION: {type(e).__name__}: {e}")
        return jsonify({"ok": False, "error": f"뉴스 검색 오류: {e}", "articles": []})
    
    if not articles:
        print(f"[DEBUG] No articles found for keyword: {keyword}")
        return jsonify({"ok": True, "keyword": keyword, "articles": [], "summary": "", "saved_id": "", "session_id": ""})

    summary = ""
    # Gemini API가 작동하지 않으므로 일단 요약은 건너뜁니다
    # try:
    #     summary = summarize_news(articles)
    # except Exception as e:
    #     summary = f"(AI 요약 사용 불가: Gemini API 오류 - {str(e)[:100]})"
    summary = "(AI 요약 기능은 일시적으로 비활성화되었습니다)"

    saved_id = save_search(keyword, articles, summary)
    session_id = str(uuid.uuid4())[:12]
    _sessions[session_id] = {
        "keyword": keyword,
        "articles": articles,
        "chat_history": [],
    }

    return jsonify({
        "ok": True,
        "keyword": keyword,
        "articles": articles,
        "summary": summary,
        "saved_id": saved_id,
        "session_id": session_id,
    })


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    session_id = (data.get("session_id") or "").strip()
    message = (data.get("message") or "").strip()

    if not session_id:
        return jsonify({"ok": False, "error": "세션이 없습니다. 먼저 뉴스를 검색해 주세요."})
    if not message:
        return jsonify({"ok": False, "error": "메시지를 입력해 주세요."})

    session_data = _sessions.get(session_id)
    if not session_data:
        return jsonify({"ok": False, "error": "세션이 만료되었습니다. 다시 검색해 주세요."})

    keyword = session_data["keyword"]
    articles = session_data["articles"]
    chat_history = session_data["chat_history"]

    try:
        reply = chat_with_news(keyword, articles, chat_history, message)
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)})

    chat_history.append({"role": "user", "parts": [{"text": message}]})
    chat_history.append({"role": "model", "parts": [{"text": reply}]})

    return jsonify({"ok": True, "reply": reply})


@app.route("/saved", methods=["GET"])
def saved_list():
    limit = request.args.get("limit", 50, type=int)
    items = get_saved_searches(limit=min(limit, 100))
    return jsonify({"ok": True, "items": items})


@app.route("/saved/<record_id>", methods=["GET"])
def saved_detail(record_id):
    record = get_saved_search(record_id)
    if not record:
        return jsonify({"ok": False, "error": "저장된 검색을 찾을 수 없습니다."}), 404
    return jsonify({"ok": True, "keyword": record["keyword"], "articles": record.get("articles", []), "summary": record.get("summary", ""), "saved_at": record.get("saved_at", "")})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
