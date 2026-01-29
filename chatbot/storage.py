# -*- coding: utf-8 -*-
"""
검색 키워드와 수집한 뉴스 저장/조회
"""

import json
import os
import uuid
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
SAVED_FILE = os.path.join(DATA_DIR, "saved_searches.json")


def _ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)


def _load_saved() -> list:
    _ensure_data_dir()
    if not os.path.exists(SAVED_FILE):
        return []
    try:
        with open(SAVED_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def _save_saved(records: list):
    _ensure_data_dir()
    with open(SAVED_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)


def save_search(keyword: str, articles: list[dict], summary: str = "") -> str:
    """
    키워드와 수집한 뉴스를 저장하고 고유 ID를 반환합니다.
    """
    records = _load_saved()
    record_id = str(uuid.uuid4())[:8]
    record = {
        "id": record_id,
        "keyword": keyword,
        "articles": articles,
        "summary": summary,
        "saved_at": datetime.utcnow().isoformat() + "Z",
    }
    records.insert(0, record)
    _save_saved(records)
    return record_id


def get_saved_searches(limit: int = 50) -> list[dict]:
    """
    저장된 검색 목록을 반환합니다. (id, keyword, saved_at, article_count)
    """
    records = _load_saved()
    out = []
    for r in records[:limit]:
        out.append({
            "id": r.get("id", ""),
            "keyword": r.get("keyword", ""),
            "saved_at": r.get("saved_at", ""),
            "article_count": len(r.get("articles", [])),
        })
    return out


def get_saved_search(record_id: str):
    """
    저장된 검색 하나를 반환합니다. 없으면 None.
    """
    records = _load_saved()
    for r in records:
        if r.get("id") == record_id:
            return r
    return None
