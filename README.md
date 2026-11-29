# マイグルメ帳 🍽

「今日は外食にする？ 自炊する？ 何を食べる？」を1つのアプリで決めるための、パーソナル食生活アプリです。
v1 では **自分だけのお店ログ** と、そのログの中から **今日の気分に合う店を AI が理由付きで選ぶ機能** を実装しています。

<!-- スクリーンショットを docs/screenshot.png に置くと表示されます -->
<p align="center"><img src="docs/screenshot.png" alt="スクリーンショット" width="560"></p>

## 主な機能

| 機能 | 内容 |
| --- | --- |
| お店ログ | 店名・ジャンル・エリア・★評価・行った日・ひとことメモを登録／編集／削除 |
| 検索 | キーワード（店名・メモ・エリア）とジャンルで絞り込み |
| AIピックアップ | 「あっさりした麺類が食べたい」「前に行った作業できるカフェ」などの文章から、**自分の過去ログの中だけ**から最大3件を理由付きで提案 |
| APIキー無しモード | APIキーを設定しなくても、連想辞書を使ったキーワード検索で提案するのですぐ試せる |
| スマホ対応 | スマホ前提の画面設計。ホーム画面に追加するとアプリのように起動できる（PWA マニフェスト） |

## 技術スタック

- **バックエンド**: Python 3.12+ / Flask / SQLite（標準ライブラリの `sqlite3`）
- **フロントエンド**: HTML / CSS / 素の JavaScript（フレームワークなし）
- **AI**: Anthropic Messages API（`requests` で直接呼び出し）
- **テスト / CI**: pytest / GitHub Actions

## 設計で工夫した点

- **AI の出力を信用しすぎない**: LLM にはお店リストを JSON で渡し、JSON で返させています。返ってきた `id` が実在するかを必ず検証し、リストに無い店（ハルシネーション）は捨てます。
- **AI が落ちてもアプリは落ちない**: API キーが無い・タイムアウト・形式エラーのときは、キーワード検索に自動で切り替えます。
- **API キーをリポジトリに含めない**: キーは `.env` で管理し、`.gitignore` で除外しています。
- **JSON API と画面を分離**: 画面は `/api/...` を呼ぶだけなので、将来ネイティブアプリにしても API をそのまま使えます。
- **外部 API をモックしてテスト**: `unittest.mock` で API 応答を差し替え、検証ロジックとフォールバックをテストしています。

## セットアップ

```bash
git clone https://github.com/<your-name>/my-gourmet-log.git
cd my-gourmet-log

python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows (PowerShell)
# .venv\Scripts\Activate.ps1

pip install -r requirements-dev.txt

# （任意）AI を使う場合は API キーを設定
cp .env.example .env   # Windows は copy .env.example .env
# .env を開いて ANTHROPIC_API_KEY= の後ろにキーを書く

# （任意）サンプルのお店を5件入れる
flask --app app seed-db

flask --app app run --debug
```

ブラウザで http://127.0.0.1:5000 を開きます。
スマホから見る場合は、PC と同じ Wi-Fi につないで `flask --app app run --host 0.0.0.0` で起動し、`http://<PCのIPアドレス>:5000` を開いてください。

## テスト

```bash
pytest -q
```

## API

| メソッド | パス | 説明 |
| --- | --- | --- |
| GET | `/api/restaurants?q=&genre=` | 一覧（評価の高い順） |
| GET | `/api/restaurants/<id>` | 1件取得 |
| POST | `/api/restaurants` | 登録 |
| PUT | `/api/restaurants/<id>` | 更新（送った項目だけ） |
| DELETE | `/api/restaurants/<id>` | 削除 |
| GET | `/api/genres` | 登録済みジャンル一覧 |
| POST | `/api/recommend` | `{"query": "今日の気分"}` → 提案 |

## ディレクトリ構成

```
app/
  __init__.py      アプリ生成・設定
  db.py            SQLite 接続と CLI コマンド（init-db / seed-db）
  schema.sql       テーブル定義
  restaurants.py   お店データの操作とバリデーション
  recommend.py     AI ピックアップ（LLM 版 / キーワード版）
  routes.py        画面と JSON API
  templates/       HTML
  static/          CSS / JS / アイコン
tests/             pytest
docs/ROADMAP.md    今後の開発計画（栄養管理・自炊レシピ提案）
```

## 今後の予定

栄養バランス管理（料理写真から PFC 推定）と、冷蔵庫の食材からの自炊レシピ提案を予定しています。詳しくは [docs/ROADMAP.md](docs/ROADMAP.md) を参照してください。
