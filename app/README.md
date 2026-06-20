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

## Hugging Face Space への置き方

1. https://huggingface.co/new-space で Space を新規作成（**SDK = Gradio**）。
2. この `app/` の中身（`app.py` / `requirements.txt` / この `README.md`）を Space にアップロード。
3. さらに教材の `code/model.py` と `code/model_dazai.pt` を **同じ Space の直下** にアップロード。
4. 自動でビルド・起動します（無料CPUでOK）。完成したURLを動画の説明欄に貼れば、視聴者がその場で体験できます。

> `model_dazai.pt` は教材の `code/` で `python 06_generation.py` を一度実行すると作られます（同梱されていればそのまま使えます）。

## ローカルで試す

```bash
cd 教材/app
pip install -r requirements.txt
python app.py        # ../code/model.py と ../code/model_dazai.pt を自動で探します
```

## メモ
- チャット版（07）にしたい場合は、対話モデルを学習・保存して `app.py` を差し替えれば同様に公開できます。
