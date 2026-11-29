def test_index_page(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "マイグルメ帳" in res.get_data(as_text=True)


def test_create_and_get(client):
    res = client.post("/api/restaurants", json={"name": "テスト食堂", "genre": "定食", "rating": 4})
    assert res.status_code == 201
    created = res.get_json()
    assert created["name"] == "テスト食堂"

    res = client.get(f"/api/restaurants/{created['id']}")
    assert res.status_code == 200
    assert res.get_json()["genre"] == "定食"


def test_create_validation(client):
    res = client.post("/api/restaurants", json={"name": "", "rating": 9, "visited_on": "2026/1/1"})
    assert res.status_code == 400
    fields = res.get_json()["fields"]
    assert set(fields) == {"name", "rating", "visited_on"}


def test_list_search_and_genre_filter(client, seeded):
    names = [r["name"] for r in client.get("/api/restaurants?q=作業").get_json()]
    assert names == ["Cafe Lumière"]

    names = [r["name"] for r in client.get("/api/restaurants?genre=そば").get_json()]
    assert names == ["そば処 やまびこ"]

    # 評価の高い順に並ぶ
    all_rows = client.get("/api/restaurants").get_json()
    assert all_rows[0]["rating"] == 5


def test_genres(client, seeded):
    assert client.get("/api/genres").get_json() == sorted({"ラーメン", "そば", "カフェ", "カレー"})


def test_update(client, seeded):
    rid = seeded[0]["id"]
    res = client.put(f"/api/restaurants/{rid}", json={"rating": 5, "memo": "再訪してさらに好きに"})
    assert res.status_code == 200
    body = res.get_json()
    assert body["rating"] == 5
    assert body["name"] == "麺処 しずく"  # 送っていない項目はそのまま


def test_update_not_found(client):
    assert client.put("/api/restaurants/999", json={"rating": 3}).status_code == 404


def test_delete(client, seeded):
    rid = seeded[0]["id"]
    assert client.delete(f"/api/restaurants/{rid}").status_code == 204
    assert client.get(f"/api/restaurants/{rid}").status_code == 404
    assert client.delete(f"/api/restaurants/{rid}").status_code == 404
