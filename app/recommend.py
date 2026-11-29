"""「今日の気分」から過去のお店ログを選ぶ.

- APIキーがあれば LLM (Anthropic Messages API) に理由付きで選ばせる
- APIキーが無い／APIが失敗した場合はキーワード一致のスコアリングで選ぶ
  （APIキー無しでもアプリが動くので、GitHubで見た人もすぐ試せる）
"""

from __future__ import annotations

import json
import re
from typing import Any

import requests

API_URL = "https://api.anthropic.com/v1/messages"
MAX_PICKS = 3

# キーワード検索用のゆるい連想辞書（気分の言葉 → 関連しそうな語）
SYNONYMS: dict[str, list[str]] = {
    "麺": ["ラーメン", "そば", "うどん", "パスタ", "麺"],
    "あっさり": ["塩", "そば", "うどん", "和食", "定食", "あっさり", "さっぱり"],
    "さっぱり": ["そば", "冷", "和食", "さっぱり", "あっさり"],
    "こってり": ["豚骨", "家系", "カレー", "焼肉", "こってり"],
    "がっつり": ["ボリューム", "焼肉", "カレー", "定食", "大盛"],
    "辛い": ["カレー", "辛", "スパイス", "担々", "韓国"],
    "カフェ": ["カフェ", "喫茶", "コーヒー", "ケーキ"],
    "甘い": ["ケーキ", "スイーツ", "カフェ", "パフェ"],
    "作業": ["作業", "静か", "Wi-Fi", "電源", "カフェ"],
    "安い": ["安", "コスパ", "定食"],
    "ヘルシー": ["定食", "和食", "魚", "野菜", "栄養", "ヘルシー"],
}


def recommend(query: str, restaurants: list[dict[str, Any]], api_key: str = "", model: str = "") -> dict[str, Any]:
    query = query.strip()
    if not restaurants:
        return {"source": "none", "picks": [], "message": "まだお店が登録されていません。"}

    if api_key:
        try:
            picks = _recommend_with_llm(query, restaurants, api_key, model)
            if picks:
                return {"source": "ai", "picks": picks}
        except Exception as exc:  # noqa: BLE001 - 失敗してもフォールバックで返す
            fallback = recommend_by_keywords(query, restaurants)
            fallback["message"] = f"AIの呼び出しに失敗したため、キーワード検索の結果を表示しています（{type(exc).__name__}）。"
            return fallback

    return recommend_by_keywords(query, restaurants)


# ---------------------------------------------------------------- キーワード版

def _expand_terms(query: str) -> list[str]:
    terms = {t for t in re.split(r"[\s、。,.!！?？]+", query) if t}
    for key, related in SYNONYMS.items():
        if key in query:
            terms.update(related)
    return [t for t in terms if t]


def recommend_by_keywords(query: str, restaurants: list[dict[str, Any]]) -> dict[str, Any]:
    terms = _expand_terms(query)
    scored = []
    for r in restaurants:
        text = " ".join(str(r.get(k) or "") for k in ("name", "genre", "memo", "area"))
        hits = sorted({t for t in terms if t in text})
        # 店のジャンル名そのものがクエリに含まれていても加点（例: 「カレーの店」）
        if r.get("genre") and r["genre"] in query:
            hits = sorted(set(hits) | {r["genre"]})
        if hits:
            scored.append((len(hits) * 10 + r["rating"], r, hits))

    if not scored:
        top = sorted(restaurants, key=lambda r: r["rating"], reverse=True)[:MAX_PICKS]
        return {
            "source": "keyword",
            "picks": [{"id": r["id"], "name": r["name"], "reason": f"条件に合う店が見つからなかったので、評価の高い店（★{r['rating']}）を出しています。"} for r in top],
        }

    scored.sort(key=lambda x: x[0], reverse=True)
    picks = [
        {"id": r["id"], "name": r["name"], "reason": f"「{'」「'.join(hits)}」に一致（★{r['rating']}）"}
        for _, r, hits in scored[:MAX_PICKS]
    ]
    return {"source": "keyword", "picks": picks}


# ---------------------------------------------------------------- LLM版

SYSTEM_PROMPT = """あなたはユーザー専属のグルメアシスタントです。
ユーザーが過去に行ったお店のリスト（JSON）と、今日の気分が与えられます。
リストの中から気分に合うお店を最大3件選び、理由を日本語で1〜2文で書いてください。
リストに無いお店は絶対に出さないでください。
出力は次のJSONのみとし、前後に文章を付けないでください:
{"picks": [{"id": <number>, "reason": "<string>"}]}"""


def _build_user_message(query: str, restaurants: list[dict[str, Any]]) -> str:
    compact = [
        {k: r.get(k) for k in ("id", "name", "genre", "rating", "memo", "area", "visited_on")}
        for r in restaurants
    ]
    return f"今日の気分: {query or '(特になし)'}\n\nお店リスト:\n{json.dumps(compact, ensure_ascii=False)}"


def _extract_json(text: str) -> dict[str, Any]:
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("JSONが見つかりません")
    return json.loads(match.group(0))


def _recommend_with_llm(query: str, restaurants: list[dict[str, Any]], api_key: str, model: str) -> list[dict[str, Any]]:
    resp = requests.post(
        API_URL,
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": model,
            "max_tokens": 600,
            "system": SYSTEM_PROMPT,
            "messages": [{"role": "user", "content": _build_user_message(query, restaurants)}],
        },
        timeout=20,
    )
    resp.raise_for_status()
    text = "".join(b.get("text", "") for b in resp.json().get("content", []) if b.get("type") == "text")
    data = _extract_json(text)

    by_id = {r["id"]: r for r in restaurants}
    picks = []
    for p in data.get("picks", [])[:MAX_PICKS]:
        try:
            rid = int(p.get("id"))
        except (TypeError, ValueError):
            continue
        if rid in by_id:  # AIが存在しない店を出してきても無視する
            picks.append({"id": rid, "name": by_id[rid]["name"], "reason": str(p.get("reason", ""))})
    return picks
