import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "test.sqlite3"),
        "ANTHROPIC_API_KEY": "",  # テストでは外部APIを呼ばない
    })
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def seeded(client):
    rows = [
        {"name": "麺処 しずく", "genre": "ラーメン", "rating": 4, "memo": "塩ラーメンがあっさり"},
        {"name": "そば処 やまびこ", "genre": "そば", "rating": 5, "memo": "ざるそばが絶品"},
        {"name": "Cafe Lumière", "genre": "カフェ", "rating": 4, "memo": "静かで作業しやすい"},
        {"name": "スパイスハウス", "genre": "カレー", "rating": 3, "memo": "辛さ選べる"},
    ]
    return [client.post("/api/restaurants", json=r).get_json() for r in rows]
