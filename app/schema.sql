-- マイグルメ帳 v1 スキーマ
-- v2（栄養管理）・v3（食材・レシピ）のテーブルは docs/ROADMAP.md を参照

CREATE TABLE IF NOT EXISTS restaurants (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    genre       TEXT    NOT NULL DEFAULT '',
    rating      INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    memo        TEXT    NOT NULL DEFAULT '',
    area        TEXT    NOT NULL DEFAULT '',
    visited_on  TEXT,                                   -- YYYY-MM-DD
    created_at  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    updated_at  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE INDEX IF NOT EXISTS idx_restaurants_genre ON restaurants (genre);
