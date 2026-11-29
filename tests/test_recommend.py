from unittest.mock import MagicMock, patch

from app.recommend import recommend, recommend_by_keywords

SHOPS = [
    {"id": 1, "name": "麺処 しずく", "genre": "ラーメン", "rating": 4, "memo": "塩ラーメンがあっさり", "area": ""},
    {"id": 2, "name": "そば処 やまびこ", "genre": "そば", "rating": 5, "memo": "ざるそばが絶品", "area": ""},
    {"id": 3, "name": "Cafe Lumière", "genre": "カフェ", "rating": 4, "memo": "静かで作業しやすい", "area": ""},
    {"id": 4, "name": "スパイスハウス", "genre": "カレー", "rating": 3, "memo": "辛さ選べる", "area": ""},
]


def test_keyword_noodles():
    res = recommend_by_keywords("あっさりした麺類が食べたい", SHOPS)
    ids = [p["id"] for p in res["picks"]]
    assert res["source"] == "keyword"
    assert set(ids[:2]) == {1, 2}
    assert 4 not in ids


def test_keyword_cafe():
    res = recommend_by_keywords("前に行った作業できるカフェどこだっけ", SHOPS)
    assert res["picks"][0]["id"] == 3


def test_keyword_no_match_returns_top_rated():
    res = recommend_by_keywords("寿司", SHOPS)
    assert res["picks"][0]["id"] == 2
    assert "見つからなかった" in res["picks"][0]["reason"]


def test_empty_restaurants():
    assert recommend("なんでも", [])["picks"] == []


def _fake_response(text: str):
    resp = MagicMock()
    resp.raise_for_status.return_value = None
    resp.json.return_value = {"content": [{"type": "text", "text": text}]}
    return resp


def test_llm_picks_are_validated():
    # 存在しない id=99 は捨てられることを確認
    text = '{"picks": [{"id": 2, "reason": "冷たいそばであっさり"}, {"id": 99, "reason": "架空の店"}]}'
    with patch("app.recommend.requests.post", return_value=_fake_response(text)) as post:
        res = recommend("あっさり", SHOPS, api_key="dummy", model="m")
    assert post.called
    assert res["source"] == "ai"
    assert res["picks"] == [{"id": 2, "name": "そば処 やまびこ", "reason": "冷たいそばであっさり"}]


def test_llm_failure_falls_back_to_keywords():
    with patch("app.recommend.requests.post", side_effect=TimeoutError()):
        res = recommend("カフェ", SHOPS, api_key="dummy", model="m")
    assert res["source"] == "keyword"
    assert "失敗" in res["message"]
    assert res["picks"][0]["id"] == 3


def test_api_endpoint_without_key(client, seeded):
    res = client.post("/api/recommend", json={"query": "辛いもの"})
    body = res.get_json()
    assert res.status_code == 200
    assert body["source"] == "keyword"
    assert body["picks"][0]["name"] == "スパイスハウス"
