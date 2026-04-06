# claude-rss

RSS + X(Twitter)のトレンドを集約する日次ダッシュボード。

## 定期実行タスク (/schedule)

1. `python3 main.py` を実行して `docs/index.html` を生成
2. 生成された `docs/` 配下のファイルを git add, commit, push
3. コミットメッセージ: `Update dashboard YYYY-MM-DD`

## 構成

- `config.yaml` - フィードURL・X設定
- `main.py` - エントリポイント
- `fetch_rss.py` - RSS/Atom取得
- `fetch_x.py` - xurl経由でXデータ取得（xurl未インストール時はスキップ）
- `build.py` - Jinja2でHTML生成
- `docs/` - GitHub Pages公開ディレクトリ
