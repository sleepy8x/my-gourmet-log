"""画面と JSON API のルーティング."""

from flask import Blueprint, current_app, jsonify, render_template, request

from . import restaurants as repo
from .recommend import recommend

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/manifest.webmanifest")
def manifest():
    return current_app.send_static_file("manifest.webmanifest"), 200, {
        "Content-Type": "application/manifest+json"
    }


# ---------------------------------------------------------------- お店 API

@bp.get("/api/restaurants")
def api_list():
    q = request.args.get("q", "").strip()
    genre = request.args.get("genre", "").strip()
    return jsonify(repo.list_restaurants(q=q, genre=genre))


@bp.get("/api/genres")
def api_genres():
    return jsonify(repo.list_genres())


@bp.get("/api/restaurants/<int:rid>")
def api_get(rid: int):
    r = repo.get_restaurant(rid)
    return (jsonify(r), 200) if r else (jsonify({"error": "見つかりません"}), 404)


@bp.post("/api/restaurants")
def api_create():
    try:
        r = repo.create_restaurant(request.get_json(silent=True) or {})
    except repo.ValidationError as e:
        return jsonify({"error": str(e), "fields": e.errors}), 400
    return jsonify(r), 201


@bp.put("/api/restaurants/<int:rid>")
def api_update(rid: int):
    try:
        r = repo.update_restaurant(rid, request.get_json(silent=True) or {})
    except repo.ValidationError as e:
        return jsonify({"error": str(e), "fields": e.errors}), 400
    return (jsonify(r), 200) if r else (jsonify({"error": "見つかりません"}), 404)


@bp.delete("/api/restaurants/<int:rid>")
def api_delete(rid: int):
    if repo.delete_restaurant(rid):
        return "", 204
    return jsonify({"error": "見つかりません"}), 404


# ---------------------------------------------------------------- AIピックアップ

@bp.post("/api/recommend")
def api_recommend():
    body = request.get_json(silent=True) or {}
    query = str(body.get("query", ""))[:200]
    result = recommend(
        query,
        repo.list_restaurants(),
        api_key=current_app.config.get("ANTHROPIC_API_KEY", ""),
        model=current_app.config.get("ANTHROPIC_MODEL", ""),
    )
    return jsonify(result)
