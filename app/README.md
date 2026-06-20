---
title: 自作GPT 太宰治ジェネレータ
emoji: 📖
colorFrom: green
colorTo: indigo
sdk: gradio
sdk_version: 4.44.1
app_file: app.py
pinned: false
license: mit
---

# 自作GPT 太宰治ジェネレータ（体験デモ）

文字レベルの小さな GPT を太宰治作品で学習したモデルで、書き出しの続きを生成します。
教材「Transformerを一から作る」のフィナーレ体験版です。

## Hugging Face Space への置き方（とても簡単）

`app.py` が `model.py` と学習済みモデルを **GitHubから自動取得**するので、置くのは小さい2ファイルだけ。

1. https://huggingface.co/new-space で Space を新規作成（**SDK = Gradio**、Hardware = CPU basic 無料、Public）。
2. **`app.py`** と **`requirements.txt`** の2つだけをアップロード（README は作成時に自動生成される）。
3. 自動でビルド・起動します。初回は GitHub からモデル(約10MB)を取得するため少し待ちます。
4. 完成したURLを動画の説明欄に貼れば、視聴者がその場で文章生成を体験できます。

> モデルの取得元は `app.py` 内の `RAW`（`doctor789/transformer-from-scratch`）。リポジトリを変えたらここも変更。

## ローカルで試す

```bash
cd 教材/app
pip install -r requirements.txt
python app.py        # ../code/model.py と ../code/model_dazai.pt を自動で探します
```

## メモ
- チャット版（07）にしたい場合は、対話モデルを学習・保存して `app.py` を差し替えれば同様に公開できます。
