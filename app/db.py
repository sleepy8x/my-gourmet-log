"""SQLite 接続の管理."""

import sqlite3
from pathlib import Path

import click
from flask import Flask, current_app, g


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_exc: BaseException | None = None) -> None:
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def init_db() -> None:
    schema = (Path(__file__).parent / "schema.sql").read_text(encoding="utf-8")
    get_db().executescript(schema)


@click.command("init-db")
def init_db_command() -> None:
    """テーブルを作成する（既にあれば何もしない）."""
    init_db()
    click.echo("データベースを初期化しました。")


@click.command("seed-db")
def seed_db_command() -> None:
    """動作確認用のサンプル店舗を登録する."""
    from .restaurants import create_restaurant

    init_db()
    samples = [
        {"name": "麺処 しずく", "genre": "ラーメン", "rating": 4, "memo": "塩ラーメンがあっさりで美味しい", "area": "渋谷"},
        {"name": "そば処 やまびこ", "genre": "そば", "rating": 5, "memo": "冷たいざるそばが絶品。昼は混む", "area": "神田"},
        {"name": "Cafe Lumière", "genre": "カフェ", "rating": 4, "memo": "静かで作業しやすい。チーズケーキが美味しい", "area": "下北沢"},
        {"name": "スパイスハウス", "genre": "カレー", "rating": 3, "memo": "辛さ選べる。ボリュームあり", "area": "高田馬場"},
        {"name": "定食屋 こだま", "genre": "定食", "rating": 4, "memo": "焼き魚定食が安くて栄養バランス良い", "area": "早稲田"},
    ]
    for s in samples:
        create_restaurant(s)
    click.echo(f"サンプルを{len(samples)}件登録しました。")


def init_app(app: Flask) -> None:
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    app.cli.add_command(seed_db_command)
    with app.app_context():
        init_db()
