# ロードマップ

## v1（いまここ）お店ログ ＋ AIピックアップ
- [x] お店の登録・編集・削除（店名／ジャンル／エリア／★評価／行った日／メモ）
- [x] キーワード・ジャンルで絞り込み
- [x] 「今日の気分」から過去ログの中の店を理由付きで3件提案
- [x] APIキーが無くてもキーワード検索モードで動く
- [x] スマホ向け画面（ホーム画面に追加できる PWA マニフェスト付き）
- [x] pytest ＋ GitHub Actions で自動テスト

## v2 栄養バランス管理
- [ ] 食べたものをテキスト／写真で登録 → LLM（画像入力対応）で kcal・PFC を推定
  - 推定値は「目安」と明記する。ユーザーが手で修正できるようにする
- [ ] 1日・1週間の PFC バランスをグラフ表示
- [ ] お店ログと紐づけ（外食した記録から栄養も登録できる）

想定テーブル:
```sql
CREATE TABLE meals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    eaten_at TEXT NOT NULL,
    description TEXT NOT NULL,
    photo_path TEXT,
    restaurant_id INTEGER REFERENCES restaurants(id) ON DELETE SET NULL,
    kcal REAL, protein_g REAL, fat_g REAL, carb_g REAL,
    estimated_by TEXT NOT NULL DEFAULT 'ai'   -- 'ai' or 'user'
);
```

## v3 冷蔵庫の食材 ＋ 自炊レシピ提案
- [ ] 冷蔵庫の食材を登録（名前・量・賞味期限）
- [ ] 「タンパク質が足りない」など v2 の不足栄養素と食材から、レシピを提案
- [ ] 賞味期限が近い食材を優先して使う

想定テーブル:
```sql
CREATE TABLE ingredients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    quantity TEXT,
    expires_on TEXT
);
```

## その後
- [ ] Render / Railway などにデプロイしてデモ URL を README に載せる
- [ ] ログイン機能（複数ユーザー対応）
- [ ] ネイティブアプリ化（Flutter / React Native）。API はこのまま使い回せる
