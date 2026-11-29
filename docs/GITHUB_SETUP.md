# GitHub に上げる手順

## 0. 準備（初回だけ）
1. https://github.com でアカウントを作る
2. Git をインストール（Mac: `xcode-select --install` / Windows: https://git-scm.com ）
3. 名前とメールを設定（GitHub に表示されるので本名 or ハンドルネームで）
   ```bash
   git config --global user.name "あなたの名前"
   git config --global user.email "GitHubに登録したメール"
   ```
4. GitHub CLI を入れてログインしておくと、パスワード周りで詰まりません
   ```bash
   # Mac: brew install gh   /  Windows: winget install GitHub.cli
   gh auth login
   ```

## 1. ローカルでコミット
```bash
cd my-gourmet-log
git init -b main
git add .
git status          # ← .env と instance/ が一覧に「無い」ことを必ず確認！
git commit -m "v1: お店ログとAIピックアップ"
```

## 2. GitHub にリポジトリを作って push
GitHub CLI を使う場合（おすすめ）:
```bash
gh repo create my-gourmet-log --public --source=. --push
```

ブラウザで作る場合:
1. GitHub 右上の「＋」→「New repository」→ 名前 `my-gourmet-log`、**README などは追加しない** で作成
2. 表示されるコマンドのうち、次の2行を実行
   ```bash
   git remote add origin https://github.com/<あなたのID>/my-gourmet-log.git
   git push -u origin main
   ```

## 3. 以降の開発の流れ
```bash
git switch -c feature/meals     # 機能ごとにブランチを切る
# ...コードを書く...
pytest -q
git add .
git commit -m "食事記録テーブルを追加"
git push -u origin feature/meals
# GitHub 上で Pull Request を作って main にマージ
```
小さい単位でこまめにコミットしておくと、面接で「どう作ったか」を履歴で説明できます。

## もし API キーをうっかり push してしまったら
1. **すぐに** Anthropic Console でそのキーを無効化（削除）して、新しいキーを発行する
2. その後でファイルから消してコミットし直す
   （履歴には残るので、キーの無効化が一番大事です）
