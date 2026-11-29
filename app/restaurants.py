"""お店ログのデータ操作とバリデーション."""

from __future__ import annotations

import re
from typing import Any

from .db import get_db

FIELDS = ("name", "genre", "rating", "memo", "area", "visited_on")
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class ValidationError(ValueError):
    def __init__(self, errors: dict[str, str]):
        super().__init__("入力内容に誤りがあります")
        self.errors = errors


def validate(data: dict[str, Any], partial: bool = False) -> dict[str, Any]:
    """入力を検証し、DBに入れられる形に整えて返す."""
    errors: dict[str, str] = {}
    clean: dict[str, Any] = {}

    if "name" in data or not partial:
        name = str(data.get("name") or "").strip()
        if not name:
            errors["name"] = "店名は必須です"
        elif len(name) > 100:
            errors["name"] = "店名は100文字以内にしてください"
        clean["name"] = name

    if "rating" in data or not partial:
        try:
            rating = int(data.get("rating"))
            if not 1 <= rating <= 5:
                raise ValueError
            clean["rating"] = rating
        except (TypeError, ValueError):
            errors["rating"] = "評価は1〜5で指定してください"

    for key, limit in (("genre", 50), ("area", 50), ("memo", 500)):
        if key in data or not partial:
            value = str(data.get(key) or "").strip()
            if len(value) > limit:
                errors[key] = f"{limit}文字以内にしてください"
            clean[key] = value

    if "visited_on" in data or not partial:
        visited = (data.get("visited_on") or "").strip() or None
        if visited and not _DATE_RE.match(visited):
            errors["visited_on"] = "日付は YYYY-MM-DD 形式にしてください"
        clean["visited_on"] = visited

    if errors:
        raise ValidationError(errors)
    return clean


def _row_to_dict(row) -> dict[str, Any]:
    return dict(row) if row is not None else None


def list_restaurants(q: str = "", genre: str = "") -> list[dict[str, Any]]:
    sql = "SELECT * FROM restaurants WHERE 1=1"
    params: list[Any] = []
    if q:
        sql += " AND (name LIKE ? OR memo LIKE ? OR genre LIKE ? OR area LIKE ?)"
        like = f"%{q}%"
        params += [like] * 4
    if genre:
        sql += " AND genre = ?"
        params.append(genre)
    sql += " ORDER BY rating DESC, updated_at DESC"
    return [dict(r) for r in get_db().execute(sql, params).fetchall()]


def get_restaurant(rid: int) -> dict[str, Any] | None:
    row = get_db().execute("SELECT * FROM restaurants WHERE id = ?", (rid,)).fetchone()
    return _row_to_dict(row)


def list_genres() -> list[str]:
    rows = get_db().execute(
        "SELECT DISTINCT genre FROM restaurants WHERE genre != '' ORDER BY genre"
    ).fetchall()
    return [r["genre"] for r in rows]


def create_restaurant(data: dict[str, Any]) -> dict[str, Any]:
    clean = validate(data)
    conn = get_db()
    cur = conn.execute(
        "INSERT INTO restaurants (name, genre, rating, memo, area, visited_on)"
        " VALUES (:name, :genre, :rating, :memo, :area, :visited_on)",
        clean,
    )
    conn.commit()
    return get_restaurant(cur.lastrowid)


def update_restaurant(rid: int, data: dict[str, Any]) -> dict[str, Any] | None:
    if get_restaurant(rid) is None:
        return None
    clean = validate(data, partial=True)
    if clean:
        sets = ", ".join(f"{k} = :{k}" for k in clean)
        conn = get_db()
        conn.execute(
            f"UPDATE restaurants SET {sets}, updated_at = datetime('now', 'localtime') WHERE id = :id",
            {**clean, "id": rid},
        )
        conn.commit()
    return get_restaurant(rid)


def delete_restaurant(rid: int) -> bool:
    conn = get_db()
    cur = conn.execute("DELETE FROM restaurants WHERE id = ?", (rid,))
    conn.commit()
    return cur.rowcount > 0
